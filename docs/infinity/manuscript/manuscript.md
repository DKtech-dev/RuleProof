<!--
DRAFT. NOT SUBMITTED. Separate from COSE-D-26-07858, which this draft does not modify.
Author: the human author only (see AI-assistance statement, §10). Every number marked
[PENDING: file] is filled only from that file after the run completes; none is estimated.
Every citation marked [VERIFY] must be checked by the author before any use.
-->

# Certified Robustness and Optimal Repair of Detection Rules against Command-Line Obfuscation

**Author:** [author name and affiliation to be filled in by the author]

## Abstract

Signature-style detection rules such as Sigma rules match attacker command lines with string
patterns. Obfuscation generators rewrite those command lines into equivalent forms the rules
miss. We study three questions:

1. Is a rule robust against a given obfuscation generator over *every* event it matches?
2. If not, what is the *least* repair?
3. Can both answers be checked by a small, machine-verified checker?

We model the generator, ArgFuscator with its ten modifiers on 71 Windows profiles, as a chain
of symbolic finite transducers. Robustness of a rule reduces, per assignment of the
non-command-line atoms, to a regular inclusion; this reduction is proved in Coq. The least
repair of a language L under an attacker τ is L ∪ τ(L). We prove in Coq that it is least, and
that it is also least against an attacker who re-applies the generator exactly when it is
closed. That condition is decidable per rule.

We prove a negative result, machine-checked: in the fragment Sigma offers without regular
expressions, positive Boolean combinations of wildcard patterns, even a one-modifier attacker
can force a rule to have **no least and no minimal** robust repair. This holds under Sigma's
default case-insensitive matching.

A ROBUST verdict or a least repair is accepted only with a proof-carrying certificate. The
certificate is checked by a checker extracted from Coq, so its trusted base is small and stated
explicitly. On SigmaHQ's process-creation rules,
we tried to certify the 148 ROBUST verdicts that the earlier decision procedure produced before
a defect was found. 133 were certified. The other 15 had exact counterexamples, and these
exposed a soundness defect in that procedure, since fixed. [PENDING: E1 on the re-run (v3)
records; least repairs certified / attempted; hardened-vs-least comparison].

## 1. Introduction

Detection engineering depends on rules that match process command lines (MITRE ATT&CK
T1027.010 documents command obfuscation). Generators now produce obfuscations at scale:

- ArgFuscator (Beukema) for argument-level rewriting [VERIFY];
- procedure-level re-realisation (SPECTRA, IEEE S&P 2026) [VERIFY].

AMIDES (USENIX Security 2024) learns to flag likely evasions [VERIFY]. None of these gives a
defender a *guarantee* about a rule, or the *best* fix.

**Contributions.**

1. **An exact robustness decision** for Sigma field semantics against a formal model of a
   published generator, over all matched command lines (§3–4). Counterexamples are replayed
   independently.
2. **Optimal repair theory** (§5):
   - least repairs exist semantically and are regular;
   - a per-rule decidable criterion tells when they also defeat the iterated attacker;
   - Theorem W: no least or minimal repair exists within Sigma's wildcard fragment. This is an
     application of polynomial-closure theory [VERIFY Pin–Weil] to rule repair, mechanised in
     Coq.
3. **Proof-carrying results** (§6): certificates for chains of symbolic transducers over
   character classes, including exact image certificates (a functional bisimulation with a
   certified dead set). These make least repair (P5), not only robustness, checkable. The
   checker is extracted from Coq, following the architecture of Boyer, Genet and Jensen
   (IJCAR 2008) [VERIFY].
4. **Complexity** (§5.4): robustness is PSPACE-complete already for a regex rule and one
   insertion transducer. Certificates must therefore be worst-case superpolynomial unless
   NP = PSPACE.
5. **Evaluation** on SigmaHQ (§8), with all denominators, ablations and independent
   cross-checks.

**Scope.** The guarantee is relative to the generator model (§7). It does not cover tool
substitution or procedure-level re-realisation. Robustness against ArgFuscator does not imply
robustness against SPECTRA-style attacks.

## 2. Background and model

- **Rules.** We use RuleProof's Sigma semantics: Boolean formulas over field atoms.
  Command-line atoms are regular languages: wildcards, contains, startswith and endswith, a
  regex fragment, and case folding per code point.
- **Attacker.** τ ⊆ Σ* × Σ* acts on the command line only.
- **Generator model.** τ⁺ ⊇ τ is a chain of stages:
  - domain restriction;
  - BMP restriction;
  - the tokeniser;
  - typing;
  - one stage per modifier, in canonical order;
  - erasure.

  The inclusion τ ⊆ τ⁺ is validated by differential tests and replay, not proved (§7).
- **Domain.** We use command lines over the BMP, either all of them or only those without
  surrounding whitespace ("trimmed").

## 3. Robustness

**Definition.** A rule R is robust if no matched event e and no x ∈ τ(e.CL) gives
¬R(e[CL := x]).

