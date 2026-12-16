// Bind to this panel only. A successful save replaces it with a fresh one.
(() => {
  const panel = document.currentScript.closest("#profile");
  if (!panel) return;
  const search = panel.querySelector("#catalog-search");
  const picker = panel.querySelector("#catalog-picker");
  if (picker) {
    const [placeholder, ...skills] = picker.options;
    // A search input otherwise consumes Escape to clear its text.
    search.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !event.isComposing) {
        event.preventDefault();
        search.closest("dialog").close();
      }
    });
    search.addEventListener("input", () => {
      const query = search.value.trim().toLowerCase();
      const matches = skills.filter((skill) =>
        skill.text.toLowerCase().includes(query),
      );
      placeholder.text = matches.length
        ? "Choose a catalog skill"
        : "No matching skills";
      picker.replaceChildren(placeholder, ...matches);
      picker.value = matches.length === 1 ? matches[0].value : "";
    });
  }

  panel.querySelectorAll("button[aria-controls]").forEach((button) => {
    const dialog = document.getElementById(
      button.getAttribute("aria-controls"),
    );
    button.addEventListener("click", () => dialog.showModal());
    dialog.addEventListener("cancel", (event) => {
      if (dialog.querySelector('.htmx-request, [aria-busy="true"]'))
        event.preventDefault();
    });
    dialog.addEventListener("close", () => {
      dialog.querySelector("form").reset();
      if (dialog.contains(search)) search.dispatchEvent(new Event("input"));
      dialog.querySelector("[role=alert]").hidden = true;
    });
  });

  panel.addEventListener("submit", (event) => {
    if (event.defaultPrevented) return;
    // Ordinary POST keeps the fields enabled so the browser sends their values.
    event.target.setAttribute("aria-busy", "true");
    event.target.querySelectorAll("button").forEach((button) => {
      button.disabled = true;
    });
  });

  panel.addEventListener("htmx:beforeRequest", ({ target }) => {
    if (target.matches("form"))
      target.querySelector("[role=alert]").hidden = true;
  });

  panel.addEventListener("htmx:afterRequest", ({ target, detail }) => {
    if (detail.successful || !target.matches("form")) return;
    const { xhr } = detail;
    const alert = target.querySelector("[role=alert]");
    let message =
      "Could not confirm the change. Check your connection and try again.";
    if (xhr.getResponseHeader("Content-Type")?.includes("application/json")) {
      const error = JSON.parse(xhr.responseText);
      if (typeof error.detail === "string") message = error.detail;
    }
    alert.textContent = message;
    alert.hidden = false;
  });

  const retry = document.getElementById(panel.dataset.retry);
  if (retry) {
    // A rejected ordinary POST renders a new page at the form action.
    const message = panel.querySelector(":scope > [role=alert]");
    const alert = retry.querySelector("[role=alert]");
    alert.textContent = message.textContent;
    alert.hidden = false;
    message.remove();
    retry.addEventListener("close", () =>
      location.replace(panel.getAttribute("hx-get")),
    );
    retry.showModal();
  }
  panel.querySelector(":scope > [role=status]")?.focus();
})();
