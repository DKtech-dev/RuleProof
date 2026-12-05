# Publication differentiation (RULEPROOF INFINITY)

This file states what each body of work contributes, so that a second manuscript (if the
author chooses to write one) does not overlap improperly with the submitted one. The author
must check the target venue's duplicate-publication policy. Nothing has been submitted, and
the submitted manuscript (COSE-D-26-07858) was not modified.

## Contribution-difference matrix

| Dimension | Original RuleProof (submitted, COSE-D-26-07858) | OMEGA (research branch) | INFINITY (research branch) |
|---|---|---|---|
| Question | Semantic questions about Sigma rules over **every event**: satisfiability, edit regression, equivalence, exclusion hiding | Can an attacker **rewrite the command line** (ArgFuscator obfuscation) of a matched event so that the rule misses it? | Same question, now with **proof-carrying** answers, **optimal** repairs, and the theory of what repairs exist |
| Attacker | None (static semantics) | ArgFuscator's ten modifiers on 71 Windows profiles, as an over-approximating chain of symbolic transducers τ⁺ | Same τ⁺. Theory for arbitrary relations and for the iterated attacker |
| Decision | Satisfiability over event semantics; certificates for refutations | Universal robustness τ(L_v ∩ D) ⊆ L_v per realisable assignment; exact per-command decision | The same decision, with a certificate for each ROBUST verdict |
| Repair | — | Polarity-aware widening (hardening) with checked P1 and P3 | The **least** repair ρ(L) with a certified P5. Characterisation of the iterated attacker (τ*, one-shot-suffices criterion). **Theorem W**: there is no least, and no minimal, repair in Sigma's wildcard fragment |
| Verification | Independent certificate checker; Z3, oracle and RSigma cross-checks | Coq (`Robust.v`: reduction, hardening P1/P3); independent replay of evasions; sampled cross-check of ROBUST | A Coq-verified, extracted checker for image, inclusion, chain, robust, repair, least and evadable claims (`Pcc.v`), wrapped as `pcc-check`. Theorem W is machine-checked (`NoLeast.v`) |
| TCB | Checker and parser | Python decision procedure (no proof checker for ROBUST) | Coq kernel, extraction and parser, plus the explicit binding TCB (FORMAL_CONTRACT §5) |
| Complexity | — | — | PSPACE-completeness of robustness; a certificate-size lower bound under NP ≠ PSPACE (paper) |
| Data | SigmaHQ history (10,415 edits) | SigmaHQ process-creation × ArgFuscator profiles; AMIDES attack and benign corpora | Same data, as the certification input |
| Negative results | — | Correction record: an earlier model was unsound | Proposition A as first stated was false for multi-character flips; fixed and recorded (ADVERSARIAL_REVIEW R1). BMP restriction found and documented |

## Overlap assessment

- **INFINITY versus the submitted paper.** The question, attacker, decision procedure and
  theory are all different. The only overlap is the reused rule semantics: INFINITY builds
  on RuleProof's compiler. A second paper should cite the first for the semantics and claim
  none of its contributions.
- **INFINITY versus OMEGA.** OMEGA is not published. If OMEGA and INFINITY are written up
  together, they form one paper: the decision, hardening and evaluation come from OMEGA; the
  certificates, least repair and Theorem W from INFINITY. Splitting them into two papers would
  produce two thin, overlapping papers. Recommendation: **one** second paper.

## Venue assessment (advisory; the author decides)

| Venue type | Fit | Main risk |
|---|---|---|
| Security, top tier (IEEE S&P, USENIX Security, CCS, NDSS) | Medium. The new attack-surface framing and the large evaluation help | SPECTRA (S&P 2026) sets the bar for operational relevance. Reviewers will ask about procedure-level attacks (L01) and about execution equivalence (L05) |
| Security, applied (ACSAC, RAID, ESORICS, DIMVA) | **High** | Novelty must be stated narrowly. The closest prior work is Rubin–Jha–Miller and Dalla Preda et al. |
| Formal methods (CAV, TACAS, FM, iFM) | Medium–high for certificates plus Theorem W, as an application paper | Checker architecture follows Boyer–Genet–Jensen (IJCAR 2008); Theorem W(b) is an instance of dot-depth-1/2 theory. Present it as an application |
| Journal (Computers & Security, TOPS, JCS) | High as an extended version, after the conference paper | The overlap with COSE-D-26-07858 at the same journal must be declared |

No outcome is guaranteed. These assessments are internal opinions, not reviews.
