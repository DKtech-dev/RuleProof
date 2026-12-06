<!--
DRAFT. NOT SUBMITTED. Separate from COSE-D-26-07858, which this draft does not modify.
Author: the human author only (see AI-assistance statement, §10). Every number marked
[PENDING: file] is filled only from that file after the run completes; none is estimated.
Every citation marked [VERIFY] must be checked by the author before any use. A bibliographic check (existence, authors, venue; not content) is in CITATION_CHECK.md.
-->

# Certified Robustness and Optimal Repair of Detection Rules against Command-Line Obfuscation

**Author:** [author name and affiliation to be filled in by the author]

## Abstract

Signature-style detection rules such as Sigma rules match attacker command lines with string
patterns. Obfuscation generators rewrite those command lines into equivalent forms the rules
miss. We study three questions:

1. Is a rule robust against a given obfuscation generator over *every* event it matches?
2. If not, what is the *least* repair?
3. Can both answers be checked by a small, machine-verified checker?

We model the generator, ArgFuscator with its ten modifiers on 71 profiles of 68 Windows executables, as a chain
of symbolic finite transducers. Robustness of a rule reduces, per assignment of the
non-command-line atoms, to a regular inclusion; this reduction is proved in Coq. The least
repair of a language L under an attacker τ is L ∪ τ(L). We prove in Coq that it is least, and
that it is also least against an attacker who re-applies the generator exactly when it is
closed. That condition is decidable per rule.

We prove a negative result, machine-checked: in the positive wildcard fragment of Sigma
(positive Boolean combinations of wildcard patterns), even a one-modifier attacker can force a
rule to have **no least and no minimal** robust repair. This holds under Sigma's default
case-insensitive matching. On a length-bounded domain a least wildcard repair exists, but it
needs a number of pattern characters quadratic in the bound: about 1.34 × 10⁸ for Windows
command lines. Both bounds are machine-checked, and the lower bound holds under
case-insensitive matching too.

A ROBUST verdict or a least repair is accepted only with a proof-carrying certificate. The
certificate is checked by a checker extracted from Coq, so its trusted base is small and stated
explicitly.

On the 406 SigmaHQ process-creation rules that mention a modelled tool (813 rule, tool and
profile units):
- 457 of the 581 units whose rules constrain the command line are evadable. Each evasion is
  confirmed by replaying its witness through the model, and is a generator evasion, not a
  tested attack.
- 25 of those 581 units are robust. Once the attacker may also rename the invoked binary, only
  5 units, from 3 rules, remain certified robust. That restriction to the binary's own name was
  caught by our cross-check.
- The other robust verdicts come from rules that never look at the command line, and are
  trivial.
- Every ROBUST verdict was certified: 257 of 257 units.
- On records produced before a defect was fixed, the certifier refused 15 verdicts with exact
  counterexamples. They exposed a soundness defect in the earlier decision procedure.
- Least repairs are certified, but none of the non-trivial ones we tried fits in a deployable
  regular expression. [PENDING: final E2 counts; hardened-vs-least comparison; conformance of
  the real generator (E12).]

## 1. Introduction

Detection knowledge is largely written as signature-style rules over endpoint telemetry.
Sigma is a vendor-neutral format for such rules, with a large public repository (Sigma
specification and SigmaHQ rule repository) [VERIFY]. A typical process-creation rule flags an
event whose `CommandLine` contains certain substrings, possibly restricted by other fields and
weakened by filters for benign variants. But the attacker chooses the command line, and many
Windows programs accept one instruction in many surface forms: with ignored inserted
characters, quotes, another option character, different case, or a shortened option. MITRE
ATT&CK documents command obfuscation as technique T1027.010 [VERIFY]; the specific surface
forms listed here are those modelled by ArgFuscator (§2). A rule matching one form can
miss an equivalent one.

Such variants are now produced by generators. ArgFuscator (Beukema, 2025; Nullcon 2025)
[VERIFY] publishes, per executable, a model of the argument-level transformations that leave
the program's behaviour unchanged, validated empirically against the real binaries, together
with a generator that applies them. SPECTRA ("Catch Me If You Can", Shoaib et al., IEEE S&P
2026) [VERIFY] goes further and re-realises procedures with equivalent tools. AMIDES ("You
Cannot Escape Me", Uetz et al., USENIX Security 2024) [VERIFY] studies evasions of Sigma rules
empirically and learns a classifier that flags likely evasions, and Sigma offers hand-built
widenings such as the `windash` modifier. None of these gives a defender a *guarantee* about a
rule, or the *best* fix.

We ask three questions about a rule R and an obfuscation generator τ:

1. Is R robust against τ over *every* event it matches, not only over the events in some test
   set?
2. If it is not, what is the *least* repair: the smallest detection language that keeps every
   original detection and also catches every obfuscation of it?
3. Can both answers be checked by a small, machine-verified checker, so that a defender need
   not trust the large and heuristic engine that produced them?

The set of matched events is infinite, so a universal answer must cover command lines that
no log contains. The generator is a probabilistic, token-level JavaScript program whose
behaviour depends on its tokeniser, its typing of tokens, the order of its modifiers and
JavaScript's Unicode case mappings. Rules have negated filters, so an obfuscation can defeat a
rule by breaking a selection or by pushing the event *into* an exclusion. A repair that widens
too little still admits a bypass; one that widens too much only adds false positives. Finally,
a decision procedure combining transducer images, case splits, budgets and refinement is large
enough that its own soundness is a real question; here it had a non-trivial answer (§6.7).

**Approach.** We model ArgFuscator's generator (71 profiles of 68 Windows executables, ten modifiers) as a chain
τ⁺ of symbolic finite transducers over-approximating its support (§2), reduce robustness to one
regular inclusion per realisable assignment of the non-command-line atoms (§3), and decide it
with exact refinement of counterexamples (§4). We study the least repair ρ(L) = L ∪ τ(L), the
iterated attacker, and the expressiveness of Sigma's fragment without regular expressions (§5).
ROBUST verdicts and least repairs are accepted only with a certificate verified by a checker
extracted from Coq (§6).

**Contributions.**

1. **An exact robustness decision** for RuleProof's Sigma field semantics against a formal
   model of a published generator, over all matched command lines (§3–4). The reduction to
   regular inclusions is proved in Coq in the direction soundness needs (Theorem 1);
   counterexamples are replayed independently. The robustness notion is not new (Rubin, Jha
   and Miller; Dalla Preda et al.; §9). To our knowledge, deciding it exactly over command lines,
   for a published generator's model and with checkable certificates, is.
2. **Optimal repair theory** (§5):
   - least repairs exist semantically and are regular (elementary; Proposition 2); they define
     what certificates check (P5) and measure the avoidable expansion of other repairs;
   - a per-rule decidable criterion for when they also defeat the iterated attacker
     (Proposition 4). It is the inductive-invariant check of regular model checking applied at
     the first iteration, and is not claimed as new;
   - Theorem W, an expressiveness observation: no least, and not even a minimal, robust repair
     exists within Sigma's wildcard fragment W⁺, already for one modifier and under
     case-insensitive matching, mechanised in Coq. Part (b) is an instance of polynomial-closure
     theory (Pin–Weil; Place–Zeitoun). Part (c) is an instance of the classical condition for
     best approximations, closure under arbitrary intersections (a Moore family; Cousot and
     Cousot, 1992) [VERIFY]. Part (d) follows from (c). Since `|re` expresses every least repair,
     the practical consequence is only that wildcard-only repairs cannot be optimal.
     Relative to a length bound N the picture changes. A least W⁺ repair exists, and its least
     size is N²/8 + O(N) (Theorem W_N, §5.3.4). Both bounds are mechanised, and the lower bound
     holds under case-insensitive matching too.
3. **Proof-carrying results** (§6): certificates for chains of symbolic transducers over
   character classes, with exact image certificates (a functional bisimulation with a certified
   dead set) that make least repair (P5), not only robustness, checkable. The checker is
   extracted from Coq, following Boyer, Genet and Jensen (IJCAR 2008) [VERIFY]. Kan and Lin
   (CPP 2026) verify symbolic-transducer products in Isabelle for string analysis; our format
   differs in certifying exact images, and hence optimality. The transfer to
   characters (Proposition A) is proved in Coq; that the producer meets its conditions is
   checked at run time by independent, unverified code.
4. **Evaluation** on SigmaHQ (§8), with all denominators, ablations and independent
   cross-checks.

Borrowed, and not claimed: symbolic finite transducers (Veanes et al., POPL 2012) [VERIFY]
and BEK's question whether an attack string can pass a transformation (Hooimeijer et al.,
USENIX Security 2011) [VERIFY]; regularity of rational images (Elgot and Mezei, 1965) [VERIFY];
antichain inclusion (De Wulf et al., CAV 2006) [VERIFY]; the producer/extracted-checker
architecture of Boyer, Genet and Jensen; and the complexity of the problem. Against an
attacker that inserts arbitrary characters, robustness is upward-closedness, which is
PSPACE-complete for languages given by NFAs (Karandikar, Niewerth and Schnoebelen, 2016,
Prop. 7.1). §5.4 restates this
for our setting, together with the folklore consequence for certificate size.

**Relation to our earlier work.** The rule semantics, the compiler and the extracted-checker
method for satisfiability certificates come from the open-source RuleProof tool and from our
earlier manuscript, which is under review at *Computers & Security* (manuscript
COSE-D-26-07858) [the author discloses it to the editor, anonymised if the venue requires]. That manuscript addresses a different question, the semantic effect of edits
to Sigma rules, and claims none of the results of this paper. This paper claims none of its
contributions. §2.1 restates the semantics so that this paper can be read on its own. The two
texts share no passage outside the reference lists (an internal shingle comparison). The
certificate layer also
exposed a soundness defect in the earlier decision procedure, upstream of anything the checker
sees (§6.7).

**Scope.** Every guarantee is relative to the modelled attacker (ArgFuscator's ten modifiers
on 71 Windows profiles, as captured by τ⁺) and to command lines over the Basic Multilingual
Plane. That τ⁺ contains the real generator (T25) is an empirical claim, not a theorem. It is
tested with the generator's own code as the oracle (E12) [RESULT PENDING], and the generator's
outputs were run on Windows for harmless commands (E9). Execution equivalence is ArgFuscator's claim, not ours.
Tool substitution and procedure-level re-realisation are not covered: robustness against
ArgFuscator does not imply robustness against SPECTRA-style attacks.

**Outline.** §2 fixes the semantics and the attacker model; §3 defines robustness; §4
describes the decision procedure (OMEGA in the artifact); §5 develops repair theory; §6
presents the certificates and the trusted base; §7–§9 cover threats, evaluation and related
work.

## 2. Background and model

### 2.1 Sigma rules and their semantics

A Sigma rule defines named *searches* (a map of field items is a conjunction, a list of maps a
disjunction) and a *condition* combining them, typically `selection and not filter`. Value
modifiers refine a comparison: `contains`, `startswith` and `endswith` add wildcards, `all`
makes a value list conjunctive, `re` compares with a regular expression, and `cased` makes
matching case-sensitive; otherwise it is case-insensitive, except that the specification makes
`re` case-sensitive unless the sub-modifier `i` is given. Values may contain `*` (any string)
and `?` (one character).

We use RuleProof's reference semantics. An event is a finite flat map from field names to
values (absent, null or a string); patterns match the whole value; case-insensitive matching
uses a per-code-point, length-preserving fold (single-code-point `casefold()`, else `lower()`,
else the identity); `|re` is a search over an admitted regular fragment with ASCII classes. The
kernel of this semantics is mechanised in Coq (`Kleene.v`, `Events.v`, `CaseFold.v`); that
RuleProof's Python compiler and matcher implement it is tested, not proved (L08).

