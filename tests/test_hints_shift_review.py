"""Correzioni: indizio neutro, punteggio del turno calcolato dal server, ripasso degli errori, legittimi difficili."""
from phishlib import case_catalog as catalog
from phishlib import scenario_generator_it as generator, scenario_generator_en as generator_en


def _answer(client, case_id, right=True):
    full = generator_en.generate_from_id(case_id)
    says_phish = full["is_phishing"] if right else not full["is_phishing"]
    return client.post("/api/answer", json={"id": case_id, "verdict": "phish" if says_phish else "legit"}).get_json()


def test_email_hint_does_not_reveal_the_verdict(client):
    hints = set()
    for c in catalog.CASES:
        if c["channel"] == "email" and not generator.generate_from_id(c["id"]).get("attachment"):
            hints.add((c["phishing"], client.get("/api/hint/" + c["id"]).get_json()["hint"]))
        if len({ph for ph, _ in hints}) == 2:
            break
    assert len({h for _, h in hints}) == 1


def test_shift_bonus_comes_from_the_server_not_the_browser(client):
    items = client.get("/api/shift?n=4").get_json()["items"]
    # il browser dichiara 4 su 4 senza aver risposto: nessun bonus
    r = client.post("/api/shift/finish", json={"correct": 4, "total": 4}).get_json()
    assert r["bonus"] == 0 and r["correct"] == 0
    items = client.get("/api/shift?n=4").get_json()["items"]
    for it in items:
        _answer(client, it["id"], right=True)
    r = client.post("/api/shift/finish", json={"correct": 0, "total": 1}).get_json()
    assert r["bonus"] == 60 and r["correct"] == 4 == r["total"]


def test_daily_bonus_counts_only_real_answers(client):
    items = client.get("/api/shift?daily=1").get_json()["items"]
    _answer(client, items[0]["id"], right=True)
    _answer(client, items[1]["id"], right=False)
    r = client.post("/api/shift/finish", json={"daily": True, "correct": 5, "total": 5}).get_json()
    assert r["bonus"] == 50 + 1 * 20


def test_review_mode_replays_mistakes_until_solved(client):
    assert client.get("/api/next?review=1").status_code == 404
    s = client.get("/api/next?channel=call").get_json()
    _answer(client, s["id"], right=False)
    assert client.get("/api/meta").get_json()["mistakes"] == 1
    again = client.get("/api/next?review=1").get_json()
    assert again["id"] == s["id"]
    _answer(client, s["id"], right=True)
    assert client.get("/api/meta").get_json()["mistakes"] == 0
    assert client.get("/api/next?review=1").status_code == 404


def test_hard_legit_cases_have_a_harmless_red_flag():
    from phishlib.bilingual_template_tools import HARD_LEGIT
    expected = {lang: {w for _, w in HARD_LEGIT[lang].values()} for lang in ("it", "en")}
    checked = 0
    for c in catalog.CASES:
        if c["phishing"] or c["difficulty"] != "Expert" or c["channel"] == "qr":
            continue
        it, en = generator.generate_from_id(c["id"]), generator_en.generate_from_id(c["id"])
        assert it["why"][0] in expected["it"] and en["why"][0] in expected["en"]
        assert [b["type"] for b in it["body"]] == [b["type"] for b in en["body"]]
        checked += 1
    assert checked > 100
