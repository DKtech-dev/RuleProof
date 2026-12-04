# Provable obfuscation-robustness and certified hardening of Sigma rules

> Research extension on an isolated branch. Not part of the Computers & Security submission
> (COSE-D-26-07858); the submitted manuscript, `main`, release artifacts and their evidence are
> untouched. Earlier figures on this branch were wrong and are corrected in
> [robustness-correction.md](robustness-correction.md).

## 1. Problem

A Sigma rule that matches an attack command line can usually be bypassed by rewriting the command
into an execution-equivalent surface form: inserted characters the program ignores, quotes,
alternative option characters, case changes (MITRE ATT&CK T1027.010). Tools now *generate* such
bypasses at scale (ArgFuscator for argument-level obfuscation; SPECTRA, IEEE S&P 2026, for
substituting equivalent tools), and AMIDES (USENIX Security 2024) *detects* likely evasions with a
learned model. None of them answers the defender's questions with a guarantee:

1. Is this rule robust: for **every** event it matches and **every** obfuscation the generator
   can produce, does it still match?
2. If not, what is a concrete bypass, and can it be checked independently?
3. Can the rule be repaired so that it provably loses no detection and admits no bypass, and what
   does the repair cost?

## 2. Adversary

The adversary is the support of ArgFuscator's generator restricted to its regular modifiers
(CharacterInsertion, OptionCharSubstitution, QuoteInsertion, RandomCase), under each Windows
profile of the executable (ArgFuscator `aeca415`, 68 Windows tools). The semantics is
transliterated from the generator's source, including its tokeniser, its typing, the canonical
modifier order, JavaScript case flips and trimming, with an explicit domain outside which the model
abstains (`src/ruleproof/argfuscator.py`). It is validated by enumerative oracles
(`tests/test_argfuscator.py`) and, for every reported bypass, by an independent re-implementation
that replays the generation trace (`independent/argfuscator-replay/replay.py`). The generator was
never executed (§7). Execution-equivalence of the outputs is ArgFuscator's published per-binary
validation.

## 3. Method

**Exact per-command decision.** `tau(c)`, the generator's outputs on a command `c`, is a regular
language; a rule restricted to the other fields of a matched event is a regular language `phi`;
`c` is evadable iff `tau(c) & ~phi` is non-empty, decided by RuleProof's product engine with a
witness, a generation trace and an independent replay.

**Universal decision** (`src/ruleproof/universal.py`). The generator is a rational relation over
whole languages (`src/ruleproof/argfuscator_global.py`: tokenising transducer emitting typed
token markers, one dispatching transducer per modifier, an eraser), exact except that token types
are over-approximated by the admissible ones. All-events robustness reduces to one inclusion
`tau+(L_v) <= L_v` per assignment `v` of the non-command-line atoms realised by a matched event
(mechanised: `formal/theories/Robust.v`, `universal_reduction`). The implementation groups
assignments by the command-line formula they induce, splits it into DNF terms (`image_cover`),
proves a term robust when each literal is closed under the generator (`closed_conj`), otherwise
searches concrete members of the term with the exact per-command decision, and only then images
the whole term. ROBUST is sound for the modelled adversary (§2, §6); every EVADABLE witness is
re-derived exactly and replayed.
Two domains of original commands are reported: `trimmed` (no surrounding whitespace, as an
operator writes a command) and `all`.

**Certified hardening** (`src/ruleproof/obf_repair.py`). Each positively occurring command-line
atom is rewritten into a regular expression over the same parts that tolerates the generator
(per-character classes closed under case folding and the JavaScript flip, option-character
classes, insertion slots, optional quotes, separator runs, trimmed ends); filters are never
widened. On the emitted Sigma rule, compiled back:

* **P1** (no detection lost) is proved structurally (`hardening_p1`) and re-checked by RuleProof's
  all-events solver;
