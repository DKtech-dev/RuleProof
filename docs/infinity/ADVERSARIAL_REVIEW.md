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
| 6 | MINOR | Theorem W is case-sensitive, but Sigma is case-insensitive by default | **Fixed by mechanisation.** `Rci_not_W`, `no_least_W_ci` and `no_minimal_W_ci` cover any fold fixing x, y, ^, z; `NoLeastLetters.v` instantiates them for letters (`contains 'ab'`) | `NoLeast.v`; `formal/build-infinity.log` |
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
character-level reading depends on the TCB items in FORMAL_CONTRACT §5. Proposition A was
then supported by a paper proof and a differential test; it has since been mechanised
(`ClassAbs.v`), and the producer's compliance with its conditions remains trusted.

## R2: findings from backend-dialect validation (G17), 2026-12-05

Found while building the portable regex translation (`src/ruleproof/portable_regex.py`), by
differential testing of RuleProof's automata against Python `re`. Not an external review.

| # | Severity | Finding | Disposition | Evidence |
|---|---|---|---|---|
| R2-1 | MAJOR (OMEGA bridge) | `sfa.from_rp_nfa`, the bridge from RuleProof's regex NFA to the assertion-free SNFA used by OMEGA's universal decision (`universal.py:134`), mishandled `$` before a final newline. It added the soft end-of-line edge only when the NFA's accept state was reachable *before* the newline. Under search padding (`.*` after the pattern) the newline is consumed by the padding, so the padded `ab$` rejected `"ab\n"`; RuleProof's own engine (`regex.NFA.accepts`) and Python accept it. The SNFA language was therefore a subset of the rule's language on command lines that end in a newline | **Fixed.** The bridge now mirrors `NFA.accepts` exactly (closure with the before-final-newline flag, step on `"\n"`, end-of-string closure). **The submitted engine is unaffected:** `sfa.py` was added on this branch for OMEGA and is not in `main`; `regex.NFA.accepts` agrees with Python on every case tested. Affected scope in OMEGA: SigmaHQ process_creation rules with a `$` in a `|re` value: 3 rules, 3 of the 768 pairs (two on `CommandLine`, one on `ParentCommandLine`, which the attacker does not change). These three pairs were re-run with the fixed bridge (EXPERIMENT_REGISTRY E0, note on R2-1). The OMEGA `universal-all` stage that was running when the fix landed keeps the old module in its forked workers; its records for the three pairs are superseded by the re-run. **Re-run outcome:** no verdict changed where a comparison exists (`experiments/infinity/data/eolfix_rerun.json`) | `tests/test_sfa_soft_eol.py`: fails on the old bridge, passes on the fixed one; a 12,000-case differential (bridge vs engine, padded and unpadded) |
| R2-2 | MAJOR (OMEGA output) | OMEGA's hardened rules cannot be loaded by pySigma 2.4: its regex validator (RE2) rejects the emitted `\uXXXX` escapes. The emitted regexes also use `\A`/`\Z`, which RE2 lacks, and shorthand classes (`\s`, `\d`, `\w`) whose meaning differs between engines: RuleProof (like Python with `re.ASCII`) uses ASCII sets, RE2's `\s` omits `\v`, Python without `re.ASCII` is Unicode-aware. PCRE2 rejects 20 of the first 216 emitted regexes ("range out of order") | **Mitigated, not fixed in the emitter.** `portable_regex.translate` rewrites escapes, expands shorthands into RuleProof's own ranges, drops search padding and maps `\A` to `^` (and `\Z` to `$` on the trimmed domain only). Every translation is validated by two automaton inclusions before use. Results: `experiments/infinity/data/backend_check.json` | `tests/test_portable_regex.py`; backend_check |
| R2-3 | **CRITICAL (OMEGA soundness)** | E1 reported UNSOUND? for one (rule, tool, profile): an OMEGA ROBUST verdict with a τ⁺ counterexample that the exact generator confirms. Root cause: in `sfa.image(..., multi_flip="over")` the gadget for multi-character case flips began with an edge labelled by the *source* characters instead of the output characters, so the "over-approximation" missed `ß` -> `SS` and the other 75 multi-character flips. OMEGA's closed-literal shortcut (`LocalModel`) and its whole-language images (`GlobalModel.chain`, default "over") both used it, so ROBUST and P3 verdicts could be unsound. The concrete rule is finding F1 (identity and witness withheld from the current tree pending the author's disclosure decision; `DISCLOSURE_READINESS.md`): a negated filter fires after a multi-character upper-casing and the event escapes | **Fixed.** The first gadget edge now reads an output character. With the fix OMEGA reports the pair UNDETERMINED (four counterexamples spurious under its typing over-approximation; refinement budget exhausted), which is sound; E1 shows it is in fact EVADABLE. The OMEGA `universal-all` stage that was running (315 of 768 pairs done, all with the defect) was stopped and the pipeline restarted with both fixes (`out/v3`). The partial v2 records are kept to measure the defect's effect. **Submitted manuscript unaffected** (no ArgFuscator claims; `sfa.py` is branch-only). A correction note was added to OMEGA's `docs/robustness-hardening.md` §6 | `tests/test_multi_flip_over.py` (fails before, passes after); differentials after the fix: 14 tools × 6 commands (84/84) and every tool × up to 2 profiles × 2 commands (140/140): exact chain ⊆ over chain and ⊆ local image (`experiments/infinity/data/over_differential.json`) |
| R2-4 | MAJOR (INFINITY harness) | `exp_certify` looked up a profile by its position in the loaded list, while OMEGA records ArgFuscator's profile index. For six tools (arp, at, curl, expand, ping, tar) the two differ, so E1/E2 tasks on those tools used the wrong profile (silently, when the position existed) or crashed (4 IndexErrors in E1). Found while reading E1's error records | **Fixed** (`_profile` looks up by index). The 8 affected E1 records (curl: 2 UNSOUND?, 2 CERTIFIED, 2 errors; arp, ping: 1 error each) were discarded and re-run. OMEGA's own drivers (`exp_universal`, `exp_crosscheck`) map by index and are unaffected | commit history; `exp_certify._profile` |