**Theorem 1 (Coq, `Robust.v`).** R is robust iff τ(L_v ∩ D) ⊆ L_v for every realisable
assignment v of the non-command-line atoms.

## 4. Decision procedure

Each realisable assignment v gets its own check:

1. compute the image of L_v through the stage chain;
2. decide inclusion with antichains;
3. refine counterexamples with the exact per-command semantics.

OMEGA's implementation is described in the artifact.

## 5. Optimal repair

### 5.1 Least repair

**Definition.**

- P1: R′ ⊇ R.
- P3: τ(R) ⊆ R′.
- P5: R′ is least among the languages satisfying P1 and P3.

**Proposition 2 (Coq, `least_repair`).** ρ(L) = L ∪ τ(L) is the least language with P1 and
P3. For rational τ and regular L it is regular (Elgot–Mezei) [VERIFY].

### 5.2 The iterated attacker

**Proposition 3 (Coq, `cl_least_closed`, `iterated_robust_iff`, `one_shot_suffices`).**

- τ*(L) is the least τ-closed superset of L.
- L is robust against iterated application iff it is τ-closed.
- If ρ(L) is closed, then τ*(L) = ρ(L).

The last condition is a regular inclusion, so it is decidable per rule. In general τ*(L) need
not be regular (regular model checking [VERIFY Bouajjani et al.]).

### 5.3 Theorem W: no optimal repair inside the wildcard fragment

Let W⁺ be the positive Boolean combinations of whole-string wildcard-pattern languages. This is
what Sigma expresses on one field without `|re` and without negated atoms.

**Theorem W (Coq, `NoLeast.v`).** Take the rule `CommandLine|contains: 'xy'` and an attacker
inserting carets.

- (a) ρ(L) = Σ*x^*yΣ* is the least robust repair.
- (b) Every W⁺ language containing ρ(L) also contains a word outside it, so ρ(L) ∉ W⁺.
- (c) No robust repair in W⁺ is least.
- (d) No robust repair in W⁺ is even minimal.

The theorem holds for the closure reading and for the one-shot reading (P1, P3) of "repair".
It also holds under Sigma's case-insensitive matching, for any per-code-point fold that fixes
x, y, ^ and z and maps only ^ to ^. Letters qualify: the theorem is instantiated in Coq for
`contains 'ab'` with lowercase folding.

*Proof idea.* A W⁺ formula φ fixes at most size(φ) positions of any word it accepts: every
other position lies under a `*` in every pattern match (`pb_free`). In x^ⁿy with
n > size(φ), some caret can then be replaced by a fresh z, which leaves ρ(L). For (c) and (d),
the languages M_w = ⋃_{k<m} "*x^ky*" ∪ "*x^m*y*" are W⁺ repairs, each excluding a chosen
word w ∉ ρ(L).

*Positioning.* W⁺ is the polynomial-closure level 1/2 of the concatenation hierarchy, and
membership in it is characterised [VERIFY Pin–Weil; Place–Zeitoun]. Part (b) is an instance;
the contribution is its consequence for rule repair. Rules restricted to W⁺ cannot be
optimally repaired even against the simplest obfuscation. Optimal repairs need `|re`.

### 5.4 Complexity (paper proofs)

- Robustness is in PSPACE.
- It is PSPACE-hard already for a regex rule and one insertion transducer, by reduction from
  regex universality.
- Hence polynomial certificates would imply PSPACE ⊆ NP.

## 6. Proof-carrying certificates

**Objects.** All statements are over a finite alphabet of character classes. Certificates
contain:

- NFAs over class sets and class-level transducers;
- per stage, B with a functional bisimulation μ from the live product configurations of
  (A, T) to B, plus a dead set D;
- antichain inclusion invariants.

**Checker.** The checker is written and proved in Coq (`Pcc.v`: `stage_ok`, `incl_ok`,
`chain_ok`, `robust_ok`, `repair_ok`, `least_ok`, `evadable_ok`), extracted to OCaml, and
wrapped by a small parser.

**Class abstraction.** It is exact when every label is a union of classes, characters written
by strings or by multi-character case flips are singleton classes, and case flips are
onto between classes (Proposition A, proved in Coq in `ClassAbs.v` without axioms; that the
producer meets the conditions is trusted and differentially tested).

**Trusted base.** Accepting a class-level claim requires trusting:

- Coq, the extraction and the parser.

Reading the claim as a statement about a Sigma rule and ArgFuscator further requires trusting:

- the rule compiler;
- the generator model;
- the producer's partition;
- the solver's infeasibility claims;
- the domain definition.

The full list is in the artifact. Certificates are not bound to rules by the checker.

**Internal falsification.** An internal review attacked the checker with adversarial
certificates and found no false class-level claim accepted. It did find that a first version
of the class abstraction was wrong for multi-character case flips (ß → "SS"). This was fixed
before the experiments, and regression and differential tests were added. We report it as a
negative result: proof-carrying checking at class level does not protect against an incorrect
abstraction outside the checker.

