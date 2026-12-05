# Adversarial review log (RULEPROOF INFINITY)

**This is internal review.** Every review below was carried out by an AI sub-agent (Claude
Code) instructed to falsify the work. It is not external peer review, and no claim on this
branch should present it as such (LIMITATIONS_REGISTER L17).

## Review R1 (2026-12-05): checker, Theorem W, TCB, novelty

**Scope.** The reviewer tried:

- to make `pcc-check` accept a false claim;
- to find a mismatch between the Coq statements and the documents;
- to find omissions from the TCB;
- to find overstated novelty.

**Method.** The reviewer built its own copy of the checker and wrote adversarial certificates
(`t1`–`t10`). It re-extracted the checker and compared the result byte for byte, and wrote
differential scripts. Its scratch files are in the session scratchpad and are not committed.

| # | Severity (reviewer) | Finding | Disposition | Evidence of fix |
|---|---|---|---|---|
| 1 | CRITICAL | Proposition A as stated ("fixed class word") is false for multi-character case flips (ß → "SS"). A VERIFIED `least` claim was wrong at character level: the class of 'S' was {I, S}, so "II" was accepted | **Accepted and fixed.** Every character written by a multi-character flip is now a singleton class, and Proposition A is restated. No least-repair experiment had run yet | `pcert._multi_flip_chars`; `test_multi_character_flip_least_is_exact`; `test_class_abstraction_differential`. A mutation check (removing the fix) makes both tests fail |
| 1b | (found while fixing 1) | `_flip_word` cached by `id(partition)`, so a freed partition's id could be reused and return stale flip words | **Fixed.** The cache now lives on the partition. OMEGA's `id()` caches were audited and are safe: each checks identity or keeps its key object alive | the differential test caught it |
| 2 | MAJOR | Certificates are not bound to the rule or profile. §5 omitted the producer code that builds the certified objects. `assert` checks are removed under `python -O` | **Accepted.** §5 item 5 now lists the binding code, and the asserts became exceptions. A binding checker was not built (L21) | FORMAL_CONTRACT §5; `pcert.py` |
| 3 | MAJOR | An undocumented BMP restriction on inputs, which also affects **OMEGA's** verdicts | **Accepted.** Documented in FORMAL_CONTRACT §1, in L20, and as a note added to OMEGA's `docs/robustness-hardening.md` §6. The submitted manuscript is unaffected: it has no ArgFuscator robustness claims | as listed |
| 4 | MAJOR | "SPURIOUS" depends on the chosen class representative | **Accepted.** Renamed SPURIOUS_FOR_REPRESENTATIVE and documented as inconclusive (TCB item 8, L22). It never affects a CERTIFIED verdict | `exp_certify.exact_recheck` |
| 5 | MINOR | The class-table validation is irrelevant to the class-level claim. `Pcc.v` cited a non-existent `pcc/validate.ml` | **Fixed.** §5 item 2 reworded and the `Pcc.v` comment corrected; extraction output unchanged | `Pcc.v` header |
| 6 | MINOR | Theorem W is case-sensitive, but Sigma is case-insensitive by default | **Fixed by mechanisation.** `Rci_not_W`, `no_least_W_ci` and `no_minimal_W_ci` cover caseless x, y, ^, z. Letters are argued only | `NoLeast.v`; `formal/build-infinity.log` |
| 7 | MINOR | The Coq "repair" is closure-based, while P5 uses the one-shot P1 ∧ P3 | **Fixed by mechanisation.** `R_least1`, `no_least_W1`, `no_minimal_W1` | `NoLeast.v` |
| 8 | MAJOR | Novelty: W⁺ is dot-depth 1/2 (polynomial closure). Part (b) is an instance of known theory (Pin–Weil; Place–Zeitoun) | **Accepted.** Theorem W is now presented as an application to repair. The citations are marked UNVERIFIED for the author to check | FORMAL_CONTRACT §3.3; PRIOR_ART_MATRIX; THEOREM_LEDGER T18 |

**What the reviewer tried that did not break anything:**

- re-extraction is byte-identical;
- integer overflow is impossible within the parser's 2^40 bound;
- a huge class count gives a resource error, not a verdict;
- labels with out-of-range classes are MALFORMED;
- an evadable claim with empty stages is REJECTED;
- empty initial sets and empty invariants are vacuous but true;
- truncated files and duplicate names are MALFORMED;
- the theorem statements match §3.4 at class level;
- `NoLeast.v` has no vacuous hypotheses;
- the PSPACE arguments check out.

**Residual risk.** The reviewer found no false *class-level* claim the checker accepts. The
character-level reading depends on the TCB items in FORMAL_CONTRACT §5. Proposition A is
supported by a paper proof and a differential test, not by mechanisation.
