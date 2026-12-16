(() => {
  const dialog = document.getElementById("add-goal-dialog");
  // HTMX handles the form first; only ordinary submissions reach this enabled.
  dialog.closest("main").addEventListener("submit", (event) => {
    const submitted = event.target;
    if (!(submitted instanceof HTMLFormElement) || event.defaultPrevented) return;
    submitted.setAttribute("aria-busy", "true");
    submitted.querySelectorAll("button").forEach((button) => {
      button.disabled = true;
    });
  });
  if (dialog.dataset.retry === "true") dialog.showModal();
})();
