# Handover protocol and records

Coordinator-owned. Handovers are planned well before expiry. An expiry date is treated as
starting at 00:00 UTC on that day.

## Planned handovers

| From | To | Planned (UTC) | Hard limit (UTC) | What passes |
|---|---|---|---|---|
| A | C | 2026-12-09 12:00 | 2026-12-09 18:00 (C takes over regardless) | Coordination authority; WS-A1–A3 state; scratch evidence (already mirrored to the private repository every 15 min) |
| B | C (shards, stats), D or C (proof audit follow-up) | 2026-12-09 18:00 | 2026-12-09 22:00 | Unfinished shard units (reassigned by plan amendment), audit state, open challenges |

## Handover package (the leaving account writes it on its branch)

`coordination/agents/<ID>/HANDOVER_<ID>.md` contains:
1. the state of every workstream (outcome per COORDINATION.md section 9), with the last commit;
2. running or unfinished computations: the exact command, the out path, the resume behaviour
   (resume keeps finished keys), the last record count, and the host;
3. unpushed evidence: none allowed; every record pushed, with its SHA-256 in MANIFEST.md;
4. open challenges, risks and decisions requested;
5. the next actions, in order, for the receiving account;
6. for the coordinator handover, additionally: the integration queue, DASHBOARD.md current,
   the list of agent branches with their last reviewed commits, and the blinded key's location
   and release status. The coordinator who releases the key needs push access to
   `DKtech-dev/ruleproof-cleanroom-d` (add-repository tool); A's session does not have it.

## Acceptance

The receiving account confirms in its own STATUS.md: "handover from <ID> accepted at <commit>",
lists anything missing, and from then on owns the items.

## Records

| From → To | Package commit | Accepted (commit, time) | Missing items |
|---|---|---|---|
