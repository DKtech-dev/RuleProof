# AI expert review 1: "Certified Robustness and Optimal Repair of Detection Rules against Command-Line Obfuscation"

**Nature of this report.** This review was written by an AI reviewer (Claude, Anthropic) with a fresh context. It is **not** human peer review, and it must be recorded as an AI review. It applies the bar of IEEE TDSC to a draft intended for *Computers & Security*.

**Material read.**
- `docs/infinity/manuscript/manuscript.md`, the whole draft.
- `EXPERIMENT_REGISTRY.md`, `LIMITATIONS_REGISTER.md`, `THEOREM_LEDGER.md`, `FORMAL_CONTRACT.md`, `PRIOR_ART_MATRIX.md` and `PUBLICATION_DIFFERENTIATION.md`.
- `manuscript/REJECTION_RISK_REGISTER.md`.
- `experiments/infinity/data/certify_summary.json`.
- These Coq statements, which I read but did not build: `Robust.v` (all of it), the claim and lattice sections of `Pcc.v`, `NoLeast.v` (statements, hypotheses, and the proofs of `no_least_W` and `no_minimal_W`), and the statements and header of `ClassAbs.v`.

**Not done.** I ran no experiment, did not run `formal/build.sh`, and did not re-run the Coq proofs. "Axiom-free" is therefore taken from the `Print Assumptions` lines and the ledger; I did not observe it myself.

**Citations.** I checked five prior works by web search; they are marked VERIFIED where cited below. Anything else I cite from memory is marked UNVERIFIED.

---

## 1. Summary of the submission

**Problem.** Sigma process-creation rules match `CommandLine` values with string patterns. Obfuscation generators, here ArgFuscator, rewrite a command line into variants the generator claims are equivalent, and a rule can miss those variants. The paper asks three questions:
1. Is a rule robust against a given generator over *all* matched events, not only over a test set?
2. If not, what is the *least* repair?
3. Can both answers be checked by a small, machine-verified checker?

**Approach.**
- The generator's support τ_p is over-approximated by a chain τ⁺_p of symbolic finite transducers: tokeniser, typing filter, one stage per modifier, erasure. That τ_p ⊆ τ⁺_p is an empirical claim (T25).
- Robustness reduces to one regular inclusion τ(L_v ∩ D) ⊆ L_v per realisable assignment v of the non-command-line atoms (Theorem 1, Coq `Robust.v`).
- A decision procedure ("OMEGA") checks these inclusions. It uses DNF splitting, closed-literal shortcuts, joint images and antichain inclusion, and refines counterexamples against an exact per-command model. It returns ROBUST, EVADABLE (replayed) or UNDETERMINED.
- Repair theory:
  - ρ(L) = L ∪ τ(L) is the least one-shot repair (Prop. 2).
  - The least one-shot repair is also least against the iterated attacker exactly when it is τ-closed (Prop. 4).
  - "Theorem W": for `contains 'xy'` under caret insertion, positive Boolean combinations of wildcard patterns (W⁺) contain no least and no minimal robust repair. This is mechanised in `NoLeast.v`, including a case-insensitive variant.
- Complexity: PSPACE membership and hardness (hardness is known), and a certificate-size corollary. These are paper proofs.
- Proof-carrying certificates:
  - stage (image) certificates, given as a functional bisimulation plus a dead set;
  - antichain inclusion certificates;
  - robust, repair, least and evadable claims;
  - all over a class alphabet, checked by a checker extracted from Coq (`Pcc.v`);
  - a class-to-character transfer (Proposition A, `ClassAbs.v`) and a character-level format, PCC 2 (`CharStage.v`).

**Claimed contributions.**
- (C1) An exact robustness decision for Sigma semantics against a formal model of a published generator.
- (C2) Optimal-repair theory: least repair, the iterated-attacker criterion, and Theorem W.
- (C3) Proof-carrying results whose exact image certificates make least repair checkable, not only robustness.
- (C4) An evaluation on SigmaHQ.

The draft also reports two internal negative results:
- a class-abstraction defect (ß → "SS") in a first version of the certificate layer;
- a soundness defect (R2-3) in the decision procedure. The certificate layer exposed it by failing to certify 15 of 148 pre-fix ROBUST verdicts.

**State of the draft.** The evaluation section is a list of partial results with `[PENDING]` markers. There is no conclusion, no ethics statement, no figure and no results table. The supporting registry already holds several results the manuscript does not report (§3, W2).

---

## 2. Assessment of each claimed contribution

### C1: exact robustness decision

**Novelty.** Moderate and narrow.
- Robustness as closure of the detection language under an attacker relation is old:
  - Rubin, Jha and Miller (S&P 2005) decide signature completeness with automata;
  - Dalla Preda et al. (POPL 2007) define detector soundness and completeness with respect to obfuscations.
- The technique is BEK and SFT image computation (Hooimeijer et al. 2011; Veanes et al. 2012).
- What is new is the application to Sigma's field semantics and to a transducer model of ArgFuscator. That is a real engineering contribution, but it is an instantiation, not a new decision method.
- Testing detectors with semantics-preserving mutants also has an older line of work that the paper omits:
  - Vigna, Robertson and Balzarotti, "Testing network-based intrusion detection signatures using mutant exploits", CCS 2004 (VERIFIED);
  - Christodorescu and Jha, "Testing malware detectors", ISSTA 2004 (VERIFIED);
  - Ptacek and Newsham, "Insertion, evasion, and denial of service", 1998 (VERIFIED), the classical insertion/evasion framing that CharacterInsertion instantiates.

**Correctness.** Theorem 1 is correct and mechanised. I read `universal_reduction`, `universal_reduction_converse` and `universal_reduction_iff`; each proof is a few lines. The statement is a direct consequence of the two locality hypotheses (`target_only`, `other_only`).

The hard parts carry the actual risk, and none of them is proved:
- computing L_v;
- realisability (solver, trusted);
- the automata constructions (tested);
- the model τ⁺.

**"Exact" is overclaimed.** The procedure is:
- sound for ROBUST, conditionally on T25 and on the binding TCB;
- exact for EVADABLE;
- incomplete. It returns UNDETERMINED, TIMEOUT or ERROR on 99 of 813 units (12%; registry E0, table (a), trimmed: 54 + 31 + 14).

"Sound and witness-exact, budgeted" is the accurate description.

