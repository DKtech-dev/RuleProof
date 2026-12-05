# Items that require human validation (RULEPROOF INFINITY)

Nothing in this list has been validated by an external human expert. AI-agent review was
used internally and is labelled as such everywhere; it is not peer review.

## Author decisions (blocking)

1. **Provenance of the branch history.** *Decided 2026-12-05 (preserve and document; no
   rewrite).* The original commits were made reachable by merge `7bba916`, which changes no
   file (`PROVENANCE.md`). Still for you to check: that the mapping and the tree-equality
   check match your understanding. Nothing was force-pushed to `main`.
2. **AI-assistance disclosure.** *Decided 2026-12-05 (truthful records; journal-compliant
   disclosure; sole human authorship where justified).* Still for you to do: verify the draft
   statements in `AI_ASSISTANCE_DISCLOSURE.md` against the venue's current policy, complete the
   bracketed parts, and confirm the authorship conditions listed there. AI systems must not be
   listed as authors.
3. **Manuscript COSE-D-26-07858.** This work does not modify it. If you want to cite INFINITY
   results in a revision, that is your decision. Note the reference-title correction in
   `PRIOR_ART_MATRIX.md`: the lolcads post is listed under a different title.
4. **Whether to pursue a second manuscript**, and the venue (see
   `PUBLICATION_DIFFERENTIATION.md`). Do not submit anything without checking the
   overlap with the submitted paper against the venues' duplicate-publication rules.

## Scientific checks a human expert should do

5. **Citations.** Re-verify every entry of `PRIOR_ART_MATRIX.md`, especially those marked
   UNVERIFIED, and the novelty wording for C1–C4. Pay particular attention to:
   - Boyer, Genet and Jensen (IJCAR 2008) for the checker architecture;
   - Rubin, Jha and Miller, and Dalla Preda et al., for the robustness notion;
   - the regular-model-checking literature for the iterated attacker.
6. **Theorem W.** The proof is machine-checked (`formal/theories/NoLeast.v`). A human should
   still confirm that the *definitions* match the intended Sigma fragment:
   - W⁺ = positive Boolean combinations of whole-string wildcard patterns;
   - caret insertion as the attacker;
   - robust repair = superset closed under the attacker.

   Sigma's `contains`/`startswith`/`endswith` are special cases of wildcard patterns.
   Case-insensitive matching is mechanised (`no_least_W_ci`), including a rule over letters
   (`NoLeastLetters.v`, `contains 'ab'`); the author should check that the fold hypotheses match
   Sigma's matching.
7. **Proposition A** (class abstraction). Now proved in Coq (`ClassAbs.v`); the author should check
   that the Coq statement (`wf`, `reflects`) matches the informal one, and that the producer meets `wf`.
   For PCC 2 certificates the checker decides `wf` itself (`CharStage.v`). There the author should
   check that the definitions `seg_cls`, `flip`, `to_ctr` and `stage_of` say what
   FORMAL_CONTRACT §3.5 says they do, and that the driver's class function (`char_ctx` in
   `pcc/driver.ml`) is the class table.
8. **The complexity claims** (FORMAL_CONTRACT §4).
9. **The ArgFuscator model.** A practitioner familiar with ArgFuscator should review the
   transliteration (`src/ruleproof/argfuscator*.py`) against its source at the pinned commit.
10. **Execution equivalence.** Verify in an authorised sandbox that a sample of reported
    evasions executes with identical effect. This was not done here, and was not authorised.
11. **Operational relevance.** Check with SOC practitioners whether least repairs, when they
    need `|re`, are acceptable for performance and maintainability.

## Engineering checks

12. Build `pcc-check` and run `pytest tests/test_pcert.py` on a clean machine. Rebuild the
    Coq development with `make -C formal`, and compare with `formal/build-infinity.log`.
13. Re-run a sample of the certification experiment from `REPRODUCTION_GUIDE.md`.
14. **Soundness corrections to OMEGA (R2-1, R2-3).** Read `ADVERSARIAL_REVIEW.md` R2. OMEGA's
    ROBUST/P3 verdicts computed before 2026-12-05 used an unsound approximation of
    multi-character case flips and must not be used (L24). Before any public statement about
    OMEGA's universal results, decide whether earlier OMEGA documents or summaries that were
    shared anywhere need a correction notice. The submitted manuscript COSE-D-26-07858 makes no
    ArgFuscator robustness claims and is not affected; confirm this yourself.
15. **Finding F1** (a SigmaHQ rule evasion found in the model; identity withheld from the
    current tree). *Decided 2026-12-05: no external disclosure for now.* See
    `DISCLOSURE_READINESS.md`; the private evidence is listed there. Its operational
    relevance depends on a Windows test that was not run here. Note that its details were in
    this public branch's history before your decision.
