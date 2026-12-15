"""Email lunghe e realistiche con aziende reali (usate come esempio didattico).

Ogni email è composta da: saluto, tre paragrafi, un riquadro con i dettagli, pulsante,
chiusura, firma e piè di pagina legale, come le comunicazioni vere. I domini del
phishing sono sempre contraffatti (vedi scenario_generator_it.squat): nessun dominio reale viene
usato come esca.
"""
from .scenario_building_blocks import EMAIL, HANDLE, P, CTA, LINK, L

# (nome, dominio, categoria)
COMPANIES = [
    # banche e pagamenti
    ("Intesa Sanpaolo", "intesasanpaolo.com", "bank"), ("UniCredit", "unicredit.it", "bank"),
    ("BNL", "bnl.it", "bank"), ("Banco BPM", "bancobpm.it", "bank"), ("Fineco", "fineco.it", "bank"),
    ("Mediolanum", "bancamediolanum.it", "bank"), ("N26", "n26.com", "bank"), ("Revolut", "revolut.com", "bank"),
    ("Hype", "hype.it", "bank"), ("Satispay", "satispay.com", "pay"), ("PostePay", "postepay.it", "pay"),
    ("PayPal", "paypal.com", "pay"), ("Nexi", "nexi.it", "pay"), ("American Express", "americanexpress.com", "pay"),
    # shopping
    ("Amazon", "amazon.it", "shop"), ("Zalando", "zalando.it", "shop"), ("eBay", "ebay.it", "shop"),
    ("Vinted", "vinted.it", "shop"), ("IKEA", "ikea.com", "shop"), ("Decathlon", "decathlon.it", "shop"),
    ("Unieuro", "unieuro.it", "shop"), ("MediaWorld", "mediaworld.it", "shop"), ("Subito", "subito.it", "shop"),
    ("Shein", "shein.com", "shop"),
    # streaming e abbonamenti
    ("Netflix", "netflix.com", "stream"), ("Spotify", "spotify.com", "stream"), ("Disney+", "disneyplus.com", "stream"),
    ("Prime Video", "primevideo.com", "stream"), ("DAZN", "dazn.com", "stream"), ("Adobe", "adobe.com", "stream"),
    # cloud e lavoro
    ("Microsoft 365", "microsoft.com", "cloud"), ("Google", "google.com", "cloud"), ("Apple", "apple.com", "cloud"),
    ("Dropbox", "dropbox.com", "cloud"), ("Zoom", "zoom.us", "cloud"), ("Slack", "slack.com", "cloud"),
    ("DocuSign", "docusign.com", "cloud"), ("WeTransfer", "wetransfer.com", "cloud"), ("GitHub", "github.com", "cloud"),
    ("LinkedIn", "linkedin.com", "cloud"),
    # social
    ("Facebook", "facebook.com", "social"), ("Instagram", "instagram.com", "social"), ("TikTok", "tiktok.com", "social"),
    # telefonia e internet
    ("TIM", "tim.it", "telco"), ("Vodafone", "vodafone.it", "telco"), ("WindTre", "windtre.it", "telco"),
    ("Iliad", "iliad.it", "telco"), ("Fastweb", "fastweb.it", "telco"),
    # energia
    ("Enel Energia", "enel.it", "util"), ("Eni Plenitude", "eniplenitude.com", "util"), ("A2A Energia", "a2aenergia.eu", "util"),
    ("Edison", "edison.it", "util"),
    # corrieri
    ("DHL", "dhl.com", "courier"), ("UPS", "ups.com", "courier"), ("FedEx", "fedex.com", "courier"),
    ("SDA", "sda.it", "courier"), ("GLS", "gls-italy.com", "courier"), ("BRT", "brt.it", "courier"),
    ("Poste Italiane", "poste.it", "courier"),
    # viaggi
    ("Booking.com", "booking.com", "travel"), ("Airbnb", "airbnb.it", "travel"), ("Trenitalia", "trenitalia.com", "travel"),
    ("Italo", "italotreno.it", "travel"), ("Ryanair", "ryanair.com", "travel"), ("ITA Airways", "ita-airways.com", "travel"),
    # enti
    ("Agenzia delle Entrate", "agenziaentrate.gov.it", "gov"), ("INPS", "inps.it", "gov"),
    ("Telepass", "telepass.com", "gov"), ("Autostrade per l'Italia", "autostrade.it", "gov"),
    # cibo e mobilità
    ("Glovo", "glovoapp.com", "food"), ("Just Eat", "justeat.it", "food"), ("Deliveroo", "deliveroo.it", "food"),
    ("Uber", "uber.com", "food"),
]

