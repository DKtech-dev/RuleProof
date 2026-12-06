# WS-B1 proof audit (account B)

Auditor: account B, an AI session (not an independent human reviewer). Frozen start
`ca9d24a1ca50dee82f6d99c1df7158eb24a02155`. Written 2026-12-06 (UTC).

Verdict vocabulary: **verified** (I read the statement and the whole proof or the Coq statement
it rests on, and every step holds); **verified with scope note** (holds, but only for a narrower
class than the text can be read to claim); **gap** (a step fails or the statement is false as
written; a correction is proposed); **not checkable here** (I could not check it with the
sources and tools available in this session).

Toy searches are evidence, not proof: a search that finds nothing shows only that the searched
instances contain no counterexample.

## Summary table

| Result | Kind | Verdict | Challenge |
|---|---|---|---|
| T1 universal reduction (`universal_reduction_iff`) | Coq | verified (statement matches; axiom-free) | – |
| T2, T3 image cover, conjunction, hardening | Coq | verified (statements match §3.1; P3 is conditional on its inclusion hypothesis, as stated) | – |
| T4–T8 least repair / lattice (`least_repair` … `iterated_robust_iff`) | Coq | verified (statements match §3.2; elementary) | – |
| Proposition 4 (T6–T8 one-shot/iterated) | Coq + paper | verified | – |
| T9–T13 certificate soundness | Coq | statements match §3.4; axiom-free | – |
| T14 extraction | trusted | not a proof; R36 bound argued in `R36_BOUND.md` | – |
| T15–T18b Theorem W (+ one-shot, case-insensitive variants) | Coq + paper | verified; positioning sentence on dot-depth 1/2 not checkable here | – |
| T19, T19a Proposition A | Coq | verified (statements match §3.5) | – |
| T20 certificate completeness | paper | verified with scope note (class level; no size bound; PCC 2 conditional on wf) | – |
| T21 PSPACE membership | paper | **gap**: false as written for an arbitrary "decidable label algebra"; true for interval labels | CH-B-2 |
| T22 PSPACE hardness | paper | verified with scope note; Meyer–Stockmeyer citation not checked by B | CH-B-1 (KNS scope) |
| T23 certificate size | paper | verified (manuscript wording); FORMAL_CONTRACT wording overstated | CH-B-3 |
| R36 nat→int | argument | bound argued, with two stated assumptions | `R36_BOUND.md` |

## Mechanised results: Print Assumptions

