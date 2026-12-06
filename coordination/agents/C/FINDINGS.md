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
