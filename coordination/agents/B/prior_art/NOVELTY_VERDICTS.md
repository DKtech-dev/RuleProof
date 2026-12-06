# WS-B2 novelty verdicts (account B)

Account B is an AI session, not an independent human reviewer. Verdicts: *supported*,
*weakened* (needs rewording or added citations), *refuted*. Sources: `SEARCH_LOG.md` (Q-numbers).

## Part 1: blind verdicts (written before reading the internal originality audit)

| Claim | Blind verdict | Reason and sources |
|---|---|---|
| NC1 exact robustness decision vs a published generator's model, with certificates | **supported, weakened in wording** | No prior decision, guarantee or certificate for Sigma/SIEM rules against a formal obfuscator model was found (Q1, Q3–Q6, Q13, Q20, Q29, Q36). But the decidability is classical (rational images are regular, Q39; string constraints with transducers, Q17), and the robustness notion is prior (Q11, Q32). The manuscript already says the notion is not new; it should also say plainly that the *decision problem* is classically decidable and that the novelty is the application (model of a real generator, Sigma semantics, exact refinement, certificates) |
| NC2 least repair ρ(L) = L ∪ τ(L) | **supported as labelled (elementary; not a novelty claim)** | Not found stated for evasion attackers (Q10). Automata-based repair synthesis of string filters exists (Q18) and should be cited as the neighbouring line |
| NC3 Proposition 4 (iteration criterion) | **supported as labelled (not new)** | "L inductive iff τ(L) ⊆ L" is standard RMC (Q9). The manuscript's disclaimer is correct; cite Neider and Jansen 2013 or Bouajjani et al. 2000 |
| NC4 Theorem W | **supported (modest)**, conditional on WS-B1 | No prior statement found (Q22, Q25, Q27). The manuscript already calls it an instance of polynomial-closure theory and of the Moore-family condition; that framing is appropriate. Novelty is the observation for Sigma's fragment and its mechanisation, not new language theory |
| NC5 exact image certificates for SFT chains; extracted checker | **supported** | No certificate format for exact transducer images found (Q24, Q35). Kan and Lin 2026 verify an implementation (Q8), CertiStr is a verified solver (Q37), Braibant–Pous a verified decision procedure (Q30), Bonchi–Pous Coq-formalised bisimulation-up-to (Q24), Boyer–Genet–Jensen the architecture (Q23). Recommend citing Q24/Q30/Q37 as the "verified decision procedure" alternative |
| NC6 SFT model of ArgFuscator | **supported** | Nothing found modelling ArgFuscator formally (Q2, Q29) |
| NC7 "None of these gives a defender a guarantee about a rule, or the best fix" | **supported for the named works**; context incomplete | SPECTRA §7 explicitly leaves defences out of scope (Q3, text checked); AMIDES is ML-based (Q4). But guarantees about signatures under adversaries exist in other settings (Hamsa, Q19; Dalla Preda, Q32) — add Hamsa to §9 if absent |
| NC8 PSPACE-completeness citation (KNS 2016 Prop. 7.1) | **citation correct only for NFA input** | Prop. 7.1 is for NFAs (binary alphabet); Prop. 7.2: NL-complete for DFAs (Q16, text checked). The manuscript's restatement must name the input representation; WS-B1 audits T21/T22 against this |

## Part 2: final verdicts (after the comparison; see COMPARISON_WITH_INTERNAL_AUDIT.md)

The blind verdicts stand, with these refinements after reading §1 "Borrowed", §5.4 and §9:

| Claim | Final verdict | Change from blind, and why |
|---|---|---|
| NC1 | **supported** (qualified, as already worded) | §1 "Borrowed" already credits Elgot–Mezei, SFTs, BEK and "the complexity of the problem", and §9 cites OSTRICH; the blind "weakened in wording" is withdrawn |
| NC2 | **supported as labelled** | §9 cites Yu et al. and Alkhalaf et al. (lines 1007–1009) |
| NC3 | **supported as labelled** | §9 cites Bouajjani et al., Neider–Jansen |
| NC4 | **supported (modest)**, pending WS-B1's audit of part (b) | unchanged |
| NC5 | **supported** | §9 cites Bonchi–Pous and Braibant–Pous; unchanged |
| NC6 | **supported** | unchanged |
| NC7 | **supported**; minor addition | add Hamsa (D2) to §9 |
| NC8 | **weakened (wording)** | Theorem 3 (line 623) must restrict the KNS citation to NFA/regex input; DFA input is NL-complete (CH-B-1) |

No novelty claim is refuted by account B's search.
