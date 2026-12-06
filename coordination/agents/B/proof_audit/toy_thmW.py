"""Toy-alphabet search for counterexamples to the paper proof of Theorem W (manuscript §5.3.1,
FORMAL_CONTRACT §3.3), by exhaustive enumeration. Written by account B; shares no code with the
repository. Alphabet {x, y, ^, z}; patterns over {x, y, ^, z, *, ?} (whole-string match).

Checks (each over all words of length <= N):
 1. Free-positions lemma (pb_free): for every formula f in the enumerated set and every word
    w in L(f), the set Brk(w) of positions where SOME single-character change leaves L(f) has
    |Brk(w)| <= size(f). (The lemma asserts a set F, |F| <= size(f), outside which every change
    stays in L(f); Brk(w) must be a subset of any such F.)
 2. Part (b) as used: if f accepts x ^(size+1) y, it accepts some x ^a z ^b y with
    a + b = size(f) (the word built by the proof), which is outside rho(L).
 3. Part (c) separating repairs M_w (m = |w|+1) for every w outside rho(L) with |w| <= 3:
    w not in M_w; rho(L) ∩ Σ^{<=N} ⊆ M_w; M_w closed under single caret insertion within
    length N (insertion of any number of carets is iterated single insertion).
 4. Part (a): rho(L) = L ∪ ins(L) equals Σ* x ^* y Σ* on all words of length <= N (ins computed
    by deleting carets: u ∈ ins(L) iff some caret-deletion of u is in L).
Formulas enumerated: single patterns of length <= 4; AND and OR of two patterns of length <= 2;
AND/OR of three patterns of length <= 1 plus all-star patterns.
A search that finds nothing is evidence, not proof (the theorem itself is proved in Coq).
"""
import itertools
import json
import re
import sys

import numpy as np

SIG = "xy^z"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 7

words = ["".join(t) for k in range(N + 1) for t in itertools.product(SIG, repeat=k)]
index = {w: i for i, w in enumerate(words)}
NW = len(words)
# MOD[i, p, c] = index of words[i] with position p changed to SIG[c]; -1 if p >= len
MOD = -np.ones((NW, N, len(SIG)), dtype=np.int64)
for i, w in enumerate(words):
    for p in range(len(w)):
        for c, ch in enumerate(SIG):
            MOD[i, p, c] = index[w[:p] + ch + w[p + 1:]]
LEN = np.array([len(w) for w in words])


def pat_re(p):
    return re.compile("".join(".*" if t == "*" else ("." if t == "?" else re.escape(t)) for t in p)
                      + r"\Z", re.S)


def lang(p):
    r = pat_re(p)
    return np.array([bool(r.match(w)) for w in words])


rho_re = re.compile(r".*x\^*y.*\Z", re.S)
RHO = np.array([bool(rho_re.match(w)) for w in words])


def check_free(f, size):
    """returns number of member words violating |Brk(w)| <= size"""
    ext = np.append(f, True)          # index -1 -> True (no change possible)
    changed = ext[MOD]                # NW x N x |SIG|
    broken = (~changed).any(axis=2)   # NW x N
    cnt = broken.sum(axis=1)
    return int(((cnt > size) & f).sum())


def overshoot_ok(f, size):
    w = "x" + "^" * (size + 1) + "y"
    if len(w) > N or not f[index[w]]:
        return True, False
    for a in range(size + 1):
        u = "x" + "^" * a + "z" + "^" * (size - a) + "y"
        if f[index[u]]:
            return True, True
    return False, True


res = {"N": N, "words": NW, "formulas": 0, "free_violations": 0, "overshoot_applicable": 0,
       "overshoot_failures": 0, "examples": []}
pats = {}
for k in range(5):
    for t in itertools.product(SIG + "*?", repeat=k):
        pats["".join(t)] = None
for p in pats:
    pats[p] = lang(p)


def visit(f, size, desc):
    res["formulas"] += 1
    v = check_free(f, size)
    if v:
        res["free_violations"] += v
        if len(res["examples"]) < 20:
            res["examples"].append(["free", desc])
    ok, app = overshoot_ok(f, size)
    res["overshoot_applicable"] += app
    if not ok:
        res["overshoot_failures"] += 1
        if len(res["examples"]) < 20:
            res["examples"].append(["overshoot", desc])


for p, L in pats.items():
    visit(L, len(p), p)
short = [p for p in pats if len(p) <= 2]
for p, q in itertools.combinations_with_replacement(short, 2):
    visit(pats[p] & pats[q], len(p) + len(q), f"{p} AND {q}")
    visit(pats[p] | pats[q], len(p) + len(q), f"{p} OR {q}")
one = [p for p in pats if len(p) <= 1]
for p, q, r in itertools.combinations_with_replacement(one, 3):
    for op1, op2 in itertools.product("&|", repeat=2):
        a = pats[p] & pats[q] if op1 == "&" else pats[p] | pats[q]
        f = a & pats[r] if op2 == "&" else a | pats[r]
        visit(f, len(p) + len(q) + len(r), f"({p} {op1} {q}) {op2} {r}")

# part (a): rho(L) = L ∪ ins(L) on words <= N
L_re = re.compile(r".*xy.*\Z", re.S)


def in_rho_def(u):
    carets = [i for i, ch in enumerate(u) if ch == "^"]
    for k in range(len(carets) + 1):
        for drop in itertools.combinations(carets, k):
            v = "".join(ch for i, ch in enumerate(u) if i not in drop)
            if L_re.match(v):
                return True
    return False


res["part_a_mismatches"] = sum(1 for u in words if in_rho_def(u) != bool(RHO[index[u]]))

# part (c): M_w
mw_fail = 0
checked = 0
for w in words:
    if len(w) > 3 or RHO[index[w]]:
        continue
    m = len(w) + 1
    M = np.zeros(NW, dtype=bool)
    for k in range(m):
        M |= lang("*x" + "^" * k + "y*") if len("*x" + "^" * k + "y*") <= 12 else False
    M |= np.array([bool(pat_re("*x" + "^" * m + "*y*").match(u)) for u in words])
    checked += 1
    bad = bool(M[index[w]]) or bool((RHO & ~M).any())
    for i, u in enumerate(words):        # closure under one caret insertion within length N
        if M[i] and len(u) < N:
            for p in range(len(u) + 1):
                if not M[index[u[:p] + "^" + u[p:]]]:
                    bad = True
                    break
        if bad:
            break
    mw_fail += bad
res["Mw_checked"] = checked
res["Mw_failures"] = mw_fail
print(json.dumps(res, indent=1))
