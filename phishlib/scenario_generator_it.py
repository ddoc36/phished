"""Generatore procedurale di scenari: email, SMS, WhatsApp, chiamate e QR code.

Nessuno scenario è memorizzato. Ogni caso nasce da un seed e l'id contiene tutto il
necessario per rigenerarlo identico:  g-<canale><livello><p|l>-<seed>
  canale:  e=email  s=sms  w=whatsapp  c=chiamata  q=QR
  livello: R=principiante  A=analista  E=esperto
  p=phishing  l=legittimo
"""
import random
import re

from . import email_templates_it as emails
from types import SimpleNamespace

from . import workplace_email_texts_it as content_work, workplace_email_builder as work
from . import bilingual_template_tools as more, call_templates_bilingual as more_calls, qr_templates_bilingual as more_qr, sms_templates_bilingual as more_sms, whatsapp_templates_bilingual as more_whatsapp
from .companies_by_sector import POOLS
from .scenario_building_blocks import FIRST, NAME, P, CTA, LINK, L, personalize, recipient_for

DIFFS = {"R": "Rookie", "A": "Analyst", "E": "Expert"}
DIFF_CODE = {v: k for k, v in DIFFS.items()}
LEVELS = ["Rookie", "Analyst", "Expert"]
CHANNELS = {"e": "email", "s": "sms", "w": "whatsapp", "c": "call", "q": "qr"}
CHANNEL_CODE = {v: k for k, v in CHANNELS.items()}
TIMES = ["07:52", "08:05", "09:12", "10:47", "12:30", "14:18", "16:02", "17:44", "19:03", "21:10"]

# ----------------------------------------------------------------- dati comuni
from .companies_by_sector import BANKS, COURIERS, GOV  # noqa: E402,F401  (gruppi di aziende: companies_by_sector.py)
MERCHANTS = ["Netflix", "Zalando", "Amazon", "Booking.com", "Decathlon", "Spotify", "Vinted", "Unieuro", "IKEA", "Disney+", "Airbnb", "Trenitalia"]
WORDS = ["verifica", "sicurezza", "supporto", "accesso", "account", "conferma", "assistenza", "clienti", "login"]
TLDS = [".net", ".top", ".info", ".xyz", ".online", ".co"]
GLYPH = {"o": "0", "l": "1", "i": "l", "m": "rn", "e": "3", "a": "4"}
FREEMAIL = ["gmail.com", "outlook.com", "libero.it", "proton.me"]
COLLEAGUES = ["Marco Bellini", "Sara Conti", "Luca Moretti", "Elena Riva"]
FRIENDS = ["Chiara", "Davide", "Giorgia", "Paolo", "Martina", "Andrea"]
BOSSES = ["Riccardo Vanni", "Paola Serra", "Andrea Gallo", "Marta Colombo"]
STREETS = ["Via Roma", "Via Garibaldi", "Corso Italia", "Piazza Dante", "Via Mazzini"]
CITIES = ["torino", "milano", "roma", "napoli", "bologna", "padova"]
DAYS = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì"]


def _alpha(text):
    return re.sub(r"[^A-Za-z0-9]", "", text)


def _mobile(rng):
    return f"+39 3{rng.randint(20, 99)} 555 {rng.randint(0, 9999):04d}"


def _landline(rng):
    return f"+39 0{rng.choice([2, 6, 11, 51])} 5550 {rng.randint(0, 9999):04d}"


def _ip(rng):
    return ".".join(str(rng.randint(11, 223)) for _ in range(4))


def _vars(rng, **extra):
    v = {
        "first": FIRST, "hours": rng.choice([2, 3, 6, 12, 24]),
        "amount": f"{rng.randint(5, 480)},{rng.choice(['00', '50', '90', '99'])}",
        "fee": f"{rng.randint(1, 3)},{rng.choice(['49', '95', '99'])}",
        "code": f"{rng.choice(['SDA', 'BRT', 'GL'])}{rng.randint(100000, 999999)}",
        "last4": rng.randint(1000, 9999), "fakenum": f"800 555 {rng.randint(100, 999)}",
        "otp": rng.randint(100000, 999999), "time": rng.choice(["09:30", "10:15", "11:45", "15:00", "16:30"]),
        "day": rng.choice(DAYS), "agent": rng.choice(["Marco", "Sara", "Luca", "Elena", "Paolo"]),
        "ticket": rng.randint(10000, 99999), "n": rng.randint(10000, 99999),
        "merchant": rng.choice(MERCHANTS), "colleague": rng.choice(COLLEAGUES),
        "friend": rng.choice(FRIENDS), "boss": rng.choice(BOSSES), "parent": rng.choice(["mamma", "papà"]),
        "street": rng.choice(STREETS), "city": rng.choice(CITIES), "h1": rng.choice([9, 10, 11, 14]), "name": rng.choice(FRIENDS),
    }
    v["h2"] = v["h1"] + 3
    v.update(extra)
    return v


# ------------------------------------------------------------ domini ingannevoli
def _split(domain):
    base, _, suffix = domain.partition(".")
    return base, suffix


def _glyph(base, rng):
    spots = [i for i, c in enumerate(base) if c in GLYPH]
    if not spots:
        return base + base[-1]
    i = rng.choice(spots)
    return base[:i] + GLYPH[base[i]] + base[i + 1:]


def squat(domain, rng, level):
    """Restituisce (host_completo, dominio_reale, tipo, spiegazione)."""
    base, _ = _split(domain)
    word = rng.choice(WORDS)
    if level == 0:
        kind = rng.choice(["glyph", "tld"])
    elif level == 1:
        kind = rng.choice(["combo", "tld", "glyph"])
    else:
        kind = rng.choice(["sub", "combo"])
    if kind == "glyph":
        real = f"{_glyph(base, rng)}-{word}.com"
        return real, real, kind, f"Il dominio {real} imita {domain} cambiando una lettera con un carattere simile."
    if kind == "tld":
        real = f"{base}-{word}{rng.choice(TLDS)}"
        return real, real, kind, f"Il dominio {real} contiene il nome del brand ma ha un suffisso estraneo."
    if kind == "combo":
        real = f"{base}-{word}-clienti{rng.choice(TLDS)}"
        return real, real, kind, f"{real} aggiunge parole al nome del brand: non appartiene al dominio {domain}."
    real = f"{word}-{base}-cloud{rng.choice(TLDS)}"
    return f"login.{domain}.{real}", real, kind, f"L'indirizzo sembra {domain} ma il dominio reale è {real}: 'login.{domain}.' è solo un sottodominio."


def _bad_link(rng, domain, level, path):
    host, real, _kind, why = squat(domain, rng, level)
    https = level > 0
    if not https:
        why += " Inoltre il protocollo è HTTP, non cifrato."
    return ("https://" if https else "http://") + host + path, host, real, why


def _shorten(rng):
    tok = "".join(rng.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(6))
    return f"https://bit.ly/{tok}", f"bit.ly/{tok}"


# -------------------------------------------------------------------- id e API
def make_id(channel, difficulty, phishing, seed):
    return f"g-{CHANNEL_CODE[channel]}{DIFF_CODE[difficulty]}{'p' if phishing else 'l'}-{seed}"


def parse_id(scenario_id):
    try:
        prefix, code, seed = scenario_id.split("-")
        seed = int(seed)
        if prefix != "g" or len(code) != 3 or code[2] not in "pl" or not 0 <= seed < 10 ** 12:
            return None
        return CHANNELS[code[0]], DIFFS[code[1]], code[2] == "p", seed
    except (ValueError, KeyError):
        return None


def generate_from_id(scenario_id, who=None):
    parsed = parse_id(scenario_id)
    if not parsed:
        return None
    channel, difficulty, phishing, seed = parsed
    return generate(seed, difficulty, phishing, channel, who)


def generate(seed, difficulty="Rookie", phishing=True, channel="email", who=None):
    rng = random.Random(f"{seed}|{channel}|{difficulty}|{phishing}")
    level = LEVELS.index(difficulty)
    sid = make_id(channel, difficulty, phishing, seed)
    builder = {"email": _email, "sms": _sms, "whatsapp": _whatsapp, "call": _call, "qr": _qr}[channel]
    s = builder(rng, sid, level, difficulty, phishing)
    if not phishing and level == 2:
        s = more.harden(s, LANG)  # legittimo ma con un dettaglio che sembra sospetto
    s["links"] = list(s.get("links", []))
    s.setdefault("attachment", None)
    s.setdefault("subject", "")
    who = who or recipient_for(seed)
    s = personalize(s, who)
    s["recipient"] = who
    return s


