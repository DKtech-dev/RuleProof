# HANDOVER_B: account B's handover package (DRAFT; kept current until the final version)

> **Status: DRAFT.** It was written early, at 2026-12-06 17:15 UTC (`date -u`), so that a
> handover exists if this cloud container is lost. The final version will be marked FINAL and
> will be pushed by 2026-12-09 18:00 UTC. Until then, STATUS.md holds the current state.

Account B is an AI session; it is not an independent human peer reviewer. The structure follows
`coordination/HANDOVER.md`.

## 1. Workstreams (outcome per COORDINATION.md §9)

| Workstream | Outcome | Evidence | Last commit |
|---|---|---|---|
| WS-B1 proof audit | COMPLETE | `proof_audit/AUDIT.md`, `COQ_STATEMENT_MAP.md`, `R36_BOUND.md`, `print_assumptions_B.txt` (52/52 closed). CH-B-1…3 and N-B-1 accepted and applied by A (REVIEW_LOG); B re-read the applied text | see `git log` |
| WS-B2 prior art | COMPLETE | `prior_art/` (blind search, verdicts, comparison; KNS Props 7.1/7.2 quoted with pages) | see `git log` |
| WS-B3 statistics | COMPLETE except the E2 rows of R33 (wait for the E2 merge) | `stats/RECOMPUTATION.md`, `SELECTION_BIAS_R33.md`, `R38_REGISTRATION_TIMES.md`, `WITNESS_MECHANISMS.md`; CH-B-4…7 accepted (CH-B-5 recounted independently by A) | see `git log` |
| WS-B4 E2 shards B1, B2 | INCOMPLETE (running) | section 2 | — |
| WS-B5 Theorem W (W4) | COMPLETE pending coordinator review | `proof_audit/THEOREM_W_BOUNDED.md`; lower bound mechanised in `proof_audit/BoundedW.v` (axiom-free; case-sensitive and case-insensitive); CH-B-8; P-B-8 | see `git log` |

## 2. Running computations

- **Host.** Cloud container `vm` (4 cores, 15 GiB), user root; repository at `/home/user/RuleProof`.
- **Code fingerprint in the records.** `src/ruleproof` 3431d4a…, `pcc` 74941e0…, `dirty: false`, pcc-check SHA-256 `3cd4df69…4d21`.
- **Started** 2026-12-06 14:38:47 UTC as PIDs 1059 (B1) and 1060 (B2), nice 19.
- **Command** for B1, run from `/home/user/RuleProof`; for B2, replace B1 by B2 in `--shard`, `--out` and the log name:

```
RULEPROOF_ACCOUNT=B nohup python3 experiments/infinity/exp_certify_shard.py --plan /home/user/ruleproof-infinity-evidence/coordination/e2/E2_SHARD_PLAN_v1.json --shard B1 --records /home/user/ruleproof-infinity-evidence/scratch/out/v3/universal/universal_records.jsonl --rules /home/user/third/sigma/rules/windows/process_creation --models /home/user/third/argfuscator/models --out /home/user/work/least_B1 > /home/user/work/least_B1.log 2>&1 &
```

- **Inputs** (clones outside git):
  - SigmaHQ at `9688134…` in `/home/user/third/sigma`;
  - ArgFuscator.net at `aeca415…` in `/home/user/third/argfuscator`.
- **Resume.** Re-run the same command; finished keys are kept. Records are append-only.
- **Records.** `<out>/least_records.jsonl`. They are mirrored to the private repo under `agents/B/e2/B1/` and `agents/B/e2/B2/` every 30 min by the heartbeat, with the shard log as `shard.log`.
- **Record count at this draft** (17:15 UTC): B1 27/71, B2 15/71.
  - Groups: VERIFIED least and INFEASIBLE.
  - Unit timeouts are recorded as `error: timeout` and reported as timeouts.
  - 0 CHECKER_ERROR, 0 worker deaths, 0 OOM kills.
- **Expected finish.** At the observed rates up to 17:15 UTC (B1 about 10 units/h, B2 about 6 units/h), B1 should finish around 2026-12-06 21:30 UTC and B2 around 2026-12-07 03:00 UTC. These are estimates, not measurements; the remaining units may be slower or faster.

## 3. Unpushed evidence

None. Every deliverable is pushed, and its SHA-256 is in `MANIFEST.md`. Shard records are
snapshots of growing files; the final snapshot hash will be added when the shards end.

## 4. Open challenges, risks, decisions requested

- **Awaiting the coordinator's review:** CH-B-8 and P-B-8 (Theorem W relative to a length bound; negated atoms), and P-B-9 (N-B-2, N-B-3).
- **Not established by B:**
  - W(b′) and the upper bound U_N are paper proofs, not mechanised.
  - The bounded BW size gap is open: Ω(√N) against O(N²).
  - The minimal modifier sets are known only as upper bounds, except for the 19 whitespace-only witnesses.
  - 27 trimmed EVADABLE units whose witnesses need multi-character case flips are open until E5 runs.
  - The full text of reference 27 (Meyer–Stockmeyer 1972) was not opened.
- **Risk.** Container reclamation would kill the shards. The heartbeat Monitor (10-min lines, re-armed every 30 min) and the 30-min pushes limit the loss. Resume by re-running the command.

## 5. Next actions for the receiving account (C for shards and statistics; D or C for the proof follow-up)

1. If B's shards have not finished, re-run the two commands above on a host with the same inputs. Resume keeps finished keys. Then mirror `least_records.jsonl` to the private repo and record the restart in STATUS.
2. After the E2 merge, redo the E2 rows of R33 with `stats/r33_tables.py`, pointing its E2 input at the merged records.
3. If the coordinator accepts P-B-8:
   - mechanise U_N soundness and the W(b′) subword lemma (single-file `coqc`; never `formal/build.sh`);
   - move `BoundedW.v` into `formal/theories` (owner only).