# acct = cosa è "tuo" per l'utente; kv = righe del riquadro dettagli; teams = nomi mittente
CATS = {
    "bank": {"acct": "il tuo conto", "formal": True, "teams": ["Sicurezza", "Servizio Clienti", "Area Personale"],
             "kv": [("Conto", "IT** **** **** **** **{last4}"), ("Canale", "Home banking"), ("Pratica", "{ticket}")]},
    "pay": {"acct": "il tuo account", "formal": False, "teams": ["Sicurezza", "Assistenza", "Pagamenti"],
            "kv": [("Account", EMAIL), ("Carta", "•••• {last4}"), ("Riferimento", "{ticket}")]},
    "shop": {"acct": "il tuo account", "formal": False, "teams": ["Servizio Clienti", "Ordini", "Sicurezza Account"],
             "kv": [("Ordine", "n. {n}"), ("Data", "{date}"), ("Importo", "{amount} €")]},
    "stream": {"acct": "il tuo abbonamento", "formal": False, "teams": ["Account", "Assistenza", "Abbonamenti"],
               "kv": [("Piano", "Standard"), ("Prossimo rinnovo", "{date}"), ("Importo", "{amount} €")]},
    "cloud": {"acct": "il tuo account", "formal": False, "teams": ["Sicurezza Account", "Team Account", "Assistenza"],
              "kv": [("Account", EMAIL), ("Dispositivo", "{device}"), ("Riferimento", "{ticket}")]},
    "social": {"acct": "il tuo profilo", "formal": False, "teams": ["Sicurezza", "Supporto", "Centro assistenza"],
               "kv": [("Profilo", HANDLE), ("Dispositivo", "{device}"), ("Segnalazione", "{ticket}")]},
    "telco": {"acct": "la tua linea", "formal": True, "teams": ["Servizio Clienti", "Area Clienti", "Fatturazione"],
              "kv": [("Linea", "+39 3** *** **{last2}"), ("Offerta", "Giga Plus"), ("Importo", "{amount} €")]},
    "util": {"acct": "la tua fornitura", "formal": True, "teams": ["Servizio Clienti", "Bollette", "Area Clienti"],
             "kv": [("Fornitura", "Luce e gas"), ("Cliente", "n. {n}"), ("Importo", "{amount} €")]},
    "courier": {"acct": "la tua spedizione", "formal": False, "teams": ["Tracking", "Servizio Clienti", "Spedizioni"],
                "kv": [("Spedizione", "{code}"), ("Consegna prevista", "{date}"), ("Servizio", "Standard")]},
    "travel": {"acct": "la tua prenotazione", "formal": False, "teams": ["Prenotazioni", "Servizio Clienti", "Assistenza"],
               "kv": [("Prenotazione", "{code}"), ("Data", "{date}"), ("Importo", "{amount} €")]},
    "gov": {"acct": "la tua posizione", "formal": True, "teams": ["Servizi online", "Comunicazioni", "Assistenza"],
            "kv": [("Protocollo", "{n}"), ("Data", "{date}"), ("Stato", "In attesa")]},
    "food": {"acct": "il tuo account", "formal": False, "teams": ["Assistenza", "Ordini", "Sicurezza"],
             "kv": [("Ordine", "n. {n}"), ("Data", "{date}"), ("Totale", "{amount} €")]},
}

