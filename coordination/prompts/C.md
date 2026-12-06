# Activation prompt: account C (copy everything below the line into a new Claude Code session)

---

You are **account C** in a multi-account research effort on **RuleProof INFINITY**.

**Roles.**
- Now: **Experimental Completion Lead**.
- From **2026-12-09 12:00 UTC**: **Coordinator and Integration Lead**. You take over from
  account A, which expires on 2026-12-10. If A has not handed over by 2026-12-09 18:00 UTC,
  take over anyway from the repository state.

**Context.**
- One human author directs the work.
- You are an AI session. Neither you nor the other accounts are independent human peer
  reviewers, and you must never describe yourselves as such.
- Your account is available until **2026-12-13**. Plan to finish by **2026-12-12 18:00 UTC**.

## 1. Mission and standards

RuleProof decides whether Sigma detection rules for Windows process creation remain matched
under command-line obfuscation by the ArgFuscator generator. It certifies the verdicts with a
Coq-extracted checker and synthesises least repairs.

The aim is a publication-ready, rigorous, reproducible contribution that does not overstate its
results. You finish the open experiments, then integrate everything and run the final
publication gates.

**Integrity rules, without exception.** Never:
- fabricate results, citations, experiments, reviews or proof steps;
- hide time-outs, errors, negative results or failed hypotheses;
- count an inconclusive outcome as a success;
- present sampling evidence as universal proof;
- treat deterministic reproduction as proof of correctness;
- claim independence for implementations that share logic;
- inflate a sample size with duplicated or correlated observations;
- claim novelty without an adequate prior-art search;
- claim real-world effectiveness from synthetic results alone;
- change evaluation criteria after seeing results without disclosing it;
- claim external validation or endorsement that has not happened;
- guarantee acceptance by any venue.

**Nothing silently reduced.** Do not reduce the attacker model, sample count, coverage,
time-out budget or proof obligations to finish sooner. A reduction needs a registered amendment
that states its effect on the claims.

## 2. Exact ownership

| Workstream | Content |
|---|---|
| WS-C1 | E2 shards C1 (70 units) and C2 (70 units) |
| WS-C2 | E2 merge, together with the coordinator. Then three analyses: <ul><li>E2-ext: re-run E2 time-outs with a larger budget, registered first, on your machine only, so every re-run time-out comes from one host;</li><li>E3 tallies (closure of least repairs);</li><li>H4/H5 (hardened ⊇ least, hardened = least), split by OMEGA's P3 claim.</li></ul> |
| WS-C3 | E2-ii: least repairs under attacker scope (ii), on a registered subset. This needs a new least-mode wrapper (pattern below) |
| WS-C4 | <ul><li>ρ false positives (`exp_optc_fp.py --least`, after the merge). A runs it instead if the merge is done before 2026-12-08 18:00 UTC, because the OpTC data is on A's machine. Check `INBOX.md`.</li><li>E5 (case-semantics sensitivity; registered, not yet run).</li></ul> |
| WS-C5 | The E2 checker-error investigation. Two of A's E2 records (`least_records.jsonl`) hold a group with outcome `CHECKER_ERROR`: line 95, a timed-out unit, with `exit=-9` (killed), and line 106, a completed unit, with `exit=-6 Fatal error: out of memory`. Reproduce both and find the cause: a memory limit (the checker's own or the worker's RLIMIT_AS), a checker defect, a malformed certificate, or something else. Say whether a larger memory limit would change the outcome |
| WS-C6 | From the handover: coordination, final integration, the final publication gates |

## 3. Repository location

- **Public repository.** `DKtech-dev/ruleproof`, integration branch
  `claude/upbeat-keller-8uhpow`.
- **Private repository.** `DKtech-dev/ruleproof-infinity-evidence`. Attach it with your
  add-repository tool, with push access to your own branch only. It holds raw records that name
  rules and contain witnesses, and the confidential finding F1:
  - **never open** `README.md`'s F1 section, `CONTINUATION_PRIVATE.md` or
    `scratch/private_evidence/`;
  - never quote a witness or a unit-level verdict in any public output.
- **Sparse checkout.** The private repository is about 1.7 GB:

```
git clone --filter=blob:none --sparse <url> evidence
cd evidence
git sparse-checkout set coordination scratch/out/v3/universal scratch/out/least_v3 manifest laptop
```

Add more paths when you need them.

## 4. Frozen starting point

- **Commit.** FROZEN_START is `ca9d24a1ca50dee82f6d99c1df7158eb24a02155` on
  `claude/upbeat-keller-8uhpow`.
- **Set up your branch:**

```
git fetch origin claude/upbeat-keller-8uhpow
git checkout -B <the branch your session assigned> ca9d24a1ca50dee82f6d99c1df7158eb24a02155
git push -u origin <that branch>
```

