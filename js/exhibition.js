(function () {
  const root = document.documentElement;
  root.classList.add("js");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const menu = document.querySelector(".menu");
  const nav = document.getElementById("nav");
  function closeMenu() {
    if (!menu || !nav) return;
    menu.setAttribute("aria-expanded", "false");
    nav.classList.remove("is-open");
    document.body.classList.remove("nav-open");
  }
  if (menu && nav) {
    menu.addEventListener("click", () => {
      const open = menu.getAttribute("aria-expanded") === "true";
      menu.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
      document.body.classList.toggle("nav-open", !open);
    });
    nav.addEventListener("click", (event) => {
      if (event.target.closest("a")) closeMenu();
    });
  }

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeMenu();
  });

  if (!reduce && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("in");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.12 });
    document.querySelectorAll(".reveal").forEach((node) => observer.observe(node));
  } else {
    document.querySelectorAll(".reveal").forEach((node) => node.classList.add("in"));
  }

  const qrHost = document.getElementById("qr");
  if (qrHost && typeof qrcode === "function") {
    try {
      if (qrcode.stringToBytesFuncs && qrcode.stringToBytesFuncs["UTF-8"]) {
        qrcode.stringToBytes = qrcode.stringToBytesFuncs["UTF-8"];
      }
      qrHost.replaceChildren(makeQr(window.location.href));
      const url = document.getElementById("qr-url");
      if (url) url.textContent = window.location.href;
    } catch (error) {
      qrHost.textContent = "The code could not be drawn in this browser.";
    }
  }

  const stage = document.querySelector("[data-work]");
  if (stage && typeof WORKS !== "undefined") renderWork(stage, reduce);

  const dialog = document.getElementById("lightbox");
  if (dialog) {
    const full = dialog.querySelector("img");
    document.addEventListener("click", (event) => {
      const button = event.target.closest("[data-full]");
      if (!button) return;
      full.src = button.dataset.full;
      full.alt = button.dataset.alt || "";
      if (!dialog.open) dialog.showModal();
    });
    dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
    dialog.addEventListener("click", (event) => {
      if (event.target === dialog) dialog.close();
    });
  }
})();

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

function safeHref(href) {
  if (typeof href !== "string") return "";
  if (/^(https?:|mailto:)/i.test(href)) return href;
  if (/^[a-z0-9_./?#&=%-]+$/i.test(href)) return href;
  return "";
}

function makeQr(text) {
  const qr = qrcode(0, "M");
  qr.addData(text);
  qr.make();
  const count = qr.getModuleCount();
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 " + (count + 2) + " " + (count + 2));
  svg.setAttribute("role", "img");
  const title = document.createElementNS("http://www.w3.org/2000/svg", "title");
  title.textContent = "QR code that opens this exhibition page";
  svg.append(title);
  for (let row = 0; row < count; row += 1) {
    for (let col = 0; col < count; col += 1) {
      if (!qr.isDark(row, col)) continue;
      const cell = document.createElementNS("http://www.w3.org/2000/svg", "rect");
      cell.setAttribute("x", String(col + 1));
      cell.setAttribute("y", String(row + 1));
      cell.setAttribute("width", "1");
      cell.setAttribute("height", "1");
      cell.setAttribute("fill", "#E8DDC5");
      svg.append(cell);
    }
  }
  return svg;
}

function renderWork(stage, reduce) {
  const params = new URLSearchParams(window.location.search);
  const raw = (params.get("id") || "").trim();
  const id = raw ? raw.padStart(2, "0") : "";
  const index = WORKS.findIndex((work) => work.id === id);
  stage.replaceChildren();
  if (index < 0) {
    stage.append(chooser(raw ? "That work is not in the exhibition." : "Choose a work."));
    return;
  }
  const work = WORKS[index];
  document.title = work.title + " — RELENT";
  const meta = document.querySelector('meta[name="description"]');
  if (meta) meta.setAttribute("content", work.summary);
  stage.append(buildWork(work, index, reduce));

  document.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
    if (event.altKey || event.metaKey || event.ctrlKey) return;
    const current = event.target;
    if (current && (current.tagName === "INPUT" || current.tagName === "TEXTAREA" || current.isContentEditable)) return;
    const box = document.getElementById("lightbox");
    if (box && box.open) return;
    const link = document.querySelector(event.key === "ArrowRight" ? "[data-next]" : "[data-prev]");
    if (!link) return;
    event.preventDefault();
    window.location.href = link.href;
  });
}

