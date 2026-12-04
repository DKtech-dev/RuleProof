"""Certified obfuscation-hardening of Sigma rules (research extension).

Given a rule ``R`` and the ArgFuscator profiles of the tool it targets, synthesise a rule ``R'``
whose command-line atoms tolerate the generator's transformations, and *prove on the emitted
rule text* (compiled back by RuleProof) that:

P1  no detection is lost:      R and not R'  is unsatisfiable over all events;
P3  no evasion remains:        for every profile and every assignment v of R's other atoms,
                               tau+(L_v) <= L'_v  (tau+ contains the exact generator);
P2  confinement is measured:   whether L'_v <= L_v | tau+(L_v) (the least complete repair), and
                               if not, a witness of the overshoot.

Synthesis is syntax-guided. Each command-line string atom (Sigma's ``contains``,
``startswith``, ``endswith``, exact, with wildcards, ``windash`` sets and ``cased``) becomes a
regular-expression atom over the same parts in which every literal character ``c`` is replaced
by the class of characters the generator can turn it into, and an *insertion slot* -- any number
of characters the generator can add -- follows every element:

    class(c)  = {c} | case variants (Sigma's own folding, and the JavaScript flip RandomCase uses)
                    | the option characters any profile substitutes, if c is one of them
    slot      = [ inserted characters of CharacterInsertion | '"' if QuoteInsertion ]*
    '"'       -> slot           (QuoteInsertion's parity fix can delete an original '"')

The rewrite is the image of the atom under a token-agnostic, character-level over-approximation
of the generator, so it is complete by construction; P3 re-establishes completeness against the
token-aware relation by automata emptiness, and P1 by RuleProof's all-events solver. The output
is an ordinary Sigma rule: one named selection per atom and a parenthesised condition.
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
        """Characters the generator can insert. ``compact`` widens the set to every character
        outside printable ASCII (plus the printable ASCII ones actually inserted), which keeps
        the emitted pattern short; completeness is unaffected, and the extra tolerance is
        measured as overshoot."""
        s = self.inserted
        if self.quotes:
            s = sfa.cs_or(s, CharSet.of('"'))
        if compact and not s.is_empty():
            printable = CharSet([(0x20, 0x7E)])
            s = sfa.cs_or(sfa.cs_minus(CharSet.any(), printable), sfa.cs_and(s, printable))
        return s


# ----------------------------------------------------------------------------- regex emission
def _esc_char(cp: int) -> str:
    c = chr(cp)
    if c.isascii() and (c.isalnum() or c in " _,;'<>=!@#%&`~:"):
        return c
    if cp <= 0xFFFF:
        return f"\\u{cp:04x}"
    return f"\\U{cp:08x}"


def _class(cs: CharSet) -> str:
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
        single, multi = sfa.flip_image(cs)
        if multi:
            raise ValueError(f"multi-character case flip of {c!r} not supported in a class")
        cs = sfa.cs_or(cs, single)
        if not cased:
            cs = cs.casefold_closure()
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
    s = "(?:" + _class(slot) + ")*" if not slot.is_empty() else ""
    # The suffix made only of whitespace literals and '*' can, when the whitespace ends the
    # command, be removed by the trim: then the text before it ends the command.
    k = len(parts)
    while k > 0 and (parts[k - 1][0] == "*" or (parts[k - 1][0] == "c" and parts[k - 1][1] in af.JS_TRIM)):
        k -= 1
    trimmable = any(p[0] == "c" for p in parts[k:])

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
    body = render(parts)
    if trimmable:
        return r"\A(?:" + body + "|" + render(parts[:k]) + r")\Z"
    return r"\A" + body + r"\Z"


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
    p2_tight: Optional[bool] = None         # equals the least complete repair
    overshoot_example: Optional[str] = None
    counterexample: Optional[str] = None    # P3 failure
    rewritten_atoms: int = 0
    reason: Optional[str] = None
    seconds: float = 0.0
    details: list = field(default_factory=list)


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

    def emit(f):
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
            if a.field == TARGET and a.kind == "str":
                parts, cased = a.payload
                pat = tolerant_pattern(parts, cased, adv)
                rewritten += 1
                return sel_for({f"{TARGET}|re": pat})
            key, val = _key_value(a)
            if a.field is None or key.startswith("keywords"):
                raise ValueError("keyword atoms are not re-emitted")
            return sel_for({key: val})
        if k == "not":
            return f"not {emit(f[1])}"
        if k in ("and", "or"):
            return "(" + f" {k} ".join(emit(x) for x in f[1]) + ")"
        raise ValueError(k)
    try:
        cond = emit(rule.formula)
    except (ValueError, SyntaxError) as e:
        rep.reason = str(e)
        return _fin(rep, t0)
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


def compile_doc(doc):
    return sigma.compile_rule(yaml.safe_load(yaml.safe_dump(doc)))


def verify(rule, rep: Repair, profiles, tool, *, max_states=400_000):
    """Re-compile the emitted rule and establish P1, P3 and the P2 measure."""
    R2 = compile_doc(rep.doc)
    if R2.error:
        rep.reason = f"emitted rule does not compile: {R2.error}"
        return
    res = solve(logic.And(rule.formula, logic.Not(R2.formula)), Budget(deadline=time.monotonic() + 30))
    rep.p1 = res.status == UNSAT
    if res.status not in (SAT, UNSAT):
        rep.p1 = None
        rep.reason = f"P1 inconclusive: {res.reason}"
    try:
        vals = uv.valuations(rule)
    except rb._Abstain as e:
        rep.reason = e.reason
        return
    p3, tight = True, True
    for p in profiles:
        G = ag.GlobalModel(p, tool)
        for val, phi, ev in vals:
            Lv = uv.language(phi)
            Lv2 = uv.language(uv._substitute(R2.formula, TARGET, val))
            img = G.image(Lv)
            st, w = sfa.search([img], [Lv2], max_states=max_states)
            if st == "SAT":
                p3 = False
                rep.counterexample = w
            elif st != "UNSAT":
                p3 = None
                rep.reason = f"P3 inconclusive: {w}"
            st2, w2 = sfa.search([Lv2], [Lv, img], max_states=max_states)
            if st2 == "SAT":
                tight = False
                rep.overshoot_example = rep.overshoot_example or w2
            elif st2 != "UNSAT":
                tight = None
            rep.details.append({"profile": p.index, "p3": st, "tight": st2})
    rep.p3, rep.p2_tight = p3, tight


def _fin(rep, t0):
    rep.seconds = round(time.time() - t0, 2)
    return rep
