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

**Compute:** one container with 4 cores and 15 GB. Each worker is limited by `RLIMIT_AS`:
3 GiB in E0 (`exp_universal.py`, `MEMORY_LIMIT`) and 5 GiB in the certification and repair
experiments (`exp_certify.py`, `MEMORY`). (Corrected 2026-12-06 after AI review 1, W2.7: this
line had said 5 GiB for all.)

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

- **v3 universal decisions with ablations (scope (i); completed 2026-12-06 07:42 UTC).**
  Corrected 2026-12-06 after a denominator audit (A1, below). The first version of this table,
  committed at 07:43 UTC (d78bb26), reported profile-level counts without their denominator, and stated a
  cross-domain sum (1,438) as if it were one cohort.

  **Cohort and units.**
  - 768 (rule, tool) pairs. Each pair has one record per run, and each run has 768 unique
    records: no duplicates, no retries left in the file, no missing verdicts.
  - 744 pairs have one profile, 3 have two and 21 have three. That gives 813
    (rule, tool, profile) units per domain, in each of the three runs.
  - Every unit has exactly one verdict per domain: ROBUST, EVADABLE, UNDETERMINED, TIMEOUT
    (240 s per unit) or ERROR.
  - Each row of table (a) sums to 813. Its ROBUST + EVADABLE + UNDETERMINED is 768, 782 or 787
    only because TIMEOUT differs between attackers. That the full-attacker sum equals 768 is a
    coincidence.

  **(a) Profile-level verdicts, denominator 813 units per domain.**

  | Attacker | Domain | ROBUST | EVADABLE | UNDET. | TIMEOUT | ERROR | Total |
  |---|---|---|---|---|---|---|---|
  | all 10 modifiers | trimmed | 257 | 457 | 54 | 31 | 14 | 813 |
  | all 10 modifiers | all | 254 | 474 | 44 | 27 | 14 | 813 |
  | six | trimmed | 258 | 463 | 61 | 17 | 14 | 813 |
  | six | all | 255 | 477 | 52 | 15 | 14 | 813 |
  | regular | trimmed | 281 | 463 | 43 | 12 | 14 | 813 |
  | regular | all | 270 | 483 | 34 | 12 | 14 | 813 |

  "Six" is CharacterInsertion, FilePathTransformer, OptionCharSubstitution, QuoteInsertion,
  RandomCase and Sed. "Regular" is CharacterInsertion, OptionCharSubstitution, QuoteInsertion
  and RandomCase (the summaries' `modifiers` fields).

  **(b) Pair-level verdicts, denominator 768 pairs per domain.** A pair is EVADABLE if any of
  its profiles is; ROBUST if all are; INCOMPLETE if none is EVADABLE and one is TIMEOUT or
  ERROR; UNDETERMINED otherwise (`exp_universal.py`).

  | Attacker | Domain | ROBUST | EVADABLE | UNDET. | INCOMPLETE | Total |
  |---|---|---|---|---|---|---|
  | all 10 | trimmed | 245 | 439 | 44 | 40 | 768 |
  | all 10 | all | 242 | 453 | 38 | 35 | 768 |
  | six | trimmed | 246 | 445 | 50 | 27 | 768 |
  | six | all | 243 | 456 | 43 | 26 | 768 |
  | regular | trimmed | 269 | 444 | 32 | 23 | 768 |
  | regular | all | 258 | 461 | 26 | 23 | 768 |

  The summaries' top-level `timeouts: 0` and `errors: 0` count whole-pair worker failures,
  not unit verdicts. None occurred.

  **ERROR units.** The same 14 units in each domain, identical in all three runs:
  - 6 are MemoryError at the 3 GiB per-worker limit: powershell (2), schtasks (1) and curl (3)
    units;
  - 8 are ValueError: 6 recorded as "ValueError: null" (regsvr32 3, cscript, powershell,
    wscript) and 2 as "ValueError: unsup", truncated in the record (the arp and ping units of
    the obfuscated-IP rule).
  - (Corrected 2026-12-06, challenge CH-B-5. A recounted all three runs and got exactly B's
    numbers; the earlier text said 7 and 7. The total of 14 and the identity across runs were
    right.)

  **(c) Paired comparison of the same units: the full attacker against a weaker one.** A unit
  is jointly decided if both runs gave ROBUST or EVADABLE.

  | Weaker attacker | Domain | Units | Jointly decided | R→R | E→E | E(full)→R(weaker) | R(full)→E(weaker) |
  |---|---|---|---|---|---|---|---|
  | six | trimmed | 813 | 712 | 257 | 455 | 0 | 0 |
  | six | all | 813 | 726 | 254 | 472 | 0 | 0 |
  | regular | trimmed | 813 | 711 | 257 | 445 | 9 | 0 |
  | regular | all | 813 | 725 | 254 | 467 | 4 | 0 |

  - The earlier "1,438 jointly decided units" was 712 + 726 summed over both domains. It is not
    a subset of the 768 pairs. Likewise "13" was 9 trimmed + 4 all.
  - **Monotonicity (post hoc).** The weaker attackers' modifiers are subsets of the full
    attacker's, so R(full)→E(weaker) must be 0. It is 0 in all four comparisons.
  - **Full against six.** Every jointly decided unit agrees. Shorthands, UrlTransformer, Regex
    and ReorderArgs changed no decided verdict. They do add timeouts (31 against 17, trimmed).
  - **Full against regular.** 9 trimmed and 4 all-domain units are EVADABLE under the full
    attacker but ROBUST under the regular one. Their evasions need FilePathTransformer or Sed.
  - Units not jointly decided (trimmed, against six): 53 UNDET./UNDET., 17 TIMEOUT/TIMEOUT,
    14 ERROR/ERROR, 7 TIMEOUT/EVADABLE, 6 TIMEOUT/UNDET., 2 EVADABLE/UNDET., 1 UNDET./EVADABLE,
    1 TIMEOUT/ROBUST (total 101 = 813 − 712). The other comparisons are in the audit output.

  **Provenance.**
  - The records carry no code version (the frozen `exp_universal.py` does not write one).
  - From the logs:
    - The full run started at 08:36:06 UTC. The container was reclaimed around 14:07–14:22,
      and the run resumed at 16:21:51 with `resume_universal.py`. That resume kept 564
      completed pairs and recomputed the in-flight ones.
    - The six run started at 22:45:54 and the regular run at 04:12:26.
  - Every repository module the decision imports is byte-identical at d9ade17, at ca4e553 (the
    HEAD at resume) and at the current HEAD (`git diff` empty).
  - One gap: d9ade17, which contains the R2-3 fix to `sfa.py`, is timestamped 08:36:54, 48 s
    after the full run started.
  - **Audit A1 (completed 2026-12-06 ~08:15 UTC; `experiments/infinity/audit_e0_redecide.py`;
    code 2d7c25ab6053, clean).** Every ROBUST unit of the full run (511: 257 trimmed, 254 all)
    was re-decided with HEAD under scope (i) and the same 240 s budget.
    - **511 of 511 reproduced as ROBUST.** No other verdict, no timeout, no error.
    - Median 0.01 s, max 197 s.
    - So the recorded ROBUST verdicts do not depend on whether the R2-3 fix was in the working
      tree at 08:36:06.
    - EVADABLE verdicts were not re-decided: each was confirmed by replaying its witness
      through the generator model (457 of 457 CONFIRMED, trimmed).
  - All rows above are scope (i). E10 gives the effect of scope (ii) on the full attacker's
    ROBUST verdicts.

- **L29 stratification of table (a)** (post hoc, after CH-B-7; `experiments/infinity/stratify_l29.py`).
  - A rule "has a CommandLine atom" if a detection key names the CommandLine field, or if a
    selection is a keyword list.
  - 406 rules: 351 with such an atom (581 units), 55 without (232 units).
  - In every run and both domains, all 232 units without an atom are ROBUST, and no other verdict
    occurs among them. These verdicts are trivial: the command-line language is Σ*.
  - Units with a CommandLine atom (denominator 581):

  | Attacker | Domain | ROBUST | EVADABLE | UNDET. | TIMEOUT | ERROR |
  |---|---|---|---|---|---|---|
  | all 10 | trimmed | 25 | 457 | 54 | 31 | 14 |
  | all 10 | all | 22 | 474 | 44 | 27 | 14 |
  | six | trimmed | 26 | 463 | 61 | 17 | 14 |
  | six | all | 23 | 477 | 52 | 15 | 14 |
  | regular | trimmed | 49 | 463 | 43 | 12 | 14 |
  | regular | all | 38 | 483 | 34 | 12 | 14 |

  - This matches A's independent CH-B-7 recount (232 + 25 ROBUST, trimmed, full attacker).
  - Units are clustered: 581 units come from 351 rules. The manuscript reports these counts, not
    rates with intervals (CH-B-6).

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
  - *Portable.* 1,813 of 1,814 regexes translate and validate (1,456 on all surrogate-free
    strings, 357 only on the trimmed domain). One is not portable (inline group syntax), and
    1,812 translations compile in Python, RE2 and PCRE2. 257 of 258 rules are fully translated and
    convert with the Splunk, Kusto and SQLite backends. (Corrected 2026-12-06, challenge CH-B-4:
    this text had kept the pre-R4-1 counts 1,814, 1,457 and 258; the data file had 257.) Lucene converts 9: pySigma's Lucene translator rejects `\x` escapes in classes.
    RE2 and PCRE2 agree with the reference on all 537,256 samples each (re-run 2026-12-05 after the R4-1 fix, translator `c1e3a16`; the R3 run gave the same counts of compiled translations and no disagreement).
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

**Note on the checker binary during E1 on v3.** On 2026-12-05, while E1 on the v3 records
was running, `pcc-check` was rebuilt again to add PCC 2 (`CharStage.v`). The PCC 1 checking
functions are extracted from the same unchanged Coq definitions. The new binary gives the same
verdict as the old one on every review certificate and on the PCC 1 test suite. E1 on v3 keeps
producing PCC 1 certificates.

- **Result on v3 (complete, 2026-12-05 18:56 UTC).**
  - **Every** ROBUST (rule, tool, profile) verdict of v3 E0 was certified: 257 of 257 records
    (a census of every ROBUST unit; the interval first given here, Clopper–Pearson 98.6–100%, is
    withdrawn per CH-B-6), covering 278 of 278 assignment groups, each VERIFIED
    robust by `pcc-check`.
  - No COUNTEREXAMPLE, NOT_CERTIFIED, UNSOUND? or error.
  - Wall-clock per record: median 16.1 s, maximum 327 s (900 s budget).
  - Certificates are class level (PCC 1). E1c re-certifies them at character level (PCC 2).

## E1c: character-level re-certification (PCC 2)

Registered 2026-12-05, before any E1c result was computed. A two-pair smoke run of the
pipeline (3 groups, all VERIFIED robust_c) is not part of the denominators.

- **Question.** Do the E1 certificates also pass when the checker itself decides the conditions
  of Proposition A and derives the class transducers from the character stages? E1 relies on
  two Python re-checks (`check_wf`, `check_csft`) for these.
- **Command.** `experiments/infinity/exp_certify.py --mode robust --domain trimmed --chars`
  on the v3 records, after E0 (v3) and E1 on v3 complete.
- **Unit.** Every (rule, tool, profile) pair that E1 on v3 reports CERTIFIED, certified again
  with PCC 2 certificates. Same 900 s and 5 GiB budget.
- **Measures.**
  - per pair, the PCC 2 verdict: CERTIFIED / NOT_CERTIFIED / UNSOUND? / error;
  - every disagreement with E1, each examined;
  - PCC 2 versus PCC 1 certificate size and checking time per group.
- **Denominator.** All E1-v3 CERTIFIED pairs. If compute runs out, the pairs actually run are
  reported as a prefix in E1's record order, together with the number not run.
- **Prediction.** Every pair CERTIFIED (the Python re-checks already pass on all of them).
  Checking time within a small factor of PCC 1.
- **What a PASS shows.** For those pairs, items 2 and 3 of FORMAL_CONTRACT §3.5 are discharged
  by the verified checker. The character stages and the flip table remain the model's claim.
- **Result (completed 2026-12-06 00:44 UTC, code 9073340ecb86; scope (i)).**
  - 257 of 257 pairs CERTIFIED (95% CP [98.6, 100]%). All 278 groups VERIFIED robust_c by the
    extracted checker, with both conditions checked inside it.
  - No disagreement with E1.
  - Pair wall-clock: median 46 s, max 548 s.
  - Certificates: median 3.3 MB, max 57.8 MB, about the size of PCC 1 (ratio median 1.01,
    max 1.11).
  - Checking: median 29.6 s, max 291 s, about 3 times PCC 1 (ratio median 3.05, max 9.41).
    The prediction holds.
  - Scope note (R6-1): these certificates are for scope (i). PCC 2 for scope (ii) is queued
    (E1-ii, `--chars`).
- **Status.** Complete.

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
- **Execution (added 2026-12-06 16:05 UTC, before any E5 result).**
  - Runs on A's host, queued behind A's E2 shard. It starts when that process stops at its
    plan boundary.
  - Command: `exp_case_sensitivity.py --records <v3 universal_records.jsonl> --jobs 1
    --timeout 240`, the same 240 s budget as E0.
  - Denominator: the v3 full-attacker records, non-ROBUST units only, as the script documents
    (removing behaviours cannot break ROBUST).
  - Outputs are private (unit level). Only aggregate transition counts are published, stratified
    by L29.
  - Relation to E12 amendment A2: domain D4 removes commands that *contain* a character with a
    multi-character upper case. E5 keeps such commands but makes those characters caseless. The
    two measures are reported separately.

## E6: research baselines (G23)

Registered 2026-12-05, before any baseline result was computed.

- **Question.** Does decided, certified hardening (OMEGA, and the least repair where E2 has one)
  give something that the countermeasures a defender would otherwise use do not? If so, at what
  cost in false positives?
- **Detectors** (one per v3 rule × tool pair):
  - **B0 original.** The SigmaHQ rule as written.
  - **B1 windash everywhere.** SigmaHQ's own countermeasure. `windash` is added to every
    `CommandLine` string item (not `re`, not `base64*`) that has a `-` or `/`.
  - **B2 generic normalisation.** After Handley, Paxson and Kreibich's traffic normalisation:
    a fixed normaliser N1 applied to the event and to the rule values. It does the following:
    - folds every character to its single-character NFKC and case equivalents (simple
      Unicode case mappings);
    - maps Unicode dash punctuation (category Pd), U+2212 and the slash look-alikes U+2044,
      U+2215 and U+FF0F to one class with `-` and `/`;
    - deletes `"` and `^`;
    - collapses runs of whitespace.

    It is compiled exactly into a Sigma rule over the raw event: `contains v` becomes the regex
    for N1^-1(Σ* N1(v) Σ*). So the detector is the same object that the decision procedure and
    the matcher evaluate.
  - **B3 model-informed normalisation.** N2_tool: the same construction, but every set is taken
    from the tool's ArgFuscator profiles. That is: the union of the CharacterInsertion
    characters, `"` if QuoteInsertion is used, the OptionCharSubstitution characters, and the
    single-character JavaScript case mappings if RandomCase is used. N2_tool knows exactly what
    OMEGA's hardening knows about the character-level modifiers. It knows nothing about the
    token-level ones (Shorthands, FilePathTransformer, Sed, Regex, ReorderArgs, UrlTransformer).
  - **B4 AMIDES misuse classifier** (Uetz et al.). The authors' code (commit f39c808) and their
    configuration `train_misuse_svc_rules.json`: a linear SVC on TF-IDF over comma-separated
    tokens, trained on the public SOCBED training split and the rule filters. Two operating
    points:
    - scaled score ≥ 0.5, which is the SVM boundary;
    - the zero-false-positive threshold on the SOCBED validation split, which is the most
      favourable point for the classifier.
  - **H OMEGA hardened rule** (v3 records, P1 and P3 proved), and **ρ** the least repair where
    E2 has one.
- **Measures.**
  - **(a) Decided verdicts** under τ⁺ (ROBUST / EVADABLE with a replayed witness / UNDETERMINED
    / TIMEOUT / ERROR) for B0, B1, B2 and B3, decided by the same `universal_robustness`
    procedure (frozen OMEGA code, called and not modified), per profile and domain. B4 is a
    classifier, so it has no decision procedure and gets no verdict.
  - **(b) Detection** of obfuscated real attack commands. The population is that of the recall
    experiment: AMIDES Match events that the original rule matches and that invoke the pair's
    tool; obfuscations are built forwards through the exact per-stage images and replayed by the
    independent re-implementation. Every detector is evaluated on the same samples.
  - **(c) False positives** on SOCBED benign events: the validation split for every detector,
    and also the full public sample for the rule-based ones.
  - **(d)** The 5 public AMIDES `Evasion_Cmdline` events.
- **Denominators.**
  - all v3 pairs, for (a);
  - every sampled and replayed variant, for (b);
  - 350 and 701 benign events, for (c);
  - 5 events, for (d).
- **Predictions.**
  - B1 stays EVADABLE wherever QuoteInsertion, CharacterInsertion or any token-level modifier
    applies.
  - B2 removes some quote and caret evasions but stays EVADABLE for most pairs.
  - B3 is ROBUST for some pairs whose profiles use only character-level modifiers, at a
    false-positive cost that grows with the size of the insertion set.
  - B4 detects many variants but has no guarantee; its misses are not predictable in advance.
  - H is ROBUST by construction wherever P3 holds.
- **Fairness and limits.**
  - The normalisers are compiled exactly, not approximated, so a B2 or B3 EVADABLE verdict is
    not an artefact of our encoding.
  - Multi-character case and NFKC mappings (for example U+FB05) are not representable by a
    character normaliser. They are left out of N1 and N2 and recorded.
  - B4 is trained on the small public SOCBED sample, not on the authors' full private data. Its
    numbers therefore do not reproduce the AMIDES paper and must not be read as the classifier's
    best case.
  - Only 5 public evasion events exist.
- **Status.** Registered; driver `experiments/infinity/exp_baselines.py`. Runs after E0 (v3)
  completes, so that it uses the corrected verdicts.

### E6 amendment A1: false positives on DARPA OpTC benign telemetry (L27)

Registered 2026-12-05, while the first OpTC day was still streaming and before any detector was
evaluated on OpTC data.

- **Why.** The SOCBED benign sample is small (102 distinct command lines, 54 of them also in the
  training split), so 0 false positives on it is consistent with a true rate of up to 3.6 %
  (L27). OpTC is larger, independent of AMIDES, SOCBED and SigmaHQ, and comes from an
  enterprise network rather than a testbed script.
- **Source.** "Corrected version of the DARPA OpTC dataset", doi:10.57745/UXCWOC (CC-BY 4.0;
  the original was released by DARPA under Distribution Statement A). Only the benign collection
  period, 2019-09-16 to 2019-09-22, is used; the red-team days 23–25 September are refused by
  the extractor. Each day's archive is streamed and checked against its published MD5; the
  archive itself is never stored.
- **Events.** eCAR `PROCESS`/`CREATE` events with a non-empty `command_line`, deduplicated on
  (Image, ParentImage, CommandLine, User). `\Device\HarddiskVolume1\` is mapped to `C:\`.
  Extractor: `experiments/infinity/scripts/optc_benign_extract.py`.
- **Field coverage.** eCAR has no `OriginalFileName`, `Product`, `Description`, `Hashes` or
  `IntegrityLevel`. A selection on such a field cannot match, so false positives of rules (and
  hardened rules) that need one are under-counted. The number of pairs affected is reported,
  and those pairs are also reported separately.
- **Detectors.** B0, B1, B2, B3, H and ρ (where E2 has one), evaluated by the repository matcher
  on every distinct event; B4 at both operating points on the AMIDES-normalised command line.
- **Measures and denominators.**
  - per detector, the number of pairs with at least one false positive, over all v3 pairs;
  - per detector, distinct matched events over all distinct events, and matched occurrences over
    all occurrences (the `count` field);
  - the number of hosts on which a matched event occurs;
  - the days used, with their MD5 checks. Every day that is started is reported, including
    days that fail.
- **Predictions.** B0 has few false positives (the SigmaHQ rules are tuned for this). B1 adds
  few. B2 and B3 add more, growing with the insertion set. H adds false positives where its
  `windash`-like classes or deleted characters widen common values. B4 at the 0.5 boundary has
  the most.
- **Limits.** One enterprise, Windows 10, 2019. The benign period was not guaranteed free of
  administrative activity that a SOC would itself flag; a match is a false positive by the
  dataset's labelling, not by manual triage. No event is inspected individually in the public
  record; only aggregate counts are published (CC-BY attribution in the report).
- **Status.** Registered. Runs with E6 after E0 (v3) completes.
- **Days (added 2026-12-05 12:20 UTC, before any detector was evaluated on OpTC data).** All
  seven benign days are extracted, one after another, starting with 2019-09-16. The analysis
  uses every day whose MD5 matches. Days that fail or are not reached are reported as such.
- **Gap closed (2026-12-05 13:30 UTC).**
  - `exp_certify.py --mode least --save-least DIR` now stores each group's least repair: the
    certificate's class table, the NFA H and the group's cubes.
  - `least_match.py` decides ρ on events: B0, or the event's group has a saved H and its
    CommandLine is in L(H).
  - `exp_optc_fp.py --least DIR --least-records FILE` adds detector R for every unit whose
    feasible groups all have a VERIFIED least repair. Other units are counted as incomplete,
    never evaluated in part.
  - Smoke test (not part of any denominator): 2 fltmc rules (v2 E2 smoke repairs, v3 records)
    on OpTC 2019-09-16. The pipeline ran end to end and both units were evaluated; no event of
    that day matched.
  - E2 on v3 must therefore be run with `--save-least`.
- **Implementation gap (recorded 2026-12-05, now closed, see above).** `exp_optc_fp.py` evaluates B0–B3, H and B4. It
  does not yet evaluate ρ. ρ is an automaton per selection group (E2 output), not a Sigma rule,
  so evaluating it needs a matcher that substitutes L(ρ) for the group's command-line condition.
  This waits for E2 on v3. If it is not built, ρ's false positives are reported as not measured;
  they are not inferred from H.

## E7: deployability in a real Sigma back-end engine (registered 2026-12-05 14:10 UTC, before any run)

- **Question.** Do the original rules (B0), the hardened rules (H) and the least repairs (ρ)
  behave in a real Sigma back-end as they do in RuleProof's matcher? Register rows R31, R32.
- **Engine.** pySigma 2.4.0 with pySigma-backend-sqlite 2.3.0, executed in SQLite 3 (Python
  `sqlite3`), with `REGEXP` bound to Python `re`. This is the execution model of the Zircolite
  Sigma tool. The H rules are converted after the portable regex translation (E4). ρ becomes a
  Sigma rule: the original rule OR, per group, (the group's cubes AND
  `CommandLine|re: <regex of L(H_v)>`). The regex comes from state elimination over the
  certificate's class NFA, with each class written as a character set.
- **Events.** AMIDES attack events (`amides_matches.json`, recall) and the distinct OpTC benign
  events of every extracted day (E6-A1). Each event becomes one row of a table whose columns are
  the event's fields.
- **Measures.**
  - Per rule and detector: conversion success, query errors, and agreement between the engine
    and RuleProof's matcher on every event.
  - Every disagreement is classified by cause, e.g. SQLite `LIKE` folding only ASCII, regex
    dialect, or a field-mapping difference.
  - For ρ: regex size (characters) and conversion success.
- **Expected limits (stated before the run).** SQLite `LIKE` is case-insensitive only for
  ASCII, while Sigma requires full case-insensitivity. Disagreements on non-ASCII letters are
  therefore expected and are reported as a back-end limitation, not hidden.
- **Smoke test (2026-12-05 ~14:20 UTC; not part of any denominator).** First 40 v3 records:
  26 B0 and 18 H detectors, all converted. Events: 451 AMIDES attack events, 5 AMIDES
  evasion events and the 33,832 distinct OpTC events of 2019-09-16. Every detector agreed
  with RuleProof's matcher on every event. Matches: 10 attack events for B0 and 10 for H;
  none on the OpTC or evasion events. 210 s.
- **Status.** Registered. The full run waits for all OpTC days.

**E7 amendment A1: ρ to regex, method and caps (registered 2026-12-06, before the batch run).**
- *Converter.* `experiments/infinity/lstar_regex.py`.
  1. It first tries determinisation and minimisation, capped at 20,000 DFA states, because a
     minimal DFA often gives a much shorter regex.
  2. If determinisation passes that cap, it eliminates states on the ε-free class NFA. This is
     the method registered above.
  3. In both cases the next state removed is the one with the smallest (in-degree × out-degree),
     and the regex is capped at 2,000,000 characters.
- *Caps.* A result over a cap is reported as TOO_LARGE, with the stage and the size reached. It
  is never truncated or approximated.
- *Validation.* Sampling: 300 NFA walks, 300 random words and 300 one-character mutations,
  comparing `re.fullmatch` with the saved repair's own simulation. This is evidence, not
  equivalence.
- *Units.* Every saved E2 least repair (one per assignment group) with outcome VERIFIED, at the
  time of the run. The rest of E2 follows after the merge. Each repair gets 300 s.
- *Measures.* For each repair:
  - success, or TOO_LARGE (and at which stage);
  - regex length, and the DFA, minimal-DFA or NFA size;
  - validation mismatches.

  A group whose command-line condition is `true` gives the universal language; these are
  counted separately.
- *Prediction.* Most least repairs are too large to deploy as a single regex. A 2 MB cap is far
  above what real back-ends accept.
- *Pre-registration tests (not in any denominator).*
  - Two such groups gave the universal regex, with 892 sampled words and 0 mismatches.
  - A third group passed 200,000 DFA states, and its NFA elimination passed 2 MB with 314
    states left.
- *Scheduling.* The batch starts after E11 finishes, so that it does not add load to A's E2
  run, whose time-outs depend on the load.

**E7-A1 result** (batch 2026-12-06 15:54–17:09 UTC, code `9e783fd45d4e`; records private, SHA-256
prefix `8a2fe4cfcf242d5e`; aggregates only).
- *Units.* The 122 VERIFIED least repairs saved by A's E2 run when the batch started: 122
  assignment groups from 25 (tool, profile) units.
- *Outcomes:*
  - **5 universal**: the group's command-line condition is `true`, so the minimal DFA has 1 state
    and the regex is trivial. Counted separately, as registered. Validation found 0 mismatches
    in 4,481 sampled words.
  - **115 TOO_LARGE.** In every one, determinisation passed the 20,000-state cap. State
    elimination on the ε-free NFA then passed the 2,000,000-character cap, with 314 to 3,609
    states still to eliminate (NFAs of 1,302 to 7,675 useful states).
  - **2 errors**: 1 time-out at 300 s and 1 killed by the memory limit (exit 137). Not counted
    as either outcome.
  - **0 non-universal least repairs** were converted to a single regex within the caps.
- *Prediction met*, more strongly than stated. No non-trivial least repair in this set is
  deployable as one regular expression under the caps. ρ is deployable only as an automaton
  matcher (`least_match.py`, which decides membership in L(H) directly), or after a
  non-optimal size-bounded approximation, which loses the least-repair guarantee.
- *Scope.* These are the repairs of positions 0–121 of A's E2 shard, in the plan's
  small-first order. Larger instances are not expected to convert more easily, but that
  is not measured. The remaining E2 repairs are converted after the merge.

## E8: independent binding check (L21; registered 2026-12-05 14:10 UTC, before any run)

- **Question.** Is each certified automaton the language of the rule it names (rule binding)?
  Does each certified chain contain the image computed by an independent ArgFuscator model
  (model binding)? Register row R27.
- **Method.**
  - `export_certs.py` regenerates and keeps every E1 certificate. A regenerated SHA-256 equal to
    the recorded one shows deterministic production.
  - A clean-room binder (`independent/binder/`), written without reading RuleProof's producer
    code, compiles each rule from its YAML. It decides L_binder = L(A_cert) at the character
    level, for every exported group.
  - Model binding is a second stage, registered separately before it is run.
- **Outcomes.** BOUND, MISMATCH (with a witness, investigated against the Sigma specification),
  UNSUPPORTED (the construct is named) and ERROR. All counts are reported.
- **Rule binder built (2026-12-05 ~17:20 UTC)** in `independent/binder/`.
  - **Independence.** Its own interval automata and a Sigma compiler written from the
    specification documents. No RuleProof producer code was read or imported. 23 unit tests.
  - **Each certificate is checked for:**
    - L_v = L(A_cert), at character level;
    - cube consistency within the group;
    - irrelevance of the atoms the cube leaves out.
  - **Shown to detect errors.** Deliberate mutations of rules, cubes and certificates were each
    caught with a shortest witness.
  - **Rule coverage.** 1,187 of 1,193 process_creation rules compile. The rest: `\b` in 2 rules,
    a bound above 200 in 1, resource limits in 3.
- **Trial results (not the denominator).** 5 of 5 PCC 2 and 5 of 5 PCC 1 certificates are BOUND
  (lead re-run: 5 of 5). These five languages are simple (mostly Σ*), so the full export is the
  real test.
- **Result, rule binding (completed 2026-12-06 11:24 UTC).**
  - Scope (i), PCC 2: the 278 VERIFIED groups of E1c were regenerated (`export_certs.py --chars`).
    All 278 are byte-identical to E1c's recorded certificates (SHA-256), so production is
    deterministic at character level. The binder found **278 of 278 BOUND**.
  - Scope (ii), PCC 1: 238 of 238 BOUND (E1-ii).
  - Every certified group in both scopes is therefore bound to its rule. No certificate failed
    to bind, and no rule failed to compile among the certified ones.
- **Status.**
  - Rule binding: complete.
  - Model binding (stage 2: τ's image rebuilt independently of RuleProof's model code) is not
    built. L21 stays partly open on the model side, and the paper says so.

## E9: Windows semantic validation (approval B, registered 2026-12-05 14:10 UTC)

- **Question.** Do variants of harmless commands produced by ArgFuscator's own generator, and the
  multi-character case mappings of L25, behave like the original commands on real Windows?
- **Package.** `experiments/infinity/windows_validation/`: harmless invocations, generator
  variants (seeded), argv-echo fixture, case-mapping tests, runner, analysis with Clopper–Pearson
  intervals.
- **Where.** This container cannot run Windows (no KVM). The package runs in an isolated
  Windows VM or Windows Sandbox, chosen by the author, or in a GitHub Actions Windows runner
  once the author approves.
- **Package built (2026-12-05 ~17:00 UTC).**
  - 41 of 44 tools covered. regsvr32, wscript and msiexec have no harmless console mode; cscript
    covers the script host.
  - 4,320 generator variants: ArgFuscator's real modifier code, run headless with a seeded PRNG
    on the harmless commands only. Reruns give identical output.
  - Case-mapping tests for L25, using the 102 BMP characters whose JS `toUpperCase` is
    multi-character. 76 of them occur in RandomCase's flip relation, the L25 figure; RuleProof's
    table `js_case_tables.json` gives the same counts.
  - An argv-echo fixture and a reference splitter, which matches Microsoft's documented
    CommandLineToArgvW examples.
  - A PowerShell 5.1 runner and an analysis with Clopper–Pearson intervals.
- **Tested here:** the Node harness, the analysis (on a synthetic CSV) and the reference
  splitter. **Untested** (no Windows or pwsh here): the PowerShell scripts and the C fixture.
- **Predicted non-equivalence, stated before any Windows run.** Several profiles apply
  RandomCase to `value` and `path` tokens. For case-sensitive consumers, e.g. `findstr /L`
  search strings, such variants should change behaviour.
- **Status.** Waiting for the author to choose where it runs (Windows Evaluation VM, Windows
  Sandbox, or the inactive GitHub Actions workflow, which needs approval). No Windows result
  exists yet.

**E9 amendment A1: where and how it runs (registered 2026-12-06, before any Windows run; author decision D1).**
- *Where.* A GitHub-hosted `windows-latest` runner on the public repository
  (`.github/workflows/windows-validation.yml`). The workflow is triggered only by a change to
  `experiments/infinity/windows_validation/RUN_REQUEST` on the integration branch. Results go
  to the branch `claude/upbeat-keller-8uhpow-winval`.
- *Isolation.* A hosted runner is not an isolated VM. Only `harmless_commands.json`
  invocations are run, as the package's safety design requires.
- *Coverage, nothing sampled.*
  - (a) All 4,320 committed variants (`-MaxPerScenario 0`), 15 s per process, including the
    two tools flagged admin-required (read-only `bcdedit`/`fltmc` enumerations; the runner is
    an administrator). Admin-only tools are not skipped.
  - (b) The L25 case-mapping tests.
  - (c) The 11 documented argv cases.
  - (c+) *Added measure.* Every variant and every original, with the program name replaced by
    `argv_echo.exe`, is passed verbatim to CreateProcessW. Each line records whether
    CommandLineToArgvW, the CRT and the reference splitter agree on argv[1:].
- *Determinism check, also added.* The workflow clones ArgFuscator.net at `aeca415`, rebuilds
  the bundle with TypeScript 6.0.2 and regenerates the variants. It then records whether
  their SHA-256 equals the committed `variants.jsonl`.
- *Analysis.* As registered: `analyze.py`, with Clopper–Pearson intervals per tool and
  modifier.
  - Every non-equivalence is reported with its category; none is excluded.
  - A failed step is reported as failed: steps continue on error, and the step outcomes are
    saved with the results.
- *Predictions (unchanged).*
  - RandomCase on `value`/`path` tokens changes behaviour for case-sensitive consumers.
  - For (c+), the reference splitter, CommandLineToArgvW and the CRT agree on almost all
    lines. Any disagreement is reported individually.
- *Limits stated in advance.*
  - One Windows image (the runner's Windows Server version), not Windows 10/11 client builds.
  - This validates the generator variants of harmless instantiations. It does not cover the
    whole support of τ_p, nor attack commands.

**E9 amendment A2: added measure (b2) (registered 2026-12-06 15:22 UTC, while run 1 was in
progress and before any of its results were seen; it applies from run 2).**
- *Question.* Does a real Windows program read a JavaScript multi-character case mapping as the
  ASCII letters? This is the L25 question asked of a program's argument parser rather than of a
  string-comparison API.
- *Method.* `case_mapping/ligature_argv_test.ps1` runs `net.exe stop` and `net.exe start` on a
  fixed service name that cannot exist (checked before the run). The sub-command is written
  in ASCII, in upper case, and with U+FB05 or U+FB06 in place of `st`. A nonsense sub-command is
  the control. Each case is classified from net.exe's output: `SUBCOMMAND_UNDERSTOOD` (message
  2185, "service name is invalid"), `SYNTAX_ERROR`, or `OTHER`. All raw exit codes and output
  heads are kept. It is harmless: no service exists to stop or start.
- *Prediction.* The ASCII and upper-case forms are understood. The ligature forms give
  `SYNTAX_ERROR`, because Windows case mapping is one-to-one per UTF-16 unit. If so, witnesses
  that need a multi-character flip are generator artefacts for this program (L25).

**E9 run 1: result** (GitHub Actions run 47665991878, commit `d576ef4`, Windows Server 2025
Datacenter build 26100, runner image win25-vs2026 20261129.326.1, 2026-12-06 15:17–15:23 UTC;
raw outputs on branch `claude/upbeat-keller-8uhpow-winval`, `winval/run-47665991878-1/`).
- *Determinism.* The variants regenerated from ArgFuscator `aeca415` are byte-identical to the
  committed file (SHA-256 `8564f35d…`, LF line endings). The workflow's own check reported
  `identical: false`. It had hashed the Windows checkout, which `core.autocrlf` converts to CRLF
  (`3aa2c5b3…`, which is exactly the committed file with CRLF). This reconciliation was done
  after the run and can be checked by anyone. Run 2 compares the LF forms and saves the
  regenerated file.
- *(a) Generator variants.*
  - 4,320 registered; 4,220 run. The 100 `wmic` variants were not run because `wmic.exe` is
    absent from Windows Server 2025 (recorded as `exe_not_found`, not counted as equivalent).
  - Of the 4,220: 3,990 equivalent (94.5%) and 230 not equivalent. By category: 216
    output_differs, 10 both_differ, 4 variant_timeout.
  - They concentrate in a few (tool, scenario) cells:
    - taskkill: RandomCase 20/20, all 20/20;
    - icacls: RandomCase 20/20, all 20/20, FilePathTransformer 16/20;
    - extrac32: RandomCase 20/20, all 20/20 (15 output, 3 timeout, 2 both), QuoteInsertion 4/20
      both;
    - certutil: FilePathTransformer 17/20, all 17/20;
    - expand: FilePathTransformer 17/20, all 14/20, Sed 3/20;
    - xcopy: all 10/20, FilePathTransformer 7/20;
    - reg: CharacterInsertion 2/20, all 2/20 (both);
    - certreq: all 1/20 (timeout).
  - Every other cell is 20/20 equivalent. Per-cell Clopper–Pearson intervals are in
    `analysis.json`.
  - *Cause not yet determined.* Run 1 kept only hashes of the normalised output. In many
    output_differs cells the exit codes are equal (e.g. taskkill 128 and 128), which fits output
    that echoes the case-changed argument, but that is not established. **No variant is
    reclassified.** Run 2 adds diagnostics without changing any classification.
- *(b) Case mapping (L25).* 40 of 40 characters behave as predicted. The JavaScript
  multi-character upper-case form is not equal under .NET OrdinalIgnoreCase, not `CSTR_EQUAL`
  under `CompareStringOrdinal(ignoreCase)`, and not found by a file-system lookup. Each
  character's own .NET upper-case form passes all three checks (40 of 40). U+FB05 and U+FB06
  were not among the 40 characters; (b2) covers them.
- *(c) argv.*
  - Documented cases: the CRT matches the expected argv in 11 of 11 cases,
    CommandLineToArgvW in 10 of 11. For `"a""b" c`, CommandLineToArgvW gives `a"b c`: it stays
    in quote mode after a doubled quote. The CRT gives `a"b` and `c`. This is a known
    difference between shell32 and the post-2008 CRT; the expected file followed the CRT.
  - (c+): 4,361 lines (41 originals and 4,320 variants). CommandLineToArgvW, the CRT and the
    reference splitter agree on argv[1:] for every line; 0 errors.

**E9 amendment A3: diagnostics for run 2 (registered 2026-12-06, after run 1's results were
seen; disclosed as such).** These measures only describe; no classification rule changes, and
run 1's numbers stand as the registered result.
- `run_validation.ps1` runs each original twice and records `baseline_stable`.
- For non-equivalent variants only, it records `out_eq_ignorecase` and the first 240
  characters of both normalised outputs.
- The regeneration check compares LF forms and saves the regenerated variants.
- Every step has an id, so `step_outcomes.json` records each step's outcome.
- Any explanation of the 230 non-equivalences drawn from these diagnostics is reported as a
  post-hoc analysis, next to the registered counts.

**E9 run 2: result** (run 47666915428, commit `302690c`, the same image;
`winval/run-47666915428-1/`).
- *Reproduction.* All registered counts are identical to run 1: 4,220 run, 3,990 equivalent,
  216 output_differs, 10 both_differ, 4 variant_timeout, wmic absent. Every step succeeded.
  The regenerated variants equal the committed file (LF SHA-256 `8564f35d…`, `identical: true`).
  Every original's output was stable across two runs (4,220 of 4,220 `baseline_stable`).
- *(b2) Ligature argv test: prediction confirmed.*
  - `net stop` and `net start` in ASCII or upper case are understood: message 2185, exit 2.
  - With U+FB05 or U+FB06 in place of `st`, net.exe gives a syntax error (exit 1).
  - The nonsense control also gives a syntax error.
  - So for this program a JavaScript multi-character case mapping does not stand for the ASCII
    letters. Witnesses that need such a flip are generator artefacts (L25). This includes the
    finding of the 2026-12-05 disclosure assessment.
- *Post-hoc classification of the 230 non-equivalences* (amendment A3;
  `posthoc/classify_nonequiv.py`, written after both runs were seen). It is judged on the
  first 240 characters of output, so it is approximate:
  - 99 ECHO_CASE: the outputs differ only in letter case; the program echoes the
    case-changed argument (taskkill, icacls, extrac32);
  - 101 ECHO_PATH: equal once the echoed fixture path and column padding are normalised
    (certutil, expand, xcopy, icacls);
  - 30 BEHAVIOUR:
    - reg 4: CharacterInsertion inside the `query` sub-command is rejected;
    - extrac32 9: QuoteInsertion makes `/"d"`, rejected as an invalid switch, and 3 timeouts;
    - expand 4: a Sed rewrite turns listing into extraction;
    - certreq 1 timeout;
    - icacls 12, where the 240-character prefix may have cut an echo.
  - Bounds: strict equivalence is 3,990 of 4,220 (94.5%). Counting echo-only differences as
    equivalent gives at most 4,190 of 4,220 (99.3%). At least 18 variants (reg, extrac32,
    expand) are behaviourally different. ArgFuscator's execution-equivalence claim (L05) fails
    for these (tool, modifier) cells.

## E10: first-token sensitivity of ROBUST verdicts (finding R6-1; registered 2026-12-05 22:24 UTC (commit 512cec6), before the full run)

- **Trigger.** The v3 cross-check (independent, sampled) found 1,987 contradictions of ROBUST
  verdicts. All were confirmed by the independent generator replay, and all fall in 4
  (rule, tool) units, 3 of them on the trimmed domain whose verdicts E1 certified. Every one is
  on a command line whose first token is not the tool's basename.
- **Root cause.** `argfuscator_global.type_ok(profile, tool)` restricts τ⁺_p to command lines
  whose first token invokes the tool by name. ArgFuscator has no such restriction. So
  τ_p ⊆ τ⁺_p fails outside that set, and was undocumented (new limitation L28).
- **Question.** How many v3 ROBUST verdicts depend on the restriction?
- **Method.** Re-decide every ROBUST (rule, tool, profile, domain) unit with the first token
  unrestricted (`tool=None`), same code and the same 240 s budget. Outcomes: STILL_ROBUST,
  FLIPPED_EVADABLE, UNDETERMINED, TIMEOUT, ERROR.
- **Consequence, whatever the result.**
  - Robustness is reported under both attacker scopes: (i) the invoked binary keeps its name;
    (ii) arbitrary first token, which covers renamed binaries.
  - E1 certificates remain valid statements about scope (i). They are re-certified for
    scope (ii) where it holds.
- **Smoke test (not part of the denominator).** First 4 units: 2 STILL_ROBUST, 2 FLIPPED_EVADABLE.
- **Result (completed 2026-12-05, code 512cec6df675, 511 units; aggregates only).**

  | Domain | ROBUST units under scope (i) | STILL_ROBUST under (ii) | FLIPPED_EVADABLE | UNDETERMINED | Flip rate, 95% CP |
  |---|---|---|---|---|---|
  | trimmed (E1-certified) | 257 | 237 | 19 | 1 | 7.4% [4.5, 11.3] |
  | all | 254 | 233 | 20 | 1 | 7.9% [4.9, 11.9] |

  *Note (2026-12-06, challenge CH-B-6).* The intervals in this table treat the 257 units as
  independent trials. They are a census of all ROBUST units and cluster by rule (the 19 flips
  come from 4 of 62 rules), so the publication reports the counts with the rule-level count
  (4 of 62) beside them. An interval, if kept, is computed at rule level (Clopper–Pearson 95%
  [1.8, 15.7]%) with the population assumption stated. The numbers above are unchanged.

  - The flips come from 4 of the 62 rules that have a ROBUST unit. They are child-process and
    parent-image rules whose atoms do not constrain the child's command-line head.
  - By tool: regsvr32 8, cscript 6, wscript 6, powershell 5, bitsadmin 4, wmic 2, netstat 2,
    nltest 2, tasklist 2, ping 1, certutil 1.
  - Both UNDETERMINED units are the renamed-schtasks rule (p0, both domains). The
    whole-language image hit the memory limit (133 s and 141 s). The procedure stays sound: it
    does not return ROBUST.
  - All 4 cross-check contradiction units now get a non-ROBUST verdict (3 EVADABLE,
    1 UNDETERMINED). No ROBUST verdict under scope (ii) is contradicted by the cross-check
    sample.
  - Time per unit: median 0.01 s, max 141 s.
- **Consequences.**
  - 237 of the 257 E1 certificates (92.2%) have verdicts that also hold under scope (ii). They
    must still be re-certified with a tool-free model before they are called certified for (ii).
  - 20 certificates are valid only for scope (i): the 19 flips, plus the renamed-schtasks
    unit, which is vacuous under (i) because that rule targets renamed binaries.
- **Status.** Complete. Scope (ii) is the paper's primary attacker scope. Next: re-certify
  scope (ii) (E1-ii).

## E10-X: cross-check of scope-(ii) ROBUST verdicts (registered before the fresh-seed run)

- **(a) Re-reading the existing v3 cross-check (no new samples).** Its records were restricted
  to the 470 units (237 trimmed, 233 all) that E10 found STILL_ROBUST:
  - 441 units checked, 29 check timeouts (300 s);
  - 715,350 matched commands and 7,785,365 forward generator outputs;
  - **0 contradictions**.

  All 1,987 earlier contradictions lie in the 5 units E10 made non-ROBUST: 1,978 in renamed
  schtasks (UNDETERMINED, both domains) and 9 in 3 FLIPPED units.
- **(b) Fresh-seed run.** `experiments/infinity/crosscheck_scope2.py` runs the unchanged
  cross-check on the same 470 units, with every seed salted (`s2`), so every sample is new.
  - Prediction: 0 contradictions.
  - Any contradiction is a soundness defect of the scope-(ii) verdicts and is reported.
  - Queued after audit A1, `--jobs 2`.
  - **Result (completed 2026-12-06 ~11:50 UTC).**
    - Of the 470 units (225 rule-tool pairs), 423 were checked and 47 hit the 300 s check
      timeout.
    - 397,758 matched commands, each also decided ROBUST by the exact per-command procedure.
    - 4,480,412 forward generator outputs.
    - 12,666 sampled commands fell outside the model's domain and were skipped.
    - **0 contradictions.**
  - Together with (a): over 1.1 M sampled commands and 12.3 M generator outputs from two
    independent seed sets, no scope-(ii) ROBUST verdict is contradicted. This is evidence, not
    proof: the cross-check samples.

## E11: hardening P1/P3 under attacker scope (ii) (registered before the full run)

- **Question.** OMEGA proved P3 for its hardened rules under scope (i): every generator output
  of an event the original rule matches is matched by the hardened rule, provided the first
  token is the tool's basename. Which of those proofs still hold when the first token is
  arbitrary?
- **Method.** `experiments/infinity/exp_harden_scope2.py` re-runs `obf_repair.harden`
  unchanged, with `GlobalModel.of(profile, None)`. Units: every v3 record whose hardening ran
  without a time-out or error (389 records). Time limit: the pipeline's,
  2 × 240 s × profiles. Patch check: under the patch, `GlobalModel.of(p, "tasklist")` has a
  7-state TypeOK automaton, the same as scope (ii); scope (i) has 48.
- **Measures.**
  - Emitted YAML identical to v3 (synthesis must not depend on the scope).
  - P1.
  - P3 under scope (ii) against v3's P3: True→True, True→False (counterexample kind
    filter-entry or residual), True→None, and the other cells.