**Definition 1 (rules, target field, assignment languages).** Let Σ be the set of Unicode code
points [0, 0x10FFFF]. A command line is a word over Σ. *CommandLine* (CL) is the target field.

- A rule R is a Boolean formula over field atoms. An atom on CL denotes a regular language over
  Σ: a wildcard, `contains`, `startswith` or `endswith` pattern, a regular expression in the
  supported fragment, or one of these under case folding. Any other atom is a predicate on the
  other fields, decided by RuleProof's solver.
- An *assignment* v gives a truth value to every non-CL atom of R. Substituting v into R leaves
  a Boolean combination of CL atoms, whose language L_v ⊆ Σ* is regular.
- v is *realisable* if some event satisfies R and agrees with v.

L_v is well defined because CL atoms read only the command line and the other atoms read only
the other fields. These two locality conditions are the hypotheses `target_only` and
`other_only` of the Coq development (`Robust.v`).

### 2.2 ArgFuscator

An ArgFuscator profile describes one executable (arguments, aliases, enabled modifiers with
parameters and probabilities). The ten modifiers are: **CharacterInsertion** (characters from a
profile-specific set, e.g. carets for cmd.exe); **FilePathTransformer** (path traversal, slash
substitution, extra slashes); **OptionCharSubstitution**; **QuoteInsertion**; **RandomCase**
(JavaScript `toUpperCase`/`toLowerCase`); **Regex** (one fixed JavaScript `replace`);
**ReorderArgs** (used only to swap an argument's aliases); **Sed** (`s/find/r1|r2/i` statements,
mostly homoglyphs and option renamings); **Shorthands** (unambiguous option prefixes); and
**UrlTransformer** (path traversal, `://` → `:/`, slash substitution, and IPv4 addresses written
as numbers, IpToHex).

The generator trims its input, tokenises it, types each token (command, argument, value,
path, url or disabled), applies the enabled modifiers in a fixed canonical order to the tokens
of applicable type, and re-assembles the line. Its *support* on c is the set of outputs it
produces with non-zero probability. ArgFuscator's authors validated execution equivalence per
binary by sampled executions of generated variants, not over the whole support; we rely on that
validation without re-establishing it (L05), and E9 prepares an independent Windows check.

### 2.3 The attacker and the generator model

**Definition 2 (attacker).** An attacker is a relation τ ⊆ Σ* × Σ* on command lines. It turns
an event e into e[CL := x] for some x ∈ τ(e.CL) and leaves every other field unchanged. For an
ArgFuscator profile p, τ_p is the support of the generator under p.

τ_p is defined only by a JavaScript program, so we work with a symbolic model. A *symbolic
finite transducer* (SFT) (Veanes et al., POPL 2012) carries predicates over a large alphabet
(here, interval sets of code points) on its transitions; its outputs copy, case-flip or replace
the character read, or write fixed strings. Images of regular languages under SFTs are regular.

**Definition 3 (generator model).** For a profile p, τ⁺_p is the relational composition of the
following stages, applied in order:

1. *Domain*: the identity on the domain D (§2.4), omitted for the domain "all";
2. *BMP*: the identity on words over the Basic Multilingual Plane;
3. *Tokenise*: an SFT reproducing ArgFuscator's tokeniser, which wraps each token in markers
   (code points of the Supplementary Private Use Area-A) carrying a guessed type and the
   separator to print after it;
4. *TypeOK*: a regular filter admitting the type guesses consistent with ArgFuscator's typing.
   Under attacker scope (i) it also requires the first token to invoke p's executable by its
   own basename. Under scope (ii), the paper's primary scope, the first token is arbitrary,
   which covers renamed binaries (§7, §8 E10);
5. one stage D_m per enabled modifier m, in canonical order, applying m's per-token transducer
   inside tokens of applicable type;
6. *Erase*: removal of the markers and printing of the separators.

Case flips, including JavaScript's multi-character mappings, are exact. The typing, Sed
statements with multi-character search strings, and IpToHex (arithmetic, not rational) are
over-approximated. Two behaviours are excluded by definition (L03): a Sed defect of the
generator, where a preceding character whose upper case is longer shifts the search index and
the replacement overwrites an unrelated character (we model the *well-formed* runs and
over-approximate after such characters); and UrlTransformer's *LeaveOutProtocol*, which no
profile uses.

**Modelling claim (T25, empirical).** τ_p ⊆ τ⁺_p. It cannot be proved without a formal
semantics of ArgFuscator. Differential tests compare the chain with a per-command model, itself
compared in both directions with an exhaustive enumeration of a literal transliteration of each
modifier on small commands, and every counterexample is replayed by an independent
re-implementation. Those artefacts were all written in this project, so their agreement cannot
exclude a shared misreading. E12 therefore uses ArgFuscator's own code at the pinned commit as
the oracle, on about 10⁶ outputs from harmless and synthetic commands. The generator is never
run on attack commands. Smoke runs already found outputs outside τ⁺ in two narrow classes:
Sed's case-insensitive index on characters with multi-character upper case, and the UI
renderer's spacing after a token whose final value character is followed by an insertion. They
also showed that a user who drags the modifiers into a non-default order leaves the model
(L30) [E12 RESULT PENDING].

### 2.4 Domains

**Definition 4 (domains).** Let BMP be the code points U+0000–U+D7FF and U+E000–U+FFFF: no
surrogates and no astral characters.

- D_all = BMP*.
- D_trim ⊆ D_all contains the non-empty command lines with no leading or trailing whitespace,
  in the sense of JavaScript's `trim`.

The BMP restriction comes from the generator model (on the BMP, UTF-16 code units and code
points coincide); no verdict covers command lines with astral characters (L20). Because the
generator trims its input, D_trim sets aside outputs that differ from the original only by
surrounding whitespace (L09).

### 2.5 Two case semantics

Two different notions of letter case meet in this problem.

*Rule side.* RuleProof matches case-insensitively through the fold f of §2.1. The Coq lemma
`ci_iff` (`CaseFold.v`) shows that, when "same fold" is the case equivalence, this is
case-sensitive matching of the folded pattern against f(s). The Unicode tables behind f are not
modelled in Coq; that f preserves length and is idempotent was checked over all code points.

*Attacker side.* RandomCase uses JavaScript's `toUpperCase` and `toLowerCase` (V8 tables;
`toLocaleLowerCase` is assumed to behave like `toLowerCase`). `toUpperCase` maps 76 characters,
such as `ß`, to two or three letters, and τ⁺ models this exactly. Such a mapping changes the
length of the line and can create letters that complete or break a pattern. Windows'
case-insensitive comparison is expected to be one-to-one per UTF-16 unit, so execution
equivalence of these outputs is doubtful, and verdicts that depend on them are relative to the
generator (L25; §7). The class abstraction of §6 must also treat them specially (§6.7).

## 3. Robustness

Throughout this section, R is a rule, τ an attacker and D a domain.

**Definition 5 (evasion, robustness).** An *evasion* of R is a pair (e, x) such that R(e),
e.CL ∈ D, x ∈ τ(e.CL) and ¬R(e[CL := x]). R is *robust* (with respect to τ and D) if it has no
evasion.

Robustness quantifies over every matched event and every attacker output, relative to τ and D
only. Since τ_p ⊆ τ⁺_p (T25), robustness against τ⁺_p implies robustness against τ_p, but not
conversely; counterexamples found with τ⁺ are therefore re-checked exactly (§4).

**Definition 6 (closed language).** For a language M ⊆ Σ*, write τ(M) = {x | ∃w ∈ M. (w, x) ∈ τ}.
M is *τ-closed* if τ(M) ⊆ M.

**Theorem 1 (universal reduction, T1).** R is robust if and only if τ(L_v ∩ D) ⊆ L_v for every
realisable assignment v.

*Status.* Both directions are mechanised in Coq (`Robust.v`), for an arbitrary relation τ,
arbitrary atom semantics and arbitrary rule formulas, with no axioms:
- `universal_reduction` is the "if" direction;
- `universal_reduction_converse` is the "only if" direction, for the assignment of every event,
  matched or not;
- `universal_reduction_iff` states the equivalence, with the assignments of matched events on
  the right.

The domain is absorbed by instantiating the relation with its restriction
τ_D = τ ∩ (D × Σ*), for which τ_D(L) = τ(L ∩ D). The paper proof below follows the Coq proof.

*Proof.* (If.) Let (e, x) satisfy R(e), e.CL ∈ D and x ∈ τ(e.CL), and let v be the assignment
that e realises. Then v is realisable and e.CL ∈ L_v ∩ D, so x ∈ L_v. The event e[CL := x] has
the same non-CL fields as e, hence realises v, so R(e[CL := x]).
(Only if.) Let v be realisable, witnessed by an event e₀, and let w ∈ L_v ∩ D and x ∈ τ(w). The
event e = e₀[CL := w] agrees with v on the non-CL atoms, and w ∈ L_v, so R(e). By robustness,
R(e[CL := x]), so x ∈ L_v. ∎

The two directions play different roles. The soundness of a ROBUST verdict rests on the "if"
direction. An EVADABLE verdict could rest on the "only if" direction (also machine-checked),
but it does not need to: every EVADABLE verdict is confirmed on concrete events (§4.4).

**Proposition 1 (compositional splitting, T2; Coq, `Robust.v`: `image_cover`, `image_conj`,
`closed_conj`).**

- (a) If L ⊆ t₁ ∪ ⋯ ∪ t_k and τ(t_i) ⊆ M for every i, then τ(L) ⊆ M.
- (b) If τ(L_i) ⊆ M_i for every i, then τ(⋂ᵢ L_i) ⊆ ⋂ᵢ M_i. In particular, a finite
  intersection of τ-closed languages is τ-closed.

Part (a) justifies splitting L_v into DNF terms, part (b) proving a term robust literal by
literal. Part (b) is only sufficient; otherwise the procedure uses the term's joint image
(§4.3).

**Verdicts.** The decision procedure returns one of three verdicts per (rule, tool, profile, domain):

- **ROBUST**: every inclusion of Theorem 1 holds for τ⁺. This is sound for the exact generator
  under T25 and under the trusted components of §4.5;
- **EVADABLE**: an exact evasion (c, x) with a generation trace, confirmed against the exact
  per-command semantics and replayed independently;
- **UNDETERMINED**: no decision within the budget, or counterexamples that remain spurious
  after a bounded number of refinements.

§6 adds certified versions of these outcomes.

A ROBUST verdict thus says only that no output of the modelled generator, applied to a matched
BMP command line, escapes the rule; it says nothing about procedure-level attacks (L01),
execution equivalence (L05) or astral characters (L20), and is generator-relative where it
depends on multi-character case mappings (L25).

## 4. Decision procedure

The decision procedure (OMEGA in the artifact; `src/ruleproof/universal.py`) checks the
inclusions of Theorem 1 per realisable assignment group. ROBUST must be sound for the modelled
attacker and EVADABLE exact; completeness is given up where necessary (UNDETERMINED).

### 4.1 The exact per-command decision

