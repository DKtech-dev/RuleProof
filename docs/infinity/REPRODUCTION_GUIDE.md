# Reproduction guide (RULEPROOF INFINITY)

## Requirements

- Python 3.11 with the repository's dependencies (`pip install -e .[dev]`), plus PyYAML.
- Coq 8.18.0.
- OCaml 4.14 (`ocamlopt`).
- Optional: z3, used by some OMEGA cross-checks.

## 1. Proofs

```bash
make -C formal check
```

```bash
make -C formal
```

Compare with `formal/build-infinity.log`:

- every `Print Assumptions` in `AuditPcc.v`, `NoLeast.v`, `ClassAbs.v` (Proposition A) and
  `NoLeastLetters.v` (Theorem W for `contains 'ab'`) must say "Closed under the global
  context";
- `make check` must report no Admitted/admit/Axiom/Parameter/Abort.

`theories/PccExtract.vo` regenerates `pcc/extracted/pcc_checker.ml` and `pcc_checker.mli`.
The committed copies must be identical:

```bash
git diff --exit-code pcc/extracted
```

Do not run `formal/build.sh`. It rewrites `formal/build.log`, which belongs to the submitted
artifact.

## 2. Checker

```bash
make -C pcc
```

```bash
python -m pytest -q tests/test_pcert.py
```

The tests check that:

- toy robust, least and evadable claims are VERIFIED;
- a certificate with a bisimulation entry removed is REJECTED;
- a forged invariant is REJECTED;
- a broken class table is MALFORMED.

`pcc/pcc-check FILE` prints `VERIFIED <claim>` (exit 0), `REJECTED <claim>` (exit 1) or
`MALFORMED <reason>` (exit 2). The format is documented at the top of `pcc/driver.ml`.

## 3. Corpora

Clone the pinned corpora into a directory `EXT`. They are not redistributed.

| Repository | Commit |
|---|---|
| SigmaHQ | `9688134317a26242bf6e3a1a047e2a4451fcd648` |
| ArgFuscator.net | `aeca415b04f40246232bb3c37798f54664c5c940` |
| AMIDES | `f39c808` |

## 4. OMEGA universal run (input to INFINITY)

See `experiments/robustness/README.md`. The INFINITY runs read
`$OUT/universal/universal_records.jsonl`.

## 5. Certification (E1) and least repairs (E2)

```bash
python experiments/infinity/exp_certify.py --mode robust \
  --records $OUT/universal/universal_records.jsonl \
  --rules $EXT/sigma/rules/windows/process_creation --models $EXT/argfuscator/models \
  --out $OUT/cert --timeout 900
```

```bash
python experiments/infinity/exp_certify.py --mode least \
  --records $OUT/universal/universal_records.jsonl \
  --rules $EXT/sigma/rules/windows/process_creation --models $EXT/argfuscator/models \
  --out $OUT/least_e2 --timeout 900 --order small --closure
```

`--closure` adds E3: an exact closure decision, and when that exceeds its budget, the certified
one-sided refutation (EXPERIMENT_REGISTRY E3).

```bash
python experiments/infinity/summarize.py --cert $OUT/cert --least $OUT/least_e2 \
  --records $OUT/universal/universal_records.jsonl \
  --out experiments/infinity/data --label "..."
```

`--records` splits H4 by OMEGA's own P3 claim.

R2-3 impact (verdicts before and after the multi-flip fix, on common cells):

```bash
python experiments/infinity/scripts/compare_v2_v3.py V2.jsonl V3.jsonl experiments/infinity/data/r23_impact.json
```

- Runs are resumable: finished keys are skipped.
- Each pair runs in a forked worker capped at 5 GiB (`RLIMIT_AS`) with a hard timeout.
- To keep a certificate file for independent checking, use `certify.certify_group(...,
  keep=PATH)`.
- Before each certificate the producers run `pcert.check_wf`, an independent re-check of
  Proposition A's conditions. A violation raises `WFError`, which the record reports as an
  error, never as a verdict.

## 6. Checking a certificate by hand

```bash
pcc/pcc-check cert.pcc
```

Read the result together with `docs/infinity/FORMAL_CONTRACT.md`:

- §3.4: what a VERIFIED claim means;
- §5: what you must trust to read it as a statement about a Sigma rule and ArgFuscator.