- **Prediction.**
  - YAML identical everywhere.
  - Most P3=True proofs hold: the widened patterns tolerate the modifiers wherever they occur.
  - P3 fails where an exclusion (filter) depends on the first token.
- **Consequence.** Repair claims and any SigmaHQ contribution (approval A) use the scope-(ii)
  P3.
- **Smoke test (not in the denominator).** The first 3 records: YAML identical, P3 True→True.
- **Result** (complete 2026-12-06; 389 of 389 records; code `89cc68e3bd70`; records SHA-256
  `6d3e9018…94df5b0`, scratch, mirrored to the private repository).
  - *Emitted YAML.* 379 of 379 emitted records are identical to v3. The other 10:
    - 8 were not emitted, in v3 either, for the same reasons: 6 "multi-character case flip
      not supported in a class", 1 Sed window limit, 1 regex anchor;
    - 2 timed out (ping, regedit), both P3 None in v3.
  - *P1.* 379 True→True; 10 None (the 8 not emitted and the 2 timeouts).
  - *P3* (v3 → scope (ii)):

    | v3 \ scope (ii) | True | False | None |
    |---|---|---|---|
    | True | **274** (223 rules) | 0 | 0 |
    | False | 0 | 99 (89 filter-entry, 10 residual) | 0 |
    | None | 1 (curl, 621 s) | 0 | 15 (incl. 2 timeouts, 8 not emitted) |

  - *Predictions.*
    - YAML identical everywhere: confirmed.
    - Most P3 proofs hold: all 274 hold.
    - P3 fails where a filter depends on the first token: not observed, 0 of 274.
  - Time: median 13.8 s, max 620.7 s per record.
  - *Scope of the result.* Every P3 here is relative to τ⁺_p. Whether τ⁺_p contains the real
    generator is tested by E12. P3 inherits any miss E12 confirms.

