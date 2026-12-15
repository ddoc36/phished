"""Logica di gioco: scoring, profilo (sessione), livelli e badge."""
import re
from datetime import date, timedelta

RANKS = [
    (0, "Recluta Digitale"),
    (200, "Analista Junior"),
    (500, "Cacciatore di Minacce"),
    (1000, "Comandante Incidenti"),
    (1800, "Capo della Sicurezza"),
    (3000, "Leggenda Anti-Phishing"),
]

# Same order as RANKS: the English names and the icon shown next to each level.
RANK_NAMES_EN = ["Digital Recruit", "Junior Analyst", "Threat Hunter", "Incident Commander", "Head of Security", "Anti-Phishing Legend"]
RANK_ICONS = ["🌱", "🔰", "🕵️", "🚨", "🛡️", "👑"]

# Punti per ogni risposta giusta: facile 10, medio 20, difficile 30 (metà se hai chiesto un indizio).
POINTS = {"Rookie": 10, "Analyst": 20, "Expert": 30}

BADGES = {
    "first_catch": ("🎣", "Primo colpo", "Rispondi correttamente al tuo primo caso."),
    "streak5": ("🔥", "Serie da 5", "Metti insieme 5 verdetti corretti di fila."),
    "streak10": ("🚀", "Serie da 10", "Metti insieme 10 verdetti corretti di fila."),
    "multichannel": ("📱", "Tutto campo", "Rispondi correttamente su almeno 3 canali diversi."),
    "expert": ("⚡", "Occhio da esperto", "Rispondi correttamente a 5 casi difficili."),
    "tutorial": ("🎓", "Matricola", "Completa il tutorial con Phishy."),
    "scholar": ("📚", "Secchione", "Completa 4 lezioni dell'Accademia."),
    "graduate": ("🏅", "Laureato", "Completa tutte le lezioni."),
    "linker": ("🔗", "Maestro dei link", "Risolvi 10 sfide del Laboratorio Link."),
    "survivor": ("🚒", "Sopravvissuto", "Chiudi una storia con 3 stelle."),
    "storyteller": ("🎭", "Sul campo", "Completa tutte le simulazioni."),
    "daily3": ("📅", "Costanza", "Completa la sfida quotidiana per 3 giorni di fila."),
}

BADGES_EN = {
    "first_catch": ("First catch", "Answer your first case correctly."),
    "streak5": ("Streak of 5", "Get 5 correct verdicts in a row."),
    "streak10": ("Streak of 10", "Get 10 correct verdicts in a row."),
    "multichannel": ("All-rounder", "Answer correctly on at least 3 different channels."),
    "expert": ("Expert eye", "Answer 5 Hard cases correctly."),
    "tutorial": ("Freshman", "Complete the tutorial with Phishy."),
    "scholar": ("Bookworm", "Complete 4 Academy lessons."),
    "graduate": ("Graduate", "Complete all the lessons."),
    "linker": ("Link master", "Solve 10 Link Lab challenges."),
    "survivor": ("Survivor", "Finish a story with 3 stars."),
    "storyteller": ("In the field", "Complete all the simulations."),
    "daily3": ("Consistency", "Complete the daily challenge 3 days in a row."),
}


def rank_name(i, lang="it"):
    return RANK_NAMES_EN[i] if lang == "en" else RANKS[i][1]


def badge_text(key, lang="it"):
    """Returns (icon, title, description) of a badge in the chosen language."""
    icon, title, desc = BADGES[key]
    if lang == "en":
        title, desc = BADGES_EN[key]
    return icon, title, desc


def default_profile():
    return {
        "xp": 0, "best_score": 0, "best_streak": 0,
        "answered": 0, "correct": 0, "expert_correct": 0,
        "by_channel": {}, "badges": [], "lessons": [], "stories": {},
        "links_done": 0, "links_correct": 0, "tutorial": False,
        "daily_last": None, "daily_streak": 0,
        "run": {"score": 0, "streak": 0},
        "player": "", "name_asked": False,
        "seen": [],  # numeri (1-1000) dei casi del catalogo a cui hai già risposto
        "mistakes": [],  # casi del catalogo sbagliati e non ancora rifatti giusti (modalità "Ripassa i tuoi errori")
        "shift": None,  # turno o sfida in corso: casi assegnati e risultati, contati dal server
    }


