(function () {
  document.documentElement.classList.add("has-js");
  const IN_VIEW_THRESHOLD = 0.5;
  const DRAG_THRESHOLD_PX = 4;
  const IS_ANDROID = /Android/i.test(navigator.userAgent);

  function markPressed(buttons, isPressed) {
    buttons.forEach((button) => button.setAttribute("aria-pressed", String(isPressed(button))));
  }

  function initCompareDrag(slider, range, updatePosition) {
    let drag = null;

    const moveTo = (position) => {
      range.value = position;
      updatePosition();
    };
    const toPercent = (pixels) => (pixels / slider.clientWidth) * 100;

    slider.addEventListener("pointerdown", (event) => {
      if (!event.isPrimary || event.button !== 0) return;
      slider.setPointerCapture(event.pointerId);
      drag = { startX: event.clientX, startPosition: Number(range.value), hasMoved: false };
    });
    slider.addEventListener("pointermove", (event) => {
      if (!drag || !event.isPrimary) return;
      const distance = event.clientX - drag.startX;
      if (!drag.hasMoved && Math.abs(distance) < DRAG_THRESHOLD_PX) return;
      drag.hasMoved = true;
      moveTo(drag.startPosition + toPercent(distance));
    });
    slider.addEventListener("pointerup", (event) => {
      if (!drag || !event.isPrimary) return;
      if (!drag.hasMoved) moveTo(toPercent(event.clientX - slider.getBoundingClientRect().left));
      drag = null;
    });
    slider.addEventListener("pointercancel", () => { drag = null; });
  }

  function initCompareTreatments(root) {
    const buttons = root.querySelectorAll("[data-compare-treatment]");
    const afterPhotos = root.querySelectorAll("[data-compare-after]");
    const setText = (selector, text) => {
      root.querySelectorAll(selector).forEach((label) => { label.textContent = text; });
    };
    const showTreatment = (selected) => {
      const { afterPhoto, beforeLabel, afterLabel } = selected.dataset;
      const photoSlots = Array.from(buttons, (button) => button.dataset.afterPhoto);
      afterPhotos.forEach((photo) => {
        photo.classList.remove(...photoSlots);
        photo.classList.add(afterPhoto);
      });
      setText("[data-compare-before-label]", beforeLabel);
      setText("[data-compare-after-label]", afterLabel);
      markPressed(buttons, (button) => button === selected);
    };

    buttons.forEach((button) => button.addEventListener("click", () => showTreatment(button)));
  }

  function initCompare(root) {
    const range = root.querySelector("[data-compare-range]");

    const updatePosition = () => root.style.setProperty("--compare-position", range.value + "%");

    range.addEventListener("input", updatePosition);
    initCompareDrag(range.parentElement, range, updatePosition);
    initCompareTreatments(root);
    updatePosition();
  }

  function initViewSwitch(root) {
    const buttons = root.querySelectorAll("[data-switch-to]");
    const views = root.querySelectorAll("[data-switch-view]");
    buttons.forEach((button) => button.addEventListener("click", () => {
      views.forEach((view) => { view.hidden = view.dataset.switchView !== button.dataset.switchTo; });
      markPressed(buttons, (other) => other === button);
    }));
  }

  function initSessionCompare(root) {
    const stripParts = root.querySelectorAll("[data-session-strip]");
    const sliderParts = root.querySelectorAll("[data-session-slider]");
    const toggles = root.querySelectorAll("[data-session-toggle]");
    let isComparing = false;
    toggles.forEach((toggle) => toggle.addEventListener("click", () => {
      isComparing = !isComparing;
      stripParts.forEach((part) => { part.hidden = isComparing; });
      sliderParts.forEach((part) => { part.hidden = !isComparing; });
    }));
  }

  function initPhone(root) {
    const buttons = root.querySelectorAll("[data-phone-mode]");
    const range = root.querySelector("[data-compare-range]");
    const stopPreview = () => root.classList.add("is-manual");

    range.addEventListener("input", stopPreview);
    range.parentElement.addEventListener("pointerdown", stopPreview);
    buttons.forEach((button) => button.addEventListener("click", () => {
      stopPreview();
      root.classList.toggle("is-side", button.dataset.phoneMode === "side");
      markPressed(buttons, (other) => other === button);
    }));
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

  function initGetApp(root) {
    const store = root.querySelector("[data-get-app-store]");
    const toggle = root.querySelector("[data-waitlist-toggle]");
    const panel = root.querySelector("[data-waitlist-panel]");

    const showWaitlist = (isOpen) => {
      panel.hidden = !isOpen;
      toggle.setAttribute("aria-expanded", String(isOpen));
      root.classList.toggle("is-waitlist-open", isOpen);
    };

    toggle.addEventListener("click", () => {
      showWaitlist(panel.hidden);
      if (!panel.hidden) panel.querySelector("input").focus();
    });

    if (IS_ANDROID) {
      root.classList.add("get-app--android");
      root.append(store);
      showWaitlist(true);
    }
  }

  document.querySelectorAll("[data-compare]").forEach(initCompare);
  document.querySelectorAll("[data-view-switch]").forEach(initViewSwitch);
  document.querySelectorAll("[data-session-compare]").forEach(initSessionCompare);
  document.querySelectorAll("[data-phone]").forEach(initPhone);
  document.querySelectorAll("[data-align]").forEach(initAlign);
  document.querySelectorAll("[data-play-in-view]").forEach(initPlayInView);
  document.querySelectorAll("[data-form]").forEach(initForm);
  document.querySelectorAll("[data-get-app]").forEach(initGetApp);
})();
