"""The guided case used by the tutorial with Phishy (the only fixed scenario), in both languages."""
from .scenario_building_blocks import CTA, EMAIL, L, P, mail

_IP = dict(ip="185.220.101.99", spf="FAIL", dkim="NONE", dmarc="FAIL", rp="bounce@paypa1-account-update.com", phish=True)
_URL = "http://paypa1-account-update.com/login-verify"

TUTORIAL_IT = mail(
    "tutorial", "Rookie", "Assistenza PayPal", "security@paypa1-account-update.com",
    "URGENTE: il tuo account PayPal sarà sospeso oggi!", "09:15",
    [P("Gentile cliente,"),
     P("Abbiamo notato attività insolita sul tuo account PayPal: un accesso da un dispositivo sconosciuto e un tentativo di pagamento di 249,90 €. Per proteggerti abbiamo limitato alcune funzioni."),
     P("Clicca sul pulsante entro 60 minuti per confermare la tua identità, altrimenti i tuoi fondi saranno congelati e l'account sospeso in modo definitivo."),
     {"type": "kv", "rows": [["Account", EMAIL], ["Dispositivo", "Chrome su Windows 11"], ["Riferimento", "48213"]]},
     P("La verifica richiede meno di due minuti. Ti basta accedere con le tue credenziali e controllare i dati di sicurezza."),
     CTA("Conferma identità PayPal", "l1"),
     P("Se hai bisogno di assistenza, il servizio clienti è a tua disposizione dal lunedì al venerdì, dalle 8:00 alle 20:00."),
     P("Cordiali saluti,"),
     {"type": "sig", "text": "Il Team PayPal\nAssistenza PayPal"},
     {"type": "small", "text": "Questa è una comunicazione automatica: ti preghiamo di non rispondere a questo messaggio. © 2026 PayPal. Tutti i diritti riservati."}],
    links=[L("l1", _URL, "BINGO! 'paypa1' usa il numero 1 al posto della l, e il protocollo è HTTP non cifrato.")],
    tech="Typosquatting e falsa urgenza",
    why=["Il dominio 'paypa1-account-update.com' sostituisce la lettera 'l' con il numero '1'.",
         "Gli header mostrano SPF e DMARC falliti: la mail non arriva da PayPal.",
         "Il pulsante porta a una pagina HTTP fotocopia progettata per rubare il tuo login."],
    tip="Controlla l'ortografia esatta del dominio dopo la chiocciola e tocca i link per vedere dove portano prima di fidarti.",
    **_IP,
)

TUTORIAL_EN = mail(
    "tutorial", "Rookie", "PayPal Support", "security@paypa1-account-update.com",
    "URGENT: your PayPal account will be suspended today!", "09:15",
    [P("Dear customer,"),
     P("We noticed unusual activity on your PayPal account: a sign-in from an unknown device and an attempted payment of €249.90. To protect you, we have limited some features."),
     P("Click the button within 60 minutes to confirm your identity, otherwise your funds will be frozen and your account permanently suspended."),
     {"type": "kv", "rows": [["Account", EMAIL], ["Device", "Chrome on Windows 11"], ["Reference", "48213"]]},
     P("Verification takes less than two minutes. Just sign in with your credentials and review your security details."),
     CTA("Confirm PayPal identity", "l1"),
     P("If you need help, our customer service team is available Monday to Friday, 8:00 to 20:00."),
     P("Kind regards,"),
     {"type": "sig", "text": "The PayPal Team\nPayPal Support"},
     {"type": "small", "text": "This is an automated message: please do not reply to it. © 2026 PayPal. All rights reserved."}],
    links=[L("l1", _URL, "BINGO! 'paypa1' uses the number 1 instead of the letter l, and the protocol is unencrypted HTTP.")],
    tech="Typosquatting and false urgency",
    why=["The domain 'paypa1-account-update.com' replaces the letter 'l' with the number '1'.",
         "The headers show SPF and DMARC failing: the email doesn't come from PayPal.",
         "The button leads to a copycat HTTP page designed to steal your sign-in."],
    tip="Check the exact spelling of the domain after the @ and tap links to see where they go before trusting them.",
    **_IP,
)
