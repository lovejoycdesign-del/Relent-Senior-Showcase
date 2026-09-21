const PRODUCTS = [
  {
    id: "forever-hoodie",
    name: "Forever Searching Hoodie",
    price: 70,
    type: "hoodie",
    group: "tops",
    departments: ["men", "women"],
    badge: "Core Drop",
    tagline: "420 GSM heavyweight fleece.",
    description:
      "Oversized streetwear hoodie with a distressed face graphic, red puff graffiti, and a full back eclipse print. Drop shoulder. Kangaroo pocket. The journey is endless, but so is the potential.",
    sizes: { men: ["S", "M", "L", "XL", "XXL"], women: ["XS", "S", "M", "L", "XL"] },
    colors: [
      { id: "vintage-black", name: "Vintage Black", image: "images/products/hoodie-black.jpg" },
      { id: "vintage-white", name: "Vintage White", image: "images/products/hoodie-white.jpg" },
      { id: "heather-grey", name: "Heather Grey", image: "images/products/hoodie-grey.jpg" }
    ]
  },
  {
    id: "relent-shirt",
    name: "Relent Work Shirt",
    price: 30,
    type: "shirt",
    group: "tops",
    departments: ["men", "women"],
    badge: "Essential",
    tagline: "Washed black. Built to last.",
    description:
      "Short-sleeve washed work shirt with Relent Studios on the chest and the Built Different globe mark on the back. EST. 2026. More than clothes. It's a standard.",
    sizes: { men: ["S", "M", "L", "XL", "XXL"], women: ["XS", "S", "M", "L", "XL"] },
    colors: [{ id: "washed-black", name: "Washed Black", image: "images/products/shirt-black.jpg" }]
  },
  {
    id: "forever-sweatpants",
    name: "Forever Searching Sweatpants",
    price: 50,
    type: "sweatpants",
    group: "bottoms",
    departments: ["men", "women"],
    badge: "Core Drop",
    tagline: "French terry. Drawcord. Standard.",
    description:
      "Heavyweight sweatpants with the Forever Searching graphic language — face and graffiti on the front, eclipse and wings on the back. Elastic waistband. Tapered cuff.",
    sizes: { men: ["S", "M", "L", "XL", "XXL"], women: ["XS", "S", "M", "L", "XL"] },
    colors: [
      { id: "jet-black", name: "Jet Black", image: "images/products/sweatpants-black.jpg" },
      { id: "heather-grey", name: "Heather Grey", image: "images/products/sweatpants-grey.jpg" },
      { id: "vintage-white", name: "Vintage White", image: "images/products/sweatpants-white.jpg" }
    ]
  },
  {
    id: "forever-shorts",
    name: "Forever Searching Shorts",
    price: 25,
    type: "shorts",
    group: "bottoms",
    departments: ["men", "women"],
    badge: "New Drop",
    tagline: "420 GSM french terry.",
    description:
      "Oversized french terry shorts with elastic waistband, drawcord, side pockets, and back pocket. Front face graphic with red puff print. Full back eclipse artwork.",
    sizes: { men: ["S", "M", "L", "XL", "XXL"], women: ["XS", "S", "M", "L", "XL"] },
    colors: [{ id: "vintage-black", name: "Vintage Black", image: "images/products/shorts-black.jpg" }]
  },
  {
    id: "relent-sweatsuit",
    name: "Relent x BD Sweatsuit",
    price: 120,
    type: "sweatsuit",
    group: "full-body",
    departments: ["men", "women"],
    badge: "The Suit",
    tagline: "Hoodie + sweats. One standard.",
    description:
      "Full sweatsuit: Relent Studios hoodie and matching pants with Built Different globe print on the back. Ships as a set. Heavyweight cotton fleece. Limited run.",
    sizes: { men: ["S", "M", "L", "XL", "XXL"], women: ["XS", "S", "M", "L", "XL"] },
    colors: [{ id: "jet-black", name: "Jet Black", image: "images/products/sweatsuit-black.jpg" }]
  },
  {
    id: "bd-cap",
    name: "Built Different Cap",
    price: 10,
    type: "cap",
    group: "hats",
    departments: ["men", "women"],
    badge: "New",
    tagline: "Washed cotton. BD mark.",
    description:
      "Distressed washed cap with the Built Different mark on the crown. One size with adjustable strap. Pair it with the hoodie or wear it solo.",
    sizes: { men: ["OS"], women: ["OS"] },
    colors: [{ id: "washed-black", name: "Washed Black", image: "images/products/cap-black.png" }]
  },
  {
    id: "bd-beanie",
    name: "Built Different Beanie",
    price: 10,
    type: "beanie",
    group: "hats",
    departments: ["men", "women"],
    badge: "New",
    tagline: "Knit cuff. MMXXIV.",
    description:
      "Heavy knit beanie with a folded cuff and Built Different lettering. Warm enough for Baltimore winters. Soft enough to live in.",
    sizes: { men: ["OS"], women: ["OS"] },
    colors: [{ id: "washed-black", name: "Washed Black", image: "images/products/beanie-black.png" }]
  }
];

function money(n) {
  return `$${Number(n).toFixed(2)}`;
}

function getProduct(id) {
  return PRODUCTS.find((p) => p.id === id);
}

function filterProducts({ dept, type, group } = {}) {
  if (dept === "women") return [];
  return PRODUCTS.filter((p) => {
    if (dept && !p.departments.includes(dept)) return false;
    if (type && p.type !== type) return false;
    if (group && p.group !== group) return false;
    if (dept && !type && !group && p.group === "hats") return false;
    return true;
  });
}

function productUrl(id, dept) {
  const d = dept || "men";
  return `product.html#${encodeURIComponent(id)}/${encodeURIComponent(d)}`;
}
