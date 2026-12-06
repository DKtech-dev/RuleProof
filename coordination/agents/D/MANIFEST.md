# Account D deliverables manifest

SHA-256 of each deliverable. Unit-level outputs and witnesses live only in the private
repository `DKtech-dev/ruleproof-cleanroom-d` (branch `claude/busy-fermi-o7yy00`); only
hashes/aggregates appear here.

## WS-D1 (clean-room model + differential test)

Private repo commit: `6ffef72ccfd175c96d8fd2881da7728996832432`

| Deliverable (private repo path) | SHA-256 |
|---|---|
| model/afmodel.py | `830da983b8f0bb9e166947e23d8f9428d4b70d299fb0c4fdd10dc7c84d605f63` |
| diff_test/run_diff.py | `361b6042108bf329fac66fff132d5fb9b4a74348b694ab9c4a874ad997b7352e` |
| diff_test/DIFF_REPORT.json | `8d854c1422277da4223578f7c3ac72028fcea61749a9b00f08bc5e472caca186` |
| diff_test/tokenise_diff.py | `3fe793e659732911ec9f010f15a5baef8a672db90388c0f6b497e6d65232b78d` |
| diff_test/TOKENISE_REPORT.json | `0cad65ece8ac6834317322a5321ec99973f5513b89968349cb8bcf8c1239e4fb` |
| spec/SPEC.md | `068cd0f2bb49cf22a80580233716a193e005afc2c5d9d53a224a0de760bf097f` |

Differential test (harmless commands only): **modifiers** 2040/2040 exact (40 seeds × 41
commands × all profiles); **tokeniser** (`CommandTokenise`) 61/61 exact on (text, type,
hasValue) over 41 corpus + 20 synthetic harmless strings; EXACT on the tested set. The
specification cites upstream source lines (ArgFuscator @ `aeca415`) for tokenisation, typing,
re-assembly and all ten modifiers, states the approximation direction (EXACT), and records the
deliberate JS-fidelity choices. Note MN-6 (FINDINGS): the public harmless corpus's own token
classification diverges from upstream in 12/41 commands (hasValue case-sensitivity; one
value-char split; path/value class) — flagged for WS-D3; detail held privately.

## WS-D2 (pending)

- sigma/ matcher, scripts/ decision pipeline — in progress
- REGISTRATIONS.md — to be committed before the WS-D2 run
- results/D_results_v1.jsonl — private; hash to be published in STATUS.md before unblinding

_Last updated: 2026-12-06 16:00:10 UTC._
