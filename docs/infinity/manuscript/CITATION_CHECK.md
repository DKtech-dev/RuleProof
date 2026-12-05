# Citation check for manuscript.md (2026-12-05)

Every citation the manuscript marks [VERIFY] was looked up in public bibliographic records
(publisher pages, DBLP, DOI resolvers, arXiv, author pages) by web search on 2026-12-05. The search
was AI-assisted (see AI_ASSISTANCE_DISCLOSURE.md). **This is a bibliographic check only.** It
confirms that a work exists with the stated authors, venue and year. It does **not** confirm that
the work says what the manuscript attributes to it: only abstracts and records were read, not full
texts. The [VERIFY] markers therefore stay in the manuscript for the author's own check against the
papers.

Status key:
- **OK**: authors, venue and year as cited.
- **OK, detail**: confirmed, with a detail to fix or settle in the bibliography.
- **CHECK**: not fully confirmed, or the claim needs a more specific reference.

## Introduction, threat model, tools

| Manuscript citation (line) | Status | Record found |
|---|---|---|
| Sigma specification and SigmaHQ rules (46) | OK | github.com/SigmaHQ/sigma-specification (specification public domain); github.com/SigmaHQ/sigma (rules under DRL 1.1). Cite a commit or version. |
| ATT&CK T1027.010 Command Obfuscation (51) | OK | attack.mitre.org/techniques/T1027/010. Cite the ATT&CK version and access date. |
| ArgFuscator (Beukema; blog and tool, 2025; Nullcon 2025) (55, 920) | OK, detail | Open-source tool by Wietze Beukema (argfuscator.net; github.com/wietze/Invoke-ArgFuscator). Talk slides "Will It Run", Nullcon Goa 2025 (goa2025.nullcon.net/doc/goa-2025/Beukema-WJB-Will-It-Run.pdf). The date of the launch blog post was not checked. |
| SPECTRA, "Catch Me If You Can", Shoaib et al., IEEE S&P 2026 (58, 916) | OK | Shoaib, Muthusamy, Alkhatib, Hassan. "Catch Me If You Can: Detector-Resistant Evasion via Semantics-Preserving Command Re-Realization", IEEE S&P 2026. The abstract reports 72.9% vs 37.6% rule coverage (vs AMIDES). |
| AMIDES, "You Cannot Escape Me", Uetz et al., USENIX Security 2024 (59, 914) | OK | Uetz, Herzog, Hackländer-Jansen, Schwarz, Henze. USENIX Security 2024, pp. 5179–5196; arXiv:2311.10197. |
| Invoke-DOSfuscation and Revoke-Obfuscation (Bohannon, Black Hat 2017/2018) (922) | OK, detail | Invoke-DOSfuscation: Bohannon, Black Hat Asia 2018 (2018-03-23). Revoke-Obfuscation: Bohannon **and Lee Holmes**, Black Hat USA 2017. Name both authors. |
| Ordeal (PrincipleBreach, GitHub 2026) (923) | OK | github.com/PrincipleBreach/ordeal (MIT; created 2026-08-16, last push 2026-08-24, per the GitHub API). "Adversarial test harness for Sigma detection rules." Software, not peer-reviewed. Cite a commit. |
| Prelipcean and Dima (EPTCS 427, FROM 2025) (926) | OK, detail | "Bridging Threat Models and Detections: Formal Verification via CADP", EPTCS 427, 2025, pp. 59–78 (arXiv:2509.13035 journal_ref). Add the title and pages. |

## Formal background and related work

