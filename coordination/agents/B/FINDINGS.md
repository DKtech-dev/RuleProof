# Account B findings and challenges

Append-only. Challenge records use the fields of COORDINATION.md section 8 (ID CH-B-<n>).

## CH-B-1 — KNS 2016 Prop. 7.1 is for NFA input, not "robustness" in general

- Finding: manuscript Theorem 3 (§5.4, line 623 at `ca9d24a`) and §2 (line 132) say robustness
  against arbitrary insertion "is upward-closedness ... shown PSPACE-complete" by Karandikar,
  Niewerth and Schnoebelen 2016, Prop. 7.1. Prop. 7.1 (opened and read by B, see
  `prior_art/SEARCH_LOG.md`) is for languages given by NFAs; for DFAs the same paper gives
  NL-completeness (Prop. 7.2). The sentence needs "for languages given by NFAs or regular
  expressions".
- Severity: minor.
- Evidence: KNS text, Props. 7.1 and 7.2 (B's search log Q-entries for KNS); manuscript lines
  128–134, 622–626.
- Affected: manuscript §2 and §5.4; PRIOR_ART_MATRIX.md (if it repeats the sentence).
- Proposed correction: `PROPOSALS/P-B-1_KNS_scope.md`.

## CH-B-2 — T21 (PSPACE membership) is false as written for an arbitrary decidable label algebra

- Finding: "Deciding τ(L ∩ D) ⊆ L, for L given by an NFA or a regular expression and τ a
  composition of SFTs over a decidable label algebra, is in PSPACE" (manuscript Theorem 2;
  FORMAL_CONTRACT §4). With a decidable but not-PSPACE label algebra, robustness encodes a
  non-PSPACE set. The proof sketch is correct for label predicates decidable in polynomial
  space, which covers RuleProof's code-point-interval labels. Also unstated: D must be given as
  an automaton; the extension from NFA/regex languages to Sigma rules (via T1) is not written.
- Severity: major (a stated theorem is false as written; the correction is one hypothesis and
  does not affect any experimental claim).
- Evidence: proof in `proof_audit/AUDIT.md` § T21 (space hierarchy theorem gives decidable
  K ∉ PSPACE; predicate x with ⟦x⟧ = Σ iff x ∈ K; instance L = {a}, τ: x-labelled a→b; τ(L) ⊆ L
  iff x ∉ K).
- Affected: manuscript §5.4 Theorem 2; FORMAL_CONTRACT §4; THEOREM_LEDGER T21.
- Proposed correction: `PROPOSALS/P-B-2_T21_label_algebra.md`.

## CH-B-3 — FORMAL_CONTRACT §3.4 says "exponential" where only "superpolynomial" follows

- Finding: FORMAL_CONTRACT §3.4 "Worst-case exponential certificates are therefore unavoidable
  unless NP = PSPACE". The argument (T22 + NP membership) gives only superpolynomial. The
  manuscript's Corollary 1 already says "superpolynomial" correctly. Both should also state the
  scope: instances with general regular-expression rules and the arbitrary-insertion transducer,
  not W⁺ rules or the ArgFuscator transducer.
- Severity: minor.
- Evidence: `proof_audit/AUDIT.md` § T23.
- Affected: FORMAL_CONTRACT §3.4; manuscript Corollary 1 (scope only).
- Proposed correction: `PROPOSALS/P-B-3_T23_wording.md`.

## Notes (not challenges)

- N-B-1: T20 completeness holds at class level; for PCC 2 it is conditional on Proposition A's
  well-formedness conditions; certificates may exceed the driver's 2⁴⁰ bound or memory.
  Suggest one sentence in FORMAL_CONTRACT §3.4 (`PROPOSALS/P-B-4_T20_scope.md`).
- N-B-2: the driver does not check `Sys.int_size`; R36 argument assumes 63-bit ints
  (`proof_audit/R36_BOUND.md`). The number parser also accepts `0x..`, `0b..`, `1_000`, `+5`,
  `-0`, `0u5`; harmless, but wider than documented.
- N-B-3: Robust.v does not model absent/null event fields; the event model text should say so.