## Smoke tests already run (not part of the denominators)

| Rule / tool | Classes | Chain | Certificate | Check |
|---|---|---|---|---|
| `proc_creation_win_arcsoc_susp_child_process.yml` / wmic | 214 | 0.3 s | 813 KB | VERIFIED robust, 4.7 s |
| same rule / powershell | — | 37 s | 13.5 MB, 34,735 invariant entries | VERIFIED robust, 34 s |

The first two least-mode smoke tasks (addinutil and powershell rules) timed out at 400 s.

## E1-ii: certificates under attacker scope (ii), arbitrary first token (registered before the full run)

- **Question.** Which of the 257 trimmed-domain units that E1 certified under scope (i) can be
  certified when the first token is unrestricted?
- **Method.** `experiments/infinity/exp_certify_scope2.py` runs `exp_certify.py --mode robust`
  with `GlobalModel.of(profile, None)`. Everything else is identical to E1: the same producer,
  the Coq-extracted checker, a 900 s timeout and the same unit order. The 19 E10 flips are
  included as a control.
- **Prediction.**
  - About 237 CERTIFIED (the E10 STILL_ROBUST units), minus timeouts, which may increase
    because the first-token stage is larger.
  - The 19 flips end as EVADABLE_CONFIRMED: a counterexample from the class-level chain,
    confirmed by the exact recheck.
  - Any other outcome on a STILL_ROBUST unit (a confirmed counterexample) would mean E10 and
    E1-ii disagree, and is reported as such.
