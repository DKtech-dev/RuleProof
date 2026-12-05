# Research state (RULEPROOF INFINITY): resumption checkpoint

Last updated: 2026-12-05 (about 11:30 UTC), session `session_01BF5JDziyvt54SEPs4Jsmy5`.

- **Branch:** `claude/upbeat-keller-8uhpow`.
- **Base of the INFINITY work:** `d2d2036`, the OMEGA head.
- **Original commits:** reachable through the provenance merge `7bba916`; see `PROVENANCE.md`.

## Done (committed and pushed)

| Item | Where |
|---|---|
| Coq certificate checker (image, inclusion, chain, robust, repair, least, evadable, repair lattice), axiom-free; extraction and `pcc-check` | `formal/theories/Pcc.v`, `AuditPcc.v`, `PccExtract.v`, `pcc/` |
| Proposition A (class abstraction), axiom-free | `formal/theories/ClassAbs.v` |
| Theorem W: case-sensitive, one-shot and case-insensitive with letters | `NoLeast.v`, `NoLeastLetters.v` |
| Certificate producer with runtime checks `check_wf` and `check_csft` | `src/ruleproof/pcert.py` |
| A second, brute-force implementation of the wf conditions: 45/45 agree, and 45/45 mutants are rejected by both | `experiments/infinity/scripts/wf_bruteforce.py`, `data/wf_bruteforce.json` |
| Portable regex translator with whitelist (R3-1) and POSIX-bracket escaping (R4-1) | `src/ruleproof/portable_regex.py` |
| Independent oracles: greenery equivalence; engine fuzz with 0 disagreements in 1.3M strings | `experiments/infinity/independent_equiv.py`, `fuzz_translator_engines.py`, `data/fuzz_translator_engines.json` |
| E1 on the pre-fix v2 records | `data/certify_summary.json` |
| E6 (G23 baselines) registered; driver written and smoke-tested | `EXPERIMENT_REGISTRY.md` E6, `experiments/infinity/{baselines,exp_baselines}.py` |
| E5 driver: one-to-one case model, with the tables patched in memory | `experiments/infinity/exp_case_sensitivity.py` |
| Provenance, disclosure readiness, AI-assistance record, result provenance | `PROVENANCE.md`, `DISCLOSURE_READINESS.md`, `AI_ASSISTANCE_DISCLOSURE.md`, `RESULT_PROVENANCE.md` |
| Internal reviews R1–R3 (sub-agents) and R4 (engine fuzz); all findings dispositioned | `ADVERSARIAL_REVIEW.md` |

## Running (background, this container only; nothing survives the session)

The scratch directory is `/tmp/claude-0/s/366504135271/scratchpad`.

| Job | Output (under the scratch directory) | Notes |
|---|---|---|
| **E0 / v3: the OMEGA pipeline with the R2-1 and R2-3 fixes** (`run_all_v3.sh`) | `out/v3` | 223 of 768 pairs at 11:30. This is the critical path: every v3-dependent experiment waits for it. Other jobs had their autogroup lowered to nice 19 so that v3 gets the CPU. |
| E1 on v3 | `out/cert_v3` | Loop over completed v3 pairs. Pass-1 records lack `csft_checked`; re-certify them. |
| E2/E3 least repairs | `out/least_e2` | Runs on the v2 partial records; these have no `csft_checked`. To be re-run on v3. |
| E4 re-run with R4-1 | `out/backend_r4` | |
| Greenery equivalence, full | `out/indep_full` | |

## Next steps, in order

1. When v3 finishes, run, from the v3 records:
   - the crosscheck, recall, exact, six and regular ablations, `crosscheck_sensitivity` and
     `report_tables`;
   - the R2-3 impact comparison (`scripts/compare_v2_v3.py` → `data/r23_impact.json`).
2. E1 on all v3 ROBUST pairs with `csft_checked`; `summarize.py`.
3. E2/E3 on v3 EVADABLE pairs, smallest first.
4. E5: `exp_case_sensitivity.py`.
5. E6: decide mode, then empirical mode.
   - Normaliser rules (B2 and B3) are slow to decide: the frozen `sfa._flip_image` handles
     large Unicode classes slowly.
   - A smoke pair timed out at 120 s; a profiling run was stopped after about 10 minutes of
     CPU without a verdict.
   - Use `--timeout 600` and report TIMEOUTs, or decide B2/B3 only on the pairs where B1/H are
     decided.
6. Fill §4 of `docs/robustness-hardening.md` and §8 of the manuscript; update the gates
   (`FINAL_SCIENTIFIC_ASSESSMENT.md`).
7. Internal review round R5 on the completed results and the manuscript.

## Known open problems

- Least-repair certificates can be very large. For the addinutil profile the certificate is
  53 MB with about 126k states; the extracted checker needs an unlimited stack.
- No binding checker (L21).
- The wf and alpha checks are Python for PCC 1 certificates, which covers every corpus result
  so far. For PCC 2 certificates the Coq-extracted checker decides them (`CharStage.v`,
  2026-12-05; tests in `tests/test_pcc2.py`; one real chain verified). E1c (registered) will
  re-certify the E1 pairs in PCC 2.
- The public benign sample has little statistical power (L27).
- Finding F1 is under the author's decision 3: no external disclosure. Its specifics were in
  the public branch history before they were redacted (`DISCLOSURE_READINESS.md`).
