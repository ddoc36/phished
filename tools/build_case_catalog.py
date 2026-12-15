"""Costruisce phishlib/case_catalog_1000.json: i 1000 casi del gioco, tutti diversi tra loro.

Uso:  python tools/build_case_catalog.py

Ogni caso è un id del generatore (g-<canale><livello><p|l>-<seed>), quindi esiste identico in
italiano e in inglese. Due casi non hanno mai la stessa "firma" (modello + azienda + variante del
testo), e dentro ogni gruppo i modelli vengono presi a turno, così nessun modello domina.
Il risultato è stabile: rilanciando lo script con gli stessi modelli si ottiene lo stesso file.
"""
import json
import os
import sys
from collections import OrderedDict, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from phishlib import scenario_generator_it as generator, scenario_generator_en as generator_en  # noqa: E402

# Quanti casi per canale, e quanti di phishing. Ogni gruppo è diviso in parti uguali tra i tre livelli.
PLAN = OrderedDict([("email", (400, 240)), ("sms", (220, 132)), ("whatsapp", (150, 100)), ("call", (130, 80)), ("qr", (100, 60))])
SEEDS = 6000


def split3(n):
    base = n // 3
    return [base + (1 if i < n % 3 else 0) for i in range(3)]


def template_of(sig):
    parts = sig.split(":")
    return parts[2]


def build():
    used, out = set(), []
    for channel, (total, phish) in PLAN.items():
        for phishing, count in ((True, phish), (False, total - phish)):
            for difficulty, quota in zip(generator.LEVELS, split3(count)):
                groups = defaultdict(list)
                for seed in range(1, SEEDS):
                    s = generator.generate(seed, difficulty, phishing, channel)
                    groups[template_of(s["sig"])].append((seed, s["sig"]))
                picked, order = [], sorted(groups)
                while len(picked) < quota:
                    progress = False
                    for tpl in order:
                        while groups[tpl]:
                            seed, sig = groups[tpl].pop(0)
                            if sig not in used:
                                used.add(sig)
                                picked.append((seed, sig))
                                progress = True
                                break
                        if len(picked) == quota:
                            break
                    if not progress:
                        raise SystemExit(f"Casi unici insufficienti: {channel} {difficulty} {phishing} ({len(picked)}/{quota})")
                for seed, sig in sorted(picked):
                    sid = generator.make_id(channel, difficulty, phishing, seed)
                    assert generator_en.generate(seed, difficulty, phishing, channel)["sig"] == sig
                    out.append({"id": sid, "channel": channel, "difficulty": difficulty, "phishing": phishing, "sig": sig})
    for i, c in enumerate(out, 1):
        c["no"] = i
    return out


if __name__ == "__main__":
    cases = build()
    path = os.path.join(ROOT, "phishlib", "case_catalog_1000.json")
    with open(path, "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in cases) + "\n]\n")
    print(f"{len(cases)} casi scritti in {path}")
