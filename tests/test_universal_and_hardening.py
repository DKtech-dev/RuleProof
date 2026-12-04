"""Universal robustness and certified hardening (research extension).

The universal decision is cross-checked against the exact per-command decision: a ROBUST
verdict must leave no matched command evadable, and an EVADABLE witness must be an exact
generator output the rule misses. Hardening must prove P1 and P3 on the emitted rule, and the
emitted rule must still match every command the original matched (checked by the matcher).
"""
import random

import pytest

from ruleproof import argfuscator as af, matcher, obf_repair as orp, robustness as rb, sfa
from ruleproof import sigma, universal as uv

MODS = [
    ("CharacterInsertion", {"AppliesTo": ["argument"], "Characters": ["\u00ad"], "Offset": "1", "Probability": "0.5"}),
    ("OptionCharSubstitution", {"AppliesTo": ["argument"], "OutputOptionChars": ["-", "/", "\u2010"], "Probability": "0.5"}),
    ("QuoteInsertion", {"AppliesTo": ["argument", "value"], "Probability": "0.5"}),
    ("RandomCase", {"AppliesTo": ["argument", "value"], "Probability": "0.5"}),
]


def profile(mods=MODS):
    return af.ToolProfile("t", 0, mods, [])


def rule(cl_selection, extra=None):
    det = {"img": {"Image|endswith": "\\t.exe"}, "cl": cl_selection, "condition": "img and cl"}
    if extra:
        det.update(extra)
    r = sigma.compile_rule({"title": "x", "logsource": {"category": "process_creation", "product": "windows"},
                            "detection": det})
    assert not r.error, r.error
    return r


def test_trimmed_commands():
    T = uv.trimmed_commands()
    for w, ok in [("a", True), ("a b", True), (" a", False), ("a ", False), ("", False),
                  ("a\u00a0", False), ("\ufeffa", False), ("a\tb", True)]:
        assert T.accepts(w) == ok, w


def test_rule_without_command_line_atoms_is_robust():
    r = sigma.compile_rule({"title": "x", "logsource": {"category": "process_creation", "product": "windows"},
                            "detection": {"s": {"Image|endswith": "\\t.exe"}, "condition": "s"}})
    res = uv.universal_robustness(r, profile(), "t")
    assert res.verdict == uv.ROBUST


@pytest.mark.parametrize("domain", uv.DOMAINS)
def test_option_flag_rule_is_evadable_with_exact_witness(domain):
    r = rule({"CommandLine|contains": " -decode"})
    p = profile()
    res = uv.universal_robustness(r, p, "t", domain=domain)
    assert res.verdict == uv.EVADABLE, res.reason
    ev = dict(res.event, CommandLine=res.original)
    assert matcher.evaluate(r.doc, ev) is True
    assert p.closure(res.original).accepts(res.witness)
    assert matcher.evaluate(r.doc, dict(ev, CommandLine=res.witness)) is False
    if domain == "trimmed":
        assert res.original == res.original.strip(af.JS_TRIM)


def test_robust_verdict_agrees_with_per_command_decisions():
    """A rule that only requires the tool to run with some argument is universally robust; so
    no matched command may be evadable per command."""
    r = rule({"CommandLine|contains": " "})
    p = profile([m for m in MODS if m[0] != "QuoteInsertion"])
    res = uv.universal_robustness(r, p, "t", domain="trimmed")
    assert res.verdict == uv.ROBUST, (res.reason, res.original, res.witness)
    rnd = random.Random(0)
    for _ in range(25):
        body = "".join(rnd.choice("ab-/ :=x") for _ in range(rnd.randint(1, 6))).strip()
        c = "t " + body if body else "t a"
        ev = {"Image": "C:\\t.exe", "CommandLine": c}
        if matcher.evaluate(r.doc, ev) is not True:
            continue
        try:
            v = rb.robustness(r, ev, p).verdict
        except af.OutOfDomain:
            continue
        assert v != rb.EVADABLE, c


def test_universal_finds_what_per_command_finds():
    r = rule({"CommandLine|contains|all": ["-a", "x"]})
    p = profile()
    ev = {"Image": "C:\\t.exe", "CommandLine": "t -a x"}
    assert rb.robustness(r, ev, p).verdict == rb.EVADABLE
    assert uv.universal_robustness(r, p, "t").verdict == uv.EVADABLE


@pytest.mark.parametrize("sel", [
    {"CommandLine|contains": " -decode "},
    {"CommandLine|contains|windash": "-urlcache"},
    {"CommandLine|endswith": "x"},
    {"CommandLine|contains|all": ["-a", '"b']},
])
def test_hardening_proves_p1_and_p3(sel):
    r = rule(sel)
    p = profile()
    h = orp.harden(r, [p], "t")
    assert h.reason is None, h.reason
    assert h.p1 is True and h.p3 is True, (h.counterexample, h.yaml_text)
    # the hardened rule detects the evasion the original misses
    res = uv.universal_robustness(r, p, "t")
    if res.verdict == uv.EVADABLE:
        R2 = orp.compile_doc(h.doc)
        ev = dict(res.event, CommandLine=res.witness)
        assert matcher.evaluate(R2.doc, ev) is True
        assert uv.universal_robustness(R2, p, "t").verdict == uv.ROBUST


def test_hardening_keeps_other_atoms_and_reports_filter_entry():
    """Atoms under a negation are not widened (P1 holds); an obfuscation that makes a command
    enter the exclusion is reported as a filter-entry counterexample, not hidden."""
    r = rule({"CommandLine|contains": "-a"}, extra={
        "flt": {"CommandLine|contains": "safe", "ParentImage|endswith": "\\svc.exe"},
        "condition": "img and cl and not flt"})
    h = orp.harden(r, [profile()], "t")
    assert h.reason is None and h.p1 is True, h.reason
    assert "ParentImage|endswith" in h.yaml_text
    if h.p3 is False:
        assert h.cex_kind == "filter-entry", h.counterexample
        assert "safe" in h.counterexample.casefold() or "SAFE" in h.counterexample.upper()


def test_tolerant_pattern_trailing_whitespace_and_separator_runs():
    adv = orp.Adversary.of([profile()])
    pat = orp.tolerant_pattern(sigma.parse_sigma_string("* -x *"), False, adv)
    import re
    rx = re.compile(pat)
    for s, ok in [("t -x a", True), ("t -x", True), ("t   -X  a", True), ("t \u2010x a", True),
                  ("t -\u00adx a", True), ("t x a", False)]:
        assert bool(rx.fullmatch(s)) == ok, (s, pat)


@pytest.mark.parametrize("value", ["* -decode *", "-x", "* -y ", "x*", '*"a b"*', "* /c*", "*\\\\temp\\\\*"])
def test_emitted_regex_dialect_agrees_with_python_re(value):
    """The automaton RuleProof builds for an emitted pattern and Python's re (the engine the
    matcher and pySigma's reference semantics use) accept the same strings, on random members
    and random non-members of the automaton's language."""
    import re
    adv = orp.Adversary.of([profile()])
    pat = orp.tolerant_pattern(sigma.parse_sigma_string(value), False, adv)
    rx = re.compile(pat)
    L = orp._regex_language(pat)
    N = sfa.complement(L)
    rnd = random.Random(value)
    for lang, expected in ((L, True), (N, False)):
        for _ in range(150):
            w = sfa.random_word(lang, rnd, max_len=30)
            if w is None:
                continue
            assert bool(rx.fullmatch(w)) == expected, (value, w)
            assert bool(rx.search(w)) == expected, (value, w)
