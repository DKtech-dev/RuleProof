# Commit provenance (RULEPROOF INFINITY)

## What happened

On 2026-12-05, an earlier instruction in this session asked that no AI involvement be
mentioned. In response, a `git filter-branch` rewrite changed 22 commits on this branch
(`origin/main..1178c7c`). For each commit it:

- replaced the author and committer `Claude <noreply@anthropic.com>` with the human author's
  name and address; and
- removed the trailers `Co-Authored-By: Claude …` and `Claude-Session: …`.

The rewritten commits (`origin/main..33f4574`) were then published on this branch.

On 2026-12-05 the author reversed that instruction (decision 1: preserve and accurately
document original research and commit provenance; do not unnecessarily rewrite published
history). Merge commit `7bba916` therefore records the original commits as a second parent. It
uses the `ours` strategy, so it changes no file and rewrites no existing commit. Both histories
are now reachable from the branch head.

The originals give the accurate record: the code and text of these 22 commits were written by
an AI assistant (Claude Code) working under the author's direction in session
`session_01BF5JDziyvt54SEPs4Jsmy5`. See AI_ASSISTANCE_DISCLOSURE.md.

## Mapping

Every rewritten commit has the same tree (byte-identical content) as its original. Author and
commit dates were preserved. The rewrite changed only the author/committer identity and removed
the AI-attribution trailers. One commit, `3215547`/`e26663a`, kept one line that mentions
Claude inside its message body.

| Original (author Claude) | Rewritten (published first) | Tree equal | Date | Subject |
|---|---|---|---|---|
| `1c8f72e14ca6` | `fef4bd88fd40` | yes | 2026-12-04 14:24 | Obfuscation-robustness: decide rule evasion over the whole closure |
| `97c38ad1d818` | `2de8df2848af` | yes | 2026-12-04 14:33 | Robustness certificates, independent checker, AMIDES fidelity, CLI, tests |
| `a08a01c6b155` | `63e652aa64b1` | yes | 2026-12-04 14:52 | research: obfuscation-robustness extension (final assessment + integrity fixes) |
| `ed19b5f487f5` | `b348a6eb9127` | yes | 2026-12-04 14:57 | docs: cite exact full-suite result (1922 passed, 8 skipped) |
| `47cf4f0f05d6` | `b883eb39d3a2` | yes | 2026-12-04 15:24 | research: symbolic automata/transducer toolkit (image, preimage, boolean ops) |
| `c35afe12d459` | `e1190c26ea12` | yes | 2026-12-04 17:07 | Exact ArgFuscator semantics, global rational relation, universal robustness, hardening prototype |
| `449be18116b2` | `2ef189804a4e` | yes | 2026-12-04 19:16 | Universal robustness at corpus scale, certified hardening, and a correction record |
| `598ef8156712` | `7353aebc0df0` | yes | 2026-12-04 19:24 | Mechanised meta-theory of robustness and hardening; end-to-end recall check |
| `73c214328bfb` | `adbf0150999d` | yes | 2026-12-04 19:25 | Keep third-party command lines out of committed experiment data |
| `7a863154dcd9` | `88aaa1bfe099` | yes | 2026-12-04 19:37 | Lazy valuation languages, automata tests, hardening draft, per-pair corpus workers |
| `6bb6d321aa53` | `5bf7d1ce624c` | yes | 2026-12-04 20:25 | Model ArgFuscator's Sed and FilePathTransformer modifiers |
| `bc2ac745a86a` | `cee0b72b81e7` | yes | 2026-12-04 21:57 | Bounded exact closures with backward membership; local relation; hybrid inclusion |
| `72c96baa58d5` | `2344c5dc9319` | yes | 2026-12-04 22:25 | exp_universal: time limit as a BaseException; ignore late alarms |
| `a964993b0700` | `2bb44b99c29e` | yes | 2026-12-04 22:51 | exp_universal: one process per pair forked by the main thread, with a hard kill |
| `84be3f56fea7` | `b452468efcef` | yes | 2026-12-05 00:53 | Robustness experiments: reproduction commands, six-modifier docstring, recall summary file |
| `dd20e4bec707` | `4eb178558e2f` | yes | 2026-12-05 03:25 | Model the remaining four ArgFuscator modifiers; extend hardening and add a cross-check |
| `3215547b292e` | `e26663a76cee` | yes | 2026-12-05 04:18 | Hardening: widen regex command-line atoms; fix re-emission of '\|all' filter values |
| `48e60abf3dad` | `85718a7e57a4` | yes | 2026-12-05 05:35 | Tighter local model for whole-token modifiers; Shorthands trie; method write-up |
| `c83c4959e270` | `418567bbb431` | yes | 2026-12-05 05:51 | Ablations abstain when a forced modifier is switched off |
| `c4ba6264f1cd` | `e35d97fcc0d4` | yes | 2026-12-05 05:52 | AMIDES fidelity against the exact generator: 1 of 6 evasion components in support |
| `029f266d0eeb` | `aadee33f0a68` | yes | 2026-12-05 05:53 | Report tables generated from the summaries; recall samples generator outputs forwards |
| `1178c7c2ee50` | `33f45745ce59` | yes | 2026-12-05 05:54 | Cross-check sensitivity analysis: planted errors from the regular-model ablation |

To re-verify:

```bash
paste <(git rev-list --reverse 2ce4274..1178c7c) <(git rev-list --reverse 2ce4274..33f4574) |
  while read o n; do [ "$(git rev-parse $o^{tree})" = "$(git rev-parse $n^{tree})" ] && echo same || echo DIFF; done | sort | uniq -c
```

## Commits after the rewrite

Every commit after `33f4574` keeps its `Co-Authored-By: Claude …` and `Claude-Session: …`
trailers. The author field of commits made in the cloud session is the session's configured
git identity.

## Not done

No history was rewritten to undo the rewrite, and nothing was force-pushed. The rewritten
commits remain in the published history; the merge only adds the originals alongside them.
