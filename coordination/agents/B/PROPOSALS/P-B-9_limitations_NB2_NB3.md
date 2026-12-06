# P-B-9 (for N-B-2 and N-B-3). Targets: LIMITATIONS_REGISTER (two rows, or text added to existing rows on the TCB and the event model); FORMAL_CONTRACT §5 (TCB)

The coordinator invited this proposal (INBOX 2026-12-06 15:02). Both items are scope
statements. Neither changes a result.

1. **N-B-2: the 63-bit integer assumption in the TCB.** Suggested wording:

   > The argument that the checker's numbers are exact (R36) assumes OCaml's native `int` is 63
   > bits, as it is on 64-bit platforms. The driver does not check `Sys.int_size`. On a 32-bit
   > build, numbers below the driver's 2⁴⁰ bound could overflow.

   This needs a one-line guard in the driver, `assert (Sys.int_size >= 63)`. B may not edit
   `pcc/` or `formal/`; the owner should add it.

   Also: "The driver's number parser accepts OCaml literal syntax (`0x..`, `0b..`, `1_000`,
   `+5`, `-0`, `0u5`). This is wider than the documented format but does not affect soundness:
   each spelling denotes the same integer, and the bound check applies after parsing."
   Evidence: `proof_audit/R36_BOUND.md`.

2. **N-B-3: absent event fields.** Suggested wording:

   > `Robust.v` models an event as a total map from fields to strings. A Sigma condition on a
   > field that is absent or null in a real event is not modelled. Results are stated for events
   > in which every field the rule reads is present.

   Evidence: `proof_audit/AUDIT.md` (event model) and `proof_audit/COQ_STATEMENT_MAP.md`.
