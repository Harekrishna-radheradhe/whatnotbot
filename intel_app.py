"""Giveaway Intel AI v1. Local manual-entry opportunity tracker.

This application does not access Whatnot accounts, scrape streams,
automatically enter giveaways, or claim to predict winning numbers.
Run: py -3.11 intel_app.py
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import math
import sqlite3
import threading
import webbrowser

from flask import Flask, jsonify, render_template, request

ROOT = Path(__file__).resolve().parent
DB = ROOT / "intel.sqlite3"
app = Flask(__name__, template_folder=str(ROOT / "templates"))
app.json.sort_keys = False
_lock = threading.Lock()


def connection():
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS opportunities(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                stream_url TEXT NOT NULL,
                entrants INTEGER,
                winners INTEGER,
                prize_value REAL,
                status TEXT NOT NULL DEFAULT 'watching',
                source TEXT NOT NULL DEFAULT 'manual',
                created_at TEXT NOT NULL
            )
        """)


def valid_whatnot_url(raw):
    try:
        value = str(raw or "").strip()
        parsed = urlparse(value)
        host = (parsed.hostname or "").lower()
        if parsed.scheme != "https" or host not in {"whatnot.com", "www.whatnot.com"}:
            return None
        if parsed.username or parsed.password or parsed.port:
            return None
        return value
    except (ValueError, TypeError):
        return None


def score(item):
    entrants = item["entrants"]
    winners = item["winners"]
    prize = item["prize_value"]
    probability = None
    expected = None
    if entrants is not None and winners is not None and entrants > 0:
        probability = min(1, winners / entrants)
        if prize is not None:
            expected = round(probability * prize, 2)
    return {
        **item,
        "probability": round(probability * 100, 5) if probability is not None else None,
        "expected_value": expected,
        "estimate": "Hypothetical equal-odds estimate, not verified odds.",
    }


@app.get("/")
def home():
    return render_template("intel.html")


@app.get("/api/intel/opportunities")
def list_opportunities():
    with connection() as conn:
        rows = conn.execute("SELECT * FROM opportunities ORDER BY created_at DESC, id DESC").fetchall()
    scored = [score(dict(row)) for row in rows]
    scored.sort(key=lambda x: (x["expected_value"] is not None,
                               x["expected_value"] or 0), reverse=True)
    return jsonify(scored)


@app.post("/api/intel/opportunities")
def add_opportunity():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title") or "").strip()[:140]
    url = valid_whatnot_url(data.get("stream_url"))
    if not title or not url:
        return jsonify(error="A title and an HTTPS whatnot.com link are required."), 400
    try:
        entrants = int(data["entrants"]) if data.get("entrants") not in (None, "") else None
        winners = int(data.get("winners") or 1)
        prize = float(data["prize_value"]) if data.get("prize_value") not in (None, "") else None
    except (ValueError, TypeError, OverflowError):
        return jsonify(error="Entrants, winners and value must be valid numbers."), 400
    if entrants is not None and not 1 <= entrants <= 100000000:
        return jsonify(error="Entrants must be between 1 and 100,000,000."), 400
    if not 1 <= winners <= 10000 or (entrants is not None and winners > entrants):
        return jsonify(error="Winners must be positive and no greater than entrants."), 400
    if prize is not None and (not math.isfinite(prize) or prize < 0 or prize > 1000000000):
        return jsonify(error="Prize value must be a non-negative finite number."), 400

    with _lock, connection() as conn:
        cur = conn.execute(
            """INSERT INTO opportunities
                (title, stream_url, entrants, winners, prize_value, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (title, url, entrants, winners, prize,
             datetime.now(timezone.utc).isoformat(timespec="seconds")))
        new_id = cur.lastrowid
        row = conn.execute("SELECT * FROM opportunities WHERE id=?", (new_id,)).fetchone()
    return jsonify(score(dict(row))), 201


@app.post("/api/intel/opportunities/<int:item_id>/status")
def update_status(item_id):
    data = request.get_json(silent=True) or {}
    value = data.get("status")
    if value not in ("watching", "entered", "closed", "won", "lost"):
        return jsonify(error="Unknown status."), 400
    with _lock, connection() as conn:
        cur = conn.execute("UPDATE opportunities SET status=? WHERE id=?", (value, item_id))
        if cur.rowcount == 0:
            return jsonify(error="Opportunity not found."), 404
    return jsonify(ok=True)


@app.delete("/api/intel/opportunities/<int:item_id>")
def delete_opportunity(item_id):
    with _lock, connection() as conn:
        cur = conn.execute("DELETE FROM opportunities WHERE id=?", (item_id,))
        if cur.rowcount == 0:
            return jsonify(error="Opportunity not found."), 404
    return jsonify(ok=True)


if __name__ == "__main__":
    init_db()
    print("Giveaway Intel AI: http://127.0.0.1:5055")
    print("Manual observation only. No auto-entry, site scraping or guaranteed wins.")
    app.run(host="127.0.0.1", port=5055, debug=False)
