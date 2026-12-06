# E2 sharding (least repairs), plan v1

E2 is registered in `docs/infinity/EXPERIMENT_REGISTRY.md` with these settings:
`exp_certify.py --mode least --domain trimmed --order small --timeout 900 --closure --save-least`.

- **Size.** 457 units. A's run started 2026-12-05 18:46 UTC and averaged about 630 s per unit
  over its first 110. Its remaining units are larger, so finishing on one machine would take
  about 80 h. That is past A's handover.
- **Approach.** The remaining units are split between accounts by a frozen plan. Budgets and
  options stay unchanged.

## Plan v1

| Item | Value |
|---|---|
| Plan file | `coordination/e2/E2_SHARD_PLAN_v1.json` in the **private** repository. It lists the units, and every unit is EVADABLE under scope (i), so it is not public (R39) |
| Plan SHA-256 | `ed4dc53abe97fca5a023c4e1504a1f9e18a30eaba60f9e0e60d7796e7add7466` |
| v3 records SHA-256 (`scratch/out/v3/universal/universal_records.jsonl`) | `a2c61b3adb4fe0089001402e4f17b199a4edac349fa22bd6eed12b9f91de2a75` |
| Unit order | E2's own (`exp_certify.plan`, trimmed, stable sort on `--order small`). The generator checked that A's 110 recorded units are exactly positions 0–109 |
| A | positions 0–174 (175 units, 110 done when the plan was made) |
| B1, B2, C1, C2 | positions 175–456, round robin in plan order: 71, 71, 70, 70 units |
| Calibration | 2 units A has finished (positions 5 and 16). They are re-run with `--shard CAL` only to measure the machine and are never merged |
| Code fingerprint | git hashes of `src/ruleproof`, `pcc`, `formal/theories`, `experiments/robustness` and the three E2 modules. Identical at A's run commit `9073340` and at FROZEN_START (checked) |

## A's stop rule (the one planned interruption)

- **Watcher.** A watcher stops A's process at the first unit boundary at or after position 175,
  but only if the coordinator has armed it. The coordinator arms it after both B and C report a
  running shard. The stop then happens just after a record is written, so no finished work is
  lost.
- **If the watcher is not armed.** A continues, and the plan is amended (v2) so that no unit is
  run twice.

## Running a shard

```
RULEPROOF_ACCOUNT=B nohup python3 experiments/infinity/exp_certify_shard.py \
  --plan <private>/coordination/e2/E2_SHARD_PLAN_v1.json --shard B1 \
  --records <private>/scratch/out/v3/universal/universal_records.jsonl \
  --rules <sigma>/rules/windows/process_creation --models <argfuscator>/models \
  --out <work>/least_B1 > <work>/least_B1.log 2>&1 &
```

- **What the wrapper does.** It adds the registered settings itself. It refuses any other mode,
  budget, order or domain, and refuses `--limit`, `--chars` and uncommitted fingerprinted code.
- **Resuming.** A shard resumes by re-running the same command, which skips keys already written.
- **Merging.** `experiments/infinity/merge_e2_shards.py` checks ownership, duplicates, the plan
  hash and the code fingerprint. It keeps A's out-of-range records apart and lists unrun units.