**Significance.** It hinges on a number the paper never gives: how many ROBUST verdicts are non-trivial. Several signs suggest many are not:
- The median decision time of ROBUST units is 0.01 s (audit A1 and E10).
- The binder trial notes that the certified languages are "mostly Σ*".
- The E10 flips come from rules "whose atoms do not constrain the child's command-line head".

A rule whose command-line language for every realisable assignment is BMP* (or does not depend on any modified token) is robust trivially. See W3.

### C2: optimal-repair theory

**Prop. 2 (least repair).** A one-line observation, as the paper itself says. Its value is definitional.

**Props. 3 and 4 (idempotence, iterated attacker).** Elementary fixpoint facts, mechanised (`rho_idempotent_iff`, `cl_least_closed`, `one_shot_iff`, `iterated_robust_iff`). "Decidable per rule" is a paper remark: for rational τ the closure check is a regular inclusion. In practice E3 decided closure on almost no instance (budget exceeded on 8 of 12 groups, `certify_summary.json`). The criterion is sound, but its practical reach has not been shown.

**Theorem W.** This is the most interesting formal result. It is correct as mechanised: I read `W_overshoots`, `no_least_W` and `no_minimal_W`, and the paper proof is sound. Three substantive objections follow; W4 develops them.
1. **Unbounded length.** The proof depends on words of unbounded length (xⁿy with n > size(φ)). Windows bounds the command line: CreateProcessW's `lpCommandLine` is limited to 32,767 characters including the terminator (Microsoft documentation, VERIFIED). On a bounded domain the separating repairs M_w of the paper's own proof already give a *least* W⁺ repair: M_{N+1} ∩ Σ^{≤N} = ρ(L) ∩ Σ^{≤N}. The non-existence result therefore describes an idealised unbounded attacker. What survives is a *size* lower bound, which the paper does not state.
2. **"The fragment Sigma offers without regular expressions" is W, not W⁺.** Sigma conditions allow `not` on command-line searches. The theorem is for the positive fragment only (L15 admits this), but the abstract describes W⁺ as *the* regex-free fragment.
3. **Part (b) is known theory.** It is an instance of known results on polynomial closure (dot-depth 1/2), which the authors acknowledge. Parts (c) and (d) are short consequences.

**Significance.** Modest. The practical message, "wildcard-only repairs cannot be optimal", is weak, for two reasons:
- (a) on bounded command lines they can be optimal, only very large;
- (b) the paper's own least repairs are themselves undeployably large (median 12,432 NFA states from rule automata of median 23 states, `certify_summary.json` → `least`).

### C3: proof-carrying certificates

**Novelty.** This is the strongest contribution.
- The architecture is Boyer, Genet and Jensen (IJCAR 2008), as stated.
- What is new is:
  - the stage certificate (functional bisimulation from the live product to B, plus a dead set), which certifies *equality* of an image rather than an over-approximation;
  - its use for least-repair (P5) claims;
  - the class abstraction with a mechanised transfer theorem (Proposition A);
  - a character-level format whose side conditions the checker decides (PCC 2).
- Kan and Lin, "Certified Symbolic Finite Transducers: Formalization and Applications to String Analysis" (CPP 2026; arXiv 2504.07203, VERIFIED), is the closest certified-SFT work. The distinction drawn (exact-image certificates and optimality) is fair. It should be developed with more than one sentence: Kan and Lin verify the *algorithms*, whereas this paper verifies a *checker* of untrusted results. That is a meaningful architectural difference and deserves a paragraph.

**Correctness.** The theorem statements I read match the paper's table:
- `robust_ok`: chain image ⊆ L(A);
- `repair_ok`: P1 ∧ P3;
- `least_ok`: L(H) = L(A) ∪ chain(L(A)), and minimality among all H′ with P1 and P3;
- `evadable_ok`.

`ClassAbs.v` states Proposition A with explicit `wf_tr` hypotheses. The TCB is stated with unusual honesty (§6.6; FORMAL_CONTRACT §5).

**Caveat.** "Certified" is relative to:
- the producer-built objects, since model binding is not done (L21; the rule binding E8 *is* done, 278/278 and 238/238 BOUND, which is good);
- the generator model T25;
- for PCC 2, the flip table. Finding R5-2 shows that a certificate with an F/FC kind on {ß} is VERIFIED for a false claim, because the checker treats an absent multi-character flip as the identity. The manuscript mentions only in passing that the flip table is trusted. It should state this concrete failure mode.

**Empirical support.**
- Robustness certification: good. E1 on v3 is 257/257 under scope (i); E1-ii is 237/237 of the units that stayed ROBUST under scope (ii); PCC 2 agrees on all of them.
- Least-repair certification, the distinctive claim: very thin. It rests on 11 VERIFIED groups from 7 pairs, all pre-fix (v2), all scope (i), and biased towards small instances (registry E2).

### C4: evaluation

As written, the evaluation is not assessable. E0, E2 and E3 are `[PENDING]`. There are no baselines (E6 is registered but not run), no false-positive measurement (E6-A1), no case-semantics sensitivity (E5), no Windows validation (E9), and no scope-(ii) hardening result (E11). The registry holds more results than the manuscript reports, and some manuscript statements contradict the committed data (W2).

---

## 3. Major weaknesses (ranked by severity)

### W1. The evaluation does not exist in the manuscript, and the significance claims are therefore unsupported

**Where.**
- Abstract, last sentence (`[PENDING: E1 on the re-run (v3) records; least repairs certified / attempted; hardened-vs-least comparison]`).
- §8 (E0, E1, E2, E3 all `[PENDING]`).
- §11 Conclusion ("[To be written]").

**Why a top-tier reviewer objects.** A C&S or TDSC paper on detection engineering must answer the question "so what for defenders?" with data. The draft has no research questions, no headline table, no figure, no baseline and no false-positive measure. A reviewer cannot judge significance (R03), and the paper reads as a tool report (R17).

**What removes it.**
- State 4–6 research questions, for example:
  - RQ1: what fraction of SigmaHQ process-creation rules is evadable under τ⁺, by modifier?
  - RQ2: how many ROBUST verdicts can be certified, and at what cost?
  - RQ3: how far is OMEGA's hardening from the least repair, and what does each cost in false positives?
  - RQ4: does one-shot repair suffice?
  - RQ5: how do the defences compare with standard ones?
- Give one table per research question, with the denominators already in the registry, and a figure of the pipeline.
- Report E0 (pair- and unit-level, with the ablations), E1 and E1-ii, E1c, E8, E10 and E10-X. All of these are complete in the registry.
- Complete E2, E3, E5, E6, E6-A1 and E11 before submission.

