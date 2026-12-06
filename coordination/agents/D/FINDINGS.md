# Account D findings

Challenge records use IDs `CH-D-<n>` (COORDINATION.md §8). Challenges against RuleProof
results are raised after unblinding (WS-D3). Before that, this file records **model notes**:
behaviours of the *upstream ArgFuscator generator* that account D derived from source while
building its clean-room model. These are observations about the upstream tool, not challenges
to RuleProof.

## Model notes (WS-D1), with upstream citations (ArgFuscator.net @ aeca415)

- **MN-1 (QuoteInsertion parity uses object identity).** `QuoteInsertion.QuoteCharacter` is a
  `new String("\"")` **object** (QuoteInsertion.ts:3). Inserted quotes push that object;
  original `"` characters in the input are primitive strings. The parity check
  `result.filter(x => x == QuoteCharacter)` uses loose `==` and counts **both**; the removal
  `result.splice(result.lastIndexOf(QuoteCharacter),1)` uses strict `===` and matches **only
  inserted** quotes (lines 24-25). When parity must be corrected and no quote was inserted,
  `lastIndexOf` returns -1 and `splice(-1,1)` deletes the **last element** of the part. The
  clean-room model reproduces this exactly.
- **MN-2 (Regex eagerly consumes randomness).** In Regex.ts:38 the replacement argument
  `Modifier.RandomString(Modifier.ChooseRandom(Array.from(Array(20).keys())) + 1)` is a value,
  not a callback, so it is evaluated on **every matched token** regardless of whether the
  replacement actually contains `$RANDOM`; it consumes `1 + n` draws (n in 1..20). Reproduced.
- **MN-3 (JS /i char-class canonicalization).** QuoteInsertion's AcceptableSuccessionChars
  `/^[a-z0-9\-\/]$/i` (QuoteInsertion.ts:4) uses ECMAScript Canonicalize, which (non-unicode
  mode) does not fold a non-ASCII code point onto an ASCII one. So e.g. U+0131 'ı' and U+017F
  'ſ' do **not** match, unlike Python's `re.IGNORECASE`. The model implements the ECMAScript
  rule directly. (A residual Unicode-casing approximation for exotic code points is listed as a
  limitation in the spec.)
- **MN-4 (CharacterInsertion Offset coercion).** `Offset` is stored as a numeric string
  ("0") in most models; JS coerces it numerically in `Offset < 0` and in `Array.slice`
  (CharacterInsertion.ts:15-17,25,28). Reproduced via JS Number() semantics.
- **MN-5 (excluded behaviours, located in source).** The three behaviours excluded by the
  problem definition (prompt §6):
  1. CharacterInsertion "last character emitted twice": arises from the `lastChar` slice/append
     logic (CharacterInsertion.ts:26,28,42-43) interacting with option-char+value-char tokens;
  2. Sed index shift when a case-insensitive match's preceding upper-casing lengthens the string
     and `indexOf` (case-sensitive) re-scan at line 40 overwrites an unrelated region (Sed.ts:30-41);
  3. UrlTransformer LeaveOutProtocol (UrlTransformer.ts:35-36) — **not enabled in any profile
     used by D's 450 units**, so it cannot arise for these units.
  The decision pipeline detects and classifies evasions that depend only on these as
  `EXCLUDED_ONLY`.

## WS-D1 differential test outcome

Seed-matched exact differential test (clean-room port vs upstream, harmless commands only):
**2040/2040 byte-identical** (token strings, reassembly, and draw count) across 41 harmless
commands × every profile × 40 seeds; per-modifier isolation also 100%. Approximation direction
on the tested set: **EXACT**. Details and hashes in MANIFEST.md; report in the private repo
(`diff_test/DIFF_REPORT.json`).

_Last updated: 
