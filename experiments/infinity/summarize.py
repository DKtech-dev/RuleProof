"""Summaries of the INFINITY certification runs (E1, E2). Only counts, sizes and timings are
written; rule text and witness words (derived from third-party rules) stay out.

  python summarize.py --cert OUT/cert --least OUT/least_e2 --out experiments/infinity/data \
      --label "E1/E2 on pre-R2-3 OMEGA records (v2 partial)"
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import statistics


def _read(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def _dist(xs):
    xs = [x for x in xs if x is not None]
    if not xs:
        return None
    xs = sorted(xs)
    return {"n": len(xs), "min": xs[0], "median": statistics.median(xs), "max": xs[-1],
            "p90": xs[min(len(xs) - 1, int(0.9 * len(xs)))]}


def summarize_robust(recs):
    verdicts = collections.Counter()
    groups = collections.Counter()
    exact = collections.Counter()
    bytes_, check_s, chain_s, inv = [], [], [], []
    unsound = []
    for r in recs:
        verdicts[r.get("verdict") or ("error: " + str(r.get("error")).split(":")[0])] += 1
        for g in r.get("groups", []):
            groups[g.get("outcome", "?").split(" ")[0]] += 1
            if "exact" in g:
                exact[g["exact"]] += 1
            if str(g.get("outcome", "")).startswith("VERIFIED"):
                bytes_.append(g.get("cert_bytes"))
                check_s.append(g.get("check_s"))
                chain_s.append(g.get("chain_s"))
                inv.append(g.get("inv_entries"))
        if r.get("verdict") == "UNSOUND?":
            # rule identities of unsound verdicts are withheld (author decision 3: no external
            # disclosure yet); a short hash lets the private record be matched
            k = r.get("key") or []
            h = hashlib.sha256(str(k[0] if k else "").encode()).hexdigest()[:12]
            unsound.append({"rule_sha256_12": h, "tool": k[2] if len(k) > 2 else None,
                            "profile": k[3] if len(k) > 3 else None})
    return {"pairs": len(recs), "verdicts": dict(verdicts), "groups": dict(groups),
            "counterexample_recheck": dict(exact), "unsound_keys": unsound,
            "cert_bytes": _dist(bytes_), "check_s": _dist(check_s), "chain_s": _dist(chain_s),
            "inv_entries": _dist(inv)}


def omega_p3(records_path):
    """(rule, title, tool) -> OMEGA's P3 claim for its hardened rule (True, False or None)."""
    m = {}
    for r in _read(records_path) if records_path else []:
        m[(r["rule"], r["title"], r["tool"])] = (r.get("hardening") or {}).get("p3")
    return m


def summarize_least(recs, p3=None):
    """H4 (hardened contains least) is meaningful only where OMEGA claimed P3 for the hardened
    rule; where OMEGA itself reported P3 false, a miss is expected. Both are tallied apart."""
    p3 = p3 or {}
    by_p3 = collections.defaultdict(collections.Counter)
    out = collections.Counter()
    groups = collections.Counter()
    contains = collections.Counter()
    equals = collections.Counter()
    already = collections.Counter()
    closed = collections.Counter()
    sizes = collections.defaultdict(list)
    exp_len = []
    for r in recs:
        k = r.get("key") or [r.get("rule"), r.get("title"), r.get("tool")]
        claim = str(p3.get(tuple(k[:3]), "unknown"))
        if r.get("error"):
            out["error: " + str(r["error"]).split(":")[0]] += 1
            # completed steps of a pair that died later (E2 attempt 2 onward)
            gs = r.get("partial_groups", [])
            if gs:
                out["error, with completed steps"] += 1
        else:
            out["completed"] += 1
            gs = r.get("groups", [])
        if r.get("hardened_error"):
            out["hardened rule did not compile"] += 1
        for g in gs:
            if "step" in g:
                groups["step: " + g["step"]] += 1
            if "closure_budget" in g:
                closed["budget exceeded"] += 1
            groups[g.get("outcome", "?").split(" ")[0]] += 1
            for k in ("A_states", "image_states", "least_states", "cert_bytes", "build_s",
                      "check_s"):
                if k in g:
                    sizes[k].append(g[k])
            if "hardened_contains_least" in g:
                contains[g["hardened_contains_least"]] += 1
                by_p3["omega_p3=" + claim]["contains=" + str(g["hardened_contains_least"])] += 1
            if "hardened_equals_least" in g:
                equals[g["hardened_equals_least"]] += 1
            if "avoidable_expansion_len" in g:
                exp_len.append(g["avoidable_expansion_len"])
            if "already_robust_for_tau_plus" in g:
                already[g["already_robust_for_tau_plus"]] += 1
            if "least_closed" in g and g["least_closed"] is not None:
                closed[g["least_closed"]] += 1
            ref = g.get("closure_refutation")
            if ref is not None:
                if g.get("closure_refutation_outcome"):
                    closed["refuted (certificate: " + g["closure_refutation_outcome"] + ")"] += 1
                elif "budget" in ref:
                    closed["refutation sampling: budget"] += 1
                else:
                    closed["undecided: %d sampled words all inside" % ref.get("tested", 0)] += 1
    return {"pairs": len(recs), "outcomes": dict(out), "groups": dict(groups),
            "hardened_contains_least": {str(k): v for k, v in contains.items()},
            "hardened_contains_least_by_omega_p3": {k: dict(v) for k, v in by_p3.items()},
            "hardened_equals_least": {str(k): v for k, v in equals.items()},
            "group_already_robust_for_tau_plus": {str(k): v for k, v in already.items()},
            "least_closed_under_tau_plus": {str(k): v for k, v in closed.items()},
            "avoidable_expansion_witness_len": _dist(exp_len),
            **{k: _dist(v) for k, v in sizes.items()}}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cert", required=True)
    ap.add_argument("--least", default=None, help="directory of least_records.jsonl (E2)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    ap.add_argument("--records", default=None,
                    help="OMEGA universal_records.jsonl, to split H4 by OMEGA's P3 claim")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    s = {"label": a.label,
         "robust": summarize_robust(_read(os.path.join(a.cert, "robust_records.jsonl"))),
         "least": summarize_least(_read(os.path.join(a.least or a.cert, "least_records.jsonl")),
                                  omega_p3(a.records))}
    with open(os.path.join(a.out, "certify_summary.json"), "w") as fh:
        json.dump(s, fh, indent=1, sort_keys=True)
    print(json.dumps(s, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