### W2. The manuscript is inconsistent with its own registry and committed data

**Where, with evidence.**
1. **"The generator was never executed"** (§1 Scope; §2.3; §7; L02). Registry E9 says the Windows package contains "4,320 generator variants: ArgFuscator's real modifier code, run headless with a seeded PRNG on the harmless commands only". Either the real generator code was run, or that sentence is wrong. If it was run, the most direct test of T25 (membership of each real output in τ⁺_p(c)) is cheap and is missing. See W5.
2. **E2: "OMEGA's hardened rule always over-expanded relative to the least repair"** (§8). `certify_summary.json` → `least.hardened_equals_least` = {False: 7, True: 2}. The manuscript reports only the four fltmc groups.
3. **E3: "Every attempt so far exceeded the closure budget … E3 is undecided on every attempted instance"** (§8). `least_closed_under_tau_plus` = {"budget exceeded": 8, "False": 1, "refuted (certificate: VERIFIED evadable)": 1, "undecided: 30 sampled words all inside": 2}. So at least one instance was decided, as not closed, with a verified certificate.
4. **The abstract leads with superseded results.** It reports the pre-fix 148/133/15 history, while the registry has the corrected results: v3 E1, 257/257 under scope (i); E1-ii, 237/237 under scope (ii); PCC 2 agreement. The abstract's `[PENDING]` is actually available.
5. **"All headline verdicts and certificates are reported under the unrestricted scope"** (§7). This is not yet true:
   - the E0 tables are scope (i);
   - only ROBUST units were re-decided under scope (ii);
   - UNDETERMINED and TIMEOUT units were not re-run;
   - hardening P3 (E11) and every least repair (E2) are scope (i) and pre-fix (R42 says so explicitly).
6. **"Relation to our earlier work": "under review elsewhere".** PUBLICATION_DIFFERENTIATION and R20 say the earlier manuscript (COSE-D-26-07858) is under review at **the same journal**. If this paper goes to C&S, "elsewhere" is false.
7. **Minor (registry).** The compute section says each worker is limited to 5 GiB, but the E0 ERROR units are "MemoryError at the 3 GiB per-worker limit".

**Why it matters.** Any one of these is enough to make a referee distrust the remaining numbers. Item 6 is an editorial-integrity issue.

**What removes it.** Regenerate every number in the manuscript from committed summary files by script, and add a claim-to-file manifest as supplementary material. Fix items 1, 5 and 6 in the text.

### W3. ROBUST verdicts may be largely trivial; no stratification is given

**Where.** §8 E1 and E10; abstract ("133 were certified", "19 of 257").

**Why.** Robustness is vacuous when L_v is BMP* for every realisable v (the rule does not constrain `CommandLine`), or when no modified token can reach any command-line atom. Evidence that this is common:
- The median decision time is 0.01 s (A1, E10).
- The binder trial calls the certified languages "mostly Σ*".
- E10's flips came from parent-image and child-process rules.

If most of the 257 ROBUST units are of this kind, then "certified robust" says little, and the certification cost figures describe easy cases. Certification of hard cases is shown only for the minority. The same objection applies to certifying *only* ROBUST units, which is selection bias towards the easy subset (R33).

**What removes it.** For every ROBUST and certified unit, report:
- whether L_v is universal for all v;
- whether L_v is co-finite or universal modulo the domain;
- the number of command-line atoms and the language size;
- whether any enabled modifier can change a character an atom inspects.

Present the non-trivial subset separately, with its certificate sizes and times. Do the same for the EVADABLE units: which modifier is necessary, and whether the witness depends on RandomCase multi-character mappings (E5) or on Sed homoglyphs.

### W4. Theorem W: the bounded-length gap, the positive-only fragment, and its practical meaning

**Where.** Abstract, paragraph 3; §1 C2 third bullet; §5.3; §5.3.3.

**Why.**
1. **Bounded length.** On a domain of length at most N (Windows: 32,766 usable characters, VERIFIED), the paper's own M_{N+1} satisfies M_{N+1} ∩ Σ^{≤N} = ρ(L) ∩ Σ^{≤N}, because a match of the last pattern needs length at least N + 3. So a least W⁺ repair *exists* relative to the real domain, and the "no end point" message in §5.3.3 does not hold for a defender. The honest content is quantitative. Applying `pb_free` to x^{N−2}y shows that any W⁺ formula that agrees with ρ(L) on Σ^{≤N} has size at least about N−2, and M_{N+1} gives an O(N²) upper bound.
2. **Positive fragment.** Sigma's condition language has `not` (for example `selection and not filter` with a `CommandLine` filter). The Boolean closure of wildcard languages corresponds, I believe, to dot-depth one (UNVERIFIED as a precise correspondence; '?' and anchoring need care). Whether ρ(L) = Σ*x^*yΣ* lies in that closure is not addressed. `pb_free` fails under negation, so the proof does not carry over. The abstract's phrase "the fragment Sigma offers without regular expressions" is therefore inaccurate.
3. **Meaning.** Since `|re` is admitted, and least repairs are in any case undeployably large, the theorem's consequence for practice is minor, as the authors partly concede.

