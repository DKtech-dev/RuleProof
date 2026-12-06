# Consolidated dashboard

Coordinator-owned; updated at each coordinator checkpoint. **Account D must not read this file
before unblinding** (it summarises results). Counts are aggregates only (no unit-level verdicts in
the public repository). "Interim" means a running job; interim numbers are not results.

Last updated: 2026-12-06 14:15 UTC (A).

## Accounts

| ID | State | Branch | Last seen commit | Workstreams | Expires |
|---|---|---|---|---|---|
| A | active (coordinator) | claude/upbeat-keller-8uhpow | see git log | WS-A1–A4 | 2026-12-10 |
| B | active since about 14:20 UTC | claude/dreamy-davinci-4iojxi | 633c45f | WS-B1–B4 (calibration started 14:35; blind prior-art log committed) | 2026-12-10 |
| C | active | claude/intelligent-carson-nck5dg | 82ec6fd | WS-C1 shards C1, C2 running since 14:46:22 UTC; WS-C5 static analysis | 2026-12-13 |
| D | not yet activated | — | — | WS-D1–D4 | 2026-12-13 |

## Running computations

| Job | Owner / host | Progress (14:15 UTC) | Notes |
|---|---|---|---|
| E2 least repairs, positions 0–174 | A | 110/457 recorded (44 completed, 66 time-outs at 900 s) | Stops at position 175 only once the B and C shards run (coordination/e2/README.md) |
| E2 shards B1, B2, C1, C2 | B, C | C1, C2 started 14:46 UTC; B1, B2 waiting for B's calibration | 71/71/70/70 units |
| E11 hardening P3 under scope (ii) | A | 214/389, interim | Interim: no unit with P3 true under scope (i) has lost it under scope (ii); YAML identical in all 207 comparable records |
| E6-A1 OpTC false positives | A | 356/768 | |
| E6 baselines decide | A | 1018/1418 | |

## Completed results (registered, in EXPERIMENT_REGISTRY.md)

E0 (v3), E1, E1c (257/257), E1-ii, E8 (278/278 and 238/238 BOUND), E10 (7.4% trimmed /
7.9% all flips under scope (ii)), E10-X (0 contradictions), audit A1 (511/511 reproduce),
ablations (reconciled denominators).

## Open challenges

None logged yet (REVIEW_LOG.md).

## Decisions waiting for the author

Windows validation venue (approval B), external expert (approval C), SigmaHQ package (approval A),
F1 disclosure, and any submission. See docs/infinity/HUMAN_VALIDATION_REQUIRED.md.

## Measured compute

| ID | CPU | Cores | RAM | Free disk | Calibration (sc / cmstp units, A's recorded 247.8 s / 149.5 s) |
|---|---|---|---|---|---|
| A | Intel Xeon @ 2.30 GHz | 4 | 15 GB | 51 GB | reference (recorded under a load of about 4) |
| B | Intel Xeon | 4 | 15 GB | 58 GB | running |
| C | Intel Xeon @ 2.30 GHz | 4 | 15 GB | 59 GB | 128.0 s / 34.9 s, same outcomes and sizes as A, at a load of 0.2–0.95 (machine speed and load are confounded) |
| D | — | — | — | — | not applicable |