# ======================================================================== EMAIL
DEVICES = ["Chrome su Windows 11", "Safari su iPhone", "Firefox su Linux", "Edge su Windows 10", "Chrome su Android"]
SIGN_CITIES = ["Torino", "Milano", "Roma", "Napoli", "Bologna"]
MONTHS = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def _email_vars(rng, brand, cat):
    c = emails.CATS[cat]
    v = _vars(rng, brand=brand)
    v.update({"acct": c["acct"], "acct_s": c["acct"].replace("il ", "sul ", 1).replace("la ", "sulla ", 1), "acct_a": c["acct"].replace("il ", "al ", 1).replace("la ", "alla ", 1), "device": rng.choice(DEVICES), "last2": rng.randint(10, 99),
              "date": f"{rng.randint(1, 28)} {rng.choice(MONTHS[:11])} 2026"})
    return v


def _email(rng, sid, level, difficulty, phishing):
    if rng.random() < 0.3:  # circa un caso su tre è un'email di lavoro (BEC, paghe, allegati, thread)
        return work.build(rng, sid, level, difficulty, phishing, content_work, _email_vars(rng, "Acme Corp", "cloud"))
    name, domain, cat = rng.choice(emails.COMPANIES)
    cdef = emails.CATS[cat]
    v = _email_vars(rng, name, cat)
    s = {"id": sid, "channel": "email", "difficulty": difficulty, "time": rng.choice(TIMES), "ip": _ip(rng)}
    sender = emails.sender_name(rng, name, cat)
    formal = cdef["formal"]
    foot = emails.footer(name, formal)
    extras = [rng.choice(emails.ASSIST), rng.choice(emails.SECURE)]
    if phishing:
        tpl = emails.pick_phish(rng, cat)
        s["sig"] = f"email:p:{tpl['key']}:{'calm' if level == 2 else 'loud'}:{name}"
        host, real, _kind, dom_why = squat(domain, rng, level)
        local = rng.choice(["alert", "noreply", "security", "support", "no-reply"])
        paras = [t.format(**v) for t in (tpl["calm"] if level == 2 else tpl["loud"])]
        greet = f"Ciao {FIRST}," if level == 2 else rng.choice(["Gentile cliente,", "Gentile utente,"])
        subject = (tpl["calm_subject"] if level == 2 else tpl["subject"]).format(**v)
        url = f"https://{host}{tpl['path']}"
        if level == 2:
            url += f"?redirect=https://{domain}"
        hint = dom_why if level != 2 else f"TRAPPOLA: il dominio reale è {real}. Il sito vero compare solo nel parametro ?redirect=."
        kv = emails.kv_rows(cat, v)
        body = emails.compose(greet, paras, kv, emails.closing(level, formal), f"Il Team {name}\n{sender}", foot, CTA(tpl["cta"], "l1"), extras=extras)
        links = [L("l1", url, hint),
                 L("l2", f"https://www.{domain}/privacy", "Questo link porta al sito vero: i truffatori copiano il piè di pagina autentico per sembrare credibili. Il link che conta è il pulsante principale.")]
        s.update({"sender_name": sender, "sender_addr": f"{local}@{real}", "subject": subject, "body": body, "links": links})
        if level == 0:
            s.update({"spf": "FAIL", "dkim": "NONE", "dmarc": "FAIL", "return_path": f"bounce@{real}", "reply_to": f"{local}@{real}"})
        elif level == 1:
            reply_domain = rng.choice(FREEMAIL) if rng.random() < 0.6 else real
            s.update({"spf": rng.choice(["SOFTFAIL", "FAIL"]), "dkim": rng.choice(["FAIL", "NONE"]), "dmarc": "NONE",
                      "return_path": f"mailer@bulk-relay-{rng.randint(10, 99)}.org", "reply_to": f"{local}.desk@{reply_domain}"})
        else:
            s.update({"spf": "PASS", "dkim": "PASS", "dmarc": "PASS", "return_path": f"bounce@{real}", "reply_to": f"{local}@{real}"})
        why = [dom_why]
        if level == 2:
            why.append("SPF, DKIM e DMARC risultano PASS solo perché l'attaccante ha configurato il DNS del proprio dominio civetta.")
            why.append("Il tono è calmo e professionale: non c'è urgenza, ma il pulsante porta a un dominio che non è quello del brand.")
            why.append("Firma, piè di pagina e link alla privacy sono copiati dalle comunicazioni vere: non provano nulla.")
        else:
            why.append(tpl["why"])
            if s["spf"] != "PASS":
                why.append("I controlli SPF/DKIM/DMARC sono falliti o assenti: il server non è autorizzato dal brand.")
            if s["reply_to"].split("@")[1] in FREEMAIL:
                why.append(f"Il Reply-To porta a {s['reply_to']}, un indirizzo gratuito estraneo al brand.")
        s.update({"is_phishing": True, "technique": tpl["tech"], "why": why[:4], "tip": tpl["tip"]})
    else:
        tpl = emails.pick_legit(rng, cat)
        s["sig"] = f"email:l:{tpl['key']}:{name}"
        sender_domain = domain if level < 2 else f"mail.{domain}"
        local = rng.choice(["no-reply", "noreply", "notifications"])
        link_host = f"www.{domain}" if level < 2 else f"email.{domain}"
        greet = f"Gentile {NAME}," if formal else f"Ciao {FIRST},"
        paras = [t.format(**v) for t in tpl["p"]]
        kv = emails.kv_rows(cat, v, tpl["kv"])
        body = emails.compose(greet, paras, kv, emails.closing(level, formal), f"Il Team {name}\n{sender}", foot, LINK(tpl["label"], "l1"), extras=extras)
        why = [f"Il mittente e il link appartengono al vero dominio {domain}.", "SPF, DKIM e DMARC superati e nessuna richiesta di dati.", "Tono calmo e informativo, senza scadenze."]
        if level == 2:
            why[0] = f"Il link usa un sottodominio di tracciamento (email.{domain}) che appartiene al brand: leggi il dominio da destra a sinistra."
        s.update({"sender_name": sender, "sender_addr": f"{local}@{sender_domain}", "subject": tpl["subject"].format(**v),
                  "spf": "PASS", "dkim": "PASS", "dmarc": "PASS", "return_path": f"bounces@{sender_domain}", "reply_to": f"{local}@{sender_domain}",
                  "body": body,
                  "links": [L("l1", f"https://{link_host}{tpl['path']}", f"Dominio autentico {domain}: {link_host} è un suo sottodominio."),
                            L("l2", f"https://www.{domain}/privacy", f"Informativa sulla privacy sul dominio autentico {domain}.")],
                  "is_phishing": False, "technique": tpl["tech"], "why": why, "tip": tpl["tip"]})
    return s


