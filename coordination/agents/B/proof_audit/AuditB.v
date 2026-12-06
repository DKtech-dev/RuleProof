(* Account B audit: Print Assumptions on every theorem named in THEOREM_LEDGER.md (T1-T19a). *)
From RuleProof Require Import Robust Pcc NoLeast NoLeastLetters ClassAbs CharStage.
(* T1-T3: Robust.v *)
Print Assumptions universal_reduction.
Print Assumptions universal_reduction_converse.
Print Assumptions universal_reduction_iff.
Print Assumptions image_cover.
Print Assumptions image_conj.
Print Assumptions closed_conj.
Print Assumptions hardening_p1.
Print Assumptions hardening_p3.
Print Assumptions hardening_sound.
(* T4-T8: Pcc.v Lattice *)
Print Assumptions least_repair.
Print Assumptions rho_idempotent_iff.
Print Assumptions cl_least_closed.
Print Assumptions one_shot_suffices.
Print Assumptions one_shot_iff.
Print Assumptions iterated_robust_iff.
(* T9-T13 *)
Print Assumptions stage_ok.
Print Assumptions incl_ok.
Print Assumptions chain_ok.
Print Assumptions robust_ok.
Print Assumptions repair_ok.
Print Assumptions least_ok.
Print Assumptions evadable_ok.
Print Assumptions accepts_ok.
Print Assumptions reject_ok.
Print Assumptions tr_ok_sound.
Print Assumptions wchain_sound.
Print Assumptions union_lang.
(* T15-T18b: NoLeast.v, NoLeastLetters.v *)
Print Assumptions rho_eq.
Print Assumptions R_least.
Print Assumptions W_overshoots.
Print Assumptions R_not_W.
Print Assumptions no_least_W.
Print Assumptions no_minimal_W.
Print Assumptions R_least1.
Print Assumptions no_least_W1.
Print Assumptions no_minimal_W1.
Print Assumptions Rci_not_W.
Print Assumptions no_least_W_ci.
Print Assumptions no_minimal_W_ci.
Print Assumptions no_least_letters.
Print Assumptions no_minimal_letters.
Print Assumptions not_W_letters.
(* T19, T19a *)
Print Assumptions reflects_img.
Print Assumptions reflects_chain.
Print Assumptions robust_chars.
Print Assumptions repair_chars.
Print Assumptions least_chars.
Print Assumptions kind_wf.
Print Assumptions cstage_wf.
Print Assumptions robust_c_ok.
Print Assumptions repair_c_ok.
Print Assumptions least_c_ok.
(* Statements, for the statement map *)
Check universal_reduction_iff.
Check least_repair.
Check one_shot_iff.
Check iterated_robust_iff.
Check stage_ok.
Check incl_ok.
Check least_ok.
Check evadable_ok.
Check W_overshoots.
Check no_least_W.
Check no_minimal_W.
Check reflects_img.
Check robust_c_ok.
Check least_c_ok.
