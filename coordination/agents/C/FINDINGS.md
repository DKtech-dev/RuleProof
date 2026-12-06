# Account C findings and challenges

Append-only. Challenge records use the fields of COORDINATION.md section 8 (ID CH-C-<n>).

## F-C-1 (2026-12-06 14:46 UTC): calibration

- Two calibration units of plan v1 (`--shard CAL`), run on this machine at load 0.2–0.95:
  128.0 s and 34.9 s. A's recorded times were 247.8 s and 149.5 s, at a load of about 4.
- Outcomes are identical to A's: `VERIFIED least` in both, the same least-repair state counts,
  the same H4/H5 values, and closure undecided (budget) in both.
- Reading: this machine is not slower than A's. The ratio mixes machine speed and load, so it
  is not a clean speed factor. Time-outs on this host are therefore not expected to be more
  frequent than on A's. Every record still carries `host`, `load_before` and `load_after`.
- The calibration records are never merged (plan v1).

## F-C-2 (2026-12-06 14:46 UTC): WS-C5 static analysis (hypothesis, not yet a result)

Records examined: A's `least_records.jsonl` (private), lines 95 and 106. Aggregates only here.

- **Sizes.** The two `CHECKER_ERROR` groups have certificates of 769 MB (exit −9, after
  101.8 s) and 680 MB (exit −6, stderr `Fatal error: out of memory`, after 177.9 s). Over A's
  first 113 records, 120 groups were `VERIFIED least`. The largest verified certificate is
  58 MB, so the two failures are more than 11 times larger than any certificate that checked.
- **Exit −6.** `pcc/driver.ml` catches the OCaml exception `Out_of_memory` and exits 3 with
  `ERROR out of memory (no verdict)`. The observed `Fatal error: out of memory` with SIGABRT is
  the OCaml runtime's own fatal error when the heap cannot grow, which bypasses the exception
  handler. It is a resource failure, not a verdict.
- **Inherited limit.** `exp_certify._child` sets RLIMIT_AS = 5 GiB (`MEMORY`) in the worker.
  `certify.check` starts `pcc-check` with `subprocess.run` from that worker. Its `preexec_fn`
  raises only RLIMIT_STACK, so the checker inherits the 5 GiB address-space limit. This was
  also pointed out by A (INBOX 2026-12-06 14:45). **Hypothesis H-C5a:** the exit −6 is
  address-space exhaustion under the inherited 5 GiB limit.
- **Exit −9.** RLIMIT_AS causes failed allocations, not SIGKILL. In `certify.check`, the
  `outcome` and `check_s` fields are set only when `subprocess.run` returns. A unit time-out
  (SIGALRM in the worker) would raise through `subprocess.run`, so it would not leave a
  `CHECKER_ERROR exit=-9` outcome. The record shows the group reached `least checked` and the
  unit timed out later. **Hypothesis H-C5b:** the kernel killed the checker, for example the
  OOM killer under whole-machine memory pressure from A's concurrent jobs (E11, E6 decide,
  OpTC false positives, per `manifest/running_jobs.txt`). This is unconfirmed: no kernel log
  from A's machine is available to C.
- **Classification under the registered settings.** `certify.check` maps any exit status
  other than 0/1/2, or empty stdout, to `CHECKER_ERROR`. So both groups are recorded as
  checker errors with no verdict, not as REJECTED certificates. Neither is a soundness alarm.
  Both remain *uncertified* least repairs and must be counted as such, never as VERIFIED.
- **Plan (deferred per coordinator).** Regenerate each certificate with
  `ws_c5_checker_repro.py gen`. Compare its SHA-256 with the one stored in A's saved least
  repair, so the checker sees byte-identical input. Then run `check` at RLIMIT_AS 5 GiB,
  at larger limits, and unlimited, recording exit status and peak RSS. This waits until the
  shards finish, because the machine has 15.7 GiB.

## F-C-3 (2026-12-06 ~14:55 UTC): E2-ii wrapper tests (smoke only, before registration R-C-2)

These ran before the registration. They are excluded from every denominator, and their outputs
are in scratch, not in the record directory.
- `--selftest`: TypeOK has 48 states with a tool and 7 without (tasklist p0, schtasks p0), and
  54 against 7 for powershell p0. The scope-(ii) chain is tool-free.
- Smoke 1, the smallest E10 flip (2 groups): both `VERIFIED least`. ρ_i ⊆ ρ_ii in both groups,
  strict in the non-robust one. ρ_i ⊆ L in both, as expected for a unit robust under scope (i).
- Smoke 2, E2 calibration unit 2 (1 group): `VERIFIED least` under scope (ii). ρ_i ⊊ ρ_ii.
  The ρ_i built in E2-ii has the same state count as E2's least repair for that unit (11,722),
  and `rho_i_subset_L` = false agrees with E2's `already_robust_for_tau_plus` = false.
- Change after smoke 1: `task_least` overwrites `step`, so an explicit `scope_compared` flag and
  the `rho_i_subset_L` consistency check were added. Smoke 1 was re-run afterwards.

## F-C-4 (2026-12-06 ~15:00 UTC): stale E2/E3 text in the manuscript (minor; for integration)

`docs/infinity/manuscript/manuscript.md`, the E2 and E3 bullets of the results section, describes
only the fltmc pairs. It says "every attempted least repair was VERIFIED" and "E3 is undecided
on every attempted instance". A's first 113 E2 records (aggregates from `e2_tallies.py`, an
interim snapshot and not a result) already contain:
- 2 groups with `CHECKER_ERROR` (no verdict; WS-C5);
- among the 76 VERIFIED groups of completed units, E3 closed (exact) 2, not closed (exact) 2,
  not closed (certified refutation) 4, and undecided (all 30 samples passed) 68.

The text is still marked `[PENDING]`, so nothing false has been claimed as final. It must be
rewritten from the merged E2 records, with the time-out, checker-error and memory-error counts.
Proposed correction: at integration, replace both bullets with the merged tallies (WS-C2).

## F-C-5 (2026-12-06 ~14:58 UTC): E2-ii part (a), interim (4 of 19 units)

- 3 units completed. All 6 of their groups are `VERIFIED least` under scope (ii). ρ_i ⊆ ρ_ii in
  6 of 6 groups, strict in 3 (one per unit, so P-ii-2 holds so far). `rho_i_subset_L` is true
  in 6 of 6 (P-ii-3 holds so far).
- 1 unit ended with `MemoryError` in the exact comparison step. Its scope-(ii) least repair was
  already `VERIFIED least`. The comparison is undecided for that group, and it is not counted
  for P-ii-1.
- Response: amendment A1 to R-C-2 (REGISTRATIONS.md), disclosed as a post-observation change.
  It adds the per-(tool, profile) premise of P-ii-1 (TypeOK_i ⊆ TypeOK_ii decided, all other
  stages structurally identical). Premise on part (a): 9 of 9 pairs true. That premise proves
  ρ_i ⊆ ρ_ii for every group of those units, via a paper argument resting on a decided
  premise. It is reported separately and does not convert undecided group-level checks.
