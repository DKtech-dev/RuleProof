"""Universal obfuscation-robustness and certified hardening of SigmaHQ process-creation rules.

Research extension; supersedes nothing in the submitted manuscript.

For every rule that names a Windows executable ArgFuscator models, and every Windows profile of
that executable:

1. **Universal decision** (:func:`ruleproof.universal.universal_robustness`): is there *any*
   event the rule matches, and any output of the generator on its command line, that the rule
   misses? Decided over two domains of original commands: ``trimmed`` (no surrounding
   whitespace, the form an operator writes) and ``all`` (every string). ROBUST is sound for
   the exact generator; an EVADABLE witness is re-derived exactly, confirmed by the matcher and
   replayed by ``independent/argfuscator-replay``.
2. **Certified hardening** (:func:`ruleproof.obf_repair.harden`) of every rule with an EVADABLE
   profile: the emitted Sigma rule is compiled back and checked for P1 (no detection lost, all
   events), P3 (no ArgFuscator evasion remains, every profile and every assignment of the other
   atoms) and an overshoot witness.
3. **Benign cost**: original vs hardened rule on the SOCBED benign process-creation command
   lines shipped with AMIDES (701 lines; events built from the command line's executable).

Usage:
    python exp_universal.py --rules $EXT/sigma/rules/windows/process_creation \
        --models $EXT/argfuscator/models --benign $EXT/amides/data/socbed/process_creation/all \
        --out data/ [--jobs 4] [--timeout 600]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import multiprocessing as mp
import os
import signal
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from ruleproof import argfuscator as af, matcher, obf_repair as orp, universal as uv  # noqa: E402
from exp_robustness_corpus import compiled_rules  # noqa: E402
from exp_robustness_sound import rule_target_exes  # noqa: E402
from exp_exact import mechanisms  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "af_replay", os.path.join(ROOT, "independent", "argfuscator-replay", "replay.py"))
replay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(replay)

G = {}          # worker globals: models, rules by path, benign events


class _Timeout(BaseException):
    """BaseException: library code that skips a failed candidate (``except Exception``) must
    not swallow the time limit."""

    pass


def _alarm(*_):
    raise _Timeout()


def benign_events(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            cl = json.loads(line)
            if cl.startswith('"'):
                exe = cl[1:].split('"', 1)[0]
            else:
                exe = cl.split(" ", 1)[0]
            base = exe.replace("/", "\\").split("\\")[-1]
            out.append({"CommandLine": cl, "Image": exe, "OriginalFileName": base})
    return out


MEMORY_LIMIT = 3 * 1024 ** 3     # per worker; exceeding it is recorded as an error, not a crash


def _load(models_dir, rules_dir, benign_path):
    """Loaded once in the parent; forked workers share it copy-on-write."""
    G["models"] = af.load_models(models_dir)
    G["rules"] = {}
    for path, rule, err in compiled_rules(rules_dir):
        if rule is not None and not rule.error:
            G["rules"].setdefault(path, []).append(rule)
    G["benign"] = benign_events(benign_path) if benign_path else []


def _init():
    # One fresh worker per pair (maxtasksperchild=1): the analysis caches of one pair can then
    # never exhaust the memory limit of the next one.
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT, MEMORY_LIMIT))


def tasks(models_dir, rules_dir):
    models = af.load_models(models_dir)
    out = []
    for path, rule, err in compiled_rules(rules_dir):
        if rule is None or rule.error:
            continue
        for exe in sorted(rule_target_exes(rule)):
            tool = exe[:-4] if exe.endswith(".exe") else exe
            if tool in models and models[tool]:
                out.append((path, rule.title or "", tool))
    return out


def _replay(profile, r):
    doc = {"command": r.original, "witness": r.witness, "trace": r.trace,
           "model": profile.replay_model()}
    if r.trace is None:
        return "NO TRACE"
    ok, why = replay.check(doc)
    return "CONFIRMED" if ok else f"REFUTED: {why}"


def run(task, timeout):
    path, title, tool = task
    rule = next(r for r in G["rules"][path] if (r.title or "") == title)
    profiles = G["models"][tool]
    rec = {"rule": os.path.basename(path), "title": title, "tool": tool, "profiles": []}
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(timeout)
    t0 = time.time()
    try:
        for p in profiles:
            pr = {"profile": p.index, "modelled": p.modelled()}
            for dom in uv.DOMAINS:
                r = uv.universal_robustness(rule, p, tool, domain=dom)
                d = {"verdict": r.verdict, "reason": r.reason, "valuations": r.valuations,
                     "seconds": r.seconds, "refinements": r.refinements,
                     "closed_terms": r.closed_terms, "imaged_terms": r.imaged_terms,
                     "concrete": r.concrete}
                if r.verdict == uv.EVADABLE:
                    d.update(original=r.original, witness=r.witness, replay=_replay(p, r),
                             mechanisms=mechanisms(r.trace or {"identity": True}))
                pr[dom] = d
            rec["profiles"].append(pr)
        evadable = any(pr[d]["verdict"] == uv.EVADABLE for pr in rec["profiles"] for d in uv.DOMAINS)
        if evadable:
            h = orp.harden(rule, profiles, tool)
            rec["hardening"] = {"p1": h.p1, "p1_solver": h.p1_solver, "p3": h.p3,
                                "overshoot_example": h.overshoot_example,
                                "counterexample": h.counterexample, "cex_kind": h.cex_kind,
                                "reason": h.reason,
                                "counterexample_original": h.counterexample_original,
                                "closed_terms": h.closed_terms, "imaged_terms": h.imaged_terms,
                                "overshoot_by_atom": {str(k): v for k, v in h.overshoot.items()},
                                "rewritten_atoms": h.rewritten_atoms, "seconds": h.seconds,
                                "yaml_bytes": len(h.yaml_text or "")}
            if h.doc is not None and G["benign"]:
                o = sum(matcher.evaluate(rule.doc, e) is True for e in G["benign"])
                n = sum(matcher.evaluate(h.doc, e) is True for e in G["benign"])
                rec["hardening"]["benign_hits"] = {"original": o, "hardened": n,
                                                   "events": len(G["benign"])}
                rec["hardening"]["yaml"] = h.yaml_text
    except _Timeout:
        rec["timeout"] = timeout
    except MemoryError:
        rec["error"] = f"MemoryError (limit {MEMORY_LIMIT // 1024 ** 3} GiB)"
    except Exception as e:  # recorded, never hidden
        rec["error"] = f"{type(e).__name__}: {e}"
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, signal.SIG_IGN)   # a late, already-delivered alarm
    rec["seconds"] = round(time.time() - t0, 2)
    return rec


def _run(args):
    return run(*args)


def summarise(recs):
    s = {"rule_tool_pairs": len(recs), "timeouts": sum("timeout" in r for r in recs),
         "errors": sum("error" in r for r in recs)}
    for dom in uv.DOMAINS:
        prof = Counter()
        pair = Counter()
        replays = Counter()
        mech = Counter()
        reasons = Counter()
        rules_ev = set()
        for r in recs:
            vs = [pr[dom]["verdict"] for pr in r["profiles"] if dom in pr]
            for pr in r["profiles"]:
                if dom not in pr:
                    continue
                d = pr[dom]
                prof[d["verdict"]] += 1
                if d["verdict"] == uv.EVADABLE:
                    replays[d["replay"].split(":")[0]] += 1
                    for m in d.get("mechanisms", []):
                        mech[m] += 1
                elif d["verdict"] == uv.UNDETERMINED:
                    reasons[(d["reason"] or "")[:70]] += 1
            if not vs or "timeout" in r or "error" in r:
                continue
            v = (uv.EVADABLE if uv.EVADABLE in vs else
                 uv.ROBUST if all(x == uv.ROBUST for x in vs) else uv.UNDETERMINED)
            pair[v] += 1
            if v == uv.EVADABLE:
                rules_ev.add(r["rule"])
        s[dom] = {"profile_verdicts": dict(prof), "pair_verdicts": dict(pair),
                  "unique_rules_evadable": len(rules_ev), "witness_replay": dict(replays),
                  "evadable_profiles_by_mechanism_in_trace": dict(mech),
                  "undetermined_reasons": dict(reasons.most_common(10))}
    hs = [r["hardening"] for r in recs if "hardening" in r]
    s["hardening"] = {
        "attempted": len(hs),
        "emitted": sum(h["reason"] is None or h["p1"] is not None for h in hs),
        "p1_proved": sum(h["p1"] is True for h in hs),
        "p3_proved": sum(h["p3"] is True for h in hs),
        "p1_and_p3_proved": sum(h["p1"] is True and h["p3"] is True for h in hs),
        "p3_refuted": sum(h["p3"] is False for h in hs),
        "p3_refuted_filter_entry": sum(h["p3"] is False and h.get("cex_kind") == "filter-entry" for h in hs),
        "p1_solver_confirmed": sum(h.get("p1_solver") is True for h in hs),
        "p1_solver_inconclusive": sum(h.get("p1_solver") is None and h["p1"] is not None for h in hs),
        "not_emitted_reasons": dict(Counter((h["reason"] or "")[:70] for h in hs
                                            if h["p1"] is None and h["reason"]).most_common(10)),
        "median_seconds": sorted(h["seconds"] for h in hs)[len(hs) // 2] if hs else None,
        "benign_original_hits": sum(h.get("benign_hits", {}).get("original", 0) for h in hs),
        "benign_hardened_hits": sum(h.get("benign_hits", {}).get("hardened", 0) for h in hs),
        "rules_with_new_benign_hits": sum(h.get("benign_hits", {}).get("hardened", 0) >
                                          h.get("benign_hits", {}).get("original", 0) for h in hs),
    }
    return s


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--rules", required=True)
    ap.add_argument("--models", required=True)
    ap.add_argument("--modifiers", choices=("all", "regular"), default="all",
                    help="'regular': only CharacterInsertion, OptionCharSubstitution, "
                         "QuoteInsertion and RandomCase (no Sed, no FilePathTransformer), as in the earlier evaluation")
    ap.add_argument("--benign")
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--only", default="")
    a = ap.parse_args(argv)
    if a.modifiers == "regular":
        af.ENABLED.clear()
        af.ENABLED.update(("CharacterInsertion", "OptionCharSubstitution", "QuoteInsertion", "RandomCase"))
    os.makedirs(a.out, exist_ok=True)
    ts = [t for t in tasks(a.models, a.rules) if a.only in t[0]]
    print(f"{len(ts)} rule-tool pairs", flush=True)
    t0 = time.time()
    recs = []
    out = os.path.join(a.out, "universal_records.jsonl")
    _load(a.models, a.rules, a.benign)
    ctx = mp.get_context("fork")
    with ctx.Pool(a.jobs, initializer=_init, maxtasksperchild=1) as pool, \
            open(out, "w", encoding="utf-8") as fh:
        for i, rec in enumerate(pool.imap_unordered(_run, [(t, a.timeout) for t in ts]), 1):
            recs.append(rec)
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            if i % 10 == 0:
                print(f"  {i}/{len(ts)} pairs, {time.time() - t0:.0f}s", flush=True)
    s = summarise(recs)
    s["modifiers"] = sorted(af.ENABLED)
    s["elapsed_s"] = round(time.time() - t0, 1)
    with open(os.path.join(a.out, "universal_summary.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=2)
    print(json.dumps(s, indent=2))


if __name__ == "__main__":
    main()