function chooser(message) {
  const wrap = el("div", "wrap page-hero");
  wrap.append(el("p", "kicker", "03 — Gallery"));
  wrap.append(el("h1", null, "The works"));
  wrap.append(el("p", "lede", message));
  const list = el("div", "index");
  WORKS.forEach((work) => {
    const link = el("a", "work-row");
    link.href = "artwork.html?id=" + work.id;
    link.append(el("span", "num", work.id));
    const copy = el("span");
    copy.append(el("span", "cat", work.category));
    copy.append(el("strong", null, work.title));
    link.append(copy);
    list.append(link);
  });
  wrap.append(list);
  return wrap;
}

function buildWork(work, index, reduce) {
  const fragment = document.createDocumentFragment();
  const wrap = el("div", "wrap page-hero");
  wrap.append(el("p", "kicker", "03 — Gallery  /  " + work.id + " of " + String(WORKS.length).padStart(2, "0")));
  const title = el("h1", "work-title", work.title);
  wrap.append(title);
  wrap.append(el("p", "kicker", work.category));
  const status = el("p", "status" + (work.status === "on-view" ? " on" : ""), work.statusLabel);
  wrap.append(status);
  wrap.append(el("p", "lede", work.summary));
  fragment.append(wrap);

  const layout = el("div", "wrap work-layout");
  const media = el("div", "work-media");
  const hasPicture = work.images && work.images.length > 0;
  const hasMotion = Boolean(work.video || work.embed);
  const hasSound = Boolean(work.audio);

  if (work.plate) media.append(el("p", "type-plate", work.plate));
  if (work.pending && !hasPicture && !hasMotion && !hasSound) media.append(pending(work.pending));
  if (work.embed) media.append(projection(work, reduce));
  if (work.video) media.append(videoPlayer(work));
  if (work.audio) media.append(audioPlayer(work));
  if (hasPicture) media.append(pictures(work.images));

  const copy = el("div", "prose");
  (work.description || []).forEach((paragraph) => copy.append(el("p", null, paragraph)));
  const facts = el("dl", "meta");
  [
    ["Purpose", work.purpose],
    ["Medium", work.medium],
    ["Techniques", work.techniques],
    ["Software", work.software],
    ["Connection", work.philosophy]
  ].forEach(([label, value]) => {
    if (!value) return;
    facts.append(el("dt", null, label));
    facts.append(el("dd", null, value));
  });
  copy.append(facts);
  if (work.links && work.links.length) {
    const links = el("p", "projection-links");
    work.links.forEach((item) => {
      const href = safeHref(item.href);
      if (!href) return;
      const anchor = el("a", "text-link", item.label);
      anchor.href = href;
      links.append(anchor);
    });
    copy.append(links);
  }
  layout.append(media, copy);
  fragment.append(layout);

  const foot = el("div", "wrap");
  const pager = el("nav", "pager");
  pager.setAttribute("aria-label", "Adjacent works");
  pager.append(step(index - 1, "Previous", "data-prev"));
  pager.append(step(index + 1, "Next", "data-next"));
  foot.append(pager);
  foot.append(el("p", "sequence-note", "Arrow keys move between works."));
  const sequence = el("nav", "sequence");
  sequence.setAttribute("aria-label", "All works");
  WORKS.forEach((item, itemIndex) => {
    const anchor = el("a", null, item.id);
    anchor.href = "artwork.html?id=" + item.id;
    anchor.setAttribute("aria-label", item.id + " " + item.title);
    if (itemIndex === index) anchor.setAttribute("aria-current", "page");
    sequence.append(anchor);
  });
  foot.append(sequence);
  fragment.append(foot);
  return fragment;
}

