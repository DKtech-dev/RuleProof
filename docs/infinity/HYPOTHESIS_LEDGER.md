# Hypothesis ledger (RULEPROOF INFINITY)

Every hypothesis is recorded before the experiment that tests it. Each entry keeps its outcome,
including refutations. Status values:

- OPEN: not tested yet.
- SUPPORTED: survived a test.
- REFUTED: failed a test.
- PROVED: a theorem settles it; see THEOREM_LEDGER.md.
- PARTIAL: tested on a subset; see the denominators.

| ID | Hypothesis | Test | Status | Evidence |
|---|---|---|---|---|
| H1 | Every OMEGA ROBUST verdict (τ⁺, trimmed domain) has a proof-carrying certificate accepted by the Coq-extracted checker | E1: `exp_certify.py --mode robust` over all ROBUST pairs | OPEN (running) | EXPERIMENT_REGISTRY.md E1 |
| H2 | No OMEGA ROBUST verdict is unsound: no τ⁺ counterexample re-checks as an exact generator counterexample | E1, `exact_recheck` | **REFUTED** for the pre-fix OMEGA records: 1 UNSOUND? pair among the first 61 certified (manageengine / bitsadmin), traced to an unsound multi-character flip approximation (R2-3, fixed). To be re-tested on the fixed records (v3) | ADVERSARIAL_REVIEW R2-3 |
| H3 | Least repairs are certifiable (claim `least`) within the budget for most EVADABLE pairs | E2 | OPEN. Early evidence: the image reaches about 63k states on the first rule profiled, and 400 s was not enough | E2 |
| H4 | OMEGA's hardened rules contain the least repair (they must, by P3 and T4); a failure would be a bug | E2, `hardened_contains_least` | OPEN | E2 |
| H5 | OMEGA's hardened rules are often strictly larger than the least repair (avoidable expansion) | E2, `hardened_equals_least`, with witnesses | OPEN | E2 |
| H6 | Least repairs cannot in general be expressed without `|re` | Theorem W | PROVED for the canonical instance (T15–T18). Corpus frequency not measured (L15) | NoLeast.v |
| H7 | One-shot least repairs are usually closed, so they are also least against the iterated attacker (T7 criterion) | E3: check ρ(L) closed per pair | OPEN | — |
| H8 | Certificate checking is fast relative to producing them (checker cost ≪ decision cost) | E1/E2 timings | PARTIAL. On two real certificates the checker took longer than the chain (4.7 s vs 0.3 s; 34 s vs 37 s). Checking is not cheaper there. It is *independent*, which is the point | smoke tests (RESEARCH_STATE.md) |
| H9 | Tampering with a certificate (removing a bisimulation entry, forging an invariant, breaking the class table) is detected | `tests/test_pcert.py` | SUPPORTED (toy instances) | 7 tests pass |
| H10 | Robustness to ArgFuscator does not imply robustness to procedure-level re-realisation (SPECTRA) | argument plus an example | SUPPORTED by construction (different attacker relation). Not measured | L01 |