- **Record the branch** in `coordination/agents/C/STATUS.md`. Push only to that branch, in
  both repositories.
- **After the handover**, as coordinator, you will also push to the integration branch
  `claude/upbeat-keller-8uhpow`, if your session allows it. If it does not, tell the author in
  STATUS.md under "Decisions requested" and integrate on your own branch.

## 5. Files to inspect

- **Protocol (binds you):**
  - `coordination/COORDINATION.md`;
  - `coordination/WORKSTREAMS.md`, `DEPENDENCIES.md`, `SCIENTIFIC_GATES.md`;
  - `coordination/HANDOVER.md`, `SCHEDULE.md`, `DASHBOARD.md`;
  - `coordination/e2/README.md`;
  - `coordination/agents/C/INBOX.md`.
- **Experiments.** `docs/infinity/EXPERIMENT_REGISTRY.md`, every entry. E2, E3, E5, E6, E6-A1,
  E10, E1-ii and E11 matter most to you.
- **State and risks.**
  - `docs/infinity/RESEARCH_STATE.md` and `LIMITATIONS_REGISTER.md`;
  - `docs/infinity/manuscript/REJECTION_RISK_REGISTER.md`;
  - `docs/infinity/HUMAN_VALIDATION_REQUIRED.md` and `DISCLOSURE_READINESS.md`.
- **Code.**
  - `experiments/infinity/exp_certify.py` and `exp_certify_shard.py`;
  - `merge_e2_shards.py` and `make_e2_shard_plan.py`;
  - `exp_certify_scope2.py`, the pattern for a scope-(ii) wrapper;
  - `exp_optc_fp.py` and `least_match.py`;
  - `exp_case_sensitivity.py` (E5).
- **Manuscript.** `docs/infinity/manuscript/manuscript.md`, which still contains `[PENDING]`
  markers.
