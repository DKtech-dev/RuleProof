# Account C deliverable manifest

| Path (repo:branch:path) | SHA-256 | Produced by (command, commit) | Date (UTC) | Workstream |
|---|---|---|---|---|
| private:claude/intelligent-carson-nck5dg:agents/C/e2/least_CAL/least_records.jsonl | b85bcfc621f49e1c3ad619519ad1f3b1af4e569ac7e1bc48cf6af5b03963ccfa | `exp_certify_shard.py --shard CAL` (plan v1), commit ca9d24a | 2026-12-06 | WS-C1 (calibration, never merged) |
| public:claude/intelligent-carson-nck5dg:experiments/infinity/ws_c5_checker_repro.py | bad8b5a851d51b7e1b159bb02b01aee7aa6ae4a15fd68dd0aa3b4b8f5664241c | written by C, commit 10803db | 2026-12-06 | WS-C5 |
| (local build) pcc/pcc-check | 3cd4df69e1d4d4a217d208ce4432528260aaf656c9f99c81cace528904064d21 | `make -C pcc`, OCaml 4.14.1, FROZEN_START sources | 2026-12-06 | all (checker binary used by C) |
| public:claude/intelligent-carson-nck5dg:coordination/agents/C/REGISTRATIONS.md (R-C-1..3, as committed in 6e939dc) | c735f8322ceac541f274c08280c640e1f891d0fbce236909c7980d6498a706bc | written by C | 2026-12-06 | WS-C2, WS-C3, WS-C4 |
| public:claude/intelligent-carson-nck5dg:experiments/infinity/exp_certify_least_scope2.py | 167bc70766131f9ecb890a47483c1398be2d05407ced82f0fc61da5192063b08 | written by C, commit 6e939dc | 2026-12-06 | WS-C3 |
| public:claude/intelligent-carson-nck5dg:experiments/infinity/exp_certify_ext.py | 86548a03d7646c25ca61458141b42c5306d8cb1b19c7a32cb84581aac203bb10 | written by C | 2026-12-06 | WS-C2 |
| private:claude/intelligent-carson-nck5dg:agents/C/e2ii/units_a.jsonl | 313fae9ffedf2828ef23044d819eeafbd0562431222a2ea3e29b93b8eda38e52 | from E10 records per R-C-2 | 2026-12-06 | WS-C3 |
| public:claude/intelligent-carson-nck5dg:experiments/infinity/e2_tallies.py | 861d9c599eb0f66c822bf3c98ca8914e159c237dee8630f25787a85490a045aa | written by C | 2026-12-06 | WS-C2 |
| public:claude/intelligent-carson-nck5dg:experiments/infinity/exp_certify_e2r.py | f0193c22ee416f54ba103e38daf110c6ca39e73d5b50fae7368f2f0ddfb5b182 | written by C, commit a7a0d89 | 2026-12-06 | WS-C3 (R-C-4) |
| private:claude/intelligent-carson-nck5dg:agents/C/e2r/population_v1.jsonl | 019fee82ba937ab104c027c91c7c700f0cd503561b84a609e8a46cbed44f59f6 | from v3 records and the E10 flip list per R-C-4 | 2026-12-06 | WS-C3 (R-C-4) |
| public:claude/intelligent-carson-nck5dg:coordination/agents/C/REGISTRATIONS.md | 51200936020706dfc7ffa4c82675090015c53965a90c5fca30fcc2634873d6b8 | as of commit a7a0d89 (R-C-4, R-C-3 note) | 2026-12-06 | all |
