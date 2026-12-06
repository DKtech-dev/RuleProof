"""R36 test (account B): the extracted checker uses OCaml int for Coq nat. Every state number
and class bound accepted by the driver is < 2^40 (pcc/driver.ml, `nat`). This script takes random
toy instances (toy_t20_completeness.py), renames every NFA/SFT state by adding a large offset,
and checks that pcc-check returns the same verdict as for the unshifted certificate. With
offset OFF = 2^39 - 17, the least-repair automaton H (states of A plus a shifted copy) has states
close to 2^40, and union_nfa computes 2q+1 close to 2^41. A run with states >= 2^40 must be MALFORMED (exit 2).
A search that finds nothing is evidence for the bound argument in R36_BOUND.md, not proof.

Usage: python3 r36_shift_test.py PCC_CHECK N SEED OUTDIR
"""
import json
import os
import random
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toy_t20_completeness as t  # noqa: E402


def shift_nfa(A, o):
    return {"init": [q + o for q in A["init"]], "fin": [q + o for q in A["fin"]],
            "es": [(a + o, l, b + o) for (a, l, b) in A["es"]]}


def shift_sft(T, o):
    return {"init": [q + o for q in T["init"]], "fin": [q + o for q in T["fin"]],
            "es": [(a + o, g, out, b + o) for (a, g, out, b) in T["es"]]}


def cert(A, Ts):
    cur, lines, names = A, t.header() + t.nfa_txt("A", A), []
    for j, T in enumerate(Ts):
        B, mu, dead = t.stage_cert(cur, T)
        lines += t.sft_txt(f"T{j}", T) + t.nfa_txt(f"B{j}", B)
        lines += [f"stage S{j} T{j} B{j}"] + [f"m {a} {tt} {r}" for (a, tt, r) in mu] + \
                 [f"d {a} {tt}" for (a, tt) in dead] + ["end"]
        names.append(f"S{j}")
        cur = B
    inv, holds = t.incl_cert(cur, A)
    robust = lines + t.inv_txt("I", inv) + [f"claim robust A {','.join(names)} I"]
    off = 1 + max([q for (a, _, b) in A["es"] for q in (a, b)] + A["init"] + A["fin"])
    H = {"init": A["init"] + [q + off for q in cur["init"]],
         "fin": A["fin"] + [q + off for q in cur["fin"]],
         "es": A["es"] + [(a + off, l, b + off) for (a, l, b) in cur["es"]]}
    inv1, _ = t.incl_cert(A, H)
    inv3, _ = t.incl_cert(cur, H)
    inv5, _ = t.incl_cert(H, t.union_nfa(A, cur))
    least = lines + t.nfa_txt("H", H) + t.inv_txt("I1", inv1) + t.inv_txt("I3", inv3) + \
        t.inv_txt("I5", inv5) + [f"claim least A H {','.join(names)} I1 I3 I5"]
    return robust, least


def main():
    chk, n, seed, outdir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    os.makedirs(outdir, exist_ok=True)
    rng = random.Random(seed)
    res = {"instances": n, "same_verdict": 0, "different_verdict": 0, "malformed_at_2^40": 0,
           "not_malformed_at_2^40": 0, "verdicts": {}}
    for i in range(n):
        A = t.rand_nfa(rng, rng.randint(1, 4))
        Ts = [t.rand_sft(rng, rng.randint(1, 3)) for _ in range(rng.randint(1, 2))]
        off = (1 << 39) - 1 - 16   # H adds a second offset of at most 2^39 + 16 (stays < 2^40)
        for k in (0, 1):
            base = cert(A, Ts)[k]
            rc0, _ = t.run_check(chk, base, os.path.join(outdir, "base.pcc"))
            lines = cert(shift_nfa(A, off), [shift_sft(T, off) for T in Ts])[k]
            rc1, _ = t.run_check(chk, lines, os.path.join(outdir, "shift.pcc"))
            key = ("robust" if k == 0 else "least") + ":" + str(rc0) + "->" + str(rc1)
            res["verdicts"][key] = res["verdicts"].get(key, 0) + 1
            if rc0 == rc1:
                res["same_verdict"] += 1
            else:
                res["different_verdict"] += 1
        lines2 = cert(shift_nfa(A, 1 << 40), Ts)[0]
        rc2, _ = t.run_check(chk, lines2, os.path.join(outdir, "over.pcc"))
        if rc2 == 2:
            res["malformed_at_2^40"] += 1
        else:
            res["not_malformed_at_2^40"] += 1
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
