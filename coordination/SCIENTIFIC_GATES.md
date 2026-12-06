# Scientific gates

Coordinator-owned. A claim enters the manuscript only after it passes the claim gates. The
manuscript is "publication-ready" only after it passes the final gates. Each gate is marked
PASS, FAIL or N/A. A FAIL is stated with its reason; a gate is never waived silently.

## Claim gates (each claim and number)

| Gate | Test |
|---|---|
| C1 Source | A record file or proof is named in TRACEABILITY.md, with its SHA-256 and the producing command and commit |
| C2 Denominator | The unit, the population and every exclusion (time-out, error, undetermined, not run) are stated, and the counts add up |
| C3 Registration | The experiment was registered before its run (commit times). Deviations are disclosed |
| C4 Kind of evidence | Proof, certificate, exact decision, or sampling, stated as such. Sampling is never called proof |
| C5 Scope | Attacker scope (i) or (ii), domain, profile set and generator version are stated. No real-world effectiveness claim from synthetic data |
| C6 Independence | Any "independent" check names what it shares with the checked code. Shared logic means it is not called independent |
| C7 Challenge | No open blocker or major challenge in REVIEW_LOG.md affects it |
| C8 Reproduction | Headline numbers: reproduced from the records by a second script or account (D for WS-D4) |
| C9 Confidentiality | No F1 material, no unit-level evadable list, no redistributed third-party data |

## Final publication gates

| Gate | Test | Owner |
|---|---|---|
| F1-gate Proofs | Every theorem used is either machine-checked (named Coq statement, `Print Assumptions` clean or listed) or has a paper proof audited by WS-B1 with no open gap | B, then C |
| F2-gate Results | Every number passes C1–C9; no `[PENDING]` remains, or the paper states it as future work | C |
| F3-gate Novelty | Every novelty claim survived the prior-art challenge (WS-B2) with cited sources that were checked to exist | B, then C |
| F4-gate Statistics | Intervals, denominators and the R33 selection-bias comparison reviewed (WS-B3) | B, then C |
| F5-gate Reproducibility | The artifact reproduces the headline numbers from pinned inputs on a fresh machine (WS-D4); third-party data fetched, not shipped | D |
| F6-gate Adversarial review | Final review (WS-D4) findings resolved or stated as limitations | D, then C |
| F7-gate Integrity | AI-assistance disclosure accurate; no claim of external validation or endorsement; no claim that AI sessions are peer reviewers | C |
| F8-gate Author decisions | Submission venue, SigmaHQ package (A), Windows validation (B), external expert (C), F1 disclosure: decided by the author, or the paper is written without them | Author |

Passing these gates does not guarantee acceptance by any venue.
