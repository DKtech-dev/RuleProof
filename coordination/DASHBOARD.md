# Consolidated dashboard

Coordinator-owned; updated at each coordinator checkpoint. **Account D must not read this file
before unblinding** (it summarises results). Counts are aggregates only (no unit-level verdicts in
the public repository). "Interim" means a running job; interim numbers are not results.

Last updated: 2026-12-06 17:15 UTC (A).

## Accounts

| ID | State | Branch | Last seen commit | Workstreams | Expires |
|---|---|---|---|---|---|
| A | active (coordinator) | claude/upbeat-keller-8uhpow | see git log | WS-A1–A4 | 2026-12-10 |
| B | active | claude/dreamy-davinci-4iojxi | 4ed427f | WS-B4 shards B1, B2 running since 14:38:47 UTC; WS-B2 complete; WS-B1 audit written (3 challenges, all fixed) | 2026-12-10 |
| C | active | claude/intelligent-carson-nck5dg | 27ffe3b | WS-C1 shards running; E2-ext (R-C-1), E2-ii (R-C-2, part (a) running, amendment A1 disclosed) and E5 (R-C-3) registered; WS-C5 static analysis | 2026-12-13 |
| D | active since 15:01 UTC | claude/busy-fermi-o7yy00 (+ private DKtech-dev/ruleproof-cleanroom-d) | c5bf52e | WS-D1 complete (2040/2040 modifier and 61/61 tokeniser exact differential); MN-6 logged; exposure: none reported | 2026-12-13 |

## Running computations

| Job | Owner / host | Progress (15:42 UTC) | Notes |
|---|---|---|---|
| E2 least repairs, positions 0–174 | A | 119/175 records of A's range | Stops at position 175 only once the B and C shards run (coordination/e2/README.md) |
| E2 shards B1, B2, C1, C2 | B, C | B1, B2 running since 14:38:47 UTC; C1, C2 since 14:46:22 UTC; A's stop at position 175 armed at 2026-12-06 15:02 UTC | 71/71/70/70 units |
| E11 hardening P3 under scope (ii) | A | complete 389/389 | Interim: no unit with P3 true under scope (i) has lost it under scope (ii); YAML identical in all 207 comparable records |
| E6-A1 OpTC false positives | A | 434 log lines | |
| E12 T25 conformance (real generator as oracle) | GitHub-hosted ubuntu runners (20 jobs) | run 1 (superseded by amendment A1) and run 2 (primary) queued | Smoke: misses in two narrow classes under the UI order, plus order sensitivity (L30) |
| E9 Windows validation | GitHub-hosted windows-latest | runs 1 and 2 complete (identical counts) | 94.5% strict equivalence; ≤ 99.3% counting echo-only differences; ≥ 18 behavioural failures; ligature prediction confirmed |
| E6 baselines decide | A | 1,031/1,418 records (17:00 UTC) | |
| E7-A1 ρ → regex | A | complete 122/122 | 0 of 117 non-trivial repairs convert within caps (115 too large, 2 errors; 5 universal) |
| E5 case-semantics sensitivity | A (queued) | starts when A's E2 stops at position 175 | C yielded R-C-3 to A |

## Completed results (registered, in EXPERIMENT_REGISTRY.md)

E0 (v3; L29 stratified: 25 non-trivial ROBUST of 581 units with a CommandLine atom), E7-A1, E1, E1c (257/257), E1-ii, E8 (278/278 and 238/238 BOUND), E10 (7.4% trimmed /
7.9% all flips under scope (ii)), E10-X (0 contradictions), audit A1 (511/511 reproduce),
ablations (reconciled denominators).

## Open challenges

CH-B-1–3, CH-B-4 (blocker), CH-B-6 and CH-B-7 (major): fixed in the text (L29 added). CH-B-5: open (recount pending).
AIR-1 (AI expert review 1, not human review): reject-and-resubmit as the draft stood; work items assigned to A, B and C (REVIEW_LOG).

## Decisions waiting for the author

Decided 2026-12-06 (DECISIONS.md D1–D5). F1: the private draft now recommends not sending (the Windows evidence shows a generator artefact); the author decides. Any submission stays the author's. See docs/infinity/HUMAN_VALIDATION_REQUIRED.md.

## Measured compute

| ID | CPU | Cores | RAM | Free disk | Calibration (sc / cmstp units, A's recorded 247.8 s / 149.5 s) |
|---|---|---|---|---|---|
| A | Intel Xeon @ 2.30 GHz | 4 | 15 GB | 51 GB | reference (recorded under a load of about 4) |
| B | Intel Xeon | 4 | 15 GB | 58 GB | 124.5 s / 33.1 s, same outcomes as A, under a lighter load than A's |
| C | Intel Xeon @ 2.30 GHz | 4 | 15 GB | 59 GB | 128.0 s / 34.9 s, same outcomes and sizes as A, at a load of 0.2–0.95 (machine speed and load are confounded) |
| D | Intel Xeon @ 2.10 GHz | 4 | 15 GB | 60 GB | not applicable |