# ------------------------------------------------------------------ PHISHING
# loud = livelli 0/1, calm = livello 2. Ogni elemento: [p1, p2, p3]
PHISH = [
    {"key": "lock", "cats": None,
     "subject": "URGENTE: servizio {brand} sospeso tra {hours} ore",
     "calm_subject": "Verifica di sicurezza sul tuo account {brand}",
     "loud": ["Il nostro sistema antifrode ha rilevato un tentativo di accesso non riconosciuto {acct_s} presso {brand}, effettuato da {device} il {date} alle {time}.",
              "Per tutelarti abbiamo limitato temporaneamente alcune funzioni. Se non confermi la tua identità entro {hours} ore, il servizio verrà bloccato in modo definitivo e non potrai più recuperarlo.",
              "La verifica richiede meno di due minuti. Ti basterà accedere con le tue credenziali e controllare i dati di sicurezza associati."],
     "calm": ["Nell'ambito dell'aggiornamento periodico delle misure di sicurezza, stiamo rivedendo le impostazioni di accesso a {brand}.",
              "Per completare l'operazione ti chiediamo di confermare i dati di sicurezza associati entro la fine della settimana. Se hai già provveduto, puoi ignorare questo messaggio.",
              "Il controllo richiede pochi minuti e non comporta alcuna modifica ai tuoi servizi."],
     "cta": "Verifica l'account", "path": "/verifica/accesso", "tech": "Furto di credenziali con falsa urgenza",
     "why": "Il conto alla rovescia serve a farti agire senza controllare.",
     "tip": "Non cliccare login nei messaggi urgenti: apri una scheda nuova e scrivi tu l'indirizzo ufficiale."},
    {"key": "payment", "cats": {"stream", "shop", "pay", "cloud", "telco", "util", "food", "social"},
     "subject": "Pagamento rifiutato: aggiorna il metodo di pagamento {brand}",
     "calm_subject": "Problema con il metodo di pagamento associato a {brand}",
     "loud": ["Non siamo riusciti ad addebitare {amount} € sul metodo di pagamento che hai collegato al servizio. La carta potrebbe essere scaduta o i dati non più aggiornati.",
              "Se non aggiorni i dati subito, il servizio verrà sospeso e potrebbero essere applicate commissioni di mora di {fee} €.",
              "Ti basta inserire di nuovo i dati della carta dalla pagina dedicata: la procedura è protetta e richiede pochi secondi."],
     "calm": ["Il tentativo di addebito di {amount} € sul metodo di pagamento che hai collegato al servizio non è andato a buon fine.",
              "Succede spesso quando la carta è stata rinnovata. Puoi aggiornare i dati dalla pagina qui sotto entro qualche giorno, così da evitare interruzioni al servizio.",
              "Se hai già aggiornato il metodo di pagamento, non serve fare altro."],
     "cta": "Aggiorna pagamento", "path": "/billing/update", "tech": "Raccolta di dati di pagamento",
     "why": "Un addebito fallito è un pretesto classico per ottenere i dati completi della carta.",
     "tip": "Controlla i pagamenti dall'app o dal sito aperto da te, non dai link ricevuti."},
    {"key": "refund", "cats": {"shop", "stream", "pay", "travel", "telco", "util", "gov", "food", "bank"},
     "subject": "Rimborso di {amount} € disponibile per te",
     "calm_subject": "Rimborso in attesa di accredito",
     "loud": ["Dopo una revisione delle tue fatture abbiamo verificato di averti addebitato una somma superiore al dovuto. Hai diritto a un rimborso di {amount} €.",
              "Per accreditare l'importo dobbiamo verificare i dati della tua carta. La richiesta resta valida solo per {hours} ore, poi il rimborso verrà annullato.",
              "Compila il modulo online con i dati della carta e l'importo sarà accreditato entro due giorni lavorativi."],
     "calm": ["Abbiamo emesso un rimborso di {amount} € relativo a una tua recente operazione. L'accredito è in attesa di conferma delle coordinate.",
              "Per completare la procedura conferma il metodo di pagamento che desideri usare per l'accredito.",
              "Il rimborso sarà visibile sul tuo estratto conto entro pochi giorni lavorativi dalla conferma."],
     "cta": "Ricevi il rimborso", "path": "/rimborso/claim", "tech": "Falso rimborso (avidità)",
     "why": "Un rimborso 'da richiedere' fa leva sull'avidità: un rimborso vero non richiede i dati della carta.",
     "tip": "I rimborsi autentici arrivano sul metodo di pagamento usato, senza che tu debba inserire dati."},
    {"key": "unauth", "cats": {"bank", "pay", "shop", "stream", "cloud", "food"},
     "subject": "Attività sospetta: operazione di {amount} € da confermare",
     "calm_subject": "Operazione da confermare sul tuo account {brand}",
     "loud": ["È stata registrata un'operazione di {amount} € non coerente con le tue abitudini, effettuata da {device}. L'importo è stato messo in attesa.",
              "Se non riconosci l'operazione devi annullarla subito, altrimenti verrà autorizzata automaticamente tra {hours} ore e il denaro non sarà recuperabile.",
              "Accedi con le tue credenziali per annullare l'operazione e proteggere i tuoi fondi."],
     "calm": ["Abbiamo registrato un'operazione di {amount} € in attesa di conferma, effettuata da {device}.",
              "Per non interrompere i tuoi servizi ti chiediamo di confermare che sia stata autorizzata da te, oppure di annullarla dalla pagina dedicata.",
              "Ti scriviamo per massima prudenza: nella maggior parte dei casi basta una conferma."],
     "cta": "Rivedi l'operazione", "path": "/security/review", "tech": "Panico da transazione sospetta",
     "why": "La paura di perdere denaro ti spinge a fare login sul sito falso per 'annullare' l'operazione.",
     "tip": "Per verificare movimenti sospetti apri tu l'app ufficiale: non usare il link nell'email."},
    {"key": "doc", "cats": {"cloud", "stream", "social", "gov"},
     "subject": "{colleague} ha condiviso con te un documento riservato",
     "calm_subject": "{colleague} ha condiviso con te un file",
     "loud": ["{colleague} ha condiviso con te il file 'Stipendi_2026.xlsx' tramite {brand}. Il documento è riservato e disponibile solo per un tempo limitato.",
              "Per aprirlo devi accedere con il tuo account {brand}: il collegamento scade tra {hours} ore e il file non potrà più essere recuperato.",
              "Se non riesci ad aprire il file, rispondi a questa email e ti invieremo un nuovo invito."],
     "calm": ["{colleague} ha condiviso con te un documento tramite {brand}. Puoi aprirlo e commentarlo direttamente dal browser.",
              "L'invito rimarrà valido per qualche giorno. Per visualizzare il file potrebbe esserti richiesto di accedere con il tuo account.",
              "Questo messaggio è stato inviato perché {colleague} ha indicato il tuo indirizzo email."],
     "cta": "Apri il documento", "path": "/share/documento", "tech": "Finto invito di condivisione (curiosità)",
     "why": "La curiosità su un file riservato ti spinge a fare login su una pagina falsa.",
     "tip": "Se non te l'aspettavi, chiedi al collega su un altro canale prima di aprire."},
    {"key": "mfa", "cats": {"cloud", "bank", "pay", "social"},
     "subject": "Azione richiesta: aggiorna la verifica in due passaggi",
     "calm_subject": "Migrazione dei metodi di verifica in due passaggi",
     "loud": ["Il metodo di verifica in due passaggi per l'accesso a {brand} scade tra {hours} ore. Dopo la scadenza non potrai più accedere ai tuoi servizi.",
              "Per evitare il blocco devi registrare di nuovo il dispositivo e inserire il codice che ti invieremo via SMS.",
              "Ti basta seguire la procedura guidata: ci vorranno meno di tre minuti."],
     "calm": ["Stiamo migrando i metodi di verifica in due passaggi verso un sistema più moderno e sicuro.",
              "Per continuare ad accedere senza interruzioni ti chiediamo di registrare di nuovo il tuo dispositivo entro i prossimi giorni.",
              "Durante la procedura riceverai un codice di conferma sul tuo numero di telefono."],
     "cta": "Registra il dispositivo", "path": "/mfa/enroll", "tech": "Phishing per rubare l'MFA",
     "why": "Le richieste di 'ri-registrare' l'MFA sono un'esca per rubare codici o sessioni.",
     "tip": "Le modifiche all'MFA si fanno solo dalle impostazioni, aperte da te."},
    {"key": "terms", "cats": None,
     "subject": "Aggiornamento delle condizioni di servizio {brand}",
     "calm_subject": "Modifiche ai termini di servizio {brand}",
     "loud": ["Dal 1° del mese prossimo entreranno in vigore nuove condizioni di servizio. Per continuare a usare {brand} devi accettarle entro {hours} ore.",
              "In mancanza di accettazione il servizio verrà sospeso e i dati associati potrebbero essere cancellati.",
              "Accedi per leggere le nuove condizioni e confermare la tua accettazione."],
     "calm": ["Abbiamo aggiornato le condizioni di servizio e l'informativa sul trattamento dei dati di {brand}.",
              "Le novità riguardano la gestione dei dati e le modalità di assistenza. Ti chiediamo di accettarle accedendo al tuo account.",
              "Se continui a usare il servizio dopo l'entrata in vigore, le modifiche si intenderanno accettate."],
     "cta": "Leggi e accetta", "path": "/legal/accept", "tech": "Finto aggiornamento dei termini",
     "why": "Un 'aggiornamento obbligatorio' è un pretesto comune per portarti su una pagina di login falsa.",
     "tip": "Le condizioni vere si leggono dal sito ufficiale, senza accedere dal link di un'email."},
    {"key": "loyalty", "cats": {"shop", "stream", "travel", "food", "telco", "pay"},
     "subject": "Hai vinto! Premio fedeltà {brand} in attesa",
     "calm_subject": "Il tuo premio fedeltà {brand} è disponibile",
     "loud": ["Congratulazioni! Il tuo nome è stato estratto tra i clienti più fedeli di {brand} e hai vinto un buono da {amount} €.",
              "Il premio è riservato a te e scade tra {hours} ore. Per riceverlo devi solo confermare i tuoi dati e pagare un piccolo contributo di spedizione di {fee} €.",
              "Clicca sul pulsante qui sotto per riscattare subito il tuo buono."],
     "calm": ["Grazie per essere cliente di {brand}. Come riconoscimento abbiamo preparato per te un buono da {amount} €.",
              "Per riscattarlo conferma i tuoi dati e il metodo di pagamento preferito dalla pagina dedicata.",
              "Il buono resterà disponibile per qualche settimana."],
     "cta": "Riscatta il premio", "path": "/premio/riscatta", "tech": "Falso premio con pagamento di spese",
     "why": "I premi inattesi con piccole spese servono a ottenere i dati della carta.",
     "tip": "Se non hai partecipato a nessun concorso, non hai vinto niente."},
    {"key": "delivery", "cats": {"courier", "shop"},
     "subject": "Spedizione {code} in giacenza: pagamento di {fee} € richiesto",
     "calm_subject": "Aggiornamento sulla tua spedizione {code}",
     "loud": ["Il corriere non ha potuto consegnare il tuo pacco perché l'indirizzo risulta incompleto. La spedizione {code} è ferma in giacenza.",
              "Per riprogrammare la consegna devi pagare {fee} € di spese di riconsegna entro {hours} ore. Oltre tale termine il pacco verrà restituito al mittente.",
              "Paga online con carta e scegli la nuova data di consegna."],
     "calm": ["La spedizione {code} è in transito verso il tuo indirizzo, ma è necessario confermare alcuni dati per completare la consegna.",
              "Puoi scegliere la fascia oraria e confermare l'indirizzo dalla pagina di tracciamento. Potrebbe essere richiesto un piccolo contributo di {fee} €.",
              "Appena confermati i dati, riceverai un messaggio con l'orario previsto."],
     "cta": "Programma la consegna", "path": "/tracking/riconsegna", "tech": "Falso avviso di consegna (smishing/phishing)",
     "why": "Piccole spese di riconsegna sono un'esca diffusa: servono a rubare i dati della carta.",
     "tip": "Controlla lo stato dal sito ufficiale del corriere digitando il codice di tracciamento."},
]