**What R2-3 says about the method.** The defect was in OMEGA's decision procedure, upstream of
anything a certificate checker verifies. It was found because INFINITY's producer (`pcert`) is an
independent implementation of the images (class level, exact multi-character flips), and every τ⁺
counterexample is re-checked against the exact generator. Certification failing on a ROBUST
verdict is exactly the signal the certificate layer is meant to give. OMEGA's own differential
test of `tau(c) <= tau_loc(c)` had not covered multi-character flips.


## R3: mechanised Proposition A, `check_wf`, portable regexes (2026-12-05)

Reviewer: an AI sub-agent, read-only, with scratch scripts. This is internal review, not
external human peer review (L17). The reviewer's scripts are not in the repository.

| # | Severity | Finding | Disposition | Evidence |
|---|---|---|---|---|
| R3-1 | MAJOR | `validate` compares RuleProof's readings of the original and the translation, so it is blind to syntax that `portable` passes through unchanged. Five such constructs were labelled `validated_all_domain` although RE2 or PCRE2 reads them differently from Python `re` / RuleProof: `$` (RE2 does not match before a final newline), `\v` (PCRE2: vertical-space class), `(?i)` (RE2/PCRE2 also fold U+212A and U+017F), `{,2}` and `{,}` (read literally), `{1, 2}` (PCRE2 reads a quantifier). Malformed `\x`/`\u` raised `ValueError` | **Fixed.** `portable` now passes through only whitelisted syntax and raises `NotPortable` on `$`, `\v`, `\0`, backreferences, unknown letter escapes, every `(?` group except `(?:`, and braces other than `{m}`, `{m,}`, `{m,n}`. The module docstring states that `validate` checks RuleProof semantics only. E4 re-run with the fix (see EXPERIMENT_REGISTRY E4) | `tests/test_portable_regex.py::test_r3_*` |
| R3-2 | MINOR | `check_wf` checks the character-level stages and the partition, not the class transducers `csft_of` actually writes. Repro: `_flip_word`'s cache survived `Partition._set`, so after re-setting the classes `csft_of` wrote stale flip words, and `check_wf` still passed (test code only; production never re-sets classes) | Cache cleared in `_set`. Gap closed by `pcert.check_csft`, which compares every emitted CSFT with the independently derived abstraction and rejects the R3-2 transducer | `tests/test_pcert.py::test_set_clears_flip_word_cache`, `test_check_csft_rejects_tampered_output` |
| R3-3 | MINOR | FORMAL_CONTRACT §3.5 said flips are bijective between classes; Coq and `check_wf` need only *onto* (a bijection follows when a class maps to itself) | Wording fixed | FORMAL_CONTRACT §3.5 |
| R3-4 | NOT A DEFECT | `ClassAbs.v`: `alpha` matches `csft_of`, `csft_restrict` and `cnfa_of` case by case. The hypotheses are satisfiable. The proof compiles axiom-free | — | reviewer's hand check and recompilation |
| R3-5 | NOT A DEFECT | `check_wf`, differential fuzzing: 1,100 random partitions built without refinement. It accepted 344, whose class-level images matched `sfa.image(..., multi_flip="exact")` on every word up to length 3 over a case-tricky alphabet (0 mismatches) | — | reviewer's `fuzz_wf.py` |
| R3-6 | NOT A DEFECT | Emitter-shaped regexes: 1,900 fuzzed regexes built with `obf_repair`'s escaping all validated, with no Python-vs-RE2/PCRE2 disagreement | — | reviewer's `fuzz_pr.py` |

## R4: engine fuzz of the R3-1 translator (2026-12-05)

This is our own differential testing (`fuzz_translator_engines.py`), not a reviewer sub-agent.
The oracle is independent of RuleProof: Python `re.ASCII` on the original against RE2 and PCRE2
on the translation.

