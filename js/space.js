/* Scroll, pointer depth, and the cut between pages.
   The chamber keeps drawing. This file moves the type and the artwork. */
(function () {
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fine = window.matchMedia("(pointer: fine)").matches;
  const root = document.documentElement;

  const veil = document.createElement("div");
  veil.className = "veil";
  veil.setAttribute("aria-hidden", "true");
  document.body.append(veil);

  if (!reduce && sessionStorage.getItem("relent-enter") === "1") {
    sessionStorage.removeItem("relent-enter");
    veil.classList.add("is-leaving");
    veil.addEventListener("animationend", () => veil.classList.remove("is-leaving"), { once: true });
  }

  window.addEventListener("pageshow", (event) => {
    veil.classList.remove("is-covering");
    if (event.persisted && !reduce) {
      veil.classList.add("is-leaving");
    }
  });

  if (reduce) return;

  let leaving = false;
  document.addEventListener("click", (event) => {
    if (leaving || event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest("a");
    if (!link) return;
    if (link.target === "_blank" || link.hasAttribute("download")) return;
    const href = link.getAttribute("href");
    if (!href || href.charAt(0) === "#" || href.startsWith("mailto:") || href.startsWith("tel:")) return;
    let url;
    try { url = new URL(link.href, window.location.href); } catch (error) { return; }
    if (url.origin !== window.location.origin) return;
    if (url.pathname === window.location.pathname && url.search === window.location.search && url.hash) return;
    event.preventDefault();
    leaving = true;
    sessionStorage.setItem("relent-enter", "1");
    veil.classList.add("is-covering");
    window.setTimeout(() => { window.location.href = link.href; }, 460);
  });

  const hero = document.querySelector(".hero");
  let pointerX = 0;
  let pointerY = 0;
  let currentX = 0;
  let currentY = 0;

  if (fine) {
    window.addEventListener("pointermove", (event) => {
      pointerX = event.clientX / Math.max(window.innerWidth, 1) - 0.5;
      pointerY = event.clientY / Math.max(window.innerHeight, 1) - 0.5;
      const card = event.target.closest(".feature, button.plate, .plan");
      document.querySelectorAll(".is-tilting").forEach((item) => {
        if (item !== card) {
          item.classList.remove("is-tilting");
          item.style.removeProperty("--ix");
          item.style.removeProperty("--iy");
        }
      });
      if (!card) return;
      const box = card.getBoundingClientRect();
      const ix = ((event.clientY - box.top) / box.height - 0.5) * -7;
      const iy = ((event.clientX - box.left) / box.width - 0.5) * 8;
      card.classList.add("is-tilting");
      card.style.setProperty("--ix", ix.toFixed(2) + "deg");
      card.style.setProperty("--iy", iy.toFixed(2) + "deg");
    }, { passive: true });
  }

  let running = true;

  function tick() {
    if (!running) return;
    currentX += (pointerX - currentX) * 0.08;
    currentY += (pointerY - currentY) * 0.08;
    root.style.setProperty("--yaw", (currentX * 8).toFixed(2) + "deg");
    root.style.setProperty("--pitch", (currentY * -5).toFixed(2) + "deg");
    root.style.setProperty("--shift-x", (currentX * 16).toFixed(1) + "px");
    root.style.setProperty("--shift-y", (currentY * 10).toFixed(1) + "px");
    const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
    root.style.setProperty("--depth", (window.scrollY / maxScroll).toFixed(3));
    if (hero) {
      const limit = Math.max(window.innerHeight * 0.85, 1);
      const passage = Math.min(1, Math.max(0, window.scrollY / limit));
      root.style.setProperty("--passage", passage.toFixed(3));
    }
    requestAnimationFrame(tick);
  }

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      running = false;
      return;
    }
    if (!running) {
      running = true;
      requestAnimationFrame(tick);
    }
  });
  requestAnimationFrame(tick);
})();
