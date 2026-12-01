# Current limitations

- Results describe flat Sigma events under the [reference semantics](semantics.md).
  General processing pipelines, routing, external filters and correlation need a
  deployment model. SQLite comparison supports unconditional field-name pipelines. Logsource changes are undetermined in semantic diff.
- `fieldref`, `expand`, `neq`, IPv6, temporal operators and parts of the regex dialect remain
  unsupported. Mixed text/numeric predicates on one field are exact when a positive
  constraint is a literal; with wildcard patterns they are witnessed by a bounded search and can
  otherwise stay undetermined. Keyword search assumes
  arbitrary field names and independent values in a finite event.
- Unicode wildcard strings use single-code-point equivalence. Multi-character case expansion
  and backend collation are outside the model. The SQLite check tests finite samples and has
  demonstrated a key-presence discrepancy on explicit null.
- Threat profile results are conditional on the profile. Catalogue witnesses use curated
  values. Refutations hold only relative to the capability bound's stated assumptions (own
  identity, integrity level, sensor-emitted fields). With the default bounds, path-based
  exclusions are never refuted below `PRIV`. Locked integrity constraints with relevant
  predicates remain undetermined.
- Select `indexed-values-v1` for independent per-element matching on flat arrays.
  The scalar default, array profile, SQLite adapter and threat profiles each have a declared
  scope. Arrays of objects and nested arrays are unsupported.
- Plain YAML scalars that YAML 1.1 reads differently are unsupported, not reinterpreted.
- Git review runs one isolated worker per file and bounds address space on Linux.
  Legacy CLI wall-clock interruption uses POSIX timers on the main thread. Other contexts use
  cooperative deadlines or elapsed-time checks. The standalone matcher can still spend
  substantial time in Python's backtracking regex engine. Long-running services also need
  memory and cache controls.
- Independent certificates cover literals, presence, Boolean structure, the wildcard
  modifiers, `windash` and the encodings, and (under `scalar-v1`) numeric comparisons and IPv4
  `cidr` (see the [support matrix](support-matrix.md)). Regex, keywords, collections and
  threat-bound refutations use the decision engine and have differential coverage only.
- The test suite runs on Linux (Python 3.10 to 3.15) and on Windows (CPython 3.13). Address-space
  limits for workers are Linux-only; macOS is not tested on this machine (CI covers it when
  enabled).
- Evidence-guided repair checks the supplied confirmed benign suppressions. Unseen benign
  variants can still alert. Measured coverage, scope and release gates are recorded in the
  [release scope](../release.md).
