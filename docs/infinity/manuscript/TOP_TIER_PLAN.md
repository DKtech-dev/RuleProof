# Plan: from draft to a top-tier submission (2026-12-05)

Goal stated by the author: the strongest possible paper for a top-tier venue, with the author as
sole author. This plan is an internal assessment. Acceptance cannot be guaranteed, and nothing
here replaces the author's own judgement or a human expert's reading.

## 0c. Author's decisions (2026-12-05, second; supersede §0, §0a and §0b where they differ)

**Venue and quality bar.**
- Primary venue: **Computers & Security**, for the best realistic acceptance prospects.
- The research is developed to IEEE TDSC standards or higher. Ambition is not reduced to fit
  the venue.

**Submitted manuscript COSE-D-26-07858: protected.**
- It is not withdrawn, modified or otherwise touched.
- The new manuscript waits for its editorial decision.
- Meanwhile we build substantial scientific differentiation, related-work disclosures and
  publication-ethics compliance (register R20, R26).

**Approvals.**
- **A (SigmaHQ): conditional yes.** Prepare validated, practically useful rule improvements
  that keep the legitimate exclusions, with measured false-positive consequences and
  independent validation. Draft pull requests and evidence privately. Nothing is published,
  submitted or disclosed without the author's final approval. F1 stays private.
- **B (Windows): yes.** Isolated Windows semantic validation with harmless commands and
  synthetic fixtures, wherever the environment permits, on free resources only. No charges and
  no bypassing of restrictions. If an external Windows environment is needed, prepare a
  reproducible package for the author.
- **C (external expert): yes.** Prepare a complete human-review package. The author selects and
  authorises the reviewer.

**Register.** The rejection-risk register is expanded continuously. A risk counts as cleared
only with scientific evidence where the objection is about scientific validity, never because
the manuscript discusses it.

**Priorities.**
- L21 binding.
- Contributions differentiated beyond known theory.
- Corpus-scale PCC 2.
- Defensible optimal repair.
- Attacker-model fidelity.
- Real-world false positives.
- Fair, reproducible baselines.
- Deployability.
- Verification of every citation claim.
- Scalability.
- Claim-to-evidence traceability.
- Differentiation from COSE-D-26-07858.

**Review.** After the experiments: at least five more independent internal review cycles, by
sub-agents with distinct methods. More cycles while meaningful problems remain. These are
internal AI reviews, never external peer review.

## 0b. Author's direction (2026-12-05): make the paper as strong as possible for IEEE TDSC

No paper has a near-certain chance at a selective journal. Reviewer assignment and judgement vary,
and the same paper can get different decisions from different reviewers. What can be done is to
remove every reason a competent reviewer could give for rejection. Ordered by expected effect:

| # | Strengthening | Status | Needs the author's approval |
|---|---|---|---|
| 1 | Complete evaluation (E1–E6, E6-A1), all denominators, every negative result reported | Running | No |
| 2 | Baselines (G23): B0–B4 incl. AMIDES, `windash`, normalisation; where each wins | After v3 | No |
| 3 | Real-world impact: hardened rules and bypass reports offered to SigmaHQ; merged changes are strong evidence | Not started | **Yes** (external contact) |
| 4 | Execution equivalence of modelled variants checked in an isolated Windows VM with harmless commands | Not started | **Yes** (VM; possibly paid resources) |
| 5 | Generality: a second attacker family, registered before it is run | Not started | No |
| 6 | One external human expert reads the paper before submission (internal AI reviews do not replace this) | Not started | **Yes** (the author chooses the person) |
| 7 | Five more internal adversarial reviews, on the finished paper: the soundness of claims, the statistics, and a reviewer-style report | After writing | No |
| 8 | Presentation: 12 IEEE pages, a running example, Figure 1, a headline table; proofs in the supplement; an artifact with a DOI | After results | No |
| 9 | The author verifies every proof statement, number and citation | Before submission | The author's own task |

