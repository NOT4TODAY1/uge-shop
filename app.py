"""UGE Shop - Flask service secured for TP3."""

import os
import sqlite3
import requests

from pathlib import Path
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash

app = Flask(__name__)


def read_secret(name, required=False):
    """Read a Kubernetes-mounted secret, with environment fallback."""
    secret_file = Path("/run/secrets") / name

    if secret_file.is_file():
        value = secret_file.read_text(encoding="utf-8").strip()
    else:
        value = os.environ.get(name)

    if required and not value:
        raise RuntimeError(f"Required secret {name} is missing")

    return value


app.config["SECRET_KEY"] = read_secret("FLASK_SECRET_KEY", required=True)
PAYMENT_API_TOKEN = read_secret("PAYMENT_API_TOKEN")

DB = os.environ.get("DB_PATH", "shop.db")


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


@app.route("/register", methods=["POST"])
def register():
    u = request.form["user"]
    p = request.form["password"]

    h = generate_password_hash(p, method="pbkdf2:sha256:600000")

    with db() as con:
        con.execute(
            "INSERT INTO users(name, pwd) VALUES (?, ?)",
            (u, h)
        )

    return "ok"


@app.route("/products")
def products():
    q = request.args.get("q", "")

    with db() as con:
        rows = con.execute(
            "SELECT id, name, price FROM products WHERE name LIKE ?",
            ("%" + q + "%",)
        ).fetchall()

    return jsonify([dict(r) for r in rows])


@app.route("/pay", methods=["POST"])
def pay():
    if not PAYMENT_API_TOKEN:
        return jsonify({"error": "Payment service unavailable"}), 503

    r = requests.post(
        "https://payments.example/charge",
        json=request.json,
        headers={"Authorization": f"Bearer {PAYMENT_API_TOKEN}"},
        verify=True,
        timeout=5
    )

    return r.text, r.status_code


@app.route("/health")
def health():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
