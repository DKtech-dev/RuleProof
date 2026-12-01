// RuleProof playground: the page side. The analysis runs in engine-worker.js; this file manages
// the editors, the worker's lifetime and the rendering of results. Every value that comes from a
// rule or from the engine is inserted as text (textContent), never as markup.
"use strict";
(function () {
  const HARD_LIMIT_MS = 12000;     // the engine's own budget is 5 s; past this the worker is replaced
  const MAX_BYTES = 64 * 1024;
  const $ = (id) => document.getElementById(id);
  const ui = {
    pill: $("engine-pill"), state: $("engine-state"), example: $("example"),
    a: $("rule-a"), b: $("rule-b"), countA: $("count-a"), countB: $("count-b"), labelA: $("label-a"),
    editors: $("editors"), editorB: $("editor-b"), run: $("run"), status: $("status"), result: $("result"),
  };
  const enc = new TextEncoder();
  let examples = [];
  let worker = null, engineInfo = null, seq = 0, pending = new Map(), booting = null;
  let mode = "diff";

  // ---- small DOM helpers (text only) -------------------------------------------------------
  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === "class") node.className = v;
      else if (k === "text") node.textContent = v;
      else node.setAttribute(k, v === true ? "" : v);
    }
    for (const c of children.flat()) if (c != null) node.append(c instanceof Node ? c : document.createTextNode(String(c)));
    return node;
  }
  function bytes(text) { return enc.encode(text).length; }
  function kib(n) { return n < 1024 ? n + " B" : (n / 1024).toFixed(1) + " KiB"; }

  // ---- engine lifetime ----------------------------------------------------------------------
  function setPill(cls, text) {
    ui.pill.className = "engine-pill" + (cls ? " " + cls : "");
    ui.state.textContent = text;
  }
  function spawn() {
    worker = new Worker("assets/engine-worker.js");
    worker.onmessage = (e) => {
      const msg = e.data, entry = pending.get(msg.id);
      if (!entry) return;
      pending.delete(msg.id);
      clearTimeout(entry.timer);
      msg.ok ? entry.resolve(msg) : entry.reject(new Error(msg.error));
    };
    worker.onerror = (e) => {
      e.preventDefault();
      for (const entry of pending.values()) { clearTimeout(entry.timer); entry.reject(new Error("the engine stopped unexpectedly" + (e.message ? ": " + e.message : ""))); }
      pending.clear();
    };
  }
  function request(payload, limit) {
    return new Promise((resolve, reject) => {
      const id = ++seq;
      const timer = limit ? setTimeout(() => {
        pending.delete(id);
        restart();
        reject(new Error("stopped after " + limit / 1000 + " s; the engine was restarted"));
      }, limit) : null;
      pending.set(id, { resolve, reject, timer });
      worker.postMessage(Object.assign({ id }, payload));
    });
  }
  function boot() {
    if (booting) return booting;
    if (!worker) spawn();
    const t0 = performance.now();
    setPill("busy", "Loading engine…");
    booting = request({ type: "init" }, 0).then((msg) => {
      engineInfo = Object.assign({}, msg.info, { manifest: msg.manifest });
      const s = ((performance.now() - t0) / 1000).toFixed(1);
      setPill("ready", "RuleProof " + engineInfo.version + " · ready in " + s + " s");
      return engineInfo;
    }, (err) => {
      booting = null;
      setPill("failed", "Engine failed to load");
      throw err;
    });
    return booting;
  }
  function restart() {
    if (worker) worker.terminate();
    worker = null; booting = null; engineInfo = null;
    for (const entry of pending.values()) clearTimeout(entry.timer);
    pending.clear();
    boot().catch(() => {});
  }

  // ---- editors and examples -----------------------------------------------------------------
  function updateCounts() {
    for (const [area, out] of [[ui.a, ui.countA], [ui.b, ui.countB]]) {
      const n = bytes(area.value);
      out.textContent = kib(n) + (n > MAX_BYTES ? " · over the 64 KiB limit" : "");
      out.classList.toggle("over", n > MAX_BYTES);
    }
  }
  function setMode(next) {
    mode = next;
    ui.editors.classList.toggle("single", mode === "check");
    ui.editorB.hidden = mode === "check";
    ui.labelA.textContent = mode === "check" ? "Rule" : "Old version";
    ui.run.textContent = mode === "check" ? "Check rule" : "Compare";
    fillExamples();
  }
  function fillExamples() {
    ui.example.replaceChildren(...examples.filter((x) => x.mode === mode)
      .map((x, i) => el("option", { value: x.key, selected: i === 0, text: x.label })));
    loadExample(ui.example.value);
  }
  function loadExample(key) {
    const x = examples.find((e) => e.key === key);
    if (!x) return;
    ui.a.value = x.a;
    if (x.b != null) ui.b.value = x.b;
    updateCounts();
    ui.result.replaceChildren();
    ui.status.textContent = x.note || "";
    ui.status.classList.remove("error");
  }

  // ---- rendering ----------------------------------------------------------------------------
  const VERDICT_TEXT = {
    EQUIVALENT: "Both versions match exactly the same events. Proved in both directions; no example event exists for either.",
    BROADENED: "The new version matches every event the old one matched, and more. No detection was lost.",
    NARROWED: "The new version matches only events the old one matched, and not all of them. Detections were lost.",
    CHANGED: "Each version matches events the other does not: detections were lost and new matches were added.",
    UNDETERMINED: "At least one direction could not be decided within the budget or the supported fragment. RuleProof does not guess.",
  };
  function eventTable(witness, caption) {
    const keys = Object.keys(witness).sort();
    const body = keys.length
      ? keys.map((k) => el("tr", {}, el("td", { text: k }), el("td", { text: JSON.stringify(witness[k]) })))
      : [el("tr", {}, el("td", { colspan: "2", text: "(an event with no fields)" }))];
    return el("table", { class: "event" }, el("caption", { text: caption }), el("tbody", {}, body));
  }
  function direction(title, r, found, none) {
    const box = el("div", { class: "direction" }, el("h3", { text: title }));
    if (r.status === "SAT") {
      box.append(el("p", {}, el("span", { class: "state", text: "Found. " }), found));
      box.append(eventTable(r.witness || {}, "Example event, replayed by the separate matcher" + (r.witness_confirmed ? " ✓" : "")));
    } else if (r.status === "UNSAT") {
      box.append(el("p", {}, el("span", { class: "state", text: "None. " }), none));
    } else {
      box.append(el("p", {}, el("span", { class: "state", text: "Undetermined. " }),
        (r.reasons && r.reasons.length ? r.reasons.join("; ") : "no reason reported")));
    }
    return box;
  }
  function renderDiff(out, a, b) {
    const v = out.verdict;
    const frag = [];
    frag.push(el("div", { class: "verdict-row" },
      el("span", { class: "verdict v-" + v, text: v }),
      el("span", { class: "verdict-text", text: VERDICT_TEXT[v] || "" })));
    if (out.logsource_change) {
      const lc = out.logsource_change;
      frag.push(el("p", { class: "note" }, "The log source changed (" + JSON.stringify(lc.before) + " → " + JSON.stringify(lc.after) +
        "). Comparing different log sources needs a field mapping, so the overall verdict stays undetermined. Ignoring the log source, the detection logic is " +
        lc.detection_logic + "."));
    }
    const fires = out.fires || {};
    for (const [k, name] of [["old", "old"], ["new", "new"]]) {
      if (fires[k] === "UNSAT") frag.push(el("p", { class: "note warn" }, "The " + name + " version can never fire: no event satisfies its condition."));
    }
    frag.push(el("div", { class: "directions" },
      direction("Lost detections", out.lost_detections,
        "An event the old version matches and the new one does not.",
        "Proved: every event the old version matches, the new one matches too."),
      direction("New matches", out.new_matches,
        "An event the new version matches and the old one did not.",
        "Proved: the new version matches nothing the old one did not.")));
    const claim = { EQUIVALENT: ["equivalent", [["old.yml", a], ["new.yml", b]], "the two versions match the same events"],
                    BROADENED: ["subsumes", [["old.yml", a], ["new.yml", b]], "every match of the old version is a match of the new one"],
                    NARROWED: ["subsumes", [["new.yml", b], ["old.yml", a]], "every match of the new version is a match of the old one"] }[v];
    if (claim) frag.push(proofBlock(claim[0], claim[1], claim[2]));
    return frag;
  }
  const REDUNDANCY = {
    both: "never affects whether the rule matches",
    true: "is implied by the rest of the condition: replacing it with true changes nothing",
    false: "is covered by the rest of the condition: replacing it with false changes nothing",
  };
  function renderCheck(out, a) {
    const r = out.rule_satisfiable || {};
    const frag = [];
    const word = r.status === "SAT" ? "CAN FIRE" : r.status === "UNSAT" ? "NEVER FIRES" : "UNDETERMINED";
    const cls = r.status === "SAT" ? "v-BROADENED" : r.status === "UNSAT" ? "v-NARROWED" : "v-UNDETERMINED";
    const text = r.status === "SAT" ? "At least one event matches this rule; the example below was replayed by the separate matcher."
      : r.status === "UNSAT" ? "Proved: no event can satisfy this rule's condition. The rule is dead."
      : "Not decided: " + ((r.reasons || []).join("; ") || "no reason reported");
    frag.push(el("div", { class: "verdict-row" }, el("span", { class: "verdict " + cls, text: word }), el("span", { class: "verdict-text", text })));
    if (out.error) frag.push(el("p", { class: "note warn", text: out.error }));
    if (r.witness) frag.push(el("div", { class: "directions one" }, el("div", { class: "direction" }, eventTable(r.witness, "Example event that fires the rule ✓"))));
    const findings = [];
    for (const name of out.unsatisfiable_identifiers || []) findings.push(el("li", {}, el("code", { text: name }), " can never match any event."));
    for (const [name, how] of Object.entries(out.redundant_identifiers || {})) findings.push(el("li", {}, el("code", { text: name }), " " + (REDUNDANCY[how] || how) + "."));
    for (const [name, why] of Object.entries(out.undetermined_identifiers || {})) findings.push(el("li", {}, el("code", { text: name }), " was not decided: " + [].concat(why).join("; ") + "."));
    if (r.status === "SAT") {
      frag.push(el("h3", { class: "findings-title", text: findings.length ? "Selections" : "Selections: no findings" }));
      if (findings.length) frag.push(el("ul", { class: "findings" }, findings));
      if (out.redundancy_incomplete) frag.push(el("p", { class: "muted", text: "The redundancy search ran out of time for some selections; only proven findings are listed." }));
    }
    if (r.status === "UNSAT") frag.push(proofBlock("unsat", [["rule.yml", a]], "no event matches the rule"));
    return frag;
  }

  // ---- certificates -------------------------------------------------------------------------
  function download(name, text, type) {
    const url = URL.createObjectURL(new Blob([text], { type: type || "application/octet-stream" }));
    const link = el("a", { href: url, download: name });
    document.body.append(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }
  function proofBlock(claim, rules, meaning) {
    const box = el("div", { class: "proof" });
    const button = el("button", { class: "button", type: "button", text: "Export a certificate" });
    const info = el("p", { class: "proof-text" }, "Claim ", el("code", { text: claim }), ": " + meaning + ". The certificate is checked by RuleProof's separate checker, which does not use the solver.");
    box.append(info, button);
    button.addEventListener("click", async () => {
      button.disabled = true;
      button.textContent = "Certifying…";
      try {
        const msg = await request({ type: "certify", claim, rules }, HARD_LIMIT_MS + 8000);
        const out = JSON.parse(msg.result);
        button.remove();
        if (!out.certified) {
          box.append(el("p", {}, el("span", { class: "bad", text: "No certificate. " }), out.reason));
          return;
        }
        const files = rules.map((r) => r[0]);
        box.append(el("p", {}, out.verified ? el("span", { class: "ok", text: "Verified by the separate checker. " }) : el("span", { class: "bad", text: "Rejected by the checker: " + out.reason + " " }),
          "Schema " + (out.header ? out.header.schema : "") + ", bound to the SHA-256 of each rule file."));
        const actions = el("div", { class: "actions" });
        const dl = (label, name, text, type) => { const b = el("button", { class: "button", type: "button", text: label }); b.addEventListener("click", () => download(name, text, type)); return b; };
        actions.append(dl("certificate.json", "certificate.json", out.certificate + "\n", "application/json"));
        for (const [name, text] of rules) actions.append(dl(name, name, text, "application/yaml"));
        box.append(actions);
        box.append(el("pre", {}, el("code", { text: "ruleproof verify certificate.json " + files.join(" ") + " --claim " + claim })));
        box.append(el("p", { class: "muted", text: "Certificates record the Unicode version of the runtime that made them (" + (engineInfo ? engineInfo.unicode : "?") +
          " here). A checker on a Python with a different Unicode database rejects the certificate instead of guessing; Python 3.12 uses the same version as this page." }));
      } catch (err) {
        button.disabled = false;
        button.textContent = "Export a certificate";
        box.append(el("p", { class: "bad", text: String(err.message || err) }));
      }
    });
    return box;
  }

  // ---- run ----------------------------------------------------------------------------------
  async function run() {
    const a = ui.a.value, b = ui.b.value;
    if (bytes(a) > MAX_BYTES || (mode === "diff" && bytes(b) > MAX_BYTES)) {
      ui.status.textContent = "Each rule must be at most 64 KiB.";
      ui.status.classList.add("error");
      return;
    }
    ui.run.disabled = true;
    ui.status.classList.remove("error");
    ui.status.replaceChildren(el("span", { class: "bar", "aria-hidden": "true" }, el("span")), engineInfo ? " Analysing…" : " Loading the engine, then analysing…");
    try {
      await boot();
      setPill("busy", "Analysing…");
      const t0 = performance.now();
      const msg = await request(mode === "diff" ? { type: "diff", a, b } : { type: "check", a }, HARD_LIMIT_MS);
      const out = JSON.parse(msg.result);
      const ms = performance.now() - t0;
      const card = el("section", { class: "result", "aria-label": "Result" });
      card.append(...(mode === "diff" ? renderDiff(out, a, b) : renderCheck(out, a)));
      const save = el("button", { class: "linkish", type: "button", text: "Download the result as JSON" });
      save.addEventListener("click", () => download("ruleproof-" + mode + ".json", JSON.stringify(out, null, 1) + "\n", "application/json"));
      const m = engineInfo.manifest || {};
      card.append(el("div", { class: "engine-meta" },
        "RuleProof " + engineInfo.version + " · Python " + engineInfo.python + " (Pyodide " + (m.pyodide || "?") + ") · Unicode " + engineInfo.unicode +
        " · wheel sha256 " + String(m.sha256 || "").slice(0, 16) + "… verified · " + (ms / 1000).toFixed(2) + " s · ", save));
      ui.result.replaceChildren(card);
      requestAnimationFrame(() => card.classList.add("fresh"));
      ui.status.textContent = "";
      setPill("ready", "RuleProof " + engineInfo.version + " · ready");
    } catch (err) {
      ui.status.textContent = String(err.message || err);
      ui.status.classList.add("error");
      if (engineInfo) setPill("ready", "RuleProof " + engineInfo.version + " · ready");
    } finally {
      ui.run.disabled = false;
    }
  }

  // ---- wiring -------------------------------------------------------------------------------
  document.querySelectorAll('input[name="mode"]').forEach((r) => r.addEventListener("change", () => setMode(r.value)));
  ui.example.addEventListener("change", () => loadExample(ui.example.value));
  ui.a.addEventListener("input", updateCounts);
  ui.b.addEventListener("input", updateCounts);
  ui.run.addEventListener("click", run);
  for (const area of [ui.a, ui.b]) area.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); run(); }
  });

  fetch("assets/examples.json").then((r) => r.json()).then((list) => {
    examples = list;
    const checked = document.querySelector('input[name="mode"]:checked');
    setMode(checked ? checked.value : "diff");
  }).catch(() => { ui.status.textContent = "Examples could not be loaded; paste your own rules."; });

  // Start loading the engine once the page is idle, so the first analysis is quick.
  const idle = window.requestIdleCallback || ((f) => setTimeout(f, 600));
  idle(() => boot().catch((err) => { ui.status.textContent = String(err.message || err); ui.status.classList.add("error"); }));
})();
