(() => {
  const root = document.querySelector("[data-home-clarity]");
  if (!root) return;

  const cards = [...root.querySelectorAll("[data-guide-card]")];
  const pageSize = 8;
  const form = root.querySelector("#hc-search-form");
  const input = root.querySelector("#hc-query");
  const suggestions = root.querySelector("#hc-suggestions");
  const searchWrap = root.querySelector(".hc-search-wrap");
  const results = root.querySelector("#hc-results");
  const empty = root.querySelector("#hc-empty");
  const pager = root.querySelector("#hc-pagination");
  let page = 1;
  let suggestionsDismissed = false;

  const normalize = value => value.toLocaleLowerCase("it-IT")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "").trim();
  const matching = () => {
    const query = normalize(input.value);
    return cards.filter(card => !query || normalize(card.dataset.search).includes(query));
  };

  function drawPager(pageCount) {
    pager.replaceChildren();
    pager.hidden = pageCount <= 1;
    if (pageCount <= 1) return;

    const addButton = (label, target, ariaLabel, extra = "") => {
      const button = document.createElement("button");
      button.type = "button";
      button.textContent = label;
      button.setAttribute("aria-label", ariaLabel);
      if (extra === "current") button.setAttribute("aria-current", "page");
      if (extra === "disabled") button.disabled = true;
      button.dataset.page = String(target);
      pager.append(button);
    };

    addButton("←", page - 1, "Pagina precedente", page === 1 ? "disabled" : "");
    for (let number = 1; number <= pageCount; number++) {
      addButton(String(number), number, `Vai a pagina ${number}`, number === page ? "current" : "");
    }
    addButton("Continua →", page + 1, "Vai alla pagina successiva", page === pageCount ? "disabled" : "");
  }

  function render() {
    const rows = matching();
    const pageCount = Math.max(1, Math.ceil(rows.length / pageSize));
    page = Math.min(page, pageCount);
    const start = (page - 1) * pageSize;
    const visible = new Set(rows.slice(start, start + pageSize));
    cards.forEach(card => { card.hidden = !visible.has(card); });
    empty.hidden = rows.length !== 0;
    results.textContent = input.value.trim()
      ? `${rows.length} ${rows.length === 1 ? "guida trovata" : "guide trovate"} · pagina ${page} di ${pageCount}`
      : `${cards.length} guide disponibili · pagina ${page} di ${pageCount}`;
    drawPager(pageCount);
  }

  function drawSuggestions() {
    suggestions.replaceChildren();
    const query = normalize(input.value);
    if (!query) {
      suggestions.hidden = true;
      input.setAttribute("aria-expanded", "false");
      return;
    }

    const matches = matching().slice(0, 5);
    for (const card of matches) {
      const item = document.createElement("li");
      item.setAttribute("role", "option");
      const sourceLink = card.querySelector("h3 a");
      const link = sourceLink.cloneNode(true);
      link.textContent = sourceLink.textContent;
      item.append(link);
      suggestions.append(item);
    }
    suggestions.hidden = matches.length === 0;
    input.setAttribute("aria-expanded", String(matches.length > 0));
  }

  input.addEventListener("input", () => {
    suggestionsDismissed = false;
    page = 1;
    render();
    drawSuggestions();
  });
  input.addEventListener("focus", () => {
    if (!suggestionsDismissed) drawSuggestions();
  });
  input.addEventListener("keydown", event => {
    if (event.key === "Escape") {
      suggestionsDismissed = true;
      suggestions.hidden = true;
      input.setAttribute("aria-expanded", "false");
    } else if (event.key === "ArrowDown" && !suggestions.hidden) {
      const first = suggestions.querySelector("a");
      if (first) {
        event.preventDefault();
        first.focus();
      }
    }
  });
  suggestions.addEventListener("keydown", event => {
    const links = [...suggestions.querySelectorAll("a")];
    const current = links.indexOf(document.activeElement);
    if (event.key === "Escape") {
      event.preventDefault();
      suggestionsDismissed = true;
      suggestions.hidden = true;
      input.setAttribute("aria-expanded", "false");
      input.focus();
    } else if (event.key === "ArrowDown" && links.length) {
      event.preventDefault();
      links[(current + 1) % links.length].focus();
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      if (current <= 0) input.focus();
      else links[current - 1].focus();
    }
  });
  searchWrap.addEventListener("focusout", event => {
    if (!searchWrap.contains(event.relatedTarget)) {
      suggestions.hidden = true;
      input.setAttribute("aria-expanded", "false");
    }
  });
  form.addEventListener("submit", event => {
    event.preventDefault();
    page = 1;
    render();
    suggestions.hidden = true;
    input.setAttribute("aria-expanded", "false");
  });
  pager.addEventListener("click", event => {
    const button = event.target.closest("button[data-page]");
    if (!button || button.disabled) return;
    const target = Number(button.dataset.page);
    if (!Number.isInteger(target) || target < 1) return;
    page = target;
    render();
    root.querySelector("#hc-guides-title").focus({ preventScroll: true });
    root.querySelector("#hc-guide-list").scrollIntoView({ block: "start", behavior: "smooth" });
  });

  render();
})();
