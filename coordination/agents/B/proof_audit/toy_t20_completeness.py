"""Toy-alphabet search for counterexamples to T20 (certificate completeness, FORMAL_CONTRACT §3.4).

Written by account B from the Coq definitions in formal/theories/Pcc.v (run, trun, moves,
check_stage, check_incl, union_nfa). It shares no code with the producer (src/ruleproof/pcert.py,
experiments/infinity/certify.py); it does use the extracted checker pcc/pcc-check, which is the
object under test.

For random small instances over a class alphabet of K classes:
  A: random NFA (epsilon and class-set edges); Ts: a chain of 1-2 random SFTs
     (epsilon/guarded input, outputs None / Set / Copy), as in Pcc.v.
  The "canonical" certificates of the completeness argument are built:
    stage: B = live part of the product, mu = identity on live configurations,
           dead = reachable configurations that cannot reach an accepting one;
    incl:  inv = all reachable (source state, epsilon-closed target set) pairs.
  Claims: robust (if true by exact decision), least (always true for H = A + last stage).
  Expectation under T20: every TRUE claim with its canonical certificate is VERIFIED.
  As a sanity check of the decision itself, a bounded brute force over words of length <= NB
  must agree with the exact inclusion decision whenever it finds a counterexample, and the
  canonical stage NFA must accept exactly the brute-force image on words of length <= NB.
  For FALSE robust claims the canonical (incomplete) certificate must be REJECTED.

Usage: python3 toy_t20_completeness.py PCC_CHECK N_INSTANCES SEED OUTDIR
"""
import itertools
import json
import os
import random
import subprocess
import sys

K = 3          # classes 0..K-1
NB = 5         # brute-force word length bound


def rand_iv(rng):
    lo = rng.randrange(K)
    hi = rng.randrange(lo, K)
    return [(lo, hi)]


def mem(x, iv):
    return any(lo <= x <= hi for lo, hi in iv)


def rand_nfa(rng, n):
    es = []
    for _ in range(rng.randint(1, 2 * n)):
        q, q2 = rng.randrange(n), rng.randrange(n)
        es.append((q, None if rng.random() < 0.2 else rand_iv(rng), q2))
    ini = rng.sample(range(n), rng.randint(1, min(2, n)))
    fin = rng.sample(range(n), rng.randint(1, n))
    return {"init": ini, "fin": fin, "es": es}


def rand_sft(rng, n):
    es = []
    for _ in range(rng.randint(1, 2 * n + 1)):
        t, t2 = rng.randrange(n), rng.randrange(n)
        g = None if rng.random() < 0.25 else rand_iv(rng)
        r = rng.random()
        o = ("N",) if r < 0.2 else (("S", rand_iv(rng)) if r < 0.5 else ("C",))
        es.append((t, g, o, t2))
    # identity loop at an initial/final state keeps images non-trivial
    es.append((0, [(0, K - 1)], ("C",), 0))
    return {"init": [0], "fin": rng.sample(range(n), rng.randint(1, n)) + [0], "es": es}


# ----------------------------------------------------------------- semantics (from Pcc.v)

def eclose(nfa, Q):
    Q = set(Q)
    todo = list(Q)
    while todo:
        q = todo.pop()
        for (a, l, b) in nfa["es"]:
            if a == q and l is None and b not in Q:
                Q.add(b)
                todo.append(b)
    return frozenset(Q)


def step(nfa, x, Q):
    return frozenset(b for (a, l, b) in nfa["es"] if a in Q and l is not None and mem(x, l))


def accepts(nfa, w):
    Q = eclose(nfa, nfa["init"])
    for x in w:
        Q = eclose(nfa, step(nfa, x, Q))
    return any(q in Q for q in nfa["fin"])


def moves(A, T, c):
    a, t = c
    out = []
    for (p, l, p2) in A["es"]:
        if p == a and l is None:
            out.append((None, (p2, t)))
    for (s, g, o, s2) in T["es"]:
        if s != t:
            continue
        if g is None:
            out.append(((o[1] if o[0] == "S" else None), (a, s2)))
        else:
            for (p, l, p2) in A["es"]:
                if p == a and l is not None:
                    J = [(max(g[0][0], l[0][0]), min(g[0][1], l[0][1]))]
                    if J[0][0] <= J[0][1]:
                        lab = None if o[0] == "N" else (o[1] if o[0] == "S" else J)
                        out.append((lab, (p2, s2)))
    return out


