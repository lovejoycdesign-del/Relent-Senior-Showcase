function cardHTML(product, dept) {
  const img = product.colors[0].image;
  return `
    <a class="product-card" href="${productUrl(product.id, dept)}">
      <span class="badge">${esc(product.badge)}</span>
      <div class="card-media"><img src="${esc(img)}" alt="${esc(product.name)}" /></div>
      <div class="card-meta">
        <h3>${esc(product.name)}</h3>
        <p>${esc(money(product.price))}</p>
      </div>
    </a>
  `;
}

function renderCatalog() {
  document.querySelectorAll("[data-catalog]").forEach((root) => {
    if (root.dataset.dept === "women") {
      root.innerHTML = `
        <div class="empty-drop">
          <p class="kicker">Women</p>
          <h2>Drop incoming</h2>
          <p>This lane is open. Pieces are not listed yet. Check back when the women's run is ready.</p>
        </div>`;
      return;
    }
    const items = filterProducts({
      dept: root.dataset.dept,
      type: root.dataset.type,
      group: root.dataset.group
    });
    root.innerHTML = items.map((p) => cardHTML(p, root.dataset.dept)).join("") ||
      `<p class="muted">Nothing in this drop yet.</p>`;
  });
}

function renderProduct() {
  const root = document.querySelector("[data-product]");
  if (!root) return;
  const params = new URLSearchParams(location.search);
  const hash = location.hash.replace(/^#/, "");
  const [hashId, hashDept] = hash.split("/");
  const id = params.get("id") || decodeURIComponent(hashId || "");
  const product = getProduct(id);
  const requestedDept = params.get("dept") || decodeURIComponent(hashDept || "");
  const dept = requestedDept && product?.departments.includes(requestedDept)
    ? requestedDept
    : product?.departments[0];
  if (requestedDept === "women" || dept === "women") {
    root.innerHTML = `
      <div class="empty-drop">
        <p class="kicker">Women</p>
        <h2>Drop incoming</h2>
        <p>No women's pieces are listed yet. The section stays. The clothes come when the run is ready.</p>
        <a class="btn" href="women.html">Back to Women</a>
      </div>`;
    return;
  }
  if (!product) {
    root.innerHTML = `<p class="muted">This piece is not in the drop.</p>`;
    return;
  }
  const sizes = product.sizes[dept] || product.sizes.men;
  root.innerHTML = `
    <div class="pdp-media">
      <img id="pdp-image" src="${product.colors[0].image}" alt="${product.name}" />
    </div>
    <div class="pdp-info">
      <p class="kicker">${dept === "women" ? "Women" : "Men"} · ${product.group}</p>
      <h1>${product.name}</h1>
      <p class="price">${money(product.price)}</p>
      <p>${product.description}</p>
      <form id="add-form">
        <label>Color</label>
        <div class="swatches" id="color-swatches">
          ${product.colors
            .map(
              (c, i) => `
            <label class="swatch">
              <input type="radio" name="color" value="${c.id}" ${i === 0 ? "checked" : ""} />
              <span>${c.name}</span>
            </label>`
            )
            .join("")}
        </div>
        <label>Size</label>
        <div class="size-row">
          ${sizes
            .map(
              (s, i) => `
            <label class="size">
              <input type="radio" name="size" value="${s}" ${i === 0 ? "checked" : ""} />
              <span>${s}</span>
            </label>`
            )
            .join("")}
        </div>
        <label for="qty">Quantity</label>
        <input id="qty" name="qty" type="number" min="1" max="${MAX_QTY}" value="1" />
        <div class="pdp-actions">
          <button class="btn" type="submit">Add to The Bag</button>
          <a class="btn btn-ghost" href="bag.html">Open The Bag</a>
        </div>
        <p class="fine">Shipped when the bag is paid. Cash App or secure direct deposit.</p>
      </form>
    </div>
  `;

  const form = root.querySelector("#add-form");
  const img = root.querySelector("#pdp-image");
  const colorVal = () => form.elements.color.value;
  const sizeVal = () => form.elements.size.value;
  form.addEventListener("change", () => {
    const color = product.colors.find((c) => c.id === colorVal());
    if (color) img.src = color.image;
  });
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const color = product.colors.find((c) => c.id === colorVal());
    addToBag({
      id: product.id,
      name: product.name,
      price: product.price,
      color: color.name,
      colorId: color.id,
      size: sizeVal(),
      qty: allowedQty(form.qty.value),
      image: color.image,
      dept
    });
    const btn = form.querySelector("button[type=submit]");
    btn.textContent = "Added";
    setTimeout(() => (btn.textContent = "Add to The Bag"), 1200);
  });
}

