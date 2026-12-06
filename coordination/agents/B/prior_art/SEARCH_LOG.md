# WS-B2 blind-phase prior-art search log (account B)

Account B is an AI session, not an independent human reviewer. This log was written **before**
account B opened `docs/infinity/manuscript/ORIGINALITY_AUDIT_SUMMARY.md`,
`docs/infinity/PRIOR_ART_MATRIX.md`, `CITATION_CHECK.md` or `CITATION_CLAIMS_AUDIT.md`. The only
project text read before the searches was the manuscript's abstract and §1 (lines 1–157 of
`docs/infinity/manuscript/manuscript.md` at FROZEN_START `ca9d24a1`), to list the novelty
claims. The commit that adds this file is the evidence of the order.

- **Date of all searches:** 2026-12-06, between 14:36 and 14:41 UTC (`date -u` before and after).
- **Tools:** a web search engine (the session's WebSearch tool, modes "standard" and
  "extended"); Crossref REST API (`api.crossref.org/works`); arXiv export API; local
  `pdftotext` on two PDFs downloaded during the session.
- **Limits.** One AI session, about 40 queries, English only, one search engine. Search results
  are summaries by the search tool; where a claim below matters, the source itself or its
  official metadata was opened (column "Opened"). A search that finds nothing is not proof that
  nothing exists.

## Novelty claims extracted (abstract and §1)

| ID | Claim (paraphrase, with location) |
|---|---|
| NC1 | Exact decision of robustness of a Sigma rule against a formal model of a published generator (ArgFuscator), over all matched command lines; "to our knowledge, deciding it exactly over command lines, for a published generator's model and with checkable certificates, is [new]" (§1 contribution 1; abstract) |
| NC2 | Least repair ρ(L) = L ∪ τ(L) exists, is regular, and is what certificates check (§1 contribution 2, first bullet; labelled "elementary") |
| NC3 | Per-rule decidable criterion for the iterated attacker (Proposition 4); labelled "not claimed as new" (§1 contribution 2) |
| NC4 | Theorem W: no least and no minimal robust repair in the wildcard fragment W⁺, one modifier, case-insensitive, mechanised in Coq (abstract; §1 contribution 2) |
| NC5 | Proof-carrying certificates for chains of symbolic transducers over character classes with *exact image* certificates (functional bisimulation with certified dead set) that make least repair checkable; checker extracted from Coq; differs from Kan and Lin (CPP 2026) (abstract; §1 contribution 3) |
| NC6 | A model of ArgFuscator's generator (71 profiles, 68 executables, ten modifiers) as a chain τ⁺ of SFTs over-approximating its support (§1 Approach) |
| NC7 | "None of these [ArgFuscator, SPECTRA, AMIDES, `windash`] gives a defender a *guarantee* about a rule, or the *best* fix" (§1 ¶3) |
| NC8 | Robustness against an inserting attacker is upward-closedness, PSPACE-complete (KNS 2016 Prop. 7.1); restated in §5.4 (§1 "Borrowed") — a citation claim, checked here because it bounds what is new |

## Queries

"Opened" = the source text or its official metadata (publisher/Crossref/arXiv API/conference
page) was retrieved in this session. "Search only" = known from search-result text only.

