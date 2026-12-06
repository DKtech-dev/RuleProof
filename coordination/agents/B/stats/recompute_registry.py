"""Account B (WS-B3): recompute the counts, rates and intervals that EXPERIMENT_REGISTRY.md and
the manuscript report, from the raw record files, with B's own code.

Usage: python3 recompute_registry.py PRIVATE_SCRATCH_OUT PUBLIC_REPO > out.json

PRIVATE_SCRATCH_OUT is the private evidence repository's scratch/out directory (records hold
third-party rule text, so they stay private); PUBLIC_REPO is the RuleProof checkout. Output is
aggregates only: no rule names, titles, witnesses or unit-level verdicts.

Clopper-Pearson: exact two-sided 95% interval, computed by bisection on the binomial CDF
(lgamma-based pmf, double precision), with the closed forms at x = 0 and x = n.
"""
import json
import math
import os
import statistics
import sys
from collections import Counter, defaultdict


# ---------- exact binomial / Clopper-Pearson ----------
def _logpmf(k, n, p):
    if p <= 0.0:
        return 0.0 if k == 0 else -math.inf
    if p >= 1.0:
        return 0.0 if k == n else -math.inf
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
            + k * math.log(p) + (n - k) * math.log1p(-p))


def binom_cdf(x, n, p):
    """P(X <= x)."""
    if x < 0:
        return 0.0
    if x >= n:
        return 1.0
    return min(1.0, sum(math.exp(_logpmf(k, n, p)) for k in range(0, x + 1)))


def _bisect(f, lo=0.0, hi=1.0, it=200):
    # f increasing in p, find root
    for _ in range(it):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(x, n, alpha=0.05):
    if n == 0:
        return (None, None)
    lo = 0.0 if x == 0 else (
        (alpha / 2) ** (1.0 / n) if x == n else
        _bisect(lambda p: (1.0 - binom_cdf(x - 1, n, p)) - (alpha / 2)))
    hi = 1.0 if x == n else (
        1.0 - (alpha / 2) ** (1.0 / n) if x == 0 else
        _bisect(lambda p: (alpha / 2) - binom_cdf(x, n, p)))
    return (lo, hi)


def rate(x, n):
    lo, hi = clopper_pearson(x, n)
    return {"x": x, "n": n, "pct": round(100.0 * x / n, 2) if n else None,
            "cp95_pct": [round(100 * lo, 2), round(100 * hi, 2)] if n else None}


def med_max(v):
    v = [x for x in v if x is not None]
    if not v:
        return None
    return {"n": len(v), "median": statistics.median(v), "max": max(v), "min": min(v)}


def jl(path):
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


# ---------- E0 ----------
VERDICTS = ["ROBUST", "EVADABLE", "UNDETERMINED", "TIMEOUT", "ERROR"]