| Manuscript citation (line) | Status | Record found |
|---|---|---|
| Boyer, Genet, Jensen, IJCAR 2008 (109, 963) | OK | "Certifying a Tree Automata Completion Checker", IJCAR 2008, LNCS 5195; HAL inria-00258275. |
| Veanes et al., POPL 2012 (118, 938) | OK, detail | "Symbolic Finite State Transducers: Algorithms and Applications", POPL 2012, DOI 10.1145/2103656.2103674. Author order differs between records; take it from the ACM record. |
| BEK, Hooimeijer et al., USENIX Security 2011 (120, 938) | OK | Hooimeijer, Livshits, Molnar, Saxena, Veanes. "Fast and Precise Sanitizer Analysis with BEK", USENIX Security 2011. |
| Elgot and Mezei, 1965 (120, 973) | OK | "On Relations Defined by Generalized Finite Automata", IBM J. Res. Dev. 9(1):47–68, 1965, DOI 10.1147/rd.91.0047. |
| De Wulf et al., CAV 2006 (121, 942) | OK | De Wulf, Doyen, Henzinger, Raskin. "Antichains: A New Algorithm for Checking Universality of Finite Automata", CAV 2006, LNCS 4144, pp. 17–30, DOI 10.1007/11817963_5. |
| Abdulla et al., TACAS 2010 (943) | OK | Abdulla, Chen, Holík, Mayr, Vojnar. "When Simulation Meets Antichains", TACAS 2010, LNCS 6015, pp. 158–174, DOI 10.1007/978-3-642-12002-2_14. |
| Rubin, Jha, Miller, ACSAC 2004; IEEE S&P 2005 (929) | OK | "Automatic Generation and Analysis of NIDS Attacks", ACSAC 2004, pp. 28–38, DOI 10.1109/CSAC.2004.9. "Language-Based Generation and Evaluation of NIDS Signatures", IEEE S&P 2005, pp. 3–17, DOI 10.1109/SP.2005.10. |
| Dalla Preda, Christodorescu, Jha, Debray, POPL 2007 (933) | OK, detail | "A Semantics-Based Approach to Malware Detection", POPL 2007, DOI 10.1145/1190216.1190270. Start page is 377 or 376 depending on the record. |
| Argyros et al., "Back in Black", IEEE S&P 2016 (940) | OK | Argyros, Stais, Kiayias, Keromytis. "Back in Black: Towards Formal, Black Box Analysis of Sanitizers and Filters", IEEE S&P 2016, pp. 91–109, DOI 10.1109/SP.2016.14. |
| Argyros et al., SFADiff, CCS 2016 (940) | OK | Argyros, Stais, Jana, Keromytis, Kiayias. CCS 2016, pp. 1690–1701, DOI 10.1145/2976749.2978383. |
| OSTRICH, Chen et al., POPL 2019 (942) | OK | Chen, Hague, Lin, Rümmer, Wu. "Decision Procedures for Path Feasibility of String-Manipulating Programs with Complex Operations", PACMPL 3(POPL), 2019, DOI 10.1145/3290362. Article number: take it from the ACM record. |
| Yu, Alkhalaf, Bultan, ICSE 2011 (945) | OK, detail | "Patching Vulnerabilities with Sanitization Synthesis", ICSE 2011. Pages conflict between records (251–260 vs 131–134). |
| Alkhalaf, Aydin, Bultan, ISSTA 2014 (946) | OK | "Semantic Differential Repair for Input Validation and Sanitization", ISSTA 2014, pp. 225–236. |
| RFixer, Pan et al., OOPSLA 2019 (948) | OK | Pan, Hu, Xu, D'Antoni. "Automatic Repair of Regular Expressions", PACMPL 3(OOPSLA), 2019, DOI 10.1145/3360565. |
| A3T, Zhang, Albarghouthi, D'Antoni, ICML 2020 (949) | OK | "Robustness to Programmable String Transformations via Augmented Abstract Training", PMLR 119:11023–11032. |
| Pierazzi et al., IEEE S&P 2020 (949) | OK, detail | Pierazzi, Pendlebury, Cortellazzi, Cavallaro. "Intriguing Properties of Adversarial ML Attacks in the Problem Space", IEEE S&P 2020, pp. 1332–1349, DOI 10.1109/SP40000.2020.00073. The extended arXiv/TOPS version has more authors; cite the conference author list. |
| Bouajjani, Jonsson, Nilsson, Touili, CAV 2000 (480, 953) | OK | "Regular Model Checking", CAV 2000, LNCS 1855, pp. 403–418, DOI 10.1007/10722167_31. |
| Kesten et al., TCS 2001 (954) | OK, detail | Kesten, Maler, Marcus, Pnueli, Shahar. "Symbolic Model Checking with Rich Assertional Languages", TCS 256(1–2):93–112, 2001, DOI 10.1016/S0304-3975(00)00103-1. |
| Survey by Abdulla et al. (954) | OK, detail | Abdulla, Jonsson, Nilsson, Saksena. "A Survey of Regular Model Checking", CONCUR 2004, LNCS 3170, pp. 35–48, DOI 10.1007/978-3-540-28644-8_3. Give the full reference in the manuscript. |
| Bouajjani, Habermehl, Vojnar, CAV 2004 (955) | OK | "Abstract Regular Model Checking", CAV 2004, LNCS 3114, pp. 372–386, DOI 10.1007/978-3-540-27813-9_29. |
| Neider and Jansen, NFM 2013 (958) | OK | "Regular Model Checking Using Solver Technologies and Automata Learning", NFM 2013, LNCS 7871, pp. 16–31, DOI 10.1007/978-3-642-38088-4_2. |
| Chen, Hong, Lin, Rümmer, FMCAD 2017 (958) | OK | "Learning to Prove Safety over Parameterised Concurrent Systems", FMCAD 2017, pp. 76–83, DOI 10.23919/FMCAD.2017.8102244. |
| Boichut et al., ICFEM 2012 (963) | OK | Boichut, Boyer, Genet, Legay. "Equational Abstraction Refinement for Certified Tree Regular Model Checking", ICFEM 2012, DOI 10.1007/978-3-642-34281-3_22. |
| Necula, POPL 1997 (623, 966) | OK | "Proof-Carrying Code", POPL 1997, pp. 106–119, DOI 10.1145/263699.263712. |
| McConnell et al., Computer Science Review 2011 (967) | OK | McConnell, Mehlhorn, Näher, Schweitzer. "Certifying Algorithms", Comput. Sci. Rev. 5(2):119–161, 2011, DOI 10.1016/j.cosrev.2010.09.009. |
| HKC, Bonchi and Pous, POPL 2013 (968) | OK | "Checking NFA Equivalence with Bisimulations up to Congruence", POPL 2013, pp. 457–468. The abstract says most results are formalised in Coq; the manuscript's "Coq-formalised coinductive certificates" should be checked against the paper. |
| Braibant and Pous, LMCS 2012 (969) | OK | "Deciding Kleene Algebras in Coq", LMCS 8(1:16), 2012. |
| Nipkow and Traytel, ITP 2014 (970) | OK | "Unified Decision Procedures for Regular Expression Equivalence", ITP 2014, LNCS 8558, pp. 450–466. Isabelle/HOL, not Coq. The manuscript says only "verify", which is accurate. |
| Griffiths, 1968 (974) | OK | "The Unsolvability of the Equivalence Problem for Λ-Free Nondeterministic Generalized Machines", J. ACM 15(3):409–413, 1968, DOI 10.1145/321466.321473. |
| Weber, 1993 (975) | OK | "Decomposing Finite-Valued Transducers and Deciding Their Equivalence", SIAM J. Comput. 22(1):175–202, 1993, DOI 10.1137/0222014. |
| Haines, 1969 (482, 975) | OK | "On Free Monoids Partially Ordered by Embedding", J. Combin. Theory 6:94–98, 1969, DOI 10.1016/S0021-9800(69)80111-0. |
| Meyer and Stockmeyer, 1972 (601, 976) | OK, detail | "The Equivalence Problem for Regular Expressions with Squaring Requires Exponential Space", 13th SWAT (later called FOCS), 1972, pp. 125–129, DOI 10.1109/SWAT.1972.29. Its headline result is EXPSPACE for expressions with squaring. The PSPACE-completeness of universality for plain expressions is usually cited to this paper too, but that was not seen in the records read here: confirm in the full text, or also cite a textbook (Aho, Hopcroft, Ullman 1974). |
| Ehrenfeucht and Zeiger, 1976 (612, 977) | OK | "Complexity Measures for Regular Expressions", JCSS 12:134–146, 1976 (conference version STOC 1974). |
| Gruber and Holzer, 2008 (612, 977) | OK | "Finite Automata, Digraph Connectivity, and Regular Expression Size", ICALP 2008, LNCS 5126, pp. 39–50, DOI 10.1007/978-3-540-70583-3_4. |