**What removes it.**
- Restate Theorem W as a size result relative to a length bound N: a lower bound linear in N, an O(N²) construction, and ideally a closed gap. Mechanising the lower bound needs little more than the existing `pb_free` and `pigeon`.
- Either prove the result, or its size analogue, for Boolean combinations including negated command-line atoms (dot-depth one; Knast's characterisation; or an Ehrenfeucht–Fraïssé argument for BΣ₁[<, +1, min, max]), or reword everywhere to "positive wildcard fragment".
- Move "Theorem W" out of the abstract's headline unless the strengthened version is proved.

### W5. Attacker-model fidelity rests on a self-referential validation

**Where.** §2.3 "Modelling claim (T25, empirical)"; §7; L02, L05, L25, L28.

**Why.**
- τ_p ⊆ τ⁺_p is tested against a per-command model and a "literal transliteration" of each modifier. Every one of these artefacts, including the "independent" replay, was written in the same project by the same AI assistant, from the same reading of the JavaScript. Correlated misreadings are the main risk, and differential testing between such artefacts cannot detect them.
- The scope-(i) restriction (L28) is exactly such an error. It invalidated 19 of 257 ROBUST verdicts and went undetected until a later cross-check. Nothing suggests it was the last one.
- Execution equivalence (L05) and the doubtful multi-character case flips (L25; finding F1 itself is "most likely an artefact") mean that some EVADABLE verdicts may not be operational.
- The evasions are witnessed on *arbitrary* members of L_v, which may be command lines no attacker would issue.

**What removes it.**
1. Run the real ArgFuscator generator, pinned commit, in Node. This needs no Windows and executes nothing obfuscated, only string generation. Run it at scale (≥ 10⁶ outputs) on:
   - (a) AMIDES attack command lines;
   - (b) sampled members of each L_v;
   - (c) adversarially chosen inputs (non-ASCII, multi-character case letters, URLs, IPs).

   Check membership of each output in τ⁺_p(c) and report every miss. This is the decisive test of T25, and E9's package indicates the code can be run.
2. Execute E9 (Windows validation) and E5 (one-to-one case model). Report EVADABLE verdicts separately according to whether a witness exists without multi-character flips.
3. For each EVADABLE unit, report whether an evasion exists from a *real* matched attack command line (the AMIDES recall population), not only from a synthetic member of L_v.
4. Discuss the telemetry layer: Sysmon EID 1 versus Security 4688; the fact that `CommandLine` is the raw `lpCommandLine`, whose first token is arbitrary; and cmd.exe caret processing, where carets appear in cmd.exe's command line but not in the child's. Also discuss that the attacker model fixes every non-`CommandLine` field, whereas renaming a binary also changes `Image`, but not `OriginalFileName`.

### W6. No baselines and no false-positive cost

**Where.** §8 (no E6); R05 marked G23 FAIL.

**Why.** The paper's practical claim is that its repairs beat what defenders use. Without comparisons this is unsupported:
- B1, `windash`;
- B2 and B3, normalisation (Handley, Paxson and Kreibich, USENIX Security 2001, cited in the registry but not in the manuscript);
- B4, AMIDES.

ρ is "least" only in the containment order. It is not shown to have low false positives, and every τ⁺ output that is common in benign traffic is in ρ. OMEGA's hardening has unknown false-positive cost. The benign data planned is weak: SOCBED has 102 distinct lines (L27), and OpTC is one organisation in 2019 with missing fields.

**What removes it.**
- Run E6 and E6-A1 as registered, with recall on replayed obfuscations of real attack commands and false positives on OpTC (all seven days).
- Report per-rule false-positive counts with exact intervals at the *rule* level.
- Include a deobfuscation-normalisation baseline for PowerShell and cmd. For example, Li et al., "Effective and Light-Weight Deobfuscation and Semantic-Aware Attack Detection for PowerShell Scripts", CCS 2019 (UNVERIFIED bibliographic details).
- Report deployability of ρ (E7 A1). If, as predicted, most ρ are TOO_LARGE, say so and position ρ as a yardstick, not a deployable rule.

### W7. The repair results are pre-fix, scope (i), tiny and biased

**Where.** §8 E2 and E3; abstract `[PENDING]`; R42.

**Why.**
- The repair half of the title ("Optimal Repair") is supported by 11 VERIFIED least groups from 7 pairs (`certify_summary.json`).
- These were computed on v2 records, before the R2-3 fix, under the scope-(i) attacker that W2.5 says is not the headline scope.
- The pairs were selected by "--order small", and the registry itself says the results "do not generalise to the large pairs".

**What removes it.**
- Re-run E2 and E3 on v3 records under scope (ii) with `--save-least`, over all EVADABLE units or a pre-registered random sample, not the smallest.
- Report attempted, VERIFIED, timeout and memory counts, with least-repair size distributions.
- Report avoidable expansion of the hardening, measured in benign false positives as well as by witness.
- If compute does not permit this, retitle and reframe the paper around certified robustness, and present least repair as theory with a case study.

### W8. Statistical treatment is inappropriate for a census of clustered units

**Where.** §7 ("7.4%, 95% CP [4.5, 11.3]"); abstract ("7.4% (19 of 257)"); registry E1-ii ("95% CP [98.5, 100]%").

**Why.**
- The 257 units are the entire ROBUST set of one SigmaHQ snapshot, not a random sample, so a binomial interval answers no well-defined question.
- The units are heavily clustered: all 19 flips come from 4 of 62 rules, and from one rule family per tool. Treating them as independent overstates precision.
- CP intervals on 237/237 certified are especially meaningless, because no population is sampled.
- Single snapshot (SigmaHQ `9688134`, ArgFuscator `aeca415`): R35.

**What removes it.**
- Report rule-level counts (4/62) alongside unit-level counts.
- If inference to future rules is intended, define the population and use a cluster-robust interval, or a bootstrap over rules. Otherwise drop the intervals and present the counts as a census.
- Re-run at least E0 and E10 on a later SigmaHQ snapshot to show stability.

### W9. Overclaiming in the abstract and introduction

**Where, and the fix for each.**
1. "An exact robustness decision" (C1). Use "sound for ROBUST relative to τ⁺ and witness-exact for EVADABLE; incomplete (12% of units undecided)".
2. "Certified" (abstract and §6). Qualify at first use: "certified for the automata and transducers built from the rule and the generator *model*; rule binding independently checked; model binding not checked".
3. "this reduction is proved in Coq" (abstract). The reduction is true but elementary. The abstract should say what is proved: the checker's soundness and Proposition A. Unproved: the compiler, the realisability solver, the model, and the producer's construction of L_v.
4. "Verdicts are stated for an attacker who may also rename the invoked binary". This holds for ROBUST verdicts and certificates only, not yet for repairs (W2.5).
5. "even a one-modifier attacker can force a rule to have **no least and no minimal** robust repair". This is relative to unbounded words and the positive fragment (W4).
6. "None of these gives a defender a *guarantee* about a rule" (§1). Rubin, Jha and Miller (S&P 2005) give exactly such a guarantee for NIDS signatures. Narrow the sentence to the command-line setting.

### W10. Theory is largely elementary or known, and the paper's weight is misallocated

**Where.** §3, §5.1, §5.2, §5.4.

**Why.**
- Theorem 1, Props. 1–4 and the complexity results are each one-paragraph facts or known results. The authors are commendably candid about this.
- Section space is dominated by them, while the genuinely novel artefact (exact image certificates, Proposition A, PCC 2) and the empirical question get less space and no figures.
- A TDSC reviewer will discount "proved in Coq" when the proved statement is a five-line set-theoretic fact.

**What removes it.**
- Compress §3 and §5.1–5.2 to about one page, and move the proofs to an appendix.
- Expand §6 with an example certificate and a worked bisimulation (a figure).
- Report what the mechanisation *bought*: the ß→"SS" class-abstraction defect and the R2-3 discovery are the strongest evidence for the approach and should be framed as a research result.

### W11. Reproducibility and provenance

**Where.** §8; registry E0 provenance; `experiments/infinity/data/`.

**Why.**
- The committed data directory contains only the *pre-fix* certificate summary. The v3 E0 summaries, E10, E1-ii, E1c, E8 and E10-X are referenced in the registry but are not in `experiments/infinity/data/`. (I did not search other paths exhaustively; `experiments/robustness/data/` holds OMEGA-era files.)
- The E0 records carry no code version. The full run was resumed after a container reclaim, and the R2-3 fix was committed 48 s after the run started. This is mitigated by audit A1 (511/511 ROBUST reproduced), which deserves credit.
- `run_all.sh` lives in a scratchpad.
- "Pre-registered" is asserted, but some registry entries were amended after results: the E3 fallback, the E2 budget, the closure budget, and the "corrected after denominator audit" note. R38 is open.

**What removes it.**
- An archived artefact with a DOI, containing pinned inputs, scripts, per-unit verdict records (aggregated where licensing requires), certificates (or a script that regenerates them byte-identically, which E8 shows is possible), and the Coq build log.
- A table of registry commit times against result commit times.
- A one-command reproduction of every table.

### W12. Ethics, dual use and disclosure are absent from the manuscript

**Where.** No ethics section. F1 is "withheld pending a disclosure decision" (§6.7). R19 and R39 are open.

**Why.** The paper evaluates public detection rules for evadability. Per-rule EVADABLE lists, even aggregated by tool, give attackers a map. C&S and TDSC expect an explicit statement. It should cover:
- disclosure to SigmaHQ maintainers before publication;
- what is released;
- the licences: Sigma rules are under DRL 1.1, and ArgFuscator is GPL-3.0;
- why the generator was or was not run;
- OpTC use under CC-BY.

The AI-assistance statement (§10) is incomplete: "[to be completed by the author: reviewed / validated]". C&S, like other Elsevier journals, requires a disclosure; an AI cannot be an author, and the human author must be able to vouch for every proof and number. Given that the code, proofs, experiments, text *and all reviews* were produced by an AI (L17), editors will scrutinise this.

**What removes it.**
- An ethics and disclosure section: disclosure timeline, aggregate-only release, and an upstream contribution of fixes if approved.
- A completed AI statement in the venue's wording, with the author's personal verification list.
- An independent human expert check of at least the paper proofs (T20–T23) and the model (W5).

### W13. Overlap with the author's earlier submission to the same journal

**Where.** §1 "Relation to our earlier work"; PUBLICATION_DIFFERENTIATION; R20, R26.

**Assessment.** The research questions differ:
- earlier: edit semantics, satisfiability and equivalence;
- here: robustness against an attacker, and repair.

The reported 0.00% shared 8-word shingles is reassuring, although internal. I see no salami-slicing problem on contribution grounds. However:
- (a) The rule semantics, the compiler, the Coq kernel (`Kleene.v`, `Events.v`, `CaseFold.v`) and "the extracted-checker method for satisfiability certificates" all come from the earlier manuscript. So the methodological novelty of C3 *relative to the author's own work* is only the transducer, image and least certificates. This must be said explicitly.
- (b) "Under review elsewhere" must become "under review at this journal" if the paper goes to C&S (W2.6).
- (c) The editor should receive the earlier manuscript confidentially.
- (d) Concurrent submission to the same journal of two papers sharing a tool and semantics should be declared in the cover letter.

### W14. Presentation

**Where.** Throughout.

**Why.**
- The draft is written in the register of an internal audit. Internal identifiers recur in the main text: OMEGA, R2-1, R2-3, R5-2, L08–L28, T25, E10, F1, PCC 1/PCC 2, "scope (i)/(ii)", and file paths such as `src/ruleproof/universal.py`.
- There is no running example and there are no figures.
- Section 6 runs to several pages of TCB detail that belongs in an appendix.
- The research questions in the abstract are given as a numbered list, which is unusual for the venue.
- Ledger IDs (T1, T4) are mixed with paper numbering (Theorem 1, Proposition 2).
- The property names P1, P2, P3, P5 and P6 are introduced with P4 missing; P4 exists only in FORMAL_CONTRACT.
- §8 is a bulleted lab log.

**What removes it.**
- Rewrite for a security readership. Use one running example, a real (anonymised) rule, a caret or quote evasion, its least repair and its hardened rule, threaded through §§2–6.
- Expected figures and tables: pipeline and TCB diagram; transducer chain; verdict table; ablation table; certificate size and time CDFs; repair-size versus false-positive scatter.
- Move the trust-base and runtime-check detail to an appendix, and replace internal IDs with prose.

---

## 4. Minor issues

1. **Abstract.**
   - "ten modifiers on 71 profiles of 68 Windows executables": registry E9 covers "41 of 44 tools". Reconcile which tools actually occur in the 768 pairs.
   - Give the number of *rules* evaluated, not only (rule, tool) pairs: 768 pairs from how many of the 1,193 process-creation rules?
2. **§2.1.** "single-code-point `casefold()`, else `lower()`, else the identity" describes Python behaviour. Sigma's specification does not define Unicode case-insensitivity, and back-ends differ: SQLite `LIKE` folds ASCII only, as E7 notes. State that robustness is relative to RuleProof's fold, and quantify how many verdicts change under ASCII-only folding.
3. **§2.3, Definition 3.** The marker alphabet (Supplementary Private Use Area-A) is a correct implementation trick, but it must be argued that markers cannot occur in inputs. The BMP restriction ensures this; say so.
4. **§2.4.** Footnote that D_trim excludes empty command lines, and say whether the trimmed and all domains ever give conflicting verdicts.
5. **§3, Verdicts.** UNDETERMINED should be split into "budget" and "refinement exhausted" in the results.
6. **§4.2.** "Beyond 4,096 groups the verdict is UNDETERMINED": report how many units hit this.
7. **§4.3.** "τ(c) ⊆ τ_loc(c) (tested differentially)". This is another unproved soundness step on the ROBUST path, but it does not appear in the §4.5 or §6.6 trust lists for engine verdicts. Add it.
8. **§5.1.** P2 is defined as "empty, as under P5, or exhibited by a witness". This is not a property but a reporting convention. Rename it.
9. **§5.2.** The Dyck-language remark ("repeatedly inserting `ab` anywhere") is correct, but it belongs in a footnote.
10. **§5.4, Theorem 2.** Membership in PSPACE also requires that the realisability checks of the non-command-line atoms be in PSPACE. State this assumption.
11. **§5.4, Theorem 3.** The hardness instance (arbitrary-character insertion, arbitrary regex rule) is not an ArgFuscator instance. Corollary 1 therefore says nothing about the certificates in the evaluation, yet §4.5 uses it to justify the budgets. Weaken that sentence.
12. **§5.4.** Check the Karandikar, Niewerth and Schnoebelen "Prop. 7.1" reference (UNVERIFIED by me).
13. **§6.3.** Say that `check_incl`'s fuel bound (edges + 1) is also *complete*, not only sound. FORMAL_CONTRACT §3.4 argues this; the manuscript only mentions it.
14. **§6.6.** On the extraction of `nat` to `int` (R36 open): give the bound argument, that every index stays below 2⁴¹ given the parser's 2⁴⁰ limit and the `2q+1` in `union_nfa`, or check it in the driver.
15. **§6.7.** "(10%)" should be "(15 of 148)", with the rule count (1), consistent with W8.
16. **§7.** This is a list, not a threats analysis. Organise it by internal, construct, external and conclusion validity, with a mitigation per threat.
17. **§9.**
    - Add Vigna, Robertson and Balzarotti (CCS 2004) and Christodorescu and Jha (ISSTA 2004), both VERIFIED, and Ptacek and Newsham (1998, VERIFIED).
    - Handley, Paxson and Kreibich (USENIX Security 2001) is the basis of baseline B2 in the registry but is not in the bibliography.
    - Wagner and Soto (ref. 54) is in the reference list but never cited in the text.
    - Remove or verify the 2026 arXiv identifiers (refs. 48–51); I could not check them (UNVERIFIED).
18. **References.** Many `[CHECK]` and `[VERIFY]` items remain. Every one must be cleared. A reviewer who finds a single wrong reference will distrust the rest (R22).
19. **Notation.** τ, τ_p, τ⁺, τ⁺_p, τ_loc, τ_D, τ* and cl all appear. Add a notation table.
20. **Wording.**
    - "We prove a negative result, machine-checked" → "We prove, and machine-check, a negative result".
    - "label UNSOUND?" should not appear in a paper.
    - "an internal shingle comparison" needs the method and the threshold.
21. **Length.** A TDSC regular paper must fit the page limit. The current text plus the needed evaluation will exceed it unless §3, §5 and §6.4–6.6 move to appendices.

---

## 5. Questions to the authors

1. Of the 257 (scope i) and 237 (scope ii) certified ROBUST units, how many have a universal L_v for every realisable assignment? How many have a command-line language that some enabled modifier can actually affect?
2. Registry E9 states that ArgFuscator's real modifier code was run headless to produce 4,320 variants. Was the real generator executed? If so, why does the paper say it never was, and what fraction of those variants lie in τ⁺_p(c)?
3. Has τ_p ⊆ τ⁺_p been tested against outputs of the real JavaScript generator on adversarial inputs: multi-character case letters, URLs, IPs, Sed homoglyph contexts and long lines?
4. How many EVADABLE verdicts survive under:
   - (a) a one-to-one case model (E5);
   - (b) witnesses restricted to real matched attack command lines;
   - (c) witnesses whose obfuscated token is one ArgFuscator's authors validated on Windows?
5. Does Theorem W hold for Boolean combinations with negated `CommandLine` atoms, which Sigma's `not` allows? If not, what is the least repair in that fragment for your example?
6. Under a length bound N, what are the tight lower and upper bounds on the size of a W⁺ formula equal to ρ(L) on Σ^{≤N}?
7. What fraction of least repairs (E7 A1) convert to a regex below a size a real back-end accepts, for example 32 KB? What are their false positives on OpTC?
8. Do the UNDETERMINED, TIMEOUT and ERROR units under scope (i) (99 trimmed) change under scope (ii)? What is the scope-(ii) verdict table for all 813 units?
9. For PCC 2, why is the absence of multi-character keys under F/FC kinds (R5-2) not checked inside the verified checker? What would that cost?
10. Which parts of the PCC infrastructure (format, driver, Coq libraries) appear in the earlier manuscript COSE-D-26-07858? Is that earlier checker extracted from Coq?
11. Who, other than AI agents, has checked the paper proofs (T20–T23) and the ArgFuscator transliteration?
12. What is the disclosure plan for F1 and for the per-rule EVADABLE results, and has SigmaHQ been contacted?
13. Is "realisable" (§2.1, Definition 1) decided completely by the solver for every atom type in the corpus, or can the solver return "unknown"? How are unknowns treated: as realisable (sound) or as skipped?
14. The evaluated (rule, tool) pairs assume the obfuscated program is the tool the rule mentions. How are rules handled that match a parent (for example cmd.exe) launching the tool, where the logged command line is the parent's?

---

## 6. Claim-evidence audit (abstract and introduction)

Legend:
- **S**: supported (source cited);
- **P**: partly supported;
- **U**: unsupported or contradicted;
- **PEND**: pending.

| # | Claim (location) | Status | Evidence / comment |
|---|---|---|---|
| 1 | "ArgFuscator with its ten modifiers on 71 profiles of 68 Windows executables" (abstract; §1) | P | L01 and the pinned commit `aeca415`. The count is not tabulated in the registry; E9 mentions 44 tools. Reconcile |
| 2 | "Robustness … reduces, per assignment …, to a regular inclusion; this reduction is proved in Coq" (abstract) | S (reduction) / P (regularity) | `Robust.v`: `universal_reduction_iff`. Regularity of L_v and of τ⁺ images is a paper and implementation claim (Elgot–Mezei; automata code tested, not proved) |
| 3 | "The least repair … is L ∪ τ(L). We prove in Coq that it is least" (abstract) | S | `Pcc.v` `least_repair` (T4). Elementary |
| 4 | "least against an attacker who re-applies the generator exactly when it is closed" (abstract) | S | `Pcc.v` `one_shot_iff`, `cl_least_closed`, `iterated_robust_iff` (T6–T8) |
| 5 | "That condition is decidable per rule" (abstract) | P | Paper argument (rational τ ⇒ regular inclusion). Not mechanised. Practically decided on almost no instance (E3; `certify_summary.json`: 8 of 12 budget exceeded) |
| 6 | "in the fragment Sigma offers without regular expressions, positive Boolean combinations …, even a one-modifier attacker can force … no least and no minimal robust repair" (abstract) | P | `NoLeast.v` `no_least_W`, `no_minimal_W`, `no_least_W1`, `no_minimal_W1` (T15–T18a). Correct as mechanised. "The fragment Sigma offers" is inaccurate (Sigma has `not`), and the result depends on unbounded length (W4) |
| 7 | "This holds under Sigma's default case-insensitive matching" (abstract) | P | `NoLeast.v` `Rci_not_W`, `no_least_W_ci`, `no_minimal_W_ci`; `NoLeastLetters.v` (ASCII fold instance). Closure reading only. RuleProof's Unicode fold is not modelled in Coq |
| 8 | "accepted only with a proof-carrying certificate … checked by a checker extracted from Coq" (abstract) | S (class / character level) | `Pcc.v` `robust_ok`, `least_ok`; `ClassAbs.v`; `CharStage.v` `robust_c_ok`; E1, E1c, E1-ii |
| 9 | "its trusted base is small and stated explicitly" (abstract) | P | The checker TCB (kernel, extraction, driver) is small. The *binding* TCB (compiler, model T25, producer, solver, flip table) is large, though stated (§6.6) |
| 10 | "Verdicts are stated for an attacker who may also rename the invoked binary" (abstract) | P | ROBUST verdicts: E10, E1-ii, E10-X. Not yet for hardening P3 (E11 unreported) or least repairs (E2 scope (i)); R42 |
| 11 | "caught by our independent cross-check and changed 7.4% (19 of 257) of the ROBUST verdicts" (abstract) | S (counts) / P (statistics, independence) | Registry E10 table. All 19 from 4 of 62 rules. The CP interval is inappropriate for a census (W8). "Independent" means a separate implementation within the same AI-assisted project |
| 12 | "148 ROBUST … 133 were certified. The other 15 had exact counterexamples … exposed a soundness defect … since fixed" (abstract) | S | `certify_summary.json` → `robust` (pairs 148, VERIFIED 160 groups, COUNTEREXAMPLE 15, EXACT 15); registry E1 pre-R2-3; L24 |
| 13 | "[PENDING: E1 on the re-run (v3) records; least repairs …; hardened-vs-least]" (abstract) | PEND (E1 v3 actually available) | E1 v3: 257/257 (scope i); E1-ii: 237/237; E1c: 257/257 PCC 2. Least repairs: 11 groups, pre-fix, scope (i) only |
| 14 | "None of these gives a defender a *guarantee* about a rule, or the *best* fix" (§1) | P | True for AMIDES, SPECTRA, ArgFuscator and `windash`. Rubin et al. 2005 give completeness guarantees in the NIDS setting |
| 15 | "An exact robustness decision … over all matched command lines" (§1 C1) | P | Sound and witness-exact, but incomplete (99 of 813 trimmed units undecided, E0 (a)). Relative to τ⁺ |
| 16 | "To our knowledge, deciding it exactly over command lines, for a published generator's model and with checkable certificates, is [new]" (§1 C1) | P | Plausible. The prior-art search is internal (L18). Missing related work: Vigna et al. CCS 2004; Christodorescu and Jha ISSTA 2004 |
| 17 | "least repairs exist semantically and are regular (elementary; Proposition 2)" (§1 C2) | S | `least_repair`; Elgot–Mezei (known) |
| 18 | "a per-rule decidable criterion …; not claimed as new" (§1 C2) | S | `one_shot_iff` |
| 19 | "Theorem W … mechanised in Coq. Part (b) is an instance of polynomial-closure theory … (c) … Moore family" (§1 C2) | S (mechanisation) / P (citations) | `NoLeast.v`. Pin–Weil, Place–Zeitoun and Cousot–Cousot still `[VERIFY]` |
| 20 | "Since `|re` expresses every least repair, the practical consequence is only that wildcard-only repairs cannot be optimal" (§1 C2) | P | False on a bounded domain (W4.1). Honest otherwise |
| 21 | "certificates for chains of symbolic transducers over character classes, with exact image certificates … that make least repair (P5) … checkable" (§1 C3) | S (theory) / P (evaluation) | `stage_ok`, `chain_ok`, `least_ok`. Empirically 11 least groups, pre-fix, scope (i) |
| 22 | "The checker is extracted from Coq, following Boyer, Genet and Jensen" (§1 C3) | S | `PccExtract.v`; TCB item 1 |
| 23 | "Kan and Lin (CPP 2026) verify symbolic-transducer products in Isabelle …; our format differs in certifying exact images" (§1 C3) | S | Kan and Lin exist (VERIFIED: arXiv 2504.07203, CPP 2026 programme). The distinction is reasonable |
| 24 | "The transfer to characters (Proposition A) is proved in Coq" (§1 C3) | S | `ClassAbs.v` `reflects_img`, `reflects_chain`, `robust_chars`, `repair_chars`, `least_chars` (T19) |
| 25 | "that the producer meets its conditions is checked at run time by independent, unverified code" (§1 C3) | S | `pcert.check_wf`, `check_csft`, `wf_bruteforce.py` (45/45 agree, 45/45 mutations rejected). For PCC 2: `CharStage.v`, except the flip-table trust (R5-2) |
| 26 | "Evaluation on SigmaHQ (§8), with all denominators, ablations and independent cross-checks" (§1 C4) | PEND / U as written | The registry has E0 ablations, cross-checks and denominators, but the manuscript shows `[PENDING]` |
| 27 | "robustness is upward-closedness, which is PSPACE-complete … (Karandikar, Niewerth and Schnoebelen, 2016, Prop. 7.1)" (§1) | P | Known result, cited. Proposition number UNVERIFIED by me (`[CHECK]` in the references) |
| 28 | "The two texts share no passage outside the reference lists (an internal shingle comparison)" (§1) | P | R26: 0.00% of 8-word shingles. Internal, method not given |
| 29 | "That τ⁺ contains the real generator is validated by testing and replay, not proved, and the generator was never executed" (§1 Scope) | U (internally contradicted) | Registry E9: "4,320 generator variants: ArgFuscator's real modifier code, run headless". Validation against the real generator is not reported |
| 30 | "a decision procedure … large enough that its own soundness is a real question; here it had a non-trivial answer (§6.7)" (§1) | S | R2-3; `certify_summary.json` (15 EXACT); L24 |
| 31 | "under review elsewhere" (§1, relation to earlier work) | U (if submitted to C&S) | PUBLICATION_DIFFERENTIATION: COSE-D-26-07858 is at C&S |

---

## 7. What would make this an accept (prioritised, with effort)

| Priority | Change | Effort |
|---|---|---|
| 1 | **Write the evaluation** around explicit research questions, with tables and figures. Use the completed registry results: E0 (a)–(c), E1 v3, E1c, E1-ii, E8, E10, E10-X. Reconcile every number with committed files by script (W1, W2) | 1–2 weeks of writing; no new compute |
| 2 | **Fix the internal contradictions** (W2.1–2.7): generator execution, E2 "always", E3 "undecided on every instance", abstract headline, scope claims, "elsewhere" | 1–2 days |
| 3 | **Validate T25 against the real generator**: run ArgFuscator's JavaScript at the pinned commit on AMIDES attacks, L_v samples and adversarial inputs (≥ 10⁶ outputs), and check membership in τ⁺_p (W5.1) | 3–5 days engineering, about 1 day compute |
| 4 | **Stratify ROBUST and EVADABLE verdicts** by triviality and by modifier dependence, including E5 (multi-character case) and real-command witnesses (W3, W5.3) | 3–5 days |
| 5 | **Baselines and false positives**: run E6 (B0–B4, H, ρ) and E6-A1 (OpTC, all days), with rule-level intervals (W6) | 1–2 weeks compute and analysis |
| 6 | **Scope (ii) everywhere**: re-run the undecided E0 units, E11 hardening P3, and E2/E3 on v3 records with `--save-least`, on a pre-registered random or complete sample, not `--order small` (W2.5, W7) | 1–3 weeks compute; or reframe the title to "certified robustness" and present repair as theory plus case study (1 week) |
| 7 | **Strengthen or reframe Theorem W**: a bounded-length size lower bound (mechanise from `pb_free`); address the fragment with `not`, or reword to "positive fragment" (W4) | 1–2 weeks for the theory; 1 day for rewording only |
| 8 | **Statistics**: census framing, rule-level counts, cluster-aware intervals if inference is claimed; replication on a later SigmaHQ snapshot (W8) | 2–4 days plus one snapshot re-run |
| 9 | **Ethics, disclosure and AI statement**: SigmaHQ disclosure, aggregate-only release, licences, a completed AI statement, human expert check of paper proofs and model (W12) | 1 week, with external dependencies |
| 10 | **Presentation rewrite**: running example, 4–6 figures, internal IDs removed, theory compressed, TCB detail to an appendix, related work extended (Vigna et al. 2004; Christodorescu and Jha 2004; Ptacek and Newsham 1998; Handley et al. 2001) (W10, W14) | 2–3 weeks |
| 11 | **Reproducibility package**: DOI-archived artefact, committed summaries for every reported number, registry-versus-result commit-time table, one-command table regeneration (W11) | 1 week |
| 12 | **Self-overlap**: an explicit statement of which certificate infrastructure is from the earlier manuscript, the earlier manuscript given to the editor, a cover-letter declaration (W13) | 1 day (author) |
| 13 | **Clear all `[VERIFY]`/`[CHECK]` citations** and the minor issues of §4 | 3–5 days |

---

## 8. Recommendation

**As the draft stands: Reject, with encouragement to resubmit.** For a venue that does not use that category, read this as **major revision at the lower bound**.

The formal core is real and carefully done:
- an axiom-free Coq development of a certificate checker for exact transducer images, inclusions and least-repair claims;
- a mechanised class-to-character transfer;
- a character-level format whose side conditions the checker decides;
- a mechanised (if narrow) expressiveness result.

The engineering discipline is unusually high: pre-registration, denominators, honest negative results, a rule binder that independently confirms 278/278 and 238/238 certificates, and two soundness defects found and reported rather than hidden.

But the submission is not yet a paper:
- The evaluation and conclusion are missing or pending.
- There are no baselines and no false-positive data.
- Several statements contradict the authors' own registry and data.
- The repair half of the title rests on 11 pre-fix, scope-(i) groups.
- The significance of the ROBUST certificates is unknown, because the trivial cases are not separated out.
- The attacker model has been validated only against artefacts produced in the same project, never against the generator itself.
- Theorem W's practical message does not survive the bounded command-line length of Windows.

A TDSC reviewer would not accept the current draft. A C&S reviewer would at best ask for a full resubmission.

**If every item in §7 were done: Minor revision, plausibly Accept.** That means: the evaluation written from completed scope-(ii) results; T25 validated against the real generator; trivial verdicts stratified; baselines and false positives reported; Theorem W restated quantitatively or correctly scoped; contradictions removed; ethics and overlap declared. The paper would then make a solid, well-scoped contribution: the first certified, exact-image analysis of real detection rules against a formal model of a published obfuscation generator, with honest trust boundaries. That fits C&S well and is competitive for TDSC.

The remaining risk is the significance of the attacker model. Robustness against ArgFuscator is not robustness against SPECTRA-style re-realisation. The authors already state this clearly; it would keep a strict reviewer at "minor" rather than "accept" unless the stratified results show many non-trivial certified rules.

---

### Sources consulted by web search (bibliographic existence only)

- Kan and Lin, Certified Symbolic Finite Transducers, arXiv 2504.07203: https://arxiv.org/abs/2504.07203v1 ; CPP 2026 listing: https://popl26.sigplan.org/details/CPP-2026-papers/11/Certified-Symbolic-Finite-Transducers-Formalization-and-Applications-to-String-Analy
- Vigna, Robertson and Balzarotti, CCS 2004: https://seclab.cs.ucsb.edu/publications/vigna2004testing_network-based
- Christodorescu and Jha, Testing malware detectors, ISSTA 2004: https://research.cs.wisc.edu/wisa/papers/issta04/index.html
- Ptacek and Newsham, 1998: https://insecure.org/stf/secnet_ids/secnet_ids.html
- SPECTRA (Shoaib, Muthusamy, Alkhatib, Hassan), IEEE S&P 2026: https://cyberinitiative.org/research/research-showcase/2026/catch-me-if-you-can.html
- CreateProcessW `lpCommandLine` limit of 32,767 characters: https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw
