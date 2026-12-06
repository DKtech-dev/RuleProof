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

## CH-B-4 — E4: registry and manuscript say "all 258" rules / "all 1,814" regexes; the committed data say 257 and 1 not portable

- Finding: `experiments/infinity/data/backend_check.json` at `ca9d24a` (last changed in af645c9,
  the R4-1 re-run) has `rules_fully_translated: 257`, `pysigma_converted` portable splunk /
  kusto / sqlite = 257, `translation_outcomes` 1,456 validated (all strings) + 357 (trimmed) +
  1 `not_portable`, and 1,812 portable regexes compiled per engine. The registry (E4 Result,
  "All 1,814 regexes translate and validate (1,457 …)", "All 258 rules convert") and manuscript
  §7 ("A validated translation loads for all 258 in the Splunk, Kusto and SQLite backends") keep
  the pre-re-run numbers (a421839: 258, 1,457, 1,814), while the sample count was updated to
  537,256.
- Severity: blocker by the protocol's definition (a stated claim is false against its own data
  file); the impact is confined to E4/§7 and the correction is a change of numbers plus one
  sentence on the non-portable regex.
- Evidence: `stats/recompute_registry.py` → `stats/recompute_registry_output.json` key
  `E4_backend_check_json`; `git show a421839:experiments/infinity/data/backend_check.json` versus
  `ca9d24a`.
- Affected: EXPERIMENT_REGISTRY.md E4 Result; manuscript §7 regex-dialect bullet; any
  deployability claim built on "all 258".
- Proposed correction: `PROPOSALS/P-B-5_E4_numbers.md`.

## CH-B-5 — E0 ERROR breakdown miscounted; registration heading times inconsistent with commits

- Finding: (a) The 14 ERROR units per domain are 6 MemoryError (powershell 2, schtasks 1,
  curl 3) and 8 ValueError (6 "null": regsvr32 3, cscript, powershell, wscript; 2 "unsup"), not
  7 MemoryError (curl 4) and 7 ValueError (5 "null"). Total and identity across runs are right.
  (b) Heading times: E7–E9 say "registered 14:10 UTC" but were committed at 13:40; E10's heading
  said "registered 22:45 UTC" at its 22:24 commit and was silently changed to "22:24" in the
  result commit (22:38). Order is not affected.
- Severity: minor.
- Evidence: `stats/recompute_registry_output.json` (`E0.*.error_classes`);
  `stats/R38_REGISTRATION_TIMES.md`.
- Affected: EXPERIMENT_REGISTRY.md E0 "ERROR units"; E7–E10 headings.
- Proposed correction: state 6/6/2 with the tool counts; add a note to E10 that the heading
  time was corrected from 22:45 to 22:24, and to E7–E9 that the commit is 13:40.

## CH-B-6 — Clopper–Pearson intervals on censuses of clustered units are mis-scoped

- Finding: E1, E1c, E1-ii and E10 report CP intervals (e.g. flip rate 7.4% [4.5, 11.3], also in
  manuscript §7) treating 257 units as independent trials. They are the full population of
  ROBUST units, and strongly clustered by rule (19 flips from 4 of 62 rules; 232 of 257 ROBUST
  units from 55 rules with no CommandLine atom, CH-B-7). As sampling statements about SigmaHQ
  they are meaningless (census); as statements about a population of rules they overstate
  precision. Rule level: 4 of 62 rules flip, 6.5%, CP [1.8, 15.7]%.
