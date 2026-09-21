const CASH_APP_URL = "https://cash.app/$legenddakidd";
const CASH_APP_TAG = "$legenddakidd";
const MAX_QTY = 10;

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function safeImage(src) {
  const value = String(src || "");
  return value.startsWith("images/products/") ? value : "images/logo.jpg";
}

function allowedQty(n) {
  const qty = Math.floor(Number(n) || 1);
  return Math.min(MAX_QTY, Math.max(1, qty));
}

function isCashAppUrl(url) {
  try {
    const parsed = new URL(url);
    return parsed.protocol === "https:" && parsed.hostname === "cash.app" && parsed.pathname === "/$legenddakidd";
  } catch {
    return false;
  }
}
