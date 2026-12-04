"""Certified obfuscation-hardening of Sigma rules (research extension).

Given a rule ``R`` and the ArgFuscator profiles of the tool it targets, synthesise a rule ``R'``
whose command-line atoms tolerate the generator's transformations, and establish *on the
emitted rule text* (compiled back by RuleProof):

P1  no detection is lost:      every event R matches, R' matches. Proved structurally -- every
                               widened atom occurs positively and its language includes the
                               original atom's (automata inclusion), and the condition is
                               monotone in positive atoms (formal/theories/Robust.v,
                               ``hardening_p1``) -- and re-checked by RuleProof's all-events
                               solver on ``R and not R'``.
P3  no evasion remains:        for every profile, every event R matches and every output x of
                               the generator on its command line, R' matches the event with x.
                               Reduced to one language inclusion per realised assignment of the
                               other atoms (``hardening_p3``), split into DNF terms, and decided
                               per literal (tau+(L(l)) <= L(l')) or, failing that, on the term's
                               joint image with exact confirmation of any counterexample.
P2  overshoot is measured:     a command R' accepts that is neither matched by R nor an output of
                               a matched command (a certified witness when one is found).

Synthesis is syntax-guided. Each command-line string atom that occurs *positively* (Sigma's
``contains``, ``startswith``, ``endswith``, exact, with wildcards, ``windash`` sets and
``cased``) becomes a regular-expression atom over the same parts in which every literal character
``c`` is replaced by the class of characters the generator can turn it into, and an *insertion
slot* -- any number of characters the generator can add -- follows every element:

    class(c)  = least set containing c, closed under Sigma's case folding and RandomCase's
                JavaScript flip, plus the option characters any profile substitutes if c is one
    slot      = characters CharacterInsertion inserts and '"' (QuoteInsertion), closed under the
                flip, widened to every character whose flip orbit avoids printable ASCII
    '"'       -> optional (QuoteInsertion's parity fix can delete an original '"')
    ' ' run   -> ' +' (the generator collapses separator runs)
    leading / trailing whitespace of the atom may vanish at the ends of the command (trim)

Atoms under a negation (filters) are kept as they are: widening them would lose detections. An
obfuscation that makes a command *enter* a filter is reported as a ``filter-entry``
counterexample to P3 rather than hidden. The output is an ordinary Sigma rule: one named
selection per atom and a parenthesised condition.
"""
from __future__ import annotations

import ast
import time
from dataclasses import dataclass, field
from typing import Optional

import yaml

from . import logic, sfa, sigma
from . import argfuscator as af
from . import argfuscator_global as ag
from . import universal as uv
from . import robustness as rb
from .charset import CharSet
from .solver import solve, Budget, SAT, UNSAT

TARGET = rb.DEFAULT_TARGET


@dataclass
class Adversary:
    """Character-level summary of a tool's profiles (union over its Windows profiles)."""
    inserted: CharSet
    quotes: bool
    option_chars: str
    random_case: bool

    @staticmethod
    def of(profiles):
        ins, q, opts, rc = CharSet(), False, set(), False
        for p in profiles:
            for name, params in p.ordered():
                if name not in af.MODELLED or af._probability(params) <= 0:
                    continue
                if name == "CharacterInsertion":
                    ins = sfa.cs_or(ins, CharSet.of("".join(params.get("Characters", []))))
                elif name == "QuoteInsertion":
                    q = True
                elif name == "OptionCharSubstitution":
                    opts |= set("".join(params.get("OutputOptionChars", [])))
                elif name == "RandomCase":
                    rc = True
        return Adversary(ins, q, "".join(sorted(opts)), rc)

    def slot(self, compact: bool = True) -> CharSet:
        """Characters the generator can insert, closed under RandomCase's flip (an inserted
        character can be flipped afterwards, and the hardened rule should be closed under the
        generator again: see ``verify``'s P4). ``compact`` adds every character whose flip
        orbit avoids printable ASCII, which keeps the emitted pattern short; completeness is
        unaffected, and the extra tolerance is measured as overshoot."""
        s = self.inserted
        if self.quotes:
            s = sfa.cs_or(s, CharSet.of('"'))
        if s.is_empty():
            return s
        if self.random_case:
            s = flip_closure(s)
        if compact:
            s = sfa.cs_or(s, _compact_extra())
        return s


