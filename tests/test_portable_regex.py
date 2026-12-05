"""Portable regex translation (RULEPROOF INFINITY, gate G17)."""
import re

import pytest

from ruleproof import portable_regex as PR

BS = chr(92)                      # backslash; escapes are built from parts on purpose
U = BS + "u"


def esc(cp):
    return f"{U}{cp:04x}"


def test_escapes_and_padding():
    p = r"\A[\s\S]*[Ss" + esc(0x17F) + "]" + esc(0x2D) + r"\x41[\s\S]*\Z"
    q = PR.translate(p)
    assert "\\u" not in q and "\\A" not in q and "\\Z" not in q
    assert PR.validate(p, q) == (True, None)


def test_shorthands_expand_to_ruleproof_ascii_sets():
    for p in [r"a\sb", r"[\w-]+x", r"\d{2}", r"[^\s]z", r"q\S"]:
        q = PR.translate(p)
        assert not re.search(r"\\[sSdDwW]", q)
        assert PR.validate(p, q) == (True, None)
        # Python re.ASCII is RuleProof's reference dialect: translations agree on samples
        for s in ["a b", "a b", "a\vb", "x-x", "12", "٣٤", "qZ", "q ", " z"]:
            assert (re.search(p, s, re.ASCII) is None) == (re.search(q, s) is None), (p, s)


def test_end_anchor_needs_trimmed_domain():
    p = r"ab\Z"
    with pytest.raises(PR.NotPortable):
        PR.translate(p)
    q = PR.translate(p, dollar=True)
    ok, w = PR.validate(p, q)
    assert ok is False and w.endswith("\n")          # differs only before a final newline
    assert PR.validate(p, q, domain="trimmed") == (True, None)


def test_validation_rejects_a_wrong_translation():
    ok, w = PR.validate(r"a\sb", "a b")
    assert ok is False and w is not None


@pytest.mark.parametrize("engine", ["re2", "pcre2"])
def test_translations_compile_in_backend_engines(engine):
    mod = pytest.importorskip(engine)
    for p in [r"\A[\s\S]*[Ss" + esc(0x17F) + r"]" + esc(0x2D) + r"[\s\S]*\Z", r"a\sb", r"[^\s]z",
              "x" + esc(0xDF) + esc(0x130)]:
        q = PR.translate(p)
        c = mod.compile(q)
        for s in ["a b", "a\vb", " z", "xßİ", "s-", "S-"]:
            got = c.search(s)
            assert (got is not None and got is not False) == (re.search(p, s, re.ASCII) is not None), (p, s)


def test_translate_rule_document():
    doc = {"detection": {"sel": {"CommandLine|re": r"\A[\s\S]*a" + esc(0x2D) + r"b[\s\S]*\Z",
                                 "Image|endswith": "\\x.exe"},
                         "condition": "sel"}}
    nd, outcomes, doms = PR.translate_rule(doc)
    assert outcomes == ["validated_all_domain"] and doms == ["all"]
    assert nd["detection"]["sel"]["CommandLine|re"] == r"a\-b"
    assert nd["detection"]["sel"]["Image|endswith"] == "\\x.exe"
    bad = {"detection": {"sel": {"CommandLine|re": r"a\bb"}, "condition": "sel"}}
    assert PR.translate_rule(bad)[0] is None
