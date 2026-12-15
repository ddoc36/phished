"""English version of scenario_generator_it.py: procedural scenarios for email, SMS, WhatsApp, calls and QR codes.

The code mirrors scenario_generator_it.py step by step and makes the same random choices in the same
order, so a scenario id gives the same case in both languages. When you change one file,
change the other the same way: tests/test_languages_it_en.py compares them on thousands of seeds.
Language-neutral data (brands, domains, numbers, ids) is imported from scenario_generator_it.py.
"""
import random

from . import email_templates_en as emails
from types import SimpleNamespace

from . import workplace_email_texts_en as content_work_en, workplace_email_builder as work
from . import bilingual_template_tools as more, call_templates_bilingual as more_calls, qr_templates_bilingual as more_qr, sms_templates_bilingual as more_sms, whatsapp_templates_bilingual as more_whatsapp
from .companies_by_sector import POOLS
from .scenario_building_blocks import FIRST, NAME, P, CTA, LINK, L, personalize, recipient_for
from .scenario_generator_it import (BANKS, BOSSES, CHANNEL_CODE, CHANNELS, CITIES, COLLEAGUES, COURIERS, DIFF_CODE, DIFFS,  # noqa: F401
                        FREEMAIL, FRIENDS, GOV, LEVELS, MERCHANTS, STREETS, TIMES, TLDS, _alpha, _glyph, _ip,
                        _landline, _mobile, _shorten, _split, make_id, parse_id)


# Same length and order as the lists in scenario_generator_it.py.
WORDS = ["verify", "security", "support", "access", "account", "confirm", "help", "customer", "login"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]


def _vars(rng, **extra):
    v = {
        "first": FIRST, "hours": rng.choice([2, 3, 6, 12, 24]),
        "amount": f"{rng.randint(5, 480)}.{rng.choice(['00', '50', '90', '99'])}",
        "fee": f"{rng.randint(1, 3)}.{rng.choice(['49', '95', '99'])}",
        "code": f"{rng.choice(['SDA', 'BRT', 'GL'])}{rng.randint(100000, 999999)}",
        "last4": rng.randint(1000, 9999), "fakenum": f"800 555 {rng.randint(100, 999)}",
        "otp": rng.randint(100000, 999999), "time": rng.choice(["09:30", "10:15", "11:45", "15:00", "16:30"]),
        "day": rng.choice(DAYS), "agent": rng.choice(["Marco", "Sara", "Luca", "Elena", "Paolo"]),
        "ticket": rng.randint(10000, 99999), "n": rng.randint(10000, 99999),
        "merchant": rng.choice(MERCHANTS), "colleague": rng.choice(COLLEAGUES),
        "friend": rng.choice(FRIENDS), "boss": rng.choice(BOSSES), "parent": rng.choice(["Mum", "Dad"]),
        "street": rng.choice(STREETS), "city": rng.choice(CITIES), "h1": rng.choice([9, 10, 11, 14]), "name": rng.choice(FRIENDS),
    }
    v["h2"] = v["h1"] + 3
    v.update(extra)
    return v


# ------------------------------------------------------------ lookalike domains
def squat(domain, rng, level):
    """Returns (full_host, real_domain, kind, explanation)."""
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
        return real, real, kind, f"The domain {real} imitates {domain} by swapping a letter for a similar-looking character."
    if kind == "tld":
        real = f"{base}-{word}{rng.choice(TLDS)}"
        return real, real, kind, f"The domain {real} contains the brand name but has an unrelated ending."
    if kind == "combo":
        real = f"{base}-{word}-customers{rng.choice(TLDS)}"
        return real, real, kind, f"{real} adds words to the brand name: it does not belong to {domain}."
    real = f"{word}-{base}-cloud{rng.choice(TLDS)}"
    return f"login.{domain}.{real}", real, kind, f"The address looks like {domain}, but the real domain is {real}: 'login.{domain}.' is just a subdomain."


