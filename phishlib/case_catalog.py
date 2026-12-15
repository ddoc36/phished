"""I 1000 casi del gioco (case_catalog_1000.json, creato da tools/build_case_catalog.py).

Ogni caso è un id del generatore, quindi esiste identico in italiano e in inglese e viene
personalizzato con il nome del giocatore al momento. Il gioco pesca da qui, dando la precedenza
ai casi che il giocatore non ha ancora visto.
"""
import json
import os
import random

with open(os.path.join(os.path.dirname(__file__), "case_catalog_1000.json"), encoding="utf-8") as _f:
    CASES = json.load(_f)

TOTAL = len(CASES)
BY_ID = {c["id"]: c for c in CASES}


def number(case_id):
    """Numero del caso nel catalogo (1-1000), oppure None se non ne fa parte."""
    c = BY_ID.get(case_id)
    return c["no"] if c else None


def choose(rng=random, difficulty=None, channel=None, phishing=None, seen=(), exclude=(), recent=""):
    """Sceglie un caso che rispetta i filtri, preferendo quelli non ancora visti e diversi dall'ultimo (recent)."""
    pool = [c for c in CASES
            if (difficulty is None or c["difficulty"] == difficulty)
            and (channel is None or c["channel"] == channel)
            and (phishing is None or c["phishing"] == phishing)
            and c["id"] not in exclude]
    if not pool:
        return None
    seen = set(seen)
    fresh = [c for c in pool if c["no"] not in seen]
    pool = fresh or pool
    return rng.choice([c for c in pool if c["id"] != recent] or pool)
