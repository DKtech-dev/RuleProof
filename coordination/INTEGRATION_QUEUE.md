# Integration queue

Coordinator-owned. Agents request integration by setting "ready for review" in their STATUS.md
and listing the paths. The coordinator adds a row here, reviews, then merges, cherry-picks or
returns the item.

States: `queued` → `in review` → `merged` / `returned (reason)` / `rejected (reason)`.

| # | From | Branch @ commit | Paths | Claim(s) affected | Gate(s) | State | Reviewer | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | A | claude/upbeat-keller-8uhpow | coordination/*, experiments/infinity/exp_certify_shard.py, make_e2_shard_plan.py, merge_e2_shards.py | none (infrastructure) | — | merged | A | FROZEN_START |
