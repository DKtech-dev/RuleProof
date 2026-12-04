"""Deciding whether a detection rule can be evaded by command-line obfuscation.

Given a rule ``R``, a concrete event ``e`` that ``R`` matches, a target string field (by
default ``CommandLine``), and an obfuscation profile ``tau`` (see :mod:`ruleproof.obfuscation`),
this module decides the question

    is there a surface form ``x in tau(e[field])`` such that ``R`` does not match the event
    that is ``e`` with its target field replaced by ``x``?

The answer is one of

* ``EVADABLE`` with a concrete witness ``x`` (an obfuscated command the rule misses), confirmed
  by the independent matcher;
* ``ROBUST`` -- *every* surface form in the (infinite) closure ``tau(c)`` is matched, proved by
  automata emptiness, with the data needed to re-check the proof;
* ``UNDETERMINED`` with a reason, when the rule's target-field detection falls outside the
  regular fragment this procedure reasons about, when a field it must fix is outside the
  reference semantics, or when a resource budget is exhausted.

How it works
------------
``R`` compiles (via :mod:`ruleproof.sigma`) to a Boolean formula over field atoms. We split the
atoms into those on the target field and the rest. The rest are *fixed* by evaluating them on
``e`` -- their truth cannot change, because only the target field varies -- and substituted into
the formula, leaving a Boolean formula ``phi`` over target-field atoms alone. The rule misses
``x`` exactly when ``phi(x)`` is false, so an evasion is a member of

    tau(c) & not phi .

``not phi`` is put in disjunctive normal form; each term is a conjunction of atom literals, and
``tau(c) & term`` is an emptiness/witness query that :func:`ruleproof.product.search` decides
exactly (positive automata intersected, negative automata complemented). The rule is robust iff
every term is empty.

Faithfulness and trusted base
-----------------------------
Non-target atoms are fixed with the same per-atom semantics the solver uses; RuleProof's
validated invariant is that the solver and the independent matcher agree on atom truth
(the project's solver-vs-matcher and matcher-contract test suites). Every ``EVADABLE`` witness
is additionally re-confirmed here by :func:`ruleproof.matcher.evaluate`, so a reported evasion
does not depend on the projection being faithful. A ``ROBUST`` verdict is a universal claim and
*does* rest on the projection; it is checkable from the recorded certificate
(:mod:`ruleproof.robustness_cert`). The equivalence between an obfuscated witness and the
original command is an assumption of the declared obfuscation class, reported, never asserted as
verified (RuleProof executes no binaries).
"""
from __future__ import annotations

from dataclasses import dataclass, field as dfield
from typing import Optional

from . import logic, matcher, product
from .solver import atom_nfa, Budget
from .sigma import Atom
from .regex import Unsupported
from .obfuscation import Profile

EVADABLE = "EVADABLE"
ROBUST = "ROBUST"
UNDETERMINED = "UNDETERMINED"

DEFAULT_TARGET = "CommandLine"
_MAX_DNF_TERMS = 4096


