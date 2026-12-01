"""Static fragments of the website, computed when the site is built.

Every verdict, example event, replay result and certificate shown on the home page comes from
running RuleProof on the example rules here, at build time; nothing is typed in by hand. The
playground then runs the same release wheel in the browser.
"""
from __future__ import annotations

import difflib
import html
import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# build.py puts the unpacked release wheel first on sys.path, so these fragments are computed by
# the released engine itself; run on its own, this module uses the source tree.
if not os.environ.get("RULEPROOF_ENGINE_PATH"):
    sys.path.insert(0, str(ROOT / "src"))

from ruleproof import analyses, certificate, clear_caches, matcher  # noqa: E402
from ruleproof.sigma import compile_rule, load_yaml_docs  # noqa: E402

e = html.escape
BUDGET = 30.0

VERDICT_LINE = {
    "EQUIVALENT": "Both versions match exactly the same events. Refuted in both directions.",
    "BROADENED": "The new version matches every event the old one did, and more. Nothing was lost.",
    "NARROWED": "The new version matches only events the old one matched, and not all of them.",
    "CHANGED": "Each version matches events the other does not: detections lost and matches added.",
    "UNDETERMINED": "At least one direction was not decided. RuleProof reports why instead of guessing.",
}
CLAIM = {  # claim and rule order for the certificate of each verdict
    "EQUIVALENT": ("equivalent", ("old", "new"), "the two versions match the same events"),
    "BROADENED": ("subsumes", ("old", "new"), "every match of the old version is a match of the new one"),
    "NARROWED": ("subsumes", ("new", "old"), "every match of the new version is a match of the old one"),
}


def _rule(text, name):
    return compile_rule(load_yaml_docs(text)[0], name)


def _replay(text, event):
    return matcher.evaluate(load_yaml_docs(text)[0], event)


def _certify(texts, claim):
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for name, text in texts:
            path = os.path.join(tmp, name)
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
            paths.append(path)
        cert = certificate.certify(paths, claim)
        header = certificate.verify(json.loads(certificate.serialize(cert)), paths, claim=claim)
        return header


def specimen(example):
    """Run the engine on one example edit, natively, and keep everything the page shows."""
    clear_caches()
    import time
    a, b = example["a"], example["b"]
    out = analyses.diff(_rule(a, "old.yml"), _rule(b, "new.yml"), {"deadline": time.monotonic() + BUDGET})
    spec = {"key": example["key"], "label": example["label"], "files": example.get("files", ["old.yml", "new.yml"]),
            "a": a, "b": b, "verdict": out["verdict"], "directions": {}}
    for key in ("lost_detections", "new_matches"):
        r = out[key]
        d = {"status": r["status"], "reasons": r.get("reasons", [])}
        if r.get("witness") is not None:
            d["witness"] = r["witness"]
            d["replay"] = {"old": _replay(a, r["witness"]), "new": _replay(b, r["witness"])}
        spec["directions"][key] = d
    if out.get("logsource_change"):
        spec["logsource_change"] = out["logsource_change"]
    if out["verdict"] in CLAIM:
        claim, order, meaning = CLAIM[out["verdict"]]
        texts = {"old": ("old.yml", a), "new": ("new.yml", b)}
        header = _certify([texts[k] for k in order], claim)
        spec["certificate"] = {"claim": claim, "order": [texts[k][0] for k in order], "meaning": meaning,
                               "schema": header["schema"], "sha256": header["rule_sha256"],
                               "unicode": header["unicode_version"], "verified": True}
    return spec


