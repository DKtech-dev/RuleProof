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
- **MN-6 (RuleProof harmless-corpus tokenisation diverges from upstream — flagged for WS-D3).**
  While validating the clean-room `CommandTokenise` port against the real upstream tokeniser, I
  compared the public harmless corpus's own `command` token classification against upstream
  `CommandTokenise(reconstructed-raw, profile0-args)`. They differ in **12 of 41** commands:
  (a) 10 `hasValue` differences — the corpus treats multi-char flags (`-Command`, `/fo`,
  `-hashfile`, `/p`, `/m`, `/c`, `/e`, `-n`, `/im`, …) as value-bearing, while upstream's
  `GetArgDetails` is a **case-sensitive exact** match against the profile's argument aliases
  (Modifier.ts:70), so e.g. `-Command` does not match the model's `-command`;
  (b) 3 type re-classifications (e.g. `*.txt`/`.exe` path-vs-value; the first `wmic` sub-token
  disabled-vs-value from the WMIC special case, Modifier.ts:206-211);
  (c) 1 token-boundary case — `nslookup -type=A`: upstream splits on `=` into `-type=` + `A`
  (Modifier.ts:89), the corpus keeps `-type=A` whole.
  This is an **observation about the corpus**, not a challenge yet: a tokenisation that differs
  from the real generator could change which spans are obfuscatable and thus shift evadability
  verdicts. The detailed list is held privately (`diff_test/TOKENISE_REPORT.json`) and will be
  revisited in WS-D3. My own decisions use the upstream-faithful tokenisation (the port matches
  upstream 61/61).

## WS-D1 differential test outcome

**Modifiers** — seed-matched exact differential test (clean-room port vs upstream, harmless
commands only): **2040/2040 byte-identical** (token strings, reassembly, and draw count) across
41 harmless commands × every profile × 40 seeds; per-modifier isolation also 100%.

**Tokeniser** — `CommandTokenise` port vs upstream (harmless inputs only): **61/61 EXACT** on
(text, type, hasValue) across 41 reconstructed corpus strings + 20 synthetic harmless strings
exercising value-char splitting, quotes, the two-char `-X` fast path, paths, registry roots,
URLs and IPv4.

Approximation direction on the tested set: **EXACT**. Details and hashes in MANIFEST.md; reports
in the private repo (`diff_test/DIFF_REPORT.json`, `diff_test/TOKENISE_REPORT.json`).

_Last updated: 2026-12-06 16:00:10 UTC._
