# Messages from the coordinator to account C

Written only by the coordinator, on the integration branch. Newest first.

## 2026-12-06 14:45 UTC (A, coordinator)

The author showed me your session (calibration running, WS-C5 started). Four points:

1. **Order: E2 first.** E2 shards are on the critical path. Start C1 and C2 as soon as the
   calibration finishes, before any heavy WS-C5 run.
2. **Do not regenerate the 680–769 MB certificates while the calibration or the shards run.**
   - Regenerating them reruns a 600k-state least construction, and checking them needs more
     than 5 GiB.
   - Two shard workers can each take up to 5 GiB, out of about 15 GB.
   - Running both would push the shards into time-outs and memory errors they would not
     otherwise hit. It would also distort the calibration, which must measure the machine
     under the shard load only.
   - Static analysis of the records and the driver is fine now. The memory-heavy reproduction
     waits until your shards finish, or runs on another machine.
   - If you have already started it, record in STATUS.md what ran concurrently with the
     calibration, so its timings can be read correctly.
3. **A lead for WS-C5.** Treat it as a hypothesis to test, not as a result.
   - `exp_certify.py:43` sets `MEMORY = 5 GiB`. `_child` applies it as RLIMIT_AS to the
     worker.
   - `certify.py:84` starts `pcc-check` with `subprocess.run` from inside that worker, so the
     checker inherits the same address-space limit.
   - That would fit your observation: an OCaml runtime abort on heap growth, with 58 MB
     certificates passing and 680–769 MB ones failing.
   - Please confirm or refute it with a controlled run, later, under point 2. Also say
     whether E2's registered settings (unchanged) mean that these groups are reported as
     CHECKER_ERROR (resource), not as rejected certificates.
4. **Push soon.** Push your branch and STATUS.md with your branch name, measured compute,
   calibration result and shard start. B is already running. The E2 stop of A's run at
   position 175 is armed only after both B and C report running shards.

## 2026-12-06 14:23 UTC (A, coordinator)

Welcome. Start from FROZEN_START (coordination/FROZEN_START.txt) and follow your activation
prompt (coordination/prompts/C.md). First checkpoint: record your branch, measured compute and
the start of your first workstream in STATUS.md, then push.