The certificate layer also found a soundness defect in the decision procedure it was built to
certify. On one SigmaHQ rule, the producer could not certify a ROBUST verdict: its τ⁺
counterexample re-checked as an exact generator counterexample. There, a negated filter fires
after JavaScript upper-cases a Unicode character to two letters, so the event escapes. The
decision procedure's over-approximation of multi-character case flips had omitted exactly
these outputs. (The rule's identity is withheld pending a disclosure decision. As §7 argues,
the evasion is most likely an artefact of the generator's case semantics rather than an
operational one.) After the fix, the earlier
pipeline was discarded and re-run. Among the 148 ROBUST verdicts computed before the fix,
the certifier verified 133. The other 15 (10%) all came from this one rule, across 13 tools,
and each had an exact counterexample (`experiments/infinity/data/certify_summary.json`).
[PENDING: the v2/v3 comparison over all pairs, `compare_v2_v3.py`]. The lesson is the one proof-carrying code promises: a certifier that is
implemented independently of the decision procedure, with an exact re-check of its failures,
catches errors that testing of the decision procedure missed. The checker itself would not have
caught the defect, because it lies upstream of the certified objects.

## 7. Threats to validity

The threats to validity are:

- the generator model (transliterated, never executed);
- case semantics: RandomCase uses JavaScript's multi-character upper-casing, whose execution
  equivalence on Windows is doubtful; verdicts that depend on it are generator-relative (L25,
  E5);
- execution equivalence (ArgFuscator's own claim);
- the BMP restriction;
- IpToHex over-approximation;
- regex dialect: the emitted regexes use Python-only syntax and do not load in pySigma 2.4; as
  emitted, 7 of 258 hardened rules load. A validated translation loads for all 258 in the
  Splunk, Kusto and SQLite backends and agrees with RE2 and PCRE2 on all 537,992 sampled strings
  each (`experiments/infinity/data/backend_check.json`). Lucene (9 of 258 convert) and real
  SIEMs were not run;
- benign precision (empirical only);
- procedure-level attacks (out of scope);
- all reviews were internal.

## 8. Evaluation

The registered experiments are E0–E3 (artifact: `EXPERIMENT_REGISTRY.md`).

- **E0.** OMEGA universal decision over 768 (rule, tool) pairs × profiles × domains
  [PENDING: experiments/robustness/data/universal_summary_all.json], with ablations
  [PENDING: universal_summary_six.json, universal_summary_regular.json] and cross-check
  [PENDING: crosscheck_summary.json].
- **E1.** Certification of ROBUST verdicts. On the 148 ROBUST (trimmed) verdicts of the
  pre-fix records, all completed within 900 s and 5 GiB per pair:
  - 133 CERTIFIED, with 160 assignment groups, each VERIFIED by the extracted checker
    (certificates median 3.1 MB, max 17.1 MB; checking median 11.3 s, max 128.5 s);
  - 15 had exact counterexamples (one rule; the defect of §6).

  [PENDING: E1 on the v3 records, `out/cert_v3`.]
- **E2.** Least repairs and the comparison with OMEGA's hardening: containment (must hold),
  avoidable expansion, and sizes. The run is restricted to small instances (§8 scope), and the
  results so far are on the two fltmc rules:
  - every attempted least repair was VERIFIED (5,876 to 12,432 states, 6 to 19 s to check);
  - OMEGA's hardened rule always over-expanded relative to the least repair;
  - where OMEGA had claimed P3, its hardened rule contained the least repair;
  - where OMEGA had reported P3 false, it missed words of the least repair in 2 of 3 groups,
    as expected.

  [PENDING: final E2 counts, certify_summary.json → least.]
- **E3.** One-shot versus iterated attacker. Every attempt so far exceeded the closure budget
  (100,000 product configurations per stage), so E3 is undecided on every attempted instance.
  [PENDING: final.]

## 9. Related work

See the artifact's prior-art matrix. The main points of comparison are:

- AMIDES and SPECTRA (empirical);
- Rubin, Jha and Miller; Dalla Preda et al. (robustness notions);
- BEK and SFTs (sanitizer analysis);
- automata-based sanitizer repair (Yu, Alkhalaf, Bultan);
- regular model checking (iteration);
- Boyer, Genet and Jensen (certified checker architecture);
- HKC (coinductive certificates);
- Pin–Weil and Place–Zeitoun (W⁺).

## 10. AI-assistance statement (for the author to adapt)

An AI coding assistant (Claude Code, Anthropic) wrote the code, proofs, experiments and draft
text of this work under the author's direction, and ran internal reviews. The author is
responsible for all content and has [to be completed by the author: reviewed / validated].
Details are in `docs/infinity/AI_ASSISTANCE_DISCLOSURE.md`.

## 11. Conclusion

[To be written after the evaluation is complete.]