def flip_closure(cs: CharSet) -> CharSet:
    """Least superset of ``cs`` closed under the JavaScript case flip (every character of a
    multi-character flip included)."""
    while True:
        single, multi = sfa.flip_image(cs)
        add = sfa.cs_or(single, *(CharSet.of(v) for _, v in multi))
        nxt = sfa.cs_or(cs, add)
        if nxt == cs:
            return cs
        cs = nxt


_EXTRA = None


def _compact_extra() -> CharSet:
    """Characters outside printable ASCII from which no sequence of case flips reaches
    printable ASCII (so adding them to a slot keeps the slot flip-closed)."""
    global _EXTRA
    if _EXTRA is None:
        t = sfa.js_tables()["flip"]
        pre = {}
        for k, v in t.items():
            for ch in v:
                pre.setdefault(ord(ch), []).append(k)
        bad = set(range(0x20, 0x7F))
        todo = list(bad)
        while todo:
            b = todo.pop()
            for k in pre.get(b, []):
                if k not in bad:
                    bad.add(k)
                    todo.append(k)
        cs = sfa.cs_minus(CharSet.any(), CharSet([(0x20, 0x7E)]))
        for b in sorted(bad):
            if b > 0x7E or b < 0x20:
                cs = sfa.cs_minus(cs, CharSet([(b, b)]))
        _EXTRA = cs
    return _EXTRA


# ----------------------------------------------------------------------------- regex emission
def _esc_char(cp: int) -> str:
    c = chr(cp)
    if c.isascii() and (c.isalnum() or c in "_,;'<>=!@#%&`~:"):
        return c
    if cp == 0x20:
        return "\\x20"
    if cp <= 0xFFFF:
        return f"\\u{cp:04x}"
    return f"\\U{cp:08x}"


def _class(cs: CharSet) -> str:
    """A regex character class for ``cs``; negated when that is shorter (the insertion slots
    are 'everything but a few printable characters')."""
    comp = sfa.cs_minus(CharSet.any(), cs)
    if comp.is_empty():
        return r"[\s\S]"
    if len(comp.iv) < len(cs.iv) or any(hi > 0xFFFF for _, hi in cs.iv):
        return "[^" + "".join(_esc_char(lo) if lo == hi else _esc_char(lo) + "-" + _esc_char(hi)
                              for lo, hi in comp.iv) + "]"
    ivs = list(cs.iv)
    if len(ivs) == 1 and ivs[0][0] == ivs[0][1]:
        c = chr(ivs[0][0])
        return _esc_char(ivs[0][0]) if (c.isascii() and (c.isalnum() or c in " _,;'<>=!@#%&`~:")) \
            else "[" + _esc_char(ivs[0][0]) + "]"
    out = []
    for lo, hi in ivs:
        out.append(_esc_char(lo) if lo == hi else _esc_char(lo) + "-" + _esc_char(hi))
    return "[" + "".join(out) + "]"


def char_class(c: str, cased: bool, adv: Adversary) -> CharSet:
    cs = CharSet.of(c)
    if not cased:
        cs = cs.casefold_closure()
    if adv.random_case:
        while True:                             # least class closed under the flip (and folding)
            single, multi = sfa.flip_image(cs)
            if multi:
                raise ValueError(f"multi-character case flip of {c!r} not supported in a class")
            nxt = sfa.cs_or(cs, single)
            if not cased:
                nxt = nxt.casefold_closure()
            if nxt == cs:
                break
            cs = nxt
    if c in adv.option_chars or (c in "-/" and adv.option_chars):
        cs = sfa.cs_or(cs, CharSet.of(adv.option_chars + "-/"))
    return cs