def _bad_link(rng, domain, level, path):
    host, real, _kind, why = squat(domain, rng, level)
    https = level > 0
    if not https:
        why += " It also uses HTTP, which is not encrypted."
    return ("https://" if https else "http://") + host + path, host, real, why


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
DEVICES = ["Chrome on Windows 11", "Safari on iPhone", "Firefox on Linux", "Edge on Windows 10", "Chrome on Android"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def _email_vars(rng, brand, cat):
    c = emails.CATS[cat]
    v = _vars(rng, brand=brand)
    v.update({"acct": c["acct"], "acct_s": c["acct"], "acct_a": c["acct"], "device": rng.choice(DEVICES), "last2": rng.randint(10, 99),
              "date": f"{rng.randint(1, 28)} {rng.choice(MONTHS[:11])} 2026"})
    return v


def _email(rng, sid, level, difficulty, phishing):
    if rng.random() < 0.3:  # circa un caso su tre è un'email di lavoro (BEC, paghe, allegati, thread)
        return work.build(rng, sid, level, difficulty, phishing, content_work_en, _email_vars(rng, "Acme Corp", "cloud"))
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
        greet = f"Hi {FIRST}," if level == 2 else rng.choice(["Dear customer,", "Dear user,"])
        subject = (tpl["calm_subject"] if level == 2 else tpl["subject"]).format(**v)
        url = f"https://{host}{tpl['path']}"
        if level == 2:
            url += f"?redirect=https://{domain}"
        hint = dom_why if level != 2 else f"TRAP: the real domain is {real}. The genuine site only appears in the ?redirect= parameter."
        kv = emails.kv_rows(cat, v)
        body = emails.compose(greet, paras, kv, emails.closing(level, formal), f"The {name} Team\n{sender}", foot, CTA(tpl["cta"], "l1"), extras=extras)
        links = [L("l1", url, hint),
                 L("l2", f"https://www.{domain}/privacy", "This link goes to the real site: scammers copy the genuine footer to look credible. The link that matters is the main button.")]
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
            why.append("SPF, DKIM and DMARC show PASS only because the attacker set up DNS for their own lookalike domain.")
            why.append("The tone is calm and professional: there is no urgency, but the button leads to a domain that isn't the brand's.")
            why.append("The signature, footer and privacy link are copied from real messages: they prove nothing.")
        else:
            why.append(tpl["why"])
            if s["spf"] != "PASS":
                why.append("The SPF/DKIM/DMARC checks failed or are missing: the server is not authorized by the brand.")
            if s["reply_to"].split("@")[1] in FREEMAIL:
                why.append(f"The Reply-To goes to {s['reply_to']}, a free email address unrelated to the brand.")
        s.update({"is_phishing": True, "technique": tpl["tech"], "why": why[:4], "tip": tpl["tip"]})
    else:
        tpl = emails.pick_legit(rng, cat)
        s["sig"] = f"email:l:{tpl['key']}:{name}"
        sender_domain = domain if level < 2 else f"mail.{domain}"
        local = rng.choice(["no-reply", "noreply", "notifications"])
        link_host = f"www.{domain}" if level < 2 else f"email.{domain}"
        greet = f"Dear {NAME}," if formal else f"Hi {FIRST},"
        paras = [t.format(**v) for t in tpl["p"]]
        kv = emails.kv_rows(cat, v, tpl["kv"])
        body = emails.compose(greet, paras, kv, emails.closing(level, formal), f"The {name} Team\n{sender}", foot, LINK(tpl["label"], "l1"), extras=extras)
        why = [f"The sender and the link belong to the real domain {domain}.", "SPF, DKIM and DMARC pass, and nobody asks for your data.", "The tone is calm and informative, with no deadlines."]
        if level == 2:
            why[0] = f"The link uses a tracking subdomain (email.{domain}) that belongs to the brand: read the domain from right to left."
        s.update({"sender_name": sender, "sender_addr": f"{local}@{sender_domain}", "subject": tpl["subject"].format(**v),
                  "spf": "PASS", "dkim": "PASS", "dmarc": "PASS", "return_path": f"bounces@{sender_domain}", "reply_to": f"{local}@{sender_domain}",
                  "body": body,
                  "links": [L("l1", f"https://{link_host}{tpl['path']}", f"Genuine domain {domain}: {link_host} is one of its subdomains."),
                            L("l2", f"https://www.{domain}/privacy", f"Privacy notice on the genuine domain {domain}.")],
                  "is_phishing": False, "technique": tpl["tech"], "why": why, "tip": tpl["tip"]})
    return s


# ========================================================================== SMS
SMS_PHISH = [
    {"kind": "courier", "path": "/p/{n}",
     "loud": "{brand}: your parcel {code} is on hold. Pay €{fee} in redelivery fees today or it will be returned. {link}",
     "calm": "{brand}: a parcel is waiting in your name ({code}). Choose your delivery date here: {link}",
     "tech": "Fake delivery smishing",
     "why_loud": "The small amount and the 'today' deadline are there to make you pay without thinking.",
     "why_calm": "You weren't expecting a parcel, and the link leads away from the courier's website.",
     "tip": "Only check tracking in the courier's official app or website, typing in the code yourself."},
    {"kind": "bank", "path": "/security/verify",
     "loud": "{brand}: unauthorized access to your account. Verify your identity now or your card will be blocked: {link}",
     "calm": "{brand}: we have updated the security terms of your account. Confirm your details here within 48 hours: {link}",
     "tech": "Bank smishing",
     "why_loud": "A threat to block your card plus a rush: the typical pressure of a scam message.",
     "why_calm": "A bank doesn't ask you to 'confirm your details' through a link sent by text message.",
     "tip": "Open your bank's official app, never a link you received by text message."},
    {"kind": "bank", "path": None,
     "loud": "{brand}: unauthorized payment of €{amount} on card ****{last4}. If this wasn't you, call our free number {fakenum} now.",
     "calm": "{brand}: a €{amount} transaction is awaiting confirmation on card ****{last4}. To cancel it, contact support on {fakenum}.",
     "tech": "Smishing with a callback to a fake number",
     "why_loud": "The message creates fear to make you call someone who will answer as the 'fraud team'.",
     "why_calm": "There are no links, so the message gets past filters and leads you to a vishing call.",
     "tip": "Always call the number printed on your card or shown in the official app."},
    {"kind": "gov", "path": "/refund/request",
     "loud": "{brand}: a refund of €{amount} is available. Enter your IBAN within {hours} hours to receive it: {link}",
     "calm": "{brand}: your records can be updated. Check your details to receive your refund: {link}",
     "tech": "Fake government refund",
     "why_loud": "The promise of a refund plays on greed, and the deadline rushes you.",
     "why_calm": "A public agency doesn't ask for your bank details with a text message and a link.",
     "tip": "For government matters, sign in on the official portal with SPID or CIE (Italy's digital IDs)."},
    {"kind": "gov", "path": "/toll/pay",
     "loud": "{brand}: you have an unpaid toll of €{fee}. Pay within {hours} hours to avoid penalties: {link}",
     "calm": "{brand}: we recorded a passage with no charge (€{fee}). Settle it here: {link}",
     "tech": "Fake toll smishing",
     "why_loud": "A small sum and a threatened fine: you would pay straight away without checking.",
     "why_calm": "Paying a small amount is a way to get you to enter your full card details.",
     "tip": "Check tolls in the official app or website, not through links you receive."},
    {"kind": "courier", "path": "/customs/{n}",
     "loud": "{brand}: parcel {code} is held at customs. Pay {fee} € in import duty within {hours} hours or it will be returned: {link}",
     "calm": "{brand}: a {fee} € fee is needed to clear parcel {code} through customs. Details and payment: {link}",
     "tech": "Smishing about fake customs fees",
     "why_loud": "The threat of returning the parcel and the short deadline are there to make you pay straight away.",
     "why_calm": "Real import duty comes with an invoice and exact references, not a generic link in a text.",
     "tip": "If you're expecting a parcel from abroad, check any duty on the courier's official site by typing the code yourself."},
    {"kind": "bank", "path": "/app/devices",
     "loud": "{brand}: a new device was linked to your app on {day} at {time}. If you don't recognise it, block it now: {link}",
     "calm": "{brand}: we noticed the app being activated on a new smartphone. If you don't recognise it, manage your devices here: {link}",
     "tech": "Smishing about a fake new device",
     "why_loud": "It scares you with an unknown sign-in so that you open the fake site to 'block' it.",
     "why_calm": "It imitates real notifications, but linked devices can only be managed from the official app.",
     "tip": "Open your banking app yourself and check the linked devices: don't use the link in the text."},
    {"kind": "gov", "path": "/notices/{n}",
     "loud": "{brand}: there is an unpaid payment notice in your name (ref. {n}). Avoid the surcharge by paying within {hours} hours: {link}",
     "calm": "{brand}: a notice about your account is available online (ref. {n}). View the document: {link}",
     "tech": "Smishing about a fake payment notice",
     "why_loud": "The upcoming surcharge and the deadline are there to make you pay in a hurry.",
     "why_calm": "Real notices are found in the private area of the official portal, after a secure sign-in.",
     "tip": "Notices and fines arrive by registered post or certified email: check on the official portals, not through links in texts."},
]


def _sms_sender(rng, level, brand):
    if level == 0:
        num = _mobile(rng)
        return "Unknown number", num, f"The sender is a private mobile number ({num}), not a registered {brand} sender.", "A real company doesn't text you from a private mobile number."
    clean = _alpha(brand)
    if level == 1:
        name = f"{clean[:7]}-Info"
        return name, name, f"The alphanumeric sender '{name}' can be spoofed and can land in the same thread as genuine messages.", "The sender name can be faked: it proves nothing."
    name = clean[:11]
    return name, name, f"The sender '{name}' appears in the same thread as genuine messages, but it can be spoofed: the content matters, not the name.", "The sender name can be faked: it proves nothing."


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
            origin += " The number in the text doesn't match the one printed on your card."
            why.append("The number in the message doesn't match the official one.")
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
                  "body": [P(f"Confirmation code for your €{v['amount']} payment to {v['merchant']}: {v['otp']}. Don't share it with anyone, not even bank staff.")],
                  "origin_info": f"You just made a purchase on {v['merchant']}. The registered sender is in the same thread as the bank's genuine messages.",
                  "technique": "Legitimate OTP code",
                  "why": ["You were expecting the message: you just made a purchase.", "It explicitly tells you not to share the code.", "It has no links and asks you to do nothing."],
                  "tip": "An OTP you requested yourself is normal. It is never normal for someone to ask you for it."})
    elif kind == "courier":
        brand, domain = rng.choice(COURIERS)
        host = f"www.{domain}" if level < 2 else f"tracking.{domain}"
        path = f"/tracking?c={v['code']}"
        name = _alpha(brand)[:11]
        s.update({"sender_name": name, "sender_addr": name,
                  "body": [P(f"{brand}: your parcel {v['code']} will be delivered today between {v['h1']}:00 and {v['h2']}:00. Track your shipment:"), LINK(host + path, "l1")],
                  "links": [L("l1", f"https://{host}{path}", f"Genuine domain {domain}: {host} is one of its subdomains.")],
                  "origin_info": f"You ordered something and the code {v['code']} matches the one in your order confirmation.",
                  "technique": "Legitimate delivery notice",
                  "why": [f"The link goes to the real domain {domain}.", "The tracking code matches your order.", "It doesn't ask for payments or personal data."],
                  "tip": "An expected message, with a code you know and a link to the official domain, is trustworthy."})
    elif kind == "clinic":
        s.update({"sender_name": "Rossi Medical Practice", "sender_addr": _mobile(rng),
                  "body": [P(f"Reminder: check-up on {v['day']} at {v['time']}. To cancel, reply to this message.")],
                  "origin_info": "The number is saved in your contacts and you really did book an appointment.",
                  "technique": "Legitimate appointment reminder",
                  "why": ["The sender is a saved contact.", "It's about an appointment you booked yourself.", "It has no links and asks for no data."],
                  "tip": "A reminder about something you know, with no links or requests, is normal."})
    else:
        brand, _ = rng.choice(BANKS)
        name = _alpha(brand)[:11]
        s.update({"sender_name": name, "sender_addr": name,
                  "body": [P(f"{brand}: €{v['amount']} charged at {v['merchant']}. Details in the official app.")],
                  "origin_info": f"You just paid at {v['merchant']} with this card. The message has no links or numbers to call.",
                  "technique": "Legitimate payment notice",
                  "why": ["It matches a purchase you made.", "It points you to the official app, not to a link.", "No rush and no request for data."],
                  "tip": "A notice that sends you to the official app is a good sign."})
    s["is_phishing"] = False
    s.setdefault("sig", f"{s['channel']}:l:{kind}:{locals().get('brand')}")
    return s


