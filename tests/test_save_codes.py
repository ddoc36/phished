"""Codici di salvataggio: formato, caricamento da un altro dispositivo, export/import."""
import json

from phishlib.progress_storage import CODE_LEN, format_code, new_code, normalize_code


def test_code_format_round_trip():
    for _ in range(200):
        code = new_code()
        assert len(code) == CODE_LEN
        shown = format_code(code)
        assert shown.startswith("PH-") and len(shown) == 3 + CODE_LEN + 2
        assert normalize_code(shown) == code
        assert normalize_code(shown.lower().replace("-", " ")) == code


def test_invalid_codes_rejected():
    for bad in ["", "PH-0000-0000-0000", "ABC", None, 123, "PH-AAAA-AAAA-AAA1"]:
        assert normalize_code(bad) is None


def _earn_xp(client):
    client.post("/api/answer", json={"id": "tutorial", "verdict": "phish"})
    return client.get("/api/save/info").get_json()


def test_load_code_on_other_device(app_module):
    a = app_module.app.test_client()
    info = _earn_xp(a)
    assert info["saved"] and info["xp"] == 50

    b = app_module.app.test_client()
    assert b.get("/api/save/info").get_json()["xp"] == 0
    r = b.post("/api/save/load", json={"code": info["code"]})
    assert r.status_code == 200 and r.get_json()["xp"] == 50
    assert b.get("/api/profile").get_json()["rank"]["xp"] == 50


def test_load_unknown_code_is_404(client):
    assert client.post("/api/save/load", json={"code": format_code(new_code())}).status_code == 404


def test_export_import(app_module):
    a = app_module.app.test_client()
    _earn_xp(a)
    exported = json.loads(a.get("/api/save/export").get_data(as_text=True))
    assert exported["app"] == "phished"

    b = app_module.app.test_client()
    r = b.post("/api/save/import", json={"profile": exported["profile"]})
    assert r.status_code == 200 and r.get_json()["xp"] == 50
    assert b.post("/api/save/import", json={"profile": "x"}).status_code == 400