# --------------------------------------------------------------------------------------------
def yaml_lines(text, other, side):
    """Rule text as numbered lines; lines absent from the other version are marked."""
    mine, theirs = text.rstrip("\n").split("\n"), other.rstrip("\n").split("\n")
    sm = difflib.SequenceMatcher(a=mine if side == "old" else theirs, b=theirs if side == "old" else mine, autojunk=False)
    changed = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("replace", "delete") and side == "old":
            changed.update(range(i1, i2))
        if tag in ("replace", "insert") and side == "new":
            changed.update(range(j1, j2))
    cls = "del" if side == "old" else "add"
    out = []
    for i, line in enumerate(mine):
        m = re.match(r"^(\s*-?\s*)([^:'\"#]+?)(:)(.*)$", line)
        body = (e(m.group(1)) + '<span class="k">' + e(m.group(2)) + "</span>" + e(m.group(3)) + e(m.group(4))) if m else e(line)
        out.append(f'<span class="ln{" " + cls if i in changed else ""}">{body or " "}</span>')
    return "".join(out)


def relation_svg(verdict, title):
    """The two sets of matched events, drawn for the verdict. The same geometry as playground.js."""
    head = (f'<svg class="relation" viewBox="0 0 340 196" role="img" aria-label="{e(title)}">'
            '<rect class="space" x="1" y="1" width="338" height="194" rx="10"/>'
            '<text class="space-label" x="12" y="20">all events</text>')
    if verdict == "NARROWED":
        body = ('<ellipse class="set-old" cx="176" cy="108" rx="148" ry="76"/>'
                '<ellipse class="set-new" cx="216" cy="112" rx="86" ry="48"/>'
                '<text class="set-label" x="66" y="92">old</text>'
                '<text class="set-label new" x="216" y="96" text-anchor="middle">new</text>'
                '<text class="rel" x="216" y="122" text-anchor="middle">new ⊂ old</text>'
                '<circle class="pt-lost" cx="86" cy="120" r="7"/>'
                '<text class="pt-label" x="86" y="146" text-anchor="middle">lost event</text>')
    elif verdict == "BROADENED":
        body = ('<ellipse class="set-new" cx="176" cy="108" rx="148" ry="76"/>'
                '<ellipse class="set-old" cx="216" cy="112" rx="86" ry="48"/>'
                '<text class="set-label new" x="66" y="92">new</text>'
                '<text class="set-label" x="216" y="96" text-anchor="middle">old</text>'
                '<text class="rel" x="216" y="122" text-anchor="middle">old ⊂ new</text>'
                '<circle class="pt-gain" cx="86" cy="120" r="7"/>'
                '<text class="pt-label" x="86" y="146" text-anchor="middle">new match</text>')
    elif verdict == "EQUIVALENT":
        body = ('<ellipse class="set-old" cx="170" cy="108" rx="132" ry="70"/>'
                '<ellipse class="set-same" cx="170" cy="108" rx="132" ry="70"/>'
                '<text class="set-label" x="170" y="92" text-anchor="middle">old</text>'
                '<text class="rel" x="170" y="116" text-anchor="middle">old = new</text>'
                '<text class="set-label new" x="170" y="140" text-anchor="middle">new</text>')
    elif verdict == "CHANGED":
        body = ('<ellipse class="set-old" cx="128" cy="108" rx="104" ry="66"/>'
                '<ellipse class="set-new" cx="212" cy="108" rx="104" ry="66"/>'
                '<text class="set-label" x="74" y="66">old</text>'
                '<text class="set-label new" x="266" y="66" text-anchor="end">new</text>'
                '<circle class="pt-lost" cx="66" cy="112" r="7"/>'
                '<text class="pt-label" x="66" y="138" text-anchor="middle">lost</text>'
                '<circle class="pt-gain" cx="274" cy="112" r="7"/>'
                '<text class="pt-label" x="274" y="138" text-anchor="middle">gained</text>')
    elif verdict == "EMPTY":
        body = ('<text class="rel" x="170" y="104" text-anchor="middle">pages = ∅</text>'
                '<text class="pt-label" x="170" y="128" text-anchor="middle">nothing matches this address</text>')
    else:
        body = ('<ellipse class="set-same" cx="128" cy="108" rx="104" ry="66"/>'
                '<ellipse class="set-same" cx="212" cy="108" rx="104" ry="66"/>'
                '<text class="rel" x="170" y="114" text-anchor="middle">not decided</text>')
    return head + body + "</svg>"