function renderBag() {
  const root = document.querySelector("[data-bag]");
  if (!root) return;
  const paint = () => {
    const items = readBag();
    if (!items.length) {
      root.innerHTML = `
        <div class="empty-bag">
          <p class="kicker">Your pieces</p>
          <h2>The Bag is empty</h2>
          <p>Pick a color and size, tap add to the bag, and the piece shows up here.</p>
          <a class="btn" href="shop.html">Shop the drop</a>
        </div>`;
      return;
    }
    root.innerHTML = `
      <ul class="bag-list">
        ${items
          .map(
            (item, i) => `
          <li class="bag-item">
            <img src="${esc(safeImage(item.image))}" alt="" />
            <div>
              <h3>${esc(item.name)}</h3>
              <p class="muted">${esc(item.dept)} · ${esc(item.color)} · ${esc(item.size)}</p>
              <p class="price">${esc(money(item.price))}</p>
            </div>
            <div class="bag-qty">
              <button type="button" data-dec="${i}">−</button>
              <span>${item.qty}</span>
              <button type="button" data-inc="${i}">+</button>
              <button type="button" class="text-btn" data-remove="${i}">Drop</button>
            </div>
          </li>`
          )
          .join("")}
      </ul>
      <aside class="bag-summary">
        <p class="kicker">The Bag</p>
        <h2>Ready to close it?</h2>
        <p class="total-row"><span>Subtotal</span><strong>${money(bagTotal())}</strong></p>
        <p class="fine">Tax and shipping confirmed after payment. Pieces ship when the bag is paid.</p>
        <a class="btn" href="payment.html">Pay the bag</a>
      </aside>
    `;
    root.querySelectorAll("[data-inc]").forEach((b) =>
      b.addEventListener("click", () => updateQty(Number(b.dataset.inc), items[b.dataset.inc].qty + 1))
    );
    root.querySelectorAll("[data-dec]").forEach((b) =>
      b.addEventListener("click", () => updateQty(Number(b.dataset.dec), items[b.dataset.dec].qty - 1))
    );
    root.querySelectorAll("[data-remove]").forEach((b) =>
      b.addEventListener("click", () => removeFromBag(Number(b.dataset.remove)))
    );
  };
  paint();
  window.addEventListener("bd-bag-changed", paint);
}

