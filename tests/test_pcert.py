"""Proof-carrying certificates (RULEPROOF INFINITY): toy claims are VERIFIED by the
Coq-extracted checker, and tampered or forged certificates are REJECTED."""
import os
import subprocess

import pytest

from ruleproof import pcert, sfa
from ruleproof.charset import CharSet

ROOT = os.path.join(os.path.dirname(__file__), "..")
CHECK = os.path.join(ROOT, "pcc", "pcc-check")

pytestmark = pytest.mark.skipif(not os.access(CHECK, os.X_OK),
                                reason="pcc/pcc-check not built (make -C pcc)")


def check(text, tmp_path):
    p = tmp_path / "c.pcc"
    p.write_text(text)
    r = subprocess.run([CHECK, str(p)], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


@pytest.fixture
def toy():
    # L = a b*;  T inserts any number of 'c' anywhere (copying every other character)
    L = sfa.concat(sfa.literal("a"), sfa.star(sfa.literal("b")))
    T = sfa.SFT()
    q = T.new()
    T.start = {q}
    T.final = {q}
    T.add(q, sfa.ANY, ("copy",), q)
    T.add(q, None, ("str", "c"), q)
    P = pcert.Partition(L.charsets() + [CharSet.of("c")], singles="c")
    return P, pcert.cnfa_of(L, P), pcert.csft_of(T, P)


def test_not_robust_has_counterexample(toy):
    P, A, T = toy
    txt, cex = pcert.robust_certificate(P, A, [T])
    assert txt is None and cex is not None


def test_robust_verified(toy, tmp_path):
    P, _, T = toy
    A2 = pcert.cnfa_of(sfa.any_string(), P)
    txt, cex = pcert.robust_certificate(P, A2, [T])
    assert cex is None
    assert check(txt, tmp_path) == (0, "VERIFIED robust")


def test_least_repair_verified(toy, tmp_path):
    P, A, T = toy
    H, _ = pcert.least_repair(P, A, [T])
    txt, _ = pcert.repair_certificate(P, A, H, [T], least=True)
    assert check(txt, tmp_path) == (0, "VERIFIED least")


def test_evadable_verified(toy, tmp_path):
    P, A, T = toy
    txt, _ = pcert.evadable_certificate(P, A, [T], "ab", ["acb"])
    assert check(txt, tmp_path) == (0, "VERIFIED evadable")


def test_tampered_bisimulation_rejected(toy, tmp_path):
    P, A, T = toy
    H, _ = pcert.least_repair(P, A, [T])
    txt, _ = pcert.repair_certificate(P, A, H, [T], least=True)
    lines = txt.split("\n")
    i = next(i for i, l in enumerate(lines) if l.startswith("m "))
    code, out = check("\n".join(lines[:i] + lines[i + 1:]), tmp_path)
    assert code == 1 and out.startswith("REJECTED")


def test_forged_robust_rejected(toy, tmp_path):
    P, A, T = toy
    ch = pcert.Chain(P, A, [T])
    c = pcert.Certificate(P)
    st = ch.write(c)
    c.inv("INV", [(q, [0]) for q in range(len(ch.last))])
    c.claim("robust", "A", st, "INV")
    code, out = check(c.text(), tmp_path)
    assert code == 1 and out.startswith("REJECTED")


def test_malformed_class_table(toy, tmp_path):
    P, A, T = toy
    H, _ = pcert.least_repair(P, A, [T])
    txt, _ = pcert.repair_certificate(P, A, H, [T], least=True)
    lines = [l for l in txt.split("\n") if not l.startswith("class ")]
    code, out = check("\n".join(lines), tmp_path)
    assert code == 2 and out.startswith("MALFORMED")