| # | Query (verbatim) | Mode | Relevant sources found | Opened | Finding |
|---|---|---|---|---|---|
| Q1 | robustness of Sigma detection rules command-line obfuscation formal verification | extended | SPECTRA PDF (dartlab.org); lolcads blog on evading Sigma; SigmaHQ issue #1010 (DOSfuscation) | SPECTRA: yes (PDF, pdftotext) | All work found is empirical; no formal robustness verification of Sigma rules found |
| Q2 | ArgFuscator command-line obfuscation Beukema | standard | Nullcon Goa 2025 slides "Will It Run" (Beukema); github.com/wietze/windows-command-line-obfuscation | search only | ArgFuscator: generator + per-executable models, 68 executables, sampled on Windows 11 23H2; no formal model or guarantee mentioned |
| Q3 | "Catch Me If You Can" SPECTRA detection rules evasion IEEE S&P 2026 | standard | VT showcase page; Crossref DOI 10.1109/SP63933.2026.00159 | yes (Crossref; PDF text) | Shoaib, Muthusamy, Alkhatib, Hassan, IEEE S&P 2026, pp. 3528–3547. Generator of procedure-level evasions; §7: "Designing and evaluating such defenses is beyond our scope". Cites ArgFuscator [2] and Invoke-ArgFuscator [16] as string-level related work. No formal model, no guarantee, no repair |
| Q4 | "You Cannot Escape Me" AMIDES misuse detection Sigma rules evasion USENIX Security 2024 | standard | USENIX page; arXiv 2311.10197; github fkie-cad/amides | yes (arXiv API metadata; USENIX page via search) | Uetz, Herzog, Hackländer, Schwarz, Henze, USENIX Sec 2024, pp. 5179–5196. 129/292 rules evadable (empirical); ML-based evasion detector; no guarantee |
| Q5 | detection rule evasion formal guarantee symbolic transducer obfuscation signature robustness certificate | extended | arXiv 2604.20495 (certified malware detection via randomized smoothing); Dalla Preda 2007 | search only | Certified robustness exists for ML detectors (probabilistic, feature space); nothing for signature rules vs transducer attackers |
| Q6 | Sigma rules SMT solver verification rule equivalence detection engineering formal methods arXiv | extended | none specific to Sigma | – | No Sigma-specific formal work found other than the project's own repository |
| Q7 | "symbolic finite transducers" Veanes Hooimeijer Livshits Molnar Bjørner POPL 2012 | standard | MSR page; Crossref | yes (Crossref 10.1145/2103656.2103674) | Exists, POPL 2012 pp. 137–150 |
| Q8 | Kan Lin CPP 2026 verified symbolic transducer Isabelle string analysis | standard | arXiv 2504.07203; CPP 2026 program; Crossref | yes (Crossref 10.1145/3779031.3779094; arXiv API) | Kan and Lin, CPP 2026 pp. 279–293: SFTs formalised in Isabelle/HOL, applied to sanitizer analysis and CertiStr. A verified *implementation*, not a certificate format |
| Q9 | regular model checking inductive invariant transducer closure τ(L) ⊆ L acceleration | standard | Neider & Jansen NFM 2013; Esparza, Raskin, Welzel-Mohr arXiv 2205.03060; Bouajjani et al. CAV 2000 | yes (Crossref for NFM 2013 and CAV 2000; arXiv API) | "L inductive iff R(L) ⊆ L" is standard RMC terminology (Neider & Jansen 2013, LNCS pp. 16–31). Supports the manuscript's own statement that Proposition 4 is not new |
| Q10 | least repair language under transducer "L ∪ τ(L)" robust pattern repair minimal regular expression evasion | extended | Li et al. ReDoS repair (USENIX Sec 2022); Benedikt & Puppis "Regular repair of specifications"; Freydenberger & Kötzing ICDT 2013 | search only | No source states least repair as L ∪ τ(L) for an evasion attacker. Neighbouring "repair" notions are different (edit-distance repair, ReDoS repair) |
| Q11 | Rubin Jha Miller automatic generation and analysis of NIDS attacks mutation robustness signatures | standard | ACSAC 2004 paper; tech report "Formalizing Attack Mutation for NIDS Testing" | yes (Crossref 10.1109/CSAC.2004.9) | AGENT: sound and exhaustive generation of attack instances from transformation rules — prior formal treatment of signature robustness against mutations (network IDS) |
| Q12 | Invoke-DOSfuscation Bohannon cmd.exe obfuscation detection Invoke-Obfuscation | standard | HITB 2018 slides; Mandiant blog; Black Hat 2017 Revoke-Obfuscation | search only | Generators and heuristic/ML detectors; no guarantees |
| Q13 | detection rule hardening against command-line obfuscation automatic repair Sigma rule widening | extended | SigmaHQ rules (escape-char, unicode) | search only | Hand-written widenings only; no automatic repair found |
| Q14 | "The Exclusion Ratchet" detection rule repositories arXiv 2026 | standard | arXiv 2608.31062; arXiv 2605.05383 | search only | Empirical studies of SigmaHQ history; not about obfuscation robustness |
| Q15 | "Set an Exploit to Catch an Exploit" threat hunting rules arXiv | standard | arXiv 2610.37872 (Encore) | search only | Rule generation from PoCs; no robustness guarantee |
| Q16 | Karandikar Niewerth Schnoebelen "On the state complexity of closures and interiors …" upward closed PSPACE | standard | arXiv 1406.0690; Crossref 10.1016/j.tcs.2015.09.028 | yes (PDF v4 via pdftotext; Crossref) | TCS 610:91–107 (2016). **Prop. 7.1: "Deciding whether L(A) is upward-closed or downward-closed is PSPACE-complete when A is an NFA, even in the 2-letter alphabet case." Prop. 7.2: NL-complete when A is a DFA.** The PSPACE bound depends on the input being an NFA |
| Q17 | OSTRICH string constraints transducers straight-line decision procedure … POPL 2019 | standard | Crossref 10.1145/3290362 | yes (Crossref) | Chen, Hague, Lin, Rümmer, Wu, PACMPL 3 (POPL 2019). Decides straight-line string constraints with functional transducers and regular membership: the general class into which a robustness query "x ∈ L, y = f(x), y ∉ L" falls when the attacker is functional. ArgFuscator's τ is a relation, not a function |
| Q18 | Yu Alkhalaf Bultan "Patching vulnerabilities with sanitization synthesis" automata repair | standard | ICSE 2011; ISSTA 2014 (Alkhalaf, Aydin, Bultan) | yes (Crossref 10.1145/1985793.1985828 pp. 251–260; 10.1145/2610384.2610401 pp. 225–236) | Prior automata-based **repair synthesis** for string filters (validation/sanitisation patches). Different objective (restricting inputs), but the same technique family as least repair |
| Q19 | Hamsa signature generation polymorphic worms provable attack resilience | standard | IEEE S&P 2006 | yes (Crossref 10.1109/SP.2006.18) | Li, Sanghi, Chen, Kao, Chavez: signatures "with provable attack resilience" — a prior *guarantee about signatures* under an adversary model (different model: noise injection in training pool) |
| Q20 | formal semantics of Sigma detection rules satisfiability Coq certificate | extended | the project's own GitHub repository; CoqQFBV etc. | – | No third-party formal Sigma semantics found |
| Q21 | no best approximation regular language subclass closed under intersection Moore family Cousot 1992 abstract interpretation frameworks | standard | Cousot & Cousot JLC 1992 | yes (Crossref 10.1093/logcom/2.4.511, pp. 511–547) | Exists. Search text: framework stated via Galois connections "or equivalently closure operators, Moore families"; existence of best abstractions ⇔ Moore family (stated in a later Cousot lecture, not confirmed in the 1992 text) |
| Q22 | Pin Weil polynomial closure and unambiguous product; Place Zeitoun polynomial closure separation dot-depth one | standard | Pin & Weil (ICALP 95; Theory Comput. Syst. 1997); Place & Zeitoun TheoretiCS | yes (Crossref 10.1007/BF02679467, ToCS 30:383–422, 1997) | Exists. Did not locate the specific dot-depth statement Theorem W(b) relies on — that is WS-B1's check |
| Q23 | Boyer Genet Jensen "Certifying a tree automata completion checker" IJCAR 2008 | standard | Crossref | yes (10.1007/978-3-540-71070-7_43, LNCS pp. 523–538) | Exists: Coq-specified checker extracted for tree-automata completion certificates; inclusion check for certificates. Closest prior for the architecture (credited by the manuscript) |
| Q24 | certificate checking language inclusion automata Coq extracted checker bisimulation up to congruence certified | standard | Bonchi & Pous POPL 2013 (Coq formalisation); Rot, Bonsangue, Rutten (inclusion) | yes (Crossref 10.1145/2429069.2429124) | Bisimulation-up-to certificates for NFA equivalence/inclusion formalised in Coq — prior art for *certificate-style* inclusion proofs |
| Q25 | minimal upper approximation regular language piecewise testable does not exist best approximation class of languages | extended | k-PT literature; separability by PT | search only | No statement found that matches Theorem W; nothing found that anticipates it |
| Q26 | Cousot Cousot 1992 "Abstract interpretation frameworks" … Moore family best approximation | standard | see Q21 | yes | – |
| Q27 | wildcard pattern matching glob languages closure under insertion of characters transducer image expressiveness | standard | none relevant | – | Nothing found |
| Q28 | verified obfuscation-robust signature matching command line normalization canonicalization deobfuscation detection Windows argument parsing | standard | Elastic Unicode rule; Flerken; Mandiant ML blog | search only | Normalisation and ML only; no guarantees |
| Q29 | ArgFuscator evaluation Sigma rules evasion rate paper 2025 2026 arXiv | extended | none naming ArgFuscator | – | No academic evaluation of Sigma rules against ArgFuscator found other than SPECTRA's mention |
| Q30 | Braibant Pous deciding Kleene algebras in Coq regular expression equivalence certified decision procedure | standard | LMCS 2012 | yes (Crossref 10.2168/LMCS-8(1:16)2012) | Verified (reflexive) decision procedure for regex (in)equivalence in Coq: an alternative to certificate checking for regular inclusion |
| Q31 | BEK … "Fast and precise sanitizer analysis with BEK" USENIX Security 2011 | standard | USENIX page; authors' PDF | search only (USENIX page title/authors in search text; Crossref query failed to match) | Hooimeijer, Livshits, Molnar, Saxena, Veanes. Compiles sanitizers to SFTs; checks whether attack strings can pass a transformation |
| Q32 | Dalla Preda Christodorescu Jha Debray "A semantics-based approach to malware detection" POPL 2007 | standard | ACM; authors' PDFs | yes (Crossref 10.1145/1190215.1190270, pp. 377–388) | Formal soundness/**completeness of detectors w.r.t. obfuscations** — the robustness notion in an abstract-interpretation setting (credited by manuscript as source of the notion) |
| Q33 | SPECTRA … defense rule hardening recommendations | standard | as Q3 | yes | As Q3 |
| Q34 | Bouajjani Jonsson Nilsson Touili "Regular model checking" CAV 2000 transducer | standard | Crossref | yes (10.1007/10722167_31, pp. 403–418) | Exists |
| Q35 | certified robustness verdict proof-carrying certificate intrusion detection signature regular expression transducer image exact certificate checker | extended | PCC from certified abstract interpretation (Besson et al.); NN certifiers | search only | No certificate format for transducer images found |
| Q36 | provably evasion-resistant detection rules synthesis SIEM 2025 2026 robustness guarantee obfuscation generator | extended | arXiv 2606.05252 (deterministic detection-as-code synthesis); IEEE Xplore SPECTRA entry | search only | No provable robustness for SIEM rules found |
| Q37 | CertiStr certified string solver Kan Lin Rümmer Schrader CPP 2022 | standard | Crossref | yes (10.1145/3497775.3503691, pp. 210–224) | Verified string solver (Isabelle → OCaml) |
| Q38 | De Wulf Doyen Henzinger Raskin antichains universality finite automata CAV 2006 | standard | Crossref | yes (10.1007/11817963_5, pp. 17–30) | Exists; also covers inclusion |
| Q39 | Elgot Mezei 1965 "On relations defined by generalized finite automata" IBM Journal | standard | Crossref | yes (10.1147/rd.91.0047, pp. 47–68) | Exists |