## 0a. Final decision (2026-12-05, supersedes §0): Computers & Security

The author asked for the single venue with the highest chance of acceptance *and* the best
prestige, free to publish in and with no presentation.

**Choice: Computers & Security (Elsevier), subscription route (free).**
- **Chance of acceptance:** the highest of the free, no-presentation, well-regarded options. The
  work's formal depth is above the journal's usual level.
- **Prestige:** a Q1 security journal, and the natural home of applied detection-engineering
  research. Below TDSC, but well regarded.
- **Format:** there is no strict page limit to fight, so the full proofs and the full evaluation
  stay in the paper. That removes a common cause of reviewer complaints.
- **Condition:** submit only after COSE-D-26-07858 has been decided. The new paper must cite it
  and be clearly distinct from it (§2). The evaluation will take weeks in any case, so waiting
  costs little.
- **Not chosen:** TDSC (more prestige, lower chance of acceptance); TOPS (fee); conferences
  (presentation required).
- **Elsevier requirements:** a generative-AI declaration, CRediT statement, data availability,
  competing interests and highlights.

## 0. Decision (2026-12-05): IEEE Transactions on Dependable and Secure Computing (TDSC)

The author's criteria: top tier, the highest chance of acceptance, no publication fee, and no
presentation. Conferences (USENIX, S&P, CCS) require a presentation, so the target is a journal.

| Journal | Top tier | Free route | Fit | Notes |
|---|---|---|---|---|
| **IEEE TDSC** | Yes | Yes: traditional (non-open-access) submission. The hybrid OA fee is optional. Pages over the limit cost a mandatory charge (about $200 per page under the IEEE CS policy found; confirm the current figure) | Best: formal verification plus security of detection systems is TDSC's scope | 12 formatted pages including references (2018 IEEE CS policy; confirm). Supplementary material has no page limit, so the full proofs and model go there |
| ACM TOPS | Yes | No longer free by default: ACM became fully open access on 1 Jan 2026. An APC applies unless the corresponding author's institution is in ACM Open, or a waiver is granted | Good | Rejected: the fee criterion fails |
| Computers & Security | Q1, below TDSC | Yes (subscription route) | Good | COSE-D-26-07858 is under review there. Kept as the fallback after that decision |

**Correction (same day).** TDSC is more selective than Computers & Security. The same paper
has a *higher* chance of acceptance at C&S. Neither journal publishes an official acceptance rate
(none was found). TDSC is chosen because it is the strongest venue that meets all the author's
criteria, not because it maximises the chance of acceptance. If the chance of acceptance is
decisive, C&S is the better choice, once COSE-D-26-07858 has been decided.

**Chosen: IEEE TDSC, traditional route, main body within the page limit so that no charge
applies.** Fallback, if TDSC rejects: Computers & Security (once COSE-D-26-07858 is decided),
revised using the TDSC reviews.

Consequences for the work list:
- Write the main paper to the TDSC length, in IEEE two-column format. The proofs, the full
  trusted base, the complexity results and the per-modifier model go to the supplementary
  material.
- Check TDSC's current author guidelines: page limit, overlength charge, review model
  (anonymised or not), AI policy, and the related-submission declaration (§2).
- No acceptance is guaranteed. The decisive factors under the author's control: a complete
  evaluation with every denominator, baselines (G23), a clean artifact, and claims scoped exactly
  to the evidence.

Sources (checked 2026-12-05):
- computer.org/csdl/journals/tq/write-for-us/15068 (TDSC author page);
- ieeecs-media.computer.org/assets/pdf/MOPC_policy.pdf (IEEE CS page limits and charges);
- acm.org, "ACM's Transition to Full Open Access - January 1, 2026";
- openalex.org/sources/s12529635 (Computers & Security: hybrid).

Sections 3 and 5 below were written for a conference version and are kept for reference.

## 1. Authorship and disclosure

