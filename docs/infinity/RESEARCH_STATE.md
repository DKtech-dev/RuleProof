# Research state (RULEPROOF INFINITY): resumption checkpoint

Last updated: 2026-12-05 (about 12:50 UTC), session `session_01BF5JDziyvt54SEPs4Jsmy5`.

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
| Internal reviews R1–R3 (sub-agents) and R4 (engine fuzz, R4-1; oracle universe defect R4-2); all findings dispositioned. R5 (sub-agent, PCC 2) running | `ADVERSARIAL_REVIEW.md` |
| PCC 2: character-level stages in certificates; the conditions of Proposition A are decided by the Coq-extracted checker (T19a, axiom-free); tests; one real chain verified | `formal/theories/CharStage.v`, `pcc/driver.ml`, `pcert.Certificate2`, `tests/test_pcc2.py` |
| E1c (PCC 2 re-certification), E6-A1 (OpTC benign false positives): registered before any result; drivers written | `EXPERIMENT_REGISTRY.md`; `exp_certify.py --chars`; `exp_optc_fp.py` |
| Benign-telemetry assessment: OpTC selected, BOTSv3 rejected (unlabelled) | `BENIGN_DATASETS.md` |
| Private evidence backup: every 15 min to the private repository `DKtech-dev/ruleproof-infinity-evidence`; raw public archives excluded; files over 95 MB split | that repository's `README.md`, `RESUME.md` |

## Running (background, this container only; nothing survives the session)

The scratch directory is `/tmp/claude-0/s/366504135271/scratchpad`.

| Job | Output (under the scratch directory) | Notes |
|---|---|---|
| **E0 / v3: the OMEGA pipeline with the R2-1 and R2-3 fixes** (`run_all_v3.sh`) | `out/v3` | 386 of 768 pairs at 12:05. If interrupted, resume with `run_all_v3_resume.sh` (uses `resume_universal.py`; completed pairs are kept). This is the critical path: every v3-dependent experiment waits for it. Other jobs had their autogroup lowered to nice 19 so that v3 gets the CPU. |
| E1 on v3 | `out/cert_v3` | Loop over completed v3 pairs. Pass-1 records lack `csft_checked`; re-certify them. |
| E2/E3 least repairs | `out/least_e2` | Runs on the v2 partial records; these have no `csft_checked`. To be re-run on v3. |
| E4 re-run with R4-1 | `out/backend_r4` | |
| Greenery equivalence, full | `out/indep_full` | First-version universe (R4-2): re-decide its DIFFERENT items with `--recheck` when it ends |
| OpTC benign day 2019-09-16 (E6-A1 input) | `data_ext/optc/2019-09-16` | Resumable range download, MD5-checked. The first attempt was cut at 4.5 GB and produced no output (`2019-09-16.attempt1.log`) |
| Private backup loop | `backup_loop.log` | Every 15 min |

## Next steps, in order

1. When v3 finishes, run, from the v3 records:
   - the crosscheck, recall, exact, six and regular ablations, `crosscheck_sensitivity` and
     `report_tables`;
   - the R2-3 impact comparison (`scripts/compare_v2_v3.py` → `data/r23_impact.json`).
2. E1 on all v3 ROBUST pairs with `csft_checked`; `summarize.py`. Then E1c (`--chars`) on the
   E1-v3 CERTIFIED pairs.
3. E2/E3 on v3 EVADABLE pairs, smallest first.
4. E5: `exp_case_sensitivity.py`.
5. E6: decide mode, then empirical mode, then E6-A1 (`exp_optc_fp.py` on the MD5-verified OpTC
   days; more benign days if compute allows).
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

## Checkpoint 2026-12-05 12:35 UTC

- The author asked for sole authorship and the strongest paper for a top-tier venue.
  - Byline: the author only.
  - The AI-assistance statement (§10) is kept for the author to adapt to the venue's policy (see
    TOP_TIER_PLAN.md §1).
  - Commits carry the author's identity only.
- **Citations:** CITATION_CHECK.md covers 44 works: 32 OK, 10 with a detail to fix, 2 to make
  more specific (Pin–Weil, Place–Zeitoun), none not found. This is a bibliographic check only.