class _Abstain(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason


@dataclass
class RobustnessResult:
    verdict: str
    field: str
    command: str
    profile: str
    witness: Optional[str] = None           # EVADABLE: obfuscated command the rule misses
    dropped: Optional[str] = None           # which atom the witness defeats (human text)
    reason: Optional[str] = None            # UNDETERMINED / detail
    terms_checked: int = 0                  # DNF terms examined
    assumption: str = ""                    # equivalence assumption of the profile's classes
    cert: Optional[dict] = dfield(default=None, repr=False)   # ROBUST: re-checkable data

    def __bool__(self):
        return self.verdict == EVADABLE


# --------------------------------------------------------------------------------------------
# Fixing non-target atoms on a concrete event
# --------------------------------------------------------------------------------------------
def _present(event, fieldname):
    if fieldname not in event:
        return "absent"
    return "null" if event[fieldname] is None else "present"


def _atom_holds_on_event(a: Atom, event) -> bool:
    """Truth of a single non-target atom on a concrete event, with solver-consistent semantics.

    Raises :class:`_Abstain` for atom kinds whose truth on a concrete value this procedure does
    not fix faithfully (keyword, unsupported).
    """
    fieldname = a.field
    state = _present(event, fieldname)
    if a.kind == "null":
        return state in ("absent", "null")
    if a.kind == "exists":
        return (state != "absent") if a.payload else (state == "absent")
    if state != "present":
        return False                      # str/regex/num need a present, non-null value
    value = event[fieldname]
    if a.kind in ("str", "regex"):
        try:
            text = matcher._text(value)
        except Exception:
            raise _Abstain(f"event value for {fieldname!r} outside reference semantics")
        try:
            return atom_nfa(a).accepts(text)
        except Unsupported:
            raise _Abstain(f"atom on {fieldname!r} not regular: {a.text}")
    if a.kind == "num":
        from .solver import _num_value, _num_holds
        try:
            text = matcher._text(value)
        except Exception:
            raise _Abstain(f"event value for {fieldname!r} outside reference semantics")
        op, bound = a.payload
        return _num_holds(op, bound, _num_value(text))
    raise _Abstain(f"cannot fix atom kind {a.kind!r} on {fieldname!r}")


def _project(formula, target_field, event):
    """Substitute non-target atoms by their truth on *event*; return a formula over target atoms.

    The returned formula uses :data:`logic.TRUE` / :data:`logic.FALSE` for fixed atoms.
    """
    k = formula[0]
    if k in ("true", "false"):
        return formula
    if k == "atom":
        a = formula[1]
        if a.field == target_field:
            if a.kind not in ("str", "regex"):
                raise _Abstain(f"target-field atom not a regular string atom: {a.text}")
            try:
                atom_nfa(a)
            except Unsupported:
                raise _Abstain(f"target-field atom not regular: {a.text}")
            return formula
        return logic.TRUE if _atom_holds_on_event(a, event) else logic.FALSE
    if k == "not":
        return logic.Not(_project(formula[1], target_field, event))
    if k == "and":
        return logic.And(*[_project(x, target_field, event) for x in formula[1]])
    if k == "or":
        return logic.Or(*[_project(x, target_field, event) for x in formula[1]])
    raise _Abstain(f"unexpected formula node {k!r}")


# --------------------------------------------------------------------------------------------
# DNF of the negated projected formula
# --------------------------------------------------------------------------------------------
def _dnf_terms(nnf_formula):
    """Disjunctive normal form of an NNF formula as a list of terms.

    Each term is a dict ``atom-identity -> (atom, polarity)``; a term carrying both polarities of
    one atom is dropped as unsatisfiable. Raises :class:`_Abstain` if the number of terms exceeds
    the cap (the structure is then outside the fragment we enumerate).
    """
    k = nnf_formula[0]
    if k == "true":
        return [{}]
    if k == "false":
        return []
    if k == "lit":
        _, a, pol = nnf_formula
        return [{_ident(a): (a, pol)}]
    if k == "or":
        out = []
        for sub in nnf_formula[1]:
            out.extend(_dnf_terms(sub))
            if len(out) > _MAX_DNF_TERMS:
                raise _Abstain("negated condition has too many DNF terms for this fragment")
        return out
    if k == "and":
        terms = [{}]
        for sub in nnf_formula[1]:
            sub_terms = _dnf_terms(sub)
            new = []
            for t in terms:
                for s in sub_terms:
                    merged = dict(t)
                    ok = True
                    for key, (a, pol) in s.items():
                        if key in merged and merged[key][1] != pol:
                            ok = False
                            break
                        merged[key] = (a, pol)
                    if ok:
                        new.append(merged)
                    if len(new) > _MAX_DNF_TERMS:
                        raise _Abstain("negated condition has too many DNF terms for this fragment")
            terms = new
        return terms
    raise _Abstain(f"unexpected NNF node {k!r}")


def _ident(a: Atom):
    if a.kind == "unsup":
        return id(a)
    return (a.field, a.kind, a.payload)


# --------------------------------------------------------------------------------------------
# Main entry
# --------------------------------------------------------------------------------------------
def robustness(rule, event, profile: Profile, *, target_field=DEFAULT_TARGET,
               budget: Optional[Budget] = None, max_states=50_000):
    """Decide obfuscation-robustness of *rule* on *event* under *profile*.

    *rule* is a compiled :class:`ruleproof.sigma.Rule`; *event* is a dict the rule matches and
    whose ``target_field`` value is the command to obfuscate.
    """
    assumption = "; ".join(sorted({c.assumption for c in profile.classes}))
    out = lambda **kw: RobustnessResult(field=target_field, command=event.get(target_field, ""),
                                        profile=profile.name, assumption=assumption, **kw)
    expired = (lambda: budget.expired()) if budget is not None else (lambda: False)

    if rule.error:
        return out(verdict=UNDETERMINED, reason=f"rule did not compile: {rule.error}")
    if matcher.evaluate(rule.doc, event) is not True:
        return out(verdict=UNDETERMINED,
                   reason="the event is not matched by the rule (need a confirmed true positive)")

    try:
        phi = _project(rule.formula, target_field, event)
    except _Abstain as e:
        return out(verdict=UNDETERMINED, reason=e.reason)

    if phi == logic.FALSE:
        # projection says the rule never fires with these other-field values; inconsistent with
        # the confirmed match above, so the projection is not faithful here -- abstain.
        return out(verdict=UNDETERMINED, reason="projected condition is unsatisfiable on this event")
    if phi == logic.TRUE:
        # The rule fires regardless of the target field's value: its match does not depend on
        # the command line, so no command-line obfuscation can evade it. (Such a rule may still
        # be evadable by other means -- e.g. renaming the image -- which is outside this field.)
        return out(verdict=ROBUST, terms_checked=0,
                   cert={"kind": "no_target_dependence", "target": target_field})

    # Beyond this point phi genuinely depends on the target field, so we need a string to obfuscate.
    command = event.get(target_field)
    if not isinstance(command, str) or not command:
        return out(verdict=UNDETERMINED,
                   reason=f"rule depends on {target_field!r} but the event has no string there")

    try:
        tau = profile.closure_nfa(command)
    except Unsupported as e:
        return out(verdict=UNDETERMINED, reason=f"obfuscation closure too large: {e}")

    try:
        terms = _dnf_terms(logic.nnf(logic.Not(phi)))
    except _Abstain as e:
        return out(verdict=UNDETERMINED, reason=e.reason)

    checked = 0
    cert_terms = []
    for term in terms:
        checked += 1
        pos = [tau]
        neg = []
        try:
            for a, pol in term.values():
                (pos if pol else neg).append(atom_nfa(a))
        except Unsupported:
            return out(verdict=UNDETERMINED, reason="a target-field atom is not regular")
        status, witness = product.search(pos, neg, max_states=max_states, expired=expired)
        if status == "UNKNOWN":
            return out(verdict=UNDETERMINED, reason=f"emptiness check inconclusive: {witness}",
                       terms_checked=checked)
        if status == "SAT":
            ev2 = dict(event)
            ev2[target_field] = witness
            if matcher.evaluate(rule.doc, ev2) is False:
                # the witness defeats the rule's required atoms: those forced false in this term
                # (negative literals), plus any filter it newly trips (positive literals).
                defeated = [a.text for a, pol in term.values() if not pol]
                tripped = [a.text for a, pol in term.values() if pol]
                dropped = "; ".join(filter(None, [
                    ", ".join(defeated),
                    ("trips filter: " + ", ".join(tripped)) if tripped else ""]))
                return out(verdict=EVADABLE, witness=witness, dropped=dropped or None,
                           terms_checked=checked)
            # matcher disagrees -> projection not faithful for this term; abstain conservatively.
            return out(verdict=UNDETERMINED, terms_checked=checked,
                       reason="candidate evasion not confirmed by the independent matcher")
        cert_terms.append(_term_cert(term))

    return out(verdict=ROBUST, terms_checked=checked,
               cert={"kind": "emptiness", "target": target_field, "command": command,
                     "profile": profile.name, "classes": [c.name for c in profile.classes],
                     "terms": cert_terms})


def _term_cert(term):
    return [{"field": a.field, "kind": a.kind, "text": a.text, "polarity": pol}
            for a, pol in term.values()]
