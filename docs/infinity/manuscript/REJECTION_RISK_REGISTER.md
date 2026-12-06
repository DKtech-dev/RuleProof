# Rejection-risk register (2026-12-05)

The author's goal: one paper from which every known reason for rejection has been removed, for
IEEE TDSC or Computers & Security.

**Honest limit.** No paper can be made rejection-proof. Reviewer assignment and judgement vary,
and a new reviewer can raise a reason nobody listed. What can be done is to remove every *known*
reason, so that a competent reviewer has nothing substantive left to object to.

## Sources

The reasons below come from:
- **Venue scope:** the Computers & Security journal page. Cryptology is out of scope. Papers that
  apply an AI/ML technique to security, or that study the security of AI/ML systems, are out of
  scope.
- **IEEE reviewer guidance:** IEEE society and Computer Society reviewer guidance (novelty,
  significance, lasting archival interest, appropriateness) and IEEE's list of common rejection
  reasons (lack of significance, quality).
- **Desk rejection:** editorials on desk rejection (scope misalignment, insufficient empirical
  validation, reporting guidelines, similarity, originality, flawed design).
- **Practitioner accounts of security reviewing:**
  - "the evaluation does not back up the claims" (VUSec, threats to validity);
  - comparison with the state of the art under the same model (SIGARCH);
  - presentation as the most common complaint, and a recently read similar paper as the fastest
    route to rejection (UMD reviewing reflections);
  - papers that read as technical write-ups rather than science (S&P 2026 reviewer blog).

These are mostly practitioner opinions, not systematic evidence. No accepted TDSC or C&S paper on
exactly this topic was found, so the closest published comparators are conference papers:
- AMIDES, USENIX Security 2024;
- SPECTRA, IEEE S&P 2026;
- Prelipcean and Dima, EPTCS 427, 2025.

The lack of a close journal paper supports novelty. It also means reviewers may not know the area,
so the background must be self-contained.

## Register

