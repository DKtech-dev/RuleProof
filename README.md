<h1 align="center">RuleProof</h1>

<p align="center"><b>Find the Sigma rules that can't fire, the edits that quietly lose coverage, and the exclusions an attacker can hide behind, with a concrete event or a checkable proof for every answer.</b></p>

<p align="center">
  <img alt="Python 3.10–3.14" src="https://img.shields.io/badge/python-3.10%E2%80%933.14-3776ab">
  <img alt="Tests" src="https://img.shields.io/badge/tests-1%2C659%20passing-1a7f37">
  <img alt="Corpus" src="https://img.shields.io/badge/SigmaHQ%20corpus-3%2C164%20rules%20in%2070%20s-0969da">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-59636e">
  <img alt="Status" src="https://img.shields.io/badge/release-1.0.0rc2-9a6700">
</p>

---

Detection content is code, but it rarely gets code-grade assurance. A linter checks how a rule
is written. A replay test checks the events you happen to have. Neither tells you that a new
filter swallowed half the rule, that an exclusion lets a standard user hide behind
`explorer.exe`, or that a "fix" for false positives will page your analysts on another host.

RuleProof reasons about **every event a rule can match** under a stated event model, and
backs each answer with evidence:

- **A witness:** a concrete event, replayed through a separate matcher, that shows the finding.
- **A proof:** an exact refutation that you can export as a small certificate and check with
  an independent verifier, bound to the exact bytes of your rule files.
- **UNKNOWN, with the reason:** when a rule uses something RuleProof does not model. It never
  guesses.

<p align="center"><img src="docs/assets/architecture.svg" alt="RuleProof architecture" width="860"></p>

## What it answers

| Question | Command | You get |
|---|---|---|
| Can this rule ever fire? Is any part of it dead or without effect? | `ruleproof check` | an event that fires, or a proof that none exists; selections proven never to change the result |
| Did this edit lose detections or add matches? | `ruleproof diff` · `ruleproof review` | an example event for each direction |
| Can a low-privilege attacker hide inside an exclusion? | `ruleproof exclusions` | the evading event and the lowest attacker level that can produce it |
| Does this pull request introduce such a hole? | `ruleproof review` (SARIF) | an annotation with the new evasion event |
| Is this repair safe, and worth the alerts it adds? | `ruleproof repair` | three proofs, defensive benefit, measured benign cost and a decision |
| Which rules duplicate or are swallowed by other rules? | `ruleproof overlap` | proven duplicate, redundant and refinement pairs, optionally certified |
| What is the state of the whole rule set, and how sure is each answer? | `ruleproof assure` | one JSON and offline HTML report, each finding labelled PROVEN, CERTIFIED, WITNESSED, POSSIBLE or UNDETERMINED |
| Can someone verify the proof without trusting RuleProof? | `ruleproof certify` · `verify` | a JSON proof plus an independent checker |

<p align="center"><img src="docs/assets/term-exclusions.svg" alt="ruleproof exclusions output" width="820"></p>

## Quick start

```bash
git clone <this repository> ruleproof && cd ruleproof
python -m venv .venv && .venv/bin/pip install -e '.[test,xcheck]'

.venv/bin/ruleproof check examples/comparison/dead_rule.yml
.venv/bin/ruleproof check examples/comparison/inert_alternatives.yml
.venv/bin/ruleproof overlap examples/overlap
.venv/bin/ruleproof assure examples --html assurance.html --on-unknown report
.venv/bin/ruleproof exclusions examples/rule_vss.yml
.venv/bin/ruleproof diff examples/rule_v1.yml examples/rule_v2.yml
.venv/bin/ruleproof repair examples/repair/raw_disk.yml --benign examples/repair/benign.jsonl
```

In your own repository:

```bash
ruleproof review --base origin/main --pathspec rules --sarif > ruleproof.sarif
ruleproof exclusions rules/ --jobs 8 --memory-mib 1024 --sarif > exclusions.sarif
ruleproof certify old.yml new.yml --claim subsumes > proof.json
ruleproof verify proof.json old.yml new.yml --claim subsumes
```

