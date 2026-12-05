# Prior-art matrix (RULEPROOF INFINITY)

**Sources.** Compiled from an internal literature review run by an AI sub-agent on
2026-12-05. That review used web search and checked each venue against a publisher, DOI, dblp
or arXiv page. Entries marked UNVERIFIED could not be checked. This is internal review, not
external peer review. The author must re-check every citation before using it in a manuscript.

**Claims under review.**

- **C1:** exact universal robustness decision.
- **C2:** certified hardening (P1, P3).
- **C3:** least or optimal repair, the iterated attacker, and the wildcard fragment.
- **C4:** proof-carrying results checked by a Coq-verified, extracted checker.

## Matrix

| Work | Venue (verified) | What it guarantees | What it does not address (relative to C1–C4) | Novelty threat |
|---|---|---|---|---|
| Uetz et al., "You Cannot Escape Me" (AMIDES) | USENIX Security 2024 | Empirical evasion study of Sigma rules; ML detector of evasions | No decision procedure, repair or certificates | Low (motivation, baseline) |
| Shoaib et al., "Catch Me If You Can" (SPECTRA) | IEEE S&P 2026 | Empirical, procedure-level command re-realisation; 72.9% rule coverage | Attacks only; no formal model, decision or repair. **Robustness to ArgFuscator does not imply robustness to re-realisation** | Low for novelty; **medium for significance** (scope must be explicit) |
| Beukema, ArgFuscator | Blog and tool, 2025; Nullcon 2025 | Executable-equivalence checks (empirical) | No formal semantics or rule evaluation | None (it is the threat model) |
| Bohannon, Invoke-DOSfuscation; Revoke-Obfuscation | Black Hat 2017/2018 | Generators, ML detection | Rule robustness | None |
| Ordeal (PrincipleBreach) | GitHub 2026 | Mutation testing of Sigma rules, advisory fixes | Testing; fixes not checked | Low–medium (practical framing of C2) |
| Sigma `windash` and similar modifiers | SigmaHQ docs | Hand-built widenings | Not derived or certified | Low |
| Prelipcean & Dima, formal verification of detections via CADP | EPTCS 427 (FROM 2025) | Bisimulation and trace inclusion between detection rules and attack trees | Not string obfuscation; no repair | Low–medium |
| Rubin, Jha, Miller | ACSAC 2004; IEEE S&P 2005 | Attack transformations as inference rules; signatures checked against a transformation-closed attack language | Session level; testing and refinement, not exact inclusion over SFTs; no certificates | **Medium (closest conceptual prior for C1/C2)** |
| Dalla Preda, Christodorescu, Jha, Debray | POPL 2007 | Soundness and completeness of a malware detector with respect to obfuscation classes | Binaries; no rule decision or repair | **Medium (prior notion of "robust w.r.t. a transformation class")** |
| Veanes et al., symbolic finite transducers | POPL 2012 | SFT algorithms and decidability | Background technique for C1 | High as background (technique not new) |
| Hooimeijer et al., BEK | USENIX Security 2011 | Sanitizer analysis with SFTs: can an attack string be output? | Sanitizers, not detection rules; no rule repair | Medium–high for the C1 technique |
| Argyros et al., "Back in Black"; SFADiff | IEEE S&P 2016; CCS 2016 | Learned filter models, evasion search | Learned, not exact; no certified repair | Medium |
| Yu, Alkhalaf, Bultan; Alkhalaf, Aydin, Bultan | ICSE 2011; ISSTA 2014 | Automata-based synthesis of sanitizer patches | Program sanitizers, not detection rules; no proof-carrying check | Medium for C2 |
| Chen et al., OSTRICH | POPL 2019 | String constraints with transducers | Alternative engine | Background |
| De Wulf et al.; Abdulla et al. (antichains, simulation) | CAV 2006; TACAS 2010 | Antichain inclusion | Used as-is | Background |
| Bonchi & Pous, HKC | POPL 2013 | Coinductive certificates for NFA equivalence, Coq-formalised | No transducers | Medium for C4 |
| Bouajjani, Jonsson, Nilsson, Touili, Regular Model Checking; Kesten et al.; Abdulla et al. survey; Bouajjani, Habermehl, Vojnar (abstract RMC) | CAV 2000; TCS 2001; CONCUR 2004; CAV 2004 | Iterated transducers, acceleration, abstraction | Exactly the iterated-attacker setting of C3 | **High as background for C3 (iterated case)** |
| Neider & Jansen; Chen, Hong, Lin, Rümmer | NFM 2013; FMCAD 2017 | Regular inductive invariants as certificates in RMC | No proof-assistant checker | Medium for C4 |
| **Boyer, Genet, Jensen**, "Certifying a Tree Automata Completion Checker"; Boichut et al. | **IJCAR 2008**; ICFEM 2012 | Coq-proved checker, extracted to OCaml, for an untrusted tool's automaton over-approximation of reachable terms | Tree automata and rewriting; not Sigma, SFTs, images with exactness or least repairs | **High for C4's architecture** |
| Necula, PCC; McConnell et al., certifying algorithms | POPL 1997; Comput. Sci. Rev. 2011 | Methodology | — | Background |
| Braibant & Pous; Nipkow & Traytel | LMCS 2012; ITP 2014 | Verified regex equivalence | No transducers | Medium for C4 |
| Pan et al., RFixer | OOPSLA 2019 | Minimal regex repair from examples | Example-based, no adversary | Low–medium |
| Zhang, Albarghouthi, D'Antoni, A3T | ICML 2020 | Robustness to programmable string transformations (ML) | ML analogue | Low |
| Pierazzi et al. | IEEE S&P 2020 | Problem-space attack formalisation (ML) | Analogue | Low |
| Pin & Weil (polynomial closure; dot-depth 1/2); Place & Zeitoun (separation and covering for low levels of the concatenation hierarchies) | UNVERIFIED (suggested by internal review from model knowledge) | Equational characterisation and decidability for the class W⁺ falls into (positive Boolean combinations of u₀Σ*u₁⋯Σ*u_k) | Rule repair | **High for Theorem W(b)**: (b) is an instance; the repair consequences (c, d) are the application |
| Elgot & Mezei; Griffiths; Weber; Haines | 1965; 1968; 1993; 1969 | Rational images of regular languages are regular; transducer equivalence undecidable in general; finite-valued case decidable; upward closures are regular | Underpin C3 | Background |

