<p align="center">
  <img src="docs/assets/banner.svg" alt="RuleProof: witnessed and certified assurance for Sigma detection rules" width="100%">
</p>

<p align="center">
  <a href="https://github.com/DKtech-dev/RuleProof/actions/workflows/verification.yml"><img alt="Verify RuleProof" src="https://github.com/DKtech-dev/RuleProof/actions/workflows/verification.yml/badge.svg"></a>
  <img alt="Python 3.10–3.14" src="https://img.shields.io/badge/python-3.10%E2%80%933.14-0f1f35?style=flat-square">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0f766e?style=flat-square">
  <img alt="Release 1.0.0rc3" src="https://img.shields.io/badge/release-1.0.0rc3-5a6b80?style=flat-square">
  <img alt="Runtime dependency: PyYAML only" src="https://img.shields.io/badge/runtime%20deps-PyYAML%20only-5a6b80?style=flat-square">
  <img alt="Runs offline" src="https://img.shields.io/badge/runs-offline-5a6b80?style=flat-square">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#what-it-found-in-public-rules">Findings in public rules</a> ·
  <a href="#results">Results</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="docs/report.md">Technical report</a> ·
  <a href="docs/README.md">Documentation</a>
</p>

---

Detection rules decide which attacker activity a security team ever sees, yet they are
reviewed with linters that check how a rule is written and with replay tests that only cover
the events someone happened to record. Neither can tell you that a rule can never fire, that an
edit quietly dropped a class of events nobody recorded, that two differently written rules are
the same rule, or that an exclusion can be satisfied by a standard user who controls a file name.

**RuleProof reasons about every event a Sigma rule can match**, under an explicit event model,
and backs each answer with evidence you can check:

| | Evidence | Meaning |
|---|---|---|
| <img src="https://img.shields.io/badge/-WITNESSED-a15c07?style=flat-square" alt="WITNESSED"> | a concrete event | built by the solver and replayed by a separately written matcher |
| <img src="https://img.shields.io/badge/-PROVEN-0f766e?style=flat-square" alt="PROVEN"> | an exact refutation | no event of the model satisfies the query |
| <img src="https://img.shields.io/badge/-CERTIFIED-0f766e?style=flat-square" alt="CERTIFIED"> | a portable proof | a small JSON certificate that a separate checker verifies, bound to the exact rule bytes |
| <img src="https://img.shields.io/badge/-UNDETERMINED-b42318?style=flat-square" alt="UNDETERMINED"> | the reason | an unsupported construct or an exhausted budget. Never reported as a pass |

## At a glance

| 3,164 | 120 | 0 | 0 |
|:---:|:---:|:---:|:---:|
| SigmaHQ rules checked for dead logic and exclusion evasion in 55 s on a laptop | proven subsumptions between SigmaHQ rules; SigmaHQ CI's duplicate check, which compares raw mappings, catches none of them | contradictions with a separately written oracle (own parser and SMT encoding) over 9,979 SigmaHQ rule edits, both directions | incorrect answers on the 794-item hidden RSAC benchmark (694 definitive, all correct) |

## What it answers

| Question | Command | You get |
|---|---|---|
| Can this rule fire at all? Does every selection matter? | `ruleproof check` | an event that fires, or a proof that none exists; selections proven to have no effect |
| Did this edit lose detections, add matches, or change nothing? | `ruleproof diff` · `review` | EQUIVALENT, BROADENED, NARROWED or CHANGED, with an example event per direction |
| Which rules duplicate, or sit entirely inside, other rules? | `ruleproof overlap` | proven duplicate, redundant and refinement pairs, optionally certified |
| Can a low-privilege attacker hide inside an exclusion? | `ruleproof exclusions` | the evading event and the lowest attacker level that can produce it |
| Is this false-positive fix safe, and worth the alerts it adds? | `ruleproof repair` | proofs that no detection is lost, defensive benefit, measured benign cost, a decision |
| What is the state of a whole rule set? | `ruleproof assure` | one JSON and offline HTML report, every finding labelled with its evidence |
| Can someone check a proof without trusting the solver? | `ruleproof certify` · `verify` | a certificate and a separate checker that never calls the solver |

## Quick start

```bash
git clone https://github.com/DKtech-dev/RuleProof.git && cd RuleProof
python -m venv .venv && .venv/bin/pip install -e '.[test,xcheck]'
```

```bash
.venv/bin/ruleproof check examples/comparison/inert_alternatives.yml
```

<p align="center"><img src="docs/assets/term-check.svg" alt="ruleproof check finds two selections that never affect the rule" width="860"></p>

```bash
.venv/bin/ruleproof overlap examples/overlap
```

<p align="center"><img src="docs/assets/term-overlap.svg" alt="ruleproof overlap finds a rewritten duplicate and a redundant rule" width="860"></p>

More examples:

