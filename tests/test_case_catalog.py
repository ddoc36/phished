"""Il catalogo dei 1000 casi: unici, uguali nelle due lingue, senza ripetizioni per il giocatore."""
import json
import re
from collections import Counter

from phishlib import case_catalog as catalog
from phishlib import scenario_generator_it as generator, scenario_generator_en as generator_en
from phishlib.scenario_building_blocks import player_recipient

WHO = player_recipient("Sam Lee")


def test_there_are_1000_unique_cases():
    assert catalog.TOTAL == 1000
    assert len({c["id"] for c in catalog.CASES}) == 1000
    assert len({c["sig"] for c in catalog.CASES}) == 1000
    assert [c["no"] for c in catalog.CASES] == list(range(1, 1001))


def test_mix_of_channels_levels_and_verdicts():
    by_channel = Counter(c["channel"] for c in catalog.CASES)
    assert by_channel == {"email": 400, "sms": 220, "whatsapp": 150, "call": 130, "qr": 100}
    levels = Counter(c["difficulty"] for c in catalog.CASES)
    assert all(320 <= n <= 345 for n in levels.values())
    phishing = sum(c["phishing"] for c in catalog.CASES)
    assert 580 <= phishing <= 640


def test_every_case_is_the_same_in_italian_and_english():
    for c in catalog.CASES:
        a = generator.generate_from_id(c["id"], WHO)
        b = generator_en.generate_from_id(c["id"], WHO)
        assert a["sig"] == b["sig"] == c["sig"]
        assert a["is_phishing"] == b["is_phishing"] == c["phishing"]
        assert [x["type"] for x in a["body"]] == [x["type"] for x in b["body"]]
        assert len(a["links"]) == len(b["links"]) and a["time"] == b["time"]
        for s in (a, b):
            text = json.dumps(s, ensure_ascii=False)
            assert not re.search(r"\{[a-z_0-9]+\}", text), (c["id"], text[:200])
            assert "§" not in text and "\\u0000" not in text
            assert len(s["why"]) >= 2 and s["tip"] and s["technique"]


def test_the_same_template_and_company_never_repeat():
    keys = Counter(tuple(c["sig"].split(":")[:3]) + (c["sig"].split(":")[-1],) for c in catalog.CASES)
    # al massimo due casi per modello e azienda: la versione "rumorosa" e quella "calma" del testo
    assert max(keys.values()) <= 2


def test_cases_come_from_the_catalog_and_do_not_repeat(client):
    pool = [c for c in catalog.CASES if c["channel"] == "qr" and c["difficulty"] == "Expert"]
    seen = []
    for _ in range(len(pool)):
        s = client.get("/api/next?difficulty=Expert&channel=qr").get_json()
        assert s["no"] and s["total"] == 1000
        assert s["id"] not in seen
        seen.append(s["id"])
        client.post("/api/answer", json={"id": s["id"], "verdict": "phish"})
    assert sorted(seen) == sorted(c["id"] for c in pool)
    # finiti i casi nuovi, il gioco continua ripescando dal gruppo
    assert client.get("/api/next?difficulty=Expert&channel=qr").get_json()["id"] in seen
    assert client.get("/api/profile").get_json()["seen"] == len(pool)


def test_seen_cases_survive_export_and_import(client):
    s = client.get("/api/next?channel=sms").get_json()
    client.post("/api/answer", json={"id": s["id"], "verdict": "phish"})
    exported = json.loads(client.get("/api/save/export").get_data(as_text=True))
    assert exported["profile"]["seen"] == [s["no"]]
    raw = dict(exported["profile"], seen=[s["no"], "x", True, -4, 7])
    client.post("/api/save/import", json={"profile": raw})
    assert client.get("/api/profile").get_json()["seen"] == 2


def test_shift_uses_catalog_emails(client):
    items = client.get("/api/shift?n=6").get_json()["items"]
    assert len(items) == 6 and len({i["id"] for i in items}) == 6
    assert all(i["no"] and catalog.BY_ID[i["id"]]["channel"] == "email" for i in items)
