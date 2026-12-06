"""Account B (WS-B3, R38): registration commit time versus first result commit time for every
experiment section of docs/infinity/EXPERIMENT_REGISTRY.md, from git history.

Usage: python3 r38_registration_times.py REPO [REV] > r38.json

For each commit that touched the registry (oldest first, following renames is not needed: the
path never changed), the file is split into sections at '## ' and '### ' headings that start
with an experiment id (E<n>...). A section is "registered" at the first commit where its heading
appears, and has a "result" at the first commit where its text contains a result marker
(RESULT_MARKERS below). Times are committer dates (git %cI), which the committer controls; they
show order within this history, not an external timestamp.
"""
import json
import re
import subprocess
import sys

RESULT_MARKERS = re.compile(r"\*\*Result|Result \(|Result on|Result,|\*\*Outcome\*\*|Outcome\*\* \(|"
                            r"\*\*Progress|Trial results|\| Weaker attacker|completed 20\d\d-")
HEAD_RE = re.compile(r"^(#{2,3}) +(E\d+[a-z]?(?:-[A-Za-z0-9]+)?(?: amendment [A-Z0-9]+)?)\b(.*)$", re.M)


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


def sections(text):
    hs = list(HEAD_RE.finditer(text))
    out = {}
    for i, m in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(text)
        # a section ends at the next heading of any experiment, or at the next '## ' heading
        nxt = re.search(r"^## ", text[m.end():end], re.M)
        body = text[m.start(): m.end() + (nxt.start() if nxt else end - m.end())]
        out.setdefault(m.group(2), body)
    return out


def main():
    repo = sys.argv[1]
    rev = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    path = "docs/infinity/EXPERIMENT_REGISTRY.md"
    log = git(repo, "log", "--reverse", "--format=%H %cI", rev, "--", path).split("\n")
    first, first_res, heading = {}, {}, {}
    for line in filter(None, log):
        h, t = line.split()
        text = git(repo, "show", f"{h}:{path}")
        for sid, body in sections(text).items():
            if sid not in first:
                first[sid] = (h[:7], t)
                heading[sid] = body.split("\n", 1)[0][:200]
            if sid not in first_res and RESULT_MARKERS.search(body):
                first_res[sid] = (h[:7], t, RESULT_MARKERS.search(body).group(0))
    rows = []
    for sid in first:
        r = {"id": sid, "heading_at_registration": heading[sid],
             "registered_commit": first[sid][0], "registered_time": first[sid][1]}
        if sid in first_res:
            r.update({"first_result_commit": first_res[sid][0], "first_result_time": first_res[sid][1],
                      "marker": first_res[sid][2],
                      "same_commit": first_res[sid][0] == first[sid][0]})
        rows.append(r)
    json.dump({"commits_touching_registry": len(list(filter(None, log))), "rows": rows}, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