For one command c, τ_p(c) is a regular language built by tokenising and typing c concretely and
applying exact per-token transducers (`src/ruleproof/argfuscator.py`); the model abstains
outside an explicit domain, e.g. on commands the tokeniser re-spells. With the other fields of a
matched event fixed and φ the corresponding command-line language, c is evadable iff
τ_p(c) ∖ φ ≠ ∅, decided by RuleProof's product engine with a witness and a generation trace.
The universal procedure uses this decision to find cheap counterexamples and to re-check every
τ⁺ counterexample.

### 4.2 Enumerating assignments

Assignments are enumerated by Shannon expansion, splitting a cube only while the CL formula
still depends on an unassigned atom, and grouped by the CL formula φ they induce. Realisability
is asked of RuleProof's solver when needed; groups it judges unrealisable are skipped, a trusted
claim (L13). Beyond 4,096 groups the verdict is UNDETERMINED.

### 4.3 Checking one group

For a group with CL formula φ, the procedure tries four steps in order of cost:

1. *Split.* φ is split into DNF terms (Proposition 1(a)).
2. *Closed literals.* A term whose literals l are all closed, τ⁺(L(l)) ⊆ L(l), is robust
   (Proposition 1(b)). Closure is first tried with a *local relation* τ_loc that applies each
   modifier's effect anywhere in the command, in the generator's order (whole-token modifiers
   only on factors that can be whole tokens). Every token-level step is a local step, so
   τ(c) ⊆ τ_loc(c) (tested differentially), and τ_loc(L) ⊆ M implies τ⁺(L) ⊆ M.
3. *Concrete members.* The exact per-command decision (§4.1) runs on a few concrete members of
   the term, looking for a cheap evasion.
4. *Joint image.* Otherwise the procedure computes the image of the term through the stage
   chain and decides τ⁺(L_t) ⊆ L_v. An inclusion A ⊆ B complements the minimal DFA of B when
   it is small enough (at most 50,000 states), and otherwise uses an antichain search (De Wulf
   et al., CAV 2006) that never determinises B.

For one profile whose exact closure is exponential, tokens are composed exactly up to a
budget and the remaining Sed statements over-approximated; counterexamples are then confirmed
backwards from the word (P_n = {x}, P_k = T_k⁻¹(P_{k+1})).

### 4.4 Counterexamples and refinement

A word in τ⁺(L_t) ∖ L_v is only a candidate. It may be an artefact of the typing
over-approximation, of Sed or of IpToHex. Before an EVADABLE verdict is reported, the procedure

1. finds an original command c whose image contains the word, by preimage;
2. checks that the word is in the exact per-command support τ_p(c);
3. confirms with RuleProof's Sigma matcher, on two concrete events, that the original event
   matches and the obfuscated one does not;
4. records the generation trace, which an independent re-implementation of the generator
   (`independent/argfuscator-replay`) replays without automata.

A spurious candidate is excluded and the search is repeated. After a bounded number of
refinements (four for a whole-language check, 25 refuted words per command), the verdict is
UNDETERMINED. EVADABLE is never reported from the over-approximation alone.

### 4.5 What the verdicts rest on

ROBUST is sound if T25 holds, if the automata constructions compute the languages that the
reasoning of `Robust.v` assumes (tested, not proved), and if the solver's infeasibility claims
are correct. Two defects in this layer were found and fixed with regression tests: a bridge
that mishandled `$` before a final newline (R2-1), and an over-approximation of multi-character
case flips that missed part of the exact image (R2-3), found by the certificate layer (§6.7).
Without that layer, ROBUST verdicts are only cross-checked by sampling: matched commands are
decided by the exact per-command procedure and by forward simulation with the Sigma matcher,
which is evidence, not proof. Since the problem is PSPACE-complete (§5.4), budgets and
UNDETERMINED verdicts are unavoidable in general.

## 5. Optimal repair

### 5.1 Least repair

**Definition 7 (repair properties).** Let R be a rule and R′ a candidate repair, both read as
sets of events. Relative to τ and D:

- **P1** (detection preservation): R ⊆ R′;
- **P3** (robustness of the repair): for every event e with R(e) and e.CL ∈ D, and every
  x ∈ τ(e.CL), R′(e[CL := x]);
- **P5** (least repair): R′ satisfies P1 and P3, and R′ ⊆ R″ for every R″ that satisfies P1
  and P3;
- **P6** (idempotence): ρ(ρ(R)) = ρ(R), where ρ(R) = R ∪ τ(R);
- **P2** (controlled expansion): the expansion R′ ∖ ρ(R) beyond the least repair is empty, as
  under P5, or it is exhibited by a witness.

On languages, a *one-shot repair* of L is a language S with L ⊆ S (P1) and τ(L) ⊆ S (P3).

**Proposition 2 (least repair, T4; Coq, `Pcc.v`, `least_repair`).** For every relation τ and
every language L, ρ(L) = L ∪ τ(L) satisfies P1 and P3, and ρ(L) ⊆ S for every S that satisfies
P1 and P3. For a rational τ and a regular L, ρ(L) is regular, a known fact (Elgot and Mezei,
1965) that we do not claim.

*Proof.* P1 and P3 say L ⊆ S and τ(L) ⊆ S, that is, ρ(L) ⊆ S. ∎

The proposition is elementary; its role is to fix the target that certificates check (P5,
§6.3) and the yardstick for other repairs.

**Proposition 3 (idempotence, T5; Coq, `Pcc.v`, `rho_idempotent_iff`).** ρ(ρ(L)) = ρ(L) iff
ρ(L) is τ-closed. That is, P6 holds exactly when the least repair is itself robust.

**From languages to rules.** As in Theorem 1, P1 and P3 decompose over realisable assignments
into L_v ⊆ L′_v and τ(L_v ∩ D) ⊆ L′_v. For widened rules this is mechanised (`hardening_p1`,
`hardening_p3`, T3, `Robust.v`); in general, and for P5, it is a paper argument. Certificates
are issued per group, with least repair ρ(L_v) = L_v ∪ τ⁺(L_v ∩ D).

**Least with respect to the model.** The certified least repair is least with respect to τ⁺.
By T25 it satisfies P1 and P3 against τ_p, but it may contain words produced only by the
over-approximated parts of τ⁺ (typing, Sed, IpToHex), so it is least against τ_p only where τ⁺
is exact on L.

**Avoidable expansion and hardening.** Every repair H with P1 and P3 contains ρ(L); H ∖ ρ(L)
is *avoidable expansion*, which can only add false positives, and a word in it is a witness
(outcome AVOIDABLE_EXPANSION in the artifact). OMEGA's repair, *hardening*, is not designed to be least: it widens
each positively occurring CL atom into a regular expression tolerant of the generator
(case-closed character classes, option-character classes, insertion slots, optional quotes).
Filters are never widened, so a push into an exclusion yields a counterexample, not a repair
(L06). P1 holds by monotonicity of polarity-aware widening (T3, Coq) and P3 is decided on the
emitted rule; the widening is a heuristic on which correctness does not rest. §8 compares
hardened rules with least repairs (E2). With `|re`, every regular language, and hence every
least repair, is expressible, possibly at large size (§5.4); without it, least repairs may not
exist (§5.3).

### 5.2 The iterated attacker

An attacker may run the generator on its own output, and a repair that is least against one
application of τ need not be robust against two.

**Definition 8 (iterated attacker).** Let τ* be the reflexive-transitive closure of τ and
cl(L) = τ*(L). R is robust against the iterated attacker if it is robust with respect to τ*.

**Proposition 4 (iteration; Coq, `Pcc.v`, for an arbitrary relation τ).**

- (a) (T6, `cl_least_closed`.) τ*(L) is the least τ-closed superset of L. It is therefore the
  least repair against the iterated attacker.
- (b) (T8, `iterated_robust_iff`.) L is robust against the iterated attacker iff L is τ-closed.
- (c) (T7, `one_shot_suffices`.) If ρ(L) is τ-closed, then τ*(L) = ρ(L).

Conversely, if τ*(L) = ρ(L), then ρ(L) is τ-closed by (a) (`one_shot_iff`, Coq, which states
both directions). So the least one-shot repair is the least repair against the iterated attacker
exactly when it is closed.

**A decidable criterion.** For rational τ, such as τ⁺, ρ(L) is regular and closure is the
regular inclusion τ(ρ(L)) ⊆ ρ(L), so whether one-shot repair suffices is decidable per rule even
when τ*(L) is not computable. Both answers are certifiable (§6): closure by a `robust`
certificate for the least-repair automaton H, non-closure by an `evadable` certificate of H
against itself. Proposition 4 is an elementary fixpoint fact; its value is that it reduces an
unbounded attacker to one checkable inclusion.

**The boundary (T24, known).** For general rational τ, τ*(L) need not be regular. The
length-increasing rewriting ab → aabb gives cl({ab}) ∩ a*b* = {aⁿbⁿ | n ≥ 1}. Robustness
against τ* is then undecidable in general. This is the setting of regular model checking
(Bouajjani, Jonsson, Nilsson and Touili, CAV 2000) [VERIFY] and the surrounding literature,
and we claim nothing new about it. Insertion of single characters gives upward closures in the
subword order, which are regular (Haines, 1969) [VERIFY]. Inserting longer strings already
escapes regularity: repeatedly inserting `ab` anywhere, starting from the empty word, yields the
Dyck language. Whether ArgFuscator's stages
compose idempotently is open; §8 (E3) reports what could be decided within budget.

### 5.3 Theorem W: no optimal repair inside the wildcard fragment

**Definition 9 (wildcard fragment).** A pattern is a word over Σ ∪ {*, ?}, and L(p) is its
whole-string language, with `*` matching any string and `?` any one character. W⁺ is the
smallest class of languages that contains every L(p), ∅ and Σ*, and is closed under finite
union and finite intersection. The size of a formula φ in W⁺ is the total length of its
patterns.

W⁺ is what a Sigma rule can express on one field without `|re` and without negating
command-line atoms. `contains`, `startswith` and `endswith` add `*` to a pattern, value lists
are unions, `all` gives intersections, and conditions combine searches with `and` and `or`.

**Theorem W (T15–T18; Coq, `NoLeast.v`, no axioms).** Let x, y, ^ and z be distinct characters.
Let R be the rule `CommandLine|contains: 'xy'`, so L = Σ*xyΣ*. Let τ insert any number of
carets ^ at any positions: the CharacterInsertion modifier with character set {^}, as
ArgFuscator does with carets for cmd.exe. Call S a *robust repair* if L ⊆ S and S is
τ-closed. Then:

- (a) (`rho_eq`, `R_least`.) ρ(L) = Σ*x^*yΣ*, and it is the least robust repair. It is
  regular and can be written with Sigma's `|re` modifier;
- (b) (`R_not_W`, via `W_overshoots`.) Every language of W⁺ that contains ρ(L) also contains a
  word outside ρ(L). In particular, ρ(L) ∉ W⁺;
- (c) (`no_least_W`.) No robust repair in W⁺ is least;
- (d) (`no_minimal_W`.) No robust repair in W⁺ is even minimal.

Caret insertion is transitive, so the one-shot and closure readings of "repair" have the same
least element; Coq proves (a)–(d) for both readings (§5.3.2).

#### 5.3.1 Proof

The mechanised proof follows a paper proof with one simplification: it needs no disjunctive
normal form. Its key lemma bounds the number of positions that a W⁺ formula can pin down.

**Lemma (free positions, `pb_free`).** If w ∈ L(φ) for φ ∈ W⁺, there is a set F of at most
size(φ) positions of w such that changing the character at any position outside F, to any
character, yields a word that is still in L(φ).

