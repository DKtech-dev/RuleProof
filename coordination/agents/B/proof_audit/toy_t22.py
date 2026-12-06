"""Toy-alphabet check of the T22 reduction (manuscript §5.4 Theorem 3; FORMAL_CONTRACT §4).

Claim checked: for a regular expression r over {a, b} with ε ∈ L(r), and τ = insertion of any
number of arbitrary characters at any positions (D = Σ*), τ(L(r)) ⊆ L(r) iff L(r) = Σ*.
(For ε ∉ L(r) the reduction outputs a fixed non-robust instance; we also check that every r
with ε ∉ L(r) and L(r) ≠ ∅ ... is not needed by the proof and is only reported.)
Everything is decided exactly with automata written here (Thompson NFA, subset construction);
τ(L) is the NFA of L with a Σ self-loop added on every state (upward closure).
Random regexes: depth <= 4, operators union, concatenation, star, letters, ε, ∅.
Writes counts as JSON. A search that finds nothing is evidence, not proof.
"""
import json
import random
import sys

SIG = "ab"


def rand_re(rng, d):
    if d == 0 or rng.random() < 0.3:
        return rng.choice(["a", "b", "a", "b", "E", "0"])
    op = rng.choice(["|", ".", "*"])
    if op == "*":
        return ("*", rand_re(rng, d - 1))
    return (op, rand_re(rng, d - 1), rand_re(rng, d - 1))


class NFA:
    def __init__(self):
        self.n = 0
        self.eps = {}
        self.tr = {}

    def new(self):
        self.n += 1
        return self.n - 1

    def e(self, p, q):
        self.eps.setdefault(p, set()).add(q)

    def t(self, p, c, q):
        self.tr.setdefault((p, c), set()).add(q)


def thompson(r, A):
    s, f = A.new(), A.new()
    if r == "E":
        A.e(s, f)
    elif r == "0":
        pass
    elif isinstance(r, str):
        A.t(s, r, f)
    elif r[0] == "|":
        for sub in r[1:]:
            s1, f1 = thompson(sub, A)
            A.e(s, s1)
            A.e(f1, f)
    elif r[0] == ".":
        s1, f1 = thompson(r[1], A)
        s2, f2 = thompson(r[2], A)
        A.e(s, s1)
        A.e(f1, s2)
        A.e(f2, f)
    else:
        s1, f1 = thompson(r[1], A)
        A.e(s, s1)
        A.e(f1, f)
        A.e(s, f)
        A.e(f1, s1)
    return s, f


def close(A, Q):
    Q = set(Q)
    todo = list(Q)
    while todo:
        q = todo.pop()
        for q2 in A.eps.get(q, ()):
            if q2 not in Q:
                Q.add(q2)
                todo.append(q2)
    return frozenset(Q)


def post(A, Q, c, up):
    R = set()
    for q in Q:
        R |= A.tr.get((q, c), set())
        if up:
            R.add(q)            # Σ self-loop on every state: insertion of c
    return close(A, R)


def included(A1, s1, f1, up1, A2, s2, f2):
    """L(A1, with self-loops if up1) ⊆ L(A2): exact, by product with subset construction."""
    start = (close(A1, {s1}), close(A2, {s2}))
    seen, todo = {start}, [start]
    while todo:
        P, Q = todo.pop()
        if f1 in P and f2 not in Q:
            return False
        for c in SIG:
            n = (post(A1, P, c, up1), post(A2, Q, c, False))
            if n not in seen:
                seen.add(n)
                todo.append(n)
    return True


def universal(A, s, f):
    U = NFA()
    q = U.new()
    for c in SIG:
        U.t(q, c, q)
    return included(U, q, q, False, A, s, f)


def main():
    n, seed = int(sys.argv[1]), int(sys.argv[2])
    rng = random.Random(seed)
    res = {"instances": n, "eps_in_L": 0, "universal": 0, "robust": 0, "mismatch": 0,
           "eps_not_in_L": 0, "eps_not_in_L_robust": 0, "examples": []}
    for _ in range(n):
        r = rand_re(rng, 4)
        A = NFA()
        s, f = thompson(r, A)
        eps = f in close(A, {s})
        rob = included(A, s, f, True, A, s, f)
        if not eps:
            res["eps_not_in_L"] += 1
            res["eps_not_in_L_robust"] += rob
            continue
        res["eps_in_L"] += 1
        uni = universal(A, s, f)
        res["universal"] += uni
        res["robust"] += rob
        if uni != rob:
            res["mismatch"] += 1
            if len(res["examples"]) < 10:
                res["examples"].append(repr(r))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
