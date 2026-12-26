const field = document.querySelector("#search-docs");
const rows = [...document.querySelectorAll("[data-guide]")];
const empty = document.querySelector("#search-empty");

field.closest(".search").hidden = false;
field.addEventListener("input", () => {
  const terms = field.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let visible = 0;
  for (const row of rows) {
    const text = (row.textContent + " " + row.dataset.guide).toLowerCase();
    row.hidden = !terms.every((term) => text.includes(term));
    if (!row.hidden) visible += 1;
  }
  empty.hidden = visible > 0;
});
