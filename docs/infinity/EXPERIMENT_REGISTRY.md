# Experiment registry (RULEPROOF INFINITY)

Each experiment is registered before it runs, with its denominators. Results are filled in
only from the output files named, never estimated. Outputs that contain third-party data
(SigmaHQ rule text, AMIDES commands, ArgFuscator models) stay out of the repository; only
summaries are committed.

**Pinned inputs** (same as OMEGA):

| Input | Commit |
|---|---|
| SigmaHQ | `9688134` |
| ArgFuscator | `aeca415` |
| AMIDES | `f39c808` |

**Compute:** one container with 4 cores and 15 GB. Each worker is limited by `RLIMIT_AS` to
5 GiB.

## E0: OMEGA universal pipeline (finishing the earlier campaign)

- **Command.** `run_all.sh` (scratchpad), which runs `exp_universal.py --modifiers all
  --jobs 3 --timeout 240`, then the six-modifier and regular ablations, the exact summaries,
  the cross-check, recall and sensitivity.
- **Denominator.** 768 (rule, tool) pairs from SigmaHQ `process_creation` whose rules mention
  a tool that ArgFuscator models. Each pair is run on every profile, in both domains.
- **Status.** Running. 83 of 768 pairs were done at 07:20 UTC, at about 2 pairs per minute.
  The session may end before it completes. Incomplete runs are reported as incomplete.
- **Note on R2-1 (soft end-of-line defect in the SNFA bridge, fixed 2026-12-05).** The
  `universal-all` stage was started before the fix, and its forked workers keep the old module.
  Only rules with a `$` in a `|re` value are affected: 3 rules, 3 of the 768 pairs
  (`csc_susp_dynamic_compilation`, `csc_susp_parent`, `reg_dumping_sensitive_hives`). They were
  re-run with the fixed bridge under the same settings (`--modifiers all --timeout 240`,
  `--only <rule>`); those records supersede the pipeline's records for the three pairs. Later
  stages (cross-check, ablations) start new processes and use the fixed bridge.
  **Outcome** (`experiments/infinity/data/eolfix_rerun.json`): fixed bridge: csc dynamic
  compilation EVADABLE/EVADABLE, csc parent ROBUST/ROBUST, reg hives EVADABLE/EVADABLE (all /
  trimmed). Where an old-bridge record under the current model exists (the two csc pairs), the
  verdicts are identical. The defect changed no verdict that could be compared.

## E4: backend dialects of hardened rules (G17)

- **Command.** `experiments/infinity/backend_check.py --records <universal_records.jsonl>`, in a
  venv with pySigma 2.4, its Splunk, Elasticsearch, Kusto and SQLite backends, google-re2 and
  pcre2.
- **Unit.** Every hardened rule in the records, and every `|re` value in it.
- **Measures:**
  - pySigma load and conversion, as emitted and after portable translation;
  - translation outcome per regex: validated on all surrogate-free strings, validated only on
    the trimmed domain (`\Z` → `$`), not portable, or invalid;
  - compilation in Python (`re.ASCII`), RE2 and PCRE2;
  - search agreement of each engine with Python `re.ASCII` on sample strings (random words of
    the regex's search language, single-character mutations, and trailing-newline variants;
    surrogate-free only);
  - a sanity check that Python `re.ASCII` agrees with RuleProof's automaton on the same samples.
- **Prediction.** Emitted rules fail in pySigma (R2-2). Validated translations load, and they
  agree with the reference in RE2 and PCRE2 on every sample.
- **Sampler defect found in the trial.** The first trial counted 2,337 of 72,055 samples as
  RE2/PCRE2 disagreements. Each one was a sample containing a lone surrogate, which RE2 cannot
  encode; the exception had been counted as a disagreement. Such strings are outside the
  declared scope. The sampler now drops them, and engine exceptions are counted separately.
