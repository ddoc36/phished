"""Phished!: sito e app (PWA) per imparare il phishing giocando.

Avvio:  python app.py   ->  http://localhost:5000

Il gioco pesca da un catalogo di 1000 casi unici (phishlib/case_catalog_1000.json), uguali in italiano
e in inglese e scritti con il nome del giocatore. I progressi sono salvati in un database
SQLite e legati a un codice di salvataggio (vedi phishlib/progress_storage.py).
"""
import math
import os
import random
from datetime import date

from flask import Flask, Response, g, jsonify, render_template, request, send_from_directory

from phishlib import case_catalog as catalog, game_rules as game, languages as i18n
from phishlib.academy_lessons_it import LESSONS, lesson_public, lessons_overview, get_lesson
from phishlib.link_lab_challenges_it import link_public, get_link
from phishlib.scenario_building_blocks import RECIPIENT, personalize, player_recipient
from phishlib.branching_stories_it import STORIES, node_public, stories_overview
from phishlib.scenario_generator_it import CHANNEL_CODE
from phishlib.progress_storage import Store, format_code, new_code, normalize_code

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False
STORE = Store(os.environ.get("PHISHED_DB", os.path.join(app.instance_path, "phished.db")))
COOKIE = "ph_id"
OLD_COOKIE = "pg_id"  # vecchi salvataggi
COOKIE_AGE = 60 * 60 * 24 * 730  # due anni

# Gli id di lezioni e storie sono gli stessi in tutte le lingue.
LESSON_IDS = {l["id"] for l in LESSONS}
STORY_IDS = set(STORIES)


# ------------------------------------------------------------------- lingua
def lang():
    """Lingua scelta dal giocatore (cookie), inglese se non ha ancora scelto."""
    if "lang" not in g:
        g.lang = i18n.pick(request.cookies.get(i18n.COOKIE))
    return g.lang


def content():
    return i18n.CONTENT[lang()]


def err(key, status):
    return jsonify({"error": i18n.msg(key, lang())}), status


def badges_new(p):
    return game.check_badges(p, len(LESSONS), len(STORIES), lang())


# ------------------------------------------------------------------ profilo
def profile():
    """Profilo del giocatore corrente, caricato dal database tramite il cookie."""
    if "p" in g:
        return g.p
    code = normalize_code(request.cookies.get(COOKIE) or request.cookies.get("nf_id") or request.cookies.get(OLD_COOKIE, ""))
    rec = STORE.load(code) if code else None
    if rec is None:
        code = code or new_code()
        g.set_cookie = code
        data = game.default_profile()
    else:
        data = rec["data"]
    base = game.default_profile()
    for k, v in base.items():
        data.setdefault(k, v)
    g.p, g.code = data, code
    return data


def save(p):
    g.p = p
    STORE.save(g.code, p)


@app.after_request
def attach_cookie(resp):
    code = g.get("set_cookie")
    if code:
        resp.set_cookie(COOKIE, code, max_age=COOKIE_AGE, httponly=True, samesite="Lax", secure=request.is_secure)
    if request.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


def use_code(code):
    """Passa a un altro salvataggio: da ora il cookie punta a quel codice."""
    g.p = STORE.load(code)["data"]
    g.code = code
    g.set_cookie = code


# ------------------------------------------------------------------ helpers
def player_who():
    """Il giocatore è il destinatario dei casi; senza nome si usa una persona di esempio."""
    name = profile().get("player")
    return player_recipient(name) if name else None


def resolve(scenario_id):
    if scenario_id == "tutorial":
        who = player_who() or RECIPIENT
        return dict(personalize(content().tutorial, who), recipient=who)
    if scenario_id.startswith("g-"):
        return content().generator.generate_from_id(scenario_id, player_who())
    return None


def public(s):
    out = {
        "id": s["id"], "channel": s["channel"], "difficulty": s["difficulty"],
        "sender_name": s["sender_name"], "sender_addr": s["sender_addr"],
        "subject": s.get("subject", ""), "time": s["time"], "body": s["body"],
        "has_links": bool(s["links"]),
        "no": catalog.number(s["id"]), "total": catalog.TOTAL,
        "recipient": s.get("recipient", RECIPIENT),
    }
    if s["channel"] == "email":
        out["reply_to"] = s["reply_to"]
    if s.get("attachment"):
        out["attachment"] = {"filename": s["attachment"]["filename"], "size": s["attachment"]["size"]}
    return out


