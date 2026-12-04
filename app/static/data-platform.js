"use strict";
(async () => {
  const status = document.getElementById("platform-status");
  const list = document.getElementById("platform-metrics");
  const add = (key, value) => {const dt = document.createElement("dt"); const dd = document.createElement("dd"); dt.textContent = key; dd.textContent = String(value); list.append(dt, dd);};
  try {
    const demo = document.body.dataset.mode === "static";
    const res = await fetch(demo ? "../copilot/evidence.json" : "/api/data-platform");
    if (!res.ok) throw new Error("unavailable");
    const d = await res.json();
    if (demo) {
      status.textContent = "Static operational export — no Spark job executed in GitHub Pages.";
      add("Exported records", d.urgent.records); add("Scope", d.urgent.scope);
    } else {
      status.textContent = d.available ? "Published Gold manifest passed serving validation." : "No valid Gold publication available.";
      if (d.available) {add("Validated orders", d.validated_orders); add("Gold aggregate rows", d.aggregate_rows); add("Published at", d.published_at); add("Source SHA-256", d.source_sha256); add("Grain", d.grain);}
    }
  } catch (_) {status.textContent = "Dataset status unavailable.";}
})();
