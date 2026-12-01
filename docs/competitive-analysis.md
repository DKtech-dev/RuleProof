# Competitive analysis

Surveyed 2026-11-30 from primary sources (documentation, release pages and source code read
without being executed). Versions are those current on that date. Where a capability was not
confirmed in source or documentation it is marked unverified.

## Summary

One other tool decides a property of Sigma rules over all events:
[sigma-blindspot](https://github.com/AbrASM1/sigma-blindspot) (Z3 prover added October 2026) proves
that a rule contradicts itself (`RULE_UNSAT`) or that top-level OR branches can never fire
(`PARTIAL`) for Windows Sysmon categories, and confirms its Z3 example events with a Sysmon
emulator and a Sigma evaluator before reporting them. It does not cover regular expressions,
CIDR, numeric comparisons, `cased` or keywords, and it has no edit comparison, subsumption,
exclusion analysis or certificates. (An earlier version of this page, written before that prover
was located, said no tool decided anything over all events; that was wrong.)

No surveyed tool or paper decides the relation between two Sigma rules or two versions of one
rule over all events (equivalence, broadening, narrowing, subsumption), evaluates exclusion
evasion against an attacker model, proves repairs over the whole event space, or emits
independently checkable certificates for these relations. The closest scientific analogue is
outside detection engineering: Zelkova (Backes et al., FMCAD 2018) classifies AWS access
policies as equivalent, more or less permissive, or incomparable with an automata-based string
solver, and its successors for Cedar add machine-checked encodings. RuleProof applies the same
kind of semantic comparison to Sigma rules and their history. A recorded comparison with
sigma-blindspot on the same rules is in [docs/evidence](evidence/e17-sigma-blindspot.json).

Several things RuleProof does are covered well, and often better, by existing tools: syntax and
convention linting (RSigma, pySigma validators, SigmaHQ CI), fast runtime matching on EVTX and
JSON (RSigma, Chainsaw, Hayabusa, Zircolite, pySigma `sigma.matching`, `sigma match`), replay of
regression and benign events in CI (SigmaHQ CI, RSigma `rule backtest`), example-driven
exclusion tuning (RSigma `rule tune`), and real backend execution (Splunk contentctl, Zircolite).
RuleProof complements these rather than replacing them.

## The strongest existing tool: RSigma

[RSigma](https://rsigma.io/) 0.28.0 (2026-11-24, MIT, Rust, maintained by Timescale):

- `rule lint`: 102 checks from Sigma v2.1.0 ([lint rules](https://rsigma.io/reference/lint-rules/)), all
  syntactic or structural. No satisfiability check was found in the parser or IR sources; the IR
  pass `eliminate_dead_detections` removes detections the condition never references.
- `engine eval` / `engine daemon`: runtime evaluation including all correlation types and
  filter rules, on JSON, syslog, CEF, EVTX and OTLP input. Its published corpus benchmark reports
  about 19k–106k events/s on one core for offline evaluation
  ([BENCHMARKS.md](https://github.com/timescale/rsigma/blob/main/BENCHMARKS.md)).
- `rule test` and `rule backtest`: replay of hand-written exemplars and event folders against
  expected match counts.
- `rule tune` ([guide](https://rsigma.io/guide/rule-tuning/)): builds a filter from labelled
  false-positive and true-positive events and checks with the evaluator that every supplied true
  positive still fires. The guarantee is over the supplied events; whether an attacker could
  satisfy the benign pattern is left to human review.
- `ruleset diff` and `pipeline diff`: lockfile field changes and a text diff of the processed AST.
  Neither compares what two rules match.
- `rule hygiene`: "broken-fields" flags rules whose fields never appear in observed telemetry, a
  data-driven rather than logical notion of a rule that cannot fire.
- CI through [rsigma-action](https://github.com/timescale/rsigma-action): annotations and a PR
  comment. No SARIF output was found.

## Capability matrix

Y = yes, P = partial, N = no, U = unverified. Evidence links are in the sections above and below.

| Tool | Lint | Runtime matching | Static satisfiability | Semantic diff | Subsumption / duplicates | Exclusion evasion | Repair | Proof certificates | Backend execution |
|---|---|---|---|---|---|---|---|---|---|
| RSigma 0.28.0 | Y | Y | N | P (lockfile, AST text) | P (tags, references) | N | P (over supplied events) | N | P (developer tests only) |
| pySigma 2.2.0 | Y | Y (`sigma.matching`, 2.1.0+) | N | N | P (duplicate titles, references) | N | N | N | N |
| sigma-cli 4.1.0 | Y | Y (`match`) | N | N | N | N | N | N | N |
| SigmaHQ CI | Y | Y (regression, goodlog) | N (replays positive samples only) | N | P (dict-equal detections) | N | N | N | P (golangexpr + json_matcher) |
| Zircolite 4.9.0 | P | Y (pySigma → SQLite) | N | N | N | N | N | N | P |
| Chainsaw 2.18.1, Hayabusa 4.5.0 | U | Y | N | N | N | N | N | N | N |
| Elastic detection-rules | Y | P (KQL evaluator) | N | N | P (KQL normal form) | N | N | N | P (remote validation) |
| Splunk contentctl 5.6.3 | Y | Y (real Splunk) | N | N | N | N | N | N | Y |
| SIGMASimTest | N | N | N | P (heuristic score) | P (heuristic) | P (filter penalty) | N | N | N |
| SigmaFilterCheck | N | N | N | N | N | P (leading-wildcard heuristic) | N | N | N |
| **RuleProof** | P (YAML ambiguity, structure) | P (replays its own witnesses) | Y | Y | Y (pairwise) | Y (catalogue and bound) | Y, experimental (proven, evidence-scored) | Y (supported fragments) | Y, experimental (SQLite CLI; OpenSearch benchmark) |

Sources: [pySigma validators](https://github.com/SigmaHQ/pySigma/tree/main/sigma/validators/core),
[pySigma 2.1.0](https://github.com/SigmaHQ/pySigma/releases/tag/v2.1.0),
[sigma-cli](https://github.com/SigmaHQ/sigma-cli),
[SigmaHQ test_rules.py](https://github.com/SigmaHQ/sigma/blob/master/tests/test_rules.py),
[regression runner](https://github.com/SigmaHQ/sigma/blob/master/tests/regression_tests_runner.py),
[Zircolite](https://github.com/wagga40/Zircolite), [Chainsaw](https://github.com/WithSecureLabs/chainsaw),
[Hayabusa](https://github.com/Yamato-Security/hayabusa),
[Elastic detection-rules](https://github.com/elastic/detection-rules),
[contentctl testing](https://github.com/splunk/contentctl/blob/main/docs/ContentTestingGuide.md),
[SIGMASimTest](https://github.com/dfirtnt/SIGMASimTest), [SigmaFilterCheck](https://github.com/Karneades/SigmaFilterCheck).

## The strongest combination of existing tools

1. `sigma check` with pySigma-validators-sigmahq, or `rsigma rule lint` and `rule fmt --check`.
2. Exemplars and regression events: `rsigma rule test`, or SigmaHQ's regression runner.
3. Benign regression: `rsigma rule backtest` over goodware event folders.
4. Exclusion tuning: `rsigma rule tune` with labelled events.
5. Backend execution: Zircolite or contentctl.
6. PR review: rsigma-action plus a text diff.

Every step in this pipeline is either syntactic or evaluates finitely many events someone
already has. It cannot say that a rule can never fire, that an edit is a pure refactor, that an
edit drops some event class nobody recorded, or that an exclusion is satisfiable by an attacker
who controls a file name. RuleProof answers those questions with a witness event or a proof, and
for supported fragments with a certificate a separate checker validates. The experiments in
[benchmarks](benchmarks.md) compare against the parts of this pipeline that address the same
question with the same information.

## Related research

- Uetz, Herzog, Hackländer, Schwarz, Henze. *You Cannot Escape Me: Detecting Evasions of SIEM Rules
  in Enterprise Networks.* USENIX Security 2024
  ([paper](https://www.usenix.org/conference/usenixsecurity24/presentation/uetz)). A manual
  analysis of 292 Sigma process-creation rules found 129 evadable, and the authors' ML detector
  (AMIDES) caught about 70% of evasions at runtime. RuleProof's exclusion analysis is static and
  addresses a different part of the problem: attacker-satisfiable filter clauses.
- Dhananjeyan and U. *The Exclusion Ratchet: False-Positive Suppression Accumulates and Persists in
  Detection Rule Repositories.* arXiv:2608.31062, 2026, not peer reviewed
  ([abs](https://arxiv.org/abs/2608.31062)). Over 8,234 SigmaHQ revisions, exclusions are added
  5.4 times as often as withdrawn, and the authors estimate that 31% of narrowing is invisible to
  structural comparison. Their method counts predicates with fixed rules; it does not use a
  solver. Experiment E10 measures the same phenomenon with solver verdicts backed by replayed
  events and certificates.
- Long and Evans. *Evolution of Log-Based Detection Rules in Public Repositories.* arXiv:2605.05383,
  2026. Structural (tree-alignment) diffs of 6,859 Sigma and Splunk rule histories. Read from the
  abstract only; details unverified.
- Prelipcean and Dima. *Bridging Threat Models and Detections: Formal Verification via CADP.*
  FROM 2025, EPTCS 427. Verifies a generic detection language against attack trees; not Sigma.
- Shukla et al. *RuleGenie: SIEM Detection Rule Set Optimization.* arXiv:2505.06701, 2025.
  Redundancy via embeddings and an LLM; not sound.
- Methodological prior art from access-control and firewall analysis, which RuleProof's
  change-impact and anomaly analyses follow: Al-Shaer and Hamed, *Firewall Policy Advisor*,
  IFIP/IEEE IM 2003; Nelson et al., *The Margrave Tool for Firewall Analysis*, USENIX LISA 2010
  (scenario finding, the analogue of witness events); Backes et al., *Semantic-based Automated
  Reasoning for AWS Access Policies using SMT* (Zelkova), FMCAD 2018; Bouchet et al., *Block Public
  Access*, ESEC/FSE 2020.

RuleProof's satisfiability, automata and certificate techniques are established methods. Its
contribution is their engineering for Sigma's semantics, with replay-checked witnesses, a
separate certificate checker, an attacker-capability model for exclusions, and evidence-scored
repair.