def rank_info(xp, lang="it"):
    cur, nxt = 0, 1
    for i, (need, _name) in enumerate(RANKS):
        if xp >= need:
            cur = i
            nxt = i + 1 if i + 1 < len(RANKS) else None
    return {
        "name": rank_name(cur, lang), "icon": RANK_ICONS[cur], "min": RANKS[cur][0],
        "next_name": rank_name(nxt, lang) if nxt else None, "next_min": RANKS[nxt][0] if nxt else None,
        "progress": 100 if not nxt else round(100 * (xp - RANKS[cur][0]) / (RANKS[nxt][0] - RANKS[cur][0])),
    }


def check_badges(p, total_lessons, total_stories, lang="it"):
    """Assegna badge nuovi e restituisce la lista di quelli sbloccati ora."""
    have = set(p["badges"])
    new = []

    def award(key, cond):
        if cond and key not in have:
            p["badges"].append(key)
            have.add(key)
            icon, title, desc = badge_text(key, lang)
            new.append({"id": key, "icon": icon, "title": title, "desc": desc})

    channels_ok = sum(1 for v in p["by_channel"].values() if v[1] > 0)
    award("first_catch", p["correct"] >= 1)
    award("streak5", p["best_streak"] >= 5)
    award("streak10", p["best_streak"] >= 10)
    award("multichannel", channels_ok >= 3)
    award("expert", p["expert_correct"] >= 5)
    award("tutorial", p["tutorial"])
    award("scholar", len(p["lessons"]) >= 4)
    award("graduate", len(p["lessons"]) >= total_lessons)
    award("linker", p["links_correct"] >= 10)
    award("survivor", any(v >= 3 for v in p["stories"].values()))
    award("storyteller", len(p["stories"]) >= total_stories)
    award("daily3", p["daily_streak"] >= 3)
    return new


def score_answer(p, scenario, user_says_phish, mode="training", hinted=False):
    """Aggiorna il profilo e restituisce il risultato del verdetto."""
    correct = bool(user_says_phish) == bool(scenario["is_phishing"])
    channel = scenario.get("channel", "email")
    ch = p["by_channel"].setdefault(channel, [0, 0])
    ch[0] += 1
    p["answered"] += 1
    run = p["run"]
    streak_bonus = 0

    if correct:
        ch[1] += 1
        p["correct"] += 1
        run["streak"] += 1
        p["best_streak"] = max(p["best_streak"], run["streak"])
        base = POINTS.get(scenario["difficulty"], 10)
        delta = base // 2 if hinted else base
        run["score"] += delta
        p["xp"] += delta
        if scenario["difficulty"] == "Expert":
            p["expert_correct"] += 1
    else:
        run["streak"] = 0
        delta = 0  # una risposta sbagliata non dà punti e non ne toglie
    p["best_score"] = max(p["best_score"], run["score"])

    # Impatto simulato sull'azienda (usato dalla modalità Turno in ufficio)
    if correct:
        impact = 4
    elif scenario["is_phishing"]:
        impact = -25
    else:
        impact = -8

    return {
        "correct": correct, "delta": delta, "streak_bonus": streak_bonus,
"streak": run["streak"],
        "run_score": run["score"], "impact": impact,
    }


def mark_seen(p, number, correct=None):
    """Ricorda che il giocatore ha già risposto a questo caso del catalogo e tiene la lista degli errori."""
    if not number:
        return
    if number not in p["seen"]:
        p["seen"].append(number)
    if correct is False and number not in p["mistakes"]:
        p["mistakes"].append(number)
    elif correct and number in p["mistakes"]:
        p["mistakes"].remove(number)