- **R5 internal review of PCC 2:** no critical finding. Fixed:
  - R5-1: output 0 is reserved for N;
  - R5-3 and R5-5: MALFORMED on dangling indices and on repeated flip keys;
  - R5-6: `_c` claims need PCC 2, and an empty file gets a MALFORMED line;
  - R5-2 and R5-4: trust statements restated.

  The checker binary was replaced at 12:25:45 UTC. PCC 1 verdicts are unchanged.
- **OpTC:** 2019-09-16 is streaming (5.7 GB at 12:16). Days 17–22 are queued (`data_ext/optc/queue.sh`).
- **v3 (E0):** 396/768 pairs.
- **Next:** v3 → E1, E1c, E2, E3, E5, E6, E6-A1 → write the 13-page version (TOP_TIER_PLAN.md §7).

## Checkpoint 2026-12-05 ~13:45 UTC (session paused by the author; non-AI jobs keep running)

- **Author's decisions recorded** (TOP_TIER_PLAN §0c):
  - C&S is the primary venue, with the work built to TDSC standard;
  - COSE-D-26-07858 is protected and not withdrawn;
  - A is a conditional yes; B and C are yes.
  Register v2 adds R26–R41.
- **Registered before any run:** E7 (deployability, SQLite back-end), E8 (independent binding)
  and E9 (Windows validation).
- **E8:** `export_certs.py` regenerates certificates. The determinism check passed for the
  first groups: the SHA-256 equals the recorded one.
- **E7:** `exp_deploy.py` is written. Smoke test on 15 records: 10 B0 and 7 H detectors all
  agree with the matcher on the 451 AMIDES attack events. A larger smoke test (40 records,
  evasions, OpTC day 16) is running.
- **Internal sub-agents** (citation claims, originality, Windows package, clean-room binder)
  were stopped at the author's request to save usage, before writing any file. They must be
  restarted.
- **Running without interaction:**
  - v3 E0 (540/768);
  - the E1 loop;
  - the old v2 E2 processes;
  - greenery indep_full;
  - the OpTC queue (day 17, then 18–22);
  - the backup loop;
  - the new `queue_after_v3.sh`, which starts E2 on v3 with `--save-least` when v3 ends, then
    E1c (`--chars`) when the E1 loop ends, then the full PCC 2 export for E8.

## Interruption 2026-12-05 (container reclaimed while the session was idle)

- **What happened.** The cloud container was reclaimed between about 14:07 and 14:22 UTC,
  while no turn was active. Every background process stopped. The files survived.
- **Last state before it.** v3 E0 at 560/768 pairs; E1 at 206 records, all CERTIFIED; OpTC
  day 2019-09-17 at 125 clients (35.9 GB of the stream); the old v2 E2 processes; greenery
  indep_full at 523 records.
- **Resumed at 16:2x UTC.**
  - v3 resumes pair by pair (`resume_universal.py`). Pairs that were in flight are recomputed.
    Wall-clock timeouts are unchanged.
  - The E1 loop, the backup loop and `queue_after_v3.sh` were restarted.
  - OpTC day 17 restarts from byte 0, because the stream keeps no partial state. The first log
    was kept as `2019-09-17.attempt1_container_reclaimed.log`.
- **Not restarted, to keep the CPU for the critical path.**
  - The v2 E2 processes, which ran on v2 partial records superseded by v3. Their partial
    records are kept.
  - greenery indep_full, which has no resume and would restart from 0. It reruns after v3.
- **Lesson.** Background jobs survive only while the session stays active. A 10-minute
  heartbeat monitor now keeps it active while jobs run. The independent binder (E8) and the
  Windows package (E9) sub-agents were restarted.

**Redistribution incident (2026-12-05 16:45 UTC).**
- Commit f188907 pushed `windows_validation/gen_variants/argfuscator_bundle.js`. It is a local
  compilation of ArgFuscator's TypeScript source (GPL-3.0), made by the Windows-package
  sub-agent. That breaks the rule against redistributing ArgFuscator in this repository. It also
  lacked the GPL licence notice.
- It was removed in the next commit and is now ignored by git. `build_bundle.sh` rebuilds it from
  a local ArgFuscator checkout.
- Published history was not rewritten (standing rule), so the file remains in f188907.
- The generated `variants.jsonl` contains only outputs on harmless commands. It is not
  ArgFuscator code.

