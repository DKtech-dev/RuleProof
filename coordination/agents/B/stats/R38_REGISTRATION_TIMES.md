# R38: registration commit times versus result commit times (account B)

Script `r38_registration_times.py`, run on the public repository at FROZEN_START `ca9d24a`;
output `r38_registration_times_output.json`. 39 commits touched
`docs/infinity/EXPERIMENT_REGISTRY.md`. For each experiment section: the first commit in which
its heading appears, and the first commit in which its text contains a result marker
(`**Result`, `**Outcome**`, `**Progress`, `Trial results`, `completed 20..-`, …).

Caveat: these are git committer times (`%cI`), set by the committer's machine. They show the
order of commits in this history, not an external timestamp, and a commit can be written after
the run it registers. They cannot prove that a registration preceded a run; they can only fail
to contradict it. Run start times are known only from logs and the registry's own text.

| Exp. | Registered (commit, UTC) | First result (commit, UTC) | Same commit? | Notes |
|---|---|---|---|---|
| E0 | bcf32c1, 12-05 07:27 | a7177d4, 12-05 08:29 | no | the registry file was created at 07:27 while E0 (v2) was already running ("83 of 768 pairs were done at 07:20"); the v3 full run started 08:36:06 (registry), after registration |
| E1 | bcf32c1, 12-05 07:27 | c011ed0, 12-05 09:18 | no | |
| E2 | bcf32c1, 12-05 07:27 | c011ed0, 12-05 09:18 | no | budget/order changed after the first attempt timed out (1800 s → 900 s, `--order small`, closure budget 400k → 100k); disclosed in the entry |
| E3 | bcf32c1, 12-05 07:27 | none at `ca9d24a` | – | one-sided fallback added 12-05 after every exact attempt exceeded the budget; disclosed |
| E4 | c188d33, 12-05 08:25 | a421839, 12-05 08:52 | no | the "Sampler defect found in the trial" note shows the sampler was changed after a trial; disclosed |
| E5 | b126f02, 12-05 09:51 | none | – | not run |
| E6 | 0e71a7f, 12-05 10:18 | none | – | |
| E6 amendment A1 | 14384be, 12-05 11:10 | none | – | |
| E1c | 36acd21, 12-05 12:03 | f72759a, 12-06 00:45 | no | |
| E7 | 1d5aecc, 12-05 13:40 | none | – | heading says "registered 2026-12-05 14:10 UTC"; the commit is 30 min earlier |
| E8 | 1d5aecc, 12-05 13:40 | 447b9b9, 12-05 17:13 | no | same heading time remark as E7 |
| E9 | 1d5aecc, 12-05 13:40 | none | – | same heading time remark |
| E10 | 512cec6, 12-05 22:24 | d9a5f1d, 12-05 22:38 | no | at 512cec6 the heading read "registered 2026-12-05 22:45 UTC", a time later than both commits; d9a5f1d changed it to "22:24 UTC (commit 512cec6)" without a note. The commit message of 512cec6 says "E10 registered and started", consistent with registration before the run |
| E1-ii | 2f32d6a, 12-05 22:39 | 1692688, 12-06 04:05 | no | |
| E10-X | f4eab21, 12-06 07:53 | 6ffc04c, 12-06 11:51 | no | part (a) is a post-hoc re-reading of existing cross-check records: its numbers are in the registering commit itself. The heading's "registered before the fresh-seed run" applies to part (b) only, and the text says so |
| E11 | 89cc68e, 12-06 11:54 | none | – | 215 of the 389 registered units have records in the private repository; no result in the registry |

Findings:

- For every experiment with a result, the registering commit precedes the first result commit
  and is a different commit. Nothing in the history contradicts "registered before the
  results were committed".
- Three heading times disagree with their commits (E7–E9 by −30 min, E10 by +21 min, the latter
  silently corrected). They do not change the order, but a reviewer checking R38 will see them;
  the corrections should be stated (minor, included in CH-B-5's record as a note).
- Design changes after first observations (E2 budget and order, E3 fallback, E4 sampler) are
  all disclosed in the entries. E10-X (a) and the E0 entry created mid-run are post hoc or
  concurrent registrations and should be described as such wherever R38 is cited as
  "pre-registered".