## What this means for the claims

| Claim | Established (cite; do not claim) | Plausibly new (qualified wording) |
|---|---|---|
| C1 | Rational images are regular (Elgot–Mezei). SFTs (Veanes). Antichains (De Wulf). Shannon expansion. Abstract RMC over-approximation. BEK's "can the attack pass" question. The robustness notion itself (Rubin et al.; Dalla Preda et al.). | Exact decision for Sigma field-atom semantics against a formal model of a published generator, over all matched command lines, with independently replayed counterexamples. "To our knowledge the first…" only with this qualification. |
| C2 | P1/P3 are regular inclusions. Automata-based repair of string checks exists (Yu et al.; Alkhalaf et al.). Hand-built widenings (`windash`). | A Sigma-expressible repair with exactly checked P1/P3 against the generator model. **Precision on benign data is empirical only.** |
| C3 | W⁺ is dot-depth 1/2 (polynomial closure), whose membership is characterised (Pin–Weil, UNVERIFIED), so Theorem W(b) is an instance of known theory. One-shot least repair L ∪ τ(L) is elementary (Elgot–Mezei); present it as a proposition. Iterated closure is regular model checking; its non-regularity and undecidability are folklore there. Insertion alone gives upward closures, which are regular (Haines), so a non-regularity example needs substitution or rewriting. | The **non-existence of least (hence of minimal) robust repairs in Sigma's wildcard fragment**, a proved negative result. The per-rule decidable criterion ("one-shot suffices" iff the least repair is closed), to the extent it is new; it is an elementary fixpoint fact, so claim it modestly. |
| C4 | The architecture (untrusted tool, certificate, Coq-proved extracted checker) is Boyer, Genet and Jensen (IJCAR 2008). Inductive invariants as RMC certificates. HKC. | Certificates for **chains of symbolic transducers over character classes** with exact image certificates (a functional bisimulation with a certified dead set). This makes **least/optimal repair (P5)** checkable, not only robustness. Specialised to Sigma semantics. Wording: "following Boyer et al.". |

## Unverified items

- "sigma-blindspot": no such work found.
- Any certified antichain-inclusion checker: none found. This may be new, but it is unverified.
- Lammich / CAVA verified automata: not checked.
- DSFDU (Computers & Security 2026): title only.
- Fogla & Lee (CCS 2006); Handley, Paxson, Kreibich (USENIX Security 2001); Wagner & Soto (CCS 2002): seen only in SPECTRA's reference list.
- Brzozowski–Knast dot-depth one, Place–Zeitoun statements, Haines: secondary sources only.
- Rule-generation papers (AUTOSIGMA, RulePilot, RuleGenie, LLMCloudHunter): titles only.
- No formal semantics or translation validation of Sigma/pySigma backends was found.

## Corrections to earlier repository references

The lolcads post cited in `docs/references.md` as "Evading Sigma" is titled "Outsmarting the
Watchdog: How can Adversaries evade Sigma Rule Detection during a Kerberos Golden Ticket
Attack?" (Vogel, Hackländer-Jansen, 2025-01-14). The submitted manuscript's reference list
should be checked by the author; it was not modified.