- **Byline.** The author alone. AI tools cannot be authors under the policies checked (ACM:
  generative AI tools "may not be listed as authors"; COPE and Elsevier say the same). The author
  verifies, and takes responsibility for, every claim, proof, number and citation.
- **Disclosure.** Policies differ by venue and change often. Re-check the target venue's call
  before submission.
  - ACM's 2025 policy (CCS) requires disclosure of content generated with AI tools. A later ACM
    statement relaxes this for writing assistance only, but still requires research use to be
    described in the methods.
  - The USENIX Security '27 call text found did not show a generative-AI rule.
  - Elsevier (Computers & Security) requires a disclosure statement.
  - The research use here (code, proofs, experiments, internal reviews) goes beyond writing
    assistance. §10 of the draft is therefore kept, for the author to adapt to the venue's
    wording. Removing it would contradict the provenance records in this repository, which are
    public.
- **Double-blind review** (USENIX, S&P, CCS): the submitted PDF must be anonymised.
  - Cite RuleProof and COSE-D-26-07858 in the third person.
  - Link an anonymised copy of the artifact, not this repository: the branch name, commit
    metadata and docs identify the author.

## 2. Overlap with the paper under review

COSE-D-26-07858 is under review at Computers & Security. Every venue considered forbids
concurrent submission of substantially overlapping work. Before submitting:
- confirm that the new paper's contributions (exact robustness decision, least repair, Theorem W,
  proof-carrying certificates) are absent from COSE-D-26-07858
  (PUBLICATION_DIFFERENTIATION.md, gate G32);
- cite the earlier paper for the shared rule semantics and compiler;
- declare the related submission where the venue asks for it.

## 3. Venue

| Venue | Fit | Known dates (verify on the call) |
|---|---|---|
| USENIX Security '27 | Best fit: systems security with formal guarantees and a large artifact; artifact evaluation; AMIDES appeared there | Cycle 2: registration 19 Jan 2027, papers 26 Jan 2027 (USENIX call, as found 2026-12-05) |
| ACM CCS 2027 | Good fit; formal-methods-heavy security papers are common | Not checked |
| IEEE S&P 2027 | Good fit; SPECTRA appeared there; rejected papers wait one year | 2027 deadlines not found |
| NDSS 2028 | Acceptable fit | Not checked |

**Recommendation:** USENIX Security '27 cycle 2, *only if* the v3 evaluation (E1–E6) is complete
by about 10 January 2027. That leaves time to write the 13-page version and have the author check
it. Otherwise, the next cycle of USENIX Security or CCS. Submitting with [PENDING] numbers would
waste a cycle: most top-tier venues make a rejected paper wait before it can be resubmitted.

## 4. What a top-tier programme committee will ask, and what answers it

