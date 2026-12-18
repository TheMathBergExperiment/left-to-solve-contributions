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
  assert.deepEqual(readFilters("?q=clique+H1&state=preparing&view=list"), { query: "clique H1", state: "preparing", category: "all", view: "list" });
  assert.deepEqual(readFilters("?state=solved&view=other"), { query: "", state: "all", category: "all", view: "board" });
  assert.deepEqual(readFilters("?q=%3Cscript%3E"), { query: "<script>", state: "all", category: "all", view: "list" });
  assert.deepEqual(readFilters("?q=clique&state=paused&view=board"), { query: "clique", state: "paused", category: "all", view: "board" });
});

test("categories match exactly and combine with search and state", () => {
  const card = { search: "Triangle helper checked", status: "preparing", categories: "source-review formal-checking" };
  assert.equal(matchesProblem(card, "helper", "preparing", "formal-checking"), true);
  assert.equal(matchesProblem(card, "helper", "paused", "formal-checking"), false);
  assert.equal(matchesProblem(card, "missing", "all", "formal-checking"), false);
  assert.equal(matchesProblem(card, "", "all", "formal"), false);
  assert.equal(matchesProblem(card, "", "all", "literature-review"), false);
  assert.equal(matchesProblem(card, "", "all", "all"), true);
});

test("category URLs select cards and reject unknown or unavailable categories", () => {
  const categories = ["source-review", "formal-checking"];
  assert.deepEqual(readFilters("?category=formal-checking", categories), { query: "", state: "all", category: "formal-checking", view: "list" });
  assert.equal(readFilters("?category=formal-checking&view=board", categories).view, "board");
  assert.equal(readFilters("?category=unknown", categories).category, "all");
  assert.equal(readFilters("?category=literature-review", categories).category, "all");
});