- **Smoke tests (not in the denominator).**
  - The 6 smallest units: all CERTIFIED.
  - Control (tasklist p0, an E10 flip): EVADABLE_CONFIRMED in 2.6 s.
  - The tool-free TypeOK automaton has 7 states, against 48 under scope (i).
- **Later.** PCC 2 (`--chars`) for scope (ii), then export and the binder.
- **Result (completed 2026-12-06 ~04:05 UTC, code 2f32d6ae8f95, 257 units).**

  | E1-ii verdict | E10 STILL_ROBUST | E10 FLIPPED_EVADABLE | E10 UNDETERMINED |
  |---|---|---|---|
  | CERTIFIED | 237 | 0 | 0 |
  | EVADABLE_CONFIRMED (exact counterexample) | 0 | 18 | 0 |
  | timeout (900 s) | 0 | 1 (powershell p0) | 1 (renamed schtasks p0) |

  - E1-ii and E10 agree on every unit that both decided. They are two code paths: OMEGA's
    universal decision, and the certificate producer with the Coq-extracted checker.
  - Certified: 237 of 237 E10-STILL_ROBUST units, 95% CP [98.5, 100]%. As a share of all 257
    scope-(i) ROBUST units: 92.2%, CP [88.2, 95.2]%.
  - The certified units have 238 groups, all VERIFIED robust (PCC 1).
  - Pair wall-clock: median 37 s, max 791 s.
  - Certificates: median 2.7 MB, max 52.0 MB.
  - Checking: median 26.1 s, max 296 s.
  - The prediction holds.
