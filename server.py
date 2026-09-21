from __future__ import annotations

import hmac
import hashlib
import json
import os
import re
import secrets
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_from_directory, session

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
ORDERS = DATA / "orders.jsonl"
SECRET_FILE = ROOT / ".secret"
BLOCKED = {".env", ".secret", ".git", "data", "server.py", "requirements.txt"}

CASH_APP_TAG = "legenddakidd"
CASH_APP_URL = "https://cash.app/$legenddakidd"
PAYEE = "Chirombo Inc."
MAX_QTY = 10
MAX_NOTE = 400
RATE_WINDOW = 600
RATE_MAX = 8

CATALOG = {
    "forever-hoodie": {
        "name": "Forever Searching Hoodie",
        "price": 70,
        "departments": ["men", "women"],
        "sizes": {"men": ["S", "M", "L", "XL", "XXL"], "women": ["XS", "S", "M", "L", "XL"]},
        "colors": {
            "vintage-black": {"name": "Vintage Black", "image": "images/products/hoodie-black.jpg"},
            "vintage-white": {"name": "Vintage White", "image": "images/products/hoodie-white.jpg"},
            "heather-grey": {"name": "Heather Grey", "image": "images/products/hoodie-grey.jpg"},
        },
    },
    "relent-shirt": {
        "name": "Relent Work Shirt",
        "price": 30,
        "departments": ["men", "women"],
        "sizes": {"men": ["S", "M", "L", "XL", "XXL"], "women": ["XS", "S", "M", "L", "XL"]},
        "colors": {"washed-black": {"name": "Washed Black", "image": "images/products/shirt-black.jpg"}},
    },
    "forever-sweatpants": {
        "name": "Forever Searching Sweatpants",
        "price": 50,
        "departments": ["men", "women"],
        "sizes": {"men": ["S", "M", "L", "XL", "XXL"], "women": ["XS", "S", "M", "L", "XL"]},
        "colors": {
            "jet-black": {"name": "Jet Black", "image": "images/products/sweatpants-black.jpg"},
            "heather-grey": {"name": "Heather Grey", "image": "images/products/sweatpants-grey.jpg"},
            "vintage-white": {"name": "Vintage White", "image": "images/products/sweatpants-white.jpg"},
        },
    },
    "forever-shorts": {
        "name": "Forever Searching Shorts",
        "price": 25,
        "departments": ["men", "women"],
        "sizes": {"men": ["S", "M", "L", "XL", "XXL"], "women": ["XS", "S", "M", "L", "XL"]},
        "colors": {"vintage-black": {"name": "Vintage Black", "image": "images/products/shorts-black.jpg"}},
    },
    "relent-sweatsuit": {
        "name": "Relent x BD Sweatsuit",
        "price": 120,
        "departments": ["men", "women"],
        "sizes": {"men": ["S", "M", "L", "XL", "XXL"], "women": ["XS", "S", "M", "L", "XL"]},
        "colors": {"jet-black": {"name": "Jet Black", "image": "images/products/sweatsuit-black.jpg"}},
    },
    "bd-cap": {
        "name": "Relent Cap",
        "price": 10,
        "departments": ["men", "women"],
        "sizes": {"men": ["OS"], "women": ["OS"]},
        "colors": {"washed-black": {"name": "Washed Black", "image": "images/products/cap-black.png"}},
    },
    "bd-beanie": {
        "name": "Relent Beanie",
        "price": 10,
        "departments": ["men", "women"],
        "sizes": {"men": ["OS"], "women": ["OS"]},
        "colors": {"washed-black": {"name": "Washed Black", "image": "images/products/beanie-black.png"}},
    },
}

EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,255}\.[^@\s]{2,64}$")
PHONE_RE = re.compile(r"^[0-9+().\-\s]{7,20}$")
NAME_RE = re.compile(r"^[A-Za-z0-9 .,'-]{2,80}$")