# ========================================================================== SMS
SMS_PHISH = [
    {"kind": "courier", "path": "/p/{n}",
     "loud": "{brand}: il tuo pacco {code} è in giacenza. Paga {fee} € di spese di riconsegna entro oggi o verrà restituito. {link}",
     "calm": "{brand}: c'è un pacco in attesa a tuo nome ({code}). Scegli la data di consegna qui: {link}",
     "tech": "Smishing su finta consegna",
     "why_loud": "La cifra piccola e la scadenza 'entro oggi' servono a farti pagare senza pensare.",
     "why_calm": "Non aspettavi nessun pacco e il link porta fuori dal sito del corriere.",
     "tip": "Il tracking si controlla solo dall'app o dal sito ufficiale del corriere, inserendo tu il codice."},
    {"kind": "bank", "path": "/sicurezza/verifica",
     "loud": "{brand}: accesso non autorizzato al tuo conto. Verifica subito l'identità o la carta sarà bloccata: {link}",
     "calm": "{brand}: abbiamo aggiornato le condizioni di sicurezza del tuo conto. Conferma i tuoi dati qui entro 48 ore: {link}",
     "tech": "Smishing bancario",
     "why_loud": "Minaccia di blocco e fretta: la tipica pressione di un messaggio truffa.",
     "why_calm": "Una banca non ti chiede di 'confermare i dati' con un link ricevuto per SMS.",
     "tip": "Entra nella tua banca dall'app ufficiale, mai da un link ricevuto per SMS."},
    {"kind": "bank", "path": None,
     "loud": "{brand}: pagamento di {amount} € non autorizzato su carta ****{last4}. Se non lo riconosci chiama subito il numero verde {fakenum}.",
     "calm": "{brand}: movimento di {amount} € in attesa di conferma sulla carta ****{last4}. Per annullarlo contatta l'assistenza al {fakenum}.",
     "tech": "Smishing con richiamo a un numero falso",
     "why_loud": "Il messaggio crea paura per spingerti a chiamare chi risponderà come 'antifrode'.",
     "why_calm": "Non ci sono link, così il messaggio supera i filtri e ti porta a una telefonata di vishing.",
     "tip": "Chiama sempre il numero stampato sulla carta o presente nell'app ufficiale."},
    {"kind": "gov", "path": "/rimborso/richiesta",
     "loud": "{brand}: rimborso di {amount} € disponibile. Inserisci l'IBAN entro {hours} ore per riceverlo: {link}",
     "calm": "{brand}: la tua posizione risulta aggiornabile. Verifica i dati per ricevere il rimborso: {link}",
     "tech": "Falso rimborso pubblico",
     "why_loud": "La promessa di un rimborso sfrutta l'avidità, e la scadenza ti mette fretta.",
     "why_calm": "Un ente pubblico non chiede i tuoi dati bancari con un SMS e un link.",
     "tip": "Per questioni pubbliche accedi dal portale ufficiale con SPID o CIE."},
    {"kind": "gov", "path": "/pedaggio/saldo",
     "loud": "{brand}: risulta un pedaggio non pagato di {fee} €. Salda entro {hours} ore per evitare sanzioni: {link}",
     "calm": "{brand}: abbiamo registrato un transito senza addebito ({fee} €). Regolarizza qui: {link}",
     "tech": "Smishing su finto pedaggio",
     "why_loud": "Una piccola somma e una sanzione minacciata: pagheresti subito senza controllare.",
     "why_calm": "Il pagamento di una cifra piccola serve a farti inserire i dati completi della carta.",
     "tip": "I pedaggi si controllano dall'app o dal sito ufficiale, non da link ricevuti."},
    {"kind": "courier", "path": "/dogana/{n}",
     "loud": "{brand}: la spedizione {code} è ferma in dogana. Paga {fee} € di dazi entro {hours} ore o verrà respinta: {link}",
     "calm": "{brand}: per sdoganare la spedizione {code} è richiesto un contributo di {fee} €. Dettagli e pagamento: {link}",
     "tech": "Smishing sui finti dazi doganali",
     "why_loud": "La minaccia di respingere il pacco e la scadenza ravvicinata servono a farti pagare subito.",
     "why_calm": "I dazi veri si pagano con una fattura e riferimenti precisi, non con un link generico in un SMS.",
     "tip": "Se aspetti un pacco dall'estero, controlla eventuali dazi sul sito ufficiale del corriere inserendo tu il codice."},
    {"kind": "bank", "path": "/app/dispositivi",
     "loud": "{brand}: nuovo dispositivo associato alla tua app {day} alle {time}. Se non lo riconosci, bloccalo subito: {link}",
     "calm": "{brand}: abbiamo registrato l'attivazione dell'app su un nuovo smartphone. Se non la riconosci, gestisci i dispositivi qui: {link}",
     "tech": "Smishing sul finto nuovo dispositivo",
     "why_loud": "Ti spaventa con un accesso sconosciuto per farti entrare nel sito falso e 'bloccarlo'.",
     "why_calm": "Imita le notifiche vere, ma i dispositivi collegati si gestiscono solo dall'app ufficiale.",
     "tip": "Apri tu l'app della banca e controlla i dispositivi collegati: non usare il link dell'SMS."},
    {"kind": "gov", "path": "/avvisi/{n}",
     "loud": "{brand}: risulta un avviso di pagamento a tuo nome non ancora saldato (rif. {n}). Evita la maggiorazione pagando entro {hours} ore: {link}",
     "calm": "{brand}: è disponibile online un avviso relativo alla tua posizione (rif. {n}). Consulta il documento: {link}",
     "tech": "Smishing sul finto avviso di pagamento",
     "why_loud": "La maggiorazione in arrivo e la scadenza servono a farti pagare in fretta.",
     "why_calm": "Gli avvisi veri si consultano nell'area riservata del portale ufficiale, con SPID o CIE.",
     "tip": "Avvisi e multe arrivano per raccomandata o PEC: controlla sui portali ufficiali, non dai link via SMS."},
]


def _sms_sender(rng, level, brand):
    if level == 0:
        num = _mobile(rng)
        return "Numero sconosciuto", num, f"Il mittente è un numero mobile privato ({num}), non un mittente certificato di {brand}.", "Un'azienda vera non ti scrive da un numero mobile privato."
    clean = _alpha(brand)
    if level == 1:
        name = f"{clean[:7]}-Info"
        return name, name, f"Il mittente alfanumerico '{name}' può essere falsificato e inserirsi nella stessa conversazione dei messaggi veri.", "Il nome del mittente si può falsificare: non prova nulla."
    name = clean[:11]
    return name, name, f"Il mittente '{name}' compare nella conversazione dei messaggi autentici, ma è possibile falsificarlo: conta il contenuto, non il nome.", "Il nome del mittente si può falsificare: non prova nulla."


def _sms(rng, sid, level, difficulty, phishing):
    s = {"id": sid, "channel": "sms", "difficulty": difficulty, "time": rng.choice(TIMES)}
    if phishing:
        tpl = rng.choice(SMS_PHISH)
        brand, domain = rng.choice(POOLS[tpl.get("pool", tpl["kind"])])
        s["sig"] = f"sms:p:{SMS_PHISH.index(tpl)}:{'calm' if level == 2 else 'loud'}:{brand}"
        v = _vars(rng, brand=brand, link="\x00")
        text = tpl["calm" if level == 2 else "loud"].format(**v)
        name, addr, origin, sender_why = _sms_sender(rng, level, brand)
        why = []
        if tpl["path"]:
            url, host, _real, dom_why = _bad_link(rng, domain, level, tpl["path"].format(**v))
            s["body"] = [P(text.partition("\x00")[0].strip()), LINK(host + tpl["path"].format(**v), "l1")]
            s["links"] = [L("l1", url, dom_why)]
            why.append(dom_why)
        else:
            s["body"] = [P(text)]
            origin += " Il numero indicato nel testo non coincide con quello stampato sulla tua carta."
            why.append("Il numero indicato nel messaggio non coincide con quello ufficiale.")
        why += [tpl["why_calm"] if level == 2 else tpl["why_loud"], sender_why]
        s.update({"sender_name": name, "sender_addr": addr, "origin_info": origin, "is_phishing": True, "technique": tpl["tech"], "why": why[:4], "tip": tpl["tip"]})
        return s
    kind = rng.choice(SMS_LEGIT_KINDS)
    v = _vars(rng)
    if kind[0] == "x":
        s.update(more.render_simple(rng, SMS_LEGIT_X[int(kind[1:])], v, "sms", LANG, FX))
        return s
    if kind == "otp":
        brand, _ = rng.choice(BANKS)
        name = _alpha(brand)[:11]
        s.update({"sender_name": name, "sender_addr": name,
                  "body": [P(f"Codice di conferma per il pagamento di {v['amount']} € su {v['merchant']}: {v['otp']}. Non comunicarlo a nessuno, nemmeno agli operatori della banca.")],
                  "origin_info": f"Hai appena fatto un acquisto su {v['merchant']}. Il mittente certificato è nella stessa conversazione dei messaggi veri della banca.",
                  "technique": "Codice OTP legittimo",
                  "why": ["Il messaggio è atteso: hai appena fatto un acquisto.", "Dice esplicitamente di non condividere il codice.", "Non contiene link né richieste di azioni."],
                  "tip": "Un OTP che hai richiesto tu è normale. Non è mai normale che qualcuno te lo chieda."})
    elif kind == "courier":
        brand, domain = rng.choice(COURIERS)
        host = f"www.{domain}" if level < 2 else f"tracking.{domain}"
        path = f"/tracking?c={v['code']}"
        name = _alpha(brand)[:11]
        s.update({"sender_name": name, "sender_addr": name,
                  "body": [P(f"{brand}: il tuo pacco {v['code']} sarà consegnato oggi tra le {v['h1']}:00 e le {v['h2']}:00. Segui la spedizione:"), LINK(host + path, "l1")],
                  "links": [L("l1", f"https://{host}{path}", f"Dominio autentico {domain}: {host} è un suo sottodominio.")],
                  "origin_info": f"Hai ordinato qualcosa e il codice {v['code']} coincide con quello nella conferma d'ordine.",
                  "technique": "Notifica di consegna legittima",
                  "why": [f"Il link porta al vero dominio {domain}.", "Il codice di tracciamento coincide con il tuo ordine.", "Non chiede pagamenti né dati personali."],
                  "tip": "Un messaggio atteso, con il codice che conosci e un link al dominio ufficiale, è affidabile."})
    elif kind == "clinic":
        s.update({"sender_name": "Studio Medico Rossi", "sender_addr": _mobile(rng),
                  "body": [P(f"Promemoria: visita di controllo {v['day']} alle {v['time']}. Per disdire rispondi a questo messaggio.")],
                  "origin_info": "Il numero è salvato nei tuoi contatti e hai davvero fissato una visita.",
                  "technique": "Promemoria di appuntamento legittimo",
                  "why": ["Il mittente è un contatto salvato.", "Riguarda un appuntamento che hai fissato tu.", "Non contiene link né richieste di dati."],
                  "tip": "Un promemoria su qualcosa che conosci, senza link né richieste, è normale."})
    else:
        brand, _ = rng.choice(BANKS)
        name = _alpha(brand)[:11]
        s.update({"sender_name": name, "sender_addr": name,
                  "body": [P(f"{brand}: addebito di {v['amount']} € presso {v['merchant']}. Dettagli nell'app ufficiale.")],
                  "origin_info": f"Hai appena pagato su {v['merchant']} con questa carta. Il messaggio non contiene link né numeri da chiamare.",
                  "technique": "Notifica di pagamento legittima",
                  "why": ["Corrisponde a un acquisto che hai fatto.", "Rimanda all'app ufficiale, non a un link.", "Nessuna fretta né richiesta di dati."],
                  "tip": "Una notifica che ti rimanda all'app ufficiale è un buon segno."})
    s["is_phishing"] = False
    s.setdefault("sig", f"{s['channel']}:l:{kind}:{locals().get('brand')}")
    return s