Crossref title queries that hit the rate limit (HTTP 429) were re-run after a pause; the
"Semantics-aware malware detection" (Christodorescu et al. 2005) query was not re-run and that
paper is **not** verified here.

## Blind-phase reading

1. No source found decides robustness of Sigma (or any SIEM) rules against a formal model of a
   command-line obfuscator, gives certificates, or synthesises least repairs. Every
   Sigma-robustness work found (AMIDES, SPECTRA, practitioner blogs, SigmaHQ rules) is empirical.
2. The *ingredients* are classical and should be credited where they are used: robustness of
   detectors against obfuscation (Dalla Preda et al. 2007; Rubin, Jha, Miller 2004); SFTs and
   sanitizer analysis (Veanes et al. 2012; BEK 2011); decidability of the underlying query
   (rational images are regular; string-constraint solvers with transducers, e.g. OSTRICH 2019);
   inductive invariants in RMC (Neider and Jansen 2013); extracted certificate checkers (Boyer,
   Genet, Jensen 2008); certificate-style inclusion proofs in Coq (Bonchi and Pous 2013);
   verified regex decision procedures (Braibant and Pous 2012); verified SFTs (Kan and Lin 2026).
3. Two neighbouring lines that a reviewer may raise and that the abstract/§1 do not mention:
   automata-based **repair synthesis** for string filters (Yu, Alkhalaf, Bultan ICSE 2011;
   Alkhalaf, Aydin, Bultan ISSTA 2014), and **provable guarantees for signatures** under an
   adversary (Hamsa, S&P 2006). Whether §9 cites them is checked in the comparison phase.
