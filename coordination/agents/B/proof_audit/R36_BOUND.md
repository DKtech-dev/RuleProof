# R36: extracted `nat` as OCaml `int` (account B)

Question: `PccExtract.v` uses `ExtrOcamlNatInt`, so Coq `nat` becomes OCaml `int`, and the
Coq proofs (about unbounded naturals) transfer to the binary only if no extracted operation
overflows on accepted inputs and each agrees with its `nat` meaning.

## Assumptions

- A1. 64-bit OCaml, `Sys.int_size = 63` (max_int = 2⁶² − 1). Checked on this host (OCaml 4.14.1:
  `Sys.int_size` prints 63). The driver does not check it; on a 32-bit build `1 lsl 40` is
  unspecified and the argument fails. Recommendation: `assert (Sys.int_size >= 63)` at start-up.
- A2. The extraction directives map only the functions I list below to native code, and the
  rest of the extracted code is the structurally recursive Coq code (read in `pcc/extracted`).

## Argument

1. **Inputs.** `driver.ml` `nat` accepts a token only if `int_of_string_opt` gives n with
   0 ≤ n < 2⁴⁰. Every state, class and code point in a certificate is therefore < 2⁴⁰. (The
   parser accepts non-decimal spellings such as `0x10`, `0b11`, `1_000`, `+5`, `-0`, `0u5`;
   these denote the same bounded value, so this is not a soundness issue, but the documented
   format is narrower than what is accepted. Out-of-range and negative values, including hex
   that wraps to a negative int, are rejected; tested with a copy of the function.)
2. **Arithmetic that creates numbers** (read in the extracted code):
   - `succ`, `add` on bounds/sizes: results ≤ 2⁴⁰ + small constants, or sums of list lengths;
   - `union_nfa` renames states to 2q and 2q + 1: < 2⁴¹ + 1;
   - interval cover fuel `hi − lo + 2`, `expand` = `seq lo (hi + 1 − lo)`: start + length ≤ 2⁴⁰ + 1;
   - `sub` is extracted as `max 0 (n − m)`, which matches truncated `nat` subtraction;
   - list lengths and fuel derived from them (`|edges| + 1`) are bounded by memory, far below 2⁶².
   All are < 2⁶² − 1, so no operation overflows, and each native operation equals its `nat`
   counterpart on these values.
3. **Comparisons** (`=`, `<=`, `Nat.max`, `Nat.min`) on non-negative ints agree with `nat`.
4. **Resource exhaustion.** Expanding a huge interval or deep recursion can exhaust memory or
   stack; the driver maps `Stack_overflow` and `Out_of_memory` to `ERROR ... (no verdict)`,
   exit 3. That is incompleteness, not unsoundness. Other uncaught OCaml exceptions would exit
   with code 2 (the same code as MALFORMED) and no VERIFIED line; I found no path that raises
   one, but did not prove it.

Conclusion: under A1 and A2, every value reaching extracted arithmetic is < 2⁴² and no
overflow occurs, so the extracted checker computes the same booleans as the Coq functions on
accepted inputs. This is a hand argument over the extracted code, not a machine-checked proof;
the extraction mechanism and the OCaml compiler remain in the TCB (T14).

## Shift test (evidence)

`r36_shift_test.py` builds random toy certificates (from `toy_t20_completeness.py`) and runs
`pcc-check` on a robust and a least certificate per instance, each twice: as built, and with
every NFA/SFT state number shifted by OFF = 2³⁹ − 17 (the least certificate's H adds a second
offset, so its states approach 2⁴⁰ and the union construction's 2q + 1 approaches 2⁴¹). A third
run per instance shifts A's states by 2⁴⁰ and must be MALFORMED. Output
`r36_shift_output_seed4_n500.json` (500 instances): 1000/1000 shifted certificates got the same
exit code as the unshifted ones (robust: 363 VERIFIED→VERIFIED, 137 REJECTED→REJECTED; least:
500 VERIFIED→VERIFIED), and 500/500 runs with states ≥ 2⁴⁰ were MALFORMED.

Disclosure: my first run used a larger offset and reported 500/1000 differing verdicts. All of
them were least claims whose union-renamed states (2q + 1) had reached ≥ 2⁴⁰ in the H automaton
written by my generator, so the driver correctly answered MALFORMED. The error was in my test
design, not in the checker; I lowered OFF and re-ran. The first run's output was not kept.