function step(index, label, attr) {
  const anchor = el("a");
  anchor.setAttribute(attr, "");
  if (index < 0) {
    anchor.href = "gallery.html";
    anchor.append(el("small", null, label));
    anchor.append(el("strong", null, "Gallery index"));
    return anchor;
  }
  if (index >= WORKS.length) {
    anchor.href = "experience.html";
    anchor.append(el("small", null, label));
    anchor.append(el("strong", null, "The experience"));
    return anchor;
  }
  const work = WORKS[index];
  anchor.href = "artwork.html?id=" + work.id;
  anchor.append(el("small", null, label));
  anchor.append(el("strong", null, work.id + "  " + work.title));
  return anchor;
}

function pending(message) {
  return el("div", "pending", null).appendChild(el("p", null, message)).parentElement;
}

function projection(work, reduce) {
  const box = el("div", "projection");
  if (reduce) {
    box.append(el("p", null, "Motion is reduced on this device. The still sheets are below. The projection plays on its own page."));
  } else {
    const frame = document.createElement("iframe");
    frame.src = work.embed;
    frame.title = work.embedTitle || work.title;
    frame.loading = "lazy";
    box.append(frame);
  }
  return box;
}

function videoPlayer(work) {
  const video = document.createElement("video");
  video.className = "player";
  video.controls = true;
  video.playsInline = true;
  video.preload = "metadata";
  if (work.poster) video.poster = work.poster;
  const source = document.createElement("source");
  source.src = work.video;
  source.type = work.video.endsWith(".webm") ? "video/webm" : "video/mp4";
  video.append(source);
  return video;
}

function audioPlayer(work) {
  const audio = document.createElement("audio");
  audio.className = "player";
  audio.controls = true;
  audio.preload = "none";
  const source = document.createElement("source");
  source.src = work.audio;
  source.type = work.audio.endsWith(".wav") ? "audio/wav" : "audio/mpeg";
  audio.append(source);
  return audio;
}

function pictures(images) {
  const wrap = el("div", "plates");
  const figure = document.createElement("figure");
  figure.append(plateButton(images[0]));
  const caption = el("figcaption", "caption", images[0].caption);
  figure.append(caption);
  wrap.append(figure);
  if (images.length < 2) return wrap;
  const strip = el("div", "strip");
  strip.setAttribute("aria-label", "More views");
  images.forEach((image, imageIndex) => {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-label", "Show image " + (imageIndex + 1) + ": " + image.caption);
    if (imageIndex === 0) button.setAttribute("aria-current", "true");
    const thumb = document.createElement("img");
    thumb.src = image.src;
    thumb.alt = "";
    button.append(thumb);
    button.addEventListener("click", () => {
      const mainButton = figure.querySelector("[data-full]");
      const mainImage = mainButton.querySelector("img");
      mainImage.src = image.src;
      mainImage.alt = image.alt;
      mainButton.dataset.full = image.src;
      mainButton.dataset.alt = image.alt;
      caption.textContent = image.caption;
      strip.querySelectorAll("button").forEach((item) => item.removeAttribute("aria-current"));
      button.setAttribute("aria-current", "true");
    });
    strip.append(button);
  });
  wrap.append(strip);
  return wrap;
}

function sizeFor(src) {
  if (src.indexOf("poster-") !== -1) return [1024, 576];
  if (src.indexOf("type-poster") !== -1 || src.indexOf("Relent-type") !== -1) return [2550, 3300];
  if (src.indexOf("face-silhouette") !== -1) return [864, 1152];
  return [1200, 800];
}

function plateButton(image) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "plate";
  button.dataset.full = image.src;
  button.dataset.alt = image.alt;
  const img = document.createElement("img");
  const size = sizeFor(image.src);
  img.src = image.src;
  img.alt = image.alt;
  img.width = size[0];
  img.height = size[1];
  button.append(img);
  button.append(el("span", "enlarge", "Enlarge"));
  return button;
}
