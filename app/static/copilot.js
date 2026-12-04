"use strict";
const form = document.getElementById("question-form");
const statusEl = document.getElementById("status");
const rows = document.getElementById("results");
const answer = document.getElementById("answer");
const scope = document.getElementById("scope");
const actions = {urgent:"Review unresolved urgent requests and available technician capacity.",cost:"Review cost drivers and repair history before drawing conclusions.",backlog:"Review request age and staffing before reallocating work."};
if (document.body.dataset.mode === "static") document.getElementById("source-field").hidden = true;
form.addEventListener("submit", async event => {
  event.preventDefault();
  const typed = document.getElementById("free-question").value.trim();
  const topic = typed ? window.routeQuestion(typed) : document.getElementById("topic").value;
  if (!topic) {statusEl.textContent = "That question is outside the supported scope. Try urgent work orders, recorded costs or backlog across all properties and dates."; rows.replaceChildren(); answer.textContent = ""; scope.textContent = ""; return;}
  const button = form.querySelector("button");
  button.disabled = true; statusEl.textContent = "Analyzing…"; rows.replaceChildren(); answer.textContent = ""; scope.textContent = "";
  try {
    const demo = document.body.dataset.mode === "static";
    const response = await fetch(demo ? "./evidence.json" : "/api/copilot/" + topic + "?source=" + encodeURIComponent(document.getElementById("source").value));
    if (!response.ok) { if (response.status === 503) {statusEl.textContent = "Gold source unavailable. Publish a snapshot and install MCP dependencies, or choose Operational snapshot."; return;} throw new Error("Request failed"); }
    const data = await response.json();
    const result = demo ? {report:data[topic],mode:"analytics"} : data;
    const r = result.report;
    const format = value => r.metric === "cost_cents" ? new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"}).format(value/100) : String(value);
    statusEl.textContent = r.question + " Portfolio total: " + format(r.total);
    scope.textContent = r.records + " records · " + r.scope + " · " + r.source + " · " + (demo ? "fixed synthetic export; edits not included" : "server snapshot") + (r.published_at ? " · Published " + r.published_at + " · Source SHA-256 " + r.source_sha256.slice(0,12) : "");
    for (const p of r.properties) {
      const tr = document.createElement("tr");
      for (const value of [p.property_id,format(p[r.metric])]) { const td = document.createElement("td"); td.textContent = value; tr.append(td); }
      rows.append(tr);
    }
    answer.textContent = result.mode === "local-llm" ? "Model interpretation (verify against evidence): " + result.answer : "Rule-based next step: " + actions[topic] + (result.warning ? " " + result.warning : "");
  } catch (_) { statusEl.textContent = "Unable to load evidence. Please try again."; }
  finally { button.disabled = false; }
});
