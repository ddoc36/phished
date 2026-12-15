"""Laboratorio link: trova il dominio vero e decidi se è sicuro.

parts: pezzi dell'indirizzo mostrati come segmenti cliccabili.
domain: indice del segmento che contiene il dominio reale (registrable domain).
"""


def _l(id, context, parts, domain, safe, why):
    return {"id": id, "context": context, "parts": parts, "domain": domain, "safe": safe, "why": why}


LINKS = [
    _l("k1", "Email 'GitHub': controlla le chiavi SSH.",
       ["https://", "github.com", "/settings/keys"], 1, True,
       "Il dominio è github.com e il percorso è una pagina delle impostazioni. Nessun trucco."),
    _l("k2", "SMS 'PayPal': conferma l'identità.",
       ["http://", "paypa1-account-update.com", "/login-verify"], 1, False,
       "Il dominio è paypa1-account-update.com: c'è il numero 1 al posto della l, e il protocollo è HTTP non cifrato."),
    _l("k3", "Email 'Microsoft': accedi per rimuovere il blocco.",
       ["https://", "login.", "microsoft.com.", "verifica-accesso.net", "/session"], 3, False,
       "Il dominio vero è verifica-accesso.net. 'login.microsoft.com.' è solo un sottodominio scelto dall'attaccante."),
    _l("k4", "Notifica 'Slack': nuovo accesso al tuo workspace.",
       ["https://", "acmecorp.", "slack.com", "/account/settings"], 2, True,
       "Il dominio è slack.com. 'acmecorp' è il sottodominio del tuo workspace."),
    _l("k5", "Email 'Okta': migra il tuo token MFA.",
       ["https://", "okta-sso-acmecorp.com", "/mfa", "?redirect=https://acmecorp.okta.com"], 1, False,
       "Il dominio è okta-sso-acmecorp.com. L'indirizzo vero di Okta compare solo dopo il '?' per ingannarti."),
    _l("k6", "Email del corriere: seguire la spedizione.",
       ["https://", "www.", "dhl.com", "/it-it/home/tracking.html"], 2, True,
       "Il dominio è dhl.com. 'www' è un sottodominio ordinario."),
    _l("k7", "SMS: paga 2,99 € di spese doganali.",
       ["http://", "dhl-parcel-customs-fee.net", "/card-billing"], 1, False,
       "Dominio estraneo a DHL, suffisso .net, protocollo HTTP e richiesta di dati della carta."),
    _l("k8", "Email 'Google': documento condiviso.",
       ["https://", "docs.", "google.com", "/document/d/1AbC.../edit"], 2, True,
       "Il dominio è google.com. 'docs' è il sottodominio ufficiale per Google Documenti."),
    _l("k9", "Email 'Agenzia delle Entrate': rimborso fiscale.",
       ["https://", "agenziaentrate.gov.it.", "rimborso-fiscale.top", "/richiesta"], 2, False,
       "Il dominio è rimborso-fiscale.top. Il nome dell'ente è solo un sottodominio inserito per ingannare."),
    _l("k10", "Newsletter 'Amazon': ordine spedito.",
       ["https://", "www.", "amazon.it", "/gp/your-account/order-details"], 2, True,
       "Il dominio è amazon.it. Il percorso porta ai dettagli dell'ordine."),
    _l("k11", "Messaggio: 'Intesa Sanpaolo' ha bloccato la tua carta.",
       ["https://", "intesa-sanpao1o-sicurezza.com", "/blocco-carta"], 1, False,
       "Il nome è scritto con un '1' al posto di una 'l' e ha parole come 'sicurezza': è un dominio di terzi."),
    _l("k12", "Email 'Spotify': ricevuta del pagamento.",
       ["https://", "accounts.", "spotify.com", "/account/receipts"], 2, True,
       "Il dominio è spotify.com. 'accounts' è un sottodominio dell'azienda."),
    _l("k13", "Chat: 'Guarda questa foto di te!'",
       ["https://", "bit.ly", "/3xYz9Qa"], 1, False,
       "Un link accorciato nasconde la destinazione: da una chat inattesa è un rischio concreto."),
    _l("k14", "Email 'Poste Italiane': conferma la ricarica.",
       ["https://", "www.", "poste.it", "/area-riservata"], 2, True,
       "Il dominio è poste.it, sito ufficiale. Il percorso porta all'area riservata."),
]


def link_public(item):
    return {"id": item["id"], "context": item["context"], "parts": item["parts"]}


def get_link(link_id, links=None):
    return next((l for l in (links or LINKS) if l["id"] == link_id), None)
