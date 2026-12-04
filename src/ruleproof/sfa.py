"""Symbolic finite automata and transducers over RuleProof's CharSet alphabet.

Research extension (obfuscation-robustness); not part of the submitted system.

RuleProof decides emptiness of Boolean combinations of regular languages with its product
engine (:mod:`ruleproof.product`). To reason about an adversary who *rewrites* a string --
inserts ignored characters, adds quotation marks, substitutes homoglyphs, expands option
shorthands -- we additionally need the *image* of a regular language under a rational
relation. This module supplies exactly that and nothing more:

* :class:`SNFA` -- a nondeterministic automaton whose transitions are labelled with
  :class:`~ruleproof.charset.CharSet` predicates (a symbolic finite automaton), with epsilon
  moves; constructors, union, concatenation, star, intersection, determinisation and
  complement.
* :class:`SFT` -- a symbolic finite transducer. Each transition reads one character from an
  input guard (or nothing) and writes one of: the same character (``copy``), any character of a
  set (``set``), a fixed string (``str``, possibly empty), or the ECMAScript case flip of the
  input character (``flip``).
* :func:`image` -- the language ``T(L)`` for an SNFA ``L`` and an SFT ``T``; regular because
  rational relations preserve regularity.
* :func:`preimage_witness` -- for ``x`` in ``T(L)``, a concrete ``y`` in ``L`` with ``x`` in
  ``T(y)``; this turns an emptiness counterexample on the output side into a concrete
  (original, obfuscated) pair.

Every *decision* (emptiness, inclusion) is delegated to RuleProof's existing exact product
engine through :func:`to_rp_nfa`, so this module only *constructs* languages; it does not add a
second emptiness procedure to the trusted base.
"""
from __future__ import annotations

import bisect
from collections import deque
from typing import Iterable, Optional

from .charset import CharSet, MAXCP, elementary_reps
from . import product
from .regex import NFA

EMPTY = CharSet()
ANY = CharSet.any()


# ------------------------------------------------------------------------------------ CharSet
def cs_and(a: CharSet, b: CharSet) -> CharSet:
    out, i, j = [], 0, 0
    A, B = a.iv, b.iv
    while i < len(A) and j < len(B):
        lo = max(A[i][0], B[j][0])
        hi = min(A[i][1], B[j][1])
        if lo <= hi:
            out.append((lo, hi))
        if A[i][1] < B[j][1]:
            i += 1
        else:
            j += 1
    return CharSet(out)


def cs_minus(a: CharSet, b: CharSet) -> CharSet:
    return cs_and(a, b.complement())


def cs_or(*sets: CharSet) -> CharSet:
    iv = []
    for s in sets:
        iv.extend(s.iv)
    return CharSet(iv)


def cs_chars(s: str) -> CharSet:
    return CharSet.of(s)


def cs_size(a: CharSet) -> int:
    return sum(hi - lo + 1 for lo, hi in a.iv)


def cs_rep(a: CharSet, prefer: str = "") -> str:
    """A readable representative of a nonempty CharSet."""
    for c in prefer:
        if c in a:
            return c
    reps = elementary_reps([a])
    for r in reps:
        if r in a:
            return r
    return chr(a.iv[0][0])


def minterms(sets: Iterable[CharSet]) -> list:
    """Partition the alphabet into the coarsest CharSets on which every given set is constant.

    Returns a list of nonempty CharSets (each a union of elementary intervals that share the
    same membership signature). Characters in one minterm are indistinguishable by the sets."""
    sets = [s for s in sets if not s.is_empty()]
    cuts = {0, MAXCP + 1}
    for s in sets:
        for lo, hi in s.iv:
            cuts.add(lo)
            cuts.add(hi + 1)
    pts = sorted(cuts)
    groups = {}
    # signature of each elementary interval: tuple of membership bits
    ptrs = [0] * len(sets)
    for a, b in zip(pts, pts[1:]):
        sig = []
        for k, s in enumerate(sets):
            iv = s.iv
            p = ptrs[k]
            while p < len(iv) and iv[p][1] < a:
                p += 1
            ptrs[k] = p
            sig.append(p < len(iv) and iv[p][0] <= a)
        groups.setdefault(tuple(sig), []).append((a, b - 1))
    return [CharSet(v) for v in groups.values()]


