"""Email di lavoro più complesse (truffa al fornitore, CEO fraud, finto portale paghe,
allegati pericolosi, thread rubati) e le loro controparti legittime.

La logica è una sola per entrambe le lingue: i testi arrivano da workplace_email_texts_it.py (italiano)
o workplace_email_texts_en.py (inglese), che hanno le stesse chiavi e le stesse liste nello stesso
ordine. Così un seed produce lo stesso caso in italiano e in inglese.
"""
from .scenario_building_blocks import CTA, FIRST, LINK, L, P

COMPANY = "acmecorp.it"
# fornitori inventati: (ragione sociale, dominio, referente)
SUPPLIERS = [("Tecnoforniture Srl", "tecnoforniture.it", "Roberta Galli"), ("Logistica Adriatica Spa", "logisticadriatica.it", "Enrico Sala"),
             ("Studio Lumen", "studiolumen.it", "Irene Pace"), ("CartaPiù Ufficio", "cartapiu.it", "Gianni Russo"),
             ("Nordest Impianti", "nordestimpianti.it", "Laura Testa"), ("Verdi Catering", "verdicatering.it", "Stefano Verdi")]
FREEMAIL = ["gmail.com", "outlook.com", "libero.it", "proton.me"]
TLDS = [".com", ".net", ".eu", ".co"]
TIMES = ["07:52", "08:05", "09:12", "10:47", "12:30", "14:18", "16:02", "17:44", "19:03", "21:10"]


def _login(full):
    first, last = full.split()[0], full.split()[-1]
    return f"{first}.{last}".lower()


def _double(base, rng):
    """Raddoppia una lettera: tecnoforniture -> tecnofornniture (difficile da notare)."""
    i = rng.randint(2, len(base) - 2)
    return base[:i] + base[i] + base[i:]


def _fake_domain(rng, domain, level):
    """Dominio dell'attaccante che imita un fornitore o l'azienda. Restituisce (dominio, tipo)."""
    base, _, suffix = domain.partition(".")
    if level == 0:
        return rng.choice(FREEMAIL), "free"
    if level == 1:
        return f"{base}{rng.choice(['-srl', '-group', '-amministrazione'])}{rng.choice(TLDS)}", "combo"
    return f"{_double(base, rng)}.{suffix}", "double"


def _money(T, n):
    return T.money(n)


