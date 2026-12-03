/* Select the Rome weekday without a request, cookie, or persistent identifier. */
(() => {
  "use strict";
  const shelf = document.querySelector("[data-leonida-daily]");
  if (!shelf) return;
  let clock;
  try {
    clock = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Rome", weekday: "short" });
  } catch {
    return; // Server-rendered fallback remains useful.
  }
  const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
  const cards = [...shelf.querySelectorAll("[data-leonida-weekday]")];
  const refresh = () => {
    const day = days.indexOf(clock.format());
    if (day < 0 || !cards.some(card => card.dataset.leonidaWeekday === String(day))) return;
    if (cards.some(card => !card.hidden && card.contains(document.activeElement))) return;
    cards.forEach(card => { card.hidden = card.dataset.leonidaWeekday !== String(day); });
  };
  refresh();
  window.addEventListener("pageshow", refresh);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
})();
