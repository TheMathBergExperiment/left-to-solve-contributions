(function () {
  "use strict";

  function matchesProblem(card, query, state) {
    const words = query.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const content = card.search.toLocaleLowerCase();
    return (state === "all" || card.status === state) && words.every(word => content.includes(word));
  }

  function readFilters(search) {
    const params = new URLSearchParams(search);
    const state = params.get("state");
    const query = params.get("q") || "";
    const validState = ["preparing", "paused", "accepted"].includes(state) ? state : "all";
    const requestedView = params.get("view");
    return {
      query,
      state: validState,
      view: requestedView === "board" ? "board" : requestedView === "list" || query || validState !== "all" ? "list" : "board"
    };
  }

  if (typeof module !== "undefined" && module.exports) {
    module.exports = { matchesProblem, readFilters };
  }
  if (typeof document === "undefined") return;

  for (const browser of document.querySelectorAll("[data-problem-browser]")) {
    const controls = browser.querySelector("[data-filter-controls]");
    const query = controls.querySelector("[name=q]");
    const state = controls.querySelector("[name=state]");
    const result = controls.querySelector("[data-result-count]");
    const cards = [...browser.querySelectorAll(".problem-card")];
    const empty = browser.querySelector("[data-empty]");
    const views = [...browser.querySelectorAll("[data-view]")];
    const board = browser.querySelector("[data-board-view]");
    const list = browser.querySelector("[data-list-view]");
    let view = "board";

    function update(save) {
      let count = 0;
      for (const card of cards) {
        card.hidden = !matchesProblem(card.dataset, query.value, state.value);
        if (!card.hidden) count++;
      }
      result.textContent = `${count} of ${cards.length} problems shown`;
      empty.hidden = count !== 0;
      if (board && list) {
        board.hidden = view !== "board";
        list.hidden = view !== "list";
        for (const button of views) button.setAttribute("aria-pressed", String(button.dataset.view === view));
      }
      if (save) {
        const url = new URL(location.href);
        for (const [key, value] of [["q", query.value.trim()], ["state", state.value === "all" ? "" : state.value], ["view", board ? view : ""]]) {
          if (value) url.searchParams.set(key, value);
          else url.searchParams.delete(key);
        }
        history.replaceState(null, "", url);
      }
    }

    function restore() {
      const filters = readFilters(location.search);
      query.value = filters.query;
      state.value = filters.state;
      view = filters.view;
      update(false);
    }

    query.addEventListener("input", () => update(true));
    state.addEventListener("change", () => update(true));
    controls.querySelector("[data-reset]").addEventListener("click", () => {
      query.value = "";
      state.value = "all";
      update(true);
      query.focus();
    });
    for (const button of views) {
      button.addEventListener("click", () => {
        view = button.dataset.view;
        update(true);
      });
    }
    restore();
    controls.hidden = false;
    if (views.length) browser.querySelector("[data-view-controls]").hidden = false;
    window.addEventListener("popstate", restore);
  }

  const expand = document.querySelector("[data-expand-sources]");
  if (expand) {
    const details = [...document.querySelectorAll("[data-source-details]")];
    function label() {
      expand.textContent = details.every(detail => detail.open) ? "Collapse all source links" : "Expand all source links";
    }
    expand.hidden = false;
    expand.addEventListener("click", () => {
      const open = !details.every(detail => detail.open);
      for (const detail of details) detail.open = open;
      label();
    });
    for (const detail of details) detail.addEventListener("toggle", label);
  }
})();
