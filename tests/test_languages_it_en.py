"""Language switch: English by default, Italian on request, and the two versions kept in step."""
import json
import os
import re

import pytest

from phishlib import (glossary_it as content_glossary, glossary_en as content_glossary_en, academy_lessons_it as content_lessons,
                      academy_lessons_en as content_lessons_en, link_lab_challenges_it as content_links,
                      link_lab_challenges_en as content_links_en, branching_stories_it as content_stories,
                      branching_stories_en as content_stories_en, scenario_generator_it as generator,
                      scenario_generator_en as generator_en, languages as i18n)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def italian(client):
    assert client.post("/api/lang", json={"lang": "it"}).status_code == 200
    return client


# ------------------------------------------------------------------ the switch
def test_english_is_the_default(client):
    html = client.get("/").get_data(as_text=True)
    assert '<html lang="en"' in html
    assert "Analyse fake messages" in html and "window.I18N" in html
    assert client.get("/api/meta").get_json()["lang"] == "en"
    assert client.get("/api/profile").get_json()["rank"]["name"] == "Digital Recruit"


def test_switch_to_italian_is_remembered(client):
    italian(client)
    html = client.get("/").get_data(as_text=True)
    assert '<html lang="it"' in html and "Analizza messaggi finti" in html
    assert client.get("/api/meta").get_json()["lang"] == "it"
    assert client.get("/api/profile").get_json()["rank"]["name"] == "Recluta Digitale"
    assert client.post("/api/lang", json={"lang": "en"}).status_code == 200
    assert client.get("/api/meta").get_json()["lang"] == "en"


def test_unknown_language_is_rejected(client):
    assert client.post("/api/lang", json={"lang": "fr"}).status_code == 400
    assert client.get("/api/meta").get_json()["lang"] == "en"


def test_content_follows_the_language(client):
    en_term = client.get("/api/glossary").get_json()["terms"][0]["short"]
    en_tut = client.get("/api/scenario/tutorial").get_json()["subject"]
    italian(client)
    assert client.get("/api/glossary").get_json()["terms"][0]["short"] != en_term
    assert client.get("/api/scenario/tutorial").get_json()["subject"] != en_tut
    assert "URGENTE" in client.get("/api/scenario/tutorial").get_json()["subject"]


def test_badges_and_errors_are_translated(client):
    r = client.post("/api/answer", json={"id": "tutorial", "verdict": "phish"}).get_json()
    assert r["new_badges"][0]["title"] == "Freshman"
    assert client.post("/api/save/import", json={"profile": "x"}).get_json()["error"] == "Invalid save file."
    italian(client)
    titles = {b["id"]: b["title"] for b in client.get("/api/profile").get_json()["badges"]}
    assert titles["tutorial"] == "Matricola"


def test_progress_is_shared_between_languages(client):
    client.post("/api/answer", json={"id": "tutorial", "verdict": "phish"})
    italian(client)
    assert client.get("/api/profile").get_json()["rank"]["xp"] == 50


def test_daily_challenge_is_the_same_case_in_both_languages(client):
    en = [i["id"] for i in client.get("/api/shift?daily=1").get_json()["items"]]
    italian(client)
    assert [i["id"] for i in client.get("/api/shift?daily=1").get_json()["items"]] == en


# --------------------------------------------------------- versions in step
def _shape(s):
    return (s["id"], s["channel"], s["difficulty"], s["is_phishing"], [b["type"] for b in s["body"]],
            len(s["links"]), s.get("spf"), s.get("dkim"), s.get("dmarc"), len(s["why"]), s["time"], s.get("ip"), s["sig"])


@pytest.mark.parametrize("channel", list(generator.CHANNEL_CODE))
def test_generators_make_the_same_choices(channel):
    for seed in range(400):
        for difficulty in generator.LEVELS:
            for phishing in (True, False):
                a = generator.generate(seed, difficulty, phishing, channel)
                b = generator_en.generate(seed, difficulty, phishing, channel)
                assert _shape(a) == _shape(b), (seed, difficulty, phishing)


def test_lessons_match():
    assert len(content_lessons.LESSONS) == len(content_lessons_en.LESSONS)
    for a, b in zip(content_lessons.LESSONS, content_lessons_en.LESSONS):
        assert (a["id"], a["level"], a["minutes"], len(a["cards"])) == (b["id"], b["level"], b["minutes"], len(b["cards"]))
        assert [(len(q["options"]), q["answer"]) for q in a["quiz"]] == [(len(q["options"]), q["answer"]) for q in b["quiz"]]


def test_stories_match():
    assert content_stories.STORIES.keys() == content_stories_en.STORIES.keys()
    for sid, a in content_stories.STORIES.items():
        b = content_stories_en.STORIES[sid]
        assert a["start"] == b["start"] and a["nodes"].keys() == b["nodes"].keys()
        for nid, na in a["nodes"].items():
            nb = b["nodes"][nid]
            if na.get("end"):
                assert na["stars"] == nb["stars"]
            else:
                assert [(c["next"], c["points"]) for c in na["choices"]] == [(c["next"], c["points"]) for c in nb["choices"]]


def test_links_match():
    keep = ("id", "parts", "domain", "safe")
    assert [{k: l[k] for k in keep} for l in content_links.LINKS] == [{k: l[k] for k in keep} for l in content_links_en.LINKS]


@pytest.mark.parametrize("module", [content_glossary, content_glossary_en])
def test_glossary_related_terms_exist(module):
    names = {t["term"] for t in module.GLOSSARY}
    assert [r for t in module.GLOSSARY for r in t["related"] if r not in names] == []


def test_glossaries_match():
    shape = lambda g: [(t["cat"], t["level"], len(t["related"])) for t in g]  # noqa: E731
    assert shape(content_glossary.GLOSSARY) == shape(content_glossary_en.GLOSSARY)
    assert [c["id"] for c in content_glossary.CATEGORIES] == [c["id"] for c in content_glossary_en.CATEGORIES]


# ------------------------------------------------------- interface strings
JS_TR = re.compile(r"""\btr\((['"])((?:\\.|(?!\1).)*)\1""")
TPL_T = re.compile(r"""\bt\((['"])(.*?)\1\)""")


def _ui_keys():
    keys = set()
    js_dir = os.path.join(ROOT, "static", "js")
    for name in os.listdir(js_dir):
        if name.endswith(".js"):
            src = open(os.path.join(js_dir, name), encoding="utf-8").read()
            keys |= {re.sub(r"\\(.)", r"\1", m.group(2)) for m in JS_TR.finditer(src)}
    tpl = open(os.path.join(ROOT, "templates", "index.html"), encoding="utf-8").read()
    keys |= {m.group(2) for m in TPL_T.finditer(tpl)}
    return keys


def test_every_interface_string_has_an_english_translation():
    missing = sorted(_ui_keys() - set(i18n.UI["en"]))
    assert missing == [], "Add these to phishlib/interface_translations_en.json: " + json.dumps(missing, ensure_ascii=False)


def test_translations_keep_their_placeholders():
    ph = lambda s: sorted(re.findall(r"\{(\w+)\}", s))  # noqa: E731
    assert [k for k, v in i18n.UI["en"].items() if ph(k) != ph(v)] == []