*Proof.* By induction on φ. For a pattern p, fix one match of p against w; at most |p|
positions are matched by a literal or by `?`, and every other position lies under a `*`
(`gmatch_free`). For φ₁ ∧ φ₂, take the union of the two sets. For φ₁ ∨ φ₂, take the set of a
disjunct that w satisfies. ∎

*Proof of (a).* Inserting carets turns an occurrence of xy into a factor x^ᵏy; conversely,
deleting the k carets of a factor x^ᵏy yields a word of L. So ρ(L) = Σ*x^*yΣ*, which is
τ-closed and hence the least robust repair.

*Proof of (b).* Let φ ∈ W⁺ with ρ(L) ⊆ L(φ), and let n = size(φ) + 1. The word x^ⁿy is in ρ(L),
hence in L(φ). By the lemma, at most n − 1 of its n caret positions are in F, so some caret
position is not. Replacing that caret by z gives a word x^ᵃz^ᵇy that is still in L(φ). It
contains no factor x^ᵏy, so it is not in ρ(L).

*Proof of (c).* For a word w ∉ ρ(L), let m = |w| + 1 and

    M_w = ⋃_{k<m} L("*x" ^ᵏ "y*") ∪ L("*x" ^ᵐ "*y*").

M_w is in W⁺ and contains ρ(L): a factor x^ᵏy with k ≥ m matches the last pattern. M_w is
τ-closed, so it is a robust repair. And w ∉ M_w: the first patterns describe words of ρ(L), and
a match of the last pattern has length at least m + 2 > |w|. If S ∈ W⁺ were a least robust
repair, then S ⊆ M_w for every w ∉ ρ(L), so S ⊆ ρ(L) ⊆ S and S = ρ(L) ∈ W⁺, contradicting (b).

*Proof of (d).* Let M ∈ W⁺ be a minimal robust repair. For every w ∉ ρ(L), M ∩ M_w is in W⁺
(closure under ∩), contains ρ(L), is τ-closed and is contained in M. By minimality,
M ∩ M_w = M, so M ⊆ M_w. Hence M ⊆ ρ(L) ⊆ M, and M = ρ(L) ∈ W⁺, contradicting (b). ∎

In Coq, (c) and (d) are derived from `W_overshoots`, which is stronger than (b), and from the
separating repairs `M` (`M_repair`, `M_excludes`).

#### 5.3.2 Variants

**One-shot reading (T18a; Coq, `NoLeast.v`: `R_least1`, `no_least_W1`, `no_minimal_W1`).** With
"repair" read as P1 and P3 (S ⊇ L and τ(L) ⊆ S) instead of closure, ρ(L) is again the least
repair, and no W⁺ repair is least or minimal. The separating languages M_w are closed
supersets of ρ(L), hence one-shot repairs.

**Case-insensitive matching (T18b; Coq, `NoLeast.v`: `Rci_not_W`, `no_least_W_ci`,
`no_minimal_W_ci`).** Let patterns be matched through a per-code-point fold f
(`CaseFold.ci_iff`), with rule language {w | f(w) ∈ L}, and assume that f fixes x, y, ^ and z
and that only ^ folds to ^. Then {w | f(w) ∈ ρ(L)} is the least robust repair, it is not in W⁺,
and no case-insensitive W⁺ repair is least or minimal. This is mechanised for the closure
reading only. The hypotheses do not require caseless x and y: `NoLeastLetters.v` instantiates
them with code points, ASCII lowercase folding, the rule `contains 'ab'` and z = '0'
(`no_least_letters`, `no_minimal_letters`, `not_W_letters`, axiom-free). Transferring the
instance to RuleProof's Unicode fold requires that fold to meet the hypotheses for these
characters; the Unicode tables are not modelled in Coq.

#### 5.3.3 Positioning and consequences

Since Σ is finite, a wildcard pattern denotes a finite union of languages u₀Σ*u₁⋯Σ*u_k, and W⁺
is level 1/2 of the dot-depth hierarchy (the polynomial closure of the finite and co-finite
languages; it contains singletons and anchored prefixes, so it is not Straubing–Thérien level
1/2). Its membership problem is decidable (Pin and Weil) [VERIFY], and its separation and
covering problems are decidable (Place and Zeitoun) [VERIFY].
Part (b) is an instance of this theory, proved here directly. The contribution is the
consequence for repair: (c) and (d) follow from (b), from M_w ∈ W⁺, and from W⁺ not being
closed under *infinite* intersections. A rule restricted to W⁺ cannot be repaired optimally even
against one insertion modifier: every W⁺ repair over-expands, and every one can be strictly
improved within W⁺, so a search for the best wildcard-only repair has no end point. That
consequence is for unbounded words. On Windows' bounded command lines a least W⁺ repair exists,
and what survives is its size (§5.3.4).

The limits (L15): one rule shape and one modifier, and no statement about how often this matters
on SigmaHQ. Negated command-line atoms are treated in §5.3.4, by a paper proof only. Being about
the exact caret-insertion relation, the theorem does not depend on the fidelity of τ⁺.

#### 5.3.4 Bounded length and negated atoms

Windows bounds the command line to N = 32,766 UTF-16 code units (`CreateProcessW`) [VERIFY].
Relative to D_N = Σ^{≤N}, call S a robust repair if L ∩ D_N ⊆ S and S ∩ D_N is closed under
every caret insertion that stays in D_N.

*ρ(L) ∩ D_N is the least such repair* (paper argument). Insertion only lengthens words.
Deleting the carets of one factor x^ᵏy of u ∈ ρ(L) ∩ D_N gives w ∈ L with |w| ≤ |u| ≤ N, and u
arises from w by insertions inside D_N. The separating repair M_{N+1} of §5.3.1 already agrees
with ρ(L) on D_N, so a least W⁺ repair relative to N exists. What survives is a size result.

**Theorem W_N (Coq, `BoundedW.v`, no axioms).** Let K′ = ⌊(N−3)/2⌋ and K = ⌊N/2⌋.
- (a) Every φ ∈ W⁺ that agrees with ρ(L) on D_N has size(φ) ≥ Σ_{k≤K′}(k+2) =
  (K′+1)(K′+4)/2. This also holds under case-insensitive matching through any fold that fixes
  x, y, ^ and z (`bounded_lower_bound_ci`).
- (b) The formula U_N = ⋃_{k<K} "\*x^ᵏy\*" ∪ ("\*x^K\*" ∩ "\*^K y\*") agrees with ρ(L) on
  D_N, and its size is Σ_{k<K}(k+4) + 2(K+3) (case-sensitive).
- Both bounds are N²/8 + O(N). For N = 32,766 the least size lies between 134,209,535 and
  134,291,457 pattern characters.

*Proof idea.*
- **Gap lemma (`f_gap`).** Suppose w_k = x^ᵏy satisfies φ, and no pattern of φ has a star-free
  segment of length k + 2. Then each pattern leaves some gap of w_k under a star.
- Inserting ^{k−t}z^t at gap t gives the same word x^ᵏz^ᵏy for every pattern, so φ also accepts
  that non-member, of length 2k + 3.
- Hence each k ≤ K′ needs a segment of length exactly k + 2.

The theorem and both bounds are machine-checked. The statement that ρ(L) ∩ D_N is the least
repair relative to N is the paper argument above.

**Negated atoms (paper proof; small instances checked).** Let BW be the Boolean closure of the
wildcard languages. BW is what one field expresses without `|re` when command-line atoms may
be negated.
- ρ(L) ∉ BW, so parts (c) and (d) of Theorem W hold for BW as well. Their proofs use only
  M_w ∈ BW, closure under finite ∩, and ρ(L) ∉ BW.
- *Idea.* Take the words (xzy)ⁿxy and (xzy)ⁿ and put a caret run of length n + 1 around every
  letter. The two results have the same scattered subwords of length ≤ n. So no pattern of size
  ≤ n separates them, yet only the first is in ρ(L).
- Every pattern of size ≤ 6 was checked exhaustively for n ≤ 6: none separates the two words.
- Relative to N, the argument gives only an Ω(√N) size bound for BW. Whether negation can make a
  bounded least repair smaller than quadratic is open.

### 5.4 Complexity (paper proofs)

The results of this subsection are paper proofs (T21–T23); they are not mechanised (L16).

**Theorem 2 (membership, T21).** Consider deciding τ(L ∩ D) ⊆ L, where:
- L and D are given by NFAs or regular expressions;
- τ is a composition of SFTs whose label predicates can be evaluated in polynomial space
  (membership of a character, emptiness of a Boolean combination), for example the finite
  unions of code-point intervals that RuleProof uses.

This problem is in PSPACE. Some restriction on the labels is necessary: over a label algebra
that is merely decidable, the problem can lie outside PSPACE.

*Proof sketch.* Search the product nondeterministically (Savitch). A configuration consists of:
- a state of the automaton for L ∩ D;
- for each transducer, a state and a position in the output string of its current transition;
- a subset of the states of L's automaton (the right-hand side, complemented on the fly).

Each configuration has polynomial size. For a Sigma rule, robustness holds iff the condition
holds for every realisable assignment v (T1). The assignments can be enumerated in polynomial
space, so robustness of rules is also in PSPACE. ∎

**Theorem 3 (hardness, T22; known, restated).** For rules given by NFAs or regular expressions,
this is upward-closedness under another name, shown PSPACE-complete by Karandikar, Niewerth
and Schnoebelen (2016, Prop. 7.1); we restate it
with a short proof in our terms. Robustness is PSPACE-hard already for a rule given by one
regular expression and an attacker given by one insertion transducer that inserts arbitrary
characters.

*Proof.* By reduction from universality of regular expressions, which is PSPACE-hard (Meyer and
Stockmeyer, 1972, who reduce every context-sensitive language to non-universality) and in PSPACE
(Stockmeyer and Meyer, 1973) [VERIFY]. Given r: if ε ∉ L(r), then L(r) ≠ Σ*, and the reduction
outputs a fixed non-robust instance. Otherwise it outputs the rule L = L(r), with D = Σ*.
Insertion maps {ε} onto Σ*, so τ(L) ⊆ L implies Σ* ⊆ L; and if L = Σ*, the rule is trivially
robust. Hence τ(L) ⊆ L iff L(r) = Σ*. ∎

**Corollary 1 (certificate size, T23).** If every robust instance had a certificate of
polynomial size, checkable in polynomial time, robustness would be in NP, and PSPACE ⊆ NP would
follow. Certificates must therefore be superpolynomial in the worst case unless NP = PSPACE,
for the instance class of Theorem 3.

**Sizes and checking cost.** The least repair has an NFA of size O(|A| · |T₁| ⋯ |T_k|) before
reduction, polynomial for a fixed chain length; regular expressions can be exponentially larger
than NFAs (Ehrenfeucht and Zeiger, 1976; Gruber and Holzer, 2008) [VERIFY], and whether the
images here attain that bound is open (sizes: §8; L14). `check_stage` (§6.3) is polynomial in
|μ| + |D| times edge degrees and class-set sizes, and `check_incl` is
O(|inv| · edges · |class set| · |target state set|) up to map lookups: the checker is polynomial
in the certificate, and it is the certificates that can be large.

## 6. Proof-carrying certificates

### 6.1 Architecture

Following Boyer, Genet and Jensen (IJCAR 2008), in the tradition of proof-carrying code
(Necula, POPL 1997) [VERIFY], an untrusted *producer* (`src/ruleproof/pcert.py`) re-derives the
automata and transducers a verdict rests on, computes their images and inclusions independently
of the decision procedure, and writes a certificate. The checker `pcc-check` consists of
functions defined and proved sound in Coq (`Pcc.v`), extracted to OCaml (`PccExtract.v`) and
wrapped by a parser (`pcc/driver.ml`); it answers verified, rejected or malformed, and a
resource error is never a verdict. A wrong image, invariant or witness is rejected; what is
trusted is that the certified objects are the right ones (§6.6).