```bash
.venv/bin/ruleproof exclusions examples/rule_vss.yml                 # evadable exclusion, with the event
.venv/bin/ruleproof diff examples/rule_v1.yml examples/rule_v2.yml   # what an edit did
.venv/bin/ruleproof repair examples/repair/raw_disk.yml --benign examples/repair/benign.jsonl
.venv/bin/ruleproof assure examples --html assurance.html --on-unknown report
```

In a detection repository:

```bash
ruleproof review --base origin/main --pathspec rules --sarif > ruleproof.sarif
ruleproof assure rules/ --jobs 8 --memory-mib 1024 --html assurance.html
ruleproof certify old.yml new.yml --claim subsumes > proof.json
ruleproof verify proof.json old.yml new.yml --claim subsumes
```

Exit codes: `0` clean, `1` finding, `2` usage error (invalid options, configuration or repository),
`3` the analysis could not finish (including an unsupported construct or an unreadable file). An
unfinished analysis never reads as a pass. Two commands differ: `repair` reports its decision in the
output and exits 0 or 3, and `verify` exits 3 for any rejected certificate.

### The assurance report

`ruleproof assure` writes a single offline HTML file: no external resources, a strict content
security policy, and every value from a rule escaped. Below, a real report over SigmaHQ's
Windows process-creation rules.

<p align="center"><img src="docs/assets/report.png" alt="RuleProof assurance report over SigmaHQ process-creation rules" width="900"></p>

## What it found in public rules

Run over the pinned SigmaHQ corpus, RuleProof found defects that the current `sigma check`
(sigma-cli 4.1.0 with the SigmaHQ validators) reports no issue for, checked on each cited rule.
Maintainer-ready write-ups, not yet submitted upstream, are in [docs/reports](docs/reports/).

- **A location filter that does nothing.** In *PUA - PingCastle Execution From Potentially
  Suspicious Parent*, the condition `1 of selection_parent_* and selection_parent_ext and
  selection_cli` lets the pattern match the required `selection_parent_ext` itself, so the two
  folder selections never change the result. Proven in both directions and confirmed by Z3.
- **A branch that cannot fire once deployed.** A macOS discovery rule names a selection
  `select_tree_execution|endswith`. pySigma 2.2.0 accepts it, drops the modifier and deploys
  `Image='/tree'`, an exact match that an installed `tree` binary such as `/usr/bin/tree` never
  satisfies. RuleProof refuses the rule and says why.
- **Selections and filters without effect.** In 13 rules, a selection or filter can be removed
  without changing any match, for example a filter fully covered by a broader one.
- **Rules inside other rules.** 120 proven subsumptions, 34 of them redundant: the narrower rule
  never raises an alert that a rule of equal or higher level does not also raise.
- **A defect in pySigma's own matcher.** Values with an escaped `*` or `?` are compared in their
  escaped form. Still present in pySigma 2.2.0.

## Results

Every figure comes from a run on one laptop (Intel Core i5-12450H, 16 GB RAM, Fedora) on public,
pinned data. Methods and raw numbers are in [benchmarks](docs/benchmarks.md); the 1.0.0rc2
experiments E10–E12 followed a [protocol](docs/benchmark-protocol.md) written before their confirmatory runs.

<p align="center"><img src="docs/assets/bench-history.svg" alt="Semantic verdicts for every detection edit in SigmaHQ history" width="900"></p>

**SigmaHQ's own history.** All 10,415 edits that changed a detection in SigmaHQ's history were
analysed, and 80.6% received a verdict (78.6% when edits to the logsource's `definition` text are
scored as rc2 did); most of the rest changed the logsource, which needs field mapping to compare,
or have a version that pySigma itself rejects. A text or query diff only says that something
changed; RuleProof says whether detections were lost, gained or neither, with an example event for
each direction, and certifies the verdict where the proof fragment allows. Every number of the
confirmatory runs, with its protocol and deviations, is in
[confirmatory validation results](docs/validation-confirmatory.md). The figure shows the 1.0.0rc2
run.

<p align="center"><img src="docs/assets/bench-certificates.svg" alt="Certificate coverage of the corpus" width="760"></p>

**Proofs anyone can check.** For most SigmaHQ rules, a refutation can be exported as a certificate
and verified by a separate checker that never calls the solver.

<p align="center"><img src="docs/assets/bench-corpus.svg" alt="Corpus analysis time" width="760"></p>

<p align="center"><img src="docs/assets/bench-repair.svg" alt="Benign alerts added by repairs" width="900"></p>

**Repairs without the pager storm.** Narrowing an exclusion to the values one host produced looks
safe on that host. Moved from Win7 to Win10, such repairs turned 4,862 of 10,573 benign
suppressions into alerts. RuleProof proves each candidate keeps every detection, scores how many
known-abusable programs can still slip through, and recommends only what validation telemetry
supports, reporting the held-out cost separately. It is not perfect: on Win11, recommendations silent on validation still alerted 36
times later in the day, which is why approval stays with a person ([analysis](docs/guides/repair.md)).

