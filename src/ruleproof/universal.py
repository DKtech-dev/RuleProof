"""Universal obfuscation-robustness: every command a rule matches, under a tool's generator.

Research extension (obfuscation-robustness); not part of the submitted system.

:func:`ruleproof.robustness.robustness` asks whether *one* matched command has an obfuscation
the rule misses. Here the question is asked of *all* events the rule matches whose command line
invokes the tool:

    for every event e with R(e), and every x in tau(e.CommandLine):  R(e[CommandLine := x]) ?

Method. The rule's condition is split on its non-command-line atoms: for each truth assignment
``v`` to them that is jointly satisfiable with the rule (decided by RuleProof's solver), the
rule restricted to ``v`` is a Boolean combination of command-line atoms, i.e. a regular
language ``L_v``. The rule is universally robust iff, for every such ``v``,

    tau(L_v) & ~L_v = {}                 (over the commands of L_v that invoke the tool)

``tau`` is ArgFuscator's generator as a rational relation (:mod:`ruleproof.argfuscator_global`),
over-approximated in its token typing (``tau+``); emptiness is decided by RuleProof's product
engine. Hence:

* ROBUST is sound for the exact generator (``tau(L) <= tau+(L)``);
* an EVADABLE verdict is reported only after the counterexample has been re-derived *exactly*:
  an original command ``c`` (by preimage), its membership in the exact per-command closure,
  matcher confirmation on two concrete events, and an independently replayable trace;
* a counterexample that is spurious for the exact generator is refined by checking ``c``
  exactly and excluding it; after a bounded number of refinements the verdict is UNDETERMINED.
"""
from __future__ import annotations

import itertools
import time
from dataclasses import dataclass, field
from typing import Optional

from . import logic, matcher, sfa
from . import argfuscator as af
from . import argfuscator_global as ag
from . import robustness as rb
from .solver import atom_nfa, solve, Budget, SAT
from .regex import Unsupported

ROBUST, EVADABLE, UNDETERMINED = "ROBUST", "EVADABLE", "UNDETERMINED"
MAX_FREE_ATOMS = 10
MAX_REFINEMENTS = 4
DOMAINS = ("all", "trimmed")


def trimmed_commands() -> sfa.SNFA:
    """Non-empty commands with no leading or trailing whitespace (JavaScript's trim set): the
    form in which an operator writes a command. The generator trims its input, so a command
    with surrounding whitespace has outputs that differ from it only by that whitespace; the
    'trimmed' domain sets those normalisation-only differences aside."""
    nt = sfa.cs_minus(sfa.ANY, ag.TRIM)
    return sfa.union(sfa.charset_lang(nt),
                     sfa.concat(sfa.charset_lang(nt), sfa.any_string(), sfa.charset_lang(nt)))


@dataclass
class UniversalResult:
    verdict: str
    rule: str
    tool: str
    profile: int
    valuations: int = 0                     # satisfiable assignments of non-command-line atoms
    reason: Optional[str] = None
    original: Optional[str] = None          # EVADABLE: a command the rule matches ...
    witness: Optional[str] = None           # ... and a generator output of it the rule misses
    event: Optional[dict] = None            # EVADABLE: the matched event (other fields)
    trace: Optional[dict] = None            # EVADABLE: generation trace (replayable)
    refinements: int = 0
    seconds: float = 0.0
    languages: list = field(default_factory=list, repr=False)   # [(assignment, L_v)] if kept


def _ident(a):
    return (a.field, a.kind, a.payload)


def _substitute(f, target, val):
    k = f[0]
    if k in ("true", "false"):
        return f
    if k == "atom":
        a = f[1]
        if a.field == target:
            return f
        return logic.TRUE if val[_ident(a)] else logic.FALSE
    if k == "not":
        return logic.Not(_substitute(f[1], target, val))
    if k == "and":
        return logic.And(*[_substitute(x, target, val) for x in f[1]])
    if k == "or":
        return logic.Or(*[_substitute(x, target, val) for x in f[1]])
    raise ValueError(k)


def language(f) -> sfa.SNFA:
    """SNFA of a formula over command-line atoms (via NNF; negated atoms complemented)."""
    n = logic.nnf(f)
    cache = {}

    def atom_lang(a, pol):
        key = (_ident(a), pol)
        if key not in cache:
            m = sfa.minimize(sfa.from_rp_nfa(atom_nfa(a)))
            if not pol:
                m = sfa.complement(m)
            cache[key] = m
        return cache[key]

    def go(x):
        k = x[0]
        if k == "true":
            return sfa.any_string()
        if k == "false":
            return sfa.empty_lang()
        if k == "lit":
            return atom_lang(x[1], x[2])
        if k == "and":
            out = go(x[1][0])
            for y in x[1][1:]:
                out = sfa.minimize(sfa.intersect(out, go(y)))
            return out
        if k == "or":
            return sfa.minimize(sfa.union(*[go(y) for y in x[1]]))
        raise ValueError(k)
    return sfa.minimize(go(n))


