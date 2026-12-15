"""Smoke test delle pagine e delle API principali."""
import pytest

GET_OK = [
    "/", "/service-worker.js", "/manifest.webmanifest",
    "/api/meta", "/api/profile", "/api/save/info", "/api/next", "/api/shift", "/api/shift?daily=1",
    "/api/scenario/tutorial", "/api/links/next", "/api/stories", "/api/lessons", "/api/glossary",
]


@pytest.mark.parametrize("url", GET_OK)
def test_get_ok(client, url):
    assert client.get(url).status_code == 200


def test_static_files_exist(client):
    for path in ["/static/js/phishy-mascot.js", "/static/css/fonts.css", "/static/fonts/nunito-latin.woff2"]:
        r = client.get(path)
        assert r.status_code == 200, path
        r.close()


def test_unknown_page_serves_app_and_unknown_api_is_404(client):
    assert client.get("/qualcosa").status_code == 200
    assert client.get("/api/qualcosa").status_code == 404


def test_scenario_does_not_leak_answer(client):
    s = client.get("/api/next").get_json()
    for secret in ("is_phishing", "why", "tip", "technique", "links"):
        assert secret not in s


def test_unknown_scenario_is_404(client):
    assert client.get("/api/scenario/nope").status_code == 404
    assert client.post("/api/answer", json={"id": "nope"}).status_code == 404


def test_tutorial_gives_xp_once_and_badge(client):
    r = client.post("/api/answer", json={"id": "tutorial", "verdict": "phish"}).get_json()
    assert r["correct"] is True and r["delta"] == 50
    assert any(b["id"] == "tutorial" for b in r["new_badges"])
    again = client.post("/api/answer", json={"id": "tutorial", "verdict": "phish"}).get_json()
    assert again["delta"] == 0


def test_answer_generated_scenario_updates_profile(client):
    s = client.get("/api/next").get_json()
    r = client.post("/api/answer", json={"id": s["id"], "verdict": "phish"}).get_json()
    assert isinstance(r["correct"], bool)
    assert client.get("/api/profile").get_json()["answered"] == 1


def test_daily_shift_is_same_for_everyone(app_module):
    a = app_module.app.test_client().get("/api/shift?daily=1").get_json()
    b = app_module.app.test_client().get("/api/shift?daily=1").get_json()
    assert [i["id"] for i in a["items"]] == [i["id"] for i in b["items"]]
    assert len(a["items"]) == 5


def test_lesson_and_story_endpoints(client):
    lessons = client.get("/api/lessons").get_json()
    lid = (lessons["lessons"] if isinstance(lessons, dict) else lessons)[0]["id"]
    assert client.get(f"/api/lessons/{lid}").status_code == 200
    stories = client.get("/api/stories").get_json()
    sid = (stories["stories"] if isinstance(stories, dict) else stories)[0]["id"]
    assert client.get(f"/api/stories/{sid}/start").status_code == 200


def test_links_answer(client):
    item = client.get("/api/links/next").get_json()
    r = client.post("/api/links/answer", json={"id": item["id"], "domain_index": 0, "verdict": "safe"})
    assert r.status_code == 200
    assert client.get("/api/profile").get_json()["links_done"] == 1