### 6.2 The class alphabet

The checker works over a finite alphabet of character *classes*: the producer partitions Σ
and writes every object over class numbers.

**Definition 10 (admissible partition).** A partition of Σ into classes, with class map cls, is
*admissible* for a chain of character-level stages if:

- (i) every guard, automaton label and set output is exactly a union of classes;
- (ii) every character written by a string output forms a singleton class;
- (iii) for every class k in the guard of a case flip, either the flip maps k onto exactly one
  class (when that class is k itself, the flip is then a bijection of k, and the producer
  writes a copy), or k is a singleton whose flip is a fixed word of two or more characters,
  each of which forms a singleton class.

A language L ⊆ Σ* is *class-saturated* if L = {w | cls(w) ∈ M} for a language M of class
words; L then *reflects* M.

The producer starts from the coarsest partition in which every character set of the rule and
the stages is a union of classes, adds the characters written by multi-character flips as
singletons, and refines until flips are class-uniform and onto (`pcert.Partition`,
`_flip_refine`). Strings and multi-character flips become chains of one-character outputs
through fresh states (`csft_of`).

### 6.3 Certificate objects and the checker

All of the following is over class numbers (T9–T13; Coq, `Pcc.v`, no axioms).

NFAs have ε-edges and edges labelled by class sets (interval lists); a transducer edge reads
at most one class from a guard set and writes nothing, a class from a set, or a copy.

*Stage certificates.* For (A, T), a certificate is an NFA B, a map μ from product
configurations (a, t) to states of B, and a set D of dead configurations. `check_stage`
verifies that D is closed under moves and non-accepting; that initial configurations map to
initial states of B (or are dead) and every initial state of B is hit; and that for each mapped
configuration acceptance agrees, every move reaches a mapped configuration along a covering
B-edge (or a dead one), and every B-edge is matched by moves. μ is thus a functional
bisimulation from the live product configurations to B.

> **T9 (`stage_ok`).** If `check_stage A T B μ D` succeeds, then L(B) = T(L(A)).

*Inclusion certificates.* For L(S) ⊆ L(T), a certificate is a set inv of pairs (source state,
set of target states), in the style of antichain algorithms. `check_incl` verifies that initial
states are covered, that accepting source states are paired only with sets containing an
accepting target, and that successors under every class are covered. Target ε-closures use a
fuel-bounded iteration (edges + 1), sound by construction; its exactness belongs to the paper
completeness argument below.

> **T10 (`incl_ok`).** If `check_incl S T inv` succeeds, then L(S) ⊆ L(T).

*Claims.* Stage certificates compose into chains (T11, `chain_ok`). On top of chains the
checker verifies four claims, each with a soundness theorem (T12, T13):

| Claim | What the checker verifies | What it proves |
|---|---|---|
| `robust` (`robust_ok`) | a chain from A and an inclusion of its last automaton in A | T_k ∘ ⋯ ∘ T₁(L(A)) ⊆ L(A) |
| `repair` (`repair_ok`) | a chain and inclusions L(A) ⊆ L(H) and last ⊆ L(H) | P1 and P3 for H |
| `least` (`least_ok`) | `repair`, plus L(H) ⊆ L(A) ∪ L(last), using a verified union construction (`union_lang`) | L(H) = L(A) ∪ chain(L(A)), and L(H) ⊆ H′ for every H′ with P1 and P3 (P5) |
| `evadable` (`evadable_ok`) | c ∈ L(A) by forward simulation, a transducer run per stage from c to x, and a rejection certificate for x | c ∈ L(A), x ∈ chain({c}), x ∉ L(A), hence not robust |

The chain for an assignment group starts with the domain restriction, so for a group with
language L_v the chain image is τ⁺(L_v ∩ D), and `least` certifies ρ(L_v) as defined in §5.1.

*Producing certificates.* Images are forward-bisimulation quotients of the live product
(`pcert.image`), giving (B, μ, D) directly; inclusion invariants come from an antichain search
(`pcert.inclusion`); for `least`, H is the union of A and the last image and the invariants are
embeddings into it (`embedding_inv`). A first producer wrote embeddings that were not ε-closed,
and the checker rejected them: a producer defect led to a rejection, not a false verdict.

**Completeness (T20, paper).** Every true robustness or least-repair statement over these chains
has a certificate: the reachable pairs (q, ε-closed target set) form an invariant, and the
forward-bisimulation quotient of the live product is a valid (B, μ, D). By Corollary 1 such
certificates can be large.

### 6.4 From classes to characters: Proposition A

**Proposition A (T19; Coq, `ClassAbs.v`, no axioms).** Let cls : C → {0, …, n − 1} be a
surjective class map on a character type C, and T a character transducer whose transitions read
at most one character and write nothing, a character from a set, a copy, or a one-character
flip f(c), each also carrying the class guard and output written into the certificate; alpha(T)
keeps only the latter. Assume `wf_tr` for every transition: guards and set outputs are exactly
their class sets; a flip with a class-set output maps guarded characters into those classes and
is onto each of them from every guarded class; a flip written as a copy preserves classes and is
onto within each. Then:

- (`reflects_img`) if L reflects M, then T(L) reflects alpha(T)(M);
- (`reflects_chain`) the same holds for chains;
- (`robust_chars`, `repair_chars`, `least_chars`) if `check_robust`, `check_repair` or
  `check_least` succeeds on the abstracted chain, then robustness, P1 and P3, or P1, P3 and P5
  hold for the character languages {w | cls(w) ∈ L(A)} and {w | cls(w) ∈ L(H)}.

*Proof idea.* Every output position depends on at most one input character. In one direction, a
character run abstracts to a class run (`ctrun_sound`). In the other, a class run is
concretised by choosing input characters (`ctrun_complete`): for a copy, the output character
itself; for a flip, a preimage of the output character in the guarded class, which exists
because the flip is onto; otherwise any character of the class, which exists because cls is
surjective. The concretised input word is in L because L is class-saturated. ∎

Strings and multi-character flips appear in Coq as chains of singleton-set outputs, so
conditions (ii) and (iii) of Definition 10 are instances of the set-output condition;
`wf_nonvacuous` shows the conditions are satisfiable with a genuine flip. Not mechanised: that
character stages writing strings are faithfully expanded into one-output transitions (a short
paper argument: runs correspond one-to-one through the fresh chain states), and that the
producer's partition satisfies `wf`, which the checker cannot test because `wf` mentions
characters.

### 6.5 Runtime checks of the producer's obligations

The producer-side obligations are checked at run time on every certificate, by code written
separately from the producer.

- `pcert.check_wf` re-derives the conditions of Definition 10 for the actual character stages
  from the raw JavaScript case-flip table and the partition, without using the refinement code:
  the classes partition the code space, labels and set outputs are exact class unions, string
  characters are singletons, and each flip class has a uniform multi-character word over
  singletons or an image equal to one class.
- `pcert.check_csft` re-derives alpha of each stage's one-output expansion and requires the
  emitted class transducer to have exactly those paths (as a multiset), the same initial and
  final states, and fresh states only as chain interiors.

Records carry the flags `wf_checked` and `csft_checked`, and both checks raise exceptions, so
they run under `python -O`. Tests show that they reject the defective partition of §6.7, a
non-onto flip, a tampered set output, a dropped chain step, and a stale-cache transducer that
`check_wf` alone accepted. A second, pointwise implementation of `check_wf` sharing no code with
it agrees with it on one pair per tool profile of the re-run records
(`experiments/infinity/scripts/wf_bruteforce.py`). The checks
are about 200 lines of unverified Python: they replace trust in the producer by trust in shorter,
independent code, and with `reflects_chain` they cover the producer-side obligation of
Proposition A except the one-output expansion (§6.4).

**Character-level certificates (PCC 2).** A second certificate format moves both checks into
the verified checker (`CharStage.v`, T19a; Coq, no axioms).
- The certificate carries the character-level one-output expansion of every stage: guard,
  output and kind tables, and a one-character case-flip table. The checker computes each class
  transducer as alpha of the character transducer, so the second check holds by construction.
- The checker decides `wf` itself. Call two characters equivalent when every segment start of
  the class function is at most both or at most neither. Everything `wf` refers to agrees on
  equivalent characters, provided the interval bounds and flip-table entries (and their
  successors) are segment starts. Every character is equivalent to a start, so `wf` holds for
  all characters iff it holds on the starts.
- The theorems `robust_c_ok`, `repair_c_ok` and `least_c_ok` give the character-level verdicts
  with every premise of Proposition A discharged.
- The producer's certificates are verified. Certificates with a guard widened by one code
  point, a changed or deleted flip entry, or a changed set output are rejected.
- A real 317-class chain is checked in 6 s of CPU, against about 5 s for its class-level
  certificate.
- All corpus results reported in §8 use PCC 1. Re-certifying them in PCC 2 is registered as
  E1c [PENDING].
- What PCC 2 does not remove: the claim that the certificate's character stages and flip table
  are those of the generator model, which includes the one-output expansion of §6.4.

### 6.6 Extraction, outcomes and the trusted computing base

**Extraction.** `PccExtract.v` extracts the checking functions to OCaml, with `nat` mapped to
`int` and `Nat.max`/`Nat.min` mapped to OCaml's native functions by extraction directives (unary
versions made large certificates slow and stack-hungry). The parser rejects negative numbers
and numbers of 2⁴⁰ or more.