function renderPayment() {
  const root = document.querySelector("[data-payment]");
  if (!root) return;
  let sessionData = null;
  let method = "cashapp";

  const paint = async () => {
    const items = readBag();
    const total = bagTotal();
    root.innerHTML = `<p class="muted">Opening a protected session…</p>`;
    try {
      const res = await fetch("/api/checkout/session", { credentials: "same-origin" });
      sessionData = await res.json();
      if (!sessionData.ok) throw new Error("session");
    } catch {
      root.innerHTML = `
        <div class="ledger">
          <p class="kicker">Protected till</p>
          <h1>Payment lock is offline</h1>
          <p>Start the house server so prices can be verified and the bag cannot be spoofed: <code>python server.py</code></p>
        </div>`;
      return;
    }
    const cashUrl = isCashAppUrl(sessionData.cashApp?.url) ? sessionData.cashApp.url : CASH_APP_URL;
    const qr = sessionData.qr || "";
    root.innerHTML = `
      <section class="ledger">
        <p class="kicker">Chirombo Inc. · Protected close</p>
        <h1>Pay the bag</h1>
        <ul class="shield-list">
          <li>Server re-prices every piece from the catalog. Client totals cannot be edited.</li>
          <li>No card numbers, CVV, routing, or account numbers are accepted here.</li>
          <li>Cash App opens only to ${esc(CASH_APP_TAG)}. Direct deposit payee is Chirombo Inc.</li>
          <li>Session token + rate limits stop replay and spam locks.</li>
        </ul>
        <div class="pay-methods">
          <button type="button" class="method is-on" data-method="cashapp">Cash App</button>
          <button type="button" class="method" data-method="deposit">Direct Deposit</button>
        </div>
        <div class="method-panel" data-panel="cashapp">
          <div class="cash-card">
            ${qr ? `<img class="qr" src="${qr}" alt="Cash App QR for ${esc(CASH_APP_TAG)}" />` : ""}
            <div>
              <p class="kicker">Official tag only</p>
              <p class="cashtag">${esc(sessionData.cashApp.tag)}</p>
              <p>Send the stamped amount after you lock. Put the memo in the Cash App note.</p>
              <a class="btn" href="${esc(cashUrl)}" target="_blank" rel="noopener noreferrer" referrerpolicy="no-referrer">Open Cash App</a>
            </div>
          </div>
        </div>
        <div class="method-panel hidden" data-panel="deposit">
          <div class="deposit-card">
            <p class="kicker">ACH / bank transfer</p>
            <h2>Direct deposit to Chirombo Inc.</h2>
            <p>Routing and account numbers stay off this website. After lock, use the stamped memo. Encrypted deposit instructions go to your email from Chirombo Inc. only.</p>
          </div>
        </div>
        <form id="pay-form" class="pay-form" autocomplete="off">
          <h2>Shipping &amp; confirmation</h2>
          <div class="hp" aria-hidden="true">
            <label>Company<input name="company" tabindex="-1" autocomplete="off" /></label>
          </div>
          <div class="form-grid">
            <label>Full name<input name="name" required maxlength="80" autocomplete="name" /></label>
            <label>Email<input name="email" type="email" required maxlength="120" autocomplete="email" /></label>
            <label>Phone<input name="phone" required maxlength="20" inputmode="tel" autocomplete="tel" /></label>
            <label>City / State<input name="city" required maxlength="80" /></label>
            <label class="full">Street address<input name="address" required maxlength="160" autocomplete="street-address" /></label>
            <label class="full">Order note<textarea name="note" rows="3" maxlength="400" placeholder="Size notes only — never bank or card details"></textarea></label>
          </div>
          <label class="check">
            <input type="checkbox" name="confirm" required />
            I will only pay ${esc(CASH_APP_TAG)} or Chirombo Inc. I will not send cards or routing numbers through this site or DMs.
          </label>
          <p class="form-error hidden" data-pay-error></p>
          <button class="btn" type="submit" ${items.length ? "" : "disabled"}>Lock the bag</button>
        </form>
        <p id="pay-done" class="hidden success"></p>
      </section>
      <aside class="receipt">
        <p class="kicker">The Bag</p>
        <h2>Thank you for shopping with us!</h2>
        ${
          items.length
            ? items
                .map(
                  (item) => `
          <div class="receipt-row">
            <span>${esc(item.qty)}× ${esc(item.name)}<br /><em>${esc(item.color)} / ${esc(item.size)}</em></span>
            <strong>${esc(money(item.price * item.qty))}</strong>
          </div>`
                )
                .join("")
            : `<p class="muted">Nothing in the bag yet. <a href="shop.html">Shop the drop</a>.</p>`
        }
        <p class="total-row"><span>Due (server priced)</span><strong>${esc(money(total))}</strong></p>
      </aside>
    `;
    root.querySelectorAll("[data-method]").forEach((btn) => {
      btn.addEventListener("click", () => {
        method = btn.dataset.method;
        root.querySelectorAll("[data-method]").forEach((b) => b.classList.toggle("is-on", b === btn));
        root.querySelectorAll("[data-panel]").forEach((p) => {
          p.classList.toggle("hidden", p.dataset.panel !== method);
        });
      });
    });
    root.querySelector("#pay-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const form = e.target;
      const err = root.querySelector("[data-pay-error]");
      err.classList.add("hidden");
      const payload = {
        csrf: sessionData.csrf,
        method,
        company: form.company.value,
        name: form.name.value,
        email: form.email.value,
        phone: form.phone.value,
        city: form.city.value,
        address: form.address.value,
        note: form.note.value,
        claimedTotal: bagTotal(),
        items: readBag()
      };
      form.querySelector("button[type=submit]").disabled = true;
      try {
        const res = await fetch("/api/checkout/lock", {
          method: "POST",
          credentials: "same-origin",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!data.ok) throw new Error(data.error || "Lock failed");
        const done = root.querySelector("#pay-done");
        done.classList.remove("hidden");
        done.innerHTML = `Bag locked. Reference <strong>${esc(data.memo)}</strong>. Amount due <strong>${esc(money(data.amount))}</strong>. ${
          data.method === "cashapp"
            ? `Send only to <strong>${esc(data.cashApp.tag)}</strong>.`
            : `Payee <strong>${esc(data.payee)}</strong>. Wait for deposit instructions at your email.`
        }`;
        clearBag();
      } catch (error) {
        err.textContent = error.message;
        err.classList.remove("hidden");
        form.querySelector("button[type=submit]").disabled = false;
      }
    });
  };
  paint();
}

function bindContact() {
  const form = document.querySelector("form.contact-form");
  if (!form) return;
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const status = form.querySelector("[data-contact-status]") || document.createElement("p");
    status.dataset.contactStatus = "1";
    form.appendChild(status);
    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          company: form.company?.value || "",
          name: form.name.value,
          email: form.email.value,
          message: form.message.value
        })
      });
      const data = await res.json();
      if (!data.ok) throw new Error(data.error || "Send failed");
      status.className = "success";
      status.textContent = "Note received by Chirombo Inc.";
      form.reset();
    } catch (error) {
      status.className = "form-error";
      status.textContent = error.message + " If the lock is offline, email lovejoyc.design@gmail.com.";
    }
  });
}

document.addEventListener("DOMContentLoaded", () => {
  renderCatalog();
  renderProduct();
  renderBag();
  renderPayment();
  bindContact();
});