# ---------------------------------------------------------------------------------------- SNFA
class SNFA:
    """Symbolic NFA: trans[s] = [(CharSet, t)], eps[s] = [t]; sets of start and final states."""
    __slots__ = ("trans", "eps", "start", "final")

    def __init__(self):
        self.trans, self.eps = [], []
        self.start, self.final = set(), set()

    def new(self) -> int:
        self.trans.append([])
        self.eps.append([])
        return len(self.trans) - 1

    def add(self, s: int, cs: CharSet, t: int):
        if not cs.is_empty():
            self.trans[s].append((cs, t))

    def add_eps(self, s: int, t: int):
        if s != t:
            self.eps[s].append(t)

    def __len__(self):
        return len(self.trans)

    def ntrans(self) -> int:
        return sum(len(r) for r in self.trans) + sum(len(r) for r in self.eps)

    # -- semantics
    def eclose(self, S) -> frozenset:
        seen = set(S)
        stack = list(S)
        while stack:
            u = stack.pop()
            for v in self.eps[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return frozenset(seen)

    def step(self, S, ch: str) -> frozenset:
        out = set()
        for s in S:
            for cs, t in self.trans[s]:
                if ch in cs:
                    out.add(t)
        return self.eclose(out)

    def accepts(self, x: str) -> bool:
        S = self.eclose(self.start)
        for ch in x:
            S = self.step(S, ch)
            if not S:
                return False
        return not self.final.isdisjoint(S)

    def charsets(self) -> list:
        return [cs for row in self.trans for cs, _ in row]

    # -- structure
    def copy_into(self, other: "SNFA") -> dict:
        """Append this automaton's states to ``other``; return old->new state map."""
        m = {}
        for s in range(len(self)):
            m[s] = other.new()
        for s in range(len(self)):
            for cs, t in self.trans[s]:
                other.trans[m[s]].append((cs, m[t]))
            for t in self.eps[s]:
                other.eps[m[s]].append(m[t])
        return m

    def trim(self) -> "SNFA":
        """Remove states not reachable from a start state or not co-reachable to a final state."""
        n = len(self)
        fwd = set(self.start)
        st = list(fwd)
        while st:
            u = st.pop()
            for _, v in self.trans[u]:
                if v not in fwd:
                    fwd.add(v); st.append(v)
            for v in self.eps[u]:
                if v not in fwd:
                    fwd.add(v); st.append(v)
        rev = [[] for _ in range(n)]
        for u in range(n):
            for _, v in self.trans[u]:
                rev[v].append(u)
            for v in self.eps[u]:
                rev[v].append(u)
        bwd = set(self.final)
        st = list(bwd)
        while st:
            u = st.pop()
            for v in rev[u]:
                if v not in bwd:
                    bwd.add(v); st.append(v)
        keep = sorted(fwd & bwd)
        out = SNFA()
        m = {}
        for s in keep:
            m[s] = out.new()
        for s in keep:
            for cs, t in self.trans[s]:
                if t in m:
                    out.trans[m[s]].append((cs, m[t]))
            for t in self.eps[s]:
                if t in m:
                    out.eps[m[s]].append(m[t])
        out.start = {m[s] for s in self.start if s in m}
        out.final = {m[s] for s in self.final if s in m}
        if not out.start:          # canonical empty automaton: one non-final start state
            out = SNFA()
            out.start = {out.new()}
        return out

    def is_empty(self) -> bool:
        return self.witness() is None

    def witness(self, prefer: str = "xaZ09_-. ") -> Optional[str]:
        """A shortest accepted string (BFS over states), or None if the language is empty."""
        start = self.eclose(self.start)
        par = {s: None for s in start}
        q = deque(start)
        while q:
            u = q.popleft()
            if u in self.final:
                out = []
                while par[u] is not None:
                    u, ch = par[u]
                    if ch:
                        out.append(ch)
                return "".join(reversed(out))
            for v in self.eps[u]:
                if v not in par:
                    par[v] = (u, "")
                    q.appendleft(v)
            for cs, v in self.trans[u]:
                if v not in par:
                    par[v] = (u, cs_rep(cs, prefer))
                    q.append(v)
        return None


# ------------------------------------------------------------------------------- constructors
def empty_lang() -> SNFA:
    m = SNFA()
    m.start = {m.new()}
    return m


def epsilon() -> SNFA:
    m = SNFA()
    s = m.new()
    m.start, m.final = {s}, {s}
    return m


def charset_lang(cs: CharSet) -> SNFA:
    m = SNFA()
    a, b = m.new(), m.new()
    m.add(a, cs, b)
    m.start, m.final = {a}, {b}
    return m


def seq(sets) -> SNFA:
    """Strings c1..cn with ci in sets[i]."""
    m = SNFA()
    cur = m.new()
    m.start = {cur}
    for cs in sets:
        nxt = m.new()
        m.add(cur, cs, nxt)
        cur = nxt
    m.final = {cur}
    return m


def literal(s: str) -> SNFA:
    return seq([CharSet.of(c) for c in s])


def literal_ci_ascii(s: str) -> SNFA:
    return seq([CharSet.of(c.lower() + c.upper()) if c.isascii() else CharSet.of(c) for c in s])


def any_string(alpha: CharSet = ANY) -> SNFA:
    m = SNFA()
    s = m.new()
    m.add(s, alpha, s)
    m.start, m.final = {s}, {s}
    return m


def concat(*ms: SNFA) -> SNFA:
    out = SNFA()
    prev_final = None
    for i, m in enumerate(ms):
        mp = m.copy_into(out)
        if i == 0:
            out.start = {mp[s] for s in m.start}
        else:
            for f in prev_final:
                for s in m.start:
                    out.add_eps(f, mp[s])
        prev_final = {mp[f] for f in m.final}
    if not ms:
        return epsilon()
    out.final = set(prev_final)
    return out


def union(*ms: SNFA) -> SNFA:
    out = SNFA()
    for m in ms:
        mp = m.copy_into(out)
        out.start |= {mp[s] for s in m.start}
        out.final |= {mp[f] for f in m.final}
    if not out.start:
        return empty_lang()
    return out


def star(m: SNFA) -> SNFA:
    out = SNFA()
    hub = out.new()
    mp = m.copy_into(out)
    for s in m.start:
        out.add_eps(hub, mp[s])
    for f in m.final:
        out.add_eps(mp[f], hub)
    out.start, out.final = {hub}, {hub}
    return out


def plus(m: SNFA) -> SNFA:
    return concat(m, star(m))


def opt(m: SNFA) -> SNFA:
    return union(epsilon(), m)


def contains(m: SNFA) -> SNFA:
    """Strings containing a factor in L(m)."""
    return concat(any_string(), m, any_string())


def remove_eps(m: SNFA) -> SNFA:
    out = SNFA()
    for _ in range(len(m)):
        out.new()
    closures = [m.eclose([s]) for s in range(len(m))]
    for s in range(len(m)):
        for u in closures[s]:
            for cs, t in m.trans[u]:
                out.trans[s].append((cs, t))
        if not m.final.isdisjoint(closures[s]):
            out.final.add(s)
    out.start = set(m.start)
    return out.trim()


def intersect(a: SNFA, b: SNFA) -> SNFA:
    """Product automaton for L(a) & L(b)."""
    a, b = remove_eps(a), remove_eps(b)
    out = SNFA()
    ids = {}
    q = deque()

    def sid(p):
        i = ids.get(p)
        if i is None:
            i = ids[p] = out.new()
            q.append(p)
        return i
    for s in a.start:
        for t in b.start:
            out.start.add(sid((s, t)))
    while q:
        s, t = q.popleft()
        u = ids[(s, t)]
        if s in a.final and t in b.final:
            out.final.add(u)
        for cs1, s2 in a.trans[s]:
            for cs2, t2 in b.trans[t]:
                c = cs_and(cs1, cs2)
                if not c.is_empty():
                    out.trans[u].append((c, sid((s2, t2))))
    return out.trim()


def _bisim_quotient(m: SNFA) -> SNFA:
    """Quotient of an epsilon-free SNFA by its coarsest forward bisimulation (states with the
    same finality and, per label, transitions into the same classes). Language-preserving."""
    n = len(m)
    first = {}
    cls = [first.setdefault(s in m.final, len(first)) for s in range(n)]
    k = len(first)
    while True:
        sig = {}
        new = []
        for s in range(n):
            per = {}
            for cs, t in m.trans[s]:
                per.setdefault(cls[t], []).append(cs)
            key = (cls[s], frozenset((tc, cs_or(*css)) for tc, css in per.items()))
            new.append(sig.setdefault(key, len(sig)))
        if len(sig) == k:
            break
        cls, k = new, len(sig)
    out = SNFA()
    for _ in range(k):
        out.new()
    seen = set()
    for s in range(n):
        c = cls[s]
        if s in m.final:
            out.final.add(c)
        if c in seen:
            continue
        seen.add(c)
        merged = {}
        for cs, t in m.trans[s]:
            merged.setdefault(cls[t], []).append(cs)
        for tc, css in merged.items():
            out.trans[c].append((cs_or(*css), tc))
    out.start = {cls[s] for s in m.start}
    return out


def _reverse(m: SNFA) -> SNFA:
    out = SNFA()
    for _ in range(len(m)):
        out.new()
    for s in range(len(m)):
        for cs, t in m.trans[s]:
            out.trans[t].append((cs, s))
    out.start, out.final = set(m.final), set(m.start)
    return out


def reduce(m: SNFA, rounds: int = 2) -> SNFA:
    """Smaller SNFA for the same language, without determinising: epsilon removal, trimming,
    and alternating forward and backward bisimulation quotients."""
    m = remove_eps(m)
    for _ in range(rounds):
        n0 = len(m)
        m = _bisim_quotient(m)
        m = _reverse(_bisim_quotient(_reverse(m))).trim()
        if len(m) == n0:
            break
    return m


def determinize(m: SNFA) -> SNFA:
    """Complete DFA (as an SNFA with one start state and a deterministic, total transition
    relation). Labels are minterms of the automaton's CharSets."""
    m = remove_eps(m)
    parts = minterms(m.charsets())
    if not parts:
        parts = [ANY]
    out = SNFA()
    ids = {}
    q = deque()

    def sid(S):
        i = ids.get(S)
        if i is None:
            i = ids[S] = out.new()
            q.append(S)
        return i
    out.start = {sid(frozenset(m.start))}
    while q:
        S = q.popleft()
        u = ids[S]
        if not m.final.isdisjoint(S):
            out.final.add(u)
        targets = {}
        for p in parts:
            rep = chr(p.iv[0][0])
            T = frozenset(t for s in S for cs, t in m.trans[s] if rep in cs)
            targets.setdefault(T, []).append(p)
        for T, ps in targets.items():
            out.trans[u].append((cs_or(*ps), sid(T)))
    return out


def minimize(m: SNFA) -> SNFA:
    """Minimal complete DFA for L(m) (Moore partition refinement over the global minterms).
    Returned as an SNFA whose transitions are deterministic and total; dead states are kept
    only as needed for totality (one sink at most)."""
    d = determinize(m)
    n = len(d)
    parts = minterms(d.charsets()) or [ANY]
    reps = [chr(p.iv[0][0]) for p in parts]
    delta = []
    for s in range(n):
        row = []
        for r in reps:
            tgt = None
            for cs, t in d.trans[s]:
                if r in cs:
                    tgt = t
                    break
            row.append(tgt)
        delta.append(row)
    first = {}
    cls = [first.setdefault(s in d.final, len(first)) for s in range(n)]   # dense class ids
    nclass = len(first)
    while True:
        sig = {}
        new = []
        for s in range(n):
            key = (cls[s],) + tuple(-1 if t is None else cls[t] for t in delta[s])
            new.append(sig.setdefault(key, len(sig)))
        if len(sig) == nclass:
            break
        cls, nclass = new, len(sig)
    out = SNFA()
    for _ in range(nclass):
        out.new()
    done = set()
    for s in range(n):
        c = cls[s]
        if c in done:
            continue
        done.add(c)
        if s in d.final:
            out.final.add(c)
        grouped = {}
        for p, t in zip(parts, delta[s]):
            if t is not None:
                grouped.setdefault(cls[t], []).append(p)
        for tc, ps in grouped.items():
            out.trans[c].append((cs_or(*ps), tc))
    out.start = {cls[next(iter(d.start))]}
    return out


def complement(m: SNFA) -> SNFA:
    d = determinize(m)
    d.final = set(range(len(d))) - d.final
    return d


def difference(a: SNFA, b: SNFA) -> SNFA:
    return intersect(a, complement(b))


def random_word(m: SNFA, rnd, max_len: int = 400, stop: float = 0.15,
                tries: int = 50) -> Optional[str]:
    """A word of L(m) drawn by a random walk (each transition and each character of its label
    uniformly; at a final state the walk stops with probability ``stop``), or None."""
    m = remove_eps(m).trim()
    if not m.start or not m.final:
        return None
    for _ in range(tries):
        s = rnd.choice(sorted(m.start))
        out = []
        while len(out) <= max_len:
            moves = m.trans[s]
            if s in m.final and (not moves or rnd.random() < stop):
                return "".join(out)
            if not moves:
                break
            cs, t = rnd.choice(moves)
            lo, hi = rnd.choice(cs.iv)
            out.append(chr(rnd.randint(lo, hi)))
            s = t
    return None


def shortest_word(m: SNFA, prefer: str = "xaZ09_-. ") -> Optional[str]:
    """A shortest word of L(m) (breadth-first over the symbolic automaton), or None."""
    m = remove_eps(m)
    parent = {s: None for s in m.start}
    q = deque(m.start)
    while q:
        s = q.popleft()
        if s in m.final:
            out = []
            while parent[s] is not None:
                s, ch = parent[s]
                out.append(ch)
            return "".join(reversed(out))
        for cs, t in m.trans[s]:
            if t not in parent and not cs.is_empty():
                parent[t] = (s, cs_rep(cs, prefer))
                q.append(t)
    return None


def included(a: SNFA, b: SNFA, max_dfa_states: int = 200_000):
    """Decide L(a) <= L(b) by a symbolic product of ``a`` (kept nondeterministic) with the
    complemented minimal DFA of ``b``. Suited to a large ``a`` and a small ``b``. Returns
    (True, None), (False, counterexample) or (None, reason)."""
    d = determinize(b)
    if len(d) > max_dfa_states:
        return None, f"budget: DFA of the including language exceeded {max_dfa_states} states"
    d = minimize(d)
    d.final = set(range(len(d))) - d.final
    w = shortest_word(intersect(a, d))
    return (True, None) if w is None else (False, w)


# -------------------------------------------------------------- bridge to RuleProof's engine
def from_rp_nfa(nfa: NFA) -> SNFA:
    """Exact conversion of a RuleProof regex NFA (with start/end-of-string assertions and the
    soft end-of-line of ``$`` before a final newline) into an assertion-free SNFA."""
    out = SNFA()
    n = len(nfa.trans)
    for _ in range(n):
        out.new()
    acc = nfa.accept
    for s in range(n):
        for cs, t in nfa.trans[s]:
            for u in nfa.closure({t}, False, False):
                out.trans[s].append((cs, u))
        if acc in nfa.closure({s}, False, True):
            out.final.add(s)
    # soft end of line: accept at "\n" + end of string
    fin = out.new()
    out.final.add(fin)
    nl = CharSet.of("\n")
    for s in range(n):
        if acc in nfa.closure({s}, False, False, True) and acc not in nfa.closure({s}, False, True):
            out.trans[s].append((nl, fin))
    # position 0: assertions that hold at the start of the string
    s0 = out.new()
    init = nfa.closure({nfa.start}, True, False)
    for u in init:
        for cs, t in nfa.trans[u]:
            for v in nfa.closure({t}, False, False):
                out.trans[s0].append((cs, v))
    if acc in nfa.closure({nfa.start}, True, True):
        out.final.add(s0)
    if acc in nfa.closure({nfa.start}, True, False, True) and acc not in nfa.closure({nfa.start}, True, True):
        out.trans[s0].append((nl, fin))
    out.start = {s0}
    return out.trim()


def to_rp_nfa(m: SNFA) -> NFA:
    """Assertion-free RuleProof NFA with the same language (single start, single accept)."""
    n = NFA()
    for _ in range(len(m)):
        n.new()
    for s in range(len(m)):
        for cs, t in m.trans[s]:
            n.trans[s].append((cs, t))
        for t in m.eps[s]:
            n.eps[s].append(t)
    start, acc = n.new(), n.new()
    for s in m.start:
        n.eps[start].append(s)
    for f in m.final:
        n.eps[f].append(acc)
    n.start, n.accept = start, acc
    return n


def search(pos, neg=(), max_states=200_000):
    """RuleProof's exact product engine on SNFAs: L(pos...) & ~L(neg...)."""
    return product.search([to_rp_nfa(p) for p in pos], [to_rp_nfa(x) for x in neg],
                          max_states=max_states)


def subset(a: SNFA, b: SNFA, max_states=200_000):
    """Decide L(a) <= L(b). Returns (True, None), (False, counterexample) or (None, reason)."""
    status, w = search([a], [b], max_states)
    if status == "UNSAT":
        return True, None
    if status == "SAT":
        return False, w
    return None, w


# ----------------------------------------------------------------------------------------- SFT
# ECMAScript single-code-unit case flip (ArgFuscator's RandomCase): lower-case characters
# become toUpperCase(c), everything else toLowerCase(c). The table is generated by
# scripts/gen_js_case_tables.js from Node's ECMAScript implementation and shipped as data.
_JS = None


def js_tables():
    global _JS
    if _JS is None:
        import json, os
        p = os.path.join(os.path.dirname(__file__), "data", "js_case_tables.json")
        with open(p, encoding="utf-8") as fh:
            raw = json.load(fh)
        _JS = {
            "flip": {int(k): v for k, v in raw["flip"].items()},
            "upper": {int(k): v for k, v in raw["upper"].items()},
            "lower": {int(k): v for k, v in raw["lower"].items()},
            "unicode": raw.get("unicode"),
        }
        inv = {}
        for k, v in _JS["flip"].items():
            inv.setdefault(v, []).append(k)
        _JS["flip_inv"] = inv
    return _JS


def flip_char(c: str) -> str:
    return js_tables()["flip"].get(ord(c), c)


def flip_image(cs: CharSet):
    """Image of a CharSet under the JS case flip, split into the single-character part (a
    CharSet) and the characters whose flip is a multi-character string."""
    key = tuple(cs.iv)
    hit = _FLIP_CACHE.get(key)
    if hit is None:
        hit = _FLIP_CACHE[key] = _flip_image(cs)
    return hit


_FLIP_CACHE = {}
_FLIP_KEYS = None


def _flip_image(cs: CharSet):
    global _FLIP_KEYS
    t = js_tables()["flip"]
    if _FLIP_KEYS is None:
        _FLIP_KEYS = sorted(t)
    moved_single, multi = [], []
    changed = []
    keys = []
    for lo, hi in cs.iv:
        i = bisect.bisect_left(_FLIP_KEYS, lo)
        j = bisect.bisect_right(_FLIP_KEYS, hi)
        keys.extend(_FLIP_KEYS[i:j])
    for k in keys:
        v = t[k]
        changed.append(k)
        if len(v) == 1:
            moved_single.append(ord(v))
        else:
            multi.append((chr(k), v))
    fixed = cs_minus(cs, CharSet([(k, k) for k in changed]))
    return cs_or(fixed, CharSet([(x, x) for x in moved_single])), multi


class SFT:
    """Symbolic finite transducer.

    trans[s] = [(guard, out, t)] where guard is a CharSet (consume one input character in it)
    or None (consume nothing); out is one of ("copy",), ("set", CharSet), ("str", string),
    ("flip",). ("copy",) and ("flip",) require a guard."""
    __slots__ = ("trans", "start", "final")

    def __init__(self):
        self.trans = []
        self.start, self.final = set(), set()

    def new(self) -> int:
        self.trans.append([])
        return len(self.trans) - 1

    def add(self, s, guard, out, t):
        if guard is not None and guard.is_empty():
            return
        if out[0] in ("copy", "flip"):
            assert guard is not None
        if out[0] == "set" and out[1].is_empty():
            return
        self.trans[s].append((guard, out, t))

    def __len__(self):
        return len(self.trans)

    # convenience
    def copy_loop(self, s, guard=ANY):
        self.add(s, guard, ("copy",), s)

    @staticmethod
    def identity(alpha: CharSet = ANY) -> "SFT":
        t = SFT()
        s = t.new()
        t.copy_loop(s, alpha)
        t.start, t.final = {s}, {s}
        return t


def _out_snfa_edges(out, cs, emit):
    """Emit output edges for a matched input set ``cs`` under output op ``out``.
    ``emit`` is called as emit(label) with label a CharSet, a string (possibly empty)."""
    kind = out[0]
    if kind == "copy":
        emit(cs)
    elif kind == "set":
        emit(out[1])
    elif kind == "str":
        emit(out[1])
    elif kind == "flip":
        single, multi = flip_image(cs)
        if not single.is_empty():
            emit(single)
        for _, s in multi:
            emit(s)
    else:
        raise ValueError(kind)


def image(m: SNFA, T: SFT, multi_flip: str = "exact") -> SNFA:
    """SNFA for T(L(m)).

    ``multi_flip`` controls the case-flip outputs that are several characters long (``ß`` ->
    ``SS``; at most three). "exact" spells each one; "over" replaces all of them, into a target
    state, by one shared gadget accepting any two or three characters drawn from those outputs --
    a sound over-approximation that keeps whole-language images small."""
    m = remove_eps(m)
    out = SNFA()
    ids = {}
    q = deque()
    gadgets = {}
    multi_chars = None
    if multi_flip == "over":
        multi_chars = CharSet.of("".join(v for v in js_tables()["flip"].values() if len(v) > 1))

    def gadget(v):
        g = gadgets.get(v)
        if g is None:
            a, b = out.new(), out.new()
            out.add(a, multi_chars, v)
            out.add(a, multi_chars, b)
            out.add(b, multi_chars, v)
            g = gadgets[v] = a
        return g

    def sid(p):
        i = ids.get(p)
        if i is None:
            i = ids[p] = out.new()
            q.append(p)
        return i

    def edge(u, label, v):
        if isinstance(label, CharSet):
            out.add(u, label, v)
        elif label == "":
            out.add_eps(u, v)
        else:
            cur = u
            for k, ch in enumerate(label):
                nxt = v if k == len(label) - 1 else out.new()
                out.add(cur, CharSet.of(ch), nxt)
                cur = nxt
    for s in m.start:
        for t in T.start:
            out.start.add(sid((s, t)))
    while q:
        s, t = q.popleft()
        u = ids[(s, t)]
        if s in m.final and t in T.final:
            out.final.add(u)
        for guard, o, t2 in T.trans[t]:
            if guard is None:
                v = sid((s, t2))
                if o[0] == "set":
                    out.add(u, o[1], v)
                elif o[0] == "str":
                    edge(u, o[1], v)
                else:
                    raise ValueError("epsilon-input transition must write a set or a string")
                continue
            for cs, s2 in m.trans[s]:
                c = cs_and(cs, guard)
                if c.is_empty():
                    continue
                v = sid((s2, t2))
                if o[0] == "flip" and multi_chars is not None:
                    single, multi = flip_image(c)
                    if not single.is_empty():
                        out.add(u, single, v)
                    if multi:
                        out.add(u, CharSet.of("".join(ch for ch, _ in multi)), gadget(v))
                    continue
                _out_snfa_edges(o, c, lambda label: edge(u, label, v))
    return out.trim()


def preimage_witness(m: SNFA, T: SFT, x: str, prefer: str = "xaZ09_-. ") -> Optional[str]:
    """Some y in L(m) such that x is in T(y), or None. Breadth-first over (m-state, T-state,
    position in x); every move is checked against x exactly."""
    m = remove_eps(m)
    n = len(x)
    start = [(s, t, 0) for s in m.start for t in T.start]
    par = {p: None for p in start}
    q = deque(start)
    while q:
        cur = q.popleft()
        s, t, i = cur
        if i == n and s in m.final and t in T.final:
            out = []
            while par[cur] is not None:
                cur, ch = par[cur]
                out.append(ch)
            return "".join(reversed(out))

        def push(nxt, ch):
            if nxt not in par:
                par[nxt] = (cur, ch)
                q.append(nxt)
        for guard, o, t2 in T.trans[t]:
            kind = o[0]
            if guard is None:
                if kind == "set":
                    if i < n and x[i] in o[1]:
                        push((s, t2, i + 1), "")
                elif kind == "str":
                    if x.startswith(o[1], i):
                        push((s, t2, i + len(o[1])), "")
                continue
            for cs, s2 in m.trans[s]:
                c = cs_and(cs, guard)
                if c.is_empty():
                    continue
                if kind == "copy":
                    if i < n and x[i] in c:
                        push((s2, t2, i + 1), x[i])
                elif kind == "set":
                    if i < n and x[i] in o[1]:
                        push((s2, t2, i + 1), cs_rep(c, prefer))
                elif kind == "str":
                    if x.startswith(o[1], i):
                        push((s2, t2, i + len(o[1])), cs_rep(c, prefer))
                elif kind == "flip":
                    if i < n:
                        tab = js_tables()
                        # input characters whose flip is a prefix of x[i:]
                        cands = [x[i]] if flip_char(x[i]) == x[i] else []
                        cands += [chr(k) for k in tab["flip_inv"].get(x[i], [])]
                        for ch in cands:
                            if ch in c and flip_char(ch) == x[i]:
                                push((s2, t2, i + 1), ch)
                        for ch, f in flip_image(c)[1]:
                            if x.startswith(f, i):
                                push((s2, t2, i + len(f)), ch)
    return None


def compose_images(m: SNFA, transducers) -> list:
    """Successive images L0=m, L1=T1(L0), ...; returns the list [L0, L1, ..., Ln]."""
    out = [m]
    for T in transducers:
        out.append(image(out[-1], T))
    return out


def chain_preimage(langs: list, transducers, x: str) -> Optional[list]:
    """Given langs from compose_images and x in langs[-1], a chain [y0, y1, ..., yn=x] with
    y0 in L0 and y_{k+1} in T_{k+1}(y_k)."""
    chain = [x]
    cur = x
    for L, T in zip(reversed(langs[:-1]), reversed(list(transducers))):
        y = preimage_witness(L, T, cur)
        if y is None:
            return None
        chain.append(y)
        cur = y
    return list(reversed(chain))


def singleton(s: str) -> SNFA:
    return literal(s)


def enumerate_strings(m: SNFA, limit: int = 1000, max_len: int = 64) -> list:
    """Up to ``limit`` accepted strings (BFS order), using one representative per minterm.
    For tests only."""
    m = remove_eps(m)
    out = []
    q = deque((s, "") for s in m.start)
    seen = set()
    while q and len(out) < limit:
        s, w = q.popleft()
        if (s, w) in seen or len(w) > max_len:
            continue
        seen.add((s, w))
        if s in m.final:
            out.append(w)
        for cs, t in m.trans[s]:
            q.append((t, w + cs_rep(cs)))
    return out