`AuditB.v` (mine, written independently of the repository's `Audit.v`) runs `Print Assumptions`
on all 52 theorems that THEOREM_LEDGER.md names for T1–T19a. Compiled with `coqc -R theories
RuleProof` (flags from `formal/_CoqProject`) in a scratch copy, Coq 8.18.0 (Ubuntu package
`8.18.0+dfsg-1build2`), not with `formal/build.sh`. Output `print_assumptions_B.txt`: all 52
report "Closed under the global context". The extracted `pcc_checker.ml/.mli` produced by the
scratch build were byte-identical to `pcc/extracted/`.

Independence caveat: this uses the same Coq kernel and the same source files as the project's
own audit, so it is a re-run, not an independent check of the kernel or of the extraction.

The correspondence between each Coq statement and the paper statement is in
`COQ_STATEMENT_MAP.md`.

## T1–T3 (Robust.v)

Read `universal_reduction`, `universal_reduction_converse`, `universal_reduction_iff`,
`image_cover`, `image_conj`, `closed_conj`, `hardening_p1`, `hardening_p3`,
`hardening_sound`. "Realisable assignment" in the paper is `val_of o s` for an event (o, s)
matched by the rule, which is what the Coq statements quantify over. D enters as τ ∩ (D × Σ*),
as FORMAL_CONTRACT §3.1 says. Note (not a gap): the Coq model has no representation of a field
that is absent or null in an event; the paper's event model should say that such events are
outside the formal claim, or that absent fields are modelled as a fixed string.

## T4–T8 and Proposition 4

Statements in `Pcc.v` section `Lattice` match §3.2 for an arbitrary relation τ. Proofs are
elementary and Coq-checked. The event-level reading (P5 for a rule rather than a language) is a
paper step: for fixed other fields o, the least hardened language is ρ(L_{v(o)}), and the
rule-level least repair is assembled per realised assignment. I checked this step; it is
correct given T1.

## T9–T13, T19, T19a

Statements match FORMAL_CONTRACT §3.4 and §3.5 (map in `COQ_STATEMENT_MAP.md`). For T19:
`reflects L M := ∀ w, L w ↔ M (map cls w)`; `reflects_img`, `reflects_chain` and the three
`*_chars` theorems carry Proposition A's well-formedness hypotheses exactly. For T19a, the
driver refuses labels that use the extra class reserved for code points ≥ 0x110000
(`char_ctx` adds it as `!classes + 1`), so a `least_c` verdict quantifies over repairs over the
nat alphabet and transfers to the Unicode alphabet as stated.

## T20 certificate completeness (paper) — verified with scope note

Checked against `check_stage` and `check_incl` in `Pcc.v` (and their extraction).

- **incl.** If L(S) ⊆ L(T), let inv be the set of reachable pairs (q, X) with X the ε-closed
  set of T-states reached on the same word. It is closed under the checker's successor
  computation and contains no pair with q accepting and X free of accepting states. The minimal
  antichain also passes because the successor map is monotone in X. Fuel: the checker's
  ε-closure runs |edges| + 1 rounds; every round that changes the set adds at least one state
  reached by an ε-edge not used before, so the iteration reaches the fixpoint within the fuel,
  and the computed closure is exact. The paper's justification ("bounds the length of shortest
  ε-paths") is a correct alternative argument.
- **stage.** B = live part of the product, μ = identity on live configurations, D = reachable
  configurations that are not live: D is closed under moves and has no accepting configuration;
  μ is a functional bisimulation. The paper's "forward-bisimulation quotient" is another valid
  choice. Hence a true `robust`/`least` claim has a certificate.
- **Scope notes.** (i) The statement is at class level. For PCC 2 (`*_c` claims) it holds only
  when the character-level stages satisfy Proposition A's conditions (`kind_wf`, `cstage_wf`);
  a true claim over stages that fail them has no PCC 2 certificate. (ii) Completeness is
  mathematical: certificates can be exponentially large (T23), and the driver rejects numbers
  ≥ 2⁴⁰, so "has a certificate" does not mean "the checker can be run on it".
- **Toy search** (`toy_t20_completeness.py`, output `toy_t20_output_seed2_n3000.json`): 3000
  random instances over a 3-class alphabet (random NFA, random SFT with Pcc.v semantics),
  canonical certificates built as above and checked by the built `pcc-check`: 2210 true robust
  claims all VERIFIED, 790 false robust claims all REJECTED, 3000 least claims all VERIFIED,
  stage languages agree with brute-force images on every instance (0 mismatches), no anomalies.

## T21 PSPACE membership (paper) — gap (CH-B-2)

As written (manuscript Theorem 2; FORMAL_CONTRACT §4): "Deciding τ(L ∩ D) ⊆ L, for L given by
an NFA or a regular expression and τ a composition of SFTs over a decidable label algebra, is in
PSPACE."

Counterexample to the statement as written. By the space hierarchy theorem there is a decidable
set K ⊆ {0,1}* not in PSPACE. Take the label algebra whose predicates are strings x (and their
Boolean combinations), with ⟦x⟧ = Σ if x ∈ K and ∅ otherwise; it is decidable. Map x to the
instance L = {a}, D = Σ*, τ = one SFT with one transition labelled x, reading any character
and writing b. Then τ(L) ⊆ L iff x ∉ K. The map is polynomial, so if robustness for this
algebra were in PSPACE, K would be too. The statement is therefore false for some decidable
label algebras.

The proof sketch is correct when label predicates can be evaluated (satisfiability and
membership of a character) in polynomial space, which holds for the label algebra RuleProof
actually uses (finite unions of code-point intervals and their Boolean combinations). Other
remarks on the sketch: D must also be given as an automaton (it is the domain restriction from
T1); the "subset construction" must be run on the fly with a nondeterministic search of the
product graph (NPSPACE = PSPACE, Savitch), configurations being (state of L∩D, one state per
transducer plus a position in its current output string, subset of L's states); multi-character
outputs and ε-input transitions are handled by those positions. All polynomial. Finally, the
theorem is stated for L an NFA or regex, not for Sigma rules; the extension to rules (enumerate
assignments v in polynomial space, check realisability and τ(L_v ∩ D) ⊆ L_v, with complements
of atom languages handled on the fly) is true but is not written anywhere I found.

Proposed correction in `../PROPOSALS/P-B-2_T21_label_algebra.md`.

## T22 PSPACE hardness (paper) — verified with scope note

Reduction (manuscript Theorem 3): checked. If ε ∉ L(r), L(r) ≠ Σ*, and a fixed non-robust
instance is the right answer. If ε ∈ L(r): insertion maps {ε} onto Σ*, so τ(L) ⊆ L ⇒ Σ* ⊆ L,
and L = Σ* ⇒ robust. Binary alphabet suffices, so τ can be fixed (insertion over {a, b}), and
hardness holds for a fixed transducer. Toy check (`toy_t22.py`, `toy_t22_output_seed3_n20000.json`):
20 000 random regexes over {a, b}, exact subset-construction inclusion; among the 10 192 with
ε ∈ L, robust ⇔ universal on all (979 = 979, 0 mismatches).

Scope: hardness is for general regex rules and the arbitrary-insertion transducer. It does not
show hardness for the W⁺ Sigma fragment or for the fixed ArgFuscator transducer τ⁺_p, and the
text should not be read as saying so. Not checked by B: the Meyer–Stockmeyer and Stockmeyer–Meyer
citations (the manuscript itself still marks one [VERIFY]; CITATION_CLAIMS_AUDIT.md row 27 is
PARTIAL). KNS 2016 Prop. 7.1 was opened and checked in WS-B2: it is for NFA input; for DFA input
the problem is NL-complete (Prop. 7.2), so the manuscript's "This is upward-closedness ... shown
PSPACE-complete" needs "for NFAs/regular expressions" (CH-B-1).

## T23 certificate size (paper) — verified; contract wording overstated (CH-B-3)

Manuscript Corollary 1 ("superpolynomial in the worst case unless NP = PSPACE"): correct. If
every robust instance (of the T22 class) had a polynomial certificate checkable in polynomial
time, robustness would be in NP; by T22, PSPACE ⊆ NP, hence NP = PSPACE. FORMAL_CONTRACT §3.4
ends "Worst-case exponential certificates are therefore unavoidable unless NP = PSPACE": the
argument gives only superpolynomial, not exponential (sub-exponential superpolynomial sizes are
not excluded). Scope as T22: instances with general regex rules, not W⁺ rules or τ⁺_p.

## Theorem W (T15–T18b) — verified

Coq statements match the paper (map in `COQ_STATEMENT_MAP.md`): six pairwise-distinctness
hypotheses = "distinct letters"; `pb` = W⁺; repairs = supersets closed under the insertion;
least/minimal quantified over W⁺ repairs. I read the paper proofs of (a)–(d) step by step.
(c) asserts that the separating repairs M_w are τ-closed without proof; Coq proves it
(`M_robust`). Part (b) does not depend on the dot-depth citations, which are UNVERIFIED in the
ledger: the proof is direct. The positioning sentence (W⁺ = dot-depth 1/2) is not checkable
here (sources not opened by B); it does not affect validity.

Toy search (`toy_thmW.py`, output `toy_thmW_output_N7.json`): alphabet {x, y, ^, z}, all words of
length ≤ 7 (21 845), 3 783 W⁺ formulas: free-positions lemma 0 violations; overshoot (T16)
applicable 425, failures 0; part (a) mismatches 0; 75 separating repairs M_w checked, 0 failures.

Case-insensitive variant (T18b): the Coq hypotheses are about a per-code-point fold. I checked,
exhaustively over all 0x110000 code points, that a re-implementation of RuleProof's fold
(`src/ruleproof/charset.py` `_unicode_folds`: casefold if one code point, else lower if one code
point, else identity) fixes 'a', 'b', '^', '0' and that only '^' folds to '^'
(`ci_fold_hypotheses.py`, output `ci_fold_hypotheses_output.json`, Python 3.13.18, Unicode
15.1.0). So the NoLeastLetters instance's hypotheses hold for that fold under those tables. This
is a check of a re-implementation, not of `charset.py` itself, and other Python/Unicode versions
were not tested.

## R36 (nat → OCaml int)

See `R36_BOUND.md`.