4. KNS 2016 Prop. 7.1 is PSPACE-completeness **for NFAs**; for DFAs the same problem is
   NL-complete (Prop. 7.2). Any restatement must keep the input representation.

## Addendum 2026-12-06 17:10 UTC: KNS Props. 7.1 and 7.2, quoted with pages (for the coordinator, INBOX 15:02)

- **Source.** arXiv:1406.0690v4 [cs.FL], dated 1 Dec 2015. Re-downloaded from arxiv.org/pdf/1406.0690v4 in this session; PDF SHA-256 `5fffa614…0b95ab`, 28 pages. Text extracted with `pdftotext`. The journal version (TCS 610:91–107, 2016) has different page numbers, which I have not opened.
- **Prop. 7.1, page 21 of the arXiv PDF.** "Deciding whether L(A) is upward-closed or downward-closed is PSPACE-complete when A is an NFA, even in the 2-letter alphabet case."
- **Prop. 7.2, page 22 of the arXiv PDF.** "Deciding whether L(A) is upward-closed or downward-closed is NL-complete when A is a DFA, even in the 2-letter alphabet case."
- **Citation.** When citing, give the arXiv page numbers with the arXiv version, or check the TCS pages before giving them with the journal version.

Correction (2026-12-06 17:14 UTC): the addendum above is headed "17:10 UTC". It was written and committed
at 17:07 UTC (commit 4271ba4).