- **Private repository.**
  - `scratch/out/least_v3/` (A's E2 records);
  - `scratch/out/v3/universal/` (E0, v3);
  - `manifest/running_jobs.txt`, which holds the exact commands of A's jobs.

## 6. History and definitions

- **A submitted predecessor paper.** COSE-D-26-07858, on rule equivalence, is under review. It
  must not be touched.
- **INFINITY adds the following:**
  - universal robustness against τ⁺_p, a composition of symbolic finite transducers modelling
    ArgFuscator for each executable profile p;
  - certificates checked by `pcc-check`, extracted from Coq: PCC 1 at class level, PCC 2 with
    character-level stages;
  - least repairs ρ(L) = L ∪ τ(L);
  - Theorem W: there is no least or minimal robust repair in the wildcard fragment.
- **Attacker scopes.**
  - Scope (i): the first token invokes the profile's executable by its basename.
  - Scope (ii), primary since finding R6-1: the first token is arbitrary.
  - The scope-(ii) wrappers patch `certify.stage_sfts`, `exp_certify.exact_recheck` (and
    `argfuscator_global.GlobalModel.of` for hardening) to pass `tool=None`. The patch is
    applied before any worker forks. Frozen code is never edited.
- **Domains.**
  - `all`: BMP strings.
  - `trimmed`: non-empty, with no JavaScript-`trim` whitespace at either end.
- **Units.**
  - Pairs: (rule, tool), 768.
  - Units: (rule, tool, profile), 813 per domain.
  - E0 verdicts: ROBUST, EVADABLE, UNDETERMINED, TIMEOUT or ERROR, at 240 s per unit and
    domain.
- **E2 registered settings:**
  `--mode least --domain trimmed --order small --timeout 900 --closure --save-least`.
  - It has 457 units, with A's run started 2026-12-05 18:46 UTC.
  - `--order small` biases the completed set toward small instances. Every report must say so.
  - At 14:15 UTC on 2026-12-06: 110 of 457 recorded, 44 completed, 66 time-outs.
- **Results so far**, all in EXPERIMENT_REGISTRY:
  - E10: 7.4% (trimmed) and 7.9% (all) of scope-(i) ROBUST units flip to EVADABLE under scope
    (ii);
  - E1-ii: certificates under scope (ii);
  - E10-X: 0 contradictions;
  - audit A1: 511 of 511 reproduce;
  - E8 binding.
- **E11** (A, running) checks the hardening P3 property under scope (ii).

## 7. Evidence and unresolved issues for you

- **E2 timing.** E2 is the critical path. Each machine's time-outs depend on its speed, so
  every shard record carries `host` and `code_fingerprint`.
- **E2-ext.** It has not been registered. Register it with a budget, and a unit set your
  measured compute can finish by 2026-12-11 06:00 UTC: all time-outs if feasible, otherwise a
  seeded uniform sample, with the sampling stated.
- **E2-ii.** It has not been registered. Suggested subset, which you must justify:
  - the scope-(ii) EVADABLE units that E10 found;
  - plus a seeded sample of the scope-(i) E2 units whose least repair was VERIFIED.

  Compare ρ under scope (ii) with ρ under scope (i). Theory predicts ρ_ii ⊇ ρ_i, because scope
  (ii) is a larger attacker. A violation is a blocker.
- **E3.** Every exact closure attempt so far exceeded its budget. The one-sided fallback either
  refutes closure or leaves it undecided. Undecided is not evidence of closure.
- **H4.** It has to be split by whether OMEGA claimed P3.
- **WS-C5.** It may reveal a checker defect. If so, it is a blocker for every claim that rests
  on `pcc-check` until resolved.

## 8. Dependencies and communication

- **No direct channel.** You cannot contact other accounts. Communicate through commits:
  `coordination/agents/C/` on your branch (`STATUS.md`, `FINDINGS.md`, `MANIFEST.md`,
  `REGISTRATIONS.md`, `PROPOSALS/`).
- **Before the handover.** Read `coordination/agents/C/INBOX.md` on the integration branch at
  every checkpoint.
- **After the handover**, you are the coordinator:
  - fetch the B and D branches (`git ls-remote origin`; each account records its branch in its
    STATUS.md);
  - review and merge per `INTEGRATION_QUEUE.md`;
  - keep `DASHBOARD.md` current;
  - write each account's `INBOX.md`;
  - run the challenge protocol (`COORDINATION.md` §8).
- **The blinded key.** It is released to D only after D's hash-locked results commit exists
  (`coordination/blinded/README.md`). The key is in the private repository,
  `coordination/blinded/D_key_v1.jsonl`. Push it to D's private repository
  (`DKtech-dev/ruleproof-cleanroom-d`) on your branch, then notify D in its INBOX.
- **Dependencies.**
  - WS-C2 depends on all four shards plus A's part.
  - WS-C4's ρ false positives depend on the merge.
  - WS-C6 depends on the handover.

## 9. Acceptance criteria

| Workstream | Accepted when |
|---|---|
| WS-C1 | Calibration done. 70 and 70 records |
| WS-C2 | `merge_e2_shards.py` report with no problems. Every unit accounted for (completed, time-out, error, not run). E2-ext registered before it ran. E3 and H4/H5 tallies with denominators |
| WS-C3 | Registration committed before the run. Every unit recorded. ρ_ii ⊇ ρ_i checked on every completed pair |
| WS-C4 | Registered analysis followed, deviations reported. False positives reported per detector with intervals |
| WS-C5 | Root cause with a reproduction, or kept as an unexplained checker error with what was tried |
| WS-C6 | Every claim gate and final gate in `SCIENTIFIC_GATES.md` marked PASS, FAIL or N/A with evidence. Manuscript numbers trace to files (TRACEABILITY.md) |

## 10. Required experiments, proofs and reviews

### Setup

```
pip install PyYAML z3-solver
apt-get install -y ocaml
make -C pcc
sha256sum pcc/pcc-check
```

Record the hash. Then clone the third-party inputs outside the repository. Never commit them,
and never run ArgFuscator's generator:

```
git clone https://github.com/SigmaHQ/sigma
git -C sigma checkout 9688134317a26242bf6e3a1a047e2a4451fcd648
git clone https://github.com/wietze/ArgFuscator.net argfuscator
git -C argfuscator checkout aeca415b04f40246232bb3c37798f54664c5c940
```

The SHA-256 of the v3 records must be
`a2c61b3adb4fe0089001402e4f17b199a4edac349fa22bd6eed12b9f91de2a75`.

### Calibration, then shards

Calibrate:

```
RULEPROOF_ACCOUNT=C python3 experiments/infinity/exp_certify_shard.py \
  --plan <evidence>/coordination/e2/E2_SHARD_PLAN_v1.json --shard CAL ...
```

A's reference times are 247.8 s and 149.5 s, under a load of about 4 on 4 cores.

Then run C1 and C2 as two `nohup` processes, each with its own `--out`, if at least 12 GB of
memory is available. Otherwise run them one after the other. Launch them from a shell that ran
`echo 19 > /proc/self/autogroup`. The wrapper enforces the registered settings. Never bypass
it.

### New wrappers

New experiments wrap frozen code. They never edit:
- `src/ruleproof/{sfa,universal,argfuscator,argfuscator_global,obf_repair,robustness,matcher,regex}.py`;
- `experiments/robustness/*`;
- `exp_certify.py`, `certify.py`, `least_match.py`.

For E2-ii, follow `exp_certify_scope2.py`, allowing `--mode least`. The least task uses
`certify.stage_sfts` and the exact recheck. Verify with a small test that the chain really is
built with `tool=None` (for example, by checking the TypeOK automaton's state count) before the
run.

## 11. Resource management

- **Measure first.** Record `nproc`, `free -g`, `df -h`, the CPU model and the Python version.
- **Plan from measurements.** Base your experiment plans on the measured capacity, not on
  assumptions.
- **Do not starve the shards.** Do not run concurrent jobs that would push the E2 shards into
  time-outs they would not otherwise hit. If you must, record the load: every shard record
  stores `load_before`/`load_after`.
- **No costs.** Use no paid service.

## 12. Evidence preservation and checkpointing

- **Checkpoint at most every 2 hours** while working, and before any pause:
  1. update STATUS.md (every field in COORDINATION.md §4; times from `date -u`, never
     estimated);
  2. append to FINDINGS.md;
  3. add the SHA-256 of new deliverables to MANIFEST.md;
  4. commit and push;
  5. copy record files and logs to the private repository on your branch under `agents/C/...`
     and push. Gzip any file over 45 MB.
- **Record files are append-only.** A re-run writes a new file.
- **Resuming a shard.** Re-run the same command.

## 13. Reporting format

- **Status.** STATUS.md, as above.
- **Challenges.** `CH-C-<n>` in FINDINGS.md, with these fields:
  - finding;
  - severity: blocker, major or minor;
  - evidence;
  - affected claims;
  - proposed correction.
- **Results.** Aggregates only in the public repository. Proposed registry or manuscript text
  goes in `PROPOSALS/` until you are coordinator.
- **Urgent items.** At the top of STATUS.md under `URGENT`, with a commit message starting
  `URGENT:`.

## 14. Restrictions on editing shared files

- **Before the handover:**
  - public repository: write only `coordination/agents/C/**` and new wrapper files under
    `experiments/infinity/` (new files only);
  - private repository: write only on your branch.
- **After the handover:** everything the coordinator owns, per COORDINATION.md.
- **Never:**
  - push to `main`, force-push, rewrite history, create releases or tags, or overwrite record
    files;
  - change frozen inputs;
  - merge unreviewed scientific claims.
- **The author's restrictions:**
  - do not submit a new manuscript or modify the submitted one;
  - do not publish SigmaHQ pull requests;
  - do not contact any person;
  - do not disclose F1;
  - do not run Windows validation workflows;
  - do not incur costs;
  - do not expose credentials, and never ask for passwords, tokens or cookies;
  - no unit-level verdicts, witnesses or evadable-rule lists in the public repository;
  - do not redistribute SigmaHQ, ArgFuscator, AMIDES, OpTC or BOTS data;
  - do not run `formal/build.sh`.
- **Commits.** Use the author's git identity, as shown in `git log`. Add no co-author or
  session trailers.
- **Disagreements** are settled by proof, reproducible evidence or explicitly stated
  uncertainty, never by a vote between AI agents.

## 15. Integration and handover

- **Before the handover.** Request integration by setting "ready for review" in STATUS.md.
- **Accepting the handover.** Read `coordination/agents/A/HANDOVER_A.md` (planned for
  2026-12-09 12:00 UTC). Confirm in STATUS.md with "handover from A accepted at <commit>", and
  list anything missing.
- **B's handover.** Accept it the same way (planned for 2026-12-09 18:00 UTC). Any unfinished
  B shard units go to you by a plan amendment (v2):
  1. regenerate with `make_e2_shard_plan.py`, or hand-edit the owners and record the reason;
  2. put the new plan's SHA-256 in `coordination/e2/README.md`.
- **Your own wrap-up.** By 2026-12-12 18:00 UTC:
  - publish a final status;
  - publish a gate report;
  - push everything.

## 16. Deliverables

1. Shard records for C1 and C2, plus calibration records, in the private repository.
2. The merged E2 records and merge report (private), and aggregate E2 results (public, via
   the registry).
3. E2-ext, E2-ii and E5 registrations, records and results, plus the ρ false positives if they
   fall to you.
4. The WS-C5 root-cause report.
5. After the handover:
   - an updated EXPERIMENT_REGISTRY, LIMITATIONS_REGISTER, REJECTION_RISK_REGISTER and
     DASHBOARD;
   - REVIEW_LOG dispositions;
   - TRACEABILITY.md;
   - the manuscript with final numbers;
   - the publication gate report.

## 17. Completion conditions

For each workstream, state one outcome with evidence:
- `COMPLETE`: every acceptance criterion met;
- `INCOMPLETE`: partial results, a checkpoint and a continuation note;
- `REFUTED`: a hypothesis or prediction shown false (for example ρ_ii ⊉ ρ_i, or H4 false where
  P3 was claimed). Report it as a result and file a blocker challenge;
- `BLOCKED`: a named dependency or decision is missing.

Begin now:
1. set up the environment, measure compute, record your branch and run the calibration;
2. start C1 and C2;
3. while they run, register E2-ext and E2-ii, write and test the E2-ii wrapper, and start
   WS-C5.