**Outcomes.** A pair is ROBUST (certified), CERTIFIED_REPAIR or OPTIMAL_REPAIR when every
realisable group has a verified `robust`, `repair` or `least` certificate. When certifying a
ROBUST verdict yields a τ⁺ counterexample, it is re-checked against the
exact generator on one concretisation (the least character of each class). EXACT is conclusive
(label UNSOUND?: the engine's verdict is refuted); SPURIOUS_FOR_REPRESENTATIVE is not (L22).
Neither yields a CERTIFIED verdict.

**Trusted computing base.** To *accept* a certified statement about classes and automata, one
trusts:

1. the Coq 8.18 kernel, the extraction (with `nat` mapped to `int` and the `max`/`min`
   directives) and the OCaml compiler and runtime (L12);
2. the parser `pcc/driver.ml`. Its validation of the class table does not matter for the
   class-level statement, because the Coq checker never reads the table.

To *interpret* the statement as being about a Sigma rule and ArgFuscator, one further trusts
the binding:

3. RuleProof's Sigma compiler and the translation of atoms to automata, including case folding
   (L08);
4. the generator model: the stage transducers, and the claim τ_p ⊆ τ⁺_p (T25; L02);
5. for PCC 1 certificates, that the producer meets the conditions of Proposition A
   (sufficiency proved in Coq, instances re-checked at run time, §6.5); for PCC 2 certificates
   the checker decides them, and what remains is that the character stages and the flip table
   in the certificate are the model's. In both formats: the producer code that builds the certified
   objects (stage composition, character-set extraction, conversion to classes). The checker
   does *not* bind a certificate to a rule or profile: it verifies whatever objects the file
   contains, and the `meta` lines naming rule, tool and profile are unchecked text (L21);
6. the solver's claims that skipped assignment groups are unrealisable; their number is
   reported per certificate set (L13). The reduction itself is Theorem 1;
7. the definition of the trimmed domain, when used, and the BMP restriction (L09, L20).

"Certified" therefore means: certified for the objects that the producer built from the rule
and the profile. A binding checker that rebuilt those objects independently would remove item 5
from the binding (L21).

### 6.7 Internal falsification and negative results

**Adversarial review of the checker.** An internal review by an AI agent instructed to falsify
the work (not independent peer review; L17) attacked the checker with adversarial certificates,
re-extracted it byte-identically, and found no false class-level claim accepted. It did find
that a first version of the class abstraction was wrong for multi-character case flips
(ß → "SS"): the 'S' written by the flip shared a class with 'I', so the class-level image
over-approximated the character-level one, and a VERIFIED `least` claim could be false at
character level (the least repair of {ß} under optional flipping accepted "II"). Robustness
claims were unaffected, since over-approximation keeps them sound. The defect was fixed before
any least-repair experiment, with regression and differential tests; the differential test also
exposed a stale flip-word cache in the producer. We report this as a negative result:
proof-carrying checking at class level does not protect against an incorrect abstraction outside
the checker. Proposition A is now machine-checked, and its conditions are checked at run time
(PCC 1) or by the verified checker (PCC 2), but the lesson applies to every component of the
binding.

**A defect found in the decision procedure.** The certificate layer also found a soundness
defect in the decision procedure it was built to certify. For one SigmaHQ rule (finding F1; its
identity is withheld pending a disclosure decision), the producer could not certify a ROBUST
verdict: its τ⁺ counterexample re-checked as an exact generator counterexample. The cause was the
decision procedure's over-approximation of multi-character case flips, which had omitted exactly
these outputs (R2-3, §4.5). As §7 argues, the evasion is most likely an artefact of the
generator's case semantics rather than an operational one (L25). After the fix, the earlier
pipeline was discarded and re-run. Among the 148 ROBUST verdicts computed before the fix,
the certifier verified 133. The other 15 (10%) all came from this one rule, across 13 tools,
and each had an exact counterexample (`experiments/infinity/data/certify_summary.json`).
[PENDING: the v2/v3 comparison over all pairs, `compare_v2_v3.py`]. The lesson is the one
proof-carrying code promises: a certifier that is implemented independently of the decision
procedure, with an exact re-check of its failures, catches errors that testing of the decision
procedure missed. The checker itself would not have caught the defect, because it lies upstream
of the certified objects.

## 7. Threats to validity

The threats to validity are:

- the generator model: a transliteration, checked against the real generator in E12
  [RESULT PENDING];
- attacker scope: an earlier version of τ⁺ admitted only command lines whose first token is
  the executable's own basename, which ArgFuscator does not require. The independent v3
  cross-check found 1,987 replay-confirmed contradictions, all on other first tokens. With the
  first token unrestricted (E10), 19 of 257 trimmed-domain ROBUST verdicts (7.4%) became
  EVADABLE and 1 UNDETERMINED (memory limit), all from 4 of the 62 rules with a ROBUST unit.
  These are counts over all ROBUST units, not a sample; because units cluster by rule, the
  rule-level count is given beside the unit-level one rather than a binomial interval. ROBUST
  verdicts and their certificates are reported under the unrestricted scope (ii) (L28). The E0
  tables of EVADABLE, UNDETERMINED and TIMEOUT units, the hardening (E11 re-checks P3 under
  scope (ii)) and the least repairs of E2 are under scope (i) unless a table says otherwise;
- case semantics: RandomCase uses JavaScript's multi-character upper-casing, whose execution
  equivalence on Windows is doubtful; verdicts that depend on it are generator-relative (L25,
  E5);
- execution equivalence (ArgFuscator's own claim);
- the BMP restriction;
- IpToHex over-approximation;
- regex dialect: the emitted regexes use Python-only syntax and do not load in pySigma 2.4; as
  emitted, 7 of 258 hardened rules load. A validated translation loads for 257 of 258 in the
  Splunk, Kusto and SQLite backends (one regex has no portable translation) and agrees with RE2 and PCRE2 on all 537,256 sampled strings
  each (`experiments/infinity/data/backend_check.json`). Lucene (9 of 258 convert) and real
  SIEMs were not run;
- benign precision (empirical only);
- procedure-level attacks (out of scope);
- all reviews were internal.

## 8. Evaluation

The registered experiments, their predictions, budgets and amendments are listed in
`EXPERIMENT_REGISTRY.md`, which takes precedence over this section. Two reporting rules hold
throughout:
- Units are (rule, tool, profile) triples. They cluster by rule, so each count is given with its
  rule-level count, and no interval treats the units of a census as independent trials (CH-B-6).
- Every count separates trivial verdicts, from rules with no `CommandLine` atom, from the others
  (L29).

The evaluation answers five research questions:
- **RQ1.** How robust is the SigmaHQ `process_creation` corpus against the generator?
- **RQ2.** Can the verdicts be trusted?
- **RQ3.** Does the generator model match the real generator and Windows?
- **RQ4.** What do least repairs and the iterated attacker change?
- **RQ5.** What do repairs cost when deployed?

### 8.1 RQ1: robustness of the corpus (E0, E10)

*Cohort.*
- 768 (rule, tool) pairs from 406 rules that mention a tool ArgFuscator models.
- 813 (rule, tool, profile) units per domain.
- 240 s per unit, scope (i) (first token fixed).

**Table 8.1.** Full attacker (10 modifiers), trimmed domain, profile level.

| Stratum | Rules | Units | ROBUST | EVADABLE | UNDET. | TIMEOUT | ERROR |
|---|---|---|---|---|---|---|---|
| no `CommandLine` atom | 55 | 232 | 232 | 0 | 0 | 0 | 0 |
| `CommandLine` atom | 351 | 581 | 25 | 457 | 54 | 31 | 14 |
| total | 406 | 813 | 257 | 457 | 54 | 31 | 14 |

The all-domain row and the two weaker attackers are in the registry (E0, L29 stratification).

*Findings.*
- **Non-trivial rules are overwhelmingly evadable.** Among the 581 units that constrain the
  command line, 457 are EVADABLE and 25 are ROBUST. Every EVADABLE verdict carries a witness that
  replays through the generator model: 457 of 457 CONFIRMED.
- **Robust non-trivial rules are rare.**
  - Releasing the first token (scope (ii), E10) flips 19 of the 257 ROBUST units to EVADABLE.
    The 19 flips come from 4 of 62 rules; 1 unit is UNDETERMINED.
  - Of the 237 units that stay ROBUST, 232 are trivial. The non-trivial certified cases are 5
    units from 3 rules.
- **Attacker ablation.** The six-modifier attacker gives the same verdict on every jointly
  decided unit (712 trimmed). The four-modifier "regular" attacker misses 9 trimmed evasions,
  which need FilePathTransformer or Sed. No unit is ROBUST under the full attacker and
  EVADABLE under a weaker one. Monotonicity therefore holds, as it must.
- **Unknowns.** 99 of the 581 non-trivial units (54 UNDET., 31 TIMEOUT, 14 ERROR) are undecided.
  They are reported as such, never as robust or evadable.

### 8.2 RQ2: trust in the verdicts (E1, E1c, E1-ii, E8, A1, E10-X)

- **Certification of every ROBUST verdict.**
  - Scope (i), class level (E1): 257 of 257 units CERTIFIED. That is 278 groups, each VERIFIED
    by the Coq-extracted checker, with a median of 16.1 s per unit.
  - Scope (i), character level (E1c): the same 257 units and 278 groups. The checker itself
    checks the conditions of Proposition A, so the Python re-checks leave the trusted base.
    Checking costs about 3 times as much (median ratio 3.05).
  - Scope (ii) (E1-ii): all 237 units E10 left ROBUST are CERTIFIED (238 groups). 18 of the 19
    flips have exact counterexamples. Two units timed out at 900 s.
  - These are censuses, not samples: every ROBUST verdict was submitted.
- **Two code paths agree.** OMEGA's universal decision and the certificate producer with the
  extracted checker never disagree on a unit both decided (E1-ii against E10).
- **Rule binding (E8).** An independent clean-room binder confirms that each certificate is about
  its rule: 278 of 278 bound (scope (i), PCC 2) and 238 of 238 (scope (ii)). Model binding is
  not built (L21).
- **Reproduction.**
  - All 511 ROBUST units of E0 were re-decided at HEAD: 511 reproduced (audit A1).
  - Certificate production is deterministic: 278 of 278 regenerated certificates are
    byte-identical.
  - Reproduction is not evidence of correctness. Certification and binding carry that weight.
- **A negative result that the method caught.** On the records produced before the R2-3 fix,
  E1 found 15 ROBUST verdicts with exact counterexamples. The cause was an unsound gadget for
  multi-character case flips. It was fixed, and E0 was re-run from the start (§6.7).

### 8.3 RQ3: fidelity of the model (E12, E9, E5)

- **Real generator as oracle (E12).**
  - Inputs: 41 harmless commands, and 68 models × 250 synthetic commands. Each is tokenised by
    ArgFuscator's own `CommandTokenise`.
  - ArgFuscator's own TypeScript (commit `aeca415`) generates variants: 500 per input for the
    harmless commands and 10 per input for the synthetic ones. It runs every modifier alone and
    all modifiers in the UI's order.
  - Each output is tested for membership in τ⁺ (scope (ii)) and in the exact per-command
    closure.
  - [RESULT PENDING: E12 runs 2 and 3. The registered measure is the number of in-domain outputs
    outside τ⁺, with distinct inputs and cells, each miss root-caused.]
  - The smoke data already show two in-domain defects of model v3. The renderer decides the
    separator from a token's final last character. Sed's case-insensitive index is misaligned
    after characters whose upper case expands. Model v4 (respacing; domain D4 without those
    102 characters) is checked in run 3. Its result is secondary evidence, because v4 was
    designed from the smoke data.
  - Modifier order: the UI lets a user drag-reorder the modifiers. τ is the default-order
    generator, and reordered use is outside the model (L30).
- **Windows semantics (E9).** On GitHub-hosted Windows Server 2025, 4,220 generator variants of
  harmless commands were executed beside their originals (two identical runs):
  - 3,990 are strictly output-equivalent (94.5%).
  - A post-hoc classification of the 230 others: 99 differ only in echoed case and 101 only in
    echoed paths or spacing. At least 30 are behavioural failures, for example reg with
    CharacterInsertion, extrac32 with QuoteInsertion and expand with Sed.
  - So τ over-approximates what Windows executes. EVADABLE witnesses are generator evasions,
    not necessarily working attacks (L25).
  - net.exe rejects `stop` spelled with the ligatures U+FB05 and U+FB06. JavaScript case mappings
    to several characters are therefore not Windows case variants.
- **Case semantics (E5).** [PENDING: registered and queued. Non-ROBUST units are re-decided
  with the multi-character case mappings removed.]

### 8.4 RQ4: least repairs and the iterated attacker (E2, E3, E11)

- **Hardening under scope (ii) (E11).** 389 records re-run with the first token released:
  - The emitted YAML is identical in all 379 emitted records.
  - P3 (the hardened rule is robust): 274 stay true (223 rules) and 0 become false. 99 stay
    false (89 by filter entry, 10 residual). 1 undecided record becomes true, and 15 stay
    undecided.
- **Least repairs (E2).** [PENDING: 457-position run, sharded across four accounts. The final
  counts and the containment comparison come from `merge_e2_shards.py`.] Interim, on the two
  fltmc rules:
  - every least repair attempted was VERIFIED;
  - OMEGA's hardened rule equalled the least repair in 2 of 9 compared groups and contained it
    in 7 of 9.
- **Iterated attacker (E3).** [PENDING: final.] Interim, on 12 least repairs: 2 decided not
  closed under τ⁺, 8 over the closure budget, 2 undecided.

### 8.5 RQ5: deployment cost (E4, E7, E6)

- **Back-end dialects (E4).** As emitted, pySigma loads 7 of 258 hardened rules: RE2 rejects
  `\u`. After portable translation:
  - 257 of 258 rules convert with the Splunk, Kusto and SQLite back-ends;
  - 1,813 of 1,814 regexes are validated;
  - RE2 and PCRE2 agree with the reference on all 537,256 samples each.
  Lucene converts 9 rules, because pySigma's Lucene translator rejects `\x` in classes.
- **Least repairs as regular expressions (E7-A1).** None of the non-trivial least repairs could
  be written as one regular expression within the caps: 20,000 DFA states, then 2,000,000
  characters by state elimination.
  - Of the 122 VERIFIED repairs converted, 5 are universal (trivial), 115 exceed the caps and 2
    hit resource errors.
  - A least repair is exact but is not a Sigma rule a back-end can run. It needs an automaton
    matcher, or an approximation that gives up minimality. This is a practical cost of
    optimality, and the case for OMEGA-style hardened rules, which do deploy (E4).
  - [PENDING: E7 execution of B0 and H in pySigma's SQLite back-end; the remaining E2 repairs.]
- **Baselines and false positives (E6, E6-A1).** [PENDING: decisions for B1–B3 and H over 1,418
  units, and OpTC benign false positives; running.]

## 9. Related work

The artifact's prior-art matrix (`docs/infinity/PRIOR_ART_MATRIX.md`), compiled by an AI agent
and checked only internally, details each comparison; every citation here must be verified by
the author (L18).

**Empirical evasion and generators.** AMIDES ("You Cannot Escape Me", Uetz et al., USENIX
Security 2024) [VERIFY] studies evasions of SIEM rules and trains a classifier that flags likely
evasions; it gives statistical evidence, with no decision procedure, repair or certificate.
SPECTRA ("Catch Me If You Can", Shoaib et al., IEEE S&P 2026) [VERIFY] generates evasions by
procedure-level re-realisation. It formalises semantic preservation over effect graphs, but not
the semantics of detection rules, and offers no decision procedure or repair. It matters for
significance rather than novelty: robustness against ArgFuscator, which varies the arguments of
one tool, does not imply robustness against re-realisation, which varies the tool (L01).
ArgFuscator (Beukema; blog and tool, 2025; Nullcon 2025) [VERIFY], our threat model, checks
execution equivalence empirically but has no formal semantics and does not evaluate rules.
Invoke-DOSfuscation (Bohannon, Black Hat Asia 2018) and Revoke-Obfuscation (Bohannon and Holmes, Black Hat USA 2017) [VERIFY] provide
generators and machine-learned detection. Ordeal (PrincipleBreach, GitHub 2026) [VERIFY]
mutation-tests Sigma rules and suggests unchecked fixes, the closest practical framing of
certified hardening; `windash` and similar modifiers are hand-built, uncertified widenings.
Prelipcean and Dima (FROM 2025, EPTCS 427) [VERIFY] verify detections against attack trees with
CADP, without string obfuscation or repair.

**Recent work on detection rules (2026).** Several 2026 works are close in topic but differ in
kind from ours.
- Ghaffarzadegan et al. (ARMS, arXiv 2026) [VERIFY] generate variant rules for related
  techniques. Their variants cover alternative procedures and are tested empirically against
  technique variations; they are not shown to cover every obfuscation of a modelled attacker.
- Long and Evans (arXiv 2026) [VERIFY] study how Sigma and Splunk rules evolve. Dhananjeyan and
  Kumaran (arXiv 2026) [VERIFY] show that exclusions accumulate in SigmaHQ. Both relate to our
  observation that a filter can be the target of an evasion (§3). Neither decides robustness.
- Maiorano (arXiv 2026) [VERIFY] synthesises Sigma rules from attack-simulation findings.
- Outrata et al. (NLPAICS 2026) [VERIFY] detect obfuscated command lines with a small
  transformer model on real telemetry. Like AMIDES, this flags likely obfuscation statistically;
  we give exact guarantees for a modelled attacker, and the two are complementary.

**Robustness with respect to transformations.** Rubin, Jha and Miller (ACSAC 2004; IEEE S&P
2005) [VERIFY] express attack transformations as inference rules and check signatures against a
transformation-closed attack language at network-session level. The S&P 2005 paper decides
signature completeness exactly with automata, including inclusion up to a bounded edit distance,
but has no certificates, no transducer model of a command-line generator and no repair theory; this is the closest conceptual prior work for our
decision and hardening. Dalla Preda, Christodorescu, Jha and Debray (POPL 2007) [VERIFY] define
soundness and completeness of a malware detector with respect to obfuscation classes, for
binaries and without decision or repair. Definition 5 is an instance of this prior notion.

**String analysis with transducers.** SFTs and their algorithms are due to Veanes et al. (POPL
2012) [VERIFY]. BEK (Hooimeijer et al., USENIX Security 2011) [VERIFY] asks with SFTs whether a
sanitizer can output an attack string, our kind of question posed for sanitizers and without
repair. Argyros et al. ("Back in Black", IEEE S&P 2016; SFADiff, CCS 2016) [VERIFY] learn filter
models and search for evasions, without exactness or certified repair. OSTRICH (Chen et al.,
POPL 2019) [VERIFY] is an alternative transducer-based engine. Antichain inclusion (De Wulf et
al., CAV 2006; Abdulla et al., TACAS 2010) [VERIFY] is used as published.

**Automata-based repair.** Yu, Alkhalaf and Bultan (ICSE 2011) and Alkhalaf, Aydin and Bultan
(ISSTA 2014) [VERIFY] synthesise sanitizer patches with automata; the idea of repairing string
checks with automata is theirs, though not for detection rules or with proof-carrying checks.
RFixer (Pan et al., OOPSLA 2019) [VERIFY] repairs regular expressions minimally from examples,
without an adversary. A3T (Zhang, Albarghouthi and D'Antoni, ICML 2020) [VERIFY] and Pierazzi et
al. (IEEE S&P 2020) [VERIFY] are machine-learning analogues.

**Iteration and regular model checking.** The iterated attacker of §5.2 is the setting of
regular model checking (Bouajjani, Jonsson, Nilsson and Touili, CAV 2000; Kesten et al.,
TCS 2001; the survey by Abdulla, Jonsson, Nilsson and Saksena, CONCUR 2004; abstract regular model checking, Bouajjani, Habermehl and
Vojnar, CAV 2004) [VERIFY], which studies iterated transducers, acceleration and abstraction.
That τ*(L) can be non-regular and that iterated robustness is undecidable in general are
folklore there (T24). Regular inductive invariants have been used as certificates in that
setting (Neider and Jansen, NFM 2013; Chen, Hong, Lin and Rümmer, FMCAD 2017) [VERIFY], without
a proof-assistant checker. Proposition 4(c) is an elementary fixpoint fact that avoids computing τ* when the least
one-shot repair is closed.

**Certified checking.** Our architecture is that of Boyer, Genet and Jensen ("Certifying a Tree
Automata Completion Checker", IJCAR 2008) [VERIFY] and Boichut et al. (ICFEM 2012) [VERIFY]: an
untrusted tool's automaton over-approximation of reachable terms is verified by a Coq-proved
checker extracted to OCaml. They treat tree automata and rewriting; we treat chains of symbolic
transducers over classes, exact images and least repairs. The methodology goes back to
proof-carrying code (Necula, POPL 1997) and certifying algorithms (McConnell et al., Computer
Science Review 2011) [VERIFY]. HKC (Bonchi and Pous, POPL 2013) [VERIFY] gives Coq-formalised
coinductive certificates for NFA equivalence, and Braibant and Pous (LMCS 2012) and Nipkow and
Traytel (ITP 2014) [VERIFY] verify regular-expression equivalence; none handles transducers. The
internal prior-art search and an independent citation audit found no certified
antichain-inclusion checker; absence is not proof.

**Language theory.** Rational images of regular languages are regular (Elgot and Mezei, 1965)
[VERIFY]. Equivalence of rational transducers is undecidable in general (Griffiths, 1968) and
decidable in the finite-valued case (Weber, 1993) [VERIFY]. Upward closures in the subword order are
regular (Haines, 1969) [VERIFY]. Universality of regular expressions is PSPACE-complete (Meyer
and Stockmeyer, 1972; Stockmeyer and Meyer, 1973) [VERIFY], and regular expressions for NFA languages can be exponentially larger than the
automata (Ehrenfeucht and Zeiger, 1976; Gruber and Holzer, 2008) [VERIFY]. The class W⁺ of §5.3
is level 1/2 of the dot-depth hierarchy (polynomial closure), whose membership is decidable
(Pin and Weil) and whose separation and covering problems are
decidable (Place and Zeitoun) [VERIFY Pin–Weil; Place–Zeitoun; bibliographic details not in the
artifact]. Theorem W(b) is an instance of this theory; parts (c) and (d) are its application to
rule repair.

**Positioning.** Subject to the author's verification of the citations, we believe three things
are new: the exact robustness decision for Sigma semantics against a formal model of a
published generator, with replayed counterexamples; the mechanised negative result that Sigma's
wildcard fragment admits no least or minimal robust repair, even for one modifier and under
case-insensitive matching; and certificates for chains of symbolic transducers over classes,
with exact image certificates that make least repair checkable by a Coq-extracted checker. The
robustness notion, the transducer technique, the regularity of least repairs, the iteration
theory and the checker architecture are borrowed.

## References

Bibliographic details were checked against public records on 2026-12-05
(CITATION_CHECK.md). Items marked [CHECK] are still open; the author verifies all entries.

1. P. A. Abdulla, Y.-F. Chen, L. Holík, R. Mayr, T. Vojnar. When simulation meets antichains. TACAS 2010, LNCS 6015, pp. 158–174. doi:10.1007/978-3-642-12002-2_14.
2. P. A. Abdulla, B. Jonsson, M. Nilsson, M. Saksena. A survey of regular model checking. CONCUR 2004, LNCS 3170, pp. 35–48. doi:10.1007/978-3-540-28644-8_3.
3. M. Alkhalaf, A. Aydin, T. Bultan. Semantic differential repair for input validation and sanitization. ISSTA 2014, pp. 225–236.
4. G. Argyros, I. Stais, S. Jana, A. D. Keromytis, A. Kiayias. SFADiff: Automated evasion attacks and fingerprinting using black-box differential automata learning. CCS 2016, pp. 1690–1701. doi:10.1145/2976749.2978383.
5. G. Argyros, I. Stais, A. Kiayias, A. D. Keromytis. Back in Black: Towards formal, black box analysis of sanitizers and filters. IEEE S&P 2016, pp. 91–109. doi:10.1109/SP.2016.14.
6. W. Beukema. ArgFuscator (tool and models), https://argfuscator.net; model commit aeca415b04f40246232bb3c37798f54664c5c940. Talk "Will It Run?", Nullcon Goa 2025. [CHECK: launch blog date]
7. D. Bohannon. Invoke-DOSfuscation: Techniques FOR %F IN (-style) DO (S-level CMD obfuscation). Black Hat Asia 2018.
8. D. Bohannon, L. Holmes. Revoke-Obfuscation: PowerShell obfuscation detection (and evasion) using science. Black Hat USA 2017.
9. Y. Boichut, B. Boyer, T. Genet, A. Legay. Equational abstraction refinement for certified tree regular model checking. ICFEM 2012. doi:10.1007/978-3-642-34281-3_22.
10. F. Bonchi, D. Pous. Checking NFA equivalence with bisimulations up to congruence. POPL 2013, pp. 457–468.
11. A. Bouajjani, P. Habermehl, T. Vojnar. Abstract regular model checking. CAV 2004, LNCS 3114, pp. 372–386. doi:10.1007/978-3-540-27813-9_29.
12. A. Bouajjani, B. Jonsson, M. Nilsson, T. Touili. Regular model checking. CAV 2000, LNCS 1855, pp. 403–418. doi:10.1007/10722167_31.
13. B. Boyer, T. Genet, T. Jensen. Certifying a tree automata completion checker. IJCAR 2008, LNCS 5195.
14. T. Braibant, D. Pous. Deciding Kleene algebras in Coq. Logical Methods in Computer Science 8(1:16), 2012. doi:10.2168/LMCS-8(1:16)2012.
15. T. Chen, M. Hague, A. W. Lin, P. Rümmer, Z. Wu. Decision procedures for path feasibility of string-manipulating programs with complex operations. Proc. ACM Program. Lang. 3(POPL), 2019. doi:10.1145/3290362.
16. Y.-F. Chen, C.-D. Hong, A. W. Lin, P. Rümmer. Learning to prove safety over parameterised concurrent systems. FMCAD 2017, pp. 76–83. doi:10.23919/FMCAD.2017.8102244.
17. M. Dalla Preda, M. Christodorescu, S. Jha, S. Debray. A semantics-based approach to malware detection. POPL 2007. doi:10.1145/1190216.1190270. [CHECK: start page 376 or 377]
18. M. De Wulf, L. Doyen, T. A. Henzinger, J.-F. Raskin. Antichains: A new algorithm for checking universality of finite automata. CAV 2006, LNCS 4144, pp. 17–30. doi:10.1007/11817963_5.
19. A. Ehrenfeucht, P. Zeiger. Complexity measures for regular expressions. J. Comput. Syst. Sci. 12:134–146, 1976.
20. C. C. Elgot, J. E. Mezei. On relations defined by generalized finite automata. IBM J. Res. Dev. 9(1):47–68, 1965. doi:10.1147/rd.91.0047.
21. T. V. Griffiths. The unsolvability of the equivalence problem for Λ-free nondeterministic generalized machines. J. ACM 15(3):409–413, 1968. doi:10.1145/321466.321473.
22. H. Gruber, M. Holzer. Finite automata, digraph connectivity, and regular expression size. ICALP 2008, LNCS 5126, pp. 39–50. doi:10.1007/978-3-540-70583-3_4.
23. L. H. Haines. On free monoids partially ordered by embedding. J. Combin. Theory 6:94–98, 1969. doi:10.1016/S0021-9800(69)80111-0.
24. P. Hooimeijer, B. Livshits, D. Molnar, P. Saxena, M. Veanes. Fast and precise sanitizer analysis with BEK. USENIX Security 2011.
25. Y. Kesten, O. Maler, M. Marcus, A. Pnueli, E. Shahar. Symbolic model checking with rich assertional languages. Theor. Comput. Sci. 256(1–2):93–112, 2001. doi:10.1016/S0304-3975(00)00103-1.
26. R. M. McConnell, K. Mehlhorn, S. Näher, P. Schweitzer. Certifying algorithms. Computer Science Review 5(2):119–161, 2011. doi:10.1016/j.cosrev.2010.09.009.
27. A. R. Meyer, L. J. Stockmeyer. The equivalence problem for regular expressions with squaring requires exponential space. 13th SWAT, 1972, pp. 125–129. doi:10.1109/SWAT.1972.29. [CHECK: that it contains the PSPACE result for plain expressions]
28. MITRE. ATT&CK T1027.010, Obfuscated Files or Information: Command Obfuscation. https://attack.mitre.org/techniques/T1027/010 [version and access date to add].
29. G. C. Necula. Proof-carrying code. POPL 1997, pp. 106–119. doi:10.1145/263699.263712.
30. D. Neider, N. Jansen. Regular model checking using solver technologies and automata learning. NFM 2013, LNCS 7871, pp. 16–31. doi:10.1007/978-3-642-38088-4_2.
31. T. Nipkow, D. Traytel. Unified decision procedures for regular expression equivalence. ITP 2014, LNCS 8558, pp. 450–466. doi:10.1007/978-3-319-08970-6_29.
32. R. Pan, Q. Hu, G. Xu, L. D'Antoni. Automatic repair of regular expressions. Proc. ACM Program. Lang. 3(OOPSLA), 2019. doi:10.1145/3360565.
33. F. Pierazzi, F. Pendlebury, J. Cortellazzi, L. Cavallaro. Intriguing properties of adversarial ML attacks in the problem space. IEEE S&P 2020, pp. 1332–1349. doi:10.1109/SP40000.2020.00073.
34. J.-É. Pin, P. Weil. Polynomial closure and unambiguous product. Theory Comput. Syst., 1997. doi:10.1007/BF02679467 (conference version: ICALP 1995, doi:10.1007/3-540-60084-1_87). [CHECK: volume and pages; that it gives the equational characterisation used]
35. T. Place, M. Zeitoun. Generic results for concatenation hierarchies. Theory Comput. Syst. 63(4):849–901, 2019 (arXiv:1710.04313) (Thm 6.1: separation and covering at level 1/2). [CHECK: pages and theorem number against the paper]
36. D.-B. Prelipcean, C. Dima. Bridging threat models and detections: Formal verification via CADP. FROM 2025, EPTCS 427, pp. 59–78.
37. PrincipleBreach. Ordeal: adversarial test harness for Sigma detection rules. https://github.com/PrincipleBreach/ordeal, 2026 (MIT). [commit to add]
38. RuleProof (software). https://github.com/DKtech-dev/RuleProof [archived release to cite; anonymise for review].
39. S. Rubin, S. Jha, B. P. Miller. Automatic generation and analysis of NIDS attacks. ACSAC 2004, pp. 28–38. doi:10.1109/CSAC.2004.9.
40. S. Rubin, S. Jha, B. P. Miller. Language-based generation and evaluation of NIDS signatures. IEEE S&P 2005, pp. 3–17. doi:10.1109/SP.2005.10.
41. M. Shoaib, H. S. Muthusamy, T. Alkhatib, W. U. Hassan. Catch me if you can: Detector-resistant evasion via semantics-preserving command re-realization. IEEE S&P 2026.
42. SigmaHQ. Sigma specification, https://github.com/SigmaHQ/sigma-specification; Sigma rule repository, https://github.com/SigmaHQ/sigma, commit 9688134317a26242bf6e3a1a047e2a4451fcd648 (rules under DRL 1.1).
43. R. Uetz, M. Herzog, L. Hackländer-Jansen, S. Schwarz, M. Henze. You cannot escape me: Detecting evasions of SIEM rules in enterprise networks. USENIX Security 2024, pp. 5179–5196.
44. M. Veanes, P. Hooimeijer, B. Livshits, D. Molnar, N. Bjørner. Symbolic finite state transducers: Algorithms and applications. POPL 2012. doi:10.1145/2103656.2103674. [CHECK: author order]
45. A. Weber. Decomposing finite-valued transducers and deciding their equivalence. SIAM J. Comput. 22(1):175–202, 1993. doi:10.1137/0222014.
46. F. Yu, M. Alkhalaf, T. Bultan. Patching vulnerabilities with sanitization synthesis. ICSE 2011. [CHECK: pages]
47. Y. Zhang, A. Albarghouthi, L. D'Antoni. Robustness to programmable string transformations via augmented abstract training. ICML 2020, PMLR 119:11023–11032.
48. S. Ghaffarzadegan, B. Nour, M. Pourzandi, M. Debbabi, C. Assi. Automated rule mutation for emerging attack variants using infrastructure-aware technique proximity. arXiv:2610.24162, 2026.
49. M. Long, D. Evans. Evolution of log-based detection rules in public repositories. arXiv:2605.05383, 2026.
50. Sudaroli Dhananjeyan, Kumaran U. The exclusion ratchet: False-positive suppression accumulates and persists in detection rule repositories. arXiv:2608.31062, 2026.
51. A. C. Maiorano. From attack simulation to SIEM rule: Deterministic detection-as-code synthesis with probe-level traceability. arXiv:2606.05252, 2026.
52. Outrata, Štěpánková, Polák, Kopp. Command-line obfuscation detection in real-world telemetry under extreme class imbalance. NLPAICS 2026, pp. 74–87. [CHECK: first names; arXiv:2408.02637 is an earlier, different paper and is not cited]
53. L. J. Stockmeyer, A. R. Meyer. Word problems requiring exponential time. STOC 1973, pp. 1–9. [CHECK: pages]
54. D. Wagner, P. Soto. Mimicry attacks on host-based intrusion detection systems. ACM CCS 2002, pp. 255–264. [CHECK: pages]
55. P. Letouzey. A new extraction for Coq. TYPES 2002, LNCS 2646, pp. 200–219. [CHECK: pages]
56. Ecma International. ECMA-262, ECMAScript Language Specification (String.prototype.toUpperCase). [CHECK: edition matching the Node/ICU version used]
57. The Unicode Consortium. The Unicode Standard, Version 17.0 (SpecialCasing.txt, CaseFolding.txt). [CHECK]
58. ArgFuscator source code and models at the pinned commit (GPL-3.0). [CHECK: URL and commit hash from the artifact]
59. pySigma 2.4.0 and its Splunk, Elasticsearch, Kusto and SQLite back-ends; RE2; PCRE2 (software versions in the artifact). [CHECK]
60. DARPA OpTC (corrected release), doi:10.57745/UXCWOC, CC-BY 4.0. [CHECK: dataset citation form]
61. AMIDES public data (SOCBED benign and attack samples) accompanying Uetz et al. 2024. [CHECK: URL and version]
62. P. Karandikar, M. Niewerth, Ph. Schnoebelen. On the state complexity of closures and interiors of regular languages with subwords and superwords. Theor. Comput. Sci., 2016 (arXiv:1406.0690), Prop. 7.1. [CHECK: volume and pages]
63. S. Kan, A. W. Lin. Certified symbolic finite transducers: formalization and applications to string analysis. CPP 2026 (arXiv:2504.07203). [CHECK: pages]
64. P. Cousot, R. Cousot. Abstract interpretation frameworks. J. Log. Comput. 2(4):511–547, 1992. [CHECK]
65. [The author's earlier manuscript on Sigma rule edit semantics, under review; cite per the venue's anonymity rules.]

[Also used, to add as references: the AMIDES data and code (github.com/fkie-cad/amides, commit f39c80885b0d5aadc9e834a6b443f18ee6922de2); DARPA OpTC corrected dataset, doi:10.57745/UXCWOC (CC-BY 4.0), when §8 uses it.]

## 10. AI-assistance statement (for the author to adapt)

An AI coding assistant (Claude Code, Anthropic) wrote the code, proofs, experiments and draft
text of this work under the author's direction, and ran internal reviews. The author is
responsible for all content and has [to be completed by the author: reviewed / validated].
Details are in `docs/infinity/AI_ASSISTANCE_DISCLOSURE.md`.

## 11. Conclusion

[To be written after the evaluation is complete.]
