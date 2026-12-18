const { test } = require("node:test");
const assert = require("node:assert/strict");
const { matchesProblem, readFilters } = require("../docs/assets/site.js");

test("search combines every word with the selected state", () => {
  const card = { search: "Iterated clique graphs arxiv-2205.09237.R1.H1", status: "preparing" };
  assert.equal(matchesProblem(card, "  CLIQUE H1 ", "preparing"), true);
  assert.equal(matchesProblem(card, "clique missing", "all"), false);
  assert.equal(matchesProblem(card, "clique", "paused"), false);
  assert.equal(matchesProblem(card, " \t ", "all"), true);
});

test("shareable filters restore safely, including unknown state and encoded query", () => {
  assert.deepEqual(readFilters("?q=clique+H1&state=preparing&view=list"), { query: "clique H1", state: "preparing", view: "list" });
  assert.deepEqual(readFilters("?state=solved&view=other"), { query: "", state: "all", view: "board" });
  assert.deepEqual(readFilters("?q=%3Cscript%3E"), { query: "<script>", state: "all", view: "list" });
  assert.deepEqual(readFilters("?q=clique&state=paused&view=board"), { query: "clique", state: "paused", view: "board" });
});