def tolerant_pattern(parts, cased: bool, adv: Adversary, compact: bool = True) -> str:
    """Regex (full match) for the tolerant image of a Sigma string atom's parts.

    Besides the per-character classes and insertion slots, two effects of the generator's
    re-spelling of a command are tolerated: a run of separators collapses to one, and
    whitespace that ends the matched text may coincide with the end of the command, which the
    generator trims (``String.prototype.trim``)."""
    slot = adv.slot(compact)
    s = slot_re = "(?:" + _class(slot) + ")*" if not slot.is_empty() else ""
    # A prefix (suffix) made only of '*' and whitespace literals can, when the whitespace
    # starts (ends) the command, be removed by the generator's trim: then the rest of the
    # pattern starts (ends) the command.
    def ws_or_star(p):
        return p[0] == "*" or (p[0] == "c" and p[1] in af.JS_TRIM)
    j = 0
    while j < len(parts) and ws_or_star(parts[j]):
        j += 1
    k = len(parts)
    while k > j and ws_or_star(parts[k - 1]):
        k -= 1
    lead = any(p[0] == "c" for p in parts[:j])
    trail = any(p[0] == "c" for p in parts[k:])

    def render(ps):
        out = []
        i = 0
        while i < len(ps):
            p = ps[i]
            if p[0] == "*":
                out.append(r"[\s\S]*")
            elif p[0] == "?":
                out.append(r"[\s\S]" + s)
            elif p[0] == "c" and p[1] == af.SEPARATION_CHAR:
                j = i
                while j < len(ps) and ps[j][0] == "c" and ps[j][1] == af.SEPARATION_CHAR:
                    j += 1
                out.append(" +" + s)               # a run of separators collapses to one
                i = j
                continue
            elif p[0] == "c" and p[1] == '"' and adv.quotes:
                out.append('"?' + s)               # the parity fix may delete an original quote
            elif p[0] == "c":
                out.append(_class(char_class(p[1], cased, adv)) + s)
            elif p[0] in ("set", "cls"):
                cs = p[1] if cased else p[1].casefold_closure()
                if any(ch in p[1] for ch in "-/"):
                    cs = sfa.cs_or(cs, CharSet.of(adv.option_chars + "-/"))
                out.append(_class(cs) + s)
            else:
                raise ValueError(f"unsupported part {p!r}")
            i += 1
        return "".join(out)
    pre, mid, post = render(parts[:j]), render(parts[j:k]), render(parts[k:])
    if lead and slot_re and pre.endswith(slot_re):
        # (pre)? slot mid: the whitespace (and what precedes it) may be gone, the slot stays
        head = "(?:" + pre[:-len(slot_re)] + ")?" + slot_re
    elif lead:
        head = "(?:" + pre + "|" + slot_re + ")"
    else:
        head = pre
    tail = "(?:" + post + ")?" if trail else post
    return r"\A" + head + mid + tail + r"\Z"


# ----------------------------------------------------------------------------- rule emission
def _key_value(atom):
    key, _, val = atom.text.partition(": ")
    return key, ast.literal_eval(val)


@dataclass
class Repair:
    rule: str
    tool: str
    doc: Optional[dict] = None
    yaml_text: Optional[str] = None
    p1: Optional[bool] = None               # no detection lost
    p3: Optional[bool] = None               # complete under every profile
    p2_tight: Optional[bool] = None         # False: a certified overshoot witness exists
    overshoot_example: Optional[str] = None
    counterexample: Optional[str] = None    # P3 failure
    cex_kind: Optional[str] = None          # "filter-entry" or "residual"
    counterexample_original: Optional[str] = None   # matched command it is generated from
    overshoot: dict = field(default_factory=dict)   # widened atom -> overshoot witness or None
    closed_terms: int = 0                   # DNF terms proved compositionally (per literal)
    literal_checks: list = field(default_factory=list)  # (profile, atom, polarity, closed?)
    imaged_terms: int = 0                   # DNF terms decided by their joint image
    rewritten_atoms: int = 0
    reason: Optional[str] = None
    seconds: float = 0.0
    details: list = field(default_factory=list)
    widened: list = field(default_factory=list)
    p1_solver: Optional[bool] = None        # P1 re-checked by the all-events solver