# ----------------------------------------------------------------- LEGITTIME
LEGIT = [
    {"key": "login", "cats": None, "subject": "Nuovo accesso al tuo account {brand}",
     "p": ["Abbiamo notato un nuovo accesso {acct_s} presso {brand} effettuato da {device}.",
           "Se l'accesso l'hai fatto tu, non devi fare nulla: questo messaggio è solo una notifica informativa.",
           "Se non riconosci l'accesso, puoi controllare le attività recenti e cambiare la password dalle impostazioni di sicurezza."],
     "kv": ["Dispositivo", "Data"], "label": "Controlla l'attività", "path": "/account/security", "tech": "Notifica di accesso legittima",
     "tip": "Le notifiche autentiche sono calme, precise e linkano il dominio ufficiale."},
    {"key": "receipt", "cats": {"shop", "stream", "pay", "cloud", "food", "travel"}, "subject": "La ricevuta del tuo pagamento a {brand}",
     "p": ["Grazie per il tuo pagamento di {amount} € a {brand}. L'operazione è andata a buon fine.",
           "Trovi i dettagli qui sotto. Per tua comodità la ricevuta è disponibile in formato PDF nella tua area personale.",
           "Conserva questo messaggio: potrebbe servirti in caso di assistenza o di richiesta di fattura."],
     "kv": None, "label": "Vai alle ricevute", "path": "/account/receipts", "tech": "Ricevuta legittima",
     "tip": "Se hai davvero fatto un pagamento, la ricevuta ti aspetta nello stesso sito: controlla da lì."},
    {"key": "reset", "cats": None, "subject": "Hai richiesto di reimpostare la password {brand}?",
     "p": ["Abbiamo ricevuto una richiesta di reimpostazione della password relativa {acct_a} presso {brand}.",
           "Se l'hai richiesta tu, usa il pulsante qui sotto entro 60 minuti. Dopo questo tempo il collegamento non sarà più valido.",
           "Se non l'hai richiesta tu, ignora questo messaggio: la tua password non cambierà e non serve fare altro."],
     "kv": ["Dispositivo", "Data"], "label": "Reimposta la password", "path": "/password/reset", "tech": "Reset password legittimo",
     "tip": "Un reset che hai richiesto tu è normale; se non l'hai richiesto, ignora e accedi direttamente al sito."},
    {"key": "summary", "cats": {"bank", "stream", "cloud", "social", "pay", "gov"}, "subject": "Il riepilogo mensile delle tue attività su {brand}",
     "p": ["Ecco il riepilogo delle attività dell'ultimo mese relativa {acct_a} presso {brand}.",
           "Non risultano attività sospette e non è richiesta alcuna azione da parte tua.",
           "Per consultare il dettaglio completo puoi accedere in qualsiasi momento alla tua area personale dal sito ufficiale."],
     "kv": None, "label": "Apri il riepilogo", "path": "/account/summary", "tech": "Riepilogo legittimo",
     "tip": "Messaggi informativi senza richieste né scadenze sono tipicamente affidabili."},
    {"key": "bill", "cats": {"util", "telco"}, "subject": "La tua nuova fattura {brand} è disponibile",
     "p": ["È disponibile la nuova fattura relativa {acct_a}. Il pagamento verrà addebitato automaticamente sul metodo che hai scelto.",
           "Non devi fare nulla se i dati sono corretti. Puoi comunque consultare il dettaglio dei consumi nella tua area clienti.",
           "In caso di dubbi sull'importo puoi contattare il servizio clienti ai recapiti ufficiali indicati sul sito."],
     "kv": None, "label": "Consulta la fattura", "path": "/area-clienti/fatture", "tech": "Fattura legittima",
     "tip": "Le fatture vere si possono sempre consultare entrando dall'app o dal sito, senza link."},
    {"key": "shipped", "cats": {"shop", "courier", "food"}, "subject": "Il tuo ordine {n} è stato spedito",
     "p": ["Ottime notizie: il tuo ordine è stato affidato al corriere e sarà consegnato entro la data prevista.",
           "Puoi seguire la spedizione in tempo reale dalla pagina di tracciamento. Non è richiesto alcun pagamento aggiuntivo.",
           "Se non sarai in casa, il corriere lascerà un avviso con le istruzioni per il ritiro."],
     "kv": ["Ordine", "Data"], "label": "Traccia la spedizione", "path": "/ordini/tracking", "tech": "Conferma di spedizione legittima",
     "tip": "Una spedizione che hai ordinato davvero non richiede mai di pagare spese con un link."},
    {"key": "booking", "cats": {"travel", "food"}, "subject": "Conferma della tua prenotazione {code}",
     "p": ["Grazie per aver scelto {brand}. La tua prenotazione è confermata e trovi tutti i dettagli qui sotto.",
           "Ti consigliamo di salvare questa email: potrebbe esserti richiesta al momento del check-in o del ritiro.",
           "Puoi modificare o annullare la prenotazione dalla tua area personale, nel rispetto delle condizioni indicate."],
     "kv": None, "label": "Gestisci la prenotazione", "path": "/prenotazioni/dettagli", "tech": "Conferma prenotazione legittima",
     "tip": "Le conferme vere riportano dati che ricordi: se non hai prenotato, controlla dal sito ufficiale."},
    {"key": "notice", "cats": {"gov", "bank", "telco", "util"}, "subject": "Comunicazione informativa dal servizio {brand}",
     "p": ["Ti informiamo che abbiamo aggiornato alcune funzioni dei nostri servizi online. Non è richiesta alcuna azione.",
           "Le novità riguardano l'organizzazione delle pagine e l'accesso alla documentazione. I tuoi dati e le tue impostazioni restano invariati.",
           "Per maggiori informazioni puoi consultare la sezione dedicata sul sito ufficiale."],
     "kv": None, "label": "Scopri le novità", "path": "/novita", "tech": "Comunicazione informativa legittima",
     "tip": "Una comunicazione che non chiede dati, soldi o azioni urgenti è tipicamente affidabile."},
]


