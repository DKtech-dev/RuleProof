# WS-B2 comparison with the internal originality audit (account B)

Account B is an AI session, not an independent human reviewer. Read after the blind phase was
committed (public commit `35d707b`, 2026-12-06T14:42:12Z). Documents compared, at FROZEN_START:
`docs/infinity/manuscript/ORIGINALITY_AUDIT_SUMMARY.md`, `docs/infinity/PRIOR_ART_MATRIX.md`,
`docs/infinity/manuscript/CITATION_CHECK.md`, `docs/infinity/manuscript/CITATION_CLAIMS_AUDIT.md`,
and the manuscript's §5.4 and §9 (for which citations are present).

## Agreements

| Topic | Internal audit | Account B (blind) | Agreement |
|---|---|---|---|
| Exact robustness decision | technique known (BEK, Dalla Preda, Rubin–Jha–Miller); application new | same; decidability classical; application new | yes |
| Exact image certificates (P5) | plausibly new, narrow; architecture is Boyer–Genet–Jensen | supported; no prior format found | yes |
| Least repair L ∪ τ(L) | known in spirit, elementary | elementary, not a novelty claim | yes |
| Proposition 4 / τ* | RMC inductive-invariant check | same (Neider–Jansen; Bouajjani et al.) | yes |
| Theorem W | known in spirit: instance of dot-depth 1/2 and Moore-family theory | supported (modest), no prior statement found | yes |
| Empirical evadability | known from AMIDES | known from AMIDES and SPECTRA | yes |
| Automata-based repair (Yu et al.; Alkhalaf et al.) | medium threat for C2; cited in §9 | found blind as a neighbouring line | yes (cited at manuscript lines 1007–1009) |
| Coq-formalised NFA certificates (Bonchi–Pous), verified regex decision (Braibant–Pous) | medium for C4; cited | found blind; recommended | yes (cited, lines 1030–1031) |

## Disagreements and additions

| # | Item | Internal audit | Account B | Evidence | Proposed action |
|---|---|---|---|---|---|
| D1 | KNS 2016 Prop. 7.1 scope | cited as "upward-closedness PSPACE-complete" | Prop. 7.1 is for **NFA** input (2-letter alphabet); Prop. 7.2: **NL-complete for DFA** input | KNS v4 text, §7.1, read via pdftotext (SEARCH_LOG Q16) | Manuscript §5.4 Theorem 3 (line 623) should say "for rules given as NFAs or regular expressions". Theorem 2 already names NFA/regex input, so this is a wording fix, not a gap (CH-B-1, minor) |
| D2 | Hamsa (Li et al., S&P 2006) | not in the matrix | prior "provable" guarantee about signatures under an adversary model (different adversary: pool poisoning/noise) | Crossref 10.1109/SP.2006.18 | Add one sentence in §9 next to Rubin et al. so that "None of these gives a defender a guarantee" is not read as "no guarantee for signatures exists" (minor) |
| D3 | Pin–Weil citation | matrix: UNVERIFIED; CITATION_CHECK: CHECK | **exists**: Theory Comput. Syst. 30:383–422 (1997), Crossref 10.1007/BF02679467; ICALP 95 version found by search | Crossref | Existence confirmed. *Content* (that W⁺ is the level-1/2 polynomial closure and Theorem W(b) follows) is not verified by B from the source text; WS-B1 handles whether W(b) needs it |
| D4 | Yu–Alkhalaf–Bultan pages | CITATION_CHECK: "pages conflict"; manuscript ref 46 "[CHECK: pages]" | Crossref gives pp. 251–260 | Crossref 10.1145/1985793.1985828 | Resolve the [CHECK] to 251–260 (CITATION_CLAIMS_AUDIT line 88 already says so) |
| D5 | "Ordeal (PrincipleBreach)" | in the matrix as GitHub 2026, mutation testing | Not found by B's web search, but the README at the URL in manuscript ref 37 exists (`raw.githubusercontent.com/PrincipleBreach/ordeal/main/README.md`, HTTP 200, fetched 2026-12-06): "attacks the rule with known evasions and reports what slips past", prints an advisory `fix` per breach; mutation catalogue drawn from "ArgFuscator, Invoke-DOSfuscation". `github.com` itself returned HTTP 403 to this session | curl | Agree with the matrix ("testing; fixes not checked"). It is the closest practitioner analogue of "repair suggestions"; the manuscript's §9 sentence (line 971) is adequate once the commit is pinned |
| D6 | Practitioner hardening tools | Ordeal only | Found "DOC-foundry" (GitHub README, mjha-arya/DOC-foundry): LLM-driven Sigma rule hardening with a "proof bundle" that is in fact an empirical mutation battery (binary rename, casing, whitespace, caret/quote obfuscation). Also an SSRN paper "Static Quality Assessment of Sigma Detection Rules" (search only) | README fetched with curl; SSRN search only | Not a novelty threat (no formal guarantee), but a reviewer may confuse "proof" wording; consider a phrase distinguishing exact certificates from mutation "proof bundles" |
| D7 | Prelipcean & Dima (FROM 2025, EPTCS 427) | matrix entry; cited in §9 (line 974) | **exists** (arXiv 2509.13035; EPTCS 427 pp. 59–78 per a citing paper; slides; search only). Their own claim to be "the first to offer this level of formal assurance" for detection rules vs attack trees | search | Agree with "low–medium" and with the §9 sentence. Any "first" wording in our abstract must not collide with theirs: ours is about string obfuscation of command lines |
| D8 | SPECTRA's use of ArgFuscator | "no formal model, decision or repair" | agree; additionally SPECTRA cites ArgFuscator and Invoke-ArgFuscator as *string-level* obfuscators that de-obfuscators reverse, and §7 leaves defences out of scope | SPECTRA PDF text lines ~1139, 1727, 1766–1773 | None beyond current wording |

## Summary

The internal audit and account B's blind search agree on every main verdict: the application,
the exact-image certificates and the mechanised Theorem W are supported as qualified novelty;
the theory items are correctly presented as known or elementary. B adds one citation-precision
fix (D1), one related-work addition (D2), one resolved [CHECK] (D4) and confirms the existence
of three entries the internal documents left as VERIFY/UNVERIFIED (D3, D5, D7). No novelty claim
is refuted by B's search. B's search was limited (one session, about 40 queries); absence of
prior work is not proved.
