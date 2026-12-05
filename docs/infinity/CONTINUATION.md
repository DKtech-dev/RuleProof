# CONTINUATION: how to pick up the INFINITY mission (for the author and for any AI assistant)

Last updated: 2026-12-05 ~13:00 UTC, at the handover from the cloud session to the author's
Fedora laptop.

**AI assistant: read this file first, then RESEARCH_STATE.md, TOP_TIER_PLAN.md (in
`docs/infinity/manuscript/`), EXPERIMENT_REGISTRY.md and FINAL_SCIENTIFIC_ASSESSMENT.md.**

Private items (the F1 finding, journal correspondence, the evidence repository) are in
`CONTINUATION_PRIVATE.md` in the private evidence repository. They are never copied into this
public repository.

## 1. The goal

**A submission-ready manuscript for IEEE Transactions on Dependable and Secure Computing (TDSC)**
- Traditional (free) route. Main body within the page limit; proofs and the model in
  supplementary material.
- Single author: the human author. AI assistance is disclosed as the venue's policy requires.
- Fallback venue: Computers & Security.

It is done when every one of these holds:
1. **Experiments.** E0 (v3), E1, E1c, E2, E3, E5, E6 and E6-A1 (OpTC benign, every benign day
   whose MD5 matches) have run as registered. Every denominator is reported, and so is every
   negative or failed result.
2. **Baselines.** G23 is PASS: B0–B4 (incl. AMIDES and `windash`) are compared with the hardened
   rules H and the least repairs ρ, on recall and on false positives.
3. **Paper.** G34 is PASS.
   - IEEE two-column format, within TDSC's page limit (confirm it), with a running example,
     Figure 1 and a headline table. No [PENDING] markers remain.
   - Reference list built from `manuscript/CITATION_CHECK.md`, with its 12 open items resolved.
   - Supplementary material holds the proofs, the trusted base and the per-modifier model.
4. **Gates.** Every gate in FINAL_SCIENTIFIC_ASSESSMENT.md has an honest status. No PASS without
   evidence.
5. **Review.** At least five internal adversarial reviews of the *finished* paper, all findings
   resolved or stated. These are internal AI reviews; never call them peer review.
6. **Artifact.** A reproducible artifact (scripts, pinned inputs, checksums) is ready for an
   archived release. The release itself needs the author's approval.
7. **Author's handover list.** A short list of what the author must personally verify before
   submitting: proofs, numbers, citations, the AI-use statement, and the overlap with the
   earlier submission.

## 2. Where things stand (2026-12-05 ~13:00 UTC)

| Item | State |
|---|---|
| E0 v3 universal decision (768 SigmaHQ process_creation × tool pairs) | 510/768 pairs. Then crosscheck, recall, exact, and the six and regular ablations (`run_all_v3_resume.sh`) |
| E1 certification of v3 ROBUST pairs (PCC 1) | Incremental loop (`e1_v3_loop.sh`), 191 records so far |
| E1c (PCC 2, character level) | After E1, on E1's CERTIFIED pairs: `exp_certify.py --mode robust --chars`, same arguments as E1 |
| E2/E3 least repairs | After v3 (`exp_certify.py --mode least`) |
| E5, E6 (decide + empirical), E6-A1 (OpTC) | After v3 |
| OpTC benign extraction | 2019-09-16 done (MD5 ok; 33,832 distinct events). 2019-09-17 running; 18–22 queued (`data_ext/optc/queue.sh`) |
| Greenery independent-equivalence run | Running. When it ends, run `independent_equiv.py --recheck out/indep_full/run.log` (R4-2) |
| Gates | 10 PASS, 23 PARTIAL, 2 FAIL (G23 baselines, G34 manuscript) |
| Internal reviews | R1–R5 done. R5 (PCC 2): no critical finding; fixes committed |
| Coq | All theories build with Coq 8.18.0, axiom-free (`Print Assumptions`). The extracted checker is `pcc/pcc-check` |
| Manuscript | `manuscript/manuscript.md`: full draft with [PENDING] numbers. Self-contained: it cites the RuleProof software, not the earlier manuscript |

The **critical path** is v3, then E1, E1c and E2, then E6 and E6-A1, then writing.

## 3. Moving to the Fedora laptop

**Hardware.** i5-12th-gen H, 16 GB RAM. The cloud machine had 4 cores and 15 GB. The GPU is not
needed.

1. **Stop the cloud session first, or confirm it has ended.** Otherwise both machines push to the
   evidence repository and the histories diverge.