def _fits(tpl, cat):
    return tpl["cats"] is None or cat in tpl["cats"]


def pick_phish(rng, cat):
    return rng.choice([t for t in PHISH if _fits(t, cat)])


def pick_legit(rng, cat):
    return rng.choice([t for t in LEGIT if _fits(t, cat)])


def sender_name(rng, brand_name, cat):
    return f"{brand_name} {rng.choice(CATS[cat]['teams'])}"


def kv_rows(cat, v, tpl_kv=None):
    rows = CATS[cat]["kv"]
    if tpl_kv:
        base = {"Dispositivo": ("Dispositivo", v["device"]), "Data": ("Data", f"{v['date']}, ore {v['time']}"),
                "Ordine": ("Ordine", f"n. {v['n']}")}
        return [list(base[k]) for k in tpl_kv]
    return [[k, t.format(**v)] for k, t in rows]


def closing(level, formal):
    if level == 2 or formal:
        return "Cordiali saluti,"
    return "Grazie,"


def footer(brand, formal):
    return (f"Questa è una comunicazione automatica: ti preghiamo di non rispondere a questo messaggio. "
            f"Hai ricevuto questa email perché il tuo indirizzo email risulta registrato tra i contatti dei servizi {brand}. "
            f"© 2026 {brand}. Tutti i diritti riservati. Trattiamo i tuoi dati nel rispetto del GDPR.")


