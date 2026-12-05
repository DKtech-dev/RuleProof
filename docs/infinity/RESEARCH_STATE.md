# Research state (RULEPROOF INFINITY): resumption checkpoint

Last updated: 2026-12-05, session `session_01BF5JDziyvt54SEPs4Jsmy5`.
Branch: `claude/upbeat-keller-8uhpow`. Base of the INFINITY work: `d2d2036` (OMEGA head).

## Done (committed and pushed)

| Item | Where |
|---|---|
| Coq certificate checker: image, inclusion, chain, robust, repair, least, evadable, repair lattice; axiom-free | `formal/theories/Pcc.v`, `AuditPcc.v` |
| Extraction and `pcc-check` driver | `formal/theories/PccExtract.v`, `pcc/` |
| Certificate producer (class partition, exact images, antichain invariants) | `src/ruleproof/pcert.py` |
| Theorem W, axiom-free: case-sensitive, one-shot and case-insensitive (caseless characters) | `formal/theories/NoLeast.v` |
| Build log | `formal/build-infinity.log` |
| Tests: toy claims, tampering, multi-flip regression, class/character differential, ε-closed invariants | `tests/test_pcert.py` (10 tests) |
| Experiment drivers | `experiments/infinity/{certify,exp_certify,summarize}.py` |
| State documents | `docs/infinity/*.md` |
| Internal adversarial review R1, all findings dispositioned | `ADVERSARIAL_REVIEW.md` |
| R2-1: soft end-of-line defect in the OMEGA SNFA bridge, fixed, regression test; submitted engine unaffected | `src/ruleproof/sfa.py`, `tests/test_sfa_soft_eol.py` |
| Validated portable regex translation; backend check (E4, G17) | `src/ruleproof/portable_regex.py`, `experiments/infinity/backend_check.py`, `tests/test_portable_regex.py` |
| Provisional gate assessment | `FINAL_SCIENTIFIC_ASSESSMENT.md` |

## Running (background, this container only; it does not survive the session)

- **OMEGA pipeline.** `run_all.sh` in the scratchpad. Stage `universal-all` had about 100 of
  768 pairs done at 07:45 UTC, at about 2 pairs per minute with 3 jobs.
- **E1.** `exp_certify.py --mode robust` on the records available when it started. It is
  resumable; re-run it as more records arrive.

- **R2-1 re-run** of the three `$` pairs: `out/eolfix/<rule>/` in the scratchpad.
- **E4** full backend check over the 258 hardened rules of the complete OMEGA record set
  (`out/univ_all`): `out/backend_full/` in the scratchpad.

## Next steps, in order

1. When E1 finishes: `summarize.py`. Commit `experiments/infinity/data/certify_summary.json`.
   Investigate any NOT_CERTIFIED or UNSOUND? result.
2. E2 (`--mode least --timeout 1800 --closure`) on a bounded sample of EVADABLE pairs.
   Report the denominators.
3. When the OMEGA pipeline finishes: copy the summaries into `experiments/robustness/data`,
   run `report_tables.py` and `crosscheck_sensitivity.py`, fill §4 of
   `docs/robustness-hardening.md`, and write the OMEGA assessment v2.
4. Manuscript draft (`docs/infinity/manuscript/`).
5. `FINAL_SCIENTIFIC_ASSESSMENT.md` with gates G01–G35.

## Known open problems

- Least-repair certificates can be very large. For the addinutil profile the certificate is
  53 MB with about 126k automaton states. With the default 8 MB stack the extracted checker
  overflows (now reported as exit 3, with no verdict). With an unlimited stack it ran for more
  than 10 minutes without finishing; that run was stopped. Options:
  - minimise H before certifying (H ⊆ union and union ⊆ H through real antichain invariants);
  - make the extracted list functions tail-recursive (by changing the Coq definitions);
  - certify least repairs per conjunct.
- No binding checker (L21). Proposition A is a paper proof (L11).

## Provenance warning (author action required)

See `HUMAN_VALIDATION_REQUIRED.md` item 1 and `AI_ASSISTANCE_DISCLOSURE.md`.
