# WS-B3 extension: modifiers used by EVADABLE witnesses, and multi-character case flips

This file answers the coordinator's request in INBOX (2026-12-06 15:45 UTC):
- the minimal modifier set needed for a witness;
- whether a witness exists without a multi-character case flip (L25).

It reports aggregates only; unit-level rows are kept in the private repository.

**Inputs.** The v3 universal records, `scratch/out/v3/universal/universal_records.jsonl`, SHA-256
`a2c61b3a…2de75` as in STATUS. They hold 474 EVADABLE units in domain `all` and 457 in
domain `trimmed`.

**Method** (`witness_mechanisms.py`; output `witness_mechanisms_output.json`):
- For each EVADABLE unit, the trace of the **recorded** witness is re-derived with
  `ArgFuscatorProfile.explain(original, witness)`. This is the call the experiment itself used.
  No robustness decision is run, and nothing new is registered or decided.
- A modifier counts as *used* if one of its steps changed a token (`exp_exact.mechanisms`).
- A RandomCase step *needs a multi-character flip* if the step's output cannot be produced
  from its input by keeping or flipping single characters, where a flip is allowed only if its
  image in `src/ruleproof/data/js_case_tables.json` has length 1. That table has 2,423 flip
  entries, 76 of them multi-character.

**Consistency checks**, all passed:
- every trace was re-derived ("ok": 474/474 and 457/457; none failed or timed out; at most
  3.2 s each);
- the re-derived modifier sets equal the recorded `mechanisms` field in every unit;
- every RandomCase step is consistent with the flip table (0 inconsistent).

## Results

| | `all` | `trimmed` |
|---|---:|---:|
| EVADABLE units (rules) | 474 (310) | 457 (306) |
| Witness uses 0 modifiers | 111 | 19 |
| ↳ of which original and witness differ only in whitespace | 111 | 19 |
| Witness uses exactly 1 modifier | 326 | 399 |
| Witness uses 2 modifiers | 35 | 37 |
| Witness uses 3 modifiers | 2 | 2 |
| Rules with at least one single-modifier witness | 241 | 276 |
| **Witness needs a multi-character case flip: units (rules)** | **23 (3)** | **27 (4)** |
| Witness without a multi-character flip: units (rules) | 451 (307) | 430 (303) |
| Rules all of whose recorded witnesses need a multi-character flip | 3 | 3 |

Units whose witness uses each modifier (trimmed): QuoteInsertion 230, RandomCase 84, Sed 66,
OptionCharSubstitution 55, CharacterInsertion 19, Shorthands 9, FilePathTransformer 7,
UrlTransformer 5, Regex 4. The full set distribution is in the JSON.

## How far this answers the two questions

1. **Minimal modifier set: answered only partly.** There is one recorded witness per unit, so the set of modifiers it uses is an **upper bound** on the minimal set, not the minimal set itself. The bound is exact in two cases:
   - **Size 0** (19 trimmed, 111 all). The evasion needs no modifier. The generator's whitespace normalisation alone makes the command line escape the rule. Every one of these witnesses differs from its original only in whitespace.
   - **Size 1.** The minimum is 0 or 1. It is 0 only if a whitespace-only witness also exists, which the records do not say.

   For the 39 trimmed units with 2 or 3 modifiers, the minimum is unknown. Determining it needs decisions over modifier subsets, i.e. new runs, and these must be registered first. I ran none.
2. **Witness without a multi-character case flip:**
   - **Yes for 430 of 457 trimmed units (303 rules).** For these, the recorded witness itself uses no multi-character flip. So L25's doubt about multi-character flips does not affect them.
   - **Open for 27 units (4 rules).** Their recorded witness needs a multi-character flip. Whether another witness exists without one is not known from the records. For 3 rules every recorded witness is of this kind.

   Settling the open units needs a decision under a one-to-one case model, which is E5. These counts suggest E5's outcome can change at most 27 trimmed EVADABLE units (23 in `all`). That bound holds only if E5's model differs from v3 in nothing but the case flips.

## Limits

- **These are properties of recorded witnesses.** They are not properties of the units' evasion sets.
- **"Uses no multi-character flip" says nothing about operational validity.** Other questions about the witness remain: execution equivalence (L05), real-attacker plausibility (W5.3).
- **Units are clustered by rule.** The rule counts are given for that reason (CH-B-6).