def e0(out):
    runs = {"all10": "v3/universal", "six": "v3/universal_six", "regular": "v3/universal_regular"}
    res, units = {}, {}
    for name, d in runs.items():
        recs = jl(os.path.join(out, d, "universal_records.jsonl"))
        keys = [(r["rule"], r["tool"]) for r in recs]
        prof_hist = Counter(len(r["profiles"]) for r in recs)
        u = {}
        for r in recs:
            for p in r["profiles"]:
                for dom in ("trimmed", "all"):
                    u[(r["rule"], r["tool"], p["profile"], dom)] = p[dom]
        units[name] = u
        tab = {}
        pair = {}
        for dom in ("trimmed", "all"):
            c = Counter(v["verdict"] for k, v in u.items() if k[3] == dom)
            tab[dom] = {v: c.get(v, 0) for v in VERDICTS} | {"total": sum(c.values())}
            pc = Counter()
            for r in recs:
                vs = [p[dom]["verdict"] for p in r["profiles"]]
                if "EVADABLE" in vs:
                    pc["EVADABLE"] += 1
                elif all(v == "ROBUST" for v in vs):
                    pc["ROBUST"] += 1
                elif any(v in ("TIMEOUT", "ERROR") for v in vs):
                    pc["INCOMPLETE"] += 1
                else:
                    pc["UNDETERMINED"] += 1
            pair[dom] = dict(pc) | {"total": sum(pc.values())}
        errs = Counter()
        for k, v in u.items():
            if v["verdict"] == "ERROR":
                reason = str(v.get("reason") or "")
                cls = ("MemoryError" if "MemoryError" in reason else
                       "ValueError: null" if "ValueError: null" in reason else
                       "ValueError: unsup" if "unsup" in reason else "other")
                errs[(k[3], cls)] += 1
        res[name] = {"pairs": len(recs), "distinct_pairs": len(set(keys)),
                     "profiles_per_pair": dict(sorted(prof_hist.items())),
                     "units_per_domain": len(u) // 2, "unit_table": tab, "pair_table": pair,
                     "error_classes": {f"{a}|{b}": n for (a, b), n in sorted(errs.items())},
                     "error_unit_set_sha": None}
        if name == "all10":
            rep = Counter(str(v.get("replay")) for k, v in u.items()
                          if k[3] == "trimmed" and v["verdict"] == "EVADABLE")
            res[name]["evadable_trimmed_replay"] = dict(rep)
    # identical ERROR units across runs and domains
    err_sets = {n: {k[:3] for k, v in units[n].items() if v["verdict"] == "ERROR" and k[3] == d}
                for n in units for d in ("trimmed",)}
    err_sets_all = {n: {k[:3] for k, v in units[n].items() if v["verdict"] == "ERROR" and k[3] == "all"}
                    for n in units}
    res["error_units_identical_across_runs_and_domains"] = (
        len({frozenset(s) for s in list(err_sets.values()) + list(err_sets_all.values())}) == 1)
    # paired comparison
    comp = {}
    for weak in ("six", "regular"):
        for dom in ("trimmed", "all"):
            c = Counter()
            for k, v in units["all10"].items():
                if k[3] != dom:
                    continue
                a, b = v["verdict"], units[weak][k]["verdict"]
                c[(a, b)] += 1
            dec = {"ROBUST", "EVADABLE"}
            jd = sum(n for (a, b), n in c.items() if a in dec and b in dec)
            row = {"units": sum(c.values()), "jointly_decided": jd,
                   "R->R": c[("ROBUST", "ROBUST")], "E->E": c[("EVADABLE", "EVADABLE")],
                   "E(full)->R(weak)": c[("EVADABLE", "ROBUST")],
                   "R(full)->E(weak)": c[("ROBUST", "EVADABLE")]}
            if weak == "six" and dom == "trimmed":
                row["not_jointly_decided"] = {f"{a}/{b}": n for (a, b), n in sorted(c.items())
                                              if not (a in dec and b in dec)}
            comp[f"{weak}|{dom}"] = row
    res["paired_comparison"] = comp
    return res, units


def audit_a1(out):
    R = jl(os.path.join(out, "audit_a1/redecide_records.jsonl"))
    by_dom = Counter(r["key"][4] for r in R)
    return {"records": len(R), "by_domain": dict(by_dom),
            "same": sum(1 for r in R if r.get("same")),
            "verdicts": dict(Counter(r["verdict"] for r in R)),
            "seconds": med_max([r["seconds"] for r in R])}


def cert_file(path, mb=1e6):
    R = jl(path)
    v = Counter(r.get("verdict") for r in R)
    cert_units = [r for r in R if r.get("verdict") == "CERTIFIED"]
    groups = [g for r in cert_units for g in r["groups"]]
    return R, {"records": len(R), "verdicts": {str(k): n for k, n in v.items()},
               "certified": rate(v.get("CERTIFIED", 0), len(R)),
               "groups_in_certified_units": len(groups),
               "group_outcomes_in_certified_units": dict(Counter(g["outcome"] for g in groups)),
               "group_outcomes_all": dict(Counter(g["outcome"] for r in R for g in r.get("groups", []))),
               "unit_seconds": med_max([r.get("seconds") for r in cert_units]),
               "unit_seconds_all_records": med_max([r.get("seconds") for r in R]),
               "cert_MB": med_max([g["cert_bytes"] / mb for g in groups if g.get("cert_bytes")]),
               "check_s": med_max([g.get("check_s") for g in groups]),
               "error_records": sum(1 for r in R if "error" in r),
               "error_kinds": dict(Counter(str(r.get("error"))[:40] for r in R if "error" in r))}