Status key: **CLEAR** (removed, with evidence) · **OPEN** (work remains) · **AUTHOR** (only the
author can clear it) · **APPROVAL** (needs the author's yes).

| # | Known reason for rejection | Status | Evidence, or what clears it |
|---|---|---|---|
| R01 | Out of scope (C&S: no ML-applied-to-security; no cryptology) | CLEAR | Formal methods for detection rules. ML appears only as baseline B4. For C&S, say so in the cover letter. TDSC's scope explicitly includes dependability and security verification |
| R02 | Not novel: a similar paper exists | OPEN | Prior-art matrix and a related-work section covering AMIDES, SPECTRA, Rubin et al., Dalla Preda et al., BEK, SFT, regular model checking, certified checkers and 2026 preprints (ARMS, Long–Evans, exclusion ratchet, Maiorano, Outrata et al.). Clears with a final search in the month of submission, recorded with its date |
| R03 | Contribution not significant | OPEN | Needs the headline results: the fraction of SigmaHQ rules evadable under the model, certified repairs, false-positive cost, and the soundness defect the certificates exposed. Clears when E1–E6 are complete |
| R04 | Evaluation does not back the claims | OPEN | Every claim tied to a result file (EVIDENCE_MANIFEST, G31). Claims scoped to the modelled attacker. Clears when no [PENDING] remains and the claim-to-evidence audit passes |
| R05 | No or weak baselines; not compared with the state of the art under the same model | OPEN (G23 FAIL) | E6: B0 original, B1 `windash`, B2 generic normalisation, B3 model-informed normalisation, B4 AMIDES (two operating points), H OMEGA hardening, ρ least repair, on recall (AMIDES attacks) and false positives (SOCBED and OpTC). SPECTRA has no public code; this is stated, and its attack class is argued out of scope |
| R06 | Insufficient empirical validation / small or unrealistic data | OPEN | 768 rule–tool pairs; AMIDES real evasions; OpTC with 7 benign enterprise days (L27). Clears when E6-A1 is complete |
| R07 | Threat model unrealistic or too narrow ("only one generator") | OPEN | ArgFuscator is a published, defender-oriented model of 68+ executables. Scope stated in the title or abstract. Partly cleared by a second attacker family (registered before it is run) |
| R08 | Model fidelity unproven (τ⁺ ⊇ generator only tested) | OPEN / APPROVAL | Differential tests and replay exist (G15). Execution equivalence of modelled variants in an isolated Windows VM, with harmless commands, needs approval B |
| R09 | Soundness of the tool questionable | CLEAR (mostly) | Coq-extracted checker; PCC 1 and PCC 2 axiom-free; five internal adversarial reviews. The bug the certificates found in the earlier procedure is reported, not hidden. Remaining trusted items are listed in FORMAL_CONTRACT §5 |
| R10 | Proofs wrong or unchecked | CLEAR for the Coq results / AUTHOR | Coq results are machine-checked. The paper proofs (complexity, T21–T23) need the author's check, ideally an expert's (approval C) |
| R11 | Overclaiming | OPEN | An internal review on the finished paper checks every "first", "exact" and "certified" against the evidence. Only machine-checked results are called machine-checked. No claim beyond the modelled attacker |
| R12 | Scalability unclear | OPEN | Runtime and certificate-size distributions, timeouts and UNDECIDED counts with denominators (E0, E1, E2) |
| R13 | Practicality / usefulness unclear | OPEN / APPROVAL | Hardened rules are usable in Sigma. A running example. Real-world uptake (SigmaHQ contributions) needs approval A |
| R14 | Not reproducible | OPEN | Artifact with pinned inputs, scripts and checksums (G30). Third-party data fetched, not redistributed. An archived release with a DOI needs the author's approval |
| R15 | Statistical weakness (no confidence intervals, small denominators) | OPEN | Exact binomial (Clopper–Pearson) intervals for rates estimated from samples only; censuses of clustered units are reported as counts with the rule-level count beside them (CH-B-6), and any interval kept is computed at rule level with its population assumption stated. No p-hacking: all analyses were registered before the runs |
| R16 | Presentation: unclear, too long, notation-heavy | OPEN | Journal version with a running example and a figure; theory up front, formal details in appendices. Internal readability review. Within TDSC's page limit (if TDSC) |
| R17 | "Reads like a technical write-up, not science" | OPEN | Frame research questions, hypotheses and registered predictions (EXPERIMENT_REGISTRY), not tool features |
| R18 | Missing threats to validity / limitations | CLEAR (draft) | §7 and LIMITATIONS_REGISTER (L01–L27). Update after the evaluation |
| R19 | Ethics concerns (evasion research) | OPEN (draft exists) | Ethics section (TOP_TIER_PLAN §6). Generator never run on attack commands. Public data only. F1 excluded until disclosure |
| R20 | Duplicate / overlapping submission; self-plagiarism | OPEN / AUTHOR | Author's decision (§0c of TOP_TIER_PLAN): COSE-D-26-07858 is **not** withdrawn; the new paper waits for its decision. Cleared by a measured text-overlap figure, a contribution-difference table and a disclosure paragraph citing the earlier work, all checked against the venue's concurrent-submission policy (originality audit). Submission timing is the author's |
| R21 | Policy non-compliance (AI disclosure, data statement, format) | AUTHOR / OPEN | AI-use statement in the venue's wording (§10). Data-availability and competing-interest statements. Venue template |
| R22 | Citation errors, fabricated references, or claims a source does not support | OPEN (much reduced) / AUTHOR | CITATION_CHECK.md: 44 works exist, none fabricated. CITATION_CLAIMS_AUDIT.md (internal, 2026-12-05): 58 claims checked against the sources, giving 44 supported, 8 partial, 1 not supported and 5 unverifiable. All partial and not-supported claims were corrected, among them the Rubin et al. characterisation and the false Haines generalisation (counterexample: the Dyck language). Missing references 53–61 added. Still open: [CHECK]/[VERIFY] items needing full texts (Boyer–Genet–Jensen, Boichut et al.), and the author's own reading |
| R23 | Writing errors | OPEN | A final language pass (the author, or a human proofreader) |
| R24 | Lacks lasting archival value | OPEN | Theory (Theorem W, least repair, PCC) outlives the tool versions. The paper says so |
| R25 | A reviewer from the AMIDES or SPECTRA community sees competition, not complementarity | OPEN | Explicit complementarity: their methods detect or produce evasions statistically; ours certifies rules against a modelled attacker. Report where B4 wins |

### Register v2: further reasons found by reviewer-style investigation (2026-12-05)

Rule (author, 2026-12-05): a row that concerns scientific validity is CLEAR only with scientific
evidence. Discussing it in the manuscript is not enough.

| # | Known reason for rejection | Status | What clears it (evidence required) |
|---|---|---|---|
| R26 | Incremental over the author's own earlier paper ("salami slicing") | OPEN (evidence strong) / AUTHOR | Originality audit: the bodies share 0.00% of 8-word shingles (no shared 5-word sequence); the question, theory, certificates and experiments differ. The manuscript now has a "Relation to our earlier work" paragraph. Still open: the cover-letter disclosure and timing (author) |
| R27 | "Certified" is weaker than it sounds: certificates are not bound to the rule and profile (L21) | OPEN (rule side CLEAR with evidence; model side open) | E8: the clean-room binder found every certified group BOUND to its rule (278/278 scope (i) PCC 2; 238/238 scope (ii) PCC 1); certificates regenerate byte-identically. Still open: | Independent binder: clean-room code that rebuilds L_v from the rule YAML and τ's image from ArgFuscator's source, then checks equivalence with the certificate objects, run over every certified group, with coverage and disagreements reported |
| R28 | Mathematically trivial / theory already known | OPEN (confirmed risk, reframed) | Originality audit, with the lead checking the references: PSPACE-completeness is known (Karandikar et al. 2016) and is now cited, not claimed; ρ, τ* and the size bound are elementary; Theorem W is reframed as an expressiveness observation. What remains new: the exact certified analysis of real rules and the exact image certificates. This row clears only if the evaluation (E0–E7) is complete and strong |
| R29 | Character-level (PCC 2) certification shown only on samples | OPEN | E1c over every E1-certified pair, with timings and failures |
| R30 | Verdicts are relative to the generator, not to Windows (L25; multi-character case flips) | OPEN / APPROVAL B | E5 (one-to-one case model) and the Windows validation package executed on real Windows; until then, the affected verdicts are reported separately |
| R31 | The optimal repair is impractical: ρ is an automaton, not a Sigma rule, and its FP cost is unknown | OPEN | ρ emitted as a portable regex, validated by independent engines; size distribution; false positives on OpTC via detector R |
| R32 | Deployability in real detection back-ends not shown | OPEN | Hardened rules and ρ converted with pySigma back-ends and run in at least one real engine, on the same events as the RuleProof matcher, with agreement reported |
| R33 | Selection bias: the certified subset is the easy subset (timeouts and undecided pairs excluded) | OPEN, confirmed in part (CH-B-7: 232 of 237 certified scope-(ii) units are rules with no CommandLine atom; L29) | Denominators at every stage; a comparison of excluded versus included pairs (B's `stats/SELECTION_BIAS_R33.md`); ROBUST split by CommandLine atom in every table; non-trivial certified evidence comes from repaired rules |
| R34 | Benign data from one organisation in 2019 | OPEN (partly irreducible) | OpTC plus SOCBED; stated as a limit; no deployment-wide FP claim |
| R35 | Results tied to one SigmaHQ snapshot | OPEN | Snapshot commit recorded; a replication on a later snapshot if resources allow, or stated |
| R36 | Coq extraction trust (nat as OCaml int, overflow) | OPEN | A bound argument plus a driver check that every index stays far below max_int |
| R37 | AI-assisted research: doubt about validity or authorship | AUTHOR | The AI-use statement, the author's personal verification list, and provenance records |
| R38 | "Pre-registered" claims cannot be verified | OPEN | Git history shows that each registry entry was committed before its results (a table of commit times) |
| R39 | Dual use: a list of evadable rules helps attackers | OPEN (draft) | Aggregates only; responsible-disclosure plan (F1 private); the hardened rules are offered upstream (approval A) |
| R40 | Generality: only process creation and only ArgFuscator | OPEN | Scope stated in the title and abstract. The theory is for arbitrary relations τ; a second attacker family if registered |
| R41 | Multiple comparisons or cherry-picked baselines | OPEN | Every registered comparison reported; confidence intervals only; no selective significance claims |

| R42 | Attacker-model scope hides a soundness gap: τ⁺ assumes the binary keeps its name (L28, finding R6-1) | OPEN (ROBUST verdicts cleared; repairs pending) | E10 done: 7.4% [4.5, 11.3] of trimmed ROBUST verdicts (19/257) and 7.9% of all-domain ones (20/254) depended on the restriction, from 4 rules. Every cross-check contradiction unit is now non-ROBUST. E1-ii done: 237/237 E10-STILL_ROBUST units certified under scope (ii), and 18/19 flips confirmed by exact counterexamples (2 timeouts), with no disagreement. Scope (ii) PCC 2 done (237 certified, 19/19 flips confirmed) and rule binding done (238/238 BOUND). The existing cross-check restricted to scope-(ii) ROBUST units gives 0 contradictions (7.8 M outputs). Fresh-seed cross-check E10-X: 0 contradictions (423 units checked, 47 timeouts; 0.40 M commands, 4.5 M outputs). The abstract, model definition and threats section state scope (ii) and report the defect. **ROBUST side CLEAR with evidence.** Still open: hardening P3 and the least repairs (E2) were computed under scope (i). Under scope (ii) they must be re-decided, or reported as scope-(i) results, before any repair claim or SigmaHQ contribution |

## Order of work

R03–R06 and R12 depend on the running experiments and are the critical path. Then R05, R07, R11,
R15–R17 and R24–R25 in the writing. R10, R20–R23 belong to the author before submission. R08 and
R13 need approvals B and A.

Before the paper is called ready, every row must be CLEAR or explicitly accepted by the author.
