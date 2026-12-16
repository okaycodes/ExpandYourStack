(() => {
  const dialog = document.getElementById("add-goal-dialog");
  const form = dialog.querySelector("form");
  // HTMX handles the form first; only ordinary submissions reach this enabled.
  dialog.closest("main").addEventListener("submit", (event) => {
    if (event.target !== form || event.defaultPrevented) return;
    form.setAttribute("aria-busy", "true");
    form.querySelectorAll("button").forEach((button) => {
      button.disabled = true;
    });
  });
  if (dialog.dataset.retry === "true") dialog.showModal();
})();
