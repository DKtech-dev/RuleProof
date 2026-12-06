# Schedules (UTC)

Assumptions:
- B, C and D are activated by the author. The realistic schedule assumes activation by
  2026-12-06 20:00.
- An E2 unit takes at most 900 s plus overhead. The remaining units average 700–900 s each.
- Each shard account runs two shard processes in parallel, if its measured RAM allows. Each
  worker is capped at 5 GiB.

## Optimistic (all accounts active by 2026-12-06 18:00; no failures)

| When | Milestone |
|---|---|
| 12-06 18:00–20:00 | B, C, D set up, measure compute, run calibration; shards start; A's E2 stop armed |
| 12-07 ~03:00 | A reaches position 175; A's E2 stops; A's core goes to WS-A2 |
| 12-07 08:00 | E11, E6-A1, E6 decide complete; recorded |
| 12-07 14:00 | Shards B1/B2/C1/C2 complete (about 18 h each); E2 merged |
| 12-07 18:00 | E2-ii registered and started (C); E2-ext started (C); ρ false positives started (C) |
| 12-08 12:00 | B delivers proof audit, statistics and prior-art drafts; D's model differential-tested |
| 12-08 18:00 | D's blinded results hash-locked; unblinding |
| 12-09 12:00 | A → C coordination handover; manuscript v1 with traceability |
| 12-09 18:00 | B final handover |
| 12-10 18:00 | E2-ext, E2-ii, ρ false positives, E5 complete |
| 12-11 12:00 | Manuscript v2 numbers final; D's reproduction and final review start |
| 12-12 12:00 | Publication gate report |

## Realistic (activation by 12-06 20:00 to 12-07 02:00; some time-outs and re-runs)

| When | Milestone |
|---|---|
| 12-07 02:00 | All shards running; A's stop armed |
| 12-07 ~03:00–05:00 | A's E2 stops at position 175 |
| 12-08 00:00 | Shards complete; E2 merged |
| 12-08 06:00 | E2-ext, E2-ii and ρ false positives running (C) |
| 12-09 06:00 | B's audits delivered; challenges logged |
| 12-09 12:00 | A → C handover (package ready from 12-09 06:00) |
| 12-09 18:00 | D unblinding (results locked); B handover |
| 12-11 06:00 | Remaining C computations complete or checkpointed with their outcome reported |
| 12-11 18:00 | Manuscript numbers frozen |
| 12-12 12:00 | D's reproduction and review done; gate report |
| 12-12 18:00 | Final consolidation; C and D wrap up before expiry |

## Contingency

| Event | Response |
|---|---|
| B or C not activated by 12-07 06:00 | Plan v2: A keeps E2 running (stop not armed); the missing account's shard units go to the active accounts in plan order; E2 completion moves by about one day |
| A shard machine slower than 2× A (calibration) | Run one process instead of two; plan amendment moves its last units to C |
| An account expires with units unfinished | Its records are pushed (resume keeps finished keys); plan amendment reassigns the remaining keys to C |
| D not activated or the private D repository is not created | WS-D2 is cancelled and reported as not done (the independent model-side reconstruction stays an open limitation, L21); WS-D4 moves to C, stated as not independent |
| E2 cannot finish by 12-11 06:00 | Report E2 on the units recorded, with the not-run count and the bias of `--order small` (larger units missing). No result is extrapolated |
| Soundness alarm (a certified or ROBUST unit refuted) | Stop the claims that depend on it; challenge record; root-cause before any manuscript number is frozen |
| A cannot hand over (session ends early) | C takes over at 12-09 18:00 from the repository state; the private repository has 15-min backups |
