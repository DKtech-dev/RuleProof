# Account C status

Written only by account C, on its own branch (A: the integration branch). Fields:
COORDINATION.md section 4. Times are from `date -u`.

URGENT: none

| Field | Value |
|---|---|
| Account | C (AI session; not an independent human peer reviewer) |
| Workstreams | WS-C1 (E2 shards C1, C2), WS-C2 (E2 merge, E2-ext, E3, H4/H5), WS-C3 (E2-ii), WS-C4 (ρ FP if it falls to C, E5), WS-C5 (E2 checker errors), WS-C6 (from handover) |
| Branch | `claude/intelligent-carson-nck5dg` in both repositories (public `DKtech-dev/ruleproof`, private `DKtech-dev/ruleproof-infinity-evidence`) |
| Start commit | FROZEN_START `ca9d24a1ca50dee82f6d99c1df7158eb24a02155` |
| Current commit | see `git log` of this branch (shards launched at `10803db`; that commit only adds the new file `experiments/infinity/ws_c5_checker_repro.py`, outside the E2 fingerprint paths) |
| Current task and progress | **WS-C1 running**: C1 1 of 70, C2 0 of 70 recorded (started 2026-12-06 14:46:22 UTC). **WS-C3 E2-ii part (a) running** (registered R-C-2 at commit 6e939dc, 14:51:42 UTC; run started 14:51:56 UTC): 3 of 19 recorded. E2-ext (R-C-1) and E5 (R-C-3) registered, wrappers committed, not started (they wait for the shards). WS-C5: static analysis done (F-C-2), reproduction deferred until the shards finish. A memory guard logs MemAvailable and load every 60 s and pauses only C's extra jobs (never the shards) below 3 GiB; it has not fired |
| Deliverables done | Calibration records (private `agents/C/e2/least_CAL/`); `REGISTRATIONS.md` (R-C-1 E2-ext, R-C-2 E2-ii, R-C-3 E5); wrappers `experiments/infinity/exp_certify_least_scope2.py` (E2-ii), `exp_certify_ext.py` (E2-ext), `ws_c5_checker_repro.py` (WS-C5); analysis script `e2_tallies.py`; E2-ii part (a) unit list (private `agents/C/e2ii/units_a.jsonl`, SHA-256 313fae9f…8e52) |
| Failures and errors | none so far. `make -C pcc`: the `-O3` build failed (no flambda) and the Makefile fell back to plain `ocamlopt`, as designed. The resulting `pcc-check` SHA-256 `3cd4df69…4d21` equals the `pccbuild/pcc-check` hash in the private `manifest/SHA256SUMS.txt`; A's `pcc/pcc-check` there is `7ebe3bce…`. The fingerprint stores the hash, so `merge_e2_shards.py` will show whether this differs from other shards (see Risks) |
| Findings | see FINDINGS.md (F-C-1 calibration, F-C-2 WS-C5 static analysis) |
| Risks | (1) `pcc-check` binary hash may differ between hosts (OCaml compiler version/flags); the extracted source is identical (git tree hash in the fingerprint). Whether the merge treats the binary hash as blocking is for the coordinator. (2) Memory: each shard worker is capped at 5 GiB RLIMIT_AS and its `pcc-check` child inherits a separate 5 GiB, so the worst case of two shards is about 20 GiB on a 15.7 GiB machine; no other heavy job runs beside them. A kernel OOM kill would show as `CHECKER_ERROR exit=-9` or `worker died`, and would be reported |
| Dependencies waited on | E2 merge needs B1, B2 and A's part; ρ FP needs the merge (and OpTC data on A's machine) |
| Decisions requested | none yet |
| Integration readiness | not ready |
| Compute measured | `nproc` 4; `free -g`: 15 total, 13 free, 15 available, no swap; `df -h /`: 252G size, 59G available (account allowance); CPU Intel(R) Xeon(R) Processor @ 2.30GHz; Python 3.13.18; OCaml 4.14.1; `z3-solver` 5.5.0.0 (pip); load before shards 0.1 |
| Calibration (`--shard CAL`) | Calibration unit 1: **128.0 s** (A 247.8 s); calibration unit 2: **34.9 s** (A 149.5 s). Same outcomes as A: VERIFIED least, identical least-repair sizes, identical H4/H5 values, closure undecided (null) in both. Load during calibration: 0.2–0.95 (A's reference: about 4 on 4 cores), so the comparison mixes machine speed and load; this machine is not slower than A's. Concurrently with the calibration ran only file reads, git, the OCaml/pip installs (finished before it started) and small JSON scans of A's records; **the WS-C5 reproduction did not run** |
| Expiry | 2026-12-13 (wrap-up by 2026-12-12 18:00 UTC) |
| Next actions | Checkpoint every 2 h (private records copied by `checkpoint_private.sh`); when C1/C2 finish: WS-C5 reproduction, then E2-ext (2 processes) and E5 (1 process); E2-ii part (b) as E2 VERIFIED units become known; merge when B1, B2 and A are complete |
| Last updated | 2026-12-06 14:54:13 UTC |