- **Export and binding (completed 2026-12-06 ~07:55 UTC).**
  - The 238 VERIFIED groups were regenerated by `export_certs_scope2.py`. All 238 came out
    byte-identical to the recorded certificates (same SHA-256) and were VERIFIED again.
  - The clean-room binder (`independent/binder`) found all 238 BOUND. Each certificate's
    language equals the rule's own L_v, rebuilt from the YAML at character level, together with
    the assignment cubes.
  - Model binding (τ's image rebuilt independently) is still not covered (L21, part 2).
- **PCC 2 under scope (ii) (completed 2026-12-06 ~09:50 UTC, code 52fc7791ba68, 257 units).**
  - 237 CERTIFIED, all 238 groups VERIFIED robust_c by the extracted checker. They are exactly
    the E10-STILL_ROBUST units and exactly the PCC 1 CERTIFIED units.
  - **19 of 19** E10 flips EVADABLE_CONFIRMED. The powershell unit that timed out at PCC 1 was
    confirmed here.
  - 1 MemoryError: renamed schtasks, which was UNDETERMINED in E10 and timed out at PCC 1.
  - No disagreement with E10 or with PCC 1.
  - Pair wall-clock: median 13 s, max 265 s.
  - Certificates: median 2.7 MB, max 52.0 MB.
  - Checking: median 9.4 s, max 106 s. This is faster than E1c's 29.6 s under scope (i), which
    ran with more concurrent jobs. Timings are wall-clock on a shared 4-core machine, so the two
    are not a controlled comparison.
- **Status.** Complete: PCC 1, PCC 2, export and rule binding for scope (ii).


## E12: conformance of the real generator to the model (T25; registered 2026-12-06 15:35 UTC, before the full run)

- **Trigger.** AI expert review 1, W5 (`coordination/reviews/AI_EXPERT_REVIEW_1.md`). T25
  (τ_p ⊆ τ⁺_p) had been tested only against artefacts written in this project. The real
  generator was never run as the oracle.
- **Question.** For outputs x of ArgFuscator's own code at `aeca415` from an input c under
  the windows profile p, how often is x outside:
  - (1) τ⁺_p(c) under scope (ii), the model behind every ROBUST verdict and certificate;
  - (2) the same under scope (i);
  - (3) τ_p(c) per the per-command model (`ToolProfile.generates`), which confirms EVADABLE
    witnesses?
- **Generator.** `experiments/infinity/t25_conformance/t25_gen.js`. It runs ArgFuscator's
  TypeScript, compiled by E9's `build_bundle.sh`, in a Node sandbox. The input is tokenised by
  ArgFuscator's own `Modifier.CommandTokenise` with the profile's argument vocabulary, as the
  web UI does. Each modifier is constructed with the model's settings, in model order (scenario
  `all`) and alone (one scenario per modifier). Math.random is seeded per output. Deviation
  from the UI: no retry until the output differs. The retry only removes outputs, so this
  cannot hide a miss.