- **Result** (`experiments/infinity/data/backend_check.json`; 258 hardened rules, 1,814 regexes):
  - *As emitted.* pySigma 2.4 loads 7 of 258 rules (251 fail: RE2 rejects `\u`). RE2 compiles 5
    of 1,814 regexes; PCRE2 compiles 1,792 (22 "range out of order") and disagrees with the
    reference on 508 of 627,592 samples, all on strings ending in a newline where the reference
    does not match (PCRE's `\Z` matches before a final newline).
  - *Portable.* All 1,814 regexes translate and validate (1,457 on all surrogate-free strings,
    357 only on the trimmed domain). All 258 rules convert with the Splunk, Kusto and SQLite
    backends. Lucene converts 9: pySigma's Lucene translator rejects `\x` escapes in classes.
    RE2 and PCRE2 agree with the reference on all 537,992 samples each.
  - *Reference check.* Python `re.ASCII` agrees with RuleProof's automaton on all 634,458
    samples.
  - **Prediction met** for pySigma (emitted fails) and RE2/PCRE2 (portable agrees on every
    sample). Not met for Lucene conversion.

- **Restart after R2-3 (2026-12-05, about 09:10 UTC).** E1 exposed an unsound over-approximation
  of multi-character case flips in OMEGA (ADVERSARIAL_REVIEW R2-3). The running `universal-all`
  stage (315 of 768 pairs, all computed with the defect) was stopped, its partial records kept as
  `out/v2/universal/universal_records.partial_buggy_gadget.jsonl`, and the pipeline restarted
  from the start with both fixes into `out/v3` (`run_all_v3.sh`, code at the commit that fixes
  R2-3). Only v3 records count for E0.

## E1: certification of ROBUST verdicts

- **Command.** `experiments/infinity/exp_certify.py --mode robust --domain trimmed`.
- **Unit.** Each (rule, tool, profile) with an OMEGA ROBUST verdict in the trimmed domain,
  certified one realisable assignment group at a time.
- **Outcomes per pair:**
  - CERTIFIED: every group VERIFIED by `pcc-check`, or INFEASIBLE by the solver.
  - NOT_CERTIFIED: some group has a τ⁺ counterexample that is spurious, or has no original.
  - UNSOUND?: some τ⁺ counterexample is an exact generator counterexample, which would
    falsify OMEGA.
  - Errors: timeout, memory.
- **Budget.** 900 s and 5 GiB per pair, one job.
- **Prediction (H1, H2).** All pairs CERTIFIED or resource-limited; zero UNSOUND?.

**Result on the pre-R2-3 records** (`experiments/infinity/data/certify_summary.json`, key
`robust`). Input: the 148 (rule, tool, profile) pairs with an OMEGA ROBUST verdict in the trimmed
domain among the 315 v2 records computed before the R2-3 fix. All 148 completed, with no timeout
or memory error.
- **133 CERTIFIED.** 160 assignment groups, each VERIFIED by `pcc-check`. Certificates: median
  3.1 MB, max 17.1 MB. Checking: median 11.3 s, p90 31.7 s, max 128.5 s. Invariants: median
  10,049 entries.
- **15 UNSOUND?** (10.1%). Each has one group with a τ⁺ counterexample that the exact generator
  confirms (`EXACT`). All 15 involve one rule, across 13 tools (three curl
  profiles): finding F1 (rule identity and mechanism withheld from the current tree pending the author's disclosure decision; see `docs/infinity/DISCLOSURE_READINESS.md`). They are the R2-3 defect: a filter value whose multi-character case
  flip the unsound gadget missed. OMEGA's ROBUST verdict was wrong on these 15 pairs.
- 8 pairs first certified the wrong profile (R2-4). They were re-run after the fix and are
  included above.
- **H1 met** for the 133 pairs. **H2 refuted** for the pre-fix records: 15 of 148 ROBUST verdicts
  were unsound. The cause was found and fixed (R2-3). Whether H2 holds after the fix requires
  E1 on the v3 records, which had not run when this was written.

**Note on the checker binary during E1.** While E1 was running, `pcc-check` was rebuilt after
two changes: extraction directives mapping `Nat.max`/`Nat.min` to OCaml's native functions,
and exit code 3 for resource errors. The checking functions and their Coq proofs are
unchanged. Unary `max`/`min` had made checking slow, and deep recursion overflowed the stack
on large certificates. Pairs checked before and after the rebuild are comparable. Only the
verdict line is recorded per pair, not the certificate, so earlier pairs were not re-checked.

## E2: least repairs of EVADABLE pairs

- **Command.** `exp_certify.py --mode least --domain trimmed --timeout 1800`.
- **Unit.** Each EVADABLE (rule, tool, profile), assignment group by group.
- **Measures:**
  - `least` certificate verdict;
  - sizes (source, image and least automata) and certificate bytes;
  - build and check times;
  - `hardened_contains_least` (H4; must be true);
  - `hardened_equals_least` (H5), with an avoidable-expansion witness (a class word rendered
    with representative characters, truncated to 200 characters).
- **Profiling note.** `proc_creation_win_addinutil_suspicious_cmdline.yml` / addinutil /
  profile 0 was profiled before the run. Image sizes per stage were 164, 164, 1230, 2924,
  7159, 6871, 8879, 46196, 62846 and 62798 states. The chain took about 110 s. The original
  400 s budget was not enough for the full task, so the budget was raised to 1800 s.
- **Producer defect fixed before E2.** The first least-mode producer wrote embedding
  invariants (q, {2q}) that were not ε-closed. The checker correctly REJECTED them as soon as
  the rule automaton had ε-edges, as on the 53 MB addinutil certificate. The fix,
  `pcert.embedding_inv`, closes each entry. A regression test checks that the naive
  invariant is REJECTED and the closed one VERIFIED.
- **Checking cost.** That certificate, about 126k automaton states, took more than 10 minutes
  to check with unary `max`/`min`. With the native functions it takes 216 s.
- **Scope.** The full EVADABLE set does not fit the session's compute (L19). The first attempt
  in record order timed out at 1800 s on its first pair (addinutil, under a load of about 8 on 4
  cores). The registered run therefore uses `--order small` (fewest modelled modifiers first,
  then OMEGA's decision time) with 900 s per pair and `--closure` (E3), and reports how many
  pairs it attempted. **The sample is biased towards small instances; results do not
  generalise to the large pairs.**
- **Input.** The 185 EVADABLE (trimmed) pairs in the 315 pre-R2-3 records (v2 partial).
  EVADABLE verdicts are re-derived exactly and do not depend on R2-3. The hardened rules in those
  records were checked for P3 with the R2-3 defect, so H4 (hardened ⊇ least) is a direct test of
  whether that defect left hardened rules that are not robust.
- **Restart of E2 (attempt 2).** In attempt 1 the smallest pair (fltmc) died with a MemoryError
  in the E3 closure step, after its least repair had been built and VERIFIED; the error report
  itself could not be sent, so nothing was recorded. A trace of that pair: least repair 12,432
  states, certificate 4.0 MB, `VERIFIED least` in 17.6 s, hardened ⊇ least true, hardened = least
  false; then the closure chain on the least repair exhausted 5 GiB. Changes before attempt 2:
  each completed step is kept and reported on timeout or memory errors; the hardened
  comparison runs before the closure; the closure has its own budget (100,000 product
  configurations per stage, lowered from 400,000 after the first pair still exhausted 5 GiB) and reports `least_closed: null` with the reason when it is
  exceeded.

**Progress of attempt 2** (same summary file, key `least`; still running when written):
- *fltmc (Sysmon rule).* One group. Least repair 12,432 states. `VERIFIED least` in 18.9 s.
  Hardened ⊇ least: true; hardened = least: false. The closure then exhausted memory. This pair
  ran before the closure budget was lowered.
- *fltmc (filter-driver rule).* One group INFEASIBLE, three `VERIFIED least` (6.3 to 15.3 s,
  certificates 1.6 to 3.0 MB). Hardened = least: false in all three. Hardened ⊇ least: false in
  two groups. OMEGA itself had reported P3 false for this hardened rule (a filter-entry
  counterexample), so these misses are expected and are not new defects. The closure exceeded
  its 100,000-configuration budget in all three groups (E3 undecided).
- H4 therefore has to be split by OMEGA's P3 claim (`hardened_contains_least_by_omega_p3`). So
  far: P3 claimed, 1 of 1 group contains the least repair; P3 not claimed, 1 of 3.

## E3: one-shot versus iterated attacker

- **Question.** For each certified least repair H, is H closed under τ⁺ (T7)? If so, H is also
  the least repair against an attacker who may re-apply the generator.
- **Method.** E3 runs inside E2 (`--closure`). There are two steps.
  1. *Exact.* Build the chain on H with a budget of 100,000 product configurations per stage,
     then decide τ⁺(H) ⊆ H. This decides closure either way.
  2. *One-sided fallback* (added 2026-12-05 after every exact attempt exceeded the budget).
     Sample 30 words w of τ⁺(L) with a seeded generator, and decide exactly whether
     τ⁺({w}) ⊆ H. On the first failure, trace the witness back through the inverted class
     transducers and write an `evadable` certificate of H against itself. The extracted checker
     verifies it, and `evadable_ok` then proves that H is not τ⁺-closed (by Proposition A, at
     character level too). If every sample passes, E3 is **undecided** for that group; this is
     not evidence of closure beyond the samples.
- **Prediction.** None registered: whether ArgFuscator's stages compose idempotently is open.
- **Status.** The fltmc pairs ran before the fallback existed: exact closure exceeded the budget
  in all their groups. E2 was restarted with the fallback at the fifth pair (resume keeps
  finished pairs).

## E5: case-semantics sensitivity (attacker-model fidelity, G15)

- **Question.** How many verdicts depend on RandomCase's multi-character mappings, whose execution
  equivalence on Windows is doubtful (L25)?
- **Method.** Re-decide pairs with a one-to-one case model: `toUpperCase`/`toLowerCase`
  restricted to the mappings that yield exactly one character, with every multi-character
  mapping removed. Compare with the v3 verdicts under the faithful model on the same pairs.
- **Prediction.** Few verdicts change. Those that do are EVADABLE → ROBUST or UNDETERMINED on
  rules whose filters contain letters reachable by a multi-character upper-casing.
- **Status.** Registered 2026-12-05; not yet run.

## Smoke tests already run (not part of the denominators)

| Rule / tool | Classes | Chain | Certificate | Check |
|---|---|---|---|---|
| `proc_creation_win_arcsoc_susp_child_process.yml` / wmic | 214 | 0.3 s | 813 KB | VERIFIED robust, 4.7 s |
| same rule / powershell | — | 37 s | 13.5 MB, 34,735 invariant entries | VERIFIED robust, 34 s |

The first two least-mode smoke tasks (addinutil and powershell rules) timed out at 400 s.