app = Flask(__name__, static_folder=None)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = False
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024


def secret_key() -> str:
    if SECRET_FILE.exists():
        return SECRET_FILE.read_text(encoding="utf-8").strip()
    key = secrets.token_hex(32)
    SECRET_FILE.write_text(key, encoding="utf-8")
    return key


app.secret_key = os.environ.get("BD_SECRET") or secret_key()
_hits: dict[str, deque[float]] = defaultdict(deque)


def client_ip() -> str:
    return request.headers.get("X-Forwarded-For", request.remote_addr or "0").split(",")[0].strip()


def rate_ok() -> bool:
    now = time.time()
    bucket = _hits[client_ip()]
    while bucket and now - bucket[0] > RATE_WINDOW:
        bucket.popleft()
    if len(bucket) >= RATE_MAX:
        return False
    bucket.append(now)
    return True


def sign(order_id: str, amount_cents: int, method: str) -> str:
    msg = f"{order_id}|{amount_cents}|{method}".encode()
    return hmac.new(app.secret_key.encode(), msg, hashlib.sha256).hexdigest()[:20]


def sanitize_line(raw: dict) -> dict | None:
    if not isinstance(raw, dict):
        return None
    sku = str(raw.get("id") or "")
    product = CATALOG.get(sku)
    if not product:
        return None
    dept = str(raw.get("dept") or "men")
    if dept not in product["departments"] or dept == "women":
        return None
    color_id = str(raw.get("colorId") or "")
    color = product["colors"].get(color_id)
    if not color:
        return None
    size = str(raw.get("size") or "")
    if size not in product["sizes"][dept]:
        return None
    try:
        qty = int(raw.get("qty") or 0)
    except (TypeError, ValueError):
        return None
    if qty < 1 or qty > MAX_QTY:
        return None
    return {
        "id": sku,
        "name": product["name"],
        "price": product["price"],
        "color": color["name"],
        "colorId": color_id,
        "size": size,
        "qty": qty,
        "image": color["image"],
        "dept": dept,
    }


def clean_text(value: str, pattern: re.Pattern[str], fallback: str = "") -> str:
    text = (value or "").strip()
    return text if pattern.fullmatch(text) else fallback


def security_headers(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=()"
    resp.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "img-src 'self' data:; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
        "font-src https://fonts.gstatic.com; "
        "script-src 'self'; "
        "connect-src 'self'; "
        "form-action 'self' https://cash.app; "
        "frame-ancestors 'none'; "
        "base-uri 'self'"
    )
    return resp


@app.after_request
def add_headers(resp):
    return security_headers(resp)


def qr_data_uri() -> str | None:
    try:
        import io
        import qrcode

        img = qrcode.make(CASH_APP_URL)
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        import base64

        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return None


@app.get("/api/checkout/session")
def checkout_session():
    token = secrets.token_urlsafe(24)
    session["csrf"] = token
    session["csrf_at"] = time.time()
    return jsonify(
        {
            "ok": True,
            "csrf": token,
            "payee": PAYEE,
            "cashApp": {"tag": f"${CASH_APP_TAG}", "url": CASH_APP_URL},
            "qr": qr_data_uri(),
            "rules": {
                "neverCollectCards": True,
                "neverCollectRouting": True,
                "serverPriced": True,
                "maxQty": MAX_QTY,
            },
        }
    )


