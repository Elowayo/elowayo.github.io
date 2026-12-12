(function () {
  document.documentElement.classList.add("has-js");
  const IN_VIEW_THRESHOLD = 0.5;

  function markPressed(buttons, isPressed) {
    buttons.forEach((button) => button.setAttribute("aria-pressed", String(isPressed(button))));
  }

  function initCompare(root) {
    const range = root.querySelector("[data-compare-range]");
    const views = root.querySelectorAll("[data-compare-view]");
    const modeButtons = root.querySelectorAll("[data-compare-mode]");

    const updatePosition = () => root.style.setProperty("--compare-position", range.value + "%");
    const showMode = (mode) => {
      views.forEach((view) => { view.hidden = view.dataset.compareView !== mode; });
      markPressed(modeButtons, (button) => button.dataset.compareMode === mode);
    };

    range.addEventListener("input", updatePosition);
    modeButtons.forEach((button) => button.addEventListener("click", () => showMode(button.dataset.compareMode)));
    updatePosition();
  }

  function initAlign(root) {
    const buttons = root.querySelectorAll("[data-align-mode]");
    buttons.forEach((button) => button.addEventListener("click", () => {
      const isAligned = button.dataset.alignMode === "aligned";
      root.classList.toggle("is-aligned", isAligned);
      markPressed(buttons, (other) => other === button);
    }));
  }

  function initPlayInView(root) {
    if (!("IntersectionObserver" in window)) {
      root.classList.add("is-played");
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      const entry = entries[entries.length - 1];
      if (entry.intersectionRatio >= IN_VIEW_THRESHOLD) root.classList.add("is-played");
      else if (!entry.isIntersecting) root.classList.remove("is-played");
    }, { threshold: [0, IN_VIEW_THRESHOLD] });
    observer.observe(root);
  }

  async function describeRejection(response) {
    const body = await response.json().catch(() => null);
    const errors = body && Array.isArray(body.errors) ? body.errors : [];
    return errors
      .map((error) => [error.field, error.message].filter(Boolean).join(" "))
      .join("; ");
  }

  function initForm(form) {
    const status = form.querySelector("[data-form-status]");
    const submitButton = form.querySelector("button[type=submit]");
    const showStatus = (message, state) => {
      status.textContent = message;
      status.dataset.state = state || "";
    };

    form.addEventListener("submit", async (event) => {
      event.preventDefault();
      if (!form.getAttribute("action")) {
        showStatus(form.dataset.msgNotConnected, "error");
        return;
      }
      submitButton.disabled = true;
      showStatus(form.dataset.msgSending);
      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: new FormData(form),
          headers: { Accept: "application/json" },
        });
        if (!response.ok) {
          showStatus(await describeRejection(response) || form.dataset.msgError, "error");
          return;
        }
        form.reset();
        showStatus(form.dataset.msgSuccess, "success");
      } catch (error) {
        showStatus(form.dataset.msgError, "error");
      } finally {
        submitButton.disabled = false;
      }
    });
  }

  document.querySelectorAll("[data-compare]").forEach(initCompare);
  document.querySelectorAll("[data-align]").forEach(initAlign);
  document.querySelectorAll("[data-play-in-view]").forEach(initPlayInView);
  document.querySelectorAll("[data-form]").forEach(initForm);
})();
