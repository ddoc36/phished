"""Blocchi di costruzione degli scenari (testo, pulsanti, link) e destinatario di esempio.

Gli scenari veri e propri nascono nel generatore (scenario_generator_it.py): non ce ne sono di fissi.
"""

import random
import re
import unicodedata

RECIPIENT = {"name": "Giulia Bianchi", "first": "Giulia", "email": "giulia.bianchi@acmecorp.it", "handle": "g.bianchi", "company": "Acme Corp"}

# Persone di Acme Corp a cui arrivano i casi. Ogni seed sceglie sempre la stessa persona,
# con un generatore separato: così la scelta non cambia la sequenza casuale dello scenario
# ed è identica in italiano e in inglese.
PEOPLE = [("Giulia", "Bianchi"), ("Matteo", "Ferrari"), ("Sofia", "Esposito"), ("Lorenzo", "Romano"),
          ("Aisha", "Diallo"), ("Tommaso", "Marino"), ("Francesca", "Greco"), ("Omar", "Haddad"),
          ("Beatrice", "Ricci"), ("Federico", "Costa"), ("Noemi", "Fontana"), ("Samuele", "Rinaldi"),
          ("Ilaria", "Caruso"), ("Gabriel", "Mendes"), ("Valentina", "Lombardi"), ("Kevin", "Zhou")]

# Segnaposto usati dai generatori, sostituiti con la persona del seed da personalize().
FIRST, NAME, EMAIL, HANDLE = "§FIRST§", "§NAME§", "§EMAIL§", "§HANDLE§"


def recipient_for(seed):
    first, last = random.Random(f"{seed}|recipient").choice(PEOPLE)
    login = f"{first}.{last}".lower()
    return {"name": f"{first} {last}", "first": first, "email": f"{login}@acmecorp.it",
            "handle": f"{first[0]}.{last}".lower(), "company": "Acme Corp"}


def _slug(text):
    flat = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", flat)


def player_recipient(name):
    """Trasforma il nome scelto dal giocatore nel destinatario dei casi (nome, email e profilo social)."""
    parts = name.split()
    slugs = [x for x in (_slug(p) for p in parts) if x] or ["utente"]
    email = ".".join(slugs[:2] if len(slugs) > 1 else slugs)
    handle = f"{slugs[0][0]}.{slugs[-1]}" if len(slugs) > 1 else slugs[0]
    return {"name": name, "first": parts[0], "email": f"{email}@acmecorp.it", "handle": handle, "company": "Acme Corp"}


def personalize(obj, who):
    """Sostituisce i segnaposto in tutto lo scenario (stringhe, liste e dizionari annidati)."""
    if isinstance(obj, str):
        if "§" not in obj:
            return obj
        return (obj.replace(FIRST, who["first"]).replace(NAME, who["name"])
                .replace(EMAIL, who["email"]).replace(HANDLE, who["handle"]))
    if isinstance(obj, list):
        return [personalize(x, who) for x in obj]
    if isinstance(obj, dict):
        return {k: personalize(x, who) for k, x in obj.items()}
    return obj


def P(text):
    return {"type": "p", "text": text}


def CTA(label, link):
    return {"type": "cta", "label": label, "link": link}


def LINK(label, link):
    return {"type": "link", "label": label, "link": link}


def L(id, url, hint):
    return {"id": id, "url": url, "hint": hint}


def mail(id, diff, name, addr, subject, time, body, *, ip, spf, dkim, dmarc, phish, tech, why, tip,
         reply_to=None, rp=None, links=(), att=None):
    return {
        "id": id, "channel": "email", "difficulty": diff,
        "sender_name": name, "sender_addr": addr, "reply_to": reply_to or addr,
        "return_path": rp or addr, "ip": ip, "spf": spf, "dkim": dkim, "dmarc": dmarc,
        "subject": subject, "time": time, "body": body, "links": list(links), "attachment": att,
        "is_phishing": phish, "technique": tech, "why": why, "tip": tip,
    }


def msg(id, channel, diff, name, addr, time, body, *, origin, phish, tech, why, tip, links=(), subject=""):
    return {
        "id": id, "channel": channel, "difficulty": diff,
        "sender_name": name, "sender_addr": addr, "subject": subject, "time": time,
        "body": body, "links": list(links), "attachment": None, "origin_info": origin,
        "is_phishing": phish, "technique": tech, "why": why, "tip": tip,
    }
