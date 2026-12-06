# P-B-5 (for CH-B-4). Targets: docs/infinity/EXPERIMENT_REGISTRY.md E4 "Result", *Portable* bullet; manuscript §7 regex-dialect bullet

Registry, replace "All 1,814 regexes translate and validate (1,457 on all surrogate-free
strings, 357 only on the trimmed domain). All 258 rules convert with the Splunk, Kusto and
SQLite backends." with:

> 1,813 of 1,814 regexes translate and validate (1,456 on all surrogate-free strings, 357 only
> on the trimmed domain); 1 is not portable (inline group syntax), and 1,812 translations compile
> in Python, RE2 and PCRE2. 257 of 258 rules are fully translated and convert with the Splunk,
> Kusto and SQLite backends. (Before the R4-1 re-run these were 1,814, 1,457 and 258.)

Manuscript §7: "as emitted, 7 of 258 hardened rules load. A validated translation loads for 257
of 258 in the Splunk, Kusto and SQLite backends (one regex has no portable translation) and
agrees with RE2 and PCRE2 on all 537,256 sampled strings each".

Optionally also mention the 82 RE2 disagreements on emitted regexes (1,840 strings), for
completeness of the "as emitted" bullet.