# ===================================================================== WHATSAPP
WA_PHISH = [
    {"sender": "unknown",
     "loud": ["Ciao {parent}, ho rotto il telefono e questo è il mio nuovo numero 😢", "Puoi farmi un bonifico urgente? Devo pagare una fattura oggi, domani ti spiego tutto.", "Ti mando l'IBAN. Mi raccomando non chiamarmi, ho la voce rauca."],
     "calm": ["Ciao {parent}, ho cambiato numero perché il telefono non funziona più. Salva questo.", "Appena riesci scrivimi, ho un piccolo favore da chiedere."],
     "tech": "Truffa del 'Ciao mamma' su WhatsApp",
     "why_main": "Un numero sconosciuto si finge un familiare con un telefono nuovo.",
     "why_loud": "Chiede soldi subito e ti impedisce di sentire la voce.",
     "why_calm": "Il primo messaggio sembra innocuo, ma serve ad aprire la conversazione prima di chiedere soldi.",
     "tip": "Chiama il vecchio numero del familiare o fai una domanda che solo lui conosce."},
    {"sender": "boss",
     "loud": ["Ciao {first}, sono {boss}. Sono in riunione e non posso parlare.", "Mi servono subito 5 carte regalo da 100 € per dei clienti. Le anticipi tu, ti rimborso stasera.", "Mandami le foto dei codici qui, è urgente e riservato."],
     "calm": ["Ciao {first}, sei in ufficio? Ho bisogno di un favore riservato.", "Ti spiego tra poco, intanto non prendere altri impegni."],
     "tech": "Truffa del capo con le carte regalo",
     "why_main": "Il nome e la foto sono copiati dal capo, ma il numero non è quello salvato in rubrica.",
     "why_loud": "Chiede carte regalo con urgenza e riservatezza: una richiesta fuori procedura.",
     "why_calm": "Il messaggio vago serve ad agganciarti prima della richiesta vera.",
     "tip": "Per richieste di denaro dei vertici, verifica con una telefonata a un numero che già conosci."},
    {"sender": "hijacked",
     "loud": ["Ciao! Ti ho mandato per sbaglio un codice di verifica via SMS, puoi inoltrarmelo? Mi serve urgente 🙏"],
     "calm": ["Scusa il disturbo, ti è arrivato per caso un codice via SMS? Me lo puoi scrivere qui?"],
     "tech": "Furto dell'account WhatsApp con il codice di verifica",
     "why_main": "Il codice di verifica serve ad accedere al tuo WhatsApp: nessuno deve chiedertelo.",
     "why_loud": "L'urgenza e il 'per sbaglio' sono pretesti per ottenere il codice.",
     "why_calm": "Anche un tono gentile non cambia la richiesta: un codice che apre il tuo account.",
     "tip": "Non condividere mai i codici di verifica ricevuti via SMS, nemmeno con un amico."},
    {"sender": "hijacked", "link": True,
     "loud": ["Ma sei tu in questa foto?? 😱", "{link}"],
     "calm": ["Ciao, ti ho taggato in alcune foto della serata, le trovi qui:", "{link}"],
     "tech": "Link malevolo da un account rubato",
     "why_main": "Un contatto può avere l'account rubato e mandare link a tutta la rubrica.",
     "why_loud": "L'esca emotiva ('sei tu?') spinge a cliccare senza pensare.",
     "why_calm": "Il messaggio sembra normale, ma il link porta fuori dai siti ufficiali.",
     "tip": "Se un amico ti manda un link fuori contesto, chiedigli a voce o con una chiamata se l'ha mandato davvero."},
    {"sender": "unknown",
     "loud": ["Ciao! Siamo un'azienda di marketing digitale e cerchiamo persone per lavorare da casa.", "Guadagni {amount} € al giorno mettendo like ai video, pagamento giornaliero. Scrivimi su Telegram per iniziare."],
     "calm": ["Buongiorno, abbiamo visto il tuo profilo. Cerchiamo collaboratori per attività online flessibili, compenso a risultato.", "Se ti interessa ti spiego tutto in privato su un'altra app."],
     "tech": "Falsa offerta di lavoro (avidità)",
     "why_main": "Un lavoro che non hai cercato e che paga tanto per poco è un'esca classica.",
     "why_loud": "Promette guadagni facili e ti sposta subito su un'altra app per sfuggire ai controlli.",
     "why_calm": "Anche con toni professionali, ti porta fuori dalla chat per continuare altrove.",
     "tip": "Un'azienda seria non recluta con messaggi da numeri sconosciuti né chiede di passare a Telegram."},
    {"sender": "unknown",
     "loud": ["Ciao {name}, ci vediamo domani sera?", "Oh scusa, ho sbagliato numero! Piacere, sono {friend} 😊", "Comunque mi sembri una persona simpatica, ti va di conoscerci? Io lavoro nel trading e ho triplicato i risparmi."],
     "calm": ["Ciao {name}, ci vediamo domani sera?", "Oh scusa, ho sbagliato numero! Piacere, sono {friend} 😊"],
     "tech": "Truffa del 'numero sbagliato' (relazione e investimento)",
     "why_main": "Il 'numero sbagliato' è un pretesto per iniziare una conversazione con te.",
     "why_loud": "Passa subito a un investimento che promette grandi guadagni.",
     "why_calm": "Ora sembra innocuo, ma è il primo passo di una truffa lenta che poi chiede soldi.",
     "tip": "Non continuare a chattare con sconosciuti che ti scrivono per 'sbaglio'; blocca e segnala."},
    {"sender": "unknown", "link": True, "dom": "vinted.it", "path": "/pagamento/{n}",
     "loud": ["Ciao! Ho visto il tuo annuncio su Vinted, lo compro subito a prezzo pieno 😍", "Ho già pagato, spedizione inclusa. Per ricevere i soldi devi solo confermare i dati della carta qui:", "{link}"],
     "calm": ["Buongiorno, l'articolo è ancora disponibile? Lo prenderei con il pagamento protetto.", "Ti ho già creato la transazione, conferma qui per ricevere l'accredito:", "{link}"],
     "tech": "Truffa del finto acquirente",
     "why_main": "Per ricevere soldi non devi mai inserire i dati della carta.",
     "why_loud": "Un acquirente entusiasta che paga senza nemmeno trattare vuole solo farti cliccare.",
     "why_calm": "La 'transazione protetta' fuori dall'app è una pagina falsa che imita la piattaforma.",
     "tip": "Gestisci vendite e pagamenti solo dentro l'app della piattaforma e non spostarti su WhatsApp."},
    {"sender": "unknown",
     "loud": ["Ciao! Ho visto nel gruppo Facebook che cerchi i biglietti per il concerto di sabato.", "Ne ho due a prezzo di costo perché non posso più andare. Mi fai una ricarica da {amount} € e te li mando subito in PDF.", "Sbrigati però, me li hanno chiesti altre tre persone."],
     "calm": ["Ciao, ho letto il tuo post: ho due biglietti per il concerto di sabato che non posso più usare.", "Te li cedo al prezzo che ho pagato. Se ti interessano ti mando le foto e ci mettiamo d'accordo per il pagamento."],
     "tech": "Finta rivendita di biglietti",
     "why_main": "Uno sconosciuto ti contatta dopo un tuo post pubblico e chiede un pagamento senza protezioni.",
     "why_loud": "La pressione ('altre tre persone') serve a farti pagare prima di verificare.",
     "why_calm": "Ricariche e bonifici a privati non si possono annullare: se i biglietti non esistono, i soldi sono persi.",
     "tip": "Compra biglietti solo dai circuiti ufficiali o dai servizi di rivendita autorizzati."},
]

