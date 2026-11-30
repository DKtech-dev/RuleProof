# Benchmark protocol (1.0.0rc2)

Written on 2026-11-30, before the confirmatory runs of experiments E10 and E11 (E12 was added
before its own confirmatory run). The development history that recorded this order was not
published; the ordering is stated here, not demonstrable from this repository's commits. Earlier experiments (E1–E9)
follow the protocols recorded in [benchmarks](benchmarks.md) and in the
[1.0.0rc1 audit record](history/audit-1.0.0rc1.md).

## Development and confirmatory evidence

- The certificate pruning change was developed on the first 1,500 SigmaHQ history pairs
  (development evidence). The confirmatory E10 run covers every pair. The same 1,500 pairs are
  inside it, so E10's certificate coverage is reported on all pairs and separately on the pairs
  after the first 1,500.
- The overlap speed-up was developed on `rules/windows/process_creation`. E11 runs on the whole
  corpus. Its findings were compared before and after the speed-up and are identical.
- No analysis code was tuned on E10 or E11 verdicts.

## Inputs

| Input | Version |
|---|---|
| SigmaHQ rules and history | `SigmaHQ/sigma` at `ddf1d4f87fd283513ac1dbf7e178c8a4064047df` (2026-11-28), full non-shallow history (16,978 commits) |
| pySigma | 2.x from the `xcheck` extra (version recorded in the result file environment) |
| Z3 | from the `test` extra |
| Machine | Intel Core i5-12450H (4 P + 4 E cores, 12 threads), 16 GB RAM, Fedora Linux, CPython 3.13 |

## E10: semantic review of SigmaHQ's own rule history

**Unit:** a distinct (old blob, new blob) pair from a non-merge commit that modified (or renamed and
modified) a `.yml` file under `rules*/` or `deprecated/`. Duplicate pairs (cherry-picks) are counted
once. Pairs are not independent: one rule can change many times. Results are therefore also
reported per rule, and no confidence interval is computed over pairs.

**Outcomes per pair:** unparsable, multi-document, metadata-only (the parsed `detection` and
`logsource` are equal), or detection-changed. For detection-changed pairs: RuleProof's `diff`
verdict with a 5-second budget per pair; pySigma SQLite conversion of both versions (same query,
different query, or conversion error); a Z3 check of every UNSAT direction; and a certificate
export with a 30-second limit, verified by the separate checker.

**Hypotheses and success conditions:**

1. *Soundness:* no EQUIVALENT, BROADENED or NARROWED verdict is contradicted by Z3 (`sat` where
   RuleProof says UNSAT) or by a rejected certificate. Every SAT direction carries a witness the
   independent matcher replays. Success means zero contradictions. One contradiction blocks the
   release until explained.
2. *Decision coverage:* RuleProof reaches a verdict other than UNDETERMINED for at least 80% of
   detection-changed pairs. Every UNDETERMINED pair is reported with its reason.
3. *Information beyond the conventional baselines:* report, for detection-changed pairs, how many
   the structural baseline (B2) and the query baseline (B3) flag as changed without a direction,
   and how many RuleProof classifies as EQUIVALENT, BROADENED (nothing lost) or NARROWED/CHANGED
   (detections lost, with an example event). No success threshold: this is descriptive.
4. *Certificate coverage:* report the share of EQUIVALENT, BROADENED and NARROWED verdicts with a
   verified certificate. Target 80%, with zero certificates rejected.

**Limits stated in advance:** a NARROWED verdict means detections were lost under the semantic
profile. It does not mean the change was a mistake: most narrowing in SigmaHQ is deliberate
false-positive tuning. Intent is not inferred.

## E11: repository-wide overlap

**Unit:** an ordered pair of rules in the same logsource scope of the pinned corpus.

**Hypotheses and success conditions:**

1. *Soundness:* every reported subsumption gets a verified certificate or a stated reason, and
   no certificate is rejected.
2. *Beyond the conventional baseline:* SigmaHQ CI's `test_duplicate_detections` compares raw
   `detection` and `logsource` mappings. Count how many E11 findings that comparison would catch.
3. *Manual review:* the author reads a random sample of 10 findings (seed 11) and
   records whether the subsumption is genuine and what it means operationally. This is not an
   external human review.

## Reporting rules

- Every metric is stated with its numerator, denominator and eligibility.
- Undetermined outcomes are reported, never dropped.
- A finite count of zero violations is not reported as proof that violations are impossible.

## E12: metamorphic testing of semantic diff (added before its confirmatory run)

**Unit:** one mutation of one supported SigmaHQ rule (seed 12, every supported rule). The
mutation operators and the expected verdict sets follow from Sigma's semantics alone (see
`experiments/exp_mutations.py`): adding a value to an OR list of a positive selection cannot
lose a detection, removing one or adding a field condition cannot add a match, and reordering,
renaming or duplicating a value cannot change the matched events.

**Hypothesis:** zero verdicts outside the expected set. UNDETERMINED is reported separately.
A development run on 150 rules (659 mutations) found none; that run is development evidence.

**Limit:** the oracle checks the direction, not the full verdict. A wrong EQUIVALENT inside an
expected set (for example, for an added value that is not redundant) is not detected. The
witness replay and the Z3 cross-check in E10 cover that case.