def img_contains(A, T, u):
    """u in T(L(A)), by search over (a, t, i) with the relational semantics of trun/run."""
    start = [((a, t), 0) for a in A["init"] for t in T["init"]]
    seen = set(start)
    todo = list(start)
    while todo:
        (c, i) = todo.pop()
        if i == len(u) and c[0] in A["fin"] and c[1] in T["fin"]:
            return True
        for (lab, c2) in moves(A, T, c):
            if lab is None:
                nxt = (c2, i)
            elif i < len(u) and mem(u[i], lab):
                nxt = (c2, i + 1)
            else:
                continue
            if nxt not in seen:
                seen.add(nxt)
                todo.append(nxt)
    return False


# ----------------------------------------------------------------- canonical certificates

def stage_cert(A, T):
    init = [(a, t) for a in A["init"] for t in T["init"]]
    reach, todo, succ = set(init), list(init), {}
    while todo:
        c = todo.pop()
        succ[c] = moves(A, T, c)
        for (_, c2) in succ[c]:
            if c2 not in reach:
                reach.add(c2)
                todo.append(c2)
    acc = {c for c in reach if c[0] in A["fin"] and c[1] in T["fin"]}
    live, changed = set(acc), True
    while changed:
        changed = False
        for c in reach:
            if c not in live and any(c2 in live for (_, c2) in succ[c]):
                live.add(c)
                changed = True
    idx = {c: i for i, c in enumerate(sorted(live))}
    es = []
    for c in live:
        for (lab, c2) in succ[c]:
            if c2 in live:
                es.append((idx[c], lab, idx[c2]))
    B = {"init": sorted({idx[c] for c in init if c in live}), "fin": sorted(idx[c] for c in acc),
         "es": es}
    mu = [(c[0], c[1], idx[c]) for c in sorted(live)]
    dead = sorted(reach - live)
    return B, mu, dead


def incl_cert(S, T):
    """all reachable (q, eclosed target set) pairs; returns (inv, holds)"""
    Q0 = eclose(T, T["init"])
    start = [(q, Q0) for q in S["init"]]
    seen, todo = set(start), list(start)
    holds = True
    while todo:
        (q, Q) = todo.pop()
        if q in S["fin"] and not any(f in Q for f in T["fin"]):
            holds = False
        for (a, l, b) in S["es"]:
            if a != q:
                continue
            if l is None:
                nxts = [(b, Q)]
            else:
                nxts = [(b, eclose(T, step(T, x, Q))) for x in range(K) if mem(x, l)]
            for n in nxts:
                if n not in seen:
                    seen.add(n)
                    todo.append(n)
    return sorted((q, sorted(Q)) for (q, Q) in seen), holds


def union_nfa(A, B):
    return {"init": [2 * q for q in A["init"]] + [2 * q + 1 for q in B["init"]],
            "fin": [2 * q for q in A["fin"]] + [2 * q + 1 for q in B["fin"]],
            "es": [(2 * a, l, 2 * b) for (a, l, b) in A["es"]] +
                  [(2 * a + 1, l, 2 * b + 1) for (a, l, b) in B["es"]]}


# ----------------------------------------------------------------- certificate text

def ivtxt(iv):
    return ",".join(f"{lo}-{hi}" for lo, hi in iv)


def nfa_txt(name, A, off=0):
    s = [f"nfa {name}", "i " + " ".join(str(q + off) for q in A["init"]),
         "f " + " ".join(str(q + off) for q in A["fin"])]
    for (a, l, b) in A["es"]:
        s.append(f"e {a + off} {'-' if l is None else ivtxt(l)} {b + off}")
    return s + ["end"]


def sft_txt(name, T):
    s = [f"sft {name}", "i " + " ".join(map(str, T["init"])), "f " + " ".join(map(str, T["fin"]))]
    for (t, g, o, t2) in T["es"]:
        os_ = "N" if o[0] == "N" else ("C" if o[0] == "C" else "S:" + ivtxt(o[1]))
        s.append(f"t {t} {'-' if g is None else ivtxt(g)} {os_} {t2}")
    return s + ["end"]


def inv_txt(name, inv, off=0):
    return [f"inv {name}"] + [" ".join(str(x + off) for x in [q] + Q) for (q, Q) in inv] + ["end"]


def header():
    return ["PCC 1", f"classes {K}", "class 0 0 99", "class 1 100 199", f"class 2 200 {0x10FFFF}"]


