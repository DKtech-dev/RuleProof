# Benchmarks

Every number in the README comes from this page. All runs used one laptop: Intel Core i5-12450H
(12 threads), 16 GB RAM, Fedora 45, CPython 3.13.17 and 3.12.16. Inputs are public and pinned:
SigmaHQ at `ddf1d4f8`, and the Nextron `evtx-baseline` v0.8.5 Win7 and Win10 Sysmon logs (see
[data provenance](data-provenance.md)). Commands are in [reproducing the results](reproduce.md).
The figures are rendered from [`assets/benchmarks.json`](assets/benchmarks.json) by
`scripts/render_figures.py`.

| Benchmark | Headline | Section |
|---|---|---|
| Whole SigmaHQ corpus | 3,164 rules in 70.4 s, 22 timeouts at 3 s per rule, 69 MB peak per worker | [E1](#corpus-e1-and-regression-events-e2) |
| SigmaHQ attack recordings | Matcher agrees with SigmaHQ CI on 442 of 447 counted cases, with 0 definitive disagreements | [E2](#corpus-e1-and-regression-events-e2) |
| Repairs on attack recordings | 0 of 69 proven repair candidates lost an attack detection | [E5](#repairs-on-real-attack-recordings-e5) |
| Repairs on benign telemetry (4 hosts) | Clean held-out, reviewed vs automatic: Win10 0 vs 127, Win11 36 vs 137 (drift, analysed), Server 2022 9 vs 96 | [E4](#repair) |
| Cross-host transfer | Automatic repairs moved between hosts: 4,862, 2,098, 1,851 and 306 new alerts. Reviewed recommendations: 1, 54, 15 and 5 | [E4](#second-host-and-cross-host-transfer) |
| Backend execution | SQLite and OpenSearch run pySigma queries on about 20,400 events. Every disagreement explained: value typing, case-sensitive mappings, Lucene regex anchoring, CIDR on keyword fields, Unicode folding | [E6](#backend-execution-e6), [E8](#opensearch-execution-e8) |
| Attack recordings (public) | Detected: 209 of 267 EVTX-ATTACK-SAMPLES and 111 of 117 OTRF recordings. 427 proven repair checks missed 0 of 4,029 caught attack events | [E7](#detection-on-public-attack-recordings-e7) |
| Certificates | 90.5% of corpus rules certifiable. Median proof 303 B, verified in 6 ms | [Certificates](#certificates) |
| Differential and fuzz harnesses | No counterexample and no accepted forged proof | [Harnesses](#differential-and-adversarial-harnesses) |
| SigmaHQ's own matcher (pySigma `sigma.matching`) | Agrees on 472 of 473 recorded regression events. Boundary differences are type-strict integers (402 rules) and a pySigma escaping defect (7 rules) | [E9](#agreement-with-sigmahqs-own-matcher-e9) |
| Compared with pySigma validators and sigma-cli | 0 of 4 planted semantic defects reported by either, 4 of 4 by RuleProof | [Conventional checkers](#conventional-checkers) |

Not measured: hosted CI runs, macOS and Windows, and Elasticsearch, Splunk or Sentinel execution.

## Methods and results

Same laptop: i5-12450H, 16 GB, Fedora 45. CPython 3.13.17 and 3.12.16. Pinned SigmaHQ
`ddf1d4f8`. All runs started from an idle machine unless stated.

### Tests

- Release candidate (final tree): 1,659 passed on CPython 3.11.18, 3.12.16, 3.13.17 and 3.14.9. On
  3.10.22, 1,639 passed and 3 pySigma-dependent suites were skipped by design (`xcheck` needs Python 3.11+).
- Lint: `ruff` defect rules (E9, F, B) clean on `src`, `tests`, `experiments` and `scripts`.
- Final harness pass on the restructured tree: scalar and indexed pipeline fuzz, regex fuzz, literal and
  wildcard certificate fuzz (42 certificates, 2,580 forged proofs rejected) and 1,000 malformed inputs,
  all with zero counterexamples or failures.
- Clean install: `uv build` produced the sdist and wheel. A fresh 3.12 environment installed the
  wheel offline from the local cache, and the README's quick-start commands ran against it with the
  documented exit codes. Under `python -I` it ran `--version`, certified and verified
  a v2 refutation, ran `repair` and loaded the bundled profiles.

### Differential and adversarial harnesses

| Harness | Inputs | Result |
|---|---|---|
| `harness/fuzz.py` (scalar) | 2,400 random rules × 1,368 events | 0 counterexamples. Seeds 1–4 reproduce earlier verdict counts exactly |
| `harness/fuzz.py ... indexed-values-v1` | 1,500 random rules × about 3,100 list-valued events | 0 counterexamples |
| `harness/certfuzz.py` (v1) | 1,800 random claims, both profiles | 317 certificates, all true. 22,710 forged proofs all rejected |
| `harness/certfuzz.py --wild` (v2) | 720 random wildcard and integer claims | 101 certificates, all true. 9,000 forged proofs all rejected |
| `harness/rxfuzz.py` | 2,800 regex and wildcard product queries (743 UNSAT claims) | 0 counterexamples. Seeds 11 and 12 reproduce earlier counts |
| `harness/parserfuzz.py` | 18,000 mutated rules, conditions, certificates and events | 0 unexpected exceptions, none over 5 s |

### Certificates

Coverage of the pinned corpus: 289 rules in the literal fragment and 2,576 more in the item
fragment, 2,865 of 3,164 (90.5%). Before schema v2 coverage was 289 (9.1%). Outside: modifiers
such as `re`, `cidr`, `windash` and comparisons (215), keyword lists (74), and others (10).
Stress test: each in-fragment rule was certified equivalent to a byte-identical copy and
verified. 2,761 certificates were produced and verified, and 104 exceeded a 10 s generation cap.

| | p50 | p95 | max |
|---|---|---|---|
| Generation | 0.012 s | 0.096 s | 9.8 s |
| Verification | 0.006 s | 0.014 s | 16.9 s |
| Certificate size | 303 B | 411 B | 23,396 B |

The stress test shares atoms between the two inputs, so it is easier than a real diff.
Certificates bind the Unicode database version (15.1.0 on 3.13, 15.0.0 on 3.12): verify with the
interpreter family that produced them.

### Corpus (E1) and regression events (E2)

| Measure | Performance work complete | 1.0.0rc1 |
|---|---|---|
| E1 wall / peak worker RSS | 69.5 s / 68 MB | 70.4 s / 69 MB |
| Check SAT / UNKNOWN | 3,125 / 38 | 3,125 / 38 |
| Exclusion timeouts at 3 s | 22 | 22 |
| Replayed branch / capability witnesses | 1,411 / 1,372 | 1,417 / 1,378 |
| Per-rule decided-status contradictions | | 0, with 0 verdict transitions |
| E2 agreement / undecided / solver timeouts | 442 of 447 / 5 / 5 | 442 of 447 / 5 / 5 |

On an idle machine the scalar path is unchanged by the release work.

### Repair

E4 (`experiments/exp_repair_review.py`, 5 workers, about 15.5 min per run) is described in
[repair review](guides/repair.md#goodware-study-e4). It ran on 33 load-bearing `EVADABLE_FREE` rules,
with one 600 s timeout.

| Run | Recommended | Analyst review | Abstain | Held-out new alerts on recommended | Notes |
|---|---|---|---|---|---|
| Legacy auto-accept | 26 accepted | n/a | n/a | 161 / 551 | 23 of 26 still FREE-evadable |
| Carve-out-all (first design) | 18 | 4 | 10 | 253 | Negative result, design rejected |
| Zero-validation-alert budget | 10 | 12 | 10 | 13 / 61 | Clean held-out. FREE exposure 230 → 161 |
| Final policy (bound ≤ 0.3), post-hoc | 1 | 21 | 10 | 0 / 0 | Exposure 3 → 1. The evidence rule was motivated by the previous row's test result |

For the final policy's 21 analyst-review cases, the least alerting beneficial candidates would
cost 90 held-out alerts over 480 suppressions and reduce FREE exposure from 525 to 278. They are
presented, not deployed.

#### Server host

Windows Server 2022 (1,393,959 records, 30,000 per EventID, 3 workers, 14.1 min): 59 load-bearing
rules (1 timeout). Legacy: 51 accepted, 96 of 1,488 held-out new alerts, and 2,098 of 9,901 on
Win10. Reviewed: 5 recommended, 9 of 1,715 held-out and 54 of 5,641 on Win10, with 32 analyst
review and 21 abstain.

#### Third host

Win11 client (1,725,047 records, 30,000 per EventID, 3 workers, 18.5 min): 62 load-bearing rules
(1 timeout). Legacy: 53 accepted, 137 of 1,946 held-out new alerts, and 1,851 of 9,727 on Win10.
Reviewed: 9 recommended, 36 of 1,667 held-out and 15 of 6,564 on Win10, with 26 analyst review
and 26 abstain. See [the repair guide](guides/repair.md#third-host-win11-client-clean-evaluation-with-a-failure)
for the drift analysis.

#### Second host and cross-host transfer

`win10-client` (749,437 Sysmon records, 30,000 per EventID): 68 load-bearing `EVADABLE_FREE`
rules, 1 timeout, about 19.4 min with 4 workers. The policy was fixed before this data was read.

| Run | Legacy accepted, held-out / cross-host new alerts | Reviewed recommended, held-out / cross-host new alerts | Analyst review / abstain |
|---|---|---|---|
| Win10 built, Win10 held-out, Win7 transfer | 59: 127 / 2,326 and 306 / 1,506 | 6: 0 / 758 and 5 / 744 | 33 / 28 |
| Win7 built, Win7 held-out, Win10 transfer | 26: 161 / 551 and 4,862 / 10,573 | 1: 0 / 0 and 1 / 35 | 21 / 10 |

Worker memory reached about 1.8–2.0 GB per worker with both pools loaded. Four workers used
about 7.4 GB, with some swap on the 16 GB laptop.

### Backend execution (E6)

`experiments/exp_xcheck_sqlite.py` converts every rule with pySigma's SQLite backend and executes
the query in SQLite over solver-generated boundary events. The events are witnesses, non-matches,
exclusion and identifier events, and their case mutations. It then compares each answer with the
reference matcher. `experiments/exp_xcheck_typed.py` repeats the run with NUMERIC column affinity.
Each run takes about 47 s with 5 workers. 117 rules were skipped (keywords or unsupported
predicates).

| Column typing | Rules tested | Rules with a disagreement (portable / unicode mode) | Events disagreeing |
|---|---|---|---|
| Text columns | 3,047 | 396 / 393 | 741 of 20,407 |
| Numeric affinity | 3,047 | 8 / 6 | 14 of 20,407 |

Every disagreement was classified. With text columns, 393 rules contain integer rule values:
pySigma emits `logtype=2000`, and SQLite does not equal the text `'2000'` to the integer `2000`.
A direct check returned 0 rows on a text column and 1 row with numeric affinity or integer
storage. The other 3 come from SQLite's `LIKE` and `NOCASE`, which fold only ASCII case, while
the reference folds Unicode (`µ`/`Μ`, `É`/`é`). With numeric affinity, 4 rules disagree because
SQLite rewrites numeric-looking text (`" 10."` becomes `10.0`), and 4 are the same Unicode
folding cases. No disagreement pointed to a translation or reference-semantics error. Both
classes are real deployment differences: how event values are typed, and which case folding the
backend uses.

### Repairs on real attack recordings (E5)

`experiments/exp_attack_preservation.py` takes SigmaHQ's `regression_data` (events recorded while
the technique ran) for every rule that has exclusions. It builds the telemetry-free repair
candidates, checks the three proofs, and replays the attack events.

| Measure | Result |
|---|---|
| Rules with regression data and exclusions | 128, with 1 timeout |
| Rules firing on their own attack events | 125 |
| Candidates built / proven | 70 / 69 |
| Proven candidates that stopped firing on any attack event | 0 |
| Wall time | 148 s, 3 workers |

### Detection on public attack recordings (E7)

`experiments/exp_attack_detection.py` replays every pinned SigmaHQ Windows rule over each
recording. Events are routed to rules by logsource the way SigmaHQ's Windows conventions do:
Sysmon event IDs to categories, PowerShell 4103/4104/400/600 to `ps_*` categories, and other
channels to services. Security 4688 is not routed to `process_creation`, because those rules use
Sysmon field names. For each firing rule with exclusions, it builds the telemetry-free repair
candidates, proves them, and replays the attack events the rule caught.

| Dataset | Recordings (routable) | Detected by ≥1 rule | Rules fired | Alerts | Proven repair checks | Attack events missed by a proven repair |
|---|---|---|---|---|---|---|
| EVTX-ATTACK-SAMPLES (278 EVTX, 37,364 events) | 278 (267) | 209 (78%) | 368 | 1,446 | 169 over 350 caught events | 0 |
| OTRF Security-Datasets, atomic Windows (155 archives, 788,932 events) | 155 (117) | 111 (95%) | 267 | 9,908 | 258 over 3,679 caught events | 0 |

1,855 (EVTX) and 4,639 (OTRF) rule-event evaluations were undecided by the matcher (unsupported constructs or event
shapes). They count as not detected. Detection rate measures SigmaHQ's coverage of these
recordings under the reference semantics. It is not a property of RuleProof, which is evaluating
the rules.

### OpenSearch execution (E8)

`experiments/exp_opensearch.py` uses OpenSearch 2.17.1 (Lucene 9.11.1) in a local container,
bound to `127.0.0.1` with the security plugin disabled and a 3 GB heap, through the pySigma
OpenSearch Lucene backend 2.0.3. It indexes the same boundary events as E6 and runs each rule's
query as a `query_string` filtered to that rule's events. Rules whose events use dotted field
names get their own index. One query (a hash list) exceeded 200 KB and was not run. A first
attempt with a 1 GB heap ran out of memory on that query.

| Mapping | Rules executed | Rules disagreeing | Events disagreeing |
|---|---|---|---|
| every string a `keyword` | 3,046 | 2,935 (96.4%) | 5,982 of 20,404 |
| `keyword` with a lowercase normalizer | 3,046 | 75 (2.5%) | 118 of 20,404 |

With plain `keyword` fields, Sigma's case-insensitive values meet case-sensitive terms: almost
every rule misses a case variant. With a lowercase normalizer the 75 remaining rules divide into
three classes. **72 use `|re`**: pySigma writes them as Lucene regular expressions, which must
match the whole term and do not treat `^`/`$` as anchors, while Sigma's `re` is an unanchored
search; the normalizer also makes case-sensitive regexes such as `/-D/` match `-d`. **2** are
the Unicode folding cases seen in SQLite. **1** is `cidr` on a `keyword` field (`10.0.0.0\/8` as a
literal string), which never matches a single address. That last one needs an `ip` mapping. The
regex and CIDR classes are translation or mapping gaps a deployment should know about.

### Agreement with SigmaHQ's own matcher (E9)

pySigma 2.1.2 ships SigmaHQ's own event matcher (`sigma.matching`), a fully independent Sigma
implementation. `experiments/exp_pysigma_matcher.py` runs it alongside RuleProof's matcher on every
rule, over the boundary events of E6 and over SigmaHQ's recorded regression events. It takes 45 s
with 4 workers.

| Event set | Rules compared | Events compared | Rules disagreeing | Events disagreeing |
|---|---|---|---|---|
| SigmaHQ regression recordings | 443 | 473 | 1 | 1 |
| Solver-generated boundary events | 3,153 | 20,948 | 414 | 786 |

Classification of the 414 rules:

- **402** contain integer or Boolean rule values. pySigma's matcher compares them type-strictly:
  checked directly, `F: 401` matches the integer `401` but not the text `'401'`, and `true` matches
  `True` but not `'true'`. RuleProof's reference semantics compares their text. This is a modelling
  choice, and it is the same effect as SQLite's text columns. The single regression disagreement is
  of this kind (`HasFullTrust: true`).
- **7** come from a **defect in pySigma's matcher**. For values without wildcards,
  `MatchCompiler._compile_string_match` compares against `str(value)`, the re-escaped
  representation (`'a\\*b'`), instead of the parsed literal (`a*b`). A rule value with an escaped
  `*`, `?` or `\` therefore matches the wrong string. pySigma's own parser and RuleProof agree on
  the literal. An affected SigmaHQ rule is *Hiding Files with Attrib.exe*. Not yet reported
  upstream.
- **2** use keywords: pySigma searches the serialized raw event, field names included, while the
  reference searches field values.
- **3** are null and empty-value, CIDR or base64 edge cases inside rules that also carry integer
  values.

### Conventional checkers

Five planted semantic defects in `examples/comparison`, checked with `experiments/exp_validator_comparison.py`
and with the current `sigma check`.

| | pySigma 2.2.0 validators | sigma-cli 4.1.0 with SigmaHQ validators 0.30.0 | RuleProof |
|---|---|---|---|
| Planted semantic defects found | 0 of 5 | 0 of 5 (only naming and metadata conventions reported) | 5 of 5 |
| Whole SigmaHQ corpus (sigma-cli 3.1.0, earlier run) | n/a | 88.1 s, 71 issues (58 escaped wildcards, 8 numbers as strings, 4 logsource, 1 ATT&CK tag) | 383 exclusions with a catalogued FREE evasion, 234 possible at FREE, 3 inert exclusions |

pySigma's SQLite backend converts all five fixtures, one of them silently to `Details=279`.
RuleProof reports the dead rule and the swallowed selection as UNSAT, the LOLBin exclusion as
`EVADABLE_FREE` with a witness, the ambiguous scalar as undetermined with the YAML 1.1 reading
stated, and the two inert selections as redundant identifiers. The two kinds of check are
complementary: `sigma check` enforces conventions, RuleProof reasons about what a rule can match.

### Not validated

Hosted GitHub Actions runs, macOS and Windows, Kali Linux (same Python stack, not executed),
and executing Elasticsearch, Splunk or Sentinel backends. OpenSearch is executed in [E8](#opensearch-execution-e8) as a
benchmark, not yet as a CLI adapter. Benign evidence covers four public Windows hosts (three clients
and one server) and no Linux hosts.

## 1.0.0rc2 validation

The experiments below follow the [preregistered protocol](benchmark-protocol.md). Their tables
are generated from the raw result files by `scripts/summarize_results.py` into
[validation results](validation-results.md).

### SigmaHQ history (E10)

Every edit to a rule file in SigmaHQ's history, classified by `diff`, compared with a structural
and a pySigma query baseline, cross-checked by Z3 and certified where the fragment allows. See
[validation results](validation-results.md#sigmahq-history-e10).

### Repository overlap (E11)

Duplicate and subsumed rules across the corpus, each certified where the fragment allows and
compared with SigmaHQ CI's own duplicate test. See
[validation results](validation-results.md#repository-overlap-e11).

### Metamorphic mutations (E12)

Mutations of real rules whose effect on detection follows from Sigma's semantics alone. See
[validation results](validation-results.md#metamorphic-mutations-e12).

### Redundant search identifiers (E13)

Selections that provably never change whether their rule matches, confirmed by Z3 and by
certificates. See [validation results](validation-results.md#redundant-search-identifiers-e13).

### Certificate coverage (E14)

Which rules a separate checker can certify, and at what cost. See
[validation results](validation-results.md#certificate-coverage-e14).