Exit codes are the same everywhere: `0` clean, `1` finding, `2` bad input, `3` the analysis
could not finish. An unfinished analysis never reads as a pass.

## Results

All numbers come from runs on one laptop (Intel i5-12450H, 16 GB RAM, Fedora). They use the
pinned public SigmaHQ corpus and public benign Windows telemetry. Method and raw figures are in
[docs/benchmarks.md](docs/benchmarks.md).

<p align="center"><img src="docs/assets/bench-corpus.svg" alt="Corpus analysis time" width="760"></p>

The whole SigmaHQ corpus (3,164 rules, including satisfiability and exclusion analysis) runs in
about 70 seconds on five cores. The engine this project started from took 204 seconds and
timed out on ten times as many rules. Per-rule comparisons between versions found no changed
verdict.

<p align="center"><img src="docs/assets/bench-repair.svg" alt="Benign alerts added by repairs" width="900"></p>

**Repairs without the pager storm.** Narrowing an exclusion to the values one machine produced
looks safe on that machine. It isn't elsewhere: moved from a Win7 host to a Win10 host, such
repairs turned 4,862 of 10,573 benign suppressions into alerts. RuleProof's review proves each
candidate keeps every detection, scores it on how many known-abusable programs can still slip
through, and recommends only what held-out telemetry supports. Everything else goes to an
analyst with its costs shown. On four public Windows hosts (three clients and a server) it recommended
far fewer repairs and added far fewer alerts. It is not perfect: on Win11, four recommendations that were silent on
hundreds of validation events still alerted 36 times later in the day, because benign activity
drifts. That is why approval always stays with a person ([analysis](docs/guides/repair.md)). The
Win7 figure marked \* is post-hoc; the others are clean held-out tests.

<p align="center"><img src="docs/assets/bench-detection.svg" alt="Detection on public attack recordings" width="760"></p>