def start_shift(p, ids, daily):
    """Il turno appena assegnato: i risultati li registra il server, non il browser."""
    p["shift"] = {"ids": list(ids), "daily": bool(daily), "results": {}}


def record_shift_answer(p, case_id, correct):
    sh = p.get("shift")
    if sh and case_id in sh["ids"] and case_id not in sh["results"]:
        sh["results"][case_id] = bool(correct)  # conta solo la prima risposta


def shift_score(p):
    """(giusti, risposti, totale, giornaliera) del turno in corso, poi lo chiude."""
    sh = p.get("shift") or {"ids": [], "daily": False, "results": {}}
    p["shift"] = None
    res = sh["results"]
    return sum(res.values()), len(res), len(sh["ids"]), sh["daily"]


def finish_daily(p, correct_count, total):
    today = date.today().isoformat()
    if p["daily_last"] == today:
        return {"already": True, "bonus": 0}
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    p["daily_streak"] = p["daily_streak"] + 1 if p["daily_last"] == yesterday else 1
    p["daily_last"] = today
    bonus = 50 + correct_count * 20
    p["xp"] += bonus
    return {"already": False, "bonus": bonus, "streak": p["daily_streak"]}


def story_xp(stars):
    return {1: 20, 2: 60, 3: 120}.get(stars, 0)


def sanitize_profile(raw, lesson_ids, story_ids):
    """Rende sicuro un profilo importato: tiene solo campi noti, con tipi e limiti corretti."""
    p = default_profile()
    if not isinstance(raw, dict):
        return p

    def num(key, hi=10_000_000):
        v = raw.get(key)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            p[key] = max(0, min(int(v), hi))

    for key in ("xp", "best_score", "best_streak", "answered", "correct", "expert_correct", "links_done", "links_correct", "daily_streak"):
        num(key)
    p["correct"] = min(p["correct"], p["answered"])
    p["links_correct"] = min(p["links_correct"], p["links_done"])
    p["tutorial"] = bool(raw.get("tutorial"))
    p["badges"] = [b for b in dict.fromkeys(raw.get("badges", []) if isinstance(raw.get("badges"), list) else []) if b in BADGES]
    p["lessons"] = [x for x in dict.fromkeys(raw.get("lessons", []) if isinstance(raw.get("lessons"), list) else []) if x in lesson_ids]
    stories = raw.get("stories") if isinstance(raw.get("stories"), dict) else {}
    p["stories"] = {k: max(0, min(int(v), 3)) for k, v in stories.items() if k in story_ids and isinstance(v, (int, float)) and not isinstance(v, bool)}
    chans = raw.get("by_channel") if isinstance(raw.get("by_channel"), dict) else {}
    for k, v in chans.items():
        if k in ("email", "sms", "whatsapp", "call", "qr") and isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            tot, ok = max(0, int(v[0])), max(0, int(v[1]))
            p["by_channel"][k] = [tot, min(ok, tot)]
    last = raw.get("daily_last")
    if isinstance(last, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", last):
        p["daily_last"] = last
    seen = raw.get("seen") if isinstance(raw.get("seen"), list) else []
    p["seen"] = sorted({int(x) for x in seen if isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 100_000})
    wrong = raw.get("mistakes") if isinstance(raw.get("mistakes"), list) else []
    p["mistakes"] = sorted({int(x) for x in wrong if isinstance(x, int) and not isinstance(x, bool) and 1 <= x <= 100_000})
    p["player"] = clean_name(raw.get("player"))
    p["name_asked"] = bool(raw.get("name_asked")) or bool(p["player"])
    return p


def clean_name(raw):
    """Nome del giocatore: solo lettere, spazi, apostrofi, punti e trattini, al massimo 30 caratteri."""
    if not isinstance(raw, str):
        return ""
    name = " ".join(raw.split())
    if not name or len(name) > 30 or not all(c.isalpha() or c in " '’.-" for c in name) or not any(c.isalpha() for c in name):
        return ""
    return name
