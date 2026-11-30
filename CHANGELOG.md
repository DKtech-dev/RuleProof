# Changelog

## 1.0.0rc2

Second release candidate: an adversarial audit, three new analyses, wider certificates,
experiments on SigmaHQ's history under a protocol written before their confirmatory runs, and
reproducible release builds. See [docs/history/audit-1.0.0rc2.md](docs/history/audit-1.0.0rc2.md).

**New**
- `ruleproof overlap`: semantic duplicate, redundant and refinement rules across a repository,
  proven by refutation and optionally certified (SARIF `RP007`).
- Redundant search identifiers in `check`: selections and filters that can be removed without
  changing any match (SARIF `RP008`). Found in 13 SigmaHQ rules, including one whose location
  selections are void because a `selection_parent_*` pattern also matches a required selection.
- `ruleproof assure`: one versioned JSON report and an offline HTML report over a rule set,
  with an evidence label (PROVEN, CERTIFIED, WITNESSED, POSSIBLE, UNDETERMINED) on every
  finding.
- `diff` and `review` report the change of the detection logic when only the logsource
  declaration changed; the verdict stays undetermined.
- Certificates cover `windash`, `base64`, `base64offset`, `wide` and `utf16` values.
- `scripts/release.py` builds byte-identical sdist and wheel twice, with SHA256SUMS, a
  CycloneDX SBOM and a provenance record. `scripts/check_claims.py` checks the evidence index.

**Fixed**
- Critical: Sigma rule collections (`action: global`, `reset`, `repeat`) were analysed one
  document at a time, which could report a false dead rule. They are now merged exactly as
  pySigma does.
- Conditions pySigma rejects (`AND` in upper case, `2 of`) received verdicts; they are now
  unsupported.
- Certificate checking could exhaust memory on a hostile proof and exit 1, and `verify()` had no
  deadline of its own off the main thread; both now have work and time budgets.
- `overlap` and `assure` could report a clean or proven result when a Sigma filter document, an
  unsupported rule, or an incomplete analysis was involved.
- A plain YAML mapping key that YAML 1.1 reads differently (`010`, `yes`) was accepted.
- A policy file overrode options given explicitly with their default value; `review` ignored
  undetermined exclusion analysis; an event bomb exited with the findings code; `repair` exited
  0 on unparsable rules; line breaks in titles could forge output lines; and further smaller
  defects listed in the audit record.

**Faster**
- Certificate emptiness checks prune monotonically, and the checker reuses emptiness results
  within one proof: 88.1% of decided verdicts on SigmaHQ's history edits now carry a verified
  certificate.
- `overlap` keeps matcher patterns cached: about 3.5 times faster; the whole corpus takes 72 s.
- The whole-corpus sweep takes 37.6 s instead of 70.4 s, with 10 exclusion timeouts instead of 22.
  Peak worker memory rose from 69 MB to 216 MB.

## 1.0.0rc1

First release candidate. See the [release scope](docs/release.md) for what is stable.

**New**
- `ruleproof repair`: several repair candidates, each proven to keep every detection and to
  alert only on events the original rule excluded. Candidates are scored on catalogue exposure
  and on benign impact over time-ordered train, validation and test splits. A budgeted decision
  is made, and nothing is written without `--accept`.
- Certificate format v2 with an independent wildcard-automata checker. Corpus coverage rose from
  9% to 90% of SigmaHQ rules. Accepted repairs ship with a preservation certificate.
- `ruleproof review` flags pull requests that introduce a low-capability exclusion evasion
  (SARIF `RP006`), and reads a YAML policy file.
- A composite GitHub Action, an example workflow and policy, and `ruleproof-exclusions` for
  pre-commit.
- `indexed-values-v1` semantic profile for multi-valued fields; literal certificates; Git review
  in isolated workers; SQLite execution with field-mapping pipelines.
- `--jobs` and `--memory-mib` for `check`, `exclusions` and `repair`: isolated workers with memory
  caps, per-file hard deadlines and crash containment.
- Tested on CPython 3.10 to 3.14. The `xcheck` extra requires Python 3.11+ (pySigma 2.x).
- The source distribution includes the tests, examples, experiments and documentation, so the
  suite and the benchmarks can be run from it.

**Fixed**
- Threat profiles could certify `RESISTS_UNPRIV` for exclusions that standard users can reach.
  Profiles now separate a witness catalogue from a capability bound.
- The replay matcher's cache confused `1.0` and `1.00`.
- Unquoted values that YAML 1.1 reads differently (for example `00000429`, `010` and `yes`) were
  silently reinterpreted. They are now preserved or flagged.
- A deeply nested event line crashed the CLI. Rule titles could inject terminal escape sequences.

**Benchmarks**
- Public attack recordings (EVTX-ATTACK-SAMPLES, OTRF Security-Datasets), three public goodware
  hosts, SQLite and OpenSearch execution, certificate coverage, and pySigma and sigma-cli
  comparisons. See [docs/benchmarks.md](docs/benchmarks.md).

**Faster**
- The full SigmaHQ corpus runs in 70 s instead of 204 s, with 22 timeouts instead of 218 and peak
  memory of 69 MB instead of 239 MB. Per-rule results are identical.

## 0.1.0

Initial working release: exact solver for Sigma field predicates, independent matcher,
`check`, `exclusions`, `diff`, `harden`, SQLite cross-check, text, JSON and SARIF output.