def ratios(r1, r2):
    m1 = {tuple(r["key"]): r for r in r1}
    rb, rc = [], []
    for r in r2:
        a = m1.get(tuple(r["key"]))
        if not a or a.get("verdict") != "CERTIFIED" or r.get("verdict") != "CERTIFIED":
            continue
        for g1, g2 in zip(a["groups"], r["groups"]):
            if g1.get("cert_bytes") and g2.get("cert_bytes"):
                rb.append(g2["cert_bytes"] / g1["cert_bytes"])
            if g1.get("check_s") and g2.get("check_s"):
                rc.append(g2["check_s"] / g1["check_s"])
    return {"cert_bytes_ratio": med_max(rb), "check_s_ratio": med_max(rc)}


def e10(out):
    E = jl(os.path.join(out, "e10/first_token_records.jsonl"))
    res = {"records": len(E)}
    for dom in ("trimmed", "all"):
        c = Counter(e["outcome"] for e in E if e["key"][4] == dom)
        n = sum(c.values())
        flips = c.get("FLIPPED_EVADABLE", 0)
        res[dom] = {"units": n, "outcomes": dict(c), "flip_rate": rate(flips, n),
                    "still_robust_share": rate(c.get("STILL_ROBUST", 0), n)}
    rules_with_robust = {e["key"][0] for e in E}
    flip_rules = {e["key"][0] for e in E if e["outcome"] == "FLIPPED_EVADABLE"}
    res["rules_with_robust_unit"] = len(rules_with_robust)
    res["rules_with_flip"] = len(flip_rules)
    res["flips_by_tool_both_domains"] = dict(Counter(e["key"][2] for e in E
                                                     if e["outcome"] == "FLIPPED_EVADABLE").most_common())
    res["flips_by_tool_trimmed"] = dict(Counter(e["key"][2] for e in E
                                                if e["outcome"] == "FLIPPED_EVADABLE" and e["key"][4] == "trimmed").most_common())
    res["undetermined_seconds"] = sorted(round(e["seconds"]) for e in E if e["outcome"] == "UNDETERMINED")
    res["seconds"] = med_max([e["seconds"] for e in E])
    res["code_versions"] = dict(Counter(e.get("code_version") for e in E))
    return res, E


def crosscheck(path, keep=None):
    C = jl(path)
    res = Counter()
    contra = 0
    pairs = set()
    units = 0
    for r in C:
        for c in r["checks"]:
            if c.get("kind") != "robust":
                continue
            k = (r["rule"], r["tool"], c["profile"], c["domain"])
            if keep is not None and k not in keep:
                continue
            units += 1
            pairs.add((r["rule"], r["tool"]))
            if "error" in c:
                res["error:" + str(c["error"])[:20]] += 1
                continue
            res["checked"] += 1
            for kk, v in c["counts"].items():
                res[kk] += v
            contra += len(c.get("contradictions", []))
    return {"units": units, "pairs": len(pairs), "contradictions": contra} | dict(res)


def e1ii_table(R, E):
    e10o = {tuple(e["key"]): e["outcome"] for e in E}
    t = Counter()
    for r in R:
        v = r.get("verdict") or ("error:" + str(r.get("error"))[:30])
        t[(v, e10o.get(tuple(r["key"]), "missing"))] += 1
    return {f"{a} | {b}": n for (a, b), n in sorted(t.items())}


def least_v3(out):
    R = jl(os.path.join(out, "least_v3/least_records.jsonl"))
    g = [x for r in R for x in r.get("groups", [])]
    return {"records": len(R), "record_keys_with_error": sum(1 for r in R if "error" in r),
            "groups": len(g), "group_outcomes": dict(Counter(x.get("outcome") for x in g)),
            "hardened_contains_least": dict(Counter(str(x.get("hardened_contains_least")) for x in g)),
            "hardened_equals_least": dict(Counter(str(x.get("hardened_equals_least")) for x in g)),
            "least_closed": dict(Counter(str(x.get("least_closed"))[:40] for x in g))}


