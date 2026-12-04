const test = require("node:test");
const assert = require("node:assert/strict");
const {routeQuestion} = require("../app/static/question-router.js");
test("supported natural-language questions", () => {
  assert.equal(routeQuestion("Which properties need urgent attention?"), "urgent");
  assert.equal(routeQuestion("Where is maintenance spending highest?"), "cost");
  assert.equal(routeQuestion("Which properties have the most open requests?"), "backlog");
  assert.equal(routeQuestion("Show urgent open work orders"), "urgent");
});
test("reject unsupported scope, ambiguity and metrics", () => {
  for (const q of ["Why did spending increase?", "Costs last month", "Costs at P-01", "Urgent and costs", "Lowest costs", "Who are the residents?", "Backlog without urgent requests", "Average costs", "Top 3 costs", ""]) assert.equal(routeQuestion(q), null, q);
});
