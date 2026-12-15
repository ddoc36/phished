"""Strumenti condivisi dai due generatori per i modelli bilingui di more_*.py.

I modelli nuovi sono scritti una volta sola con i testi in italiano e in inglese affiancati.
localize() li trasforma nella forma che usa ciascun generatore; render_simple() costruisce i
casi legittimi "semplici" (un mittente, un testo, al massimo un link) facendo le stesse scelte
casuali in entrambe le lingue, così lo stesso id dà lo stesso caso.
"""
from .scenario_building_blocks import LINK, L, P
from .companies_by_sector import POOLS

LANG_KEYS = ("it", "en")


def localize(items, lang):
    """Unisce i campi comuni di ogni modello con i testi della lingua scelta."""
    out = []
    for item in items:
        d = {k: v for k, v in item.items() if k not in LANG_KEYS and k != "senders"}
        if "senders" in item:
            d["senders"] = item["senders"][lang]
        d.update(item[lang])
        out.append(d)
    return out


def pick_brand(rng, pool, v):
    """Sceglie l'azienda dal gruppo indicato e la mette nelle variabili del testo."""
    brand, domain = rng.choice(POOLS[pool])
    v["brand"], v["brand_dom"] = brand, domain
    v["base"] = domain.split(".")[0]
    return brand, domain


LABELS = {
    "it": {"verified_name": "{name} ✔ Account verificato", "verified_addr": "Profilo business WhatsApp",
           "group": "Gruppo con {n} partecipanti", "hint_brand": "Dominio autentico {domain}: {host} è un suo sottodominio.",
           "hint_host": "Dominio autentico: {host} appartiene al servizio che dice di essere.",
           "fakebiz_origin": "Profilo con il nome e il logo di {brand}, ma senza la spunta verificata e con un numero di cellulare qualunque.",
           "hint_pool_link": "Il dominio {real} non è {domain}: il link imita {brand}."},
    "en": {"verified_name": "{name} ✔ Verified account", "verified_addr": "WhatsApp Business profile",
           "group": "Group with {n} members", "hint_brand": "Authentic domain {domain}: {host} is one of its subdomains.",
           "hint_host": "Authentic domain: {host} belongs to the service it claims to be.",
           "fakebiz_origin": "A profile with {brand}'s name and logo, but no verified badge and an ordinary mobile number.",
           "hint_pool_link": "The domain {real} isn't {domain}: the link imitates {brand}."},
}


def render_simple(rng, tpl, v, channel, lang, fx):
    """Caso legittimo semplice. fx porta le funzioni del generatore: alpha, mobile, landline."""
    T = LABELS[lang]
    v = dict(v)
    entity, domain = None, None
    if tpl.get("pool"):
        brand, domain = pick_brand(rng, tpl["pool"], v)
        entity = brand
    if tpl.get("senders"):
        i = rng.randrange(len(tpl["senders"]))
        v["sender"] = tpl["senders"][i]
        entity = f"{entity or ''}#{i}"
    fmt = lambda t: t.format(**v)  # noqa: E731
    addr_kind = tpl.get("addr", "mobile")
    n_group = rng.randint(6, 38) if addr_kind == "group" else None

    if channel == "sms":
        if addr_kind == "alpha":
            name = fx.alpha(v["brand"])[:11] if v.get("brand") else "IO"
            if fmt(tpl["text"]).startswith("IO:"):
                name = "IO"
            addr = name
        else:
            name, addr = v["sender"], fx.mobile(rng)
        body = [P(fmt(tpl["text"]))]
    elif channel == "qr":
        name, addr = fmt(tpl["sender"]), fmt(tpl["place"])
        body = [P(fmt(tpl["text"])), {"type": "qr", "label": fmt(tpl["label"]), "link": "l1"}]
    else:
        name = fmt(tpl["name"])
        if addr_kind == "verified":
            name, addr = T["verified_name"].format(name=name), T["verified_addr"]
        elif addr_kind == "group":
            addr = T["group"].format(n=n_group)
        elif addr_kind == "landline":
            addr = fx.landline(rng)
        else:
            addr = fx.mobile(rng)
        body = [{"type": "line", "who": "them", "text": fmt(t)} for t in tpl["lines"]]

    links = []
    link = tpl.get("link")
    if link:
        host = f"www.{domain}" if link["host"] == "www" else link["host"]
        url = f"https://{host}{fmt(link['path'])}"
        hint = T["hint_brand"].format(domain=domain, host=host) if link["host"] == "www" else T["hint_host"].format(host=host)
        links = [L("l1", url, hint)]
        if channel != "qr":
            body.append(LINK(host + fmt(link["path"]), "l1"))
    return {"sender_name": name, "sender_addr": addr, "body": body, "links": links,
            "origin_info": fmt(tpl["origin"]), "technique": tpl["tech"], "why": [fmt(w) for w in tpl["why"]],
            "tip": tpl["tip"], "is_phishing": False, "sig": f"{channel}:l:{tpl['key']}:{entity}"}


