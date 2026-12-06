#!/usr/bin/env python3
"""WS-B5 (W4 of AI review 1): finite checks for the bounded-length and Boolean-closure
statements in THEOREM_W_BOUNDED.md.  Checks, not proofs: they test the constructions and
lemmas on small instances.  Alphabet: x, y, '^' (car), z; '?' and '*' are wildcards.
Size of a pattern = its length in tokens, '*' and '?' included (NoLeast.v `size`)."""
import itertools, random, re, json, sys

A = "xy^z"
def rx(p):  # glob pattern -> compiled regex, whole-string
    return re.compile("".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in p), re.S)
_cache = {}
def gm(p, w):
    r = _cache.get(p)
    if r is None:
        r = _cache[p] = rx(p)
    return r.fullmatch(w) is not None
RHO = re.compile(r".*x\^*y.*", re.S)
def rho(w): return RHO.fullmatch(w) is not None

# formulas: ('T',) ('F',) ('P',p) ('A',f,g) ('O',f,g) ('N',f)  (N only for Boolean closure)
def sem(f, w):
    t = f[0]
    if t == 'T': return True
    if t == 'F': return False
    if t == 'P': return gm(f[1], w)
    if t == 'A': return sem(f[1], w) and sem(f[2], w)
    if t == 'O': return sem(f[1], w) or sem(f[2], w)
    if t == 'N': return not sem(f[1], w)
def size(f):
    t = f[0]
    if t in 'TF': return 0
    if t == 'P': return len(f[1])
    if t == 'N': return size(f[1])
    return size(f[1]) + size(f[2])
def pats(f):
    if f[0] == 'P': yield f[1]
    elif f[0] in 'AON':
        for g in f[1:]: yield from pats(g)
def segments(p): return p.split("*")
def OR(fs):
    out = ('F',)
    for g in fs: out = ('O', out, g)
    return out

res = {}

# 1. Upper bound: U_N = OR_{k<K} "*x^k y*"  OR  ("*x^K*" AND "*^K y*"),  K = floor(N/2).
def U(N, K):
    return OR([('P', "*x" + "^" * k + "y*") for k in range(K)] +
              [('A', ('P', "*x" + "^" * K + "*"), ('P', "*" + "^" * K + "y*"))])
ub = {}
for N in range(2, 11):
    K = N // 2
    words = ("".join(t) for n in range(N + 1) for t in itertools.product(A, repeat=n))
    ok = all(sem(U(N, K), w) == rho(w) for w in words)
    bad = None
    if K >= 1:  # K-1 should fail (tightness of the parameter, not of the size)
        for n in range(N + 1):
            for t in itertools.product(A, repeat=n):
                w = "".join(t)
                if sem(U(N, K - 1), w) != rho(w): bad = w; break
            if bad: break
    ub[N] = {"K": K, "agrees_on_Sigma_le_N": ok, "size": size(U(N, K)),
             "K_minus_1_counterexample": bad}
res["upper_bound_exhaustive"] = ub

# 2. Lower-bound lemma, random test: if w_k in phi and no segment of phi has length k+2,
#    then w'_k = x^k z ^k y in phi.
random.seed(20261206)
def rand_seg(maxlen):
    return "".join(random.choice("xy^z??^^") for _ in range(random.randint(0, maxlen)))
def rand_pat():
    nseg = random.randint(1, 4)
    return "*".join(rand_seg(4) for _ in range(nseg))
def rand_f(d):
    if d == 0 or random.random() < 0.3:
        r = random.random()
        return ('P', rand_pat()) if r < 0.9 else (('T',) if r < 0.95 else ('F',))
    return (random.choice('AO'), rand_f(d - 1), rand_f(d - 1))
lemma = {}
for maxseg, maxk in [(4, 4), (7, 5)]:
    def rand_pat():
        return "*".join(rand_seg(maxseg) for _ in range(random.randint(1, 4)))
    tested = hyp = viol = 0
    for _ in range(200000):
        f = rand_f(3); k = random.randint(0, maxk)
        wk = "x" + "^" * k + "y"; wk2 = "x" + "^" * k + "z" + "^" * k + "y"
        tested += 1
        if not sem(f, wk): continue
        if any(len(s) == k + 2 for p in pats(f) for s in segments(p)): continue
        hyp += 1
        if not sem(f, wk2): viol += 1
    lemma["maxseg%d_maxk%d" % (maxseg, maxk)] = {"formulas": tested, "hypothesis_holds": hyp, "violations": viol}
res["lemma_random"] = lemma

# 3. Lower bound vs upper bound sizes.
def LB(N):  # sum_{k=0}^{K'} (k+2), K' = floor((N-3)/2)
    Kp = (N - 3) // 2
    return sum(k + 2 for k in range(Kp + 1)) if Kp >= 0 else 0
def UBs(N):
    K = N // 2
    return sum(k + 4 for k in range(K)) + 2 * (K + 3)
res["bounds"] = {N: {"LB": LB(N), "UB": UBs(N), "N2_over_8": N * N / 8}
                 for N in [10, 100, 1000, 32766]}

# 4. Boolean closure: u_n, v_n indistinguishable by every pattern of size <= n.
def P(c, m): return "^" * m + "".join(ch + "^" * m for ch in c)
bw = {}
for n in range(1, 7):
    m = n + 1
    alpha = "xzy" * n + "xy"; beta = "xzy" * n
    u, v = P(alpha, m), P(beta, m)
    assert rho(u) and not rho(v)
    diff = cnt = 0
    for L in range(n + 1):
        for t in itertools.product("xy^z?*", repeat=L):
            p = "".join(t); cnt += 1
            if gm(p, u) != gm(p, v): diff += 1
    bw[n] = {"m": m, "len_u": len(u), "len_v": len(v), "patterns": cnt, "distinguishing": diff}
res["boolean_closure_indistinguishable"] = bw
print(json.dumps(res, indent=1))