def evidence(s):
    ev = {"links": [{"url": l["url"], "hint": l["hint"]} for l in s["links"]]}
    if s["channel"] == "email":
        ev["headers"] = {"return_path": s["return_path"], "ip": s["ip"], "spf": s["spf"], "dkim": s["dkim"], "dmarc": s["dmarc"]}
    if s.get("attachment"):
        ev["attachment"] = s["attachment"]
    if s.get("origin_info"):
        ev["origin"] = s["origin_info"]
    return ev


def preview(s):
    blocks = [b for b in s["body"] if b["type"] in ("p", "line")]
    best = sorted(blocks, key=lambda b: len(b["text"]) < 40)[:1]
    if not best:
        return ""
    t = best[0]["text"].replace("\n", " ")
    return t if len(t) <= 90 else t[:87] + "…"


def summary(s):
    return {"id": s["id"], "channel": s["channel"], "difficulty": s["difficulty"], "sender_name": s["sender_name"],
            "subject": s.get("subject", ""), "time": s["time"], "preview": preview(s), "no": catalog.number(s["id"])}


def rank_payload(p):
    return {"xp": p["xp"], "player": p["player"], **game.rank_info(p["xp"], lang())}


CHANNEL_WEIGHTS = [("email", 40), ("sms", 20), ("whatsapp", 15), ("call", 13), ("qr", 12)]


def pick_channel(channel):
    if channel in CHANNEL_CODE:
        return channel
    if channel == "multi":
        return random.choice(["sms", "whatsapp", "call", "qr"])
    return random.choices([c for c, _ in CHANNEL_WEIGHTS], [w for _, w in CHANNEL_WEIGHTS])[0]


def new_generated(difficulty="Mixed", channel="all"):
    """Prende dal catalogo un caso che il giocatore non ha ancora visto (canale e livello a scelta)."""
    diff = difficulty if difficulty in ("Rookie", "Analyst", "Expert") else None
    case = catalog.choose(random, diff, pick_channel(channel), seen=profile()["seen"])
    return resolve(case["id"])


# ------------------------------------------------------------------- pagine
def page():
    """La pagina dell'app, con i testi dell'interfaccia nella lingua scelta."""
    code = lang()
    return render_template("index.html", lang=code, ui=i18n.UI[code], t=lambda text: i18n.ui_text(code, text))


@app.get("/")
def index():
    return page()


@app.get("/service-worker.js")
@app.get("/sw.js")  # vecchio indirizzo: così anche le app già installate si aggiornano
def service_worker():
    resp = send_from_directory(app.static_folder, "service-worker.js", mimetype="application/javascript")
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@app.get("/manifest.webmanifest")
def manifest():
    return send_from_directory(app.static_folder, "manifest.webmanifest", mimetype="application/manifest+json")


# --------------------------------------------------------------------- API
@app.post("/api/lang")
def api_lang():
    """Cambia la lingua: la scelta resta in un cookie di lunga durata."""
    code = (request.get_json(silent=True) or {}).get("lang")
    if code not in i18n.LANGS:
        return err("bad_lang", 400)
    resp = jsonify({"lang": code})
    resp.set_cookie(i18n.COOKIE, code, max_age=COOKIE_AGE, samesite="Lax", secure=request.is_secure)
    return resp


@app.get("/api/meta")
def api_meta():
    p = profile()
    return jsonify({
        "lessons": len(LESSONS), "stories": len(STORIES), "links": len(content().links), "terms": len(content().glossary["terms"]),
        "profile": rank_payload(p), "daily_done": p["daily_last"] == date.today().isoformat(),
        "daily_streak": p["daily_streak"], "tutorial": p["tutorial"], "lang": lang(),
        "player": p["player"], "name_asked": p["name_asked"], "seen": len(p["seen"]), "catalog_total": catalog.TOTAL,
        "mistakes": len(p["mistakes"]),
    })


@app.get("/api/profile")
def api_profile():
    p = profile()
    badges = []
    for k in game.BADGES:
        icon, title, desc = game.badge_text(k, lang())
        badges.append({"id": k, "icon": icon, "title": title, "desc": desc, "unlocked": k in p["badges"]})
    acc = round(100 * p["correct"] / p["answered"]) if p["answered"] else None
    return jsonify({
        "rank": rank_payload(p), "answered": p["answered"], "correct": p["correct"], "accuracy": acc,
        "best_score": p["best_score"], "best_streak": p["best_streak"], "by_channel": p["by_channel"],
        "lessons_done": len(p["lessons"]), "lessons_total": len(LESSONS),
        "stories": p["stories"], "stories_total": len(STORIES),
        "links_done": p["links_done"], "links_correct": p["links_correct"],
        "daily_streak": p["daily_streak"], "player": p["player"], "badges": badges,
        "seen": len(p["seen"]), "catalog_total": catalog.TOTAL, "mistakes": len(p["mistakes"]), "ranks": [{"min": a, "name": game.rank_name(i, lang()), "icon": game.RANK_ICONS[i]} for i, (a, _b) in enumerate(game.RANKS)],
    })