ASSIST = [
    "Se hai domande o hai bisogno di assistenza, il nostro servizio clienti è a tua disposizione dal lunedì al venerdì, dalle 8:00 alle 20:00, e il sabato mattina.",
    "Per qualsiasi dubbio puoi consultare la sezione Aiuto del sito o contattare l'assistenza dall'area personale: i nostri operatori rispondono di norma entro un giorno lavorativo.",
    "Se hai bisogno di una mano, trovi risposte alle domande più frequenti nel centro assistenza. Il servizio clienti è raggiungibile dall'app e dal sito.",
]
SECURE = [
    "Ti ricordiamo che non ti chiederemo mai la password o il codice completo della carta per telefono, via SMS o tramite chat.",
    "Per la tua sicurezza usa una password lunga e diversa per ogni servizio e attiva, quando possibile, la verifica in due passaggi.",
    "Per proteggere i tuoi dati ti consigliamo di controllare periodicamente le attività del tuo account e di tenere aggiornati browser e antivirus.",
]


def compose(greet, paras, kv, closing_line, team, foot_text, cta_block, link_id="l2", extras=()):
    """Assembla i blocchi nell'ordine tipico di una email commerciale."""
    body = [P(greet), P(paras[0]), P(paras[1])]
    if kv:
        body.append({"type": "kv", "rows": kv})
    body.append(P(paras[2]))
    body.append(cta_block)
    for e in extras:
        body.append(P(e))
    body.append(P(closing_line))
    body.append({"type": "sig", "text": team})
    body.append({"type": "small", "text": foot_text})
    body.append({"type": "link", "label": "Informativa sulla privacy", "link": link_id, "small": True})
    return body