# Casi legittimi di livello Difficile: un dettaglio che "suona" da truffa ma è innocuo, spiegato tra le prove.
# Non usa scelte casuali, quindi non cambia il caso né il catalogo: aggiunge solo il dettaglio.
HARD_LEGIT = {
    "it": {
        "email": ("Importante: se non riconosci questa operazione, contatta entro 24 ore l'assistenza dall'app o dal sito ufficiale.",
                  "La scadenza di 24 ore sembra una pressione, ma qui ti rimanda all'app o al sito ufficiale e non chiede dati: anche le email vere contengono avvisi così."),
        "sms": (" Per sicurezza non inoltrare questo messaggio.",
                "Il richiamo alla sicurezza può insospettire, ma è solo un consiglio: il messaggio non contiene richieste né link da aprire con urgenza."),
        "whatsapp": ("Fatemi sapere entro stasera, grazie! 🙏",
                     "C'è una piccola spinta a rispondere in fretta, ma non chiede soldi, codici o link: la fretta da sola non rende un messaggio una truffa."),
        "whatsapp_biz": ("Per qualsiasi necessità rispondi pure a questo messaggio.",
                         "Ti invita a rispondere in chat, cosa che fanno anche i truffatori; ma il profilo è verificato e non ti chiede nulla di sensibile."),
        "call": ("Mi scusi la fretta, ho ancora molte chiamate da fare oggi.",
                 "L'operatore ha fretta, ma non ti chiede codici, dati o pagamenti e non ti impedisce di verificare: la fretta da sola non basta."),
    },
    "en": {
        "email": ("Important: if you don't recognise this activity, contact support within 24 hours from the app or the official website.",
                  "The 24-hour deadline feels like pressure, but it points you to the official app or website and asks for no details: real emails contain warnings like this too."),
        "sms": (" For your security, don't forward this message.",
                "The security warning may sound suspicious, but it's only advice: the message makes no requests and has no link to open in a hurry."),
        "whatsapp": ("Let me know by tonight, thanks! 🙏",
                     "There's a little push to answer quickly, but no request for money, codes or links: a rush alone doesn't make a message a scam."),
        "whatsapp_biz": ("If you need anything, just reply to this message.",
                         "It invites you to reply in the chat, which scammers do too; but the profile is verified and nothing sensitive is asked."),
        "call": ("Sorry to rush you, I still have a lot of calls to make today.",
                 "The caller is in a hurry, but asks for no codes, details or payments and doesn't stop you from checking: a rush alone isn't enough."),
    },
}


def harden(s, lang):
    """Aggiunge a un caso legittimo di livello Difficile il dettaglio 'sospetto ma vero' del suo canale."""
    ch = s["channel"]
    if ch == "qr":
        return s
    key = ch
    if ch == "whatsapp" and s["sender_addr"] == LABELS[lang]["verified_addr"]:
        key = "whatsapp_biz"
    text, why = HARD_LEGIT[lang][key]
    body = list(s["body"])
    if ch == "email":
        at = next((i for i, b in enumerate(body) if b["type"] == "sig"), len(body))
        if at and body[at - 1]["type"] == "p" and at >= 2:
            at -= 1  # prima della formula di chiusura ("Cordiali saluti,")
        body.insert(at, P(text))
    elif ch == "sms":
        first = next(i for i, b in enumerate(body) if b["type"] == "p")
        body[first] = P(body[first]["text"].rstrip() + text)
    else:
        last = max(i for i, b in enumerate(body) if b["type"] == "line")
        body.insert(last + 1, {"type": "line", "who": "them", "text": text})
    s["body"] = body
    s["why"] = [why] + list(s["why"])[:3]
    return s