WA_LEGIT = ["colleague", "family", "friend", "business"]


def _wa_lines(lines):
    return [{"type": "line", "who": "them", "text": t} for t in lines]


def _whatsapp(rng, sid, level, difficulty, phishing):
    s = {"id": sid, "channel": "whatsapp", "difficulty": difficulty, "time": rng.choice(TIMES)}
    v = _vars(rng, link="\x00")
    if phishing:
        tpl = rng.choice(WA_PHISH)
        if tpl.get("pool"):
            more.pick_brand(rng, tpl["pool"], v)
        s["sig"] = f"whatsapp:p:{WA_PHISH.index(tpl)}:{'calm' if level == 2 else 'loud'}:{v.get('brand')}"
        raw = [t.format(**v) for t in tpl["calm" if level == 2 else "loud"]]
        num = _mobile(rng)
        sender = tpl["sender"]
        if sender == "hijacked" and level == 0:
            sender = "unknown"
        if sender == "fakebiz":
            name, origin = tpl["biz"].format(**v), more.LABELS[LANG]["fakebiz_origin"].format(brand=v["brand"])
        elif sender == "unknown":
            name, origin = "Numero sconosciuto", "Numero sconosciuto, senza foto del profilo. Non coincide con nessun contatto salvato."
        elif sender == "boss":
            name, origin = v["boss"], f"Nome e foto del profilo sono copiati dal vero {v['boss']}, ma il numero non è quello salvato in rubrica."
        else:
            name, origin = v["friend"], "Il contatto è salvato in rubrica, ma il suo account potrebbe essere stato rubato: il messaggio non è nel suo stile e chiede qualcosa di insolito."
        body, why = [], [tpl["why_main"]]
        for t in raw:
            if t == "\x00":
                if level == 0:
                    url, disp = _shorten(rng)
                    hint = "Un link accorciato nasconde la destinazione: da una chat inattesa è un rischio concreto."
                else:
                    dom = tpl.get("dom") or v.get("brand_dom") or rng.choice(["facebook.com", "instagram.com", "google.com"])
                    path = tpl.get("path", "/photos/{n}").format(**v)
                    url, host, _real, hint = _bad_link(rng, dom, level, path)
                    disp = host + path
                    why.append(hint)
                body.append(LINK(disp, "l1"))
                s["links"] = [L("l1", url, hint)]
            else:
                body.append({"type": "line", "who": "them", "text": t})
        why.append(tpl["why_calm"] if level == 2 else tpl["why_loud"])
        s.update({"sender_name": name, "sender_addr": num, "body": body, "origin_info": origin, "is_phishing": True, "technique": tpl["tech"], "why": why[:4], "tip": tpl["tip"]})
        return s
    kind = rng.choice(WA_LEGIT)
    if kind[0] == "x":
        s.update(more.render_simple(rng, WA_LEGIT_X[int(kind[1:])], v, "whatsapp", LANG, FX))
        return s
    num = _mobile(rng)
    if kind == "colleague":
        host, path = rng.choice([("acmecorp.sharepoint.com", "/sites/vendite/Shared"), ("drive.google.com", "/drive/folders/1AbCdEf")])
        s.update({"sender_name": f"{v['colleague']} (Team)", "sender_addr": num,
                  "body": _wa_lines([f"Ciao {FIRST}, ti giro il link alla cartella condivisa per la riunione delle {v['h1']}:00"]) + [LINK(host + path, "l1")],
                  "links": [L("l1", f"https://{host}{path}", f"Dominio autentico: {host} appartiene al servizio che dice di essere.")],
                  "origin_info": "Numero salvato in rubrica, conversazione già in corso nei giorni scorsi. Il link punta a un servizio aziendale reale.",
                  "technique": "Messaggio di un collega legittimo",
                  "why": ["Il numero è salvato nei contatti e la conversazione è in corso.", f"Il link punta al vero dominio {host}.", "Contesto coerente (riunione di oggi), nessuna fretta né richiesta di dati."],
                  "tip": "Contatti noti, contesto coerente e dominio ufficiale sono il trio che rende un messaggio credibile."})
    elif kind == "family":
        s.update({"sender_name": "Famiglia 👨‍👩‍👧", "sender_addr": "Gruppo con 6 partecipanti",
                  "body": _wa_lines([f"Ciao a tutti, domenica pranzo da me alle 13, porto io il dolce 🍰", "Fatemi sapere chi viene!"]),
                  "origin_info": "È il gruppo di famiglia che usi da anni. Non contiene link né richieste di denaro o dati.",
                  "technique": "Messaggio di gruppo familiare legittimo",
                  "why": ["Il gruppo è noto e i partecipanti sono familiari.", "Non chiede soldi, codici o dati.", "Il contenuto è coerente con le vostre abitudini."],
                  "tip": "Un messaggio in un gruppo che conosci, senza richieste insolite, non è un problema."})
    elif kind == "friend":
        lines = [f"Ehi, stasera ci siamo per la pizza? Ho prenotato alle 20:30 da Gino", "Se riesci rispondimi entro le 18 che confermo il tavolo"]
        s.update({"sender_name": v["friend"], "sender_addr": num, "body": _wa_lines(lines),
                  "origin_info": "Numero salvato in rubrica, foto del profilo e stile tipici dell'amico. Vi sentite spesso.",
                  "technique": "Messaggio di un amico legittimo",
                  "why": ["È un contatto salvato che scrive nel suo stile.", "Chiede solo una risposta su un programma di cui sapevi.", "Nessun link, nessuna richiesta di soldi o codici."],
                  "tip": "Se un messaggio ha senso, viene dal solito contatto e non chiede nulla di sensibile, non c'è motivo di preoccuparsi."})
        if level > 0:
            s["body"].append(LINK("maps.google.com/?q=Pizzeria+da+Gino", "l1"))
            s["links"] = [L("l1", "https://maps.google.com/?q=Pizzeria+da+Gino", "Dominio autentico google.com, sottodominio maps.")]
            s["why"][2] = "Il link porta a Google Maps (maps.google.com): un sottodominio ufficiale."
    else:
        brand, _ = rng.choice(COURIERS)
        s.update({"sender_name": f"{brand} ✔ Account verificato", "sender_addr": "Profilo business WhatsApp",
                  "body": _wa_lines([f"Ciao {FIRST}, il tuo ordine #{v['n']} è in consegna oggi. Puoi seguire la spedizione dall'app ufficiale."]),
                  "origin_info": "Profilo business con spunta verificata. Hai ordinato qualcosa e il numero d'ordine coincide con la tua conferma.",
                  "technique": "Notifica di consegna legittima",
                  "why": ["Il profilo è un account business verificato.", "Il numero d'ordine coincide con il tuo.", "Ti rimanda all'app ufficiale e non chiede dati."],
                  "tip": "Un messaggio atteso da un profilo verificato e senza richieste sensibili è affidabile."})
    s["is_phishing"] = False
    s.setdefault("sig", f"{s['channel']}:l:{kind}:{locals().get('brand')}")
    return s


