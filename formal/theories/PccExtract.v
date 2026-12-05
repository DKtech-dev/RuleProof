(* Extraction of the certificate checkers to OCaml (pcc/extracted/pcc_checker.ml).
   nat is extracted to OCaml's int (ExtrOcamlNatInt): state and class numbers in certificates
   are bounded far below max_int, and the driver rejects negative numbers. *)
From RuleProof Require Import Pcc.
From Coq Require Import Extraction ExtrOcamlBasic ExtrOcamlNatInt ExtrOcamlZInt.
Extraction Language OCaml.
Extraction "../pcc/extracted/pcc_checker.ml" check_robust check_repair check_least check_evadable
  check_stage check_incl check_chain last_nfa union_nfa.