@app.post("/api/profile/name")
def api_profile_name():
    p = profile()
    data = request.get_json(silent=True) or {}
    raw = data.get("name", "")
    name = game.clean_name(raw)
    if raw and str(raw).strip() and not name:
        return err("bad_name", 400)
    p["player"] = name
    p["name_asked"] = True
    save(p)
    return jsonify({"player": name})


@app.post("/api/profile/reset")
def api_profile_reset():
    profile()
    save(game.default_profile())
    return jsonify({"ok": True})


@app.post("/api/run/reset")
def api_run_reset():
    p = profile()
    p["run"] = {"score": 0, "streak": 0}
    save(p)
    return jsonify({"ok": True})


# ---- Salvataggio dei progressi
def save_info():
    p = profile()
    rec = STORE.load(g.code)
    return {"code": format_code(g.code), "saved": rec is not None, "updated": rec["updated"] if rec else None,
            "xp": p["xp"], "answered": p["answered"], "fresh": p["xp"] == 0 and p["answered"] == 0 and not p["lessons"] and not p["tutorial"]}


@app.get("/api/save/info")
def api_save_info():
    return jsonify(save_info())


@app.post("/api/save/load")
def api_save_load():
    code = normalize_code((request.get_json(silent=True) or {}).get("code", ""))
    if not code or not STORE.exists(code):
        return err("code_not_found", 404)
    profile()
    use_code(code)
    return jsonify(save_info())


@app.get("/api/save/export")
def api_save_export():
    p = profile()
    import json
    body = json.dumps({"app": "phished", "version": 2, "code": format_code(g.code), "profile": p}, ensure_ascii=False, indent=2)
    return Response(body, mimetype="application/json", headers={"Content-Disposition": f"attachment; filename={i18n.EXPORT_NAME[lang()]}"})


@app.post("/api/save/import")
def api_save_import():
    raw = (request.get_json(silent=True) or {}).get("profile")
    if not isinstance(raw, dict):
        return err("bad_save", 400)
    profile()
    save(game.sanitize_profile(raw, LESSON_IDS, STORY_IDS))
    return jsonify(save_info())


# ---- Casi
@app.get("/api/next")
def api_next():
    if request.args.get("review") == "1":  # "Ripassa i tuoi errori": solo i casi sbagliati
        wrong = set(profile()["mistakes"])
        case = catalog.choose(random, exclude={c["id"] for c in catalog.CASES if c["no"] not in wrong},
                              seen=(), recent=request.args.get("last", ""))
        if not case:
            return err("no_mistakes", 404)
        return jsonify(public(resolve(case["id"])))
    return jsonify(public(new_generated(request.args.get("difficulty", "Mixed"), request.args.get("channel", "all"))))


@app.get("/api/shift")
def api_shift():
    daily = request.args.get("daily") == "1"
    if daily:
        seed = int(date.today().strftime("%Y%m%d"))
        rng = random.Random(seed)
        plan = [("email", "Rookie"), ("sms", "Rookie"), ("whatsapp", "Analyst"), ("call", "Analyst"), ("email", "Expert")]
        flags = [True, True, True, False, False]
        rng.shuffle(flags)
        picked = []
        for (ch, d), ph in zip(plan, flags):  # la stessa scelta per tutti: niente "già visti" qui
            picked.append(catalog.choose(rng, d, ch, ph, exclude=set(picked))["id"])
        p = profile()
        game.start_shift(p, picked, True)
        save(p)
        return jsonify({"daily": True, "items": [summary(resolve(i)) for i in picked]})
    n = max(4, min(8, int(request.args.get("n", 6))))
    difficulty = request.args.get("difficulty", "Mixed")
    diff = difficulty if difficulty in ("Rookie", "Analyst", "Expert") else None
    flags = [True] * round(n * 0.6) + [False] * (n - round(n * 0.6))
    random.shuffle(flags)
    picked = []
    for ph in flags:
        case = catalog.choose(random, diff, "email", ph, seen=profile()["seen"], exclude={c["id"] for c in picked})
        picked.append(case)
    items = [summary(resolve(c["id"])) for c in picked]
    p = profile()
    game.start_shift(p, [c["id"] for c in picked], False)
    save(p)
    return jsonify({"daily": False, "items": items})