| # | Likely objection | Current state | What makes the answer strong |
|---|---|---|---|
| 1 | "One generator. Is this just ArgFuscator?" | Model of 10 modifiers × 71 profiles | Frame the method as generator-agnostic: any transducer-expressible attacker. Show a second attacker family (e.g. cmd.exe caret/quote insertion documented by Invoke-DOSfuscation), modelled from documentation only and without running attack generators, and state the limit: SPECTRA-style tool substitution is out of scope. |
| 2 | "What is the practical impact?" | Pending v3 | One headline table: the fraction of SigmaHQ process-creation rules evadable under the model; the fraction certified robust after least repair; the false-positive cost on OpTC (7 benign days) and SOCBED; recall on AMIDES's real evasions. Every number with its denominator. |
| 3 | "Why not AMIDES, or `windash`?" | G23 FAIL | E6: B0–B4 against H and ρ on the same data. The argument is complementarity: certified, explainable rule changes versus a learned classifier. Report where B4 wins. |
| 4 | "Is the theory new?" | Propositions 2 and 4 are elementary | Lead with what is new: Theorem W (no least or minimal repair in Sigma's wildcard fragment, mechanised) and exact image certificates making *least* repair checkable. Keep the elementary results short and call them elementary. |
| 5 | "Can I trust the tool?" | Strong: Coq-extracted checker, PCC 2, five internal adversarial reviews | Lead with the soundness defect that the certificates exposed in the earlier procedure (§6.7). It is concrete evidence for proof-carrying results. Describe the reviews as internal; claim no external validation. |
| 6 | "Does it scale?" | Budgets and timeouts recorded | Runtime and certificate size CDFs; undecided and timeout counts are reported, never dropped. |
| 7 | "Execution equivalence is assumed" | ArgFuscator's own claim; the generator was never executed | Keep the stated scope. A small, authorised test in a sandboxed VM, with harmless commands only, that the modelled variants of a few profiles execute equivalently would strengthen §7; it needs the author's approval and a Windows VM. |
| 8 | "Only Windows process creation" | True | State it in the title or abstract scope; name the transfer to other logsources as future work. |

## 5. Shape of the submission

- **Length.** About 9,800 words now, plus long proofs. USENIX allows 13 pages of body text plus
  references and appendices; reviewers need not read appendices. Main body:

  | Section | Pages |
  |---|---|
  | 1 Introduction, with a one-rule running example and Figure 1 (rule → obfuscation → bypass → least repair → certificate) | 1.5 |
  | 2 Model | 1.5 |
  | 3–4 Decision | 2 |
  | 5 Repair theory (Theorem W in full, the rest summarised) | 2 |
  | 6 Certificates and trusted base | 2 |
  | 7 Evaluation | 3 |
  | 8 Related work | 0.75 |
  | 9 Discussion, limits, conclusion | 0.25 |

  Proofs, the full trusted base, the complexity results and the per-modifier model go to
  appendices.
- **Mandatory sections at USENIX** (check the '27 call): "Ethics considerations" and "Open
  science". Drafts are in §6 below.
- **References.** Build the list from CITATION_CHECK.md, fixing the 10 details it flags and
  resolving the 2 CHECK items (Pin–Weil; Place–Zeitoun).

## 6. Draft sections the venue requires (for the author to adapt)

**Ethics considerations (draft).**
- This work studies how detection rules can be evaded, in order to make them robust.
- The obfuscation model was derived from ArgFuscator's public, defender-oriented documentation
  and source code. Its generator was never executed on attack commands, and no new evasion
  technique is introduced.
- All experiments use public rules and public or published datasets: SigmaHQ (DRL 1.1), AMIDES
  data, and DARPA OpTC (CC-BY 4.0; benign days only, aggregates only). There were no human
  subjects and no live third-party systems.
- Counterexamples are published as rule-level aggregates. Hardened rules are offered for upstream
  contribution only after the maintainers have been contacted. [Author: any third-party product
  issue found during the work is excluded from the paper until responsible disclosure is
  complete.]

**Open science (draft).**
- The artifact contains the model, decision procedure, certificate producer, the Coq theories and
  the extracted checker, the experiment drivers, pinned inputs, and summary outputs with
  checksums.
- Third-party data (AMIDES, OpTC, SigmaHQ) is fetched by scripts and not redistributed.
- An anonymised copy is provided for review. Artifact evaluation will be requested.

## 7. Work list, in order

1. **Finish the v3 evaluation** (E0 at 396/768 pairs on 2026-12-05). Then run E1, E1c, E2, E3,
   E5, E6 and E6-A1 (OpTC) as registered. This is the critical path: no top-tier submission
   without it.
2. **G23: run the baselines** (E6) and the AMIDES recall comparison.
3. **Second attacker family** (objection 1). It must be registered before it is run.
4. **Write the 13-page version** from the evaluation, with Figure 1 and the headline table.
5. **References and anonymisation**; ethics and open-science sections.
6. **Author verification pass**: every [VERIFY] and [PENDING], every proof statement, the
   AI-assistance statement in the venue's wording, and the overlap check (§2).
7. **Optional, needs approval:** sandboxed execution-equivalence check (objection 7); an
   external expert read before submission (cannot be replaced by the internal AI reviews).