def main():
    out, repo = sys.argv[1], sys.argv[2]
    res = {}
    res["E0"], units = e0(out)
    res["A1"] = audit_a1(out)
    r1, res["E1_v3"] = cert_file(os.path.join(out, "cert_v3/robust_records.jsonl"))
    r1c, res["E1c"] = cert_file(os.path.join(out, "cert_v3_chars/robust_records.jsonl"))
    res["E1c_vs_E1_ratios"] = ratios(r1, r1c)
    res["E10"], E = e10(out)
    still = {(e["key"][0], e["key"][2], e["key"][3], e["key"][4]) for e in E if e["outcome"] == "STILL_ROBUST"}
    # key = [rule, title, tool, profile, domain]
    res["E10X_a"] = crosscheck(os.path.join(out, "v3/crosscheck/crosscheck_records.jsonl"), keep=still)
    res["E10X_a_all_robust_units"] = crosscheck(os.path.join(out, "v3/crosscheck/crosscheck_records.jsonl"))
    res["E10X_b"] = crosscheck(os.path.join(out, "e10x/crosscheck_records.jsonl"))
    rii, res["E1ii"] = cert_file(os.path.join(out, "e1ii/robust_records.jsonl"))
    res["E1ii"]["vs_E10"] = e1ii_table(rii, E)
    res["E1ii"]["certified_of_still_robust"] = rate(res["E1ii"]["verdicts"].get("CERTIFIED", 0),
                                                    res["E10"]["trimmed"]["outcomes"].get("STILL_ROBUST", 0))
    riic, res["E1ii_chars"] = cert_file(os.path.join(out, "e1ii_chars/robust_records.jsonl"))
    res["E1ii_chars"]["vs_E10"] = e1ii_table(riic, E)
    cs = json.load(open(os.path.join(repo, "experiments/infinity/data/certify_summary.json")))
    res["E1_prefix"] = {"unsound": rate(cs["robust"]["verdicts"]["UNSOUND?"], cs["robust"]["pairs"]),
                        "certified": rate(cs["robust"]["verdicts"]["CERTIFIED"], cs["robust"]["pairs"]),
                        "summary_cert_bytes": cs["robust"]["cert_bytes"],
                        "summary_check_s": cs["robust"]["check_s"]}
    b = json.load(open(os.path.join(repo, "experiments/infinity/data/backend_check.json")))
    res["E4_backend_check_json"] = {k: b[k] for k in ("hardened_rules", "regexes", "rules_fully_translated",
                                                      "translation_outcomes", "engine_compiled",
                                                      "engine_tested_strings", "pysigma_converted",
                                                      "engine_disagreements_vs_python_on_emitted",
                                                      "reference_python_ascii_vs_ruleproof_automaton")}
    res["E6A1_zero_fp_upper"] = {"n102": rate(0, 102), "n48_excluding_training_overlap": rate(0, 48)}
    res["E2_A_part_least_v3"] = least_v3(out)
    res["e11_records_present"] = len(jl(os.path.join(out, "e11/harden_scope2_records.jsonl")))
    # self-test of the CP implementation against closed forms
    res["cp_selftest"] = {"0/102_upper": round(1 - 0.025 ** (1 / 102), 6),
                          "impl": round(clopper_pearson(0, 102)[1], 6),
                          "257/257_lower": round(0.025 ** (1 / 257), 6),
                          "impl2": round(clopper_pearson(257, 257)[0], 6),
                          "interior_check_19_257": [round(v, 6) for v in clopper_pearson(19, 257)],
                          "tail_at_bounds": [round(1 - binom_cdf(18, 257, clopper_pearson(19, 257)[0]), 6),
                                             round(binom_cdf(19, 257, clopper_pearson(19, 257)[1]), 6)]}
    json.dump(res, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main()
