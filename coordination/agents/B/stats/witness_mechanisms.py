#!/usr/bin/env python3
"""WS-B3 extension (INBOX 2026-12-06 15:45): for every EVADABLE unit of the v3 universal records,
re-derive the generation trace of the RECORDED witness (ArgFuscatorProfile.explain, the same
call the experiment used; no new robustness decision is run) and report, as aggregates only:
  * the set of modifiers whose step changed a token (as exp_exact.mechanisms);
  * whether a RandomCase step needs a multi-character flip (a code point whose JS case flip in
    data/js_case_tables.json has length != 1), decided by an exact alignment of the step.
Unit-level rows go only to the private repo (argument --private-out).
Usage: python3 witness_mechanisms.py RECORDS MODELS_DIR PUBLIC_OUT_JSON PRIVATE_OUT_JSONL"""
import collections, json, os, signal, sys, time
ROOT = "/home/user/RuleProof"
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "experiments", "robustness"))
from ruleproof import argfuscator as af          # noqa: E402
from exp_exact import mechanisms                 # noqa: E402

FLIP = {chr(int(k)): v for k, v in
        json.load(open(os.path.join(ROOT, "src/ruleproof/data/js_case_tables.json")))["flip"].items()}

def single_char_case_ok(before, after):
    """Can `after` be produced from `before` by keeping or flipping each character, using
    only flips whose image is one character?  (Exact; the RandomCase SFT acts per char.)"""
    if len(before) != len(after):
        return False
    for b, a in zip(before, after):
        if a == b:
            continue
        f = FLIP.get(b)
        if f is None or len(f) != 1 or f != a:
            return False
    return True

def case_step_possible(before, after):
    """Same, allowing multi-character flips (sanity: must be True for every RandomCase step)."""
    n, m = len(before), len(after)
    R = [False] * (m + 1); R[0] = True
    for b in before:
        S = [False] * (m + 1)
        f = FLIP.get(b)
        for j in range(m + 1):
            if not R[j]:
                continue
            if j < m and after[j] == b:
                S[j + 1] = True
            if f is not None and after[j:j + len(f)] == f:
                S[j + len(f)] = True
        R = S
    return R[m]

class TO(Exception):
    pass

def _alarm(*_):
    raise TO()

def main(records, models_dir, pub_out, priv_out):
    models = af.load_models(models_dir)
    rows = []
    signal.signal(signal.SIGALRM, _alarm)
    for line in open(records):
        r = json.loads(line)
        for p in r["profiles"]:
            for dom in ("all", "trimmed"):
                d = p.get(dom)
                if not d or d.get("verdict") != "EVADABLE":
                    continue
                prof = next(q for q in models[r["tool"]] if q.index == p["profile"])
                row = {"rule": r["rule"], "title": r["title"], "tool": r["tool"],
                       "profile": p["profile"], "domain": dom, "recorded_mechanisms": d.get("mechanisms"),
                       "_o": d["original"], "_w": d["witness"]}
                t0 = time.time()
                signal.alarm(120)
                try:
                    tr = prof.explain(d["original"], d["witness"])
                    row["trace"] = "none" if tr is None else ("identity" if tr.get("identity") else "ok")
                except TO:
                    tr = None; row["trace"] = "timeout"
                except Exception as e:   # recorded, not hidden
                    tr = None; row["trace"] = "error: " + type(e).__name__
                finally:
                    signal.alarm(0)
                row["seconds"] = round(time.time() - t0, 2)
                if tr is not None and not tr.get("identity"):
                    row["mechanisms"] = mechanisms(tr)
                    steps = [(a, b) for t in tr["tokens"] for (nm, a, b) in t["steps"]
                             if nm == "RandomCase" and a != b]
                    row["case_steps"] = len(steps)
                    row["case_steps_inconsistent"] = sum(not case_step_possible(a, b) for a, b in steps)
                    row["multichar_flip"] = any(not single_char_case_ok(a, b) for a, b in steps)
                rows.append(row)
    with open(priv_out, "w") as f:
        for row in rows:
            f.write(json.dumps({k: v for k, v in row.items() if not k.startswith("_")},
                               ensure_ascii=False) + "\n")
    agg = {}
    for dom in ("all", "trimmed"):
        R = [x for x in rows if x["domain"] == dom]
        a = {"evadable_units": len(R),
             "rules": len({x["rule"] + "|" + x["title"] for x in R}),
             "trace": dict(collections.Counter(x["trace"] for x in R)),
             "recorded_mechanisms_match_rederived": sum(x.get("mechanisms") == x["recorded_mechanisms"]
                                                        for x in R if "mechanisms" in x)}
        T = [x for x in R if "mechanisms" in x]
        a["mechanism_set"] = {"+".join(k) or "(none)": v for k, v in
                              collections.Counter(tuple(x["mechanisms"]) for x in T).most_common()}
        a["mechanism_set_size"] = dict(sorted(collections.Counter(len(x["mechanisms"]) for x in T).items()))
        a["units_using_modifier"] = dict(collections.Counter(m for x in T for m in x["mechanisms"]).most_common())
        a["rules_with_a_single_modifier_witness"] = len({x["rule"] + "|" + x["title"] for x in T if len(x["mechanisms"]) == 1})
        a["random_case_steps_inconsistent"] = sum(x["case_steps_inconsistent"] for x in T)
        mc = [x for x in T if x["multichar_flip"]]
        a["witness_uses_multichar_flip"] = {"units": len(mc), "rules": len({x["rule"] + "|" + x["title"] for x in mc})}
        a["witness_without_multichar_flip"] = {"units": len(T) - len(mc),
                                               "rules": len({x["rule"] + "|" + x["title"] for x in T if not x["multichar_flip"]})}
        a["rules_all_of_whose_evadable_witnesses_use_multichar_flip"] = len(
            {x["rule"] + "|" + x["title"] for x in mc} - {x["rule"] + "|" + x["title"] for x in T if not x["multichar_flip"]})
        z = [x for x in T if not x["mechanisms"]]
        a["zero_modifier_witnesses_whitespace_only"] = sum(
            " ".join(x["_o"].split()) == " ".join(x["_w"].split()) for x in z)
        a["explain_seconds_max"] = max((x["seconds"] for x in R), default=0)
        agg[dom] = a
    json.dump(agg, open(pub_out, "w"), indent=1)
    print(json.dumps(agg, indent=1))

if __name__ == "__main__":
    main(*sys.argv[1:5])