def run_check(chk, lines, path):
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    r = subprocess.run([chk, path], capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout.strip()


def main():
    chk, n, seed, outdir = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    os.makedirs(outdir, exist_ok=True)
    rng = random.Random(seed)
    tally = {"instances": 0, "robust_true": 0, "robust_true_verified": 0,
             "robust_false": 0, "robust_false_rejected": 0, "least_verified": 0,
             "stage_bruteforce_mismatch": 0, "nonempty_image_le_NB": 0, "robust_true_nonempty_image": 0, "decision_bruteforce_conflict": 0,
             "anomalies": []}
    words = [w for k in range(NB + 1) for w in itertools.product(range(K), repeat=k)]
    for i in range(n):
        A = rand_nfa(rng, rng.randint(1, 4))
        Ts = [rand_sft(rng, rng.randint(1, 3)) for _ in range(rng.randint(1, 2))]
        tally["instances"] += 1
        cur, stages = A, []
        for T in Ts:
            B, mu, dead = stage_cert(cur, T)
            for w in words:   # canonical stage NFA vs brute-force image
                if accepts(B, w) != img_contains(cur, T, w):
                    tally["stage_bruteforce_mismatch"] += 1
                    tally["anomalies"].append({"i": i, "kind": "stage", "w": list(w)})
                    break
            stages.append((T, B, mu, dead))
            cur = B
        last = cur
        lines = header() + nfa_txt("A", A)
        for j, (T, B, mu, dead) in enumerate(stages):
            lines += sft_txt(f"T{j}", T) + nfa_txt(f"B{j}", B)
            lines += [f"stage S{j} T{j} B{j}"] + [f"m {a} {t} {r}" for (a, t, r) in mu] + \
                     [f"d {a} {t}" for (a, t) in dead] + ["end"]
        snames = ",".join(f"S{j}" for j in range(len(stages)))
        # robust claim
        inv, holds = incl_cert(last, A)
        bf_cex = any(accepts(last, w) and not accepts(A, w) for w in words)
        if bf_cex and holds:
            tally["decision_bruteforce_conflict"] += 1
            tally["anomalies"].append({"i": i, "kind": "decision"})
        nonempty = any(accepts(last, w) for w in words)
        tally["nonempty_image_le_NB"] += nonempty
        rc, out = run_check(chk, lines + inv_txt("I", inv) + [f"claim robust A {snames} I"],
                            os.path.join(outdir, "cur_robust.pcc"))
        if holds:
            tally["robust_true_nonempty_image"] += nonempty
            tally["robust_true"] += 1
            if rc == 0:
                tally["robust_true_verified"] += 1
            else:
                tally["anomalies"].append({"i": i, "kind": "robust_true_not_verified", "out": out})
                run_check(chk, lines + inv_txt("I", inv) + [f"claim robust A {snames} I"],
                          os.path.join(outdir, f"anomaly_{i}.pcc"))
        else:
            tally["robust_false"] += 1
            if rc == 1:
                tally["robust_false_rejected"] += 1
            else:
                tally["anomalies"].append({"i": i, "kind": "robust_false_not_rejected", "out": out})
        # least claim: H = A + last (disjoint copy), always true
        off = 1 + max([q for (a, _, b) in A["es"] for q in (a, b)] + A["init"] + A["fin"])
        H = {"init": A["init"] + [q + off for q in last["init"]],
             "fin": A["fin"] + [q + off for q in last["fin"]],
             "es": A["es"] + [(a + off, l, b + off) for (a, l, b) in last["es"]]}
        inv1, h1 = incl_cert(A, H)
        inv3, h3 = incl_cert(last, H)
        inv5, h5 = incl_cert(H, union_nfa(A, last))
        if not (h1 and h3 and h5):
            tally["anomalies"].append({"i": i, "kind": "least_inclusion_false"})
        rc, out = run_check(chk, lines + nfa_txt("H", H) + inv_txt("I1", inv1) + inv_txt("I3", inv3)
                            + inv_txt("I5", inv5) + [f"claim least A H {snames} I1 I3 I5"],
                            os.path.join(outdir, "cur_least.pcc"))
        if rc == 0:
            tally["least_verified"] += 1
        else:
            tally["anomalies"].append({"i": i, "kind": "least_not_verified", "out": out})
    tally["anomalies"] = tally["anomalies"][:50]
    print(json.dumps(tally, indent=1))


if __name__ == "__main__":
    main()