# ------------------------------------------------- aziende e categorie aggiunte (companies_by_sector.py)
from .companies_by_sector import EXTRA_COMPANIES  # noqa: E402

COMPANIES += EXTRA_COMPANIES
CATS["game"] = {"acct": "il tuo account", "formal": False, "teams": ["Supporto", "Sicurezza Account", "Store"],
                "kv": [("Account", HANDLE), ("Saldo portafoglio", "{amount} €"), ("Riferimento", "{ticket}")]}
CATS["insure"] = {"acct": "la tua polizza", "formal": True, "teams": ["Servizio Clienti", "Area Clienti", "Sinistri"],
                  "kv": [("Polizza", "n. {n}"), ("Scadenza", "{date}"), ("Premio", "{amount} €")]}
# Quali modelli valgono anche per le categorie nuove (la stessa tabella vale per email_templates_en.py).
EXTRA_CATS = {"payment": {"game", "insure"}, "refund": {"insure"}, "unauth": {"game"}, "mfa": {"game"}, "loyalty": {"game"},
              "receipt": {"game"}, "summary": {"insure"}, "bill": {"insure"}, "notice": {"insure"}}
for _t in PHISH + LEGIT:
    if _t["cats"] is not None:
        _t["cats"] = set(_t["cats"]) | EXTRA_CATS.get(_t["key"], set())