def harden(rule, profiles, tool, *, check=True, max_states=400_000) -> Repair:
    t0 = time.time()
    rep = Repair(rule.title or "", tool)
    adv = Adversary.of(profiles)
    names = {}
    sels = {}
    rewritten = 0

    def sel_for(atom_doc):
        key = repr(atom_doc)
        if key not in names:
            names[key] = f"s{len(names) + 1}"
            sels[names[key]] = atom_doc
        return names[key]

    widened = []                             # (original atom, emitted regex) pairs

    def emit(f, pos=True):
        nonlocal rewritten
        k = f[0]
        if k == "true":
            raise ValueError("constant true in condition")
        if k == "false":
            raise ValueError("constant false in condition")
        if k == "atom":
            a = f[1]
            if a.kind == "unsup":
                raise ValueError(f"unsupported atom: {a.text}")
            if pos and a.field == TARGET and a.kind == "str":
                # only positive occurrences are widened: widening an atom under a negation
                # (a filter) would lose detections
                parts, cased = a.payload
                pat = tolerant_pattern(parts, cased, adv)
                rewritten += 1
                widened.append((a, pat))
                return sel_for({f"{TARGET}|re": pat})
            key, val = _key_value(a)
            if a.field is None or key.startswith("keywords"):
                raise ValueError("keyword atoms are not re-emitted")
            return sel_for({key: val})
        if k == "not":
            return f"not {emit(f[1], not pos)}"
        if k in ("and", "or"):
            return "(" + f" {k} ".join(emit(x, pos) for x in f[1]) + ")"
        raise ValueError(k)
    try:
        cond = emit(rule.formula)
    except (ValueError, SyntaxError) as e:
        rep.reason = str(e)
        return _fin(rep, t0)
    rep.widened = widened
    doc = {
        "title": (rule.title or "") + " (obfuscation-hardened)",
        "status": "experimental",
        "description": f"Hardened by RuleProof against the ArgFuscator profiles of {tool}.",
        "logsource": rule.doc.get("logsource", {}),
        "detection": dict(sels, condition=cond),
        "level": rule.doc.get("level", "medium"),
    }
    rep.doc = doc
    rep.yaml_text = yaml.safe_dump(doc, sort_keys=False, allow_unicode=False, width=10_000)
    rep.rewritten_atoms = rewritten
    if check:
        verify(rule, rep, profiles, tool, max_states=max_states)
    return _fin(rep, t0)


def _drop_negated_target(f, pos=True):
    """f with every command-line atom under a negation replaced by false (filters dropped)."""
    k = f[0]
    if k == "atom":
        return f if (pos or f[1].field != TARGET) else (logic.FALSE if not pos else f)
    if k == "not":
        return logic.Not(_drop_negated_target(f[1], not pos))
    if k == "and":
        return logic.And(*[_drop_negated_target(x, pos) for x in f[1]])
    if k == "or":
        return logic.Or(*[_drop_negated_target(x, pos) for x in f[1]])
    return f


def _regex_language(pat):
    doc = {"title": "a", "logsource": {"product": "windows"},
           "detection": {"s": {f"{TARGET}|re": pat}, "condition": "s"}}
    r = compile_doc(doc)
    if r.error:
        raise ValueError(r.error)
    return uv.language(r.formula)


def compile_doc(doc):
    return sigma.compile_rule(yaml.safe_load(yaml.safe_dump(doc)))