@app.get("/api/scenario/<sid>")
def api_scenario(sid):
    s = resolve(sid)
    if not s:
        return err("scenario_not_found", 404)
    return jsonify(public(s))


@app.get("/api/inspect/<sid>/<kind>")
def api_inspect(sid, kind):
    s = resolve(sid)
    if not s:
        return err("scenario_not_found", 404)
    if kind == "attachment" and s.get("attachment"):
        att = s["attachment"]
        return jsonify({"filename": att["filename"], "type": att["type"]})
    if kind == "link":
        ref = request.args.get("ref", "")
        link = next((l for l in s["links"] if l["id"] == ref), None) or (s["links"][0] if s["links"] else None)
        if not link:
            return err("no_link", 404)
        return jsonify({"url": link["url"]})
    return err("unavailable", 404)


@app.get("/api/hint/<sid>")
def api_hint(sid):
    s = resolve(sid)
    if not s:
        return err("scenario_not_found", 404)
    if s["channel"] == "email":
        key = "attachment" if s.get("attachment") else "email"
    elif s["channel"] in ("whatsapp", "sms"):
        key = "chat"
    else:
        key = "other"
    hint = i18n.HINTS[key][lang()]
    return jsonify({"hint": hint})


@app.post("/api/answer")
def api_answer():
    data = request.get_json(silent=True) or {}
    s = resolve(str(data.get("id", "")))
    if not s:
        return err("scenario_not_found", 404)
    p = profile()
    says_phish = data.get("verdict") == "phish"

    if s["id"] == "tutorial":
        correct = says_phish == s["is_phishing"]
        gained = 0
        if not p["tutorial"]:
            p["tutorial"] = True
            gained = 50
            p["xp"] += gained
        new = badges_new(p)
        save(p)
        return jsonify({
            "correct": correct, "delta": gained, "streak_bonus": 0, "streak": 0, "run_score": 0, "impact": 0,
            "is_phishing": s["is_phishing"], "technique": s["technique"], "why": s["why"], "tip": s["tip"],
            "evidence": evidence(s), "rank": rank_payload(p), "new_badges": new, "tutorial": True,
        })

    result = game.score_answer(p, s, says_phish, data.get("mode", "training"), bool(data.get("hinted")))
    game.mark_seen(p, catalog.number(s["id"]), result["correct"])
    game.record_shift_answer(p, s["id"], result["correct"])
    new = badges_new(p)
    save(p)
    return jsonify({
        **result, "is_phishing": s["is_phishing"], "technique": s["technique"], "why": s["why"], "tip": s["tip"],
        "evidence": evidence(s), "rank": rank_payload(p), "new_badges": new,
    })


@app.post("/api/shift/finish")
def api_shift_finish():
    """Chiude il turno. Il conteggio dei verdetti giusti lo fa il server, dalle risposte che ha registrato."""
    p = profile()
    correct, answered, total, daily = game.shift_score(p)
    out = {"bonus": 0, "correct": correct, "answered": answered, "total": total}
    if daily and answered:
        out.update(game.finish_daily(p, correct, total))
    elif total and correct == total:
        out["bonus"] = 60
        p["xp"] += 60
    new = badges_new(p)
    save(p)
    return jsonify({**out, "rank": rank_payload(p), "new_badges": new})


# ---- Laboratorio link
@app.get("/api/links/next")
def api_links_next():
    exclude = set(filter(None, request.args.get("exclude", "").split(",")))
    links = content().links
    pool = [l for l in links if l["id"] not in exclude] or links
    return jsonify(link_public(random.choice(pool)))


@app.post("/api/links/answer")
def api_links_answer():
    data = request.get_json(silent=True) or {}
    item = get_link(str(data.get("id", "")), content().links)
    if not item:
        return err("link_not_found", 404)
    p = profile()
    domain_ok = int(data.get("domain_index", -1)) == item["domain"]
    verdict_ok = (data.get("verdict") == "safe") == item["safe"]
    points = (50 if domain_ok else 0) + (50 if verdict_ok else 0)
    p["links_done"] += 1
    if domain_ok and verdict_ok:
        p["links_correct"] += 1
    p["xp"] += points if points else 5
    new = badges_new(p)
    save(p)
    return jsonify({
        "domain_ok": domain_ok, "verdict_ok": verdict_ok, "points": points,
        "domain_index": item["domain"], "safe": item["safe"], "why": item["why"],
        "rank": rank_payload(p), "new_badges": new,
    })