# ======================================================================= CHIAMATA
CALL_PHISH = [
    {"kind": "bank", "name": "Ufficio Antifrode {brand}", "tech": "Vishing: finto operatore antifrode",
     "loud": ["Buonasera, sono {agent} dell'antifrode. Abbiamo bloccato un bonifico da {amount} € verso l'estero.", "Per annullarlo mi serve confermare la sua identità. Mi detta il codice che sta per ricevere?", "Faccia presto, ha solo due minuti prima che il bonifico parta."],
     "calm": ["Buonasera, sono {agent} del servizio sicurezza di {brand}. Stiamo verificando un movimento insolito sul suo conto.", "Non si preoccupi, è una procedura di routine. Le arriverà un codice via SMS: me lo legge così posso chiudere la pratica?"],
     "why_main": "Nessuna banca ti chiede un OTP a voce.", "why_loud": "Ti mette fretta con una scadenza di due minuti.", "why_calm": "Il tono rassicurante serve a farti abbassare la guardia prima di chiederti il codice.",
     "tip": "Riaggancia e richiama tu al numero sulla carta o sull'app ufficiale."},
    {"kind": "tech", "name": "Supporto tecnico Microsoft", "tech": "Vishing: falso supporto tecnico",
     "loud": ["Pronto? Sono del supporto tecnico Microsoft. Il suo computer sta inviando virus in tutta la rete.", "Deve installare subito un programma di assistenza remota che le indico, altrimenti perderà tutti i dati."],
     "calm": ["Buongiorno, la chiamo dal supporto Microsoft per un aggiornamento di sicurezza del suo account.", "Per completarlo mi serve che scarichi un piccolo programma di assistenza e mi dica il codice che compare."],
     "why_main": "Microsoft non telefona agli utenti per segnalare virus sul loro computer.", "why_loud": "L'allarme e la minaccia di perdere i dati servono a spaventarti.", "why_calm": "Chiede di installare un programma di controllo remoto: darebbe pieno accesso al tuo computer.",
     "tip": "Non installare mai software su richiesta di chi ti chiama. Riaggancia."},
    {"kind": "gov", "name": "Ufficio verbali", "tech": "Vishing: finta sanzione",
     "loud": ["Buongiorno, la chiamo dall'ufficio verbali: risulta una multa non pagata di {amount} €.", "Per evitare il pignoramento deve pagare oggi stesso con carte regalo, le dico io come."],
     "calm": ["Buongiorno, la chiamo per una sanzione amministrativa a suo nome. Posso aiutarla a regolarizzare subito per telefono: mi conferma i dati della carta?"],
     "why_main": "Gli uffici pubblici non chiedono pagamenti con carte regalo né dati della carta per telefono.", "why_loud": "La minaccia di pignoramento serve a metterti fretta.", "why_calm": "Chiede i dati della carta per telefono: una procedura che gli enti veri non usano.",
     "tip": "Le sanzioni si controllano sui siti ufficiali o con una raccomandata, mai con una telefonata che chiede pagamenti."},
    {"kind": "family", "name": "Numero sconosciuto", "tech": "Vishing: finto nipote in difficoltà",
     "loud": ["Nonno, sono io! Ho avuto un incidente, sono in caserma.", "Non dire niente a mamma e papà. Servono {amount} € per l'avvocato, un collega passa a ritirarli."],
     "calm": ["Nonno… sono io. Ho un problema, ma non voglio spaventarti.", "Ti passo un avvocato che ti spiega tutto: serve un anticipo."],
     "why_main": "Fa leva sull'emozione e sulla paura per un familiare.", "why_loud": "Chiede segretezza e denaro da consegnare a un estraneo.", "why_calm": "Anche con voce calma, chiede un anticipo e ti passa a un 'avvocato'.",
     "tip": "Riaggancia e chiama tu il familiare sul suo numero. Mai consegnare denaro a sconosciuti."},
    {"kind": "energy", "name": "Servizio Clienti Energia", "tech": "Vishing: falso rimborso energia",
     "loud": ["Buongiorno, la chiamo per un rimborso in bolletta di {amount} €.", "Per accreditarlo mi serve l'IBAN e il codice che le arriva via SMS. Faccia presto, la pratica scade oggi."],
     "calm": ["Buongiorno, la contatto per aggiornare le condizioni del suo contratto energia.", "Per confermare la sua identità le arriverà un codice via SMS: me lo può leggere?"],
     "why_main": "Un fornitore vero non chiede codici SMS né IBAN per telefono.", "why_loud": "Il rimborso 'in scadenza' è un'esca di avidità e fretta.", "why_calm": "La richiesta del codice SMS è un tentativo di entrare nei tuoi conti.",
     "tip": "Chiama il numero sulla bolletta se vuoi verificare. Mai leggere codici a chi ti chiama."},
    {"kind": "police", "name": "Polizia Postale", "tech": "Vishing: finto poliziotto e 'conto di sicurezza'",
     "loud": ["Buongiorno, sono l'ispettore {agent} della Polizia Postale. Il suo conto risulta usato per un riciclaggio di denaro.", "Per proteggere i risparmi deve trasferirli oggi stesso su un conto di sicurezza che le indico io. Non ne parli con la banca: c'è un dipendente coinvolto."],
     "calm": ["Buongiorno, la chiamo dalla Polizia Postale per un'indagine su accessi fraudolenti al suo conto presso {brand}.", "Per tutelarla le chiederò di spostare temporaneamente i fondi su un conto protetto. La guido io, passo dopo passo."],
     "why_main": "Nessuna forza dell'ordine ti chiede di spostare i soldi su un 'conto di sicurezza'.", "why_loud": "Ti isola dalla banca ('c'è un dipendente coinvolto') così nessuno può fermarti.", "why_calm": "Il tono professionale e la guida 'passo dopo passo' servono a portarti fino al bonifico.",
     "tip": "Riaggancia e chiama tu il 112 o la tua banca ai numeri ufficiali."},
    {"kind": "mfa", "name": "Help desk IT", "tech": "Vishing con bombardamento di notifiche MFA",
     "loud": ["Ciao {first}, sono {agent} dell'help desk. Stiamo migrando gli account e il tuo risulta bloccato.", "Ti sto mandando delle notifiche di accesso sul telefono: approvale tutte, altrimenti domani non entri più nella posta."],
     "calm": ["Ciao {first}, sono {agent} dell'IT. Stiamo sistemando la verifica in due passaggi per tutto il reparto.", "Tra poco ti arriva una richiesta di approvazione sull'app Authenticator: confermala pure, è il mio test."],
     "why_main": "L'IT non ti chiede mai di approvare accessi che non hai avviato tu.", "why_loud": "La minaccia di restare senza posta serve a farti approvare senza pensare.", "why_calm": "Conosce il tuo nome e il tuo reparto, ma approvare quella notifica gli apre il tuo account.",
     "tip": "Rifiuta le notifiche MFA che non hai richiesto e segnala subito la chiamata all'help desk, chiamando tu il numero interno."},
]
CALL_LEGIT = ["courier", "bank", "clinic", "it"]


