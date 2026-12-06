# RuleProof INFINITY: multi-account coordination protocol

This file holds the rules for every account working on RuleProof INFINITY. Only the coordinator
edits it. Every account reads it at the start and again at every checkpoint, because the
coordinator may amend it. Each amendment is listed at the end of the file.

## 1. Accounts and authority

| ID | Session | Available until | Role |
|---|---|---|---|
| A | the original session | 2026-12-10 | Coordinator until the handover (2026-12-09 12:00 UTC); running jobs; repair deployability; manuscript integration v1 |
| B | Claude Code session, account B | 2026-12-10 | Independent mathematical, statistical and prior-art assurance; E2 shards B1 and B2 |
| C | Claude Code session, account C | 2026-12-13 | Experimental completion; coordinator from the handover; final integration |
| D | Claude Code session, account D | 2026-12-13 | Clean-room reconstruction and blinded verification; independent reproduction; final adversarial review |

- **Times.** All times are UTC. An expiry date is treated as starting at 00:00 UTC on that day.
- **Coordinator.** There is exactly one coordinator at a time. The coordinator alone edits the
  shared registries on the integration branch and decides what is merged.
- **Handover.** Coordination authority passes from A to C at the time `HANDOVER.md` records. If
  A has not handed over by 2026-12-09 18:00 UTC, C becomes coordinator anyway, working from the
  repository state.
- **No other authority.** No account has authority over the author's decisions (section 7).
- **Not peer review.** The accounts are AI sessions directed by one author. Their reviews are
  internal checks, never independent human peer review, and must never be described as such.

## 2. Repositories and branches

- **Public repository.** `DKtech-dev/ruleproof`.
  - The integration branch is `claude/upbeat-keller-8uhpow`.
  - FROZEN_START is the commit named in `coordination/FROZEN_START.txt`. Every account starts
    its work from that commit.
- **Private repository.** `DKtech-dev/ruleproof-infinity-evidence` holds raw records, unit-level
  verdicts and witnesses. Accounts B and C have read access and push only to their own branch.
  Account D does not use it.
- **D's private repository.** `DKtech-dev/ruleproof-cleanroom-d` holds D's clean-room code and
  all of D's unit-level outputs. The author creates it before D starts. D pushes only to its own
  branch there. The coordinator pushes only the released key and certificates, on the
  coordinator's branch.
- **Branches.** Each account works on the branch its session assigns, created from FROZEN_START,
  and pushes only there. The branch name is recorded in that account's `STATUS.md`.
- **What no account does:**
  - push to `main` or edit the submitted manuscript (COSE-D-26-07858);
  - create releases or tags;
  - force-push, or rewrite history in any other way;
  - delete or overwrite a record file;
  - change a frozen input (section 5).
- **Write areas.**
  - Each account writes only in `coordination/agents/<ID>/` and in the workstream paths that
    `WORKSTREAMS.md` gives it.
  - Every other file on the integration branch is the coordinator's.
  - Above all, no account edits `docs/infinity/*` or the manuscript on its own branch. Each
    proposes text in `coordination/agents/<ID>/PROPOSALS/` and the coordinator integrates it.
- **Messages to an account.** The coordinator writes `coordination/agents/<ID>/INBOX.md` on the
  integration branch. No other account writes another account's directory.
- **Merging.** The coordinator fetches agent branches, reviews them, then merges or
  cherry-picks. Claims do not enter shared documents until they pass `SCIENTIFIC_GATES.md`.

## 3. Communication (asynchronous, through GitHub only)

- **No direct channel.** Accounts cannot reach each other. Everything goes through commits.
- **Every checkpoint.** At most every 2 hours while the account is working, and before any long
  pause, each account does the following:
  1. update `coordination/agents/<ID>/STATUS.md` (fields in section 4);
  2. append new findings to `FINDINGS.md`;
  3. list new deliverables with their SHA-256 in `MANIFEST.md`;
  4. commit and push;
  5. run `git fetch origin claude/upbeat-keller-8uhpow` and read its `INBOX.md` and this file.
- **Urgent items.** An urgent item is one of: a soundness alarm, a contradiction with a recorded
  result, a possible confidentiality breach, or a blocking dependency. It goes at the top of
  `STATUS.md` under `URGENT`, with a commit message that starts with `URGENT:`.
- **What the coordinator does.** It reads agent branches only when the author gives it a turn,
  and at its own scheduled checks while its session is alive. Nobody may claim continuous
  monitoring.

## 4. STATUS.md fields

Every STATUS.md has these fields:
- account ID, workstreams, branch, start commit, current commit;
- current task and progress (counts with denominators);
- deliverables done, with their paths;
- failures and errors (none hidden);
- findings (summary; details in FINDINGS.md);
- risks;
- dependencies waited on;
- decisions requested from the author or the coordinator;
- integration readiness: `not ready`, `ready for review` or `ready to merge`, with the paths;
- compute measured (section 6);
- expiry, and a handover note if expiry is less than 24 h away;
- next actions;
- last updated (UTC, from `date -u`, never estimated).

## 5. Experimental integrity