# ---- Storie
@app.get("/api/stories")
def api_stories():
    p = profile()
    items = stories_overview(content().stories)
    for s in items:
        s["stars"] = p["stories"].get(s["id"], 0)
    return jsonify(items)


@app.get("/api/stories/<sid>/start")
def api_story_start(sid):
    stories = content().stories
    story = stories.get(sid)
    if not story:
        return err("story_not_found", 404)
    return jsonify({"id": sid, "title": story["title"], "intro": story["intro"], "node": node_public(sid, story["start"], stories)})


@app.post("/api/stories/step")
def api_story_step():
    data = request.get_json(silent=True) or {}
    story = content().stories.get(str(data.get("story", "")))
    if not story:
        return err("story_not_found", 404)
    node = story["nodes"].get(str(data.get("node", "")))
    if not node or node.get("end"):
        return err("bad_node", 400)
    try:
        choice = node["choices"][int(data.get("choice", -1))]
    except (IndexError, ValueError):
        return err("bad_choice", 400)
    return jsonify({"feedback": choice["feedback"], "points": choice["points"], "node": node_public(story["id"], choice["next"], content().stories)})


@app.post("/api/stories/finish")
def api_story_finish():
    data = request.get_json(silent=True) or {}
    story = content().stories.get(str(data.get("story", "")))
    if not story:
        return err("story_not_found", 404)
    node = story["nodes"].get(str(data.get("node", "")))
    if not node or not node.get("end"):
        return err("bad_ending", 400)
    p = profile()
    stars = node["stars"]
    prev = p["stories"].get(story["id"], 0)
    gain = max(0, game.story_xp(stars) - game.story_xp(prev))
    p["stories"][story["id"]] = max(prev, stars)
    p["xp"] += gain
    new = badges_new(p)
    save(p)
    return jsonify({"stars": stars, "xp": gain, "rank": rank_payload(p), "new_badges": new})


# ---- Accademia
@app.get("/api/lessons")
def api_lessons():
    p = profile()
    items = lessons_overview(content().lessons)
    for l in items:
        l["done"] = l["id"] in p["lessons"]
    return jsonify(items)


@app.get("/api/lessons/<lid>")
def api_lesson(lid):
    lesson = get_lesson(lid, content().lessons)
    if not lesson:
        return err("lesson_not_found", 404)
    return jsonify(lesson_public(lesson))


@app.post("/api/lessons/<lid>/quiz")
def api_lesson_quiz(lid):
    lesson = get_lesson(lid, content().lessons)
    if not lesson:
        return err("lesson_not_found", 404)
    answers = (request.get_json(silent=True) or {}).get("answers", [])
    results = []
    for i, q in enumerate(lesson["quiz"]):
        given = answers[i] if i < len(answers) else None
        results.append({"correct": given == q["answer"], "answer": q["answer"], "why": q["why"]})
    score = sum(1 for r in results if r["correct"])
    passed = score >= math.ceil(2 * len(lesson["quiz"]) / 3)
    p = profile()
    gain = 0
    if passed and lid not in p["lessons"]:
        p["lessons"].append(lid)
        gain = 80
        p["xp"] += gain
    new = badges_new(p)
    save(p)
    return jsonify({"results": results, "score": score, "total": len(results), "passed": passed, "xp": gain,
                    "rank": rank_payload(p), "new_badges": new})


# ---- Glossario
@app.get("/api/glossary")
def api_glossary():
    return jsonify(content().glossary)


@app.errorhandler(404)
def not_found(_e):
    if request.path.startswith("/api/"):
        return err("not_found", 404)
    return page(), 200


def _free_port(start):
    """Prima porta libera a partire da quella richiesta (la 5000 su macOS è spesso occupata)."""
    import socket
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sk:
            if sk.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start


if __name__ == "__main__":
    import threading
    import webbrowser
    port = _free_port(int(os.environ.get("PORT", "5000")))
    host = os.environ.get("HOST", "127.0.0.1")
    url = f"http://127.0.0.1:{port}/"
    print(f"\n  Phished! è pronto: apri {url}\n  (Ctrl+C per fermarlo)\n")
    if os.environ.get("NO_BROWSER") != "1":
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    app.run(host=host, port=port, debug=os.environ.get("FLASK_DEBUG") == "1")
