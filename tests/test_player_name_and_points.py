"""Nome del giocatore nei casi, punti per difficoltà e menu della lingua."""
import json

import pytest

from phishlib import scenario_generator_it as generator, scenario_generator_en as generator_en
from phishlib.scenario_building_blocks import PEOPLE, player_recipient, recipient_for


def _case(client, difficulty, channel="email"):
    return client.get(f"/api/next?channel={channel}&difficulty={difficulty}").get_json()


def test_name_is_asked_and_saved(client):
    meta = client.get("/api/meta").get_json()
    assert meta["player"] == "" and meta["name_asked"] is False
    r = client.post("/api/profile/name", json={"name": "  Davide   Medico "})
    assert r.status_code == 200 and r.get_json()["player"] == "Davide Medico"
    meta = client.get("/api/meta").get_json()
    assert meta["player"] == "Davide Medico" and meta["name_asked"] is True
    assert client.get("/api/profile").get_json()["player"] == "Davide Medico"


def test_skipping_the_name_is_remembered(client):
    assert client.post("/api/profile/name", json={"name": ""}).get_json()["player"] == ""
    assert client.get("/api/meta").get_json()["name_asked"] is True


@pytest.mark.parametrize("bad", ["<script>", "x" * 40 + "!", "1234", "a@b.it"])
def test_bad_names_are_rejected(client, bad):
    assert client.post("/api/profile/name", json={"name": bad}).status_code == 400


def test_cases_are_written_to_the_player(client):
    client.post("/api/profile/name", json={"name": "Zoë D'Angelo"})
    seen = 0
    for _ in range(25):
        s = _case(client, "Rookie")
        assert s["recipient"]["name"] == "Zoë D'Angelo"
        assert s["recipient"]["email"] == "zoe.dangelo@acmecorp.it"
        seen += "Zoë" in json.dumps(s["body"], ensure_ascii=False)
    assert seen > 0
    tut = client.get("/api/scenario/tutorial").get_json()
    assert "zoe.dangelo@acmecorp.it" in json.dumps(tut["body"])


def test_without_a_name_the_recipients_vary():
    names = {recipient_for(seed)["name"] for seed in range(300)}
    assert len(names) == len(PEOPLE)
    assert player_recipient("Anna")["email"] == "anna@acmecorp.it"


def test_recipient_is_the_same_in_both_languages():
    who = player_recipient("Sam Lee")
    for seed in range(50):
        a = generator.generate(seed, "Expert", True, "email", who)
        b = generator_en.generate(seed, "Expert", True, "email", who)
        assert a["recipient"] == b["recipient"] and a["is_phishing"] == b["is_phishing"] and a["time"] == b["time"]


@pytest.mark.parametrize("difficulty,points", [("Rookie", 10), ("Analyst", 20), ("Expert", 30)])
def test_points_by_difficulty(client, difficulty, points):
    for _ in range(3):
        s = _case(client, difficulty)
        full = generator_en.generate_from_id(s["id"])
        r = client.post("/api/answer", json={"id": s["id"], "verdict": "phish" if full["is_phishing"] else "legit"}).get_json()
        assert r["correct"] and r["delta"] == points and r["streak_bonus"] == 0
    s = _case(client, difficulty)
    full = generator_en.generate_from_id(s["id"])
    wrong = client.post("/api/answer", json={"id": s["id"], "verdict": "legit" if full["is_phishing"] else "phish"}).get_json()
    assert wrong["correct"] is False and wrong["delta"] == 0
    assert client.get("/api/profile").get_json()["rank"]["xp"] == 3 * points


def test_hint_halves_the_points(client):
    s = _case(client, "Expert")
    full = generator_en.generate_from_id(s["id"])
    r = client.post("/api/answer", json={"id": s["id"], "hinted": True, "verdict": "phish" if full["is_phishing"] else "legit"}).get_json()
    assert r["delta"] == 15


def test_language_menu_is_on_every_page(client):
    html = client.get("/").get_data(as_text=True)
    assert 'id="lang-select"' in html and '<option value="en" selected>EN</option>' in html and '<option value="it">IT</option>' in html


def test_workplace_cases_exist():
    techs = {generator.generate(seed, lvl, True, "email")["technique"] for seed in range(300) for lvl in generator.LEVELS}
    for t in ("Truffa del cambio IBAN (BEC sul fornitore)", "CEO fraud: bonifico urgente e riservato", "Finto portale paghe (credenziali e IBAN)",
              "Allegato pericoloso in un finto sollecito", "Thread rubato con link a un falso SharePoint"):
        assert t in techs