@app.post("/api/checkout/lock")
def checkout_lock():
    if not rate_ok():
        return jsonify({"ok": False, "error": "Too many attempts. Wait and try again."}), 429
    body = request.get_json(silent=True) or {}
    if body.get("company") or body.get("website"):
        return jsonify({"ok": False, "error": "Rejected."}), 400
    csrf = body.get("csrf") or ""
    if not csrf or csrf != session.get("csrf"):
        return jsonify({"ok": False, "error": "Session expired. Refresh payment and lock again."}), 403
    if time.time() - float(session.get("csrf_at") or 0) > 1800:
        return jsonify({"ok": False, "error": "Session expired. Refresh payment and lock again."}), 403

    method = body.get("method") if body.get("method") in {"cashapp", "deposit"} else ""
    if not method:
        return jsonify({"ok": False, "error": "Choose Cash App or direct deposit."}), 400

    name = clean_text(str(body.get("name") or ""), NAME_RE)
    email = clean_text(str(body.get("email") or "").lower(), EMAIL_RE)
    phone = clean_text(str(body.get("phone") or ""), PHONE_RE)
    city = str(body.get("city") or "").strip()[:80]
    address = str(body.get("address") or "").strip()[:160]
    note = str(body.get("note") or "").strip()[:MAX_NOTE]
    if not name or not email or not phone or len(city) < 3 or len(address) < 6:
        return jsonify({"ok": False, "error": "Check name, email, phone, and address."}), 400

    banned = ("card", "cvv", "routing", "account number", "ssn")
    blob = f"{note} {address}".lower()
    if any(word in blob for word in banned):
        return jsonify({"ok": False, "error": "Do not send card or bank numbers through this form."}), 400

    lines = [sanitize_line(item) for item in (body.get("items") or [])]
    if not all(lines) or not lines:
        return jsonify({"ok": False, "error": "The bag failed security check. Remove unknown pieces and try again."}), 400
    claimed = body.get("claimedTotal")
    total = sum(item["price"] * item["qty"] for item in lines)
    if claimed is not None:
        try:
            if abs(float(claimed) - total) > 0.009:
                return jsonify({"ok": False, "error": "Price mismatch. The bag was re-priced by the house."}), 400
        except (TypeError, ValueError):
            return jsonify({"ok": False, "error": "Price mismatch."}), 400

    order_id = "BD-" + secrets.token_hex(4).upper()
    amount_cents = int(round(total * 100))
    stamp = sign(order_id, amount_cents, method)
    record = {
        "id": order_id,
        "stamp": stamp,
        "created": datetime.now(timezone.utc).isoformat(),
        "method": method,
        "amount": total,
        "items": lines,
        "ship": {"name": name, "email": email, "phone": phone, "city": city, "address": address},
        "note": note,
        "ip_hash": hashlib.sha256(client_ip().encode()).hexdigest()[:16],
    }
    with ORDERS.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
    session.pop("csrf", None)
    return jsonify(
        {
            "ok": True,
            "orderId": order_id,
            "stamp": stamp,
            "amount": total,
            "method": method,
            "payee": PAYEE,
            "cashApp": {"tag": f"${CASH_APP_TAG}", "url": CASH_APP_URL},
            "memo": f"{order_id}-{stamp}",
        }
    )


@app.post("/api/contact")
def contact():
    if not rate_ok():
        return jsonify({"ok": False, "error": "Too many attempts."}), 429
    body = request.get_json(silent=True) or {}
    if body.get("company") or body.get("website"):
        return jsonify({"ok": False, "error": "Rejected."}), 400
    name = clean_text(str(body.get("name") or ""), NAME_RE)
    email = clean_text(str(body.get("email") or "").lower(), EMAIL_RE)
    message = str(body.get("message") or "").strip()[:1000]
    if not name or not email or len(message) < 8:
        return jsonify({"ok": False, "error": "Fill name, email, and a real message."}), 400
    with (DATA / "inbox.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"name": name, "email": email, "message": message, "at": datetime.now(timezone.utc).isoformat()}) + "\n")
    return jsonify({"ok": True})


@app.route("/", defaults={"path": "index.html"})
@app.route("/<path:path>")
def public(path: str):
    first = path.split("/")[0]
    if first in BLOCKED or path.startswith(".") or ".." in path:
        abort(404)
    target = ROOT / path
    if target.is_dir():
        abort(404)
    if not target.exists():
        abort(404)
    return send_from_directory(ROOT, path)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5174, debug=False)