<p align="center"><img src="docs/assets/bench-detection.svg" alt="Detection on public attack recordings" width="760"></p>

**Real attacks.** The pinned Windows rules fire on 209 of 267 EVTX-ATTACK-SAMPLES recordings and
111 of 117 OTRF recordings that carry routable Windows events (OTRF alone holds 788,932 events). Proven
repairs were replayed on the 4,029 attack events their rules had caught, and none was missed. On
SigmaHQ's regression recordings the matcher agrees with SigmaHQ's expected counts in 442 of 447
cases and with pySigma's own matcher on 472 of 473 events.

<p align="center"><img src="docs/assets/bench-backend.svg" alt="Backend agreement" width="760"></p>

**Real backends.** pySigma queries were executed in SQLite and OpenSearch on about 20,400
boundary events, and every disagreement with the reference matcher was traced to what a
deployment silently depends on: value typing, case normalisation of keyword fields, whole-term
Lucene regex, CIDR on keyword fields, Unicode case folding and SQLite's numeric affinity.

## Compared with the usual checks

Five planted defects ([experiment](experiments/exp_validator_comparison.py)):

| Defect | pySigma 2.2.0 validators | `sigma check` + SigmaHQ validators | RuleProof |
|---|---|---|---|
| Two `Image` values that can never both hold | no issue | conventions only | `UNSAT`: dead rule |
| A filter that swallows the whole selection | no issue | conventions only | `UNSAT`, with the swallowing event |
| An exclusion on a LOLBin parent | no issue | conventions only | `EVADABLE_FREE`, with the evading event |
| Unquoted `0427` (octal 279 in YAML 1.1) | converted to `Details=279` | conventions only | refused as ambiguous |
| A `selection_*` pattern that makes two selections inert | no issue | conventions only | two redundant identifiers, proven |

[RSigma](https://rsigma.io/) adds broad linting, fast runtime evaluation and example-driven
tuning; from its documentation and source, it does not reason about satisfiability, equivalence
or subsumption. The tools answer different questions and work well together
([competitive analysis](docs/competitive-analysis.md)).

## How it works

<p align="center"><img src="docs/assets/architecture.svg" alt="RuleProof architecture" width="900"></p>

A rule compiles to a Boolean formula over field predicates. A purpose-built decision procedure
(Boolean search with per-field theories: presence, exact decimals, and regular languages decided
over a lazily determinised automaton product) either finds an event or refutes the formula.
Neither answer is trusted on its own: events are replayed by an independent matcher, and
refutations can be exported as certificates for a checker with its own automata. Details:
[architecture](docs/concepts/architecture.md), [algorithms](docs/concepts/algorithms.md),
[certificates](docs/guides/certificates.md), [support matrix](docs/concepts/support-matrix.md).

### In CI

<p align="center"><img src="docs/assets/review-flow.svg" alt="Pull-request review flow" width="900"></p>

A composite GitHub Action, a policy file and pre-commit hooks are included; see the
[CI guide](docs/guides/ci.md).

## What the results mean, and what they don't

- Results describe the [reference semantics](docs/concepts/semantics.md): flat events with one
  value per field by default, or value sets with `--semantic-profile indexed-values-v1`. They are
  not a statement about a particular SIEM; `xcheck` tests SQLite deployment.
- Exclusion findings depend on a [threat profile](docs/concepts/threat-model.md). A curated
  catalogue produces example evasions; only a stated capability bound can show a level is safe.
- A witness is a synthetic event. It shows what the rule logic allows, not that a given tool can
  carry out an attack.
- Benign alert measurements describe the hosts measured. A finite sample never promises zero
  future false positives.
- Not modelled: correlation rules, external filters, timeframes, `fieldref`, `expand`, `neq`, IPv6
  CIDR, regex outside the supported fragment, nested objects, YAML values that YAML 1.1 reads
  differently, and processing pipelines beyond field renaming. These come back as
  UNDETERMINED ([limitations](docs/concepts/limitations.md), [release scope](docs/release.md)).

## Documentation

| | |
|---|---|
| [Technical report](docs/report.md) | Problem, models, algorithms, certificates, evaluation and limits in one document |
| [Benchmarks](docs/benchmarks.md) · [validation results](docs/validation-results.md) | Every measurement, its method and its limits |
| [Release scope](docs/release.md) | What is stable, experimental, unsupported and deferred |
| [Repair guide](docs/guides/repair.md) · [Rule-set assurance](docs/guides/assurance.md) · [CI guide](docs/guides/ci.md) | Using RuleProof day to day |
| [Semantics](docs/concepts/semantics.md) · [Threat model](docs/concepts/threat-model.md) · [Support matrix](docs/concepts/support-matrix.md) | What a result means |
| [Reproducing the results](docs/reproduce.md) | Commands, pinned inputs and data provenance |
| [Audit records](docs/history/) | Every defect found by adversarial review, with its fix |

## Citing

See [CITATION.cff](CITATION.cff).

## License

MIT. See [LICENSE](LICENSE).