- **Inputs** (`make_inputs.py`, seed 12; nothing is executed):
  - (H) the 41 harmless commands of E9, 500 seeds per scenario;
  - (S) for each of the 68 models with a windows profile, 250 synthetic commands, 10 seeds per
    scenario. A synthetic command is a tool name in 5 spellings followed by 1–6 tokens, drawn
    from the profile's argument vocabulary or from benign value fragments: reserved domains
    and addresses (RFC 2606/5737), a temp path, numbers, quoting, carets, percent signs, and
    characters with special case mappings.
  - About 1.0 × 10⁶ outputs in all.
  - *Deviation from the review's request, and why.* The review also asked for AMIDES attack
    command lines and members of L_v. Both are attack-shaped; the project rule is never to run
    the generator on attack commands. That gap is stated as a limitation of E12.
- **Check.** `check_membership.py`. τ⁺_p(c) is built once per (profile, c) for each scope;
  every output of c is tested against it, and `generates` is called per output.
  - Each original is classified by `check_domain` as in or out of the domain on which
    verdicts are stated.
  - Outputs of scenarios that use a modifier the profile does not model are counted apart.
  - Budget: 600 s per original. An exceeded budget is counted as "not checked", never as a
    pass.
- **Compute.** GitHub-hosted `ubuntu-latest` runners on the public repository
  (`.github/workflows/t25-conformance.yml`): 20 jobs × 4 processes, at no cost. Results go
  to branch `claude/upbeat-keller-8uhpow-t25`.
