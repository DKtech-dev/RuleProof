# External expert review package (approval C, prepared 2026-12-05)

The author selects and authorises the reviewer. This file is the reviewer's entry point. Nothing
has been sent to anyone.

The work has had several internal AI reviews: R1–R5, a citation-claim audit, an originality
audit and a clean-room binder. None is external human review, and **the reviewer's assessment
must be independent of them**.

## 1. What to read, in order

| # | Document | Why |
|---|---|---|
| 1 | `docs/infinity/manuscript/manuscript.md` | The paper (draft; numbers marked [PENDING] are not yet measured) |
| 2 | `docs/infinity/FORMAL_CONTRACT.md` | Objects, properties, theorems and their status (Coq, paper or empirical), the trusted base (§5) |
| 3 | `docs/infinity/THEOREM_LEDGER.md` | Every theorem, where it is proved, and what is only on paper |
| 4 | `formal/theories/*.v` (`Pcc.v`, `ClassAbs.v`, `CharStage.v`, `NoLeast.v`, `NoLeastLetters.v`, `Robust.v`) | Machine-checked parts, axiom-free (`Print Assumptions`) |
| 5 | `docs/infinity/LIMITATIONS_REGISTER.md` | L01–L27 |
| 6 | `docs/infinity/EXPERIMENT_REGISTRY.md` | Experiments, each registered before it ran |
| 7 | `docs/infinity/ADVERSARIAL_REVIEW.md`, `manuscript/CITATION_CLAIMS_AUDIT.md`, `manuscript/ORIGINALITY_AUDIT_SUMMARY.md` | Internal findings and how they were resolved |
| 8 | `docs/infinity/manuscript/REJECTION_RISK_REGISTER.md` | Known weaknesses and their status |
| 9 | `docs/infinity/REPRODUCTION_GUIDE.md` | How to rebuild and rerun |

## 2. Claimed contributions (after the originality audit)

1. An exact decision of robustness for Sigma rules against a symbolic over-approximation τ⁺ of
   ArgFuscator (71 profiles of 68 Windows executables), with a Coq-proved reduction to regular
   inclusions.
2. Proof-carrying certificates for chains of symbolic transducers, including **exact image**
   certificates that make the least repair (P5) checkable. The checker is extracted from Coq.
3. An evaluation on SigmaHQ process-creation rules, with every denominator reported, baselines,
   false positives on public enterprise telemetry (OpTC), and back-end deployability (E7).

Known or elementary, and not claimed as new:
- the least repair ρ(L) = L ∪ τ(L);
- the iterated-attacker criterion;
- PSPACE-completeness (Karandikar–Niewerth–Schnoebelen);
- the certificate-size bound;
- Theorem W, as an instance of dot-depth-1/2 and Moore-family facts.

## 3. Reproduction

- **Build.** Coq 8.18.0 with OCaml 4.14.1. Compile `formal/theories` in a scratch copy (the
  repository's `formal/build.sh` overwrites its log). `make -C pcc` builds `pcc-check`.
- **Tests.** `pytest tests/`. The binder's own tests: `pytest independent/binder/tests`.
- **Experiments.** The command for each is in EXPERIMENT_REGISTRY.md. Third-party data (SigmaHQ,
  ArgFuscator, AMIDES, OpTC) is fetched at the pinned versions and is not redistributed.
- **Hardware.** The runs used 4 cores and 15 GB of RAM. Wall-clock timeouts are recorded.

## 4. Questions for the expert

**Theory and proofs**
1. Are the paper-only proofs correct: membership in PSPACE (T21), the restated hardness (T22),
   the size bound (T23) and Proposition 4? Is anything claimed beyond what is proved?
2. Does the Coq development state what the paper says it states? In particular: does
   `Pcc.v`'s soundness theorem connect the extracted checker's verdict to the semantic claim
   with no hidden assumption? Does `CharStage.v` justify character-level conclusions from
   class-level checks, including multi-character case mappings?
3. Is the remaining trusted base (FORMAL_CONTRACT §5, R5-2) acceptable for the word
   "certified"? How should the binding gap (L21) be described while only the rule side is
   independently checked?

**Originality**
4. Are the exact image certificates (functional bisimulation plus certified dead set) new, as
   far as you know? Is anything comparable in CeTA, Kan–Lin (CPP 2026), regular-model-checking
   certificates, or verified automata libraries?
5. Is the framing of the known results (§2 above) fair, neither overclaiming nor underselling?

**Method and evaluation**
6. Is τ⁺ a defensible attacker model? What would you need to accept a ROBUST verdict as
   meaningful for defenders (E9 Windows validation, L25)?
7. Are the baselines (B0 original, B1 `windash`, B2/B3 normalisation, B4 AMIDES, H hardening,
   ρ least repair) fair and sufficient? Is anything obviously missing?
8. Is the false-positive evidence (SOCBED plus OpTC, one organisation, 2019) adequate for the
   claims made? What claim would you forbid?
9. Are the statistics adequate: exact Clopper–Pearson intervals, no significance testing,
   every denominator?

**Presentation and ethics**
10. Is the paper understandable to a Computers & Security or TDSC reader outside formal
    methods? What should move to the appendix?
11. Is the dual-use handling adequate (aggregates only; one finding withheld pending
    responsible disclosure)?

## 5. What the reviewer is asked to return

A short written report: major and minor issues, a verdict per question, and an overall judgement
(e.g. accept / minor / major / reject) for Computers & Security and for TDSC. The author decides
how it is acknowledged; it is reported as external expert feedback only if it really took
place.