- Severity: major (mis-scoped statistical claim; the counts themselves are right).
- Evidence: `stats/RECOMPUTATION.md` remark 1; `stats/SELECTION_BIAS_R33.md`.
- Affected: EXPERIMENT_REGISTRY.md E1, E1c, E1-ii, E10; manuscript §7 (and the abstract's 7.4%
  only if an interval is added); REJECTION_RISK_REGISTER R15 mitigation ("Clopper–Pearson
  intervals for every rate").
- Proposed correction: `PROPOSALS/P-B-6_census_intervals.md`.

## CH-B-7 — 232 of 237 certified scope-(ii) ROBUST units are rules that do not read the command line

- Finding: 232 of the 257 trimmed ROBUST units (90.3%; 55 of 62 rules) and 232 of the 237 units
  certified under scope (ii) (97.9%) come from rules with no `CommandLine` atom (they constrain
  Image, OriginalFileName, ParentImage, ParentCommandLine, Hashes …). For them L_v = Σ* for every
  assignment and robustness against any command-line rewriting is immediate. 253 of 278 E1 v3
  groups and 233 of 238 E1-ii groups have a one-state rule automaton. Only 5 certified
  scope-(ii) units (3 rules) involve a command-line constraint. No EVADABLE, UNDETERMINED,
  TIMEOUT or ERROR unit comes from such a rule. Nothing in the manuscript, registry or
  limitations register says this.
- Severity: major (the certified-ROBUST results are true but mis-scoped: a reader will take
  "237 certified ROBUST" as evidence about rules that inspect obfuscated command lines).
- Evidence: `stats/r33_features.py` (atoms from RuleProof's own loader), `stats/r33_tables.py`
  → `stats/r33_tables_output.md` section "Units whose rule has no CommandLine atom";
  `stats/SELECTION_BIAS_R33.md`.
- Affected: abstract and §8 (E1, E1-ii, E10 headline counts), EXPERIMENT_REGISTRY.md E1/E1c/
  E1-ii/E10, LIMITATIONS_REGISTER (new row), REJECTION_RISK_REGISTER R33.
- Proposed correction: `PROPOSALS/P-B-7_trivial_robust.md`.

## CH-B-8 — Theorem W relative to a length bound; extension to negated atoms (WS-B5, W4 of AI review 1)

- Finding:
  - **(a) Bounded domain.** On Σ^{≤N}, a least W⁺ repair exists: M_{N+1} and a smaller formula U_N agree with ρ(L). So the §5.3.3 sentence "a search for the best wildcard-only repair has no end point" is true only for unbounded command lines. What holds on a bounded domain is a size result. Every W⁺ formula that agrees with ρ(L) on Σ^{≤N} has size at least Σ_{k≤⌊(N−3)/2⌋}(k+2), and U_N has size N²/8 + O(N). The gap the review left open (linear vs O(N²)) is therefore closed up to lower-order terms. For N = 32,766 the minimum lies in [134,209,535; 134,291,457].
  - **(b) Negated atoms.** ρ(L) is not in the Boolean closure BW of wildcard languages. So parts (c) and (d) of Theorem W extend to Sigma conditions with negated command-line atoms. This supports the abstract's phrase "the fragment without regular expressions" once accepted.
  - **Bounded BW.** Only an Ω(√N) size bound against O(N²); open.
  - **Status.** Paper proofs by B, checked on small instances, not mechanised.
- Severity: minor. The theorem as stated is correct; the review's W4 already flagged the scope. This finding supplies the corrected statement.
- Evidence: `proof_audit/THEOREM_W_BOUNDED.md`; `proof_audit/thmW_bounded_check.py` and its output. The checks are:
  - an exhaustive check of U_N for N ≤ 10;
  - 400,000 random W⁺ formulas, 0 violations of the gap lemma;
  - all patterns of size ≤ n, for n ≤ 6, give 0 distinguishing patterns for the BW witnesses.
- Affected: manuscript abstract ¶3, §1 C2, §5.3.3, L15.
- Proposed correction: `PROPOSALS/P-B-8_thmW_bounded.md`.

## Notes added 2026-12-06 17:15 UTC

- N-B-4 (2026-12-06 17:15 UTC): manuscript references 27 and 53 carry [CHECK]. From
  Crossref metadata opened in this session:
  - Stockmeyer and Meyer, "Word problems requiring exponential time (Preliminary Report)",
    STOC '73, pp. 1–9, DOI 10.1145/800125.804029. The pages are confirmed.
  - Meyer and Stockmeyer, SWAT 1972, pp. 125–129, DOI 10.1109/SWAT.1972.29. Existence and pages
    are confirmed. I did **not** open the full text, so whether it contains the PSPACE result
    for plain expressions remains unchecked.
- N-B-2 and N-B-3 are now proposals (`PROPOSALS/P-B-9_limitations_NB2_NB3.md`).
- CH-B-8 update (2026-12-06 17:45 UTC):
  - The lower bound of Theorem W_N(b) is now mechanised in `proof_audit/BoundedW.v`, as `bounded_lower_bound` with gap lemma `f_gap`.
  - It is stated over `NoLeast.v`'s own `pb`, `psem`, `size` and `R`.
  - `Print Assumptions` prints "Closed under the global context" (`proof_audit/print_assumptions_BoundedW.txt`).
  - It was compiled as a single file with `coqc -R theories RuleProof` against FROZEN_START's theories.
  - The upper bound U_N and W(b′) remain paper proofs.
  - W_N is case-sensitive only.
- Correction (2026-12-06 17:14 UTC): two timestamps written in this file were wrong. I did not take them
  from `date -u`. The true times are the commit times:
  - "N-B-4 (2026-12-06 17:15 UTC)" was written at 17:08 UTC (commit 4050502);
  - "CH-B-8 update (2026-12-06 17:45 UTC)" was written at 17:14 UTC (commit aff7ec7).
  The KNS addendum in `prior_art/SEARCH_LOG.md` is headed 17:10 UTC; it was written at 17:07 UTC
  (commit 4271ba4). Some manifest rows said 17:05Z for files committed at 16:59 UTC (ab33a9b);
  they are corrected in place.
- CH-B-8 update (2026-12-06 17:16 UTC): the lower bound is now also mechanised under case-insensitive
  matching (`BoundedW.bounded_lower_bound_ci`, axiom-free). It is stated with `NoLeast.v`'s
  `psemi` and `Rci`, and assumes only that the fold fixes x, y, ^ and z.
- CH-B-8 update (2026-12-06 17:19 UTC): Theorem W_N is now mechanised in full (case-sensitive), axiom-free.
  `BoundedW.W_N`:
  - U_{⌊N/2⌋} agrees with R on Σ^{≤N}, with exact size Σ_{j<⌊N/2⌋}(j+4) + 2(⌊N/2⌋+3);
  - every agreeing W⁺ formula has size ≥ 2 + … + (K′+2) for 2K′+3 ≤ N.
  W(b′) remains a paper proof.