## Language-theory claims needing a more specific reference

| Manuscript citation (line) | Status | Record found |
|---|---|---|
| Pin–Weil: equational characterisation of polynomial closure (104, 574, 979) | CHECK | Pin and Weil, "Polynomial Closure and Unambiguous Product": ICALP 1995 version (DOI 10.1007/3-540-60084-1_87) and journal version (DOI 10.1007/BF02679467; Theory Comput. Syst., 1997 — volume and pages not confirmed here). The abstract confirms an algebraic (Mal'cev product) characterisation of polynomial closure. That this specialises to an equational characterisation of level 1/2 needs the author's check. |
| Place–Zeitoun: separation and covering decidable for level 1/2 (105, 575, 981) | CHECK | Not tied to one paper yet. Records found: Place, van Rooijen, Zeitoun, separation by piecewise testable languages (arXiv:1304.6734); Place and Zeitoun, "Separating Regular Languages with First-Order Logic", LMCS 2016; Place and Zeitoun, "Going Higher in First-Order Quantifier Alternation Hierarchies on Words", J. ACM 66(2), Article 12, 2019, DOI 10.1145/3303991. The record of the last one did not show which levels it covers. The author must pick the paper that proves level-1/2 (Σ1) separation and covering, and cite it explicitly. |

## Summary

| | Count |
|---|---|
| Works checked (rows; together they cover every [VERIFY] marker) | 44 |
| OK | 32 |
| OK, with a bibliographic detail to fix | 10 |
| CHECK (Pin–Weil; Place–Zeitoun) | 2 |
| Not found | 0 |

- **Content.** No citation was found to be fabricated. The two CHECK items concern a specific
  reference for a known theory, not the existence of the authors' work.
- **Coverage.** Several entries in the manuscript cover more than one work (for example, Argyros
  et al. 2016 is two papers). Each work was checked.
- **Format.** The manuscript cites in running text and has no reference list. A reference list
  must be built from this table before submission.
