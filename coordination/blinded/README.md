# Blinded unit list for account D (v1)

- **The list.** `D_units_v1.jsonl` has 450 entries. Each gives a uid, a SigmaHQ rule file and
  title, an ArgFuscator tool, and a profile index. D decides each entry in both domains
  (`trimmed`, `all`).
- **The key.** The recorded verdicts and the selection rule are in the private repository
  (`coordination/blinded/D_key_v1.jsonl`, `make_D_units.py`). The key's SHA-256, published
  here before D starts, is:
  `041b0246b0b9711a03c38c79897e7804143fab4311c1ee34584a401673e06d9a`.
- **How the blind is kept.** It is procedural. D does not use the private repository, and
  before unblinding it does not read `docs/infinity/`, `coordination/DASHBOARD.md`,
  `coordination/agents/{A,B,C}/`, `coordination/prompts/` other than its own prompt,
  `experiments/` or `src/ruleproof/`. D states in its report that it kept to this, and lists
  any exposure.
- **Where D's results go.** D's per-unit results are unit-level verdicts, and they may hold
  witnesses. They are kept in D's own private repository
  (`DKtech-dev/ruleproof-cleanroom-d`), never in this public repository. Witnesses are recorded
  as SHA-256 hashes plus a private file; they are never printed.
- **Unblinding.**
  1. D commits `D_results_v1.jsonl` to its private repository and pushes it.
  2. D records the commit and the file's SHA-256 in its public STATUS.md.
  3. Only then does the coordinator push `D_key_v1.jsonl` to D's private repository, on the
     coordinator's branch, and notify D in INBOX.md.
  4. The key's hash above lets anyone check that the key was not changed after D's results.
