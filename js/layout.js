function mountLayout() {
  const page = document.body.dataset.page || "";
  const on = (key) => (page === key || page.startsWith(`${key}-`) ? "is-active" : "");
  const header = document.createElement("header");
  header.className = "site-header";
  header.innerHTML = `
    <div class="header-inner">
      <a class="brand" href="index.html" aria-label="Built Different home">
        <img src="images/logo.jpg" alt="" class="brand-mark" />
        <span>Built Different</span>
      </a>
      <button class="nav-toggle" type="button" aria-label="Open menu">☰</button>
      <nav class="site-nav" aria-label="Primary">
        <a href="index.html" class="${page === "home" ? "is-active" : ""}">Home</a>
        <div class="nav-drop">
          <a href="men.html" class="${page.startsWith("men") ? "is-active" : ""}">Men</a>
          <div class="drop-panel">
            <a href="men-tops.html">Tops</a>
            <a href="men-shirts.html">Shirts</a>
            <a href="men-hoodies.html">Hoodies</a>
            <a href="men-bottoms.html">Bottoms</a>
            <a href="men-sweatpants.html">Sweatpants</a>
            <a href="men-shorts.html">Shorts</a>
          </div>
        </div>
        <div class="nav-drop">
          <a href="women.html" class="${page.startsWith("women") ? "is-active" : ""}">Women</a>
          <div class="drop-panel">
            <a href="women-tops.html">Tops</a>
            <a href="women-shirts.html">Shirts</a>
            <a href="women-hoodies.html">Hoodies</a>
            <a href="women-bottoms.html">Bottoms</a>
            <a href="women-sweatpants.html">Sweatpants</a>
            <a href="women-shorts.html">Shorts</a>
          </div>
        </div>
        <div class="nav-drop">
          <a href="hats.html" class="${page.startsWith("hats") ? "is-active" : ""}">Hats</a>
          <div class="drop-panel">
            <a href="hats-caps.html">Caps</a>
            <a href="hats-beanies.html">Beanies</a>
          </div>
        </div>
        <a href="full-body.html" class="${page === "full-body" ? "is-active" : ""}">Full Body</a>
        <a href="about.html" class="${page === "about" ? "is-active" : ""}">About</a>
        <a href="contact.html" class="${page === "contact" ? "is-active" : ""}">Contact</a>
        <a href="payment.html" class="${page === "payment" ? "is-active" : ""}">Payment</a>
      </nav>
      <a class="bag-link" href="bag.html">
        The Bag <span class="bag-count" data-bag-count>0</span>
      </a>
    </div>
  `;

  const footer = document.createElement("footer");
  footer.className = "site-footer";
  footer.innerHTML = `
    <div class="footer-grid">
      <div>
        <p class="kicker">Est. 2026</p>
        <p class="footer-brand">Built Different</p>
        <p class="muted">More than clothes. It's a standard.</p>
      </div>
      <div>
        <p class="kicker">Shop</p>
        <a href="men.html">Men</a>
        <a href="women.html">Women</a>
        <a href="hats.html">Hats</a>
        <a href="full-body.html">Sweatsuits</a>
        <a href="bag.html">The Bag</a>
      </div>
      <div>
        <p class="kicker">House</p>
        <a href="about.html">About</a>
        <a href="contact.html">Contact</a>
        <a href="payment.html">Payment</a>
        <p class="muted">Chirombo Inc. · Baltimore, MD</p>
      </div>
      <div>
        <p class="kicker">The Standard</p>
        <p class="muted">Forever searching. Never settling. Heavyweight pieces, limited runs, shipped when the bag is paid.</p>
      </div>
    </div>
    <p class="copyright">© ${new Date().getFullYear()} Built Different · Chirombo Inc. All rights reserved.</p>
  `;

  document.body.prepend(header);
  document.body.append(footer);

  header.querySelector(".nav-toggle").addEventListener("click", () => {
    header.classList.toggle("nav-open");
  });

  const sync = () => {
    document.querySelectorAll("[data-bag-count]").forEach((el) => {
      el.textContent = bagCount();
    });
  };
  sync();
  window.addEventListener("bd-bag-changed", sync);
}

document.addEventListener("DOMContentLoaded", mountLayout);
