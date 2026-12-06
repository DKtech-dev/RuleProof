# Workstreams (owner, write paths, deliverables, acceptance)

Coordinator-owned. One owner per workstream. "Write paths" are the only paths outside
`coordination/agents/<ID>/` that the owner may change on its branch.

## Account A (until 2026-12-10; coordinator until 2026-12-09 12:00 UTC)

| ID | Workstream | Write paths | Deliverables | Acceptance |
|---|---|---|---|---|
| WS-A1 | Running jobs: E11, E6-A1 (OpTC false positives), E6 decide, E2 positions 0–174 | `experiments/infinity/` (new wrappers only), `docs/infinity/*` | Records in the private repository; results recorded in EXPERIMENT_REGISTRY with denominators | Every unit accounted for (done, time-out, error); results committed before handover |
| WS-A2 | Repair deployability: least repair → Sigma (portable regex) and E7 | `experiments/infinity/lstar_regex.py`, `experiments/infinity/exp_deploy*.py` | Converter, its tests, E7 results | Converter output equals the least repair's language on registered tests (independent engines); E7 agreement report |
| WS-A3 | Manuscript integration v1 and traceability matrix v1 | `docs/infinity/manuscript/*`, `coordination/TRACEABILITY.md` | Draft with every number traced to a file | No number without a source row; `[PENDING]` items listed |
| WS-A4 | Coordination and handover | `coordination/*` | HANDOVER.md, DASHBOARD.md, a merged integration branch | C confirms the handover in its STATUS.md |

## Account B (until 2026-12-10; due 2026-12-09 18:00 UTC)

| ID | Workstream | Write paths | Deliverables | Acceptance |
|---|---|---|---|---|
| WS-B1 | Proof audit: Theorem W, T21–T23, Proposition 4, least repair, NoLeast, Proposition A; Coq statement correspondence; R36 integer-bound argument | `coordination/agents/B/proof_audit/` | Per-result audit (statement, hypotheses, each step checked or a gap), a Coq statement map (paper statement vs `.v` statement, `Print Assumptions`), counterexample search scripts on toy alphabets with their outputs | Every listed result has a verdict: verified, gap (with repair or counterexample), or not checkable; no step marked verified without the check |
| WS-B2 | Originality and prior-art challenge (blind first) | `coordination/agents/B/prior_art/` | Own search log (queries, dates, sources), a claim-by-claim novelty verdict, then a comparison with ORIGINALITY_AUDIT_SUMMARY | Every novelty claim in the manuscript gets supported / weakened / refuted with sources that exist (checked) |
| WS-B3 | Statistics review and R33 selection bias | `coordination/agents/B/stats/` | Review of every rate, interval and denominator; included-vs-excluded comparison (size, atoms, tools, modifiers) for each stage; R38 table of registration commit times vs result commit times | Re-computed numbers match or a discrepancy is filed as a challenge |
| WS-B4 | E2 shards B1 and B2 (background) | private repo branch: `agents/B/e2/` | `least_records.jsonl` and `saved/` per shard, calibration records | All 71 + 71 units have a record, or a checkpoint plus a handover note |

## Account C (until 2026-12-13; coordinator from the handover)

| ID | Workstream | Write paths | Deliverables | Acceptance |
|---|---|---|---|---|
| WS-C1 | E2 shards C1 and C2 | private repo branch: `agents/C/e2/` | As WS-B4 | All 70 + 70 units recorded |
| WS-C2 | E2 merge (with the coordinator), E2-ext (time-outs re-run with a larger registered budget, on one machine), E3 tallies, H4/H5 analysis | `experiments/infinity/` (new wrappers only), `coordination/agents/C/` | Merged E2 records, a merge report, E2-ext records, an analysis | Merge report without problems; every time-out either re-decided or reported as a time-out at both budgets |
| WS-C3 | E2-ii (least repairs under scope (ii)) on a registered subset | as WS-C2 | Wrapper (least mode, scope ii), registration, records | Registered before running; each unit recorded |
| WS-C4 | ρ false positives (E6-A1 with `--least`, after the E2 merge; A runs it instead if the merge is done before 2026-12-08 18:00 UTC, since the OpTC data is on A's machine) and E5 (case-semantics sensitivity) | as WS-C2 | Records and results | Registered analysis followed; deviations reported |
| WS-C5 | E2 checker-error investigation (A's records on lines 95 and 106: groups with `CHECKER_ERROR`, exit −9 and exit −6 out of memory) | `coordination/agents/C/` | Root cause with a reproduction | Cause established, or the outcome kept as an unexplained checker error |
| WS-C6 | Final integration from the handover: registries, manuscript numbers, artifact, final gates | everything the coordinator owns | Publication gate report (SCIENTIFIC_GATES.md) | Every gate PASS, or FAIL stated |

## Account D (until 2026-12-13; clean room until unblinding)

| ID | Workstream | Write paths | Deliverables | Acceptance |
|---|---|---|---|---|
| WS-D1 | Clean-room model of ArgFuscator's generator from the upstream source at the pinned commit; differential test against the upstream generator on harmless commands only | private repo `DKtech-dev/ruleproof-cleanroom-d` (code and all unit-level data); public: `coordination/agents/D/` (aggregates only) | Model code, a specification derived from the source with citations to upstream lines, differential test results | Disagreements with upstream are listed with causes; no reliance on RuleProof code |
| WS-D2 | Blinded decisions on `coordination/blinded/D_units_v1.jsonl` | as WS-D1 | `D_results_v1.jsonl` (in the D private repo) (per unit and domain: EVADABLE with a witness checked by D's model, NO_EVASION_FOUND with the search budget, or ROBUST only with a proof), its SHA-256 committed before unblinding | Results hash-locked in a pushed commit before the key is released |
| WS-D3 | After unblinding: comparison with the key; stage binding of released certificates | as WS-D1 | Contradiction list with adjudication evidence; binding results | Every contradiction investigated (challenge records) |
| WS-D4 | Independent reproduction from the public artifact and a final adversarial review of the manuscript | `coordination/agents/D/` | Reproduction log, review with severity-ranked findings | Each headline number either reproduced or the failure reported |