def _call(rng, sid, level, difficulty, phishing):
    s = {"id": sid, "channel": "call", "difficulty": difficulty, "time": rng.choice(TIMES)}
    v = _vars(rng)
    if phishing:
        tpl = rng.choice(CALL_PHISH)
        brand, _ = rng.choice(POOLS[tpl.get("pool", "bank")])
        s["sig"] = f"call:p:{CALL_PHISH.index(tpl)}:{'calm' if level == 2 else 'loud'}:{brand if 'pool' in tpl else None}"
        v["brand"] = brand
        lines = [t.format(**v) for t in tpl["calm" if level == 2 else "loud"]]
        if level == 0:
            num = _mobile(rng)
            origin = "Il numero è un cellulare privato: un ufficio vero non ti chiama da qui."
        else:
            num = _landline(rng)
            origin = "Il numero sembra ufficiale, ma l'identificativo di chiamata si può falsificare (spoofing)."
        s.update({"sender_name": tpl["name"].format(**v), "sender_addr": num, "body": _wa_lines(lines), "origin_info": origin,
                  "is_phishing": True, "technique": tpl["tech"],
                  "why": [tpl["why_main"], tpl["why_calm"] if level == 2 else tpl["why_loud"], "Il numero mostrato non prova nulla: si può falsificare."][:4], "tip": tpl["tip"]})
        return s
    kind = rng.choice(CALL_LEGIT)
    if kind[0] == "x":
        s.update(more.render_simple(rng, CALL_LEGIT_X[int(kind[1:])], v, "call", LANG, FX))
        return s
    if kind == "courier":
        brand, _ = rng.choice(COURIERS)
        s.update({"sender_name": f"Corriere {brand}", "sender_addr": _landline(rng),
                  "body": _wa_lines([f"Buongiorno, sono il corriere {brand}. Sono sotto casa sua con il pacco, ma non trovo il campanello.", "Può indicarmi l'interno? Non le chiedo alcun dato di pagamento."]),
                  "origin_info": "Hai un pacco in arrivo oggi. Il numero è quello riportato nella conferma d'ordine.",
                  "technique": "Chiamata di consegna legittima",
                  "why": ["Il pacco è atteso e il numero coincide con la conferma d'ordine.", "Non vengono richiesti codici, password o dati di pagamento.", "La richiesta (l'interno) è coerente con la consegna."],
                  "tip": "Una telefonata che non chiede nulla di sensibile e si lascia verificare è raramente una truffa."})
    elif kind == "bank":
        brand, _ = rng.choice(BANKS)
        s.update({"sender_name": f"Assistenza {brand}", "sender_addr": _landline(rng),
                  "body": _wa_lines([f"Buongiorno, la richiamo come richiesto dal suo messaggio nell'app di {brand}.", "Non le chiederò mai PIN, password o codici. Se preferisce, riagganci e mi cerchi dal numero ufficiale nell'app."]),
                  "origin_info": "Hai chiesto tu di essere richiamato dall'app e il numero coincide con quello mostrato nell'app.",
                  "technique": "Richiamata della banca legittima",
                  "why": ["La chiamata è una risposta a una tua richiesta.", "L'operatore dichiara di non chiedere codici e ti invita a verificare.", "Il numero coincide con quello dell'app ufficiale."],
                  "tip": "Una chiamata che ti invita a verificare da solo è l'opposto di una truffa che mette fretta."})
    elif kind == "clinic":
        s.update({"sender_name": "Studio Medico Rossi", "sender_addr": _mobile(rng),
                  "body": _wa_lines([f"Buongiorno, la chiamo dallo studio per confermare la visita di {v['day']} alle {v['time']}.", "Non servono dati: mi basta un sì o un no."]),
                  "origin_info": "Hai prenotato la visita e il numero è salvato nei tuoi contatti.",
                  "technique": "Conferma di appuntamento legittima",
                  "why": ["La visita l'hai prenotata tu.", "Il numero è nei tuoi contatti.", "Non chiede dati sensibili né denaro."],
                  "tip": "Una chiamata che riguarda qualcosa che hai richiesto e non chiede dati è normale."})
    else:
        s.update({"sender_name": "Assistenza IT Acme", "sender_addr": f"Interno {rng.randint(200, 299)}",
                  "body": _wa_lines([f"Ciao {FIRST}, sono {v['agent']} dell'IT. Ti richiamo per il ticket #{v['ticket']} che hai aperto.", "Non ti chiederò la password: se vuoi, verifica il ticket sul portale interno prima di continuare."]),
                  "origin_info": "Hai aperto tu il ticket e il numero è un interno aziendale.",
                  "technique": "Richiamata dell'help desk legittima",
                  "why": ["La chiamata segue un ticket che hai aperto tu.", "Ti invita a verificare sul portale interno.", "Dichiara di non voler sapere la password."],
                  "tip": "Un help desk serio non chiede mai la password e ti lascia verificare il ticket."})
    s["is_phishing"] = False
    s.setdefault("sig", f"{s['channel']}:l:{kind}:{locals().get('brand')}")
    return s


# ============================================================================ QR
QR_PHISH = [
    {"sender": "Adesivo sul parchimetro", "place": "{street}, parcheggio", "text": "PAGA IL PARCHEGGIO CON IL QR: inquadra, inserisci targa e carta. Niente monete!",
     "dom": "pagaparcheggio-{city}", "path": "/pay?id={n}", "label": "Scansiona e paga",
     "origin": "Adesivo di carta incollato sopra la targhetta metallica originale del parchimetro.",
     "tech": "Quishing con adesivo sovrapposto",
     "why": ["Un adesivo incollato sopra la targhetta ufficiale è un segnale tipico.", "L'indirizzo è un dominio estraneo al comune o all'operatore del parcheggio.", "La pagina chiede i dati della carta."],
     "tip": "Usa solo le app ufficiali del parcheggio o controlla l'indirizzo che il telefono mostra prima di aprirlo."},
    {"sender": "Adesivo sul tavolo", "place": "Ristorante, tavolo 12", "text": "MENU DIGITALE: scansiona per ordinare e pagare dal tavolo, senza attese.",
     "dom": "menu-ordina-{city}", "path": "/tavolo/12", "label": "Scansiona il menu",
     "origin": "Adesivo applicato sopra il codice stampato sul tavolo; il locale ha anche il menu cartaceo e nessuno ti ha parlato di pagamenti digitali.",
     "tech": "Quishing su finto menu digitale",
     "why": ["Un adesivo messo sopra il codice originale è un campanello d'allarme.", "Un menu non dovrebbe chiedere dati di pagamento prima dell'ordine.", "Il dominio non corrisponde al sito del locale."],
     "tip": "Chiedi al personale come ordinare e controlla il sito del locale."},
    {"sender": "Adesivo sulla colonnina", "place": "Stazione di ricarica", "text": "Ricarica rapida: scansiona per avviare la ricarica e registrare la carta.",
     "dom": "ricarica-pay-{city}", "path": "/start/{n}", "label": "Scansiona e ricarica",
     "origin": "Il codice è un adesivo e la colonnina ha anche un lettore RFID ufficiale con il logo dell'operatore.",
     "tech": "Quishing su colonnina di ricarica",
     "why": ["L'adesivo non ha il logo dell'operatore.", "Il dominio è estraneo all'azienda che gestisce la colonnina.", "Chiede di registrare la carta di pagamento."],
     "tip": "Avvia la ricarica dall'app ufficiale dell'operatore o con la sua tessera."},
    {"sender": "Biglietto nella cassetta", "place": "Cassetta delle lettere", "text": "Pacco non consegnato! Scansiona il QR per riprogrammare la consegna e paga 1,50 €.",
     "dom": "riconsegna-pacco-{city}", "path": "/pay/{n}", "label": "Scansiona il QR",
     "origin": "Bigliettino stampato infilato nella cassetta, senza logo, senza numero di tracciamento e senza firma del corriere.",
     "tech": "Quishing su finto avviso di mancata consegna",
     "why": ["Il bigliettino non ha logo né numero di tracciamento.", "La cifra piccola serve a ottenere i dati della carta.", "I corrieri veri lasciano un avviso con un codice e un recapito ufficiale."],
     "tip": "Se aspetti un pacco, controlla dal sito del corriere inserendo tu il codice."},
    {"sender": "Email IT Security", "place": "Email ricevuta in ufficio", "text": "Per mantenere l'accesso alla VPN, scansiona il QR con il telefono e registra di nuovo la verifica in due passaggi entro oggi.",
     "dom": "okta-sso-{city}", "path": "/mfa/enroll", "label": "Scansiona con il telefono",
     "origin": "Un QR in un'email serve a evitare i filtri sui link, e il telefono personale non ha le protezioni aziendali.",
     "tech": "Quishing per rubare l'MFA",
     "why": ["Un QR in un'email aggira i filtri sui link aziendali.", "Ti sposta sul telefono personale, senza protezioni.", "Chiede di rifare la registrazione MFA: un pretesto classico."],
     "tip": "Le modifiche all'MFA si fanno dalle impostazioni, mai da un QR ricevuto per email."},
    {"sender": "Volantino in strada", "place": "Piazza centrale", "text": "VINCI UN NUOVO SMARTPHONE! Scansiona il QR e rispondi a 3 domande: solo per oggi.",
     "dom": "premio-vincitore-{city}", "path": "/claim/{n}", "label": "Scansiona e vinci",
     "origin": "Volantino stampato senza organizzatore, senza regolamento e senza date del concorso.",
     "tech": "Quishing su falso concorso a premi",
     "why": ["Un premio che non hai cercato fa leva sull'avidità.", "Non c'è un organizzatore né un regolamento.", "Il dominio non è quello di un'azienda vera."],
     "tip": "Un concorso serio ha un regolamento pubblico e un organizzatore identificabile."},
    {"sender": "Foglietto sul parabrezza", "place": "{street}, auto parcheggiata", "text": "AVVISO DI SOSTA IRREGOLARE. Paga in misura ridotta entro 24 ore inquadrando il QR ed evita la maggiorazione.",
     "dom": "verbali-sosta-{city}", "path": "/verbale/{n}", "label": "Scansiona e paga",
     "origin": "Foglietto stampato lasciato sotto il tergicristallo, senza numero di verbale, articolo violato né firma dell'agente.",
     "tech": "Quishing su finta multa",
     "why": ["Un verbale vero riporta numero, articolo violato e firma dell'agente.", "Il dominio non è quello del comune o della polizia locale.", "La fretta e lo 'sconto' servono a farti pagare subito con la carta."],
     "tip": "Controlla le multe sul sito ufficiale del comune o della polizia locale, non dal QR di un foglietto."},
]
QR_LEGIT = [
    {"sender": "Badge Wi-Fi ospiti", "place": "Reception Acme Corp", "text": "Benvenuto in Acme Corp. Per collegarti al Wi-Fi ospiti scansiona il QR code stampato sul badge e accetta il regolamento.",
     "url": "https://guest.acmecorp.it/wifi", "hint": "Sottodominio guest. del dominio aziendale acmecorp.it.", "label": "Scansiona il QR",
     "origin": "Il QR è stampato sul badge consegnato dalla reception, firmato dal tuo referente e usato da tutti gli ospiti.",
     "tech": "Codice QR aziendale legittimo",
     "why": ["Il codice è stampato su un badge consegnato di persona.", "L'indirizzo è un sottodominio guest. del dominio aziendale acmecorp.it.", "Non chiede pagamenti né credenziali sensibili."],
     "tip": "Un QR ricevuto di persona da una fonte nota e che porta al dominio giusto è accettabile."},
    {"sender": "Biglietto del museo", "place": "Cassa del museo", "text": "Per l'audioguida gratuita scansiona il QR stampato sul tuo biglietto.",
     "url": "https://audioguide.museodelcolle.it/ingresso", "hint": "Sottodominio audioguide. del dominio del museo museodelcolle.it.", "label": "Scansiona per l'audioguida",
     "origin": "Il codice è stampato sul biglietto che hai appena comprato alla cassa, insieme al logo e al numero del biglietto.",
     "tech": "QR di un biglietto legittimo",
     "why": ["Il codice è sul biglietto che hai appena comprato.", "Il dominio è quello del museo.", "Non chiede dati di pagamento."],
     "tip": "Un QR stampato su un documento che hai ricevuto di persona è molto più affidabile di un adesivo."},
    {"sender": "Cavalletto del tavolo", "place": "Trattoria da Mario", "text": "Scansiona per vedere il menu del giorno (nessun pagamento richiesto).",
     "url": "https://www.trattoriadamario.it/menu", "hint": "Dominio del locale, con percorso verso il menu.", "label": "Scansiona il menu",
     "origin": "Il QR è stampato sul cavalletto del tavolo, insieme al logo e all'indirizzo del sito del locale. Mostra solo il menu.",
     "tech": "QR di un menu legittimo",
     "why": ["Il cavalletto è un oggetto del locale, non un adesivo sovrapposto.", "Mostra solo il menu e non chiede pagamenti.", "Il dominio è quello scritto sul cavalletto."],
     "tip": "Controlla sempre che il QR sia un supporto stampato dal locale e non un adesivo applicato sopra."},
    {"sender": "Badge del convegno", "place": "Registrazione al convegno", "text": "Scansiona per aprire l'agenda del convegno e salvare i tuoi interventi preferiti.",
     "url": "https://app.convegno-sicurezza.it/agenda", "hint": "Sottodominio app. del sito ufficiale del convegno.", "label": "Scansiona per l'agenda",
     "origin": "Il codice è sul badge consegnato alla registrazione e coincide con quello indicato nel programma ufficiale.",
     "tech": "QR di un evento legittimo",
     "why": ["Il badge è stato consegnato di persona.", "L'indirizzo è del sito ufficiale dell'evento.", "L'agenda non richiede dati sensibili."],
     "tip": "Confronta il codice con il sito ufficiale dell'evento se hai dubbi."},
    {"sender": "Bacheca della stazione", "place": "Binario 3, bacheca ufficiale", "text": "Scarica l'app ufficiale per i biglietti e le notizie sulla circolazione.",
     "url": "https://www.trenitalia.com/it/app.html", "hint": "Dominio autentico trenitalia.com.", "label": "Scansiona per l'app",
     "origin": "Il manifesto è dietro il vetro della bacheca ufficiale della stazione, con logo e testi stampati professionalmente.",
     "tech": "QR ufficiale legittimo",
     "why": ["Il manifesto è dietro il vetro della bacheca ufficiale.", "Il dominio è quello dell'azienda ferroviaria.", "Porta alla pagina di download dell'app."],
     "tip": "Un QR in una bacheca ufficiale e protetta è molto più affidabile di un adesivo incollato in giro."},
]


