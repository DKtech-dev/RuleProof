# Disclosure-readiness assessment: finding F1 (for the author's later approval)

Status: **not disclosed** (author decision 3, 2026-12-05). This document prepares a decision.
It is not a disclosure. It names neither the rule nor the witness.

## The finding

During E1 the certifier refuted an OMEGA ROBUST verdict on one SigmaHQ `process_creation` rule
(pinned commit `9688134`). The witness:

- the rule's selection matches an event whose command line contains a Unicode character that
  JavaScript upper-cases to two ASCII letters;
- ArgFuscator's RandomCase modifier writes those two letters, which completes a word that a
  negated filter of the rule excludes;
- the obfuscated event no longer alerts.

The same rule gave 15 such (tool, profile) pairs across 13 tools. The finding exposed a
soundness defect in RuleProof/OMEGA (R2-3), now fixed. That defect, RuleProof's own, is fully
documented and is not withheld.

## Validation done (in this environment only; no external system touched)

| Check | Result |
|---|---|
| Exact replay in RuleProof's transliterated generator (`exact_recheck`) | EXACT counterexample, 15 of 15 pairs |
| Upper-casing of the character in an independent JavaScript engine (V8, node 22) and in CPython | Both give the same two letters (so the transliteration is faithful) |
| Rule evaluation in an independent engine: pySigma 2.4 SQLite backend on synthetic, harmless events, compared with RuleProof's matcher | Agree on all 5 events: the original alerts, the RandomCase output does not |
| The same filter applied to the *plain* ASCII form of the excluded word | Excluded too: the filter suppresses that form by design |

## Assessment

- **Operational relevance: probably none.** ArgFuscator's RandomCase claims execution
  equivalence because Windows programs compare command words case-insensitively. Windows case
  mapping (e.g. `RtlUpcaseUnicodeChar`, `CompareStringOrdinal` with ignore-case) is
  one-to-one per UTF-16 unit and is not expected to map this ligature to two letters. If so,
  the in-model original command is not one the target program would accept with the intended
  meaning, and the witness is an artefact of the generator's JavaScript case semantics.
  **Not verified:** that needs a test of the target program on Windows in an isolated VM, which
  this environment cannot run.
- **Security impact on the rule: none beyond its documented design.** An attacker who wants the
  filtered behaviour can use the plain ASCII form, which the filter excludes intentionally.
  The ligature adds no capability.
- **Relevance to ArgFuscator:** RandomCase can produce length-changing case mappings whose
  execution equivalence is doubtful. This is a model-fidelity remark, not a security
  vulnerability. It also affects RuleProof: EVADABLE verdicts whose witnesses need a
  multi-character flip are generator-relative (LIMITATIONS L25; a sensitivity experiment is
  registered in EXPERIMENT_REGISTRY E5).

## Prior exposure (must be known before deciding)

The rule's identity and the mechanism were committed to this branch on 2026-12-05 from 08:36 UTC
(`d9ade17` onwards), before decision 3, and the repository is **public**. They remain in the
branch history. On the author's decision they were withheld from the current tree. Removing
them from history would require rewriting published history and force-pushing, which
conflicts with decision 1 and would not recall copies already made. That was not done.

## Options for the author

1. **No disclosure** (recommended if the Windows test confirms a one-to-one case mapping): the
   finding is a generator artefact, and the filter behaves as designed.
2. **Model-fidelity note to ArgFuscator** (a normal issue, not a security report): RandomCase
   and multi-character case mappings.
3. **Note to SigmaHQ:** only if the Windows test shows that the target program accepts the
   ligature form with the same effect. Even then the impact is low, since the plain form is
   already excluded. Use SigmaHQ's normal issue process; check its `SECURITY.md` first.

## Private evidence

The evidence is kept in the author's **private** GitHub repository
`DKtech-dev/ruleproof-infinity-evidence`, created 2026-12-05 for this purpose and backed up
incrementally every 15 minutes while the session runs. Its README lists the F1 paths: the check
script, its output, the E1 records with full keys, and the label → rule mapping. Nothing that
identifies the rule is in this public repository's current tree:
- `certify_summary.json` now publishes only the opaque label F1 and a pair count;
- the earlier unsalted rule-name hash, which could be reversed by trying SigmaHQ's file names,
  was removed on 2026-12-05.

It remains in the branch history (see "Prior exposure").

## Steps still needed before any disclosure

1. Test, in an isolated Windows VM, whether the target program treats the ligature form as the
   ASCII word. Use harmless arguments only.
2. Re-check against the current SigmaHQ rule version (it may have changed since the pinned
   commit).
3. The author decides among the options above.