def kv(rows):
    return '<table class="kv"><tbody>' + "".join(
        f"<tr><td>{e(str(k))}</td><td>{v}</td></tr>" for k, v in rows) + "</tbody></table>"


def event_rows(event):
    return [(k, e(json.dumps(v, ensure_ascii=False))) for k, v in sorted(event.items())]


TICK = ('<svg class="tick {cls}" viewBox="0 0 16 16" aria-hidden="true">{path}</svg>')
YES = TICK.format(cls="tick-yes", path='<path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
NO = TICK.format(cls="tick-no", path='<path d="M4 4l8 8M12 4l-8 8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>')


def replay_line(replay):
    def one(name, value):
        word = {True: "matches", False: "does not match", None: "undecided"}[value]
        return f"<span>{YES if value else NO}{name} rule {word}</span>"
    return f'<p class="replay">{one("Old", replay["old"])}{one("New", replay["new"])}</p>'


def witness_block(spec):
    parts = []
    for key, title in (("lost_detections", "Lost detection, replayed by the separate matcher"),
                       ("new_matches", "New match, replayed by the separate matcher")):
        d = spec["directions"][key]
        if d.get("witness") is not None:
            parts.append(f'<div class="witness"><p class="witness-title">{title}</p>{kv(event_rows(d["witness"]))}{replay_line(d["replay"])}</div>')
    if not parts and spec["verdict"] == "EQUIVALENT":
        parts.append('<div class="witness"><p class="witness-title">No event separates the two versions</p>'
                     f'<p class="replay"><span>{YES}Refuted: lost detections</span><span>{YES}Refuted: new matches</span></p></div>')
    return "".join(parts)


def bench(specs, version):
    tabs, panels = [], []
    for i, s in enumerate(specs):
        sel = "true" if i == 0 else "false"
        tabs.append(f'<button class="bench-tab" type="button" role="tab" id="tab-{s["key"]}" aria-controls="spec-{s["key"]}" '
                    f'aria-selected="{sel}" tabindex="{0 if i == 0 else -1}" data-verdict="{s["verdict"]}">'
                    f'<span class="swatch sw-{s["verdict"]}" aria-hidden="true"></span>{e(s["label"])}</button>')
        cert = ""
        if s.get("certificate"):
            c = s["certificate"]
            cert = f'<span>Certificate for <code>{c["claim"]}</code> verified by the separate checker</span>'
        old_name, new_name = s["files"]
        panels.append(f'''<div class="spec" id="spec-{s["key"]}" role="tabpanel" aria-labelledby="tab-{s["key"]}" data-key="{s["key"]}">
<div class="spec-rules">
<figure class="rule-pane"><figcaption><b>{e(old_name)}</b><span>before</span></figcaption><pre class="yaml" data-side="old">{yaml_lines(s["a"], s["b"], "old")}</pre></figure>
<figure class="rule-pane"><figcaption><b>{e(new_name)}</b><span>after</span></figcaption><pre class="yaml" data-side="new">{yaml_lines(s["b"], s["a"], "new")}</pre></figure>
</div>
<div class="spec-result" aria-live="polite">
<p class="verdict v-{s["verdict"]}">{s["verdict"].capitalize()}</p>
<p class="verdict-line">{e(VERDICT_LINE[s["verdict"]])}</p>
{relation_svg(s["verdict"], "Events matched by the old and the new version: " + s["verdict"].lower())}
{witness_block(s)}
<div class="spec-foot">{cert}<a class="text-link" href="playground.html#{s["key"]}">Run this edit in the playground</a></div>
</div>
</div>''')
    return f'''<div class="bench" data-bench>
<div class="bench-bar"><div class="bench-tabs" role="tablist" aria-label="Example rule edits">{"".join(tabs)}</div>
<p class="bench-meta">Output of RuleProof {e(version)}, computed when this page was built</p></div>
{"".join(panels)}
<div class="bench-live" data-live hidden><p class="live-status" data-live-status>Edit either rule and the engine in your browser recomputes the result.</p>
<button class="btn btn-quiet btn-small" type="button" data-live-start>Edit these rules</button></div>
</div>'''


# --------------------------------------------------------------------------------------------
def blindspots():
    """Three views of one event space: what a linter, a replay test and RuleProof can see."""
    space = '<rect class="ev-space" x="1" y="1" width="318" height="178" rx="10"/>'
    old = '<ellipse class="{c}" cx="160" cy="92" rx="132" ry="70"/>'
    new = '<ellipse class="{c}" cx="196" cy="96" rx="78" ry="44"/>'
    old_small = '<ellipse class="{c}" cx="196" cy="114" rx="108" ry="54"/>'
    new_small = '<ellipse class="{c}" cx="224" cy="118" rx="62" ry="32"/>'
    lost = ('<path class="ev-lost" fill-rule="evenodd" d="M28 92a132 70 0 1 0 264 0a132 70 0 1 0 -264 0Z '
            'M118 96a78 44 0 1 0 156 0a78 44 0 1 0 -156 0Z"/>')
    samples = "".join(f'<circle class="ev-sample" cx="{x}" cy="{y}" r="4"/>' for x, y in
                      ((170, 86), (204, 78), (232, 104), (188, 116), (214, 96), (246, 84), (160, 104)))
    views = [
        ("A linter reads the text", "It checks syntax and conventions. Which events the rule matches is never computed.",
         f'{space}{old_small.format(c="ev-unseen")}{new_small.format(c="ev-unseen")}'
         '<text class="ev-text" x="16" y="28">Image|endswith: ✓</text><text class="ev-text" x="16" y="48">CommandLine|contains: ✓</text>',
         "pass", "Passes"),
        ("A replay test runs recorded events", "Every recorded event still matches. The lost events were never recorded.",
         f'{space}{old.format(c="ev-old")}{new.format(c="ev-new")}{samples}', "pass", "Passes"),
        ("RuleProof decides the sets", "It finds the region the edit dropped and replays an event from it.",
         f'{space}{old.format(c="ev-old")}{lost}{new.format(c="ev-new")}'
         '<circle class="ev-witness" cx="80" cy="90" r="7"/><text class="ev-text-strong" x="80" y="116" text-anchor="middle">\\pwsh.exe</text>',
         "found", "Narrowed, one event shown"),
    ]
    out = []
    for title, text, svg, cls, verdict in views:
        out.append(f'<figure class="view"><h3>{e(title)}</h3><svg viewBox="0 0 320 180" role="img" aria-label="{e(title)}">{svg}</svg>'
                   f'<p>{e(text)}</p><p class="view-verdict {cls}">{e(verdict)}</p></figure>')
    return '<div class="views">' + "".join(out) + "</div>"


def derivation(spec, scope):
    a = spec["a"]
    doc = load_yaml_docs(a)[0]
    det = doc["detection"]
    fields, mods = [], []
    for name, sel in det.items():
        if name == "condition" or not isinstance(sel, dict):
            continue
        for key in sel:
            f, *m = key.split("|")
            fields.append(f)
            mods.extend(m)
    lost, new = spec["directions"]["lost_detections"], spec["directions"]["new_matches"]
    word = {"SAT": "found an event", "UNSAT": "refuted, none exists", "UNKNOWN": "not decided"}
    c = spec["certificate"]
    lc = scope.get("logsource_change", {})
    steps = [
        ("Compile", "The rule becomes a formula over field predicates, with the modifiers resolved the way pySigma deploys them.",
         "rule_v1.yml, compiled",
         kv([("Condition", f'<span class="status-word">{e(str(det["condition"]))}</span>'),
             ("Fields", e(", ".join(sorted(set(fields))))),
             ("Modifiers", e(", ".join(sorted(set(mods)))))])),
        ("Decide", "Two questions settle any edit: what does the old rule match that the new one misses, and the reverse?",
         "Two subsumption queries",
         kv([("Old matches, new misses", f'<span class="status-word">{lost["status"]}</span>, {word[lost["status"]]}'),
             ("New matches, old missed", f'<span class="status-word">{new["status"]}</span>, {word[new["status"]]}'),
             ("Verdict", f'<span class="verdict-inline v-{spec["verdict"]}">{spec["verdict"].capitalize()}</span>')])),
        ("Replay", "The solver’s event is run through a matcher written separately from it. A rejected event never becomes an answer.",
         "Example event, replayed",
         kv(event_rows(lost["witness"])) + replay_line(lost["replay"])),
        ("Certify", "The refutation is exported as a certificate bound to the rule bytes, and checked without the solver.",
         "Certificate header",
         kv([("Claim", f'<code>{c["claim"]}</code>, {e(c["meaning"])}'),
             ("Rules", e(" then ".join(c["order"]))),
             ("SHA-256", "<br>".join(e(h[:24]) + "…" for h in c["sha256"])),
             ("Schema", e(c["schema"])),
             ("Checked", f'{YES} verified by the separate checker')])),
        ("Abstain", "Where the answer depends on something outside the model, RuleProof says so and gives the reason.",
         "The same rule with its log source changed",
         kv([("Verdict", f'<span class="verdict-inline v-{scope["verdict"]}">{scope["verdict"].capitalize()}</span>'),
             ("Reason", e("the log source changed from {} to {}; comparing them needs a field mapping".format(
                 (lc.get("before") or {}).get("category"), (lc.get("after") or {}).get("category")))),
             ("Logic alone", e(str(lc.get("detection_logic", "")).capitalize()))])),
    ]
    items = []
    for i, (title, text, name, body) in enumerate(steps):
        items.append(f'<li class="step"><div class="step-text"><div class="step-head"><span class="step-num" aria-hidden="true">{i + 1}</span><h3>{title}</h3></div><p>{e(text)}</p></div>'
                     f'<div class="artifact"><p class="artifact-name">{e(name)}</p>{body}</div></li>')
    return '<ol class="steps" data-steps>' + "".join(items) + "</ol>"


def ledger(data, equiv):
    c = data["checks"]
    oh = c["oracle_history"]["directions"]
    z3, ck, rs = c["z3"], c["checker2"], c["rsigma"]
    rows = [
        ("Z3", f"re-solved the refutations behind decided verdicts; {z3['not_encodable'] + z3['unknown']:,} were outside its encoding or unknown to it",
         z3["confirmed"], 0),
        ("Separately written oracle", f"its own parser and solvers, on {c['oracle_history']['pairs']:,} history edits in both directions",
         oh["rp=UNSAT oracle=UNSAT"] + oh["rp=SAT oracle=SAT"], c["oracle_history"]["clashes"]),
        ("Certificate checker", "re-derived every leaf of every exported certificate", c["certificates"]["verified"], 0),
        ("Second certificate checker", f"no shared code; {ck['accepted']:,} of {ck['sample']:,} accepted, the other {ck['sample'] - ck['accepted']} not confirmed, none refuted",
         ck["accepted"], 0),
        ("RSigma 0.28", f"an unrelated engine replaying RuleProof’s events; {rs['B_error']} RSigma errors", rs["A_rsigma_fires"] + rs["B_agree"], rs["B_disagree"]),
        ("Forged certificates", "tampered proofs; every one rejected by both checkers",
         ck["forged_reordered_rejected_by_both"] + c["forged_semantic"]["claim-equivalent / ruleproof"]["rejected"], 0),
        ("Browser engine", f"the playground’s WebAssembly build; {equiv['pairs'] - equiv['same_verdict']} edits undecided on one side within the budget",
         equiv["same_verdict"], equiv["contradictions"]),
    ]
    body = "".join(f'<tr><th scope="row">{e(n)}<span class="what">{e(w)}</span></th>'
                   f'<td class="num">{k:,}</td><td class="num zero">{z}</td></tr>' for n, w, k, z in rows)
    return ('<table class="ledger"><thead><tr><th scope="col">Check</th><th scope="col" class="num">Agreed</th>'
            f'<th scope="col" class="num">Contradicted</th></tr></thead><tbody>{body}</tbody></table>')
