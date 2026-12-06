"""Account B (WS-B3, R33): per-rule covariates for the selection-bias comparison.

Usage: python3 r33_features.py RULEPROOF_REPO SIGMA_RULES_DIR UNIVERSAL_RECORDS OUT_JSONL

For every rule file named in the v3 universal records, parse it with RuleProof's (frozen,
read-only) Sigma loader and record: number of atoms, number of CommandLine atoms, number of
regex atoms, formula size, and the total Thompson-NFA state count of the CommandLine str/regex
atoms (atom_nfa; atoms it cannot build are counted as unsupported). The output contains rule
file names and stays in the private repository; only aggregates are published.
"""
import json
import os
import sys
from collections import Counter


def main():
    repo, rules_dir, recs, out = sys.argv[1:5]
    sys.path.insert(0, os.path.join(repo, "src"))
    from ruleproof import sigma, logic  # noqa: E402
    names = sorted({json.loads(l)["rule"] for l in open(recs)})
    index = {}
    for root, _, files in os.walk(rules_dir):
        for f in files:
            index.setdefault(f, os.path.join(root, f))
    with open(out, "w") as fo:
        for name in names:
            rec = {"rule": name}
            path = index.get(name)
            if path is None:
                rec["error"] = "not found"
                fo.write(json.dumps(rec) + "\n")
                continue
            rules = [r for r in sigma.load_rules(path) if r.ok]
            if not rules:
                rec["error"] = "no compiled rule"
                fo.write(json.dumps(rec) + "\n")
                continue
            r = rules[0]
            ats = list(logic.atoms(r.formula))
            cl = [a for a in ats if (a.field or "").lower() == "commandline"]
            states, unsup = 0, 0
            for a in cl:
                if a.kind in ("str", "regex"):
                    try:
                        states += len(sigma.atom_nfa(a).trans)
                    except Exception:
                        unsup += 1
                else:
                    unsup += 1
            rec.update({"atoms": len(ats), "cmdline_atoms": len(cl),
                        "regex_atoms": sum(1 for a in ats if a.kind == "regex"),
                        "fields": len({a.field for a in ats}),
                        "formula_size": logic.size(r.formula),
                        "cmdline_nfa_states": states, "cmdline_unsupported": unsup,
                        "kinds": dict(Counter(a.kind for a in ats))})
            fo.write(json.dumps(rec) + "\n")


if __name__ == "__main__":
    main()