def build(rng, sid, level, difficulty, phishing, T, v):
    s = {"id": sid, "channel": "email", "difficulty": difficulty, "time": rng.choice(TIMES), "ip": ".".join(str(rng.randint(11, 223)) for _ in range(4))}
    v = dict(v)
    v.update({"first": FIRST, "inv": f"{rng.randint(100, 999)}/{rng.choice(['26', '2026'])}", "po": f"PO-{rng.randint(4000, 9999)}",
              "big": _money(T, rng.randint(3, 48) * 1000 + rng.choice([0, 250, 480, 750])), "q": rng.choice(["Q1", "Q2", "Q3", "Q4"]),
              "month": rng.choice(T.MONTHS), "kb": rng.randint(38, 420),
              "iban": f"{rng.choice(['IT', 'LT', 'IE'])}{rng.randint(10, 99)} {rng.choice('ABCDEFGHKLMNPRSTUVZ')}{rng.randint(1000, 9999)} {rng.randint(1000, 9999)} {rng.randint(1000, 9999)} {rng.randint(1000, 9999)} {rng.randint(100, 999)}"})
    v["inv_f"] = v["inv"].replace("/", "-")
    sup, sup_dom, contact = rng.choice(SUPPLIERS)
    v.update({"sup": sup, "contact": contact, "contact_first": contact.split()[0], "sup_dom": sup_dom})
    if phishing:
        tpl = rng.choice(T.PHISH)
        key = tpl["key"]
        if key in ("iban", "invoice"):
            fake, kind = _fake_domain(rng, sup_dom, level)
            local = _login(contact) if kind != "free" else f"{sup_dom.split('.')[0]}.{rng.choice(['amministrazione', 'fatture'])}"
            name, addr = f"{contact} - {sup}", f"{local}@{fake}"
            dom_why = T.DOM_WHY[kind].format(fake=fake, real=sup_dom)
        elif key == "ceo":
            boss = v["boss"]
            fake, kind = _fake_domain(rng, COMPANY, level)
            if level == 2:
                fake = rng.choice(["acrnecorp.it", "acmecorp.lt", "acmecrop.it"])
            local = _login(boss) if kind != "free" else f"{_login(boss)}.{rng.choice(['ceo', 'direzione', 'private'])}"
            name, addr = boss, f"{local}@{fake}"
            dom_why = T.DOM_WHY[kind].format(fake=fake, real=COMPANY)
        elif key == "payroll":
            name, kind = T.HR_NAME, "portal"
            hr_dom = [f"acmecorp-hr{rng.choice(TLDS)}", f"acmecorp-payroll-portal{rng.choice(TLDS)}", f"acme-paghe{rng.choice(TLDS)}"][level]
            addr = f"{T.HR_LOCAL}@{hr_dom}"
            dom_why = T.DOM_WHY["hr"].format(fake=hr_dom, real=COMPANY)
        else:  # thread: account del collega violato
            col = v["colleague"]
            name = col
            if level == 2:
                addr, kind = f"{_login(col)}@{COMPANY}", "real"
                dom_why = T.COMPROMISED.format(addr=addr)
            else:
                fake, kind = _fake_domain(rng, COMPANY, level)
                addr = f"{_login(col)}@{fake}"
                dom_why = T.DOM_WHY[kind].format(fake=fake, real=COMPANY)
        s["sig"] = f"email:wp:{key}:{'calm' if level == 2 else 'loud'}:{name if key != 'payroll' else '-'}"
        v["sender"] = name.split(" - ")[0]
        paras = [t.format(**v) for t in tpl["p"]]
        body = [P(tpl["greet"].format(**v))] + [P(x) for x in paras[:2]]
        if tpl.get("kv"):
            body.append({"type": "kv", "rows": [[k, t.format(**v)] for k, t in tpl["kv"]]})
        body += [P(x) for x in paras[2:]]
        links, why = [], [dom_why]
        if tpl.get("cta"):
            if key == "payroll":
                host = [f"http://{hr_dom}", f"https://{hr_dom}", f"https://hr.{COMPANY}.{hr_dom}"][level]
            else:
                tld = rng.choice(TLDS)
                host = [f"http://acmecorp-sharepoint{tld}", f"https://acmecorp-sharepoint{tld}", f"https://acmecorp.sharepoint.com.docs-view{tld}"][level]
            url = host + tpl["path"].format(**v)
            real = url.split("/")[2]
            real = ".".join(real.split(".")[-2:])
            body.append(CTA(tpl["cta"].format(**v), "l1"))
            hint = T.LINK_WHY[key].format(real=real)
            if level == 0:
                hint += " " + T.HTTP
            links.append(L("l1", url, hint))
            why.append(hint)
        body.append({"type": "sig", "text": tpl["sig"].format(**v)})
        if tpl.get("quote"):
            body.append({"type": "small", "text": tpl["quote"].format(**v)})
        if tpl.get("att"):
            fname, ftype, fhint = tpl["att"][level]
            s["attachment"] = {"filename": fname.format(**v), "size": f"{v['kb']} KB", "type": ftype, "hint": fhint}
            why.insert(0, fhint)
        why += [t.format(**v) for t in tpl["why"]]
        if kind == "free":
            spf = ("PASS", "PASS", "NONE")
            why.append(T.FREE_PASS.format(dom=addr.split("@")[1]))
        elif kind == "real":
            spf = ("PASS", "PASS", "PASS")
        elif level == 2:
            spf = ("PASS", "PASS", "PASS")
        else:
            spf = (rng.choice(["PASS", "SOFTFAIL"]), rng.choice(["PASS", "NONE"]), "NONE")
        s.update({"sender_name": name, "sender_addr": addr, "subject": tpl["subject"].format(**v),
                  "spf": spf[0], "dkim": spf[1], "dmarc": spf[2], "return_path": f"bounce@{addr.split('@')[1]}",
                  "reply_to": addr if level else f"{addr.split('@')[0]}.{rng.randint(10, 99)}@{rng.choice(FREEMAIL)}",
                  "body": body, "links": links, "is_phishing": True, "technique": tpl["tech"], "why": why[:4], "tip": tpl["tip"]})
        return s

    tpl = rng.choice(T.LEGIT)
    key = tpl["key"]
    if key == "invoice_ok":
        name, addr = f"{contact} - {sup}", f"{_login(contact)}@{sup_dom}"
    elif key == "invite":
        name, addr = v["colleague"], f"{_login(v['colleague'])}@{COMPANY}"
    else:
        name, addr = tpl["sender"], f"{tpl['local']}@{COMPANY}"
    s["sig"] = f"email:wl:{key}:{name if key in ('invoice_ok', 'invite') else '-'}"
    v["sender"] = name.split(" - ")[0]
    paras = [t.format(**v) for t in tpl["p"]]
    body = [P(tpl["greet"].format(**v))] + [P(x) for x in paras[:2]]
    if tpl.get("kv"):
        body.append({"type": "kv", "rows": [[k, t.format(**v)] for k, t in tpl["kv"]]})
    body += [P(x) for x in paras[2:]]
    links = []
    if tpl.get("url"):
        url = tpl["url"].format(**v)
        body.append(LINK(tpl["label"], "l1"))
        links.append(L("l1", url, tpl["hint"].format(**v)))
    body.append({"type": "sig", "text": tpl["sig"].format(**v)})
    if tpl.get("att"):
        fname, ftype, fhint = tpl["att"]
        s["attachment"] = {"filename": fname.format(**v), "size": f"{v['kb']} KB", "type": ftype, "hint": fhint.format(**v)}
    s.update({"sender_name": name, "sender_addr": addr, "subject": tpl["subject"].format(**v),
              "spf": "PASS", "dkim": "PASS", "dmarc": "PASS", "return_path": f"bounce@{addr.split('@')[1]}", "reply_to": addr,
              "body": body, "links": links, "is_phishing": False, "technique": tpl["tech"],
              "why": [t.format(**v) for t in tpl["why"]], "tip": tpl["tip"]})
    return s