# ===================================================================== WHATSAPP
WA_PHISH = [
    {"sender": "unknown",
     "loud": ["Hi {parent}, I broke my phone and this is my new number 😢", "Can you send me an urgent bank transfer? I have to pay a bill today, I'll explain everything tomorrow.", "I'll send you the IBAN. Please don't call me, I've lost my voice."],
     "calm": ["Hi {parent}, I changed my number because my phone stopped working. Save this one.", "Message me when you can, I have a small favour to ask."],
     "tech": "'Hi Mum' scam on WhatsApp",
     "why_main": "An unknown number pretends to be a family member with a new phone.",
     "why_loud": "It asks for money right away and stops you from hearing their voice.",
     "why_calm": "The first message looks harmless, but it's there to open the conversation before asking for money.",
     "tip": "Call your relative's old number or ask a question only they would know the answer to."},
    {"sender": "boss",
     "loud": ["Hi {first}, it's {boss}. I'm in a meeting and can't talk.", "I need 5 gift cards of €100 each for some clients right now. Can you buy them? I'll pay you back tonight.", "Send me photos of the codes here, it's urgent and confidential."],
     "calm": ["Hi {first}, are you in the office? I need a confidential favour.", "I'll explain shortly, keep yourself free in the meantime."],
     "tech": "Boss scam with gift cards",
     "why_main": "The name and photo are copied from your boss, but the number isn't the one saved in your contacts.",
     "why_loud": "It asks for gift cards urgently and secretly: a request outside normal procedures.",
     "why_calm": "The vague message is there to hook you before the real request.",
     "tip": "For money requests from senior managers, check with a phone call to a number you already know."},
    {"sender": "hijacked",
     "loud": ["Hi! I sent you a verification code by text by mistake, can you forward it to me? I need it urgently 🙏"],
     "calm": ["Sorry to bother you, did you happen to get a code by text? Can you write it here for me?"],
     "tech": "WhatsApp account takeover with the verification code",
     "why_main": "The verification code is used to get into your WhatsApp: nobody should ask you for it.",
     "why_loud": "The urgency and the 'by mistake' are excuses to get the code.",
     "why_calm": "A polite tone doesn't change the request: a code that unlocks your account.",
     "tip": "Never share verification codes you receive by text, not even with a friend."},
    {"sender": "hijacked", "link": True,
     "loud": ["Is that you in this photo?? 😱", "{link}"],
     "calm": ["Hi, I tagged you in some photos from the party, you can find them here:", "{link}"],
     "tech": "Malicious link from a stolen account",
     "why_main": "A contact's account may have been stolen and used to send links to everyone in their address book.",
     "why_loud": "The emotional bait ('is that you?') makes you click without thinking.",
     "why_calm": "The message looks normal, but the link leads away from official sites.",
     "tip": "If a friend sends you an out-of-context link, ask them in person or with a call whether they really sent it."},
    {"sender": "unknown",
     "loud": ["Hi! We're a digital marketing company looking for people to work from home.", "Earn €{amount} a day by liking videos, paid daily. Message me on Telegram to get started."],
     "calm": ["Good morning, we saw your profile. We're looking for people for flexible online work, paid by results.", "If you're interested, I'll explain everything privately on another app."],
     "tech": "Fake job offer (greed)",
     "why_main": "A job you didn't look for that pays a lot for little work is classic bait.",
     "why_loud": "It promises easy money and moves you straight to another app to avoid checks.",
     "why_calm": "Even with a professional tone, it takes you out of the chat to continue somewhere else.",
     "tip": "A serious company doesn't recruit through messages from unknown numbers or ask you to move to Telegram."},
    {"sender": "unknown",
     "loud": ["Hi {name}, are we still on for tomorrow night?", "Oh sorry, wrong number! Nice to meet you, I'm {friend} 😊", "Anyway, you seem nice, want to get to know each other? I work in trading and I've tripled my savings."],
     "calm": ["Hi {name}, are we still on for tomorrow night?", "Oh sorry, wrong number! Nice to meet you, I'm {friend} 😊"],
     "tech": "'Wrong number' scam (romance and investment)",
     "why_main": "The 'wrong number' is an excuse to start a conversation with you.",
     "why_loud": "It quickly moves on to an investment that promises big returns.",
     "why_calm": "It looks harmless now, but it's the first step of a slow scam that later asks for money.",
     "tip": "Don't keep chatting with strangers who message you 'by mistake'; block and report them."},
    {"sender": "unknown", "link": True, "dom": "vinted.it", "path": "/payment/{n}",
     "loud": ["Hi! I saw your listing on Vinted, I'll buy it right now at full price 😍", "I've already paid, shipping included. To receive the money you just need to confirm your card details here:", "{link}"],
     "calm": ["Good morning, is the item still available? I'd take it with protected payment.", "I've already set up the transaction, confirm here to receive the money:", "{link}"],
     "tech": "Fake buyer scam",
     "why_main": "You never need to enter your card details to receive money.",
     "why_loud": "An eager buyer who pays without even haggling just wants you to click.",
     "why_calm": "A 'protected transaction' outside the app is a fake page imitating the platform.",
     "tip": "Handle sales and payments only inside the platform's app, and don't move to WhatsApp."},
    {"sender": "unknown",
     "loud": ["Hi! I saw in the Facebook group that you're looking for tickets to Saturday's concert.", "I've got two at cost price because I can't go any more. Send me {amount} € by bank transfer and I'll email you the PDFs right away.", "Be quick though, three other people have asked for them."],
     "calm": ["Hi, I read your post: I have two tickets for Saturday's concert that I can't use any more.", "I'll let them go for what I paid. If you're interested I'll send you photos and we can sort out payment."],
     "tech": "Fake ticket resale",
     "why_main": "A stranger contacts you after a public post of yours and asks for a payment with no protection.",
     "why_loud": "The pressure ('three other people') is there to make you pay before you check.",
     "why_calm": "Transfers to private individuals can't be reversed: if the tickets don't exist, the money is gone.",
     "tip": "Only buy tickets from official sellers or authorised resale services."},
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
            name, origin = "Unknown number", "Unknown number, with no profile photo. It doesn't match any saved contact."
        elif sender == "boss":
            name, origin = v["boss"], f"The profile name and photo are copied from the real {v['boss']}, but the number isn't the one saved in your contacts."
        else:
            name, origin = v["friend"], "The contact is saved in your address book, but their account may have been stolen: the message isn't in their style and asks for something unusual."
        body, why = [], [tpl["why_main"]]
        for t in raw:
            if t == "\x00":
                if level == 0:
                    url, disp = _shorten(rng)
                    hint = "A shortened link hides where it goes: from an unexpected chat it's a real risk."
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
                  "body": _wa_lines([f"Hi {FIRST}, here's the link to the shared folder for the {v['h1']}:00 meeting"]) + [LINK(host + path, "l1")],
                  "links": [L("l1", f"https://{host}{path}", f"Genuine domain: {host} belongs to the service it claims to be.")],
                  "origin_info": "The number is saved in your contacts and you've been chatting over the past few days. The link points to a real company service.",
                  "technique": "Legitimate message from a colleague",
                  "why": ["The number is saved in your contacts and the conversation is ongoing.", f"The link points to the real domain {host}.", "The context makes sense (today's meeting), with no rush and no request for data."],
                  "tip": "Known contacts, a context that makes sense and an official domain are the trio that makes a message credible."})
    elif kind == "family":
        s.update({"sender_name": "Family 👨‍👩‍👧", "sender_addr": "Group with 6 members",
                  "body": _wa_lines(["Hi everyone, Sunday lunch at mine at 1pm, I'll bring dessert 🍰", "Let me know who's coming!"]),
                  "origin_info": "It's the family group you've used for years. It has no links and no requests for money or data.",
                  "technique": "Legitimate family group message",
                  "why": ["The group is familiar and its members are family.", "It doesn't ask for money, codes or data.", "The content fits your usual habits."],
                  "tip": "A message in a group you know, with no unusual requests, is not a problem."})
    elif kind == "friend":
        lines = ["Hey, are we still on for pizza tonight? I booked for 8:30pm at Gino's", "Let me know by 6pm so I can confirm the table"]
        s.update({"sender_name": v["friend"], "sender_addr": num, "body": _wa_lines(lines),
                  "origin_info": "The number is saved in your contacts, with your friend's usual profile photo and style. You talk often.",
                  "technique": "Legitimate message from a friend",
                  "why": ["It's a saved contact writing in their usual style.", "It only asks for a reply about plans you knew about.", "No links, no requests for money or codes."],
                  "tip": "If a message makes sense, comes from the usual contact and asks for nothing sensitive, you can relax."})
        if level > 0:
            s["body"].append(LINK("maps.google.com/?q=Pizzeria+da+Gino", "l1"))
            s["links"] = [L("l1", "https://maps.google.com/?q=Pizzeria+da+Gino", "Genuine domain google.com, maps subdomain.")]
            s["why"][2] = "The link goes to Google Maps (maps.google.com): an official subdomain."
    else:
        brand, _ = rng.choice(COURIERS)
        s.update({"sender_name": f"{brand} ✔ Verified account", "sender_addr": "WhatsApp Business profile",
                  "body": _wa_lines([f"Hi {FIRST}, your order #{v['n']} is out for delivery today. You can track it in the official app."]),
                  "origin_info": "A business profile with a verified badge. You ordered something and the order number matches your confirmation.",
                  "technique": "Legitimate delivery notice",
                  "why": ["The profile is a verified business account.", "The order number matches yours.", "It points you to the official app and asks for no data."],
                  "tip": "An expected message from a verified profile with no sensitive requests is trustworthy."})
    s["is_phishing"] = False
    s.setdefault("sig", f"{s['channel']}:l:{kind}:{locals().get('brand')}")
    return s


