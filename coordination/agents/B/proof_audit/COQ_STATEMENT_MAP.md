# Coq statement ↔ paper statement map (account B)

Paper statements: THEOREM_LEDGER.md rows and FORMAL_CONTRACT.md §3 at the frozen start
(`ca9d24a`). "Match" means I read the Coq statement (not only its name) and it says what the
paper statement says, with the listed hypotheses. All Coq theorems below print "Closed under
the global context" (`print_assumptions_B.txt`).

| Ledger | Paper statement (short) | Coq (file: name) | Match | Hypotheses / notes |
|---|---|---|---|---|
| T1 | robust ⇔ τ(L_v ∩ D) ⊆ L_v for every realisable v | Robust.v: `universal_reduction`, `universal_reduction_converse`, `universal_reduction_iff` | yes | v ranges over `val_of o s` of matched events; D via τ ∩ (D × Σ*); absent/null fields not modelled |
| T2 | image cover, conjunction splitting | Robust.v: `image_cover`, `image_conj`, `closed_conj` | yes | – |
| T3 | P1 and P3 of polarity-aware widening | Robust.v: `hardening_p1`, `hardening_p3`, `hardening_sound` | yes | P3 and soundness assume the per-assignment inclusion of images into the widened languages; the statement says so |
| T4 | ρ(L) least with P1, P3 | Pcc.v: `least_repair` | yes | arbitrary relation τ |
| T5 | ρ idempotent ⇔ ρ(L) τ-closed | Pcc.v: `rho_idempotent_iff` | yes | – |
| T6 | τ*(L) least τ-closed superset | Pcc.v: `cl_least_closed` | yes | – |
| T7 | τ*(L) = ρ(L) ⇔ ρ(L) closed | Pcc.v: `one_shot_suffices`, `one_shot_iff` | yes | "decidable" part is a paper remark (regularity, Elgot–Mezei), not in Coq |
| T8 | iterated robustness ⇔ τ-closed | Pcc.v: `iterated_robust_iff` | yes | – |
| T9 | `check_stage` ⇒ L(B) = T(L(A)) | Pcc.v: `stage_ok` | yes | class alphabet |
| T10 | `check_incl` ⇒ L(S) ⊆ L(T) | Pcc.v: `incl_ok` | yes | fuel-bounded closure: sound for any fuel |
| T11 | chain composition | Pcc.v: `chain_ok` | yes | – |
| T12 | robust, repair, least claims | Pcc.v: `robust_ok`, `repair_ok`, `least_ok` | yes | `least_ok`: L(H) = L(A) ∪ chain(L(A)) and P5 over all languages H′ (not only regular ones) |
| T13 | evadable claim | Pcc.v: `evadable_ok`, `accepts_ok`, `reject_ok`, `tr_ok_sound`, `wchain_sound` | yes | – |
| – | union used by `least` | Pcc.v: `union_lang` | yes | – |
| T14 | extraction | PccExtract.v | n/a | trusted; see R36_BOUND.md |
| T15 | W(a): ρ(L) = Σ*x^*yΣ* is the least robust repair | NoLeast.v: `rho_eq`, `R_least` | yes | x, y, ^, z pairwise distinct (6 hypotheses) |
| T16 | overshoot | NoLeast.v: `W_overshoots` | yes | W⁺ = `pb` (positive Boolean wildcard formulas) |
| T17 | W(b): ρ(L) ∉ W⁺ | NoLeast.v: `R_not_W` | yes | – |
| T18 | W(c, d): no least, no minimal robust repair in W⁺ | NoLeast.v: `no_least_W`, `no_minimal_W` | yes | repair = W⁺ superset of L closed under caret insertion |
| T18a | one-shot reading | NoLeast.v: `R_least1`, `no_least_W1`, `no_minimal_W1` | yes | S ⊇ L and τ(L) ⊆ S |
| T18b | case-insensitive | NoLeast.v: `Rci_not_W`, `no_least_W_ci`, `no_minimal_W_ci`; NoLeastLetters.v: `no_least_letters`, `no_minimal_letters`, `not_W_letters` | yes | fold hypotheses fx, fy, fc, fz, fc_only; checked for RuleProof's fold over all code points (`ci_fold_hypotheses_output.json`) |
| T19 | Proposition A | ClassAbs.v: `reflects_img`, `reflects_chain`, `robust_chars`, `repair_chars`, `least_chars` | yes | `reflects L M := ∀w, L w ↔ M (map cls w)`; wf conditions explicit |
| T19a | PCC 2 decision of the conditions | CharStage.v: `kind_wf`, `cstage_wf`, `robust_c_ok`, `repair_c_ok`, `least_c_ok` | yes | over nat characters; driver excludes the reserved class ≥ 0x110000 from labels |
| T20 | completeness | – (paper) | – | AUDIT.md: verified with scope note |
| T21 | PSPACE membership | – (paper) | – | AUDIT.md: gap, CH-B-2 |
| T22 | PSPACE hardness | – (paper) | – | AUDIT.md: verified with scope note |
| T23 | certificate size | – (paper) | – | AUDIT.md: verified; CH-B-3 on contract wording |