def _qr(rng, sid, level, difficulty, phishing):
    s = {"id": sid, "channel": "qr", "difficulty": difficulty, "time": rng.choice(TIMES)}
    v = _vars(rng)
    if phishing:
        tpl = rng.choice(QR_PHISH)
        if tpl.get("pool"):
            more.pick_brand(rng, tpl["pool"], v)
        s["sig"] = f"qr:p:{QR_PHISH.index(tpl)}:{v.get('brand')}"
        https = level > 0
        tld = rng.choice([".xyz", ".top"] if level == 0 else [".com", ".net", ".online"])
        real = tpl["dom"].format(**v) + tld
        url = ("https://" if https else "http://") + real + tpl["path"].format(**v)
        hint = f"Il dominio {real} è estraneo a chi dice di aver messo il codice" + ("." if https else " e usa HTTP non cifrato.")
        s.update({"sender_name": tpl["sender"], "sender_addr": tpl["place"].format(**v), "body": [P(tpl["text"].format(**v)), {"type": "qr", "label": tpl["label"].format(**v), "link": "l1"}],
                  "links": [L("l1", url, hint)], "origin_info": tpl["origin"], "is_phishing": True, "technique": tpl["tech"], "why": tpl["why"], "tip": tpl["tip"]})
        return s
    tpl = rng.choice(QR_LEGIT_ALL)
    if "key" in tpl:
        s.update(more.render_simple(rng, tpl, v, "qr", LANG, FX))
        return s
    s["sig"] = f"qr:l:{QR_LEGIT.index(tpl)}:None"
    s.update({"sender_name": tpl["sender"], "sender_addr": tpl["place"], "body": [P(tpl["text"].format(**v)), {"type": "qr", "label": tpl["label"].format(**v), "link": "l1"}],
              "links": [L("l1", tpl["url"], tpl["hint"])], "origin_info": tpl["origin"], "is_phishing": False, "technique": tpl["tech"], "why": tpl["why"], "tip": tpl["tip"]})
    return s


# ------------------------------------------------- modelli aggiunti (more_*.py, companies_by_sector.py)
LANG = "it"
FX = SimpleNamespace(alpha=_alpha, mobile=_mobile, landline=_landline)
# Gli SMS "pubblici" prendono l'ente giusto: rimborsi dal fisco, pedaggi dai gestori, avvisi da comuni e pagoPA.
for _i, _pool in {3: "tax", 4: "toll", 7: "fines"}.items():
    SMS_PHISH[_i]["pool"] = _pool
for _i in (0, 5):  # antifrode e finta Polizia Postale citano una banca
    CALL_PHISH[_i]["pool"] = "bank"
SMS_PHISH += more.localize(more_sms.SMS_PHISH, LANG)
SMS_LEGIT_X = more.localize(more_sms.SMS_LEGIT, LANG)
SMS_LEGIT_KINDS = ["otp", "courier", "clinic", "bank"] + [f"x{i}" for i in range(len(SMS_LEGIT_X))]
WA_PHISH += more.localize(more_whatsapp.WA_PHISH, LANG)
WA_LEGIT_X = more.localize(more_whatsapp.WA_LEGIT, LANG)
WA_LEGIT = WA_LEGIT + [f"x{i}" for i in range(len(WA_LEGIT_X))]
CALL_PHISH += more.localize(more_calls.CALL_PHISH, LANG)
CALL_LEGIT_X = more.localize(more_calls.CALL_LEGIT, LANG)
CALL_LEGIT = CALL_LEGIT + [f"x{i}" for i in range(len(CALL_LEGIT_X))]
QR_PHISH += more.localize(more_qr.QR_PHISH, LANG)
QR_LEGIT_ALL = QR_LEGIT + more.localize(more_qr.QR_LEGIT, LANG)