def verify(rule, rep: Repair, profiles, tool, *, max_states=400_000):
    """Re-compile the emitted rule and establish P1, P3 and the P2 measure."""
    R2 = compile_doc(rep.doc)
    if R2.error:
        rep.reason = f"emitted rule does not compile: {R2.error}"
        return
    # P1, structurally: the emitted condition has the original's shape, every widened atom
    # occurs positively, and each widened atom includes the original atom's language; the
    # condition is monotone in its positive atoms, so R <= R'.
    p1 = True
    for a, pat in rep.widened:
        la = uv.language(("atom", a))
        lb = _regex_language(pat)
        ok, w = sfa.included(la, lb)
        if ok is not True:
            p1 = ok if ok is None else False
            rep.reason = rep.reason or f"P1: widened atom misses {w!r}"
    rep.p1 = p1
    # ... and re-checked by RuleProof's all-events solver on the compiled rule text
    res = solve(logic.And(rule.formula, logic.Not(R2.formula)), Budget(deadline=time.monotonic() + 30))
    rep.p1_solver = {UNSAT: True, SAT: False}.get(res.status)
    if rep.p1_solver is False:
        rep.p1 = False
    try:
        groups = uv.phi_groups(rule, TARGET, extra=(R2.formula,))
    except rb._Abstain as e:
        rep.reason = e.reason
        return
    p3, tight = True, True
    wide = {uv._ident(a): _regex_language(pat) for a, pat in rep.widened}
    for p in profiles:
        G = ag.GlobalModel.of(p, tool)
        lit_ok = {}

        def literal_ok(lit):
            """tau+(L(lit)) <= L(lit'), lit' the emitted literal (widened if positive)."""
            key = (uv._ident(lit[0]), lit[1])
            if key not in lit_ok:
                L = uv.language(uv.literal_formula(lit))
                out = wide.get(key[0]) if lit[1] else None
                if out is None:
                    out = L
                try:
                    img = uv.literal_image(G, lit)
                    ok, _ = sfa.included(img, out)
                except MemoryError:
                    img, ok = None, "memory"
                lit_ok[key] = ok is True
                rep.literal_checks.append((p.index, lit[0].text, lit[1], ok))
                if img is not None and lit[1] and key[0] in wide and rep.overshoot.get(key[0]) is None:
                    try:
                        rep.overshoot[key[0]] = overshoot_witness(L, out, [img])
                    except MemoryError:
                        rep.overshoot.setdefault(key[0], None)
            return lit_ok[key]

        for g in groups:
            phi, phi2 = g.phi, g.others[0]
            Lv2 = None                          # built only if some term needs it
            terms = uv.term_literals(phi)
            if terms is None:
                terms = [None]
            for term in terms:
                if term is not None and all(literal_ok(l) for l in term):
                    rep.closed_terms += 1
                    continue
                Lt = uv.language(uv.term_formula(term)) if term is not None else uv.language(phi)
                if not Lt.final:
                    continue
                if Lv2 is None:
                    Lv2 = uv.language(phi2)
                try:
                    ok, w, c = p3_term(G, p, Lt, Lv2)
                except MemoryError:
                    ok, w, c = None, "state explosion in the whole-language image", None
                rep.imaged_terms += 1
                if ok is False and g.event(rule) is None:
                    break                       # no event realises this group: vacuous
                if ok is False:
                    p3 = False
                    if rep.counterexample is None:
                        rep.counterexample, rep.counterexample_original = w, c
                        # filter entry: the output escapes only through an exclusion (a
                        # command-line atom under a negation) that the obfuscation made it match
                        unfiltered = uv.language(_drop_negated_target(phi2))
                        rep.cex_kind = "filter-entry" if unfiltered.accepts(w) else "residual"
                    break
                if ok is None:
                    if p3 is True:
                        p3 = None
                    rep.reason = rep.reason or f"P3 inconclusive: {w}"
    ws = [w for w in rep.overshoot.values() if w is not None]
    tight = False if ws else None
    rep.overshoot_example = ws[0] if ws else None
    rep.p3, rep.p2_tight = p3, tight


MAX_P3_REFINEMENTS = 4


def p3_term(G, profile, Lt, Lv2, langs=None):
    """Decide tau(Lt) <= Lv2 for the exact generator: (True, None, None), or (False, x, c)
    with x an exact generator output of the original c in Lt that Lv2 rejects, or
    (None, reason, None). tau+ counterexamples that are spurious for the exact generator are
    excluded (their original removed from Lt) and the check repeated."""
    L = Lt
    mf = "over"
    for _ in range(MAX_P3_REFINEMENTS + 2):
        if langs is None:
            langs = G.chain(L, multi_flip=mf)
        ok, x = sfa.included(langs[-1], Lv2)
        if ok is not False:
            return ok, x, None
        c = G.preimage(L, langs, x)
        langs = None
        if c is None:
            if mf == "over":
                mf = "exact"
                continue
            return None, f"no original for {x!r}", None
        try:
            closure = profile.closure(c)
        except af.OutOfDomain:
            closure = None
        if closure is not None:
            ok2, x2 = sfa.included(closure, Lv2)
            if ok2 is False:
                return False, x2, c
        L = sfa.minimize(sfa.difference(L, sfa.literal(c)))
    return None, "refinement bound reached (typing over-approximation)", None


def overshoot_witness(Lv, Lv2, imgs, samples=24):
    """A command the hardened language accepts that is neither in Lv nor a generator output
    of a command in Lv (exact NFA membership in the images), or None if none is found among
    ``samples`` short words of Lv2 minus Lv."""
    extra = sfa.minimize(sfa.intersect(Lv2, sfa.complement(Lv)))
    for prefer in ("xaZ09_-. ", " a-", "\u00ad\""):
        for _ in range(samples // 3):
            w = sfa.shortest_word(extra, prefer)
            if w is None:
                break
            if not any(img.accepts(w) for img in imgs):
                return w
            extra = sfa.minimize(sfa.difference(extra, sfa.literal(w)))
    return None


def _fin(rep, t0):
    rep.seconds = round(time.time() - t0, 2)
    return rep
