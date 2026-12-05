# Originality audit: summary (internal AI sub-agent, 2026-12-05)

This is an internal review by an AI sub-agent that was told to investigate independently. It
is not external peer review. The full report is kept in the private evidence repository,
because it discusses the author's manuscript that is under review. The lead checked the
references below: the arXiv records exist with these titles and authors.

## Verdicts

| Contribution | Verdict | Consequence for the manuscript |
|---|---|---|
| Exact robustness decision for Sigma rules against a generator model | Technique known (BEK; Dalla Preda et al.; Rubin–Jha–Miller); **application new**; no earlier formal decision, repair or certificate work on Sigma robustness found | Lead contribution, together with its evaluation |
| Exact image certificates, making optimality (P5) checkable | **Plausibly new, narrow.** Architecture known (Boyer–Genet–Jensen; CeTA). Kan–Lin, CPP 2026, verify SFT products in Isabelle (now cited) | Second contribution |
| Least repair ρ(L) = L ∪ τ(L) and the lattice | Known in spirit, elementary | Remark; the target of P5 and the yardstick for over-expansion |
| τ* and the one-shot criterion | Known: the inductive-invariant check of regular model checking | Remark |
| PSPACE-completeness | **Known**: upward-closedness, Karandikar–Niewerth–Schnoebelen 2016, Prop. 7.1 | Removed as a contribution; restated with citation |
| Certificate-size lower bound | Folklore | One sentence |
| Theorem W | Known in spirit: (b) is dot-depth 1/2 theory; (c) is the Moore-family condition; (d) follows from (c) | Expressiveness observation |
| Proposition A, PCC 2 | Known in spirit: the minterm alphabet; segment-start checks | Technical sections, not headline |
| Empirical findings | Evadability itself known from AMIDES; **the evaluation at scale is unfinished** | The paper's weight depends on E0, E1/E1c, E2, E6 and E7 |

## Differentiation from the manuscript under review

- 8-word shingles shared: 0.81% / 0.30% over the full texts, all of it in the reference lists.
  **Bodies: 0.00% in both directions**, and no shared 5-word sequence.
- The question, theory, certificates, Coq files and experiments all differ. Shared are the rule
  semantics, compiler and solver, the extracted-checker method, and the SigmaHQ repository.
- Policy: IEEE requires disclosure of current submissions and how the new one differs. Elsevier
  leaves same-author overlap to the editor. The manuscript now has a "Relation to our earlier
  work" paragraph and cites the earlier manuscript as under review. The cover letter must name
  COSE-D-26-07858 (author's task).

## Consequence for strategy

The novelty case rests on (1) an exact, certified analysis of real rules against the model,
(2) exact image certificates, and (3) a complete, honest evaluation, not on the theory items.
Finishing the evaluation at scale (E0–E7) is therefore the decisive work. Register R26 and R28
are updated.
