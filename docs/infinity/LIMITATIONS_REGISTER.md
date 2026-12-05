# Limitations register (RULEPROOF INFINITY)

Each entry states the limitation, its effect on claims, and what would remove it. OMEGA's
limitations (`docs/robustness-hardening.md` §6) still apply; they are listed here as
L01–L10. Entries from L11 on are INFINITY-specific.

| ID | Limitation | Effect on claims | What would remove it |
|---|---|---|---|
| L01 | The adversary is ArgFuscator's ten modifiers on its 71 Windows profiles. Tool substitution (SPECTRA), environment-variable, shell-level and Linux/macOS obfuscation are out of scope | ROBUST means robust *against this generator model only*. It says nothing about procedure-level re-realisation | A formal model of SPECTRA-style substitutions; per-tool semantic equivalence |
| L02 | τ_p ⊆ τ⁺_p is a modelling claim (transliteration from source), validated by differential tests and independent replay. The generator was never executed | A model bug could make a ROBUST verdict wrong. Counterexamples are replayed; ROBUST verdicts are not | A formal semantics of ArgFuscator, or authorised execution of the generator for differential testing (blocked by the environment's safety policy; not attempted) |
| L03 | Sed's index-shift defect is excluded by definition; LeaveOutProtocol is refused; JavaScript case tables are taken from V8 | As stated | — |
| L04 | IpToHex is over-approximated; spurious counterexamples end in UNDETERMINED | Coverage loss, not unsoundness | An exact arithmetic transducer |
| L05 | Execution equivalence of obfuscated commands is ArgFuscator's claim, not re-verified | An "evasion" might not execute identically | Execution in an isolated sandbox (not authorised here) |
| L06 | Hardening does not widen exclusions | P3 fails with a counterexample instead of a repair | Exclusion narrowing with precision analysis |
| L07 | The regex dialect emitted is Python `re`; backend translation (PCRE, Lucene, KQL, SPL) is not verified | P4 holds for RuleProof's semantics, not for deployed backends | Translation validation per backend (§ backend investigation in RESEARCH_STATE.md) |
| L08 | Python matcher and compiler versus Coq semantics: tested, not proved | Binding (TCB item 3) | Verified compiler or translation validation |
| L09 | The trimmed domain is a modelling choice | Results are reported for both domains where available | — |
| L10 | Benign precision is empirical (AMIDES SOCBED benign corpus), not a guarantee | P2 holds only relative to the least repair, not to benign traffic | Larger, representative benign corpora (not available here) |
| L11 | Proposition A (class abstraction) is a paper proof. The checker does not re-verify the producer's partition conditions | A certified class-level statement transfers to characters only through the TCB | Mechanise Proposition A, and check the partition conditions in the checker (needs the character-level transducers in the certificate) |
| L12 | The checker's TCB includes OCaml extraction (`nat` mapped to `int`), the compiler, and the driver parser | Standard for extracted checkers | CertiCoq or a verified parser |
| L13 | Certificates are per assignment group; groups judged unrealisable are trusted to the solver | Reported per certificate set as "INFEASIBLE (solver, trusted)" | Unsatisfiability certificates (e.g. z3 proofs) checked in Coq |
| L14 | Least-repair images can be large (tens of thousands of states after the modifier stages, on the first EVADABLE rule profiled). Some pairs exceed the time and memory budget | Least-repair results are reported with denominators (certified, timeout, memory) | Better reductions (simulation quotients, DFA minimisation of the final image), more compute |
| L15 | Theorem W is proved for one rule shape and one modifier. It shows that W⁺ cannot express least repairs *in general*. It does not quantify how often this matters on SigmaHQ | Do not claim a corpus-wide rate from the theorem | Empirical: compare least repairs with the best W⁺ hardening per pair |
| L16 | The complexity results are paper proofs | — | Mechanisation (low value) |
| L17 | All review in this campaign is internal: by the author and by AI agents. No external human peer review or expert validation took place | Must not be presented as independent validation | HUMAN_VALIDATION_REQUIRED.md |
| L18 | The prior-art search was run by an AI sub-agent; several items are marked UNVERIFIED | Novelty statements are provisional | The author re-checks each citation (HUMAN_VALIDATION_REQUIRED.md) |
| L19 | Compute: one container, about 4 cores, session-bounded. The OMEGA pipeline runs at about 2 pairs/min | Experiments that did not finish are reported as incomplete, never extrapolated | More compute |
