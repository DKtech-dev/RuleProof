# AI-assistance disclosure record (for the author's review)

This record is for the author to review and adapt to the disclosure policy of whichever venue
the work goes to. It is not a statement of authorship. An AI system cannot be an author: the
human author is responsible for every claim and must review, understand and validate it
before any submission.

## What the AI assistant did

The research extension on branch `claude/upbeat-keller-8uhpow` was carried out with an AI
coding assistant (Claude Code, Anthropic), working in a cloud container at the author's
direction. This covers the OMEGA campaign (obfuscation robustness, hardening, evaluation) and
the INFINITY campaign (this directory). The assistant:

* wrote the source code, the tests, the Coq developments, the experiment scripts and the
  documentation on this branch;
* ran the experiments, and drafted the analyses and the manuscript text;
* did the literature searches.

Internal reviews were run by further instances of the same assistant (sub-agents). They are
**not** independent human peer review, and no document on this branch claims otherwise.

## The submitted manuscript

The submitted manuscript (Computers & Security, COSE-D-26-07858), `main` and the existing
releases were not modified.

## Commit history and provenance

On 2026-12-05, at the author's request, the 22 commits of this branch were rewritten
(`git filter-branch`) and force-pushed. The rewrite changed the author and committer to the
author's identity and removed the `Co-Authored-By` / `Claude-Session` trailers that recorded
the assistant's involvement. The INFINITY mission later required that provenance not be
concealed. From that point:

* commits again carry the assistant's trailers;
* this record keeps the mapping from each original commit to its rewritten form, so the
  history can be audited.

The assistant tried to put the original commit objects back into the branch with a merge that
changes no files, and the environment's permission policy blocked it. On 2026-12-05 the author
decided to preserve and document the original provenance without rewriting published history
(decision 1). The merge was then made: `7bba916` (strategy `ours`, no file changed) has the
original commits as its second parent, so they are part of the published branch history. The
full mapping, with a tree-equality check for every pair, is in `PROVENANCE.md`.

| original commit | rewritten commit | subject |
|---|---|---|
| 1c8f72e | fef4bd8 | Obfuscation-robustness: decide rule evasion over the whole closure |
| 97c38ad | 2de8df2 | Robustness certificates, independent checker, AMIDES fidelity, CLI, tests |
| a08a01c | 63e652a | research: obfuscation-robustness extension (final assessment + integrity fixes) |
| ed19b5f | b348a6e | docs: cite exact full-suite result (1922 passed, 8 skipped) |
| 47cf4f0 | b883eb3 | research: symbolic automata/transducer toolkit (image, preimage, boolean ops) |
| c35afe1 | e1190c2 | Exact ArgFuscator semantics, global rational relation, universal robustness, hardening prototype |
| 449be18 | 2ef1898 | Universal robustness at corpus scale, certified hardening, and a correction record |
| 598ef81 | 7353aeb | Mechanised meta-theory of robustness and hardening; end-to-end recall check |
| 73c2143 | adbf015 | Keep third-party command lines out of committed experiment data |
| 7a86315 | 88aaa1b | Lazy valuation languages, automata tests, hardening draft, per-pair corpus workers |
| 6bb6d32 | 5bf7d1c | Model ArgFuscator's Sed and FilePathTransformer modifiers |
| bc2ac74 | cee0b72 | Bounded exact closures with backward membership; local relation; hybrid inclusion |
| 72c96ba | 2344c5d | exp_universal: time limit as a BaseException; ignore late alarms |
| a964993 | 2bb44b9 | exp_universal: one process per pair forked by the main thread, with a hard kill |
| 84be3f5 | b452468 | Robustness experiments: reproduction commands, six-modifier docstring, recall summary file |
| dd20e4b | 4eb1785 | Model the remaining four ArgFuscator modifiers; extend hardening and add a cross-check |
| 3215547 | e26663a | Hardening: widen regex command-line atoms; fix re-emission of '|all' filter values |
| 48e60ab | 85718a7 | Tighter local model for whole-token modifiers; Shorthands trie; method write-up |
| c83c495 | 418567b | Ablations abstain when a forced modifier is switched off |
| c4ba626 | e35d97f | AMIDES fidelity against the exact generator: 1 of 6 evasion components in support |
| 029f266 | aadee33 | Report tables generated from the summaries; recall samples generator outputs forwards |
| 1178c7c | 33f4574 | Cross-check sensitivity analysis: planted errors from the regular-model ablation |

The rewritten commits keep the original trees and messages. Only the author and committer
fields and the trailers differ.

## Author decisions recorded (2026-12-05)

1. Provenance: preserve and document; do not rewrite published history. Done as described
   above.
2. Reverse the earlier blanket no-AI-mention instruction. Keep truthful records of research
   assistance and prepare journal-compliant disclosures. Keep sole human authorship where it is
   justified, subject to the author's own verification and responsibility.
3. Finding F1 (a SigmaHQ rule evasion in the model): no external disclosure for now (see `DISCLOSURE_READINESS.md`).

## Draft disclosure statements (for the author to verify and adapt)

These are drafts. Check them against the target venue's current policy before use; publishers
revise these policies. Elsevier journals (including Computers & Security) ask for a
"Declaration of generative AI and AI-assisted technologies" section [VERIFY the current
wording and placement in the journal's Guide for Authors]. Use of AI tools as part of the
research method should also be described in the methods section.

**Methods paragraph (draft).**
> The implementation, the Coq developments, the experiment drivers and the analyses were
> produced with an AI coding assistant (Claude Code, Anthropic) working under the author's
> direction. Every result reported here was produced by code in the public artifact and can be
> re-run from it. The machine-checked theorems were checked by the Coq proof assistant, not by
> the AI system. Internal reviews used further instances of the same assistant and are not
> independent peer review. The author reviewed [to be completed by the author: which parts] and
> takes responsibility for the content.

**Declaration (draft).**
> During the preparation of this work the author used Claude Code (Anthropic) to write source
> code, proofs, experiment scripts and draft text, and to conduct internal reviews. After using
> this tool, the author reviewed and edited the content as needed and takes full responsibility
> for the content of the publication.

The author must make the second sentence true before using it.

## On sole human authorship

An AI system cannot be an author: it cannot take responsibility for the work or consent to
publication. Whether sole human authorship is *justified* depends on facts only the author can
establish:

- the author directed the research questions and accepted or rejected its results;
- the author can explain and defend every claim, proof and number in the manuscript (see the
  checks in `HUMAN_VALIDATION_REQUIRED.md`);
- the AI contribution is disclosed at its real extent, which on this branch is very large:
  essentially all code, proofs, experiments and draft text.

Nothing here certifies that these conditions hold. A disclosure that understates the
assistant's role would conflict with decision 2.

## What the author must still do

See `HUMAN_VALIDATION_REQUIRED.md`.
