# Account C registrations

Every experiment here is registered before its run (COORDINATION.md section 5). The commit
time of each entry is the registration evidence. Analyses changed after results are seen are
reported as deviations, with the reason. Unit-level outputs stay in the private repository;
only aggregates are published.

---

## R-C-1: E2-ext, E2 time-outs re-run with a larger budget (WS-C2)

Registered 2026-12-06, before any E2-ext run.

- **Question.** How many E2 units that timed out at the registered 900 s budget are decided
  with twice the budget, and what do they give for E2's measures?
- **Population.** Every unit of the merged E2 record set (`merge_e2_shards.py` output, plan v1
  or a later amendment) whose record has `error == "timeout"`. Not included:
  - units that completed (including units with a `CHECKER_ERROR` group, which WS-C5 covers);
  - `MemoryError` and `worker died` records (the memory limit is unchanged, see Settings);
  - NOT_RUN units.
- **Settings.** Exactly E2's registered settings with only the time budget changed:
  `--mode least --domain trimmed --closure --save-least`. The time-out is 1800 s per unit
  (2 × 900 s; also the budget E2 was first registered with). The memory limit is unchanged:
  5 GiB RLIMIT_AS per worker (`exp_certify.MEMORY`), inherited by `pcc-check`. Same frozen
  code; every record carries the code fingerprint, the host and the load before and after.
- **Host.** Account C's machine only (4 cores, Intel Xeon @ 2.30 GHz, 15.7 GiB; STATUS.md).
  Every E2-ext outcome comes from this one host.
- **Order and sampling (fixed now, so partial completion stays a uniform sample).**
  - Each unit gets the rank u(k) = int(SHA-256("E2-ext/v1/" + json.dumps(key)), 16) / 2^256.
    The key is the 5-element E2 key.
  - Units are re-run in ascending u, among the time-outs known at the time.
  - Units are split between two processes by the parity of
    int(SHA-256("E2-ext/part/v1/" + json.dumps(key)), 16).
  - Time-outs become known as shard records arrive. Re-running may start on A's and C's
    time-outs before the merge. Records are kept only for units that are time-outs in the
    final merged set.
  - **Primary analysis set S.** Take u\* = the smallest u among final time-out units that were
    not re-run (u\* = 1 if all were re-run). S is the set of time-out units with u < u\*. Since
    u is a hash of the key, S is a Bernoulli (uniform) sample of the time-outs, with inclusion
    rate u\*. Re-runs with u ≥ u\* are reported separately and are not part of the primary
    estimate.
- **Deadline.** 2026-12-11 06:00 UTC. A unit still running then is stopped at the deadline
  and reported as not completed. All other unreached units are NOT_RUN.
- **Concurrency.** E2-ext starts only after shards C1 and C2 have finished, so it cannot slow
  them. It runs as at most 2 processes, plus at most one other C job (E2-ii or E5). The load is
  recorded per unit.