| id | severity | finding | disposition | evidence |
|---|---|---|---|---|
| R4-1 | MINOR (portability) | In 4 seeds × 3,000 regexes (the version from after R3-1), 5 translations did not compile in PCRE2. The cause: class bodies such as `[..]` or `[.\D.]` were passed through, and PCRE2 reads `[.`…`.]` (also `:` and `=`) as POSIX collating or named-class syntax. This was a compile refusal, not a silent difference in matching. A sixth seed crashed the fuzzer on an uncaught PCRE2 match-limit error | **Fixed** in `c1e3a16`. Inside classes `[ . : = & ~ \|` are now written escaped. The fuzzer now counts PCRE2 runtime limits. Re-run on 8 seeds × 3,000: 21,656 validated translations, 1,299,357 strings, **0 disagreements, 0 compile failures**. 3 PCRE2 match-limit refusals on one regex (catastrophic backtracking in PCRE2; Python has no such limit; recorded as limitation L26). E4 re-run with the fix | `tests/test_portable_regex.py::test_r4_posix_bracket_syntax_is_escaped_in_classes`; `experiments/infinity/data/fuzz_translator_engines.json` |

| R4-2 | MINOR (our oracle, not the translator) | The independent greenery equivalence run (`independent_equiv.py`, full v2-universe records) reported one DIFFERENT (item 265 of 1,466 distinct regexes). The witness from greenery's difference automaton is `JOIF`, one character, then greenery's out-of-alphabet symbol, then `SPLIT`. That symbol is not a character. The harness restricted both sides with `[^\uD800-\uDFFF]*`, a negated class, which admits it. The original's `[\s\S]` matches it, and the translation's explicit range ending at U+10FFFF does not. Python `re` finds no difference at that position over all surrogate-free code points | **Fixed** in the harness: the universe is now explicit ranges of real code points. Re-decided: item 265 is **equivalent**. Earlier "equivalent" outcomes stand, because equality over the larger universe implies equality over real strings. Every DIFFERENT of the running first-version job is re-decided with `--recheck` when it ends | `experiments/infinity/independent_equiv.py` (`_fsm`, `--recheck`) |

Remaining minor observations (no change): a flip with a `None` guard passes `check_wf` but
crashes `csft_of`. `SFT.add` forbids ε-copy and ε-flip edges with an `assert`, so the check
disappears under `python -O`; no current code builds such edges.

## R5: adversarial review of PCC 2 (2026-12-05)

Internal review by a separate AI agent (not external human review) of `CharStage.v`, the PCC 2
path of `pcc/driver.ml` and the PCC 2 producer in `pcert.py`. The agent rebuilt the theories from
scratch (all `Print Assumptions` closed, no `Admitted`/`Axiom`), confirmed that the extraction is
byte-identical, and attacked the checker with hand-written certificates and a random PCC 1/PCC 2
differential (260 instances).

**No critical finding.** No certificate was VERIFIED whose claim is false relative to what
`robust_c_ok`, `repair_c_ok` and `least_c_ok` state.

| Id | Severity | Finding | Resolution |
|---|---|---|---|
| R5-1 | minor (completeness) | The checker also checks the default kind (None, 0). When output 0 is a flip, true claims are REJECTED. The producer numbered outputs in edge order, so this happened whenever the first edge of T0 was a flip: 6 of 60 random instances. E1c chains start with a restrict stage and were not affected. | Producer reserves `out 0 N`; the driver requires it (MALFORMED otherwise). Regression test added. |
| R5-2 | minor (statement of trust) | The checker's flip is the table completed by the identity. A hand-written certificate with an FC kind on {ß} is VERIFIED for L = {ß}, although JavaScript flips ß to "SS". This is consistent with the theorem, but "the table is JavaScript's one-character flip" is not enough to trust. | FORMAL_CONTRACT restated: no F/FC guard may contain a character with a multi-character flip. The producer never emits one. Checking this inside the checker is open. |
| R5-3 | minor (parser) | Dangling guard, output and kind indices silently took `nth` defaults, so the file did not say what was certified (two forged certificates VERIFIED). | Driver gives MALFORMED. Regression test added. |
| R5-4 | minor (docs) | FORMAL_CONTRACT §5 item 2 said the class table does not matter; for PCC 2 it is the class function. | Item 2 updated. |
| R5-5 | note | Repeated flip keys were accepted, with the first entry winning. | MALFORMED. |
| R5-6 | note | An empty file crashed the driver (exit 2, no MALFORMED line). `_c` claims were accepted in PCC 1 files. A hostile certificate can make `char_ctx` slow (resource only). | First two fixed; the third is recorded. |

All of R5's attack files give the stated new verdicts with the rebuilt checker; `tests/test_pcc2.py`
(10 tests) and the 59 certificate tests pass. The checker binary was replaced at 12:25:45 UTC. That
was during E2 on the v2 records, which writes PCC 1 certificates. PCC 1 verdicts are unchanged by
the fix: only an empty file now gets a MALFORMED line.
