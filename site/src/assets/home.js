// Home page enhancements. Everything they touch is already on the page as static HTML, computed
// by the release engine at build time; without this script it all stays readable.
"use strict";
(function () {
  // ---- the proof bench: tabs ---------------------------------------------------------------
  const bench = document.querySelector("[data-bench]");
  if (bench) {
    let editing = null;
    const tabs = [...bench.querySelectorAll('[role="tab"]')];
    const panels = tabs.map((t) => document.getElementById(t.getAttribute("aria-controls")));
    function select(i, focus) {
      tabs.forEach((t, j) => {
        const on = i === j;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        panels[j].hidden = !on;
      });
      if (focus) tabs[i].focus();
      stopEditing();
    }
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => select(i));
      t.addEventListener("keydown", (e) => {
        const k = { ArrowRight: 1, ArrowLeft: -1, Home: -i, End: tabs.length - 1 - i }[e.key];
        if (k === undefined) return;
        e.preventDefault();
        select((i + k + tabs.length) % tabs.length, true);
      });
    });
    select(0);

    // ---- live editing: the bench recomputes with the engine running in this browser ----------
    const live = bench.querySelector("[data-live]");
    const status = bench.querySelector("[data-live-status]");
    const start = bench.querySelector("[data-live-start]");
    live.hidden = false;
    let worker = null, ready = null, seq = 0, timer = null;
    const waiters = new Map();
    function engine() {
      if (ready) return ready;
      worker = new Worker("assets/engine-worker.js");
      worker.onmessage = (e) => { const w = waiters.get(e.data.id); if (w) { waiters.delete(e.data.id); e.data.ok ? w.resolve(e.data) : w.reject(new Error(e.data.error)); } };
      worker.onerror = (e) => { e.preventDefault(); for (const w of waiters.values()) w.reject(new Error("The engine stopped.")); waiters.clear(); ready = null; };
      ready = ask({ type: "init" });
      return ready;
    }
    function ask(msg) {
      return new Promise((resolve, reject) => { const id = ++seq; waiters.set(id, { resolve, reject }); worker.postMessage(Object.assign({ id }, msg)); });
    }
    function say(text, error) { status.textContent = text; status.classList.toggle("error", !!error); }

    function stopEditing() {
      if (!editing) return;
      editing.areas.forEach((area, i) => { area.replaceWith(editing.pres[i]); });
      editing.result.replaceWith(editing.original);
      editing = null;
      start.textContent = "Edit these rules";
      say("Edit either rule and the engine in your browser recomputes the result.");
    }
    function startEditing() {
      const panel = panels.find((p) => !p.hidden);
      const pres = [...panel.querySelectorAll("pre.yaml")];
      const areas = pres.map((pre) => {
        const area = document.createElement("textarea");
        area.className = "bench-editor";
        area.spellcheck = false;
        area.setAttribute("autocapitalize", "off");
        area.setAttribute("aria-label", pre.dataset.side === "old" ? "Rule before the edit" : "Rule after the edit");
        area.value = [...pre.querySelectorAll(".ln")].map((l) => l.textContent.replace(/^ $/, "")).join("\n") + "\n";
        pre.replaceWith(area);
        area.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(recompute, 450); });
        return area;
      });
      const original = panel.querySelector(".spec-result");
      const result = original.cloneNode(true);
      original.replaceWith(result);
      editing = { panel, pres, areas, original, result };
      start.textContent = "Restore the example";
      say("Loading the engine in your browser (about 14 MB, once)…");
      engine().then(() => { say("Engine ready. Edit either rule."); recompute(); }, (err) => say(String(err.message || err), true));
      areas[1].focus();
    }
    async function recompute() {
      if (!editing) return;
      const [a, b] = editing.areas.map((x) => x.value);
      say("Analysing…");
      try {
        await engine();
        const t0 = performance.now();
        const msg = await ask({ type: "diff", a, b });
        if (!editing) return;
        const out = JSON.parse(msg.result);
        paint(editing.result, out);
        say("Recomputed in your browser in " + ((performance.now() - t0) / 1000).toFixed(2) + " s by RuleProof " + (await ready).info.version + ".");
      } catch (err) {
        say(String(err.message || err).split("\n").pop(), true);
      }
    }
    const LINE = {
      EQUIVALENT: "Both versions match exactly the same events. Refuted in both directions.",
      BROADENED: "The new version matches every event the old one did, and more. Nothing was lost.",
      NARROWED: "The new version matches only events the old one matched, and not all of them.",
      CHANGED: "Each version matches events the other does not: detections lost and matches added.",
      UNDETERMINED: "At least one direction was not decided. RuleProof reports why instead of guessing.",
    };
    function paint(box, out) {
      const v = out.verdict;
      const verdict = box.querySelector(".verdict");
      verdict.className = "verdict v-" + v;
      verdict.textContent = v.charAt(0) + v.slice(1).toLowerCase();
      box.querySelector(".verdict-line").textContent = LINE[v] || "";
      const svgHolder = document.createElement("div");
      svgHolder.innerHTML = window.RuleProofRelation ? window.RuleProofRelation.markup(v) : "";
      const old = box.querySelector(".relation");
      if (old && svgHolder.firstChild) old.replaceWith(svgHolder.firstChild);
      box.querySelectorAll(".witness").forEach((w) => w.remove());
      const foot = box.querySelector(".spec-foot");
      for (const [key, name] of [["lost_detections", "Lost detection, confirmed by the separate matcher"], ["new_matches", "New match, confirmed by the separate matcher"]]) {
        const r = out[key] || {};
        if (!r.witness) continue;
        const w = document.createElement("div");
        w.className = "witness";
        const t = document.createElement("p"); t.className = "witness-title"; t.textContent = name;
        const table = document.createElement("table"); table.className = "kv";
        const body = document.createElement("tbody");
        for (const k of Object.keys(r.witness).sort()) {
          const tr = document.createElement("tr");
          const a = document.createElement("td"); a.textContent = k;
          const b = document.createElement("td"); b.textContent = JSON.stringify(r.witness[k]);
          tr.append(a, b); body.append(tr);
        }
        table.append(body); w.append(t, table);
        box.insertBefore(w, foot);
      }
      if (v === "UNDETERMINED") {
        const reasons = [].concat((out.lost_detections || {}).reasons || [], (out.new_matches || {}).reasons || []);
        const w = document.createElement("div"); w.className = "witness";
        const t = document.createElement("p"); t.className = "witness-title";
        t.textContent = out.logsource_change ? "The log source changed, so the scopes need a field mapping to compare." : "Why: " + (reasons.join("; ") || "no reason reported");
        w.append(t); box.insertBefore(w, foot);
      }
      const certNote = foot.querySelector("span");
      if (certNote) certNote.textContent = "Recomputed live; create a certificate in the playground";
    }
    start.addEventListener("click", () => (editing ? stopEditing() : startEditing()));
  }

  // ---- five steps: one artifact at a time on wide screens ----------------------------------
  const steps = document.querySelector("[data-steps]");
  if (steps) {
    steps.classList.add("stepped");
    const texts = [...steps.querySelectorAll(".step-text")];
    const arts = [...steps.querySelectorAll(".artifact")];
    texts.forEach((t, i) => {
      const h = t.querySelector("h3");
      const b = document.createElement("button");
      b.type = "button";
      b.className = "step-btn";
      b.textContent = h.textContent;
      b.setAttribute("aria-controls", "artifact-" + i);
      arts[i].id = "artifact-" + i;
      h.replaceChildren(b);
      b.addEventListener("click", () => show(i));
    });
    function show(i) {
      texts.forEach((t, j) => { t.classList.toggle("is-active", i === j); t.querySelector("button").setAttribute("aria-expanded", String(i === j)); });
      arts.forEach((a, j) => a.classList.toggle("is-active", i === j));
    }
    show(0);
  }
})();
