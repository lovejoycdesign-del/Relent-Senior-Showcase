const BAG_KEY = "bd_the_bag";

function sanitizeLine(raw) {
  if (!raw || typeof raw !== "object") return null;
  const product = getProduct(raw.id);
  if (!product) return null;
  const dept = product.departments.includes(raw.dept) ? raw.dept : product.departments[0];
  if (dept === "women") return null;
  const color = product.colors.find((c) => c.id === raw.colorId) || product.colors[0];
  const sizes = product.sizes[dept] || product.sizes.men;
  const size = sizes.includes(raw.size) ? raw.size : sizes[0];
  return {
    id: product.id,
    name: product.name,
    price: product.price,
    color: color.name,
    colorId: color.id,
    size,
    qty: allowedQty(raw.qty),
    image: color.image,
    dept
  };
}

function readBag() {
  try {
    const parsed = JSON.parse(localStorage.getItem(BAG_KEY) || "[]");
    if (!Array.isArray(parsed)) return [];
    return parsed.map(sanitizeLine).filter(Boolean);
  } catch {
    return [];
  }
}

function writeBag(items) {
  const clean = items.map(sanitizeLine).filter(Boolean);
  localStorage.setItem(BAG_KEY, JSON.stringify(clean));
  window.dispatchEvent(new Event("bd-bag-changed"));
}

function bagCount() {
  return readBag().reduce((sum, item) => sum + item.qty, 0);
}

function bagTotal() {
  return readBag().reduce((sum, item) => sum + item.price * item.qty, 0);
}

function addToBag(item) {
  const next = sanitizeLine(item);
  if (!next) return;
  const bag = readBag();
  const key = (x) => `${x.id}|${x.colorId}|${x.size}|${x.dept}`;
  const existing = bag.find((x) => key(x) === key(next));
  if (existing) existing.qty = allowedQty(existing.qty + next.qty);
  else bag.push(next);
  writeBag(bag);
}

function updateQty(index, qty) {
  const bag = readBag();
  if (!bag[index]) return;
  bag[index].qty = allowedQty(qty);
  writeBag(bag);
}

function removeFromBag(index) {
  const bag = readBag();
  bag.splice(index, 1);
  writeBag(bag);
}

function clearBag() {
  writeBag([]);
}