## v3 E0 universal decision complete (2026-12-05 18:44 UTC)

- **All 768 SigmaHQ process-creation rule–tool pairs decided** on the trimmed domain,
  per pair over all of the tool's profiles.
- **Per pair** (Clopper–Pearson 95% intervals to be added in report_tables):

  | Verdict | Pairs | Share |
  |---|---|---|
  | EVADABLE (some profile) | 439 | 57.2% |
  | ROBUST (every profile) | 245 | 31.9% |
  | UNDETERMINED | 44 | |
  | TIMEOUT | 27 | |
  | TIMEOUT and UNDETERMINED | 1 | |
  | ERROR | 12 | |

  The last four rows total 84 pairs (10.9%).
- **Per profile:** 457 EVADABLE, 257 ROBUST, 54 UNDETERMINED, 31 TIMEOUT, 14 ERROR.
- **Reruns and machine.** About 4 pairs were in flight when the container was reclaimed and
  were rerun. Same machine type throughout; timeouts are unchanged.
- **Next.** The pipeline continues (crosscheck, recall, exact, ablations). `queue_after_v3.sh`
  starts E2 on v3 with `--save-least`.
- **Status of these numbers.** Aggregates only, preliminary until the crosscheck and
  compare_v2_v3 (r23_impact) are done.

## MAJOR FINDING R6-1 (2026-12-05 22:24 UTC, commit 512cec6): first-token restriction in τ⁺

- **What the v3 cross-check found.** 1,987 contradictions of ROBUST verdicts, all confirmed by
  the independent replay, in 4 (rule, tool) units, 3 of them on the trimmed domain (certified
  by E1).
- **Root cause.** τ⁺ (`type_ok`) admits only command lines whose first token is the tool's
  basename. The generator obfuscates any command line. The restriction was undocumented.
- **Consequence.** A ROBUST verdict or E1 certificate means "robust when the binary is invoked
  by its own name". For rules that target renamed binaries (e.g. renamed schtasks), the verdict
  is vacuous.
- **Response.** Limitation L28. E10 re-decides every ROBUST unit with the first token
  unrestricted; the smoke test flipped 2 of 4. Headline numbers will be reported under both
  scopes. Register row R42.
- **E10 result (complete, 511 units).** Under scope (ii), an arbitrary first token:
  - trimmed: 237 STILL_ROBUST, 19 FLIPPED_EVADABLE, 1 UNDETERMINED (7.4%, CP [4.5, 11.3]);
  - all: 233 STILL_ROBUST, 20 FLIPPED_EVADABLE, 1 UNDETERMINED (7.9%, CP [4.9, 11.9]);
  - the flips come from 4 of 62 rules;
  - renamed-schtasks hits the memory limit and is UNDETERMINED;
  - all 4 contradiction units are now non-ROBUST.

  Scope (ii) becomes primary. Next: re-certify under scope (ii) with a tool-free model,
  written in experiments/infinity (OMEGA code stays frozen).

- **E1-ii launched (22:41 UTC).** Scope (ii) certification of the 257 trimmed units in out/e1ii. Queued after it (queue_e1ii.sh): export, then the binder, then PCC 2 (e1ii_chars). Cross-check under scope (ii) to follow once the cores free up.
- **E1-ii complete (~04:05 UTC).** Scope (ii): 237 CERTIFIED (= every E10 STILL_ROBUST unit), 18 EVADABLE_CONFIRMED, 2 timeouts; full agreement with E10. Export, binder and PCC 2 (scope ii) now running from queue_e1ii.sh.
- **07:59 UTC.** OpTC: all seven days extracted, each MD5 ok. E6-A1 started on the v3 records with all seven days (B0, B1, B2, B3, H and B4 at both operating points), output in out/e6a1_v3. Detector R (rho) is added in a second run when E2 on v3 completes. Audit A1 and the E10-X fresh-seed cross-check are running or queued.
- **10:01 UTC.** E1-ii PCC 2 complete. E6 decide mode started on v3: 1,418 baseline rules (B1, B2, B3; those identical to B0 are not re-decided), 240 s per unit, scope (i) like E0. Output in out/e6_decide_v3. The effect of scope (ii) on the baselines is to be measured afterwards with the same wrapper approach.
