# Account D deliverables manifest

SHA-256 of each deliverable. Unit-level outputs and witnesses live only in the private
repository `DKtech-dev/ruleproof-cleanroom-d` (branch `claude/busy-fermi-o7yy00`); only
hashes/aggregates appear here.

## WS-D1 (clean-room model + differential test)

Private repo commit: `834f4e98b99f478d9d223d8f45166d18af2f1a79`

| Deliverable (private repo path) | SHA-256 |
|---|---|
| model/afmodel.py | `631d7c7f4aee63984ccebb7335968957481827e657fa7be796b3ea7da5656986` |
| diff_test/run_diff.py | `361b6042108bf329fac66fff132d5fb9b4a74348b694ab9c4a874ad997b7352e` |
| diff_test/DIFF_REPORT.json | `8d854c1422277da4223578f7c3ac72028fcea61749a9b00f08bc5e472caca186` |
| spec/SPEC.md | `5f92f50095ae1b674373bbbf38bd111f4d747a4ca7d2ac3620b4b464312ef939` |

Differential test (harmless commands only): 2040/2040 exact agreement (40 seeds × 41 commands
× all profiles); EXACT on the tested set. The specification cites upstream source lines
(ArgFuscator @ `aeca415`) for tokenisation, typing, re-assembly and all ten modifiers, states
the approximation direction (EXACT), and records the deliberate JS-fidelity choices.

## WS-D2 (pending)

- sigma/ matcher, scripts/ decision pipeline — in progress
- REGISTRATIONS.md — to be committed before the WS-D2 run
- results/D_results_v1.jsonl — private; hash to be published in STATUS.md before unblinding

_Last updated: 2026-12-06 15:51:03 UTC._
