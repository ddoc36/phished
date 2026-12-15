"""Archivio dei progressi: un piccolo database SQLite.

Ogni giocatore è identificato da un codice di salvataggio casuale di 12 caratteri
(es. PH-K7QM-2XWD-9RTA). Il codice è anche il segreto che apre il salvataggio:
si conserva in un cookie di lunga durata e si può digitare su un altro dispositivo.
"""
import json
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # senza lettere/numeri ambigui (0 O 1 I)
CODE_LEN = 12


def new_code():
    return "".join(secrets.choice(ALPHABET) for _ in range(CODE_LEN))


def normalize_code(raw):
    """Restituisce il codice grezzo di 12 caratteri oppure None se non è valido."""
    if not isinstance(raw, str):
        return None
    clean = re.sub(r"[^A-Za-z0-9]", "", raw).upper()
    if len(clean) == CODE_LEN + 2 and clean[:2] in ("PG", "NF", "PH"):
        clean = clean[2:]
    if len(clean) != CODE_LEN or any(c not in ALPHABET for c in clean):
        return None
    return clean


def format_code(code):
    return "PH-" + "-".join(code[i:i + 4] for i in range(0, CODE_LEN, 4))


class Store:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with closing(self._conn()) as c, c:
            c.execute("CREATE TABLE IF NOT EXISTS players (id TEXT PRIMARY KEY, data TEXT NOT NULL, updated REAL NOT NULL)")

    def _conn(self):
        return sqlite3.connect(self.path, timeout=10)

    def load(self, code):
        with closing(self._conn()) as c:
            row = c.execute("SELECT data, updated FROM players WHERE id = ?", (code,)).fetchone()
        if not row:
            return None
        try:
            return {"data": json.loads(row[0]), "updated": row[1]}
        except ValueError:
            return None

    def save(self, code, data):
        with closing(self._conn()) as c, c:
            c.execute("INSERT OR REPLACE INTO players (id, data, updated) VALUES (?, ?, ?)", (code, json.dumps(data, ensure_ascii=False), time.time()))

    def exists(self, code):
        with closing(self._conn()) as c:
            return c.execute("SELECT 1 FROM players WHERE id = ?", (code,)).fetchone() is not None
