# Dependencies and critical path

Coordinator-owned. An arrow means "needs". All times are UTC.

## Dependency graph

```
E2 positions 0-174 (A, running) ─┐
E2 shards B1,B2 (B) ─────────────┼─> E2 merge (C + coordinator) ─┬─> E2-ext: time-outs re-run (C, one machine)
E2 shards C1,C2 (C) ─────────────┘                               ├─> E3 / H4 / H5 tallies (C)
                                                                  ├─> ρ false positives: E6-A1 --least (C)
                                                                  └─> least repair -> Sigma conversion results (A, WS-A2)
E10 + E1-ii (done) ──> E2-ii registration ──> E2-ii run (C)
E11 (A, running) ──> R42 repair side ──> SigmaHQ package (needs author approval A)
E6-A1 (A, running) + E6 decide (A, running) ──> baselines table (A, then C)
D: clean-room model (WS-D1) ──> blinded decisions (WS-D2) ──> hash lock ──> unblinding ──> comparison and binding (WS-D3)
B: proof audit, stats, prior art (WS-B1-B3) ──> challenge records ──> corrections (coordinator) ──> manuscript
all results ──> traceability matrix ──> manuscript numbers ──> D final review + reproduction (WS-D4) ──> publication gates (C)
```

## Critical path

E2 completion (shards) → merge → E2-ext and ρ false positives → manuscript numbers → D
reproduction and review → final gates on 2026-12-12.

- **Slack.** About one day, if B and C start their shards by 2026-12-07 00:00 UTC. Without
  them, A alone would reach about position 400 of 457 by its handover. The rest would fall to C.
- **Second path.** D's model, then the blinded decisions, then unblinding. Planned unblinding:
  2026-12-10 12:00 UTC, or earlier when D declares its results final.

## Fixed sequencing rules

1. The blinded key is released to D only after D's results commit is pushed and its SHA-256 is
   recorded in D's STATUS.md.
2. Certificates for binding are released to D only after unblinding.
3. The E2 merge uses only shard records whose plan SHA-256 and code fingerprint match
   (`merge_e2_shards.py`).
4. Manuscript numbers come only from merged and gated results.
5. The SigmaHQ package, Windows validation, external review, F1 disclosure and any submission
   wait for the author's decisions (`HUMAN_VALIDATION_REQUIRED.md`).