* **P3** (no ArgFuscator bypass remains, for every profile and every matched event) is proved by
  per-literal inclusions `tau+(L(l)) <= L(l')`, with an exact-confirmation fallback
  (`hardening_p3`); a bypass through an exclusion filter is reported as *filter-entry*;
* **P2** (overshoot) is measured by a certified witness and by benign hits.

## 4. Evaluation

_Numbers below are filled from `experiments/robustness/data/*summary*.json`._

### 4.1 Per-command, on real attack commands (Layer A) and solver-derived seeds (Layer B)

### 4.2 Universal robustness over SigmaHQ process-creation rules

### 4.3 Certified hardening

### 4.4 End-to-end: obfuscated real attacks, original vs hardened

### 4.5 Benign cost

## 5. Related work

| work | question | guarantee | repair |
|---|---|---|---|
| AMIDES (Uetz et al., USENIX Security 2024) | is this event a likely evasion of a rule? (learned misuse classifier) | none (statistical) | no |
| ArgFuscator (Wietze Beukema) | which obfuscations does a binary accept? (per-binary validated models, generator) | validation of the outputs, no rule analysis | no |
| SPECTRA (IEEE S&P 2026) | generate evasions by substituting equivalent tools | none; defences left to future work | no |
| sigma-blindspot-style firability analysis | can a rule fire at all? | decided, no adversary | no |
| RuleProof (submitted) | relations between rule versions over all events | decided, certified | no |
| **this work** | is a rule robust to the generator for **all** matched events? | decided: ROBUST sound, EVADABLE exact and replayed | **certified hardening (P1, P3 proved; P2 measured)** |

The adversaries are complementary: ArgFuscator varies the *arguments* of one tool, SPECTRA the
*tool*. Tool substitution is out of this work's scope (§6).

## 6. Limitations

* **Adversary scope (the most important limitation).** Only ArgFuscator's four regular
  modifiers are modelled. 60 of the 71 Windows profiles also enable modifiers that are not
  modelled (FilePathTransformer 46, Sed 27, Regex 12, UrlTransformer 12, Shorthands 7,
  ReorderArgs 1); they are analysed with those modifiers switched off. This can only *miss*
  evasions, never invent one: every EVADABLE witness is a genuine generator output, but **ROBUST
  and P3 hold against the regular-fragment adversary only**, and a rule proved robust here may
  still be bypassed by, e.g., a path rewrite or an option shorthand. Also out of scope: tool
  substitution (SPECTRA), environment-variable and shell-level obfuscation, Linux/macOS
  profiles.
* **Execution-equivalence** is ArgFuscator's validation, not re-verified here.
* **Typing over-approximation** in the whole-language relation can produce spurious
  counterexamples; they are refined away or reported UNDETERMINED, never as EVADABLE.
* **Filter entry.** Hardening does not widen exclusions; when an obfuscation can push a matched
  command into an exclusion, P3 fails with a certified counterexample instead of a repair.
* **Regex dialect.** Emitted patterns use `\A`, `\Z`, `\uXXXX` and negated classes; they are
  checked against Python's `re` (the matcher's engine). Backends with other dialects (PCRE `\x{..}`,
  Lucene) need a mechanical translation that is not verified here.
* **Mechanisation.** `Robust.v` proves the reductions for an arbitrary relation and arbitrary
  atom semantics; the automata constructions and the transliteration of ArgFuscator are tested,
  not proved.

## 7. Reproduction and integrity

* The generator was never executed: the environment's safety policy blocked running it on attack
  command lines, and we did not work around that. Its semantics was transliterated from source and
  validated by oracles and independent replay.
* Corpora are pinned (SigmaHQ `9688134`, ArgFuscator `aeca415`, AMIDES `f39c808`) and not
  redistributed; only summaries are committed. Commands: `experiments/robustness/README.md`.
* An earlier model on this branch was unsound as a model of ArgFuscator (220 of 229 reported
  witnesses were not generator outputs); see [robustness-correction.md](robustness-correction.md).
