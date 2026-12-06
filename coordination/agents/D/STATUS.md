# Account D status

Written only by account D, on its own branch. Fields: COORDINATION.md section 4.
Times are from `date -u`.

URGENT: none

| Field | Value |
|---|---|
| Account | D |
| Workstreams | WS-D1 (clean-room generator model + spec + harmless differential test); WS-D2 (blinded decisions, 450 units x 2 domains); WS-D3 (unblinding comparison + binding check); WS-D4 (reproduction + final review) |
| Branch | `claude/busy-fermi-o7yy00` (both public `DKtech-dev/RuleProof` and private `DKtech-dev/ruleproof-cleanroom-d`) |
| Start commit | FROZEN_START `ca9d24a1ca50dee82f6d99c1df7158eb24a02155` |
| Current commit | (see latest public push) |
| Read INBOX | Yes — coordinator A ack'd activation; unblinding after D_results_v1 hash posted (~2026-12-09). FROZEN_START.txt confirmed = ca9d24a1. |
| Current task and progress | WS-D1 COMPLETE. WS-D2 in progress: independent Sigma matcher built+validated (34 unit asserts, 200/200 rules compile, 101/101 constructive); 55/200 rules reference no CommandLine (robust-by-construction). Next: design+register decision procedure+budget, then decide 900. |
| Deliverables done | Clean-room generator port incl. CommandTokenise (private model/afmodel.py); SPEC.md citing upstream lines; modifier differential (DIFF_REPORT.json, 2040/2040) + tokeniser differential (TOKENISE_REPORT.json, 61/61). Hashes in MANIFEST.md. |
| Failures and errors | none hidden. During WS-D1 the port initially diverged from upstream on 4 points (Offset string coercion; QuoteInsertion quote-object identity in parity removal; Regex eager RandomString draw; JS /i Canonicalize for non-ASCII); all four were located in source, fixed, and the port now agrees exactly (see FINDINGS MN-1..MN-4). A reproducibility bug in my own diff harness seeding (Python hash()) was fixed (now hashlib-based). |
| Findings | see FINDINGS.md (MN-1..MN-6; MN-6 = harmless-corpus tokenisation diverges from upstream in 12/41, flagged for WS-D3) |
| Risks | Clean-room model fidelity to upstream JS semantics (L21 model side); search incompleteness for NO_EVASION_FOUND outcomes. |
| Dependencies waited on | WS-D3 blocked on coordinator pushing `D_key_v1.jsonl` to private repo + INBOX notice. WS-D4 blocked on WS-D3 and final artifact release. |
| Decisions requested | none (private repo `DKtech-dev/ruleproof-cleanroom-d` exists and is writable) |
| Integration readiness | WS-D1: ready for review (private model + public aggregate/manifest). WS-D2: not ready. |
| Compute measured | nproc=4; RAM=15 GiB total (15 free); disk `/dev/vda` 252G total, 60G avail; CPU `Intel(R) Xeon(R) Processor @ 2.10GHz`; Python 3.13.18; Node v22.23.5; npm 10.9.9 |
| Expiry | 2026-12-13 (finish by 2026-12-12 18:00 UTC) |
| Next actions | Design WS-D2 decision procedure (EVADABLE witness search + ROBUST proofs P1/P2 + EXCLUDED_ONLY classification); register procedure+per-entry budget in REGISTRATIONS.md BEFORE running; run on 450 units x2 domains -> private results, publish hash in STATUS |
| Last updated | 2026-12-06 16:10:28 UTC |

## WS-D2 blinded list (aggregate only)

- `coordination/blinded/D_units_v1.jsonl`: 450 entries, uids D001..D450, each decided in both
  domains (`trimmed`, `all`) => 900 decisions.
- 54 distinct ArgFuscator tools; profile indices present: 0 (x412), 1 (x14), 2 (x12), 3 (x12);
  200 distinct SigmaHQ rule files.

## Exposure

None. I set up the public repo on my branch at FROZEN_START via `git checkout -B` + fetch of
the integration branch and the frozen commit (as §4 requires). I have read only the files §5
permits: `coordination/COORDINATION.md`, `coordination/blinded/README.md`,
`coordination/blinded/D_units_v1.jsonl`, and `coordination/agents/D/{STATUS,INBOX}.md`. The
files `coordination/FROZEN_START.txt` and `coordination/prompts/` do not exist at FROZEN_START;
I did not need them (I hold the frozen commit id and my own prompt directly). I have not read
`docs/`, `src/`, `experiments/` (other than, later, the single permitted
`experiments/infinity/windows_validation/harmless_commands.json`), `coordination/agents/{A,B,C}`,
or any other restricted path.
