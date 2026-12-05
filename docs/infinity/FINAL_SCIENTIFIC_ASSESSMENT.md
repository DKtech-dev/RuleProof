# Final scientific assessment (RULEPROOF INFINITY)

Status: **provisional**, 2026-12-05, session `session_01BF5JDziyvt54SEPs4Jsmy5`. Experiments
that were still running when this was written are marked as such; no result is extrapolated.
All review referred to here is internal (the author's AI-assisted work and AI sub-agents). None
of it is independent external human peer review (L17).

Status values: PASS, PARTIAL, FAIL, BLOCKED, NOT APPLICABLE. A gate is PASS only when the
evidence named meets the gate as written, not a weaker version of it.

## Closure gates

| Gate | Status | Evidence | What is missing |
|---|---|---|---|
| G01 Differentiated contribution | PARTIAL | Three contributions absent from the submitted paper: certified least repair over transducer chains (P5 checkable, not only robustness); Theorem W (no least or minimal repair in Sigma's wildcard fragment), mechanised; a Coq-extracted certificate checker for class-level chain images. PUBLICATION_DIFFERENTIATION.md | Novelty is provisional. Theorem W(b) is an instance of known dot-depth-1/2 theory; the checker architecture follows Boyer–Genet–Jensen. Prior art was searched by an AI agent and several citations are UNVERIFIED (L18) |
| G02 Prior-art analysis | PARTIAL | PRIOR_ART_MATRIX.md | Citations must be checked by the author; no expert consulted |
| G03 Formal semantics | PASS | FORMAL_CONTRACT.md; `Pcc.v`, `Robust.v`, `NoLeast.v` definitions; `docs/concepts/semantics.md` for the rule dialect | The Python implementation is not proved to implement it (L08); R2-1 is an example of such a gap, found by testing |
| G04 Threat model | PASS | FORMAL_CONTRACT §1–2; L01–L05, L20 | — (its fidelity is G15) |
| G05 Sound robustness decisions | PARTIAL | E1 on pre-fix OMEGA records: 133 of 148 ROBUST pairs certified; 15 were unsound (exact counterexamples, one rule, R2-3), which shows that the certification layer catches real defects; T1 in Coq | E1 has not been run on post-fix (v3) records. τ ⊆ τ⁺ is empirical (L02). Certificates are not bound to rules (L21). The SNFA bridge had a soft end-of-line defect (R2-1), fixed; 3 of 768 pairs re-run |
| G06 Completeness / termination | PARTIAL | Termination: every decision is budgeted and reports UNDETERMINED/timeout instead of a verdict. Certificate completeness T20 (paper) | Completeness is not achieved in practice: budgets leave pairs undecided; least-repair certification does not fit the budget for large images (L14) |
| G07 Independently valid counterexamples | PARTIAL | OMEGA replays counterexamples on an exact per-command semantics and cross-checks with an independent implementation (`exp_crosscheck.py`); `evadable_ok` certificates | The cross-check stage of the re-run pipeline had not completed when this was written |
| G08 Certified detection preservation (P1) | PARTIAL | `repair_ok`/`least_ok` check H ⊇ L in Coq (T12) | E2 was not completed at corpus scale |
| G09 Certified repair robustness (P3) | PARTIAL | `repair_ok` checks τ⁺(L) ⊆ H (T12) | As G08 |
| G10 Controlled detection expansion | PARTIAL | Least repair characterises the minimum expansion (T4); `hardened_equals_least` measures OMEGA's avoidable expansion (H5) | E2 results incomplete |
| G11 Optimal repair or bounded approximation | PARTIAL | Least repair exists, is regular, and is certified as least (`least_ok`). Theorem W proves no optimum exists inside W⁺ | Corpus-scale certified least repairs not obtained (compute, L14, L19). Optimality against the iterated attacker (E3) is decided only one-sidedly: a non-closure is certified (`evadable` of H against itself), closure itself has not been decided on any corpus instance |
| G12 Machine-checked central results | PARTIAL | Checker soundness (T9–T13), least repair and iteration (T4–T8), universal reduction (T1–T3), Theorem W (T15–T18b), Proposition A (T19, `ClassAbs.v`), and the verified decision of its conditions for PCC 2 certificates (T19a, `CharStage.v`): Coq, axiom-free | For PCC 1 certificates (all corpus results so far) the producer's Proposition A conditions are checked only by Python (L11); E1c, which re-certifies them in PCC 2, has not run; extraction is trusted (L12); complexity results (T21–T23) and certificate completeness (T20) are paper proofs |
| G13 Independently verifiable certificates | PASS (class level) | `pcc-check`, extracted from Coq; tamper tests (`tests/test_pcert.py`, `tests/test_pcc2.py`). The class-to-character transfer is proved (`ClassAbs.v`). In PCC 1 its conditions are re-checked at run time by `pcert.check_wf`. In PCC 2 the checker decides them (`CharStage.v`) | Character level: implemented and tested, one real chain verified, corpus evidence pending (E1c). The character stages in a certificate are still the model's claim (L11, G14) |
| G14 Trusted computing base | PASS | FORMAL_CONTRACT §5 lists each item; Proposition A moved from paper proof to Coq, and its producer-side conditions are now checked by a short independent function (`check_wf`) instead of being trusted from the refinement code | — |
| G15 Attacker-model fidelity | PARTIAL | Transliteration from source with differential tests and replay | The generator was never executed (L02, L05; blocked by the environment's safety policy) |
| G16 Supported / unsupported boundaries | PASS | LIMITATIONS_REGISTER (BMP, surrogates, regex dialect, trimmed domain, IpToHex, procedure-level attacks) | — |
| G17 Backend semantic validation (declared scope) | PARTIAL | E4 (`experiments/infinity/data/backend_check.json`): emitted hardened rules load in pySigma 2.4 for 7 of 258 (R2-2); after validated portable translation all 258 convert with Splunk, Kusto and SQLite, and RE2 and PCRE2 agree with RuleProof's reference on all 537,256 sampled strings each | Lucene: 9 of 258 convert (pySigma rejects `\x` in classes) and its engine was not run; SIEMs were not run; agreement is sampled, not proved; the emitter itself still writes the Python-only dialect |
| G18 Complexity analysis | PASS (paper) | T21–T23: PSPACE-complete, hardness for one insertion transducer; FORMAL_CONTRACT §4. Checked by internal review | Not mechanised; not externally reviewed |
| G19 Algorithmic optimisation | PARTIAL | Class abstraction; bisimulation-quotient images; antichain inclusion; native `max`/`min` in the extracted checker (a 53 MB certificate from > 10 min to 216 s) | Least-repair certificates remain very large (L14) |
| G20 Corpus-scale evaluation | PARTIAL | 768 (rule, tool) pairs from SigmaHQ process_creation, all denominators reported | The re-run pipeline (E0) and E2 had not finished when this was written |
| G21 Representative independent data | PARTIAL | SigmaHQ (pinned), AMIDES SOCBED benign and attack data | No production telemetry; one rule category; Windows only |
| G22 False-positive analysis | PARTIAL | OMEGA's benign evaluation on AMIDES SOCBED | Empirical, one benign corpus (L10) |
| G23 Research baselines | FAIL | Internal ablations (six-modifier, regular-only) and OMEGA hardening vs least repair | No external research system was run as a baseline: AMIDES is a learned classifier, not a rule-repair method; no comparable certified-repair tool was found. The practitioner countermeasure `windash` was evaluated in OMEGA (`experiments/robustness/data/windash_gap.json`), but it is a modifier, not a repair method |
| G24 Ablations | PARTIAL | Six-modifier and regular-only ablations are registered stages of E0 | Not completed in this session |
| G25 Sensitivity analysis | PARTIAL | `crosscheck_sensitivity.py` registered | Not completed in this session |
| G26 Independent internal reproduction | PARTIAL | Independent cross-check implementation; certificates rechecked by a separately written, Coq-extracted checker; bridge-vs-engine differential (R2-1) | No reproduction by another person |
| G27 Adversarial falsification | PASS (internal) | ADVERSARIAL_REVIEW R1 (8 findings, one CRITICAL) and R2 (2 MAJOR); each found real defects | Internal only (L17) |
| G28 Critical findings resolved or characterised | PASS | Every R1/R2 finding has a disposition and evidence | — |
| G29 Production-quality implementation | PARTIAL | Tests (`tests/`), typed errors instead of asserts, budgets, exit codes | Research code; the emitter's regex dialect is not deployable without translation (R2-2) |
| G30 Reproducible artifact | PARTIAL | REPRODUCTION_GUIDE.md; pinned inputs; drivers and summaries committed | Third-party data cannot be redistributed; full runs need hours of compute |
| G31 Claim-to-evidence traceability | PARTIAL | Manuscript numbers are tied to named files; EVIDENCE_MANIFEST.json | Several manuscript numbers are still [PENDING] |
| G32 Differentiation from the submitted paper | PASS | PUBLICATION_DIFFERENTIATION.md; the submitted manuscript and `main` untouched | — |
| G33 Integrity and disclosure documentation | PARTIAL | AI_ASSISTANCE_DISCLOSURE.md; HUMAN_VALIDATION_REQUIRED.md | The author must review the disclosure and decide on restoring the original commit provenance (HUMAN_VALIDATION_REQUIRED item 1) |
| G34 Submission-quality manuscript | FAIL | `docs/infinity/manuscript/manuscript.md` is a draft | Pending numbers, unverified citations, no conclusion, no human review |
| G35 Honest closure assessment | PASS | This document | — |

## Ceiling assessment (mission §25)

- **Is a stronger result available?** Yes, in three directions. (1) Check the partition conditions
  inside the checker. This has been done since this assessment was first written: PCC 2
  certificates and `CharStage.v`, decided by the extracted checker. What remains is to apply it
  to the corpus (E1c) and the binding of the character stages to the generator. (2) A binding checker that rebuilds the automata
  from (rule, profile), removing L21. (3) Extend Theorem W to further rule shapes and modifiers; the letter case turned out to be
  covered by the existing hypotheses, and `NoLeastLetters.v` now instantiates it.
- **Unresolved weaknesses or unnecessary assumptions?** τ ⊆ τ⁺ is assumed from transliteration
  (L02); the trimmed domain is a modelling choice (L09); the BMP restriction (L20).
- **A stronger guarantee or more optimal repair?** The least repair is already optimal
  semantically. What is missing is *certified least repairs at scale* and a deployable
  representation of them (portable regexes are validated but not emitted).
- **Can the attacker model be more faithful?** Only by executing ArgFuscator in an isolated
  sandbox, which this environment's policy does not authorise.
- **Can the evidence be stronger?** Yes: complete E0/E2/E3, external backends (Lucene, real SIEMs),
  production telemetry, and external expert review.
- **Could an independent implementation invalidate the result?** It could find modelling or
  bridge defects of the kind R2-1 was. Internal differential testing found that one; the
  checker would not have, because the defect was upstream of the certified objects (L21).
- **Does prior art undermine novelty?** Partly: W⁺ non-membership is an instance of known theory
  and the checker architecture is known. The combination applied to detection-rule repair, with
  certified least repairs, appears new, subject to the author's verification of the citations.
- **What would a skeptical reviewer say?** "The guarantee is relative to a transliterated model
  that was never executed; the certified objects are not bound to the rules; least-repair
  certification does not scale to the corpus; the regexes produced do not load in pySigma
  without a translation layer; all review was internal."
- **Can the system be more useful?** Emitting validated portable regexes directly and minimising
  least repairs into readable Sigma would make the output deployable.
- **Is further work likely to advance the science?** Yes for the binding checker and the
  in-checker validation of the partition conditions (they change what is certified). Incremental
  for more compute.
