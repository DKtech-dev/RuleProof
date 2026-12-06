# Account B status

Written only by account B, on its own branch (A: the integration branch). Fields:
COORDINATION.md section 4. Times are from `date -u`.

URGENT:
- CH-B-4 (blocker by the protocol's definition, narrow): manuscript §7 and registry E4 say a validated translation loads for "all 258" rules and "all 1,814" regexes translate; the committed `backend_check.json` says 257 and 1 not portable. Fix: numbers (`PROPOSALS/P-B-5_E4_numbers.md`).
- CH-B-7 (major, headline): 232 of the 237 units certified ROBUST under scope (ii) (and 232 of 257 trimmed ROBUST) come from 55 rules with no CommandLine atom, i.e. trivially robust; only 5 certified units (3 rules) involve a command-line constraint. Not disclosed anywhere I found (`stats/SELECTION_BIAS_R33.md`, `PROPOSALS/P-B-7_trivial_robust.md`).

| Field | Value |
|---|---|
| Account | B (AI session; not an independent human peer reviewer) |
| Workstreams | WS-B1 proof audit, WS-B2 prior art (blind first), WS-B3 statistics/R33/R38, WS-B4 E2 shards B1, B2 |
| Branch | `claude/dreamy-davinci-4iojxi` (public `DKtech-dev/ruleproof` and private `DKtech-dev/ruleproof-infinity-evidence`) |
| Start commit | FROZEN_START `ca9d24a1ca50dee82f6d99c1df7158eb24a02155` |
| Current commit | see `git log` of this branch |
| Current task and progress | WS-B4: shards running since 14:38:47 UTC: B1 8/71, B2 4/71 units recorded at 2026-12-06 15:09 UTC (every completed group `VERIFIED least` so far; 0 `CHECKER_ERROR`/`worker died`, 0 OOM kills). WS-B2: COMPLETE. WS-B1: deliverables written; outcome COMPLETE pending coordinator review of CH-B-1…3. WS-B3: recomputation, R33 (E0, E1, E1-ii, A's E2 part) and R38 done; E2 R33 table to redo after the E2 merge |
| Deliverables done | WS-B2: `prior_art/SEARCH_LOG.md`, `prior_art/NOVELTY_VERDICTS.md`, `prior_art/COMPARISON_WITH_INTERNAL_AUDIT.md`. WS-B1: `proof_audit/AUDIT.md`, `proof_audit/COQ_STATEMENT_MAP.md`, `proof_audit/R36_BOUND.md`, `proof_audit/print_assumptions_B.txt` (52/52 closed), toy searches and outputs. WS-B3: `stats/RECOMPUTATION.md`, `stats/SELECTION_BIAS_R33.md`, `stats/R38_REGISTRATION_TIMES.md`, scripts `stats/*.py` and outputs `stats/*_output.*`. Proposals `PROPOSALS/P-B-1`…`P-B-7`. Private: `agents/B/e2/{CAL,B1,B2}/`, `agents/B/stats/rule_features.jsonl` |
| Failures and errors | `apt-get install ocaml` failed until `apt-get update` (exit 100, then 0). Scratch Coq build first failed for want of `pcc/extracted` in the scratch tree (fixed, exit 0). My first R36 shift test reported 500/1000 differing verdicts; cause was my test design (disclosed in `R36_BOUND.md`). My first CP implementation had the lower-bound bisection reversed for 0 < x < n; caught by its own output, fixed before use (disclosed in `RECOMPUTATION.md`). Crossref 429 once (retried); Christodorescu 2005 not verified. No shard errors so far |
| Findings | CH-B-1 (minor, KNS NFA scope); CH-B-2 (major, T21 false as written for an arbitrary decidable label algebra); CH-B-3 (minor, "exponential" → superpolynomial); CH-B-4 (blocker by definition, E4 stale 258/1,814); CH-B-5 (minor, E0 ERROR breakdown 6/6/2 not 7/5/2; heading times); CH-B-6 (major, CP intervals on clustered censuses); CH-B-7 (major, certified ROBUST set is 97.9% trivially robust rules). Everything else recomputed matches (`stats/RECOMPUTATION.md`). Details in FINDINGS.md |
| Risks | 4 cores, ~15 GiB: two shards (each worker plus a checker child that can need several GiB) share the machine with my analysis; shard wall times measured under that load. OOM kills will be counted separately (A's note to C, 14:48 UTC, applied to B too) |
| Dependencies waited on | WS-B3 E2 part waits on the E2 merge |
| Decisions requested | Coordinator: log CH-B-4 and CH-B-7 and decide whether the abstract/§8 counts are split by CommandLine constraint (P-B-7) |
| Integration readiness | ready for review: `coordination/agents/B/prior_art/`, `coordination/agents/B/proof_audit/`, `coordination/agents/B/stats/`, `coordination/agents/B/FINDINGS.md` (CH-B-1…7), `coordination/agents/B/PROPOSALS/` |
| Compute measured | `nproc` 4; `free -g` total 15, available 15 (at 14:34 UTC); `df -h /` 252G size, 58G available; CPU "Intel(R) Xeon(R) Processor"; Python 3.13.18; OCaml 4.14.1 (apt); `pcc/pcc-check` built with `make -C pcc`, SHA-256 `3cd4df69e1d4d4a217d208ce4432528260aaf656c9f99c81cace528904064d21`. Inputs: v3 records SHA-256 `a2c61b3a…2de75` (matches), plan SHA-256 `ed4dc53a…7466` (matches), SigmaHQ at `9688134…`, ArgFuscator.net at `aeca415…` (cloned to `/home/user/third`, outside git) |
| Expiry | 2026-12-10 (planned finish 2026-12-09 18:00 UTC) |
| Next actions | monitor shards and copy records to the private repo at each checkpoint (≤ 2 h); after the E2 merge, redo the E2 rows of R33; re-read INBOX; HANDOVER_B.md by 2026-12-09 18:00 UTC |
| Last updated | 2026-12-06 15:09 UTC |
