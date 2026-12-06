# R33 selection bias: included versus excluded units per stage (account B)

Scripts: `r33_features.py` (per-rule covariates from the pinned SigmaHQ rules, parsed with
RuleProof's frozen loader, read-only; output kept in the private repository at
`agents/B/stats/rule_features.jsonl` because it names rules) and `r33_tables.py`. Full tables:
`r33_tables_output.md`. Inputs: v3 E0 records (full 10-modifier attacker), E1 v3, E1-ii, E10,
A's E2 records (`scratch/out/least_v3`, 113 records as of the private checkout) and the E2 shard
plan v1. Descriptive only (medians, quartiles, counts); no test was registered, so none is
computed. "Unit" = (rule, tool, profile); trimmed domain unless stated.

Covariates: rule atoms; CommandLine atoms; Thompson-NFA states of the CommandLine atoms (a rule
size proxy: the per-assignment automaton size is recorded only for units that reached E1/E2, so
it cannot be compared across inclusion); formula size; regex atoms; number and identity of
modelled ArgFuscator modifiers; tool; OMEGA's decision time in E0.

## Main finding (CH-B-7): the certified ROBUST set is almost entirely rules that do not read the command line

| Set | units | from rules with no CommandLine atom | rules | of which no CommandLine atom |
|---|---|---|---|---|
| E0 trimmed ROBUST | 257 | 232 (90.3%) | 62 | 55 |
| E0 trimmed EVADABLE | 457 | 0 | 306 | 0 |
| E0 trimmed UNDETERMINED / TIMEOUT / ERROR | 54 / 31 / 14 | 0 / 0 / 0 | 35 / 24 / 7 | 0 |
| E1 v3 CERTIFIED (scope (i)) | 257 | 232 (90.3%) | 62 | 55 |
| E1-ii CERTIFIED (scope (ii)) | 237 | 232 (97.9%) | 58 | 55 |
| E10 STILL_ROBUST (both domains) | 470 | 464 (98.7%) | 58 | 55 |
| E10 FLIPPED_EVADABLE (both domains) | 39 | 0 | 4 | 0 |

The 55 rules constrain only Image, OriginalFileName, ParentImage, ParentCommandLine, Hashes and
similar fields (no keyword atoms). For such a rule every assignment's command-line language is
Σ*, and τ(Σ*) ⊆ Σ* holds for every attacker, so the verdict is immediate. Consistently, 253 of
the 278 E1 v3 groups and 233 of the 238 E1-ii groups have a one-state rule automaton.
Under the paper's primary scope (ii), **5 certified units (3 rules) involve a command-line
constraint**; the other 232 certify a trivial inclusion. The certificates are correct; what
they show is not "these rules resist obfuscation" in any informative sense. I found no
statement of this in the manuscript, the registry or the limitations register.

Proposed handling: report ROBUST and certified counts split into "rule has a CommandLine atom"
and "rule does not read the command line", and say in the abstract/evaluation that the latter
are robust trivially (`../PROPOSALS/P-B-7_trivial_robust.md`).

## E0: decided versus not decided (trimmed, 813 units)

| Covariate (median [Q1, Q3]) | decided (714) | UNDETERMINED (54) | TIMEOUT (31) | ERROR (14) |
|---|---|---|---|---|
| CommandLine atoms | 3 [0, 8] | 8 [2, 14.25] | 12 [3, 44.5] | 13 [6, 31.5] |
| CommandLine NFA states | 75 [0, 242] | 221 [46.5, 482] | 450 [234.5, 1590] | 597 [389, 838] |
| rule atoms | 16 [8, 25] | 27.5 [5, 42] | 29 [15, 53.5] | 26 [17.75, 36.75] |
| modelled modifiers | 5 [4, 6] | 4 [4, 4] | 5 [4, 8] | 5 [5, 6.75] |
| OMEGA time (s) | 0.17 [0, 1.76] | 58.6 [24.9, 129.2] | 240 (budget) | – |

Excluded units come from larger rules (about 3–8 times more CommandLine NFA states at the
median) and from a few tools: wmic (24 of 51 units excluded), curl (18 of 63), powershell (12 of
138), wevtutil, xcopy, csc, arp (small counts). 40 of 64 tools have no excluded unit. UNDETERMINED
units rarely have Regex, Shorthands, CharacterInsertion or ReorderArgs modifiers (7%, 2%, 7%,
0%); QuoteInsertion is less common among them (59% against 92%). The all-domain table shows the
same pattern. So the decided set, and therefore every downstream stage, is biased towards
smaller rules; this is already implied by L19, but the size of the shift is now measured.

Among decided units, ROBUST (257) and EVADABLE (457) have similar modifier mixes; they differ
in the CommandLine constraint (above): ROBUST median 0 CommandLine atoms, EVADABLE 6 [3, 11].

## E1: certified versus the rest

E1 v3 certified every unit it attempted (257 of 257 ROBUST), so within-stage exclusion is zero;
the selection is entirely E0's verdict (above and CH-B-7). E1-ii: 237 certified, 20 attempted and
not certified (18 exact counterexamples, 2 timeouts); the 20 all come from rules with CommandLine
atoms (median 1 [1, 8]) and took longer in E0 (median 28.7 s against 0 s).

## E2 (A's part so far): completed versus timed out versus not attempted

Of the 457 EVADABLE plan units, A's records cover 113: 46 completed, 66 timed out (900 s),
1 MemoryError; 344 are not yet attempted by A (shards B1, B2, C1, C2, or later). The run order is
the registered `--order small` (fewest modelled modifiers, then OMEGA time), so the attempted
units are small by design: plan position median 31.5 (completed) and 63.5 (timed out) against
284.5 (not attempted).

| Covariate (median [Q1, Q3]) | completed (46) | timeout (66) | not yet attempted (344) |
|---|---|---|---|
| CommandLine NFA states | 82.5 [46, 152.5] | 225 [104.75, 422.5] | 210.5 [83, 332] |
| CommandLine atoms | 3 [2, 5.75] | 7 [3, 11] | 6 [3, 11] |
| modelled modifiers | 3 [2.25, 4] | 3 [3, 4] | 5 [5, 8] |
| has QuoteInsertion | 76% | 100% | 95% |
| has Shorthands / UrlTransformer | 4% / 2% | 24% / 29% | 35% / 17% |
| has FilePathTransformer / Sed | 37% / 24% | 35% / 5% | 88% / 79% |
| OMEGA time (s) | 0.115 | 0.355 | 0.815 |

Within the attempted prefix, completion is strongly associated with rule size (82.5 against 225
NFA states) and with the absence of Shorthands/UrlTransformer. The not-yet-attempted units have
more modifiers than either attempted group, so the completion rate of the prefix (46 of 113 =
40.7%) should not be extrapolated to the rest. This table must be redone after the E2 merge
(WS-B3 dependency on A, B1, B2, C1, C2).

## Limits of this analysis

- Covariates are rule-level proxies; per-assignment automaton sizes exist only for units that
  reached E1/E2.
- "CommandLine atom" means an atom on the field `CommandLine` itself; ParentCommandLine atoms are
  not counted (ArgFuscator rewrites the child's command line).
- The E2 part uses A's records at the private checkout's commit; A's run was still extending
  them.