**Real attacks.** The pinned SigmaHQ Windows rules were replayed over two public attack corpora:
EVTX-ATTACK-SAMPLES (278 recordings) and OTRF Security-Datasets (155 recordings, 788,932 events).
At least one rule fires on 209 of 267 and 111 of 117 recordings that carry routable Windows events.
Each proven repair was then replayed on the attack events its rule had caught: 427 checks, 4,029
attack events, **none missed**. On SigmaHQ's own regression recordings the matcher agrees with
SigmaHQ's expected counts in 442 of 447 cases, and with SigmaHQ's own pySigma matching engine on
472 of 473 events. Running both matchers on adversarial boundary events also exposed a bug in
pySigma's matcher: values with an escaped `*`, `?` or `\` are compared in their escaped form
([E9](docs/benchmarks.md#agreement-with-sigmahqs-own-matcher-e9)).

<p align="center"><img src="docs/assets/bench-backend.svg" alt="Backend agreement" width="780"></p>

**Real backends.** pySigma's queries were executed in SQLite and in a local OpenSearch 2.17
container, on the same 20,400 solver-generated boundary events, and every disagreement with
RuleProof's reference matcher was traced to its cause. The results show what a deployment
silently depends on:

- how event values are typed;
- whether `keyword` fields are case-normalized;
- the fact that Lucene regular expressions match whole terms while Sigma's `re` searches;
- the fact that `cidr` needs an `ip` mapping.

<p align="center"><img src="docs/assets/bench-certificates.svg" alt="Certificate coverage" width="760"></p>

### Found in public rules

Run over the pinned SigmaHQ corpus, RuleProof found defects that the current `sigma check`
(sigma-cli 4.1.0 with the SigmaHQ validators) does not report. Maintainer-ready drafts are in
[docs/reports](docs/reports/); nothing has been submitted upstream yet.

- **A void location filter.** In *PUA - PingCastle Execution From Potentially Suspicious Parent*
  the condition `1 of selection_parent_* and selection_parent_ext and selection_cli` lets the
  pattern match the required `selection_parent_ext` itself, so the two folder selections never
  change the result: proven by refutation and confirmed by Z3.
- **A branch that cannot fire when deployed.** A macOS discovery rule names a selection
  `select_tree_execution|endswith`. pySigma 2.2.0 accepts it, drops the modifier and deploys
  `Image='/tree'`, an exact match no real path satisfies. RuleProof refuses the rule and says why.
- **Selections and filters without effect.** 18 search identifiers in 14 rules provably never
  change whether their rule matches, for example a filter fully covered by a broader one.
- **Rules inside other rules.** 117 proven subsumptions, 33 of them redundant: the narrower rule
  never raises an alert that a rule of equal or higher level does not also raise. SigmaHQ CI's
  own duplicate test finds none of them, because it compares the YAML, not the meaning.
- **A bug in pySigma's matcher.** Values with an escaped `*`, `?` or `\` are compared in their
  escaped form. Still present in pySigma 2.2.0.

### Compared with the usual checks

Five planted defects, checked with pySigma 2.2.0's built-in validators and with sigma-cli
4.1.0 plus the SigmaHQ validators 0.30.0 ([experiment](experiments/exp_validator_comparison.py)).
The SigmaHQ validators report only naming and metadata conventions (filename, title case,
author, date) on all five.

| Defect | pySigma validators | `sigma check` + SigmaHQ validators | RuleProof |
|---|---|---|---|
| Two `Image` values that can never both hold | no issue | conventions only | `UNSAT`: dead rule |
| A filter that swallows the whole selection | no issue | conventions only | `UNSAT`, with the swallowing event |
| An exclusion on a LOLBin parent | no issue | conventions only | `EVADABLE_FREE`, with the evading event |
| Unquoted `0427` (octal 279 in YAML 1.1) | converted to `Details=279` | conventions only | refused as ambiguous |
| A `selection_*` pattern that makes two selections inert | no issue | conventions only | two redundant identifiers, proven |

The strongest open-source Sigma toolkit, [RSigma](https://rsigma.io/), adds 102 lint checks, fast
runtime evaluation and example-driven tuning; from its documentation and source it performs no
satisfiability, equivalence or subsumption reasoning (it was not executed here). The tools answer
different questions, so use them together ([competitive analysis](docs/competitive-analysis.md)).

## In CI

<p align="center"><img src="docs/assets/review-flow.svg" alt="Pull-request review flow" width="860"></p>

A composite GitHub Action, a policy file and pre-commit hooks are included. See the
[CI guide](docs/guides/ci.md).

## What the results mean, and what they don't

- Results describe the [reference semantics](docs/concepts/semantics.md): flat events with one
  value per field by default, or independent value sets with `--semantic-profile indexed-values-v1`.
  They are not a statement about any particular SIEM.
- Exclusion findings depend on a [threat profile](docs/concepts/threat-model.md). A curated
  catalogue produces example evasions. A stated capability bound is the only basis for
  claiming a level is safe.
- A witness is a synthetic event. It shows that an exclusion can be reached, not that a given
  tool can carry out the attack.
- Benign alert measurements describe the hosts they came from. A finite sample never promises
  zero future false positives.
- Not modelled yet: correlation rules, `fieldref`, `neq`, IPv6 CIDR, regex features outside the
  supported fragment, and processing pipelines beyond field renaming. These come back as
  UNKNOWN. See [limitations](docs/concepts/limitations.md) and the [release scope](docs/release.md).

## Documentation

| | |
|---|---|
| [Release scope](docs/release.md) | What is stable, experimental, unsupported and deferred |
| [Benchmarks](docs/benchmarks.md) | Every measurement, its method and its limits |
| [Repair guide](docs/guides/repair.md) | Candidates, proofs, defensive benefit, decisions |
| [Certificates](docs/guides/certificates.md) | Proof formats, the independent checker, trust base |
| [CI guide](docs/guides/ci.md) | Pull-request review, policy file, GitHub Action, pre-commit |
| [Semantics](docs/concepts/semantics.md) · [Threat model](docs/concepts/threat-model.md) · [Architecture](docs/concepts/architecture.md) | How it works |
| [Reproducing the results](docs/reproduce.md) | Commands, pinned inputs and data provenance |
| [Project history](docs/history/) | Engineering log and the independent reviews |

## License

MIT. See [LICENSE](LICENSE).