- **Primary measure.** In-domain originals, modelled modifiers: the number of outputs with
  (1) false, with a Clopper–Pearson interval over outputs *and* the number of distinct inputs
  and (tool, scenario) cells affected (outputs of one input are correlated). Every miss is
  root-caused to a modifier stage, using the per-modifier traces the generator records.
- **Smoke results seen before this registration (disclosed).**
  - 3 harmless commands × 14 outputs: 2 misses, both powershell `all`. In the trace,
    OptionCharSubstitution writes U+2014 onto an option that Shorthands had just shortened.
    The model admits only `/` and `-` there.
  - 20 synthetic inputs, 1,120 outputs: 83 outputs outside τ⁺_p under both scopes, from 10
    inputs.
    - Some are on in-domain ASCII inputs (net: an abbreviated `/CLOSE` → `/Cl` combined
      with QuoteInsertion; reg CharacterInsertion; tasklist; takeown; nslookup).
    - Some involve Sed on characters with special case mappings (cmstp: U+FB06 rewritten to
      U+02E2).
- **Prediction (stated now).** Misses are concentrated in a few modifier interactions
  (Shorthands or ReorderArgs followed by a character-level modifier) and in Sed's
  case-insensitive matching of special characters, not spread evenly.
- **Consequences, decided now.** Any confirmed in-domain miss of τ⁺_p falsifies T25 as
  stated. Every ROBUST verdict and certificate then remains a true statement about τ⁺_p, but
  not about the generator. The model is corrected as a new version (OMEGA's frozen code is
  not edited in place; the fix is registered as an amendment). The affected units are
  re-decided on the corrected model, and E12 is re-run on it. Until then, the manuscript
  states T25 as falsified, with the measured rate.

