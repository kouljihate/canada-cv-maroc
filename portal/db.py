# -*- coding: utf-8 -*-
"""SQLite database object for the portal.

Usage:
    from db import db
    db.init()
    order = db.create_order(...)
All data access goes through the single object `db` (class Database).
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = Path(__file__).resolve().parent
PBKDF2_ITER = 200_000
PASSWORD_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
TZ_NAME = os.getenv("TZ", "Africa/Casablanca")


class Database:
    """One object for every read and write in the portal database."""

    def __init__(self, path: str | Path | None = None):
        self._path = Path(path) if path else None

    # -----------------------------------------------------------------------
    # Connection and time
    # -----------------------------------------------------------------------

    @property
    def path(self) -> Path:
        if self._path:
            return self._path
        raw = os.getenv("CV_DB_PATH")
        return Path(raw) if raw else (BASE / "data" / "cv_services.db")

    def now(self) -> str:
        try:
            return datetime.now(ZoneInfo(TZ_NAME)).strftime("%Y-%m-%d %H:%M")
        except Exception:
            return datetime.now().strftime("%Y-%m-%d %H:%M")

    def _year(self) -> str:
        try:
            return str(datetime.now(ZoneInfo(TZ_NAME)).year)
        except Exception:
            return str(datetime.now().year)

    def connect(self) -> sqlite3.Connection:
        path = self.path
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path, timeout=20)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # -----------------------------------------------------------------------
    # Schema and admin seed
    # -----------------------------------------------------------------------

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ref TEXT UNIQUE NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT,
        position TEXT NOT NULL,
        pack TEXT NOT NULL,
        price INTEGER NOT NULL,
        notes TEXT,
        lang TEXT NOT NULL DEFAULT 'fr',
        status TEXT NOT NULL DEFAULT 'new',
        payment_method TEXT,
        payment_ref TEXT,
        admin_note TEXT
    );
    CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL REFERENCES orders(id),
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TEXT NOT NULL,
        last_login TEXT
    );
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL REFERENCES orders(id),
        kind TEXT NOT NULL,
        title TEXT NOT NULL,
        content_json TEXT NOT NULL,
        filename TEXT NOT NULL,
        visible INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        UNIQUE(order_id, kind)
    );
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL REFERENCES orders(id),
        sender TEXT NOT NULL,
        body TEXT NOT NULL,
        created_at TEXT NOT NULL,
        read INTEGER NOT NULL DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS status_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL REFERENCES orders(id),
        status TEXT NOT NULL,
        note TEXT,
        changed_at TEXT NOT NULL
    );
    """

    def init(self) -> None:
        """Create the tables and the first admin account (from env vars)."""
        conn = self.connect()
        try:
            conn.executescript(self.SCHEMA)
            if not conn.execute("SELECT 1 FROM admins LIMIT 1").fetchone():
                username = (os.getenv("ADMIN_USERNAME") or "admin").strip() or "admin"
                password = os.getenv("ADMIN_PASSWORD") or "admin123"
                conn.execute(
                    "INSERT INTO admins (username, password_hash, created_at) VALUES (?, ?, ?)",
                    (username, self.hash_password(password), self.now()),
                )
            conn.commit()
        finally:
            conn.close()

    # -----------------------------------------------------------------------
    # Passwords and credentials
    # -----------------------------------------------------------------------

    @staticmethod
    def hash_password(password: str) -> str:
        salt = secrets.token_bytes(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITER)
        return f"pbkdf2_sha256${PBKDF2_ITER}${salt.hex()}${digest.hex()}"

    @staticmethod
    def verify_password(password: str, stored: str) -> bool:
        try:
            algo, iterations, salt_hex, digest_hex = (stored or "").split("$")
            if algo != "pbkdf2_sha256":
                return False
            calc = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), int(iterations)
            )
            return hmac.compare_digest(calc.hex(), digest_hex)
        except (ValueError, TypeError):
            return False

    @staticmethod
    def gen_password() -> str:
        blocks = ["".join(secrets.choice(PASSWORD_ALPHABET) for _ in range(4)) for _ in range(2)]
        return "-".join(blocks)

    @staticmethod
    def _slug(text: str) -> str:
        text = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
        return re.sub(r"[^a-zA-Z0-9]+", "", text).lower()

    # -----------------------------------------------------------------------
    # Admins
    # -----------------------------------------------------------------------

    def get_admin(self, username: str):
        conn = self.connect()
        try:
            row = conn.execute(
                "SELECT * FROM admins WHERE username = ?", ((username or "").strip(),)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def verify_admin(self, username: str, password: str):
        admin = self.get_admin(username)
        if admin and self.verify_password(password, admin["password_hash"]):
            return admin
        return None

    def set_admin_password(self, admin_id: int, new_password: str) -> None:
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE admins SET password_hash = ? WHERE id = ?",
                (self.hash_password(new_password), admin_id),
            )
            conn.commit()
        finally:
            conn.close()

    # -----------------------------------------------------------------------
    # Orders
    # -----------------------------------------------------------------------

    def get_order(self, order_id: int) -> dict:
        conn = self.connect()
        try:
            row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
            return dict(row) if row else {}
        finally:
            conn.close()

    def list_orders(self, status: str | None = None) -> list[dict]:
        conn = self.connect()
        try:
            if status:
                rows = conn.execute(
                    "SELECT * FROM orders WHERE status = ? ORDER BY id DESC", (status,)
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM orders ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def count_orders_by_status(self) -> dict:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT status, COUNT(*) AS n FROM orders GROUP BY status"
            ).fetchall()
            return {r["status"]: r["n"] for r in rows}
        finally:
            conn.close()

    def _new_ref(self, conn) -> str:
        prefix = f"CCM-{self._year()}-"
        n = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] + 1
        while True:
            ref = f"{prefix}{n:04d}"
            if not conn.execute("SELECT 1 FROM orders WHERE ref = ?", (ref,)).fetchone():
                return ref
            n += 1

    def create_order(self, *, name, phone, email, position, pack, price, notes, lang) -> dict:
        conn = self.connect()
        try:
            ref = self._new_ref(conn)
            ts = self.now()
            cur = conn.execute(
                """INSERT INTO orders
                   (ref, created_at, updated_at, name, phone, email, position, pack, price, notes, lang, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'new')""",
                (ref, ts, ts, name.strip(), phone.strip(), (email or "").strip(),
                 position.strip(), pack, int(price), (notes or "").strip(), lang),
            )
            order_id = cur.lastrowid
            conn.execute(
                "INSERT INTO status_history (order_id, status, note, changed_at) VALUES (?, 'new', ?, ?)",
                (order_id, "", ts),
            )
            conn.commit()
            return self.get_order(order_id)
        finally:
            conn.close()

    def update_status(self, order_id: int, status: str, note: str = "") -> None:
        current = self.get_order(order_id)
        if not current:
            return
        ts = self.now()
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE orders SET status = ?, updated_at = ? WHERE id = ?",
                (status, ts, order_id),
            )
            if status != current["status"] or (note or "").strip():
                conn.execute(
                    "INSERT INTO status_history (order_id, status, note, changed_at) VALUES (?, ?, ?, ?)",
                    (order_id, status, (note or "").strip(), ts),
                )
            conn.commit()
        finally:
            conn.close()

    def set_payment(self, order_id: int, method: str, reference: str) -> None:
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE orders SET payment_method = ?, payment_ref = ?, updated_at = ? WHERE id = ?",
                ((method or "").strip(), (reference or "").strip(), self.now(), order_id),
            )
            conn.commit()
        finally:
            conn.close()

    def set_admin_note(self, order_id: int, note: str) -> None:
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE orders SET admin_note = ?, updated_at = ? WHERE id = ?",
                ((note or "").strip(), self.now(), order_id),
            )
            conn.commit()
        finally:
            conn.close()

    def history(self, order_id: int) -> list[dict]:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT * FROM status_history WHERE order_id = ? ORDER BY id ASC", (order_id,)
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    # -----------------------------------------------------------------------
    # Client credentials
    # -----------------------------------------------------------------------

    def get_customer(self, customer_id: int):
        conn = self.connect()
        try:
            row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def get_customer_by_username(self, username: str):
        conn = self.connect()
        try:
            row = conn.execute(
                "SELECT * FROM customers WHERE username = ?", ((username or "").strip(),)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def get_customer_by_order(self, order_id: int):
        conn = self.connect()
        try:
            row = conn.execute(
                "SELECT * FROM customers WHERE order_id = ? ORDER BY id DESC LIMIT 1", (order_id,)
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def _unique_username(self, conn, name: str, ref: str) -> str:
        first = self._slug((name or "").split(" ")[0]) or "client"
        digits = self._slug(ref)[-4:] or "0001"
        base = f"{first}-{digits}"
        candidate = base
        i = 1
        while conn.execute("SELECT 1 FROM customers WHERE username = ?", (candidate,)).fetchone():
            i += 1
            candidate = f"{base}-{i}"
        return candidate

    def create_customer(self, order_id: int) -> dict:
        """Create a client login for an order. Returns username + plain password once."""
        order = self.get_order(order_id)
        if not order:
            raise ValueError("Order not found")
        conn = self.connect()
        try:
            username = self._unique_username(conn, order["name"], order["ref"])
            password = self.gen_password()
            conn.execute(
                """INSERT INTO customers
                   (order_id, name, phone, email, username, password_hash, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (order_id, order["name"], order["phone"], order["email"] or "",
                 username, self.hash_password(password), self.now()),
            )
            conn.commit()
            return {"username": username, "password": password}
        finally:
            conn.close()

    def reset_customer_password(self, customer_id: int) -> str:
        password = self.gen_password()
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE customers SET password_hash = ? WHERE id = ?",
                (self.hash_password(password), customer_id),
            )
            conn.commit()
        finally:
            conn.close()
        return password

    def change_customer_password(self, customer_id: int, current_password: str, new_password: str) -> bool:
        customer = self.get_customer(customer_id)
        if not customer or not self.verify_password(current_password, customer["password_hash"]):
            return False
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE customers SET password_hash = ? WHERE id = ?",
                (self.hash_password(new_password), customer_id),
            )
            conn.commit()
        finally:
            conn.close()
        return True

    def touch_customer_login(self, customer_id: int) -> None:
        conn = self.connect()
        try:
            conn.execute("UPDATE customers SET last_login = ? WHERE id = ?", (self.now(), customer_id))
            conn.commit()
        finally:
            conn.close()

    # -----------------------------------------------------------------------
    # Documents
    # -----------------------------------------------------------------------

    @staticmethod
    def _row_to_document(row) -> dict:
        doc = dict(row)
        try:
            doc["content"] = json.loads(doc["content_json"])
        except (ValueError, TypeError):
            doc["content"] = {}
        return doc

    def save_document(self, order_id: int, kind: str, title: str, content: dict, filename: str, visible: bool) -> None:
        ts = self.now()
        conn = self.connect()
        try:
            conn.execute(
                """INSERT INTO documents
                   (order_id, kind, title, content_json, filename, visible, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(order_id, kind) DO UPDATE SET
                     title = excluded.title,
                     content_json = excluded.content_json,
                     filename = excluded.filename,
                     updated_at = excluded.updated_at""",
                (order_id, kind, title, json.dumps(content, ensure_ascii=False), filename,
                 1 if visible else 0, ts, ts),
            )
            if visible:
                conn.execute(
                    "UPDATE documents SET visible = 1 WHERE order_id = ? AND kind = ?",
                    (order_id, kind),
                )
            conn.commit()
        finally:
            conn.close()

    def get_document(self, order_id: int, kind: str):
        conn = self.connect()
        try:
            row = conn.execute(
                "SELECT * FROM documents WHERE order_id = ? AND kind = ?", (order_id, kind)
            ).fetchone()
            return self._row_to_document(row) if row else None
        finally:
            conn.close()

    def list_documents(self, order_id: int, visible_only: bool = False) -> list[dict]:
        conn = self.connect()
        try:
            if visible_only:
                rows = conn.execute(
                    "SELECT * FROM documents WHERE order_id = ? AND visible = 1 ORDER BY id ASC",
                    (order_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM documents WHERE order_id = ? ORDER BY id ASC", (order_id,)
                ).fetchall()
            return [self._row_to_document(r) for r in rows]
        finally:
            conn.close()

    def set_document_visibility(self, order_id: int, kind: str, visible: bool) -> None:
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE documents SET visible = ?, updated_at = ? WHERE order_id = ? AND kind = ?",
                (1 if visible else 0, self.now(), order_id, kind),
            )
            conn.commit()
        finally:
            conn.close()

    # -----------------------------------------------------------------------
    # Messages (follow-up thread between the client and the admin)
    # -----------------------------------------------------------------------

    def add_message(self, order_id: int, sender: str, body: str) -> None:
        body = (body or "").strip()
        if not body:
            return
        conn = self.connect()
        try:
            conn.execute(
                "INSERT INTO messages (order_id, sender, body, created_at, read) VALUES (?, ?, ?, ?, ?)",
                (order_id, sender, body, self.now(), 0),
            )
            conn.commit()
        finally:
            conn.close()

    def list_messages(self, order_id: int) -> list[dict]:
        conn = self.connect()
        try:
            rows = conn.execute(
                "SELECT * FROM messages WHERE order_id = ? ORDER BY id ASC", (order_id,)
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def unread_client_messages(self) -> int:
        conn = self.connect()
        try:
            row = conn.execute(
                "SELECT COUNT(*) AS n FROM messages WHERE sender = 'client' AND read = 0"
            ).fetchone()
            return int(row["n"])
        finally:
            conn.close()

    def mark_messages_read(self, order_id: int) -> None:
        conn = self.connect()
        try:
            conn.execute(
                "UPDATE messages SET read = 1 WHERE order_id = ? AND sender = 'client'",
                (order_id,),
            )
            conn.commit()
        finally:
            conn.close()


# The one database object used by the whole portal.
db = Database()