- **Measures, per unit.**
  - Outcome at 1800 s: completed, timeout, MemoryError, worker died, or other error.
  - The step reached at a time-out.
  - For completed units, E2's measures: the `least` certificate verdict per group, sizes, times,
    H4/H5 (split by OMEGA's P3 claim) and E3 closure.
- **Analysis.**
  - The proportion of S decided at 1800 s, with a 95% Clopper–Pearson interval.
  - The same, split by the host of the original 900 s time-out (A, B, C). A unit that timed
    out on a slower host may complete here because of the host. Units whose 900 s time-out was
    on host C isolate the effect of the budget alone.
  - Every non-completed outcome is counted. Inconclusive is never counted as success.
  - E2's registered results (900 s) are not replaced. E2-ext is reported as a budget
    sensitivity analysis. Any combined figure is labelled "decided within 1800 s on host C".
- **Prediction.** Fewer than half of the units in S are decided at 1800 s. The time-outs are
  the larger instances: `--order small` put them last, and the step-at-time-out profile of A's
  first 113 records shows many still checking at 900 s.
- **Wrapper.** `experiments/infinity/exp_certify_ext.py`, a new file that wraps
  `exp_certify.main` the way `exp_certify_shard.py` does. It is committed before the first
  E2-ext run.

---

## R-C-2: E2-ii, least repairs under attacker scope (ii) (WS-C3)

Registered 2026-12-06, before the run. Two smoke tests ran before this registration and are
excluded from every denominator. Both used small units and wrote to scratch, not to the record
directory: one E10 flip and one E2 calibration unit.

- **Question.** What are the least repairs ρ_ii = L ∪ τ_ii(L) under scope (ii) (arbitrary first
  token, the primary scope since R6-1)? Do they contain the scope-(i) least repairs
  ρ_i = L ∪ τ_i(L), as theory predicts?
- **Theory.** `argfuscator_global.type_ok(profile, tool)` intersects the first-token language
  of `tool` into BMP\*. Without a tool it is BMP\*. Every other stage of τ⁺ is identical
  (`stage_sfts`). So TypeOK_i ⊆ TypeOK_ii, the composed relation is monotone, τ_i(L) ⊆ τ_ii(L)
  and ρ_i ⊆ ρ_ii.
- **Units (trimmed domain), in this order.**
  - **(a) The 19 E10 flips.** These are the trimmed units that are ROBUST under scope (i) and
    FLIPPED_EVADABLE under scope (ii) in E10. They run in ascending order of E10 decision time.
  - **(b) E2 units whose least repair was VERIFIED.** These are units of the merged E2 records
    that completed, with every group `VERIFIED least` or INFEASIBLE and at least one
    `VERIFIED least`. They run in ascending u2(k) = int(SHA-256("E2-ii/v1/" + json.dumps(key)),
    16) / 2^256, among those known at the time.
  - **Primary sample of (b).** It is defined as for E2-ext: the units with u2 < u2\*, where u2\*
    is the smallest u2 not run by the deadline. That makes it a uniform Bernoulli sample.
  - **Target.** All 19 of (a), and at least 30 units of (b) if compute allows. Fewer than 30 is
    reported as such, with no extrapolation.
- **Settings.**
  - `exp_certify_least_scope2.py`: `exp_certify` least mode with the τ⁺ chain built by
    `GlobalModel.of(profile, None)`, patched in-process before any fork.
  - Time-out 1800 s per unit (the scope-(ii) chain is larger, and each group also builds the
    scope-(i) chain). Memory 5 GiB RLIMIT_AS per worker, as E2.
  - No `--closure`: E3 is not part of E2-ii. The hardened comparison (H4/H5 under scope (ii))
    is kept, using the v3 hardened YAML.
  - Patch check before the run: TypeOK has 48 states with a tool and 7 without, for tasklist
    p0 (`--selftest`). Inside every task, an assertion checks that the TypeOK stage used is
    `GlobalModel.of(profile, None).typeok`.
- **Measures, per group.**
  - The `least` certificate verdict for ρ_ii (extracted checker).
  - `rho_i_subset_rho_ii`, `rho_ii_subset_rho_i` and the consistency check `rho_i_subset_L`.
    These are exact decisions of `pcert.inclusion` over one shared class partition, not
    certificates.
  - The least-repair state counts under both scopes, and H4/H5 under scope (ii).
  - Times, and the outcome of every unit: completed, timeout, MemoryError, worker died, error.
- **Predictions.**
  - **P-ii-1.** ρ_i ⊆ ρ_ii in every group where it is decided. **A violation is a blocker**
    (challenge CH-C-n): it would contradict the monotonicity argument, or show a defect.
  - **P-ii-2.** Every unit in (a) has at least one group with ρ_ii ⊋ ρ_i. The unit is EVADABLE
    under (ii) and robust under (i), so ρ_i = L there and ρ_ii ≠ L in some group. A violation
    would contradict E10 or E1-ii (major).
  - **P-ii-3 (consistency).** `rho_i_subset_L` is true for every (a) group. For (b) groups it
    equals E2's `already_robust_for_tau_plus` for the same group. A mismatch is reported as a
    defect of the wrapper or of the comparison.
- **Exploratory, no prediction.** The share of (b) groups where ρ_ii = ρ_i, that is, where
  scope (ii) adds nothing to the least repair. It is reported with a 95% CP interval over the
  primary sample.
- **Concurrency.** Part (a) may run while the shards run, because its units are small (E10 time
  ≤ 37.4 s). It runs as one process at nice 19, and the load is recorded per record. If free
  memory falls below 3 GiB it is paused at a unit boundary. Part (b) runs after the shards.
- **Deadline.** 2026-12-11 06:00 UTC, with the same rule as E2-ext.

---

## R-C-3: E5, case-semantics sensitivity (WS-C4)

E5 is registered in EXPERIMENT_REGISTRY.md (2026-12-05: question, method, prediction). This
entry fixes the units, budget and analysis before the run. No E5 run has taken place.

- **Script.** `experiments/infinity/exp_case_sensitivity.py`, unchanged, run as
  `--jobs 1 --timeout 240` with a fresh `--out` directory. The script rewrites its record file
  on resume when it finds a truncated line. A fresh directory, never resumed over a truncated
  file, keeps the records append-only. A resume that would trigger the rewrite is instead
  started in a new directory, and the records are concatenated in the analysis.
- **Units.** Every v3 (rule, tool) pair with at least one verdict other than ROBUST: 527
  pairs, 1,120 (profile, domain) units. By faithful v3 verdict: 931 EVADABLE, 98 UNDETERMINED,
  58 TIMEOUT, 28 ERROR, 5 ROBUST. All-ROBUST pairs are skipped. By monotonicity (removing
  behaviours shrinks the relation) they stay ROBUST.
- **Scope.** Scope (i), as v3: the faithful baseline verdicts are scope (i). Scope (ii) is not
  covered by E5, and this is stated as a limitation.
- **Budget.** 240 s per (profile, domain), as E0. The projection from v3 times is about 10.8 h
  on one job. E5 runs after the shards, as one process.
- **Measures.** The transition matrix, faithful v3 verdict → one-to-one verdict, over the 1,120
  units.
- **Analysis.**
  - *Case-semantics changes* are transitions between decided verdicts:
    - EVADABLE → ROBUST;
    - EVADABLE → UNDETERMINED (this counts as an attacker-model effect only if the
      one-to-one model makes the procedure inconclusive);
    - ROBUST → EVADABLE (impossible by monotonicity; any case is a blocker).
  - Transitions into or out of TIMEOUT or ERROR depend on machine and budget. They are
    reported separately and are not counted as case-semantics effects.
  - The 5 ROBUST units are re-decided as a monotonicity check. They must stay ROBUST, or end in
    TIMEOUT or ERROR, which is reported.
  - For each changed unit, record whether the rule's filters contain a letter that a
    multi-character upper-casing can reach. This is the registry's prediction about where
    changes fall.
  - The share of EVADABLE units that change is reported with a 95% CP interval.
- **Prediction (from the registry).** Few verdicts change. Those that do are EVADABLE → ROBUST
  or UNDETERMINED, on rules whose filters contain letters reachable by a multi-character
  upper-casing.

### R-C-2 amendment A1 (2026-12-06, after 4 of 19 part-(a) units; disclosed as a post-observation change)

- **Observation that prompted it.** Unit 4 of part (a) ended with `MemoryError` (5 GiB) in the
  exact group-level comparison. Its scope-(ii) least repair had been built and `VERIFIED least`,
  and its scope-(i) least repair built (about 20k states). The antichain inclusion into a
  scope-(ii) least repair of comparable size then exhausted the memory limit. The record is
  kept as written. Its comparison counts as **undecided**.
- **Added measure: the P-ii-1 premise, per (tool, profile) of the units**
  (`experiments/infinity/e2ii_premise.py`):
  1. L(type_ok(p, tool)) ⊆ L(type_ok(p, None)), decided by `sfa.included`;
  2. every other stage of the two τ⁺ chains is structurally identical (start, final and
     transitions with guards and outputs). In `GlobalModel.__init__` only `typeok` depends on
     `tool`.

  With the monotonicity of the image, (1) and (2) imply ρ_i ⊆ ρ_ii for every language, and so
  for every group of that (tool, profile). This is an exact decision of the premise plus a
  paper argument, not a certificate. It is reported separately from the group-level check.
- **Unchanged.**
  - P-ii-1 is still evaluated on the group-level exact inclusion where it was decided.
    Undecided groups (memory or time) are counted as undecided, never as confirmations, and
    the premise never converts them.
  - Units, budgets, memory limit, P-ii-2 and P-ii-3 are unchanged.
  - Part (a) keeps running with the wrapper as registered. It is not interrupted.
- **Changed for part (b) only** (not started). The comparison runs the cheap consistency check
  `rho_i_subset_L` first, then ρ_i ⊆ ρ_ii, then ρ_ii ⊆ ρ_i. Each result is stored as soon as it
  is decided. This only changes which measures survive a memory or time failure.
- **Premise on part (a)**, run at about 14:57 UTC, before this amendment was committed: 9 distinct (tool, profile) pairs; premise (1) true
  for 9 of 9; stages structurally identical for 9 of 9.

### R-C-3 note (2026-12-06 17:01 UTC): E5 execution moved to A

The registry's E5 entry now has an *Execution* clause (added by A, 2026-12-06 16:05 UTC): E5
runs on A's host, with the same script, budget (240 s) and denominator as R-C-3. C has not run
E5 and will not run it unless the coordinator asks. Then R-C-3 applies unchanged. Nothing about
E5's units, budget or analysis is changed by this note.

## R-C-4: E2-R, least repairs under scope (ii) on a uniform random sample (AI review 1, W2.5/W7)

Registered 2026-12-06 17:01 UTC, before any E2-R run (no E2-R unit has been started). Assigned by the
coordinator (INBOX 2026-12-06 15:45 UTC). AI review 1 is an AI review, not human peer review.

- **Question.** Under attacker scope (ii), the paper's primary scope, for what share of the
  EVADABLE units can E2's procedure build and certify the least repair within E2's budget, how
  large are the repairs, and are they closed (E3)? E2 itself runs `--order small`, which the
  review calls a biased selection. This run samples uniformly.
- **Population (fixed now).** Trimmed domain, SigmaHQ `9688134`, ArgFuscator `aeca415`, v3
  records (SHA-256 `a2c61b3a…2a75`):
  - every v3 unit with verdict EVADABLE (457), and
  - the 19 E10 flips (ROBUST under (i), EVADABLE_CONFIRMED under (ii)); flip list SHA-256
    `313fae9f…8e52`, the same file as R-C-2 part (a).

  Total **476 units**, file private `agents/C/e2r/population_v1.jsonl` (SHA-256
  `019fee82ba93…59f6`). A scope-(i) EVADABLE unit is EVADABLE under (ii) because τ_i ⊆ τ_ii.
  The premise was checked, before this registration, on all 61 (tool, profile) pairs of the
  population with `e2ii_premise.py`: 61 of 61 true, other stages identical in 61 of 61.
  **Outside the population:** 99 trimmed units that are UNDETERMINED (54), TIMEOUT (31) or
  ERROR (14) under (i). Their scope-(ii) status is unknown. They are reported as a coverage
  limit, not imputed.
- **Sample.** Units run in ascending u(k) = sha256("E2-R/v1/" + json(key)) / 2^256, the order
  of the population file. The units attempted before the stop are a uniform random sample
  without replacement. The salt was fixed before any outcome was seen.
- **Stop rule.** No unit is started after **2026-12-11 06:00 UTC** (`--stop-at`). A unit
  already running finishes. If the whole population is done earlier, the run is a census of
  the 476. The sample size n is whatever the prefix reaches; it is not chosen after seeing
  outcomes.
- **Settings.** `experiments/infinity/exp_certify_e2r.py run`, wrapping `exp_certify.main`
  with E2's registered settings unchanged: `--mode least --domain trimmed --timeout 900
  --closure --save-least`, 5 GiB memory. The only change is the attacker scope:
  `certify.stage_sfts` is called with `tool=None`, so τ⁺, the least repair, the certificate,
  the closure check and the hardened comparison are all scope (ii). The wrapper refuses any
  other flag.
- **Compute.** One process on C's host. It starts after the C1/C2 shards and the WS-C5
  reproduction, beside the two E2-ext processes. The memory guard is extended to pause E2-R
  (never E2-ext) below 3 GiB available. Pauses are logged. Their wall time counts against
  nothing, because the budget is measured inside the worker. If more than 2 OOM kills occur, E2-R
  is suspended until E2-ext finishes, and that is recorded.
- **Measures, per unit and group, by stratum (v3 EVADABLE / E10 flip).**
  - Units: completed, timeout, MemoryError, worker died, other.
  - Groups: VERIFIED least, CHECKER_ERROR (with exit status, resource or not), INFEASIBLE,
    SOLVER_UNKNOWN, no outcome.
  - Least-repair sizes (states) of VERIFIED groups: min, quartiles, max.
  - E3, with `e2_tallies.py` categories: undecided is never counted as closed.
  - Hardened comparison, reported as "v3 hardening (built for scope (i)) vs scope-(ii) least"
    and never pooled with E2's H4/H5.
- **Analysis.**
  - The primary share is units with every group VERIFIED least among units attempted, with a
    95% Clopper–Pearson interval. The target population is the 476 units of this snapshot;
    sampling is without replacement, so CP is conservative.
  - Groups are clustered within units and units within rules. Rule-level counts (distinct
    rules attempted / with some VERIFIED unit) are given alongside, and no interval is given
    at group level.
  - Time-outs are inconclusive for the budget, never failures of the method and never
    successes.
  - No claim reaches beyond this population, budget and machine.
- **Relation to R-C-2 part (b).**
  - Part (b) is drawn from units whose scope-(i) least repair E2 VERIFIED. That conditions on
    E2's success, so it is not a uniform sample of EVADABLE units. It answers a different
    question: ρ_i ⊆ ρ_ii, group by group.
  - E2-R answers repairability under (ii). Units in both are run separately and never pooled.
    E2-R records are not used for P-ii-1, and part-(b) records are not in E2-R's
    denominators.
  - Part (b) runs after E2-ext finishes.
- **Expectation (qualitative, not a hypothesis test).** Scope-(ii) images are at least as large
  as scope (i), so the VERIFIED share is expected to be at most E2's on comparable units. Any
  CHECKER_ERROR is investigated as in WS-C5.