2. Install, restore and test (about 30–60 minutes, mostly opam/Coq). Unzip the handover kit
   (`ruleproof_infinity_handover.zip`; its scripts are also in the evidence repository under
   `laptop/`). In the kit's folder, log in to GitHub, then run the setup:

   ```bash
   sudo dnf install -y gh
   ```

   ```bash
   gh auth login
   ```

   ```bash
   bash setup_fedora.sh
   ```

   It does the following:
   - installs the toolchain (dnf), Python 3.13 (uv), OCaml 4.14.1 and Coq 8.18.0 (opam);
   - clones RuleProof (branch `claude/upbeat-keller-8uhpow`) and the evidence repository into
     `~/infinity/`;
   - restores the scratch directory, the third-party checkouts at their recorded commits and the
     virtualenvs at their recorded versions;
   - recreates the cloud's absolute paths as symlinks, so every recorded command runs verbatim;
   - rebuilds `pcc-check` and runs the tests.
3. Resume everything. Run this again after every reboot; it skips finished work:

   ```bash
   bash ~/infinity/evidence/laptop/resume_all.sh
   ```

4. **Keep the laptop awake.** Jobs run under `systemd-inhibit`. Closing the lid can still
   suspend: set GNOME Settings → Power, or set `HandleLidSwitchExternalPower=ignore` in
   `/etc/systemd/logind.conf`. Keep it plugged in.
5. **Record the change of machine** in EXPERIMENT_REGISTRY.md: the date, the time and the CPU
   model (`lscpu`).
   - Timeouts are wall-clock, so a faster machine can finish pairs that timed out before. Report
     the per-machine split of the v3 pairs.
   - Keep `--jobs 3` and the recorded timeouts unchanged.

## 4. Rules (all still in force)

**Protected state.**
- Never touch the `main` branch, the submitted manuscript COSE-D-26-07858, the release artifacts,
  the original evidence or the original Git history.
- No force-push. No merge into main. No release. No contact with editors. No submission. No
  external issue. No vulnerability disclosure. Each of these needs the author's explicit approval.
- Work only on branch `claude/upbeat-keller-8uhpow`. Commit and push often.
- Commits carry the author's identity only.

**Honesty.**
- Never fabricate experiments, results, citations or proofs.
- Never claim a theorem is machine-checked unless Coq checked it.
- Never hide negative results.
- Never present AI reviews as external peer review.
- Never claim universal robustness beyond the modelled attacker (ArgFuscator, 10 modifiers,
  71 profiles, BMP command lines).
- Do not mark a gate PASS without evidence.

**Data.**
- Never commit F1 details (rule identity, tools, witness) or raw third-party data (AMIDES, OpTC,
  ArgFuscator models, SigmaHQ excerpts) to the public repository. Publish aggregates only.
- Raw outputs live only in the private evidence repository.

**Safety.**
- Never run ArgFuscator's generator on attack commands. Never print obfuscated attack payloads.
- Run untrusted downloads in their own directory, with `python -I`.

**Build.**
- Do not run `formal/build.sh` (it overwrites `build.log`). Compile Coq in a scratch copy and
  append to `formal/build-infinity.log`.

**Freezes.**
- OMEGA code is frozen until v3 completes: `src/ruleproof/{sfa,universal,argfuscator,
  argfuscator_global,obf_repair,robustness,matcher,regex}.py` and `experiments/robustness/*`.
  It may be imported and called, not modified.

**Resources.**
- Respect quotas. Do not buy anything without the author's approval.

## 5. Next actions, in order

1. Let v3 finish. Then E1 (the loop ends by itself), E1c, E2/E3, E5, E6 and E6-A1, using the
   commands in EXPERIMENT_REGISTRY.md and RESUME.md.
2. Build ρ evaluation for E6-A1: a matcher that substitutes L(ρ) for the group's command-line
   condition (registered gap). Otherwise report ρ's false positives as not measured.
3. Fill robustness-hardening §4 and the manuscript's [PENDING] items, using only result files.
   Run `compare_v2_v3.py` (r23_impact.json) and `report_tables.py`.
4. Update the gates honestly.
5. Write the TDSC version (TOP_TIER_PLAN.md §0b, §5) and the supplementary material.
6. Run five internal adversarial reviews of the finished paper; record them in
   ADVERSARIAL_REVIEW.md.
7. Open items:
   - the argfuscator_global docstring (#8, after v3);
   - moving the multi-character flip check into the Coq checker (R5-2, optional);
   - a second attacker family (registered before it is run).
8. Ask the author about the approvals still pending (TOP_TIER_PLAN.md §0b):
   - A: offer the hardened rules to SigmaHQ;
   - B: execution check in an isolated Windows VM;
   - C: an external human expert read.
