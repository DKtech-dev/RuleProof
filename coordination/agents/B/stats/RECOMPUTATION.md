# WS-B3: recomputation of registry and manuscript figures (account B)

Script `recompute_registry.py` (B's own code; reads the private records read-only), output
`recompute_registry_output.json` (aggregates only). Inputs: private repository
`scratch/out/` at its checked-out commit (v3 records SHA-256 `a2c61b3a…2de75`, matches
`coordination/e2/README.md`) and the public repository at FROZEN_START `ca9d24a`.
Clopper–Pearson: exact two-sided 95%, by bisection on the binomial CDF; self-test against the
closed forms at x = 0 and x = n, and both tail probabilities at the 19/257 bounds equal 0.025
(`cp_selftest` in the output). A first version had the lower-bound bisection in the wrong
direction for 0 < x < n (it printed lower bounds of 100%); fixed before any number below was
taken.

"Match" = the registry/manuscript figure equals the recomputed one at the reported precision.

| Experiment | Claim (registry or manuscript, at `ca9d24a`) | Recomputed | Match |
|---|---|---|---|
| E0 | 768 pairs, 744/3/21 with 1/2/3 profiles, 813 units per domain | 768 (768 distinct), 744/3/21, 813 | yes |
| E0 (a) | six rows of unit verdicts (e.g. all 10, trimmed: 257/457/54/31/14) | all six rows identical | yes |
| E0 (b) | six rows of pair verdicts (e.g. 245/439/44/40) | all six rows identical | yes |
| E0 (c) | four paired comparisons (712/257/455/0/0; 726/254/472/0/0; 711/257/445/9/0; 725/254/467/4/0) and the 101 not jointly decided (53, 17, 14, 7, 6, 2, 1, 1) | identical | yes |
| E0 ERROR units | 14 per domain, same units in all runs and domains | 14; identical sets | yes |
| E0 ERROR breakdown | "7 MemoryError … schtasks, powershell (2) and curl (4); 7 ValueError: 5 'null' (regsvr32, cscript, powershell, wscript), 2 'unsup'" | 6 MemoryError (powershell 2, schtasks 1, curl 3); 8 ValueError: 6 "null" (regsvr32 3, cscript, powershell, wscript), 2 "unsup" | **no** (CH-B-5) |
| E0 replay | 457 of 457 EVADABLE (trimmed) CONFIRMED | 457 CONFIRMED | yes |
| A1 | 511 of 511 ROBUST reproduced; median 0.01 s, max 197 s | 511/511 same; 0.01 s, 197.4 s | yes |
| E1 pre-fix | 133 of 148 CERTIFIED, 15 UNSOUND? (10.1%); 160 groups; cert median 3.1 MB, max 17.1 MB; check median 11.3 s, p90 31.7 s, max 128.5 s; inv median 10,049 | from `certify_summary.json` (no raw records used): same; 15/148 = 10.14%, CP [5.78, 16.17]% | yes (summary file only) |
| E1 v3 | 257/257 CERTIFIED, CP 98.6–100%, 278 groups VERIFIED; median 16.1 s, max 327 s | 257/257, CP [98.57, 100], 278 VERIFIED robust; 16.12 s, 327.38 s | yes |
| E1c | 257/257 (CP [98.6, 100]), 278 robust_c; pair median 46 s, max 548 s; cert median 3.3 MB, max 57.8 MB; ratio 1.01/1.11; check median 29.6 s, max 291 s; ratio 3.05/9.41 | identical | yes |
| E10 | trimmed 257: 237/19/1, flip 7.4% [4.5, 11.3]; all 254: 233/20/1, 7.9% [4.9, 11.9]; 4 of 62 rules; UNDET. 133 s and 141 s; median 0.01 s, max 141 s; 237/257 = 92.2% | identical (7.39% [4.51, 11.30]; 7.87% [4.88, 11.90]) | yes |
| E10 by tool | "regsvr32 8, cscript 6, wscript 6, powershell 5, bitsadmin 4, wmic 2, netstat 2, nltest 2, tasklist 2, ping 1, certutil 1" | identical **summed over both domains** (39 = 19 + 20); the text does not say so | yes, unlabelled |
| E10-X (a) | 470 units, 441 checked, 29 timeouts; 715,350 commands; 7,785,365 outputs; 0 contradictions; 1,987 = 1,978 + 9 | 470 (225 pairs), 441, 29, 715,350, 7,785,365, 0; all 511 units: 1,987 | yes |
| E10-X (b) | 470 units (225 pairs), 423 checked, 47 timeouts; 397,758; 4,480,412; 12,666 skipped; 0 | identical | yes |
| E1-ii | 237 CERTIFIED / 18 EVADABLE_CONFIRMED / 2 timeouts, cross-tab with E10; 237/237 CP [98.5, 100]; 92.2% CP [88.2, 95.2]; 238 groups; pair median 37 s, max 791 s; cert 2.7/52.0 MB; check 26.1/296 s | identical (CP [98.46, 100]; [88.24, 95.18]) | yes |
| E1-ii PCC 2 | 237 CERTIFIED, 238 groups, 19/19 flips confirmed, 1 MemoryError; pair median 13 s, max 265 s; cert 2.7/52.0 MB; check 9.4/106 s | identical; pair times are over the 237 certified units (over all 256 completed units: median 13.6 s, max 524 s), which the text does not say | yes, population unstated |
| E4 | "All 1,814 regexes translate and validate (1,457 … 357 …). All 258 rules convert with the Splunk, Kusto and SQLite backends"; manuscript §7: "A validated translation loads for all 258"; 537,256 samples each | `backend_check.json` at `ca9d24a`: 1,456 validated on all strings, 357 trimmed only, **1 not portable**; 1,812 portable regexes compiled per engine (Python, RE2, PCRE2; the file does not say which two of the 1,814 are missing); **257** of 258 rules fully translated and converted; 537,256 samples, 0 portable disagreements | **no** (CH-B-4) |
| E4 emitted | RE2 compiles 5 of 1,814; PCRE2 1,792; 508 of 627,592 PCRE2 disagreements | same; the file also records 82 RE2 disagreements on 1,840 strings, not mentioned | partly |
| E6-A1 / L27 | 0 of 102 compatible with up to about 3.6% (97.5% one-sided) | 3.55% | yes |
| E2 (A, `least_v3`) | registry: "Progress … still running"; manuscript: fltmc 5,876–12,432 states, 6–19 s | 113 records: 46 completed, 66 timeout, 1 MemoryError; 127 groups: 76 VERIFIED least, 50 INFEASIBLE, 1 `CHECKER_ERROR exit=-6 Fatal error: out of memory` | no final claim to compare yet |
| E2 (manuscript §8, pre-fix v2 records) | fltmc: every attempted least repair VERIFIED, 5,876 to 12,432 states, 6 to 19 s; hardened never equal to least; P3-false rule misses least words in 2 of 3 groups | `least_e2` (v2 attempt 2): 3 VERIFIED groups of 5,876 / 7,208 / 8,108 states, 6.3–15.3 s, contains = F, F, T, equals = F; the 12,432-state / 18.9 s Sysmon-rule group is in the registry text and `certify_summary.json` but not in the `least_e2` record file (the pair died in the closure step). In A's v3 records the same groups check in 19.8–58.7 s (different load) | yes (v2); the manuscript should cite v3 once E2 is merged |
| E11 | registered, no result | 215 records present (registry says 389 units) | not comparable |

## Statistical remarks (not recomputation errors)

1. **Intervals on censuses of clustered units (CH-B-6).** The E1/E1c/E1-ii/E10 intervals treat
   the 257 (or 237) units as independent Bernoulli trials. The units are the whole population
   of ROBUST units, not a sample, and they are clustered: the 19 trimmed flips come from 4 of
   62 rules, and 232 of the 257 ROBUST units come from 55 rules with no CommandLine atom
   (`SELECTION_BIAS_R33.md`). An interval then has no sampling interpretation for SigmaHQ, and
   for a hypothetical population of rules the effective sample size is closer to the number of
   rules. At rule level: flips 4 of 62 rules = 6.5%, CP [1.8, 15.7]%. Suggest: report counts as
   a census, and give rule-level counts beside unit-level ones.
2. **Denominator inflation by profiles and domains.** Pair-level and unit-level tables are
   reported separately, and the registry already flags the earlier cross-domain sum (1,438).
   I found no remaining place where trimmed and all-domain units are pooled into one rate,
   except the unlabelled E10 by-tool list.
3. **L27.** The 3.6% bound is right for 102 distinct command lines. For the AMIDES classifier
   (B4), 54 of them are also in its training split, so an independent bound would use at most
   48 lines (0 of 48: CP upper 7.4%). For the rule detectors (B0–B3, H) the training overlap is
   irrelevant.
4. **No significance tests** were computed, none being registered (R41).