**E12 amendment A1** (registered 2026-12-06, before any result of run 1 was seen; run 1 was
already queued).
- *Defect in the driver.* Run 1's driver applied the modifiers of scenario `all` in the model
  file's order. The web UI applies the checked options in document order. That order is the
  registration order of the modifier classes, alphabetical in the bundle, and it is the order
  RuleProof's model assumes (`CANONICAL_ORDER`; loading a profile does not reorder the
  options). Re-running the smoke inputs with the UI's order removed both harmless misses. Both
  had been in the powershell `all` scenario.
- *New scope fact, to be disclosed.* The UI makes the options draggable (`slist`), so a user
  can apply the modifiers in any order. τ_p as RuleProof defines it is the default-order
  generator. A user who reorders the modifiers is outside the attacker model (new limitation
  L30).
- *Change.*
  - `all` now follows the UI's default order.
  - A new scenario, `all_model_order` (the model file's order, which a user can reach by
    dragging), measures order sensitivity and is reported apart from the primary measure.
  - Single-modifier scenarios are unchanged.
- *Run 2 is the primary run.* Run 1 is kept and reported as superseded. Its single-modifier
  scenarios are order-independent and must agree with run 2's.
- *Smoke results with the corrected driver (disclosed).* 20 synthetic inputs, 1,320 outputs.
  The in-domain misses under the UI's order fall in two narrow classes:
  - (a) Sed on characters with special case mappings (cmstp: U+FB06 rewritten to U+02E2);
  - (b) CharacterInsertion after a token that ends in a value character (`key:` gets a
    character appended after the `:`, so the UI's renderer then inserts a separating space;
    reg).
  The other in-domain misses are in `all_model_order`.

**E12 amendment A2: model v4 and run 3** (registered 2026-12-06, before any full-run result of
E12 was seen).
- *Model v4* (`experiments/infinity/model_v4/model_v4.py`). The frozen v3 modules are wrapped,
  not edited. v4 is designed from the smoke misses, so its E12 check is secondary evidence; the
  registered primary measure stays the v3 one.
  - *Renderer spacing.* A respacing stage before the erasing stage of τ⁺ sets each separator
    from the token's final last character. The per-command closure is assembled the same way.
  - *Domain D4.* D minus every command containing one of the 102 characters whose JavaScript
    upper case is longer than one code unit (`argfuscator.expanding()`). This removes Sed's
    misaligned case-insensitive index and RandomCase's multi-character flips, which Windows
    does not treat as case variants (E9 run 2).
- *Smoke check of v4.* All in-domain misses under the UI's order vanish: harmless 0 of 46,
  synthetic 0 of 440. The remaining in-domain misses are all in `all_model_order` (L30).
- *Run 3.* The same generator and the same inputs H and S, plus a new set S4 (seed 13, 250
  commands per model). S4's value fragments contain no D4-excluded character, so D4 is
  sampled densely. Every output is checked against both v3 and v4
  (`model_v4/check_v4.py`).
- *v4 measure.* In-D4 outputs of scenario `all` and of single modifiers: the count outside
  τ⁺(v4) under scope (ii), with distinct inputs and cells, and every miss root-caused. If it is
  0 in about 10⁶ outputs, T25 is supported for v4 on D4, with the order scope of L30. That is
  sampling evidence, not proof.
- *Consequence if v4 passes.*
  - All verdicts are re-decided under v4 on D4. ROBUST verdicts can change only through
    respacing, since D4 is a subset of D.
  - EVADABLE witnesses that use an excluded character, or that rely on the old spacing, are
    re-checked.
  - The re-decision is registered separately before it runs.
- *Run 3 is triggered* once run 2 is running: a new pending run in the same concurrency group
  would cancel a pending one.

**E12 run 1: result (secondary; driver defect of amendment A1)** (Actions run 47667834990, commit
`ef02142`, 20 of 20 jobs succeeded; raw outputs on `claude/upbeat-keller-8uhpow-t25`,
`t25/run-47667834990-1/`; aggregated by `t25_conformance/aggregate.py`).
- Run 1's scenario `all` used the model file's order, so it is the out-of-scope `all_model_order`
  of later runs (L30). Its single-modifier scenarios use the same driver as run 2 and are valid.
- *Harmless (H).* 108,000 outputs; 0 generator errors; 0 tokenisation failures; 0 unchecked.
  - Single modifiers: 87,500 of 87,500 inside τ⁺ (scope (ii)).
  - `all` in model order: 1,775 of 20,500 outside τ⁺, from 8 inputs. This is out of scope (L30).
- *Synthetic (S).* 897,500 outputs; 0 generator errors; 0 unchecked.
  - Single modifiers: 717,859 inside and 9,641 outside, both domains. The per-scenario counters
    do not split by domain.
  - In-domain totals over all scenarios: 843,928 inside, 31,102 outside.
- *Causes, from the recorded misses.* Each file records only its first 300 misses, and all 80 S
  files hit that cap, so this is a prefix sample, not a census.
  - In-domain single-modifier misses: 4,432 have a D4-excluded (expanding) character in the
    input (600 inputs, 13 cells). The other 584 (111 inputs, 7 cells) are all the renderer
    spacing defect, inspected by hand: CharacterInsertion after a value character (`:` or
    `=`) in reg, ipconfig, certutil and certreq, and Sed replacing `:` with a non-value
    homoglyph in makecab, nltest and route. In both cases the UI inserts a separator that
    model v3 omits.
  - No third cause appears in the sample.
- *Reading.* The two v3 defects of amendment A2 recur at scale, and no other cause was seen.
  Run 2 (primary, UI order) and run 3 (v4) follow.