- **Frozen code.** The following are frozen. They are imported or wrapped, never edited:
  - `src/ruleproof/{sfa,universal,argfuscator,argfuscator_global,obf_repair,robustness,matcher,regex}.py`;
  - `experiments/robustness/*`;
  - the E2 decision and checker code fingerprinted in `experiments/infinity/exp_certify_shard.py`.
- **Frozen inputs** (the same commits on every machine):
  - SigmaHQ `9688134317a26242bf6e3a1a047e2a4451fcd648`;
  - ArgFuscator.net `aeca415b04f40246232bb3c37798f54664c5c940`;
  - AMIDES `f39c808`;
  - LOLBAS `98a39d57b0a3873d635cd5594f2dbffa83891bc3`;
  - the v3 records, `universal_records.jsonl` (private repository; its SHA-256 is in
    `coordination/e2/README.md`).
- **Registration first.** Every new experiment is registered before it runs, in
  `coordination/agents/<ID>/REGISTRATIONS.md`, committed and pushed. A registration states the
  question, units, budget, measures, prediction and analysis. Its commit time is the
  registration evidence. An analysis changed after the results are seen is reported as a
  deviation, with the reason.
- **Nothing silently reduced.** No account reduces the attacker model, the sample count, the
  coverage, the time-out budget or a proof obligation to finish sooner. A reduction needs a
  registered amendment that states its effect on the claims.
- **Record files.** They are append-only. A re-run writes a new file. Every record carries a code
  version, and for E2 shards a code fingerprint and the host.
- **Every outcome is reported.** Time-outs, errors, memory exhaustion, worker deaths, failed
  hypotheses and negative results are reported with their counts. An inconclusive result is
  never counted as a success.
- **Kinds of evidence.** Sampling evidence is never stated as proof. A deterministic
  reproduction is not evidence of correctness. Two implementations that share logic are not
  independent.
- **Running jobs.** No account interrupts, restarts or duplicates a running experiment. The one
  planned exception is A's E2 stop at the plan-v1 boundary (`coordination/e2/README.md`), at a
  unit boundary.

## 6. Compute measurement

Before any account relies on its machine for a timed experiment, it records in STATUS.md:
- `nproc`, `free -g`, `df -h`, the CPU model and the Python version;
- E2 shard accounts also run the plan's two calibration units (`--shard CAL`) and compare the
  wall time with A's recorded times.

Time-outs depend on the machine, so every E2 record carries its host. E2-ext re-runs all
time-outs on a single machine.

## 7. Restrictions (from the author; no account may override them)

- Do not submit a new journal manuscript. Do not withdraw or modify the submitted manuscript.
- Do not publish SigmaHQ pull requests without authorization.
- Do not contact external reviewers or any other person without authorization.
- Do not disclose the confidential finding F1. Do not open the private repository's F1 material:
  `README.md`'s F1 section, `CONTINUATION_PRIVATE.md`, `scratch/private_evidence/`.
- Do not run external Windows validation workflows without approval.
- Do not incur financial costs.
- Do not expose credentials. Never ask for passwords, tokens or session cookies.
- Use accounts and services only within their terms.
- Do not publish unit-level verdicts, witnesses or lists of evadable rules in the public
  repository: aggregates only (risk R39).
- Do not redistribute AMIDES, ArgFuscator, SigmaHQ, OpTC or BOTS data. The GPL ArgFuscator
  bundle stays out of git.
- Never run ArgFuscator's generator on attack commands. Use harmless commands only, and never
  print obfuscated payloads.
- Do not run `formal/build.sh`.
- Commits carry the author's git identity only, with no co-author or session trailers.
  `AI_ASSISTANCE_DISCLOSURE.md` records the AI assistance truthfully.

## 8. Challenge protocol

Any account may challenge any result, proof, claim or document, including the coordinator's.
1. **Raise it.** Write a challenge record in your own `FINDINGS.md`. Use an ID of the form
   `CH-<account>-<n>`, with these fields:
   - finding;
   - severity: `blocker` (a claim would be false), `major` (a claim is unsupported or mis-scoped)
     or `minor`;
   - evidence (a commands-and-files reproduction, or a proof step);
   - affected claims or files.
2. **Log it.** The coordinator copies the record into `coordination/REVIEW_LOG.md` and assigns
   a resolver. The resolver is never the account that produced the challenged result alone.
3. **Resolve it.** Resolution uses mathematical reasoning, reproducible evidence, or an explicit
   statement of uncertainty. A disagreement is never settled by a vote between AI agents.
4. **Close it.** The coordinator records the resolution, the correction (commit), the
   re-verification (who, how, result) and a disposition: `fixed`, `refuted` (with the
   evidence), `accepted as limitation`, or `open`.
5. **Claims.** A blocker or major challenge that is not closed keeps the affected claim out of
   the manuscript, or in it only with the uncertainty stated.

## 9. Workstream outcomes

Every workstream ends with one of these outcomes, stated with its evidence:

| Outcome | Meaning |
|---|---|
| `COMPLETE` | Every acceptance criterion in WORKSTREAMS.md was met, with evidence |
| `INCOMPLETE` | Partial results, a checkpoint and a continuation plan |
| `REFUTED` | The hypothesis or claim was shown false. This is a result and must be reported |
| `BLOCKED` | A named dependency or decision is missing |

## Amendments

- v1, 2026-12-06: initial version (A).