def valuations(rule, target=rb.DEFAULT_TARGET, budget_ms=4000):
    """[(assignment, formula over target atoms, example event)] for every assignment of the
    non-target atoms that is satisfiable together with the rule."""
    free = {}
    for a in logic.atoms(rule.formula):
        if a.field != target:
            free.setdefault(_ident(a), a)
    if len(free) > MAX_FREE_ATOMS:
        raise rb._Abstain(f"{len(free)} non-command-line atoms (more than {MAX_FREE_ATOMS})")
    keys = list(free)
    out = []
    for bits in itertools.product((True, False), repeat=len(keys)):
        val = dict(zip(keys, bits))
        lits = [("atom", free[k]) if b else logic.Not(("atom", free[k])) for k, b in val.items()]
        res = solve(logic.And(rule.formula, *lits),
                    Budget(deadline=time.monotonic() + budget_ms / 1000.0))
        if res.status != SAT:
            if res.status != "UNSAT":
                raise rb._Abstain(f"solver inconclusive on an assignment: {res.reason}")
            continue
        phi = _substitute(rule.formula, target, val)
        ev = res.witness if isinstance(res.witness, dict) else None
        out.append((val, phi, ev))
    return out


def universal_robustness(rule, profile: af.ToolProfile, tool: str, *, target=rb.DEFAULT_TARGET,
                         max_states=400_000, keep_languages=False, domain="all"):
    """``domain`` restricts the original commands: "all" (every string) or "trimmed"
    (:func:`trimmed_commands`). The rule's matching after obfuscation is always checked on the
    unrestricted language."""
    if domain not in DOMAINS:
        raise ValueError(domain)
    t0 = time.time()
    res = UniversalResult(UNDETERMINED, rule.title or "", tool, profile.index)
    try:
        G = ag.GlobalModel(profile, tool)
        vals = valuations(rule, target)
    except rb._Abstain as e:
        res.reason = e.reason
        return _done(res, t0)
    except (Unsupported, af.OutOfDomain) as e:
        res.reason = str(e)
        return _done(res, t0)
    res.valuations = len(vals)
    for val, phi, ev in vals:
        try:
            Lv = language(phi)
        except Unsupported as e:
            res.reason = f"a command-line atom is not regular: {e}"
            return _done(res, t0)
        if keep_languages:
            res.languages.append((val, Lv))
        L = Lv if domain == "all" else sfa.minimize(sfa.intersect(Lv, trimmed_commands()))
        for attempt in range(MAX_REFINEMENTS + 1):
            langs = G.chain(L)
            status, x = sfa.search([langs[-1]], [Lv], max_states=max_states)
            if status == "UNSAT":
                break
            if status != "SAT":
                res.reason = f"emptiness check inconclusive: {x}"
                return _done(res, t0)
            c = G.preimage(L, langs, x)
            if c is None or ev is None:
                res.reason = "could not reconstruct an original command"
                return _done(res, t0)
            verdict = _confirm(rule, profile, ev, target, c, x)
            if verdict is not None:
                event, x2, trace = verdict
                res.verdict, res.original, res.witness = EVADABLE, c, x2
                res.event = {k: v for k, v in event.items() if k != target}
                res.trace = trace
                res.refinements = attempt
                return _done(res, t0)
            # spurious for the exact generator: exclude this original and retry
            L = sfa.minimize(sfa.difference(L, sfa.literal(c)))
            res.refinements = attempt + 1
        else:
            res.reason = f"{MAX_REFINEMENTS} spurious counterexamples (typing over-approximation)"
            return _done(res, t0)
    res.verdict = ROBUST
    return _done(res, t0)


def _confirm(rule, profile, ev, target, c, x):
    """Exact confirmation of a counterexample: (event, witness, trace) or None."""
    event = dict(ev)
    event[target] = c
    try:
        if matcher.evaluate(rule.doc, event) is not True:
            return None
        closure = profile.closure(c)
    except (af.OutOfDomain, Exception):
        return None
    if closure.accepts(x):
        e2 = dict(event)
        e2[target] = x
        if matcher.evaluate(rule.doc, e2) is False:
            return event, x, profile.explain(c, x)
    # x not produced by the exact generator from c: decide c exactly instead
    r = rb.robustness(rule, event, profile, target_field=target)
    if r.verdict == rb.EVADABLE:
        return event, r.witness, profile.explain(c, r.witness)
    return None


def _done(res, t0):
    res.seconds = round(time.time() - t0, 2)
    return res