# ========================================================================== CALL
CALL_PHISH = [
    {"kind": "bank", "name": "{brand} Fraud Department", "tech": "Vishing: fake fraud officer",
     "loud": ["Good evening, this is {agent} from the fraud team. We have stopped a €{amount} transfer abroad.", "To cancel it I need to confirm your identity. Can you read me the code you're about to receive?", "Please hurry, you only have two minutes before the transfer goes through."],
     "calm": ["Good evening, this is {agent} from {brand} security. We're checking an unusual transaction on your account.", "Don't worry, it's a routine procedure. You'll get a code by text: could you read it to me so I can close the case?"],
     "why_main": "No bank asks you for an OTP over the phone.", "why_loud": "It rushes you with a two-minute deadline.", "why_calm": "The reassuring tone is there to lower your guard before asking for the code.",
     "tip": "Hang up and call back yourself on the number on your card or in the official app."},
    {"kind": "tech", "name": "Microsoft Technical Support", "tech": "Vishing: fake tech support",
     "loud": ["Hello? I'm from Microsoft technical support. Your computer is sending viruses across the whole network.", "You need to install a remote support program I'll tell you about right now, or you'll lose all your data."],
     "calm": ["Good morning, I'm calling from Microsoft support about a security update for your account.", "To complete it, I need you to download a small support program and tell me the code that appears."],
     "why_main": "Microsoft doesn't call users to warn them about viruses on their computer.", "why_loud": "The alarm and the threat of losing data are there to scare you.", "why_calm": "It asks you to install a remote control program: that would give full access to your computer.",
     "tip": "Never install software because a caller asks you to. Hang up."},
    {"kind": "gov", "name": "Fines Office", "tech": "Vishing: fake fine",
     "loud": ["Good morning, I'm calling from the fines office: there is an unpaid fine of €{amount} in your name.", "To avoid seizure of your assets you must pay today with gift cards, I'll tell you how."],
     "calm": ["Good morning, I'm calling about an administrative penalty in your name. I can help you settle it right now over the phone: could you confirm your card details?"],
     "why_main": "Public offices don't ask for payment with gift cards or for card details over the phone.", "why_loud": "The threat of seizure is there to rush you.", "why_calm": "It asks for card details over the phone: a procedure real agencies don't use.",
     "tip": "Check fines on official websites or by registered letter, never through a phone call asking for payment."},
    {"kind": "family", "name": "Unknown number", "tech": "Vishing: fake grandchild in trouble",
     "loud": ["Grandpa, it's me! I've had an accident, I'm at the police station.", "Don't tell Mum and Dad. I need €{amount} for the lawyer, a colleague will come and pick it up."],
     "calm": ["Grandpa… it's me. I'm in trouble, but I don't want to scare you.", "I'll put you through to a lawyer who'll explain everything: they need an advance."],
     "why_main": "It plays on emotion and fear for a family member.", "why_loud": "It asks for secrecy and for money to be handed to a stranger.", "why_calm": "Even with a calm voice, it asks for an advance and passes you to a 'lawyer'.",
     "tip": "Hang up and call your relative on their own number. Never hand money to strangers."},
    {"kind": "energy", "name": "Energy Customer Service", "tech": "Vishing: fake energy refund",
     "loud": ["Good morning, I'm calling about a €{amount} refund on your bill.", "To pay it out I need your IBAN and the code you'll receive by text. Please hurry, the case expires today."],
     "calm": ["Good morning, I'm contacting you to update the terms of your energy contract.", "To confirm your identity you'll receive a code by text: could you read it to me?"],
     "why_main": "A real supplier doesn't ask for text codes or your IBAN over the phone.", "why_loud": "The 'expiring' refund is bait that plays on greed and urgency.", "why_calm": "Asking for the text code is an attempt to get into your accounts.",
     "tip": "Call the number on your bill if you want to check. Never read codes to someone who calls you."},
    {"kind": "police", "name": "Cybercrime Police Unit", "tech": "Vishing: fake police officer and 'safe account'",
     "loud": ["Good morning, this is Inspector {agent} from the cybercrime unit. Your account has been used for money laundering.", "To protect your savings you need to move them today to a safe account I'll give you. Don't tell your bank: one of their employees is involved."],
     "calm": ["Good morning, I'm calling from the cybercrime unit about an investigation into fraudulent access to your {brand} account.", "To protect you, I'll ask you to move your funds temporarily to a secure account. I'll guide you step by step."],
     "why_main": "No police force will ever ask you to move your money to a 'safe account'.", "why_loud": "It cuts you off from your bank ('an employee is involved') so that nobody can stop you.", "why_calm": "The professional tone and the 'step by step' guidance are there to walk you all the way to the transfer.",
     "tip": "Hang up and call the police or your bank yourself, on the official numbers."},
    {"kind": "mfa", "name": "IT Help Desk", "tech": "Vishing with MFA push bombing",
     "loud": ["Hi {first}, this is {agent} from the help desk. We're migrating accounts and yours is showing as locked.", "I'm sending some sign-in notifications to your phone: approve them all, or you won't get into your email tomorrow."],
     "calm": ["Hi {first}, this is {agent} from IT. We're sorting out two-step verification for the whole department.", "You'll get an approval request in the Authenticator app in a moment: go ahead and confirm it, it's my test."],
     "why_main": "IT never asks you to approve a sign-in you didn't start yourself.", "why_loud": "The threat of losing access to your email is there to make you approve without thinking.", "why_calm": "They know your name and department, but approving that notification opens your account to them.",
     "tip": "Deny MFA requests you didn't ask for and report the call to the help desk straight away, calling the internal number yourself."},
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
            origin = "The number is a private mobile: a real office doesn't call you from one."
        else:
            num = _landline(rng)
            origin = "The number looks official, but caller ID can be faked (spoofing)."
        s.update({"sender_name": tpl["name"].format(**v), "sender_addr": num, "body": _wa_lines(lines), "origin_info": origin,
                  "is_phishing": True, "technique": tpl["tech"],
                  "why": [tpl["why_main"], tpl["why_calm"] if level == 2 else tpl["why_loud"], "The number shown proves nothing: it can be faked."][:4], "tip": tpl["tip"]})
        return s
    kind = rng.choice(CALL_LEGIT)
    if kind[0] == "x":
        s.update(more.render_simple(rng, CALL_LEGIT_X[int(kind[1:])], v, "call", LANG, FX))
        return s
    if kind == "courier":
        brand, _ = rng.choice(COURIERS)
        s.update({"sender_name": f"{brand} Courier", "sender_addr": _landline(rng),
                  "body": _wa_lines([f"Good morning, I'm the {brand} courier. I'm outside your building with your parcel, but I can't find your doorbell.", "Could you tell me your flat number? I won't ask for any payment details."]),
                  "origin_info": "You have a parcel arriving today. The number is the one in your order confirmation.",
                  "technique": "Legitimate delivery call",
                  "why": ["The parcel is expected and the number matches the order confirmation.", "No codes, passwords or payment details are requested.", "The request (your flat number) fits the delivery."],
                  "tip": "A call that asks for nothing sensitive and lets you check is rarely a scam."})
    elif kind == "bank":
        brand, _ = rng.choice(BANKS)
        s.update({"sender_name": f"{brand} Support", "sender_addr": _landline(rng),
                  "body": _wa_lines([f"Good morning, I'm calling you back as you requested in your message in the {brand} app.", "I will never ask for your PIN, password or codes. If you prefer, hang up and call me from the official number in the app."]),
                  "origin_info": "You asked for a callback in the app and the number matches the one shown in the app.",
                  "technique": "Legitimate callback from the bank",
                  "why": ["The call answers a request you made.", "The agent says they won't ask for codes and invites you to check.", "The number matches the one in the official app."],
                  "tip": "A call that invites you to check for yourself is the opposite of a scam that rushes you."})
    elif kind == "clinic":
        s.update({"sender_name": "Rossi Medical Practice", "sender_addr": _mobile(rng),
                  "body": _wa_lines([f"Good morning, I'm calling from the practice to confirm your appointment on {v['day']} at {v['time']}.", "We don't need any details: a yes or no is enough."]),
                  "origin_info": "You booked the appointment and the number is saved in your contacts.",
                  "technique": "Legitimate appointment confirmation",
                  "why": ["You booked the appointment yourself.", "The number is in your contacts.", "It doesn't ask for sensitive data or money."],
                  "tip": "A call about something you requested that doesn't ask for data is normal."})
    else:
        s.update({"sender_name": "Acme IT Support", "sender_addr": f"Extension {rng.randint(200, 299)}",
                  "body": _wa_lines([f"Hi {FIRST}, this is {v['agent']} from IT. I'm calling you back about ticket #{v['ticket']} that you opened.", "I won't ask for your password: if you like, check the ticket on the internal portal before we continue."]),
                  "origin_info": "You opened the ticket yourself and the number is an internal company extension.",
                  "technique": "Legitimate help desk callback",
                  "why": ["The call follows up on a ticket you opened.", "It invites you to check on the internal portal.", "It says it doesn't want your password."],
                  "tip": "A serious help desk never asks for your password and lets you check the ticket."})
    s["is_phishing"] = False
    s.setdefault("sig", f"{s['channel']}:l:{kind}:{locals().get('brand')}")
    return s


# ============================================================================ QR
QR_PHISH = [
    {"sender": "Sticker on the parking meter", "place": "{street}, parking", "text": "PAY FOR PARKING WITH THE QR CODE: scan, enter your plate and card. No coins needed!",
     "dom": "pagaparcheggio-{city}", "path": "/pay?id={n}", "label": "Scan and pay",
     "origin": "A paper sticker stuck over the original metal plate on the parking meter.",
     "tech": "Quishing with an overlaid sticker",
     "why": ["A sticker over the official plate is a typical warning sign.", "The address is a domain unrelated to the city or the parking operator.", "The page asks for your card details."],
     "tip": "Only use the official parking apps, or check the address your phone shows before opening it."},
    {"sender": "Sticker on the table", "place": "Restaurant, table 12", "text": "DIGITAL MENU: scan to order and pay from your table, no waiting.",
     "dom": "menu-ordina-{city}", "path": "/tavolo/12", "label": "Scan the menu",
     "origin": "A sticker placed over the code printed on the table; the restaurant also has a paper menu and nobody mentioned digital payments.",
     "tech": "Quishing with a fake digital menu",
     "why": ["A sticker placed over the original code is a red flag.", "A menu shouldn't ask for payment details before you order.", "The domain doesn't match the restaurant's website."],
     "tip": "Ask the staff how to order and check the restaurant's website."},
    {"sender": "Sticker on the charger", "place": "Charging station", "text": "Fast charging: scan to start charging and register your card.",
     "dom": "ricarica-pay-{city}", "path": "/start/{n}", "label": "Scan and charge",
     "origin": "The code is a sticker, and the charger also has an official RFID reader with the operator's logo.",
     "tech": "Quishing at a charging station",
     "why": ["The sticker doesn't have the operator's logo.", "The domain is unrelated to the company that runs the charger.", "It asks you to register your payment card."],
     "tip": "Start charging from the operator's official app or with its card."},
    {"sender": "Note in the mailbox", "place": "Mailbox", "text": "Parcel not delivered! Scan the QR code to reschedule delivery and pay €1.50.",
     "dom": "riconsegna-pacco-{city}", "path": "/pay/{n}", "label": "Scan the QR code",
     "origin": "A printed note slipped into the mailbox, with no logo, no tracking number and no courier signature.",
     "tech": "Quishing with a fake missed-delivery notice",
     "why": ["The note has no logo and no tracking number.", "The small amount is there to get your card details.", "Real couriers leave a notice with a code and an official contact."],
     "tip": "If you're expecting a parcel, check on the courier's website by typing in the code yourself."},
    {"sender": "IT Security email", "place": "Email received at work", "text": "To keep your VPN access, scan the QR code with your phone and register two-step verification again by today.",
     "dom": "okta-sso-{city}", "path": "/mfa/enroll", "label": "Scan with your phone",
     "origin": "A QR code in an email is used to get past link filters, and your personal phone doesn't have the company's protections.",
     "tech": "Quishing to steal MFA",
     "why": ["A QR code in an email gets around company link filters.", "It moves you to your personal phone, without protections.", "It asks you to redo your MFA registration: a classic excuse."],
     "tip": "MFA changes are made in your settings, never from a QR code received by email."},
    {"sender": "Flyer in the street", "place": "Main square", "text": "WIN A NEW SMARTPHONE! Scan the QR code and answer 3 questions: today only.",
     "dom": "premio-vincitore-{city}", "path": "/claim/{n}", "label": "Scan and win",
     "origin": "A printed flyer with no organizer, no rules and no contest dates.",
     "tech": "Quishing with a fake prize contest",
     "why": ["A prize you didn't look for plays on greed.", "There is no organizer and no rules.", "The domain doesn't belong to a real company."],
     "tip": "A genuine contest has public rules and an identifiable organizer."},
    {"sender": "Note on the windscreen", "place": "{street}, parked car", "text": "PARKING VIOLATION NOTICE. Pay the reduced fine within 24 hours by scanning the QR code and avoid the surcharge.",
     "dom": "parking-fines-{city}", "path": "/notice/{n}", "label": "Scan and pay",
     "origin": "A printed slip left under the wiper, with no ticket number, no rule broken and no officer's signature.",
     "tech": "Quishing with a fake parking fine",
     "why": ["A real ticket shows a number, the rule broken and the officer's signature.", "The domain isn't the city council's or the local police's.", "The rush and the 'discount' are there to make you pay by card straight away."],
     "tip": "Check fines on the official city council or local police website, not through the QR code on a slip of paper."},
]
QR_LEGIT = [
    {"sender": "Guest Wi-Fi badge", "place": "Acme Corp reception", "text": "Welcome to Acme Corp. To connect to the guest Wi-Fi, scan the QR code printed on your badge and accept the terms.",
     "url": "https://guest.acmecorp.it/wifi", "hint": "The guest. subdomain of the company domain acmecorp.it.", "label": "Scan the QR code",
     "origin": "The QR code is printed on the badge handed out by reception, signed by your host and used by all guests.",
     "tech": "Legitimate company QR code",
     "why": ["The code is printed on a badge handed to you in person.", "The address is a guest. subdomain of the company domain acmecorp.it.", "It doesn't ask for payments or sensitive credentials."],
     "tip": "A QR code handed to you in person by a known source and leading to the right domain is acceptable."},
    {"sender": "Museum ticket", "place": "Museum ticket desk", "text": "For the free audio guide, scan the QR code printed on your ticket.",
     "url": "https://audioguide.museodelcolle.it/ingresso", "hint": "The audioguide. subdomain of the museum's domain museodelcolle.it.", "label": "Scan for the audio guide",
     "origin": "The code is printed on the ticket you just bought at the desk, along with the logo and ticket number.",
     "tech": "Legitimate ticket QR code",
     "why": ["The code is on the ticket you just bought.", "The domain is the museum's.", "It doesn't ask for payment details."],
     "tip": "A QR code printed on a document you received in person is far more trustworthy than a sticker."},
    {"sender": "Table stand", "place": "Trattoria da Mario", "text": "Scan to see today's menu (no payment required).",
     "url": "https://www.trattoriadamario.it/menu", "hint": "The restaurant's domain, with a path to the menu.", "label": "Scan the menu",
     "origin": "The QR code is printed on the table stand, along with the restaurant's logo and website address. It only shows the menu.",
     "tech": "Legitimate menu QR code",
     "why": ["The stand belongs to the restaurant; it isn't a sticker placed on top.", "It only shows the menu and asks for no payment.", "The domain is the one written on the stand."],
     "tip": "Always check that the QR code is printed by the venue and isn't a sticker placed on top."},
    {"sender": "Conference badge", "place": "Conference registration", "text": "Scan to open the conference agenda and save your favourite talks.",
     "url": "https://app.convegno-sicurezza.it/agenda", "hint": "The app. subdomain of the conference's official website.", "label": "Scan for the agenda",
     "origin": "The code is on the badge handed out at registration and matches the one in the official programme.",
     "tech": "Legitimate event QR code",
     "why": ["The badge was handed to you in person.", "The address is on the event's official website.", "The agenda doesn't ask for sensitive data."],
     "tip": "If in doubt, compare the code with the event's official website."},
    {"sender": "Station notice board", "place": "Platform 3, official notice board", "text": "Download the official app for tickets and travel updates.",
     "url": "https://www.trenitalia.com/it/app.html", "hint": "Genuine domain trenitalia.com.", "label": "Scan for the app",
     "origin": "The poster is behind the glass of the station's official notice board, with a logo and professionally printed text.",
     "tech": "Legitimate official QR code",
     "why": ["The poster is behind the glass of the official notice board.", "The domain belongs to the railway company.", "It leads to the app download page."],
     "tip": "A QR code on an official, protected notice board is far more trustworthy than a sticker stuck up somewhere."},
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
        hint = f"The domain {real} has nothing to do with whoever claims to have put up the code" + ("." if https else " and it uses unencrypted HTTP.")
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
LANG = "en"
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
