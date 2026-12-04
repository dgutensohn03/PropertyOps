"use strict";
const form = document.getElementById("question-form");
const status = document.getElementById("status");
const rows = document.getElementById("results");
const answer = document.getElementById("answer");
const scope = document.getElementById("scope");
const actions = {urgent:"Review unresolved urgent requests and available technician capacity.",cost:"Review cost drivers and repair history before drawing conclusions.",backlog:"Review request age and staffing before reallocating work."};
form.addEventListener("submit", async event => {
  event.preventDefault();
  const topic = document.getElementById("topic").value;
  const button = form.querySelector("button");
  button.disabled = true; status.textContent = "Analyzing…"; rows.replaceChildren(); answer.textContent = ""; scope.textContent = "";
  try {
    const demo = document.body.dataset.mode === "static";
    const response = await fetch(demo ? "./evidence.json" : "/api/copilot/" + topic);
    if (!response.ok) throw new Error("Request failed");
    const data = await response.json();
    const result = demo ? {report:data[topic],mode:"analytics"} : data;
    const r = result.report;
    const format = value => r.metric === "cost_cents" ? new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"}).format(value/100) : String(value);
    status.textContent = r.question + " Portfolio total: " + format(r.total);
    scope.textContent = r.records + " records · " + r.scope + " · " + r.source + " · " + (demo ? "fixed synthetic export; edits not included" : "server snapshot");
    for (const p of r.properties) {
      const tr = document.createElement("tr");
      for (const value of [p.property_id,format(p[r.metric])]) { const td = document.createElement("td"); td.textContent = value; tr.append(td); }
      rows.append(tr);
    }
    answer.textContent = result.mode === "local-llm" ? "Model interpretation (verify against evidence): " + result.answer : "Rule-based next step: " + actions[topic] + (result.warning ? " " + result.warning : "");
  } catch (_) { status.textContent = "Unable to load evidence. Please try again."; }
  finally { button.disabled = false; }
});
