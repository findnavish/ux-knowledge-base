"use strict";

(() => {
  const filters = document.querySelector("[data-filters]");
  if (!filters) return;

  const search = document.querySelector("#search");
  const topic = document.querySelector("#topic");
  const cards = [...document.querySelectorAll("[data-note]")].map((element) => ({
    element,
    text: element.dataset.search.toLocaleLowerCase(),
    tags: JSON.parse(element.dataset.tags),
  }));
  const count = document.querySelector("#result-count");
  const empty = document.querySelector("#empty-state");

  function update() {
    const terms = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let visible = 0;
    for (const card of cards) {
      const matches = terms.every((term) => card.text.includes(term))
        && (!topic.value || card.tags.includes(topic.value));
      card.element.hidden = !matches;
      if (matches) visible += 1;
    }
    count.textContent = `${visible} ${visible === 1 ? "note" : "notes"} ${terms.length || topic.value ? "found" : "in the library"}`;
    empty.hidden = visible !== 0;
  }

  search.addEventListener("input", update);
  topic.addEventListener("change", update);
  document.querySelector("#clear-filters").addEventListener("click", () => {
    search.value = "";
    topic.value = "";
    update();
    search.focus();
  });
  filters.hidden = false;
  update();
})();
