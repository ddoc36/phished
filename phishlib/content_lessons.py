"""Accademia: lezioni brevi con quiz."""


def _q(q, options, answer, why):
    return {"q": q, "options": options, "answer": answer, "why": why}


LESSONS = [
    {
        "id": "l1", "emoji": "🎣", "level": 1, "minutes": 3,
        "title": "Cos'è il phishing",
        "summary": "L'esca, il gancio e il pesce: come funziona un attacco dall'inizio alla fine.",
        "cards": [
            {"h": "Un'esca lanciata a tutti", "p": "Il phishing è un messaggio falso che finge di arrivare da una persona o da un'azienda di cui ti fidi. L'obiettivo è farti fare qualcosa: cliccare, pagare, aprire un file o rivelare dati."},
            {"h": "Le tre parti di ogni attacco", "p": "1) L'esca: il messaggio credibile. 2) Il gancio: un link, un allegato o una richiesta. 3) L'obiettivo: rubare credenziali, soldi o installare malware."},
            {"h": "Non solo email", "p": "Oggi il phishing arriva anche con SMS (smishing), telefonate (vishing), chat e QR code (quishing). Il canale cambia, la tecnica no."},
            {"h": "Perché funziona", "p": "Non sfrutta falle dei computer ma delle persone: fretta, paura, curiosità, desiderio di aiutare. Chi attacca ti costringe a decidere in pochi secondi."},
        ],
        "quiz": [
            _q("Qual è lo scopo principale di un attacco di phishing?",
               ["Rallentare il computer", "Farti compiere un'azione che avvantaggia l'attaccante", "Mostrarti pubblicità", "Aggiornare il software"], 1,
               "Il phishing mira a farti cliccare, pagare, aprire un file o rivelare dati."),
            _q("Un SMS truffa che finge di essere un corriere si chiama:",
               ["Vishing", "Quishing", "Smishing", "Pharming"], 2,
               "SMS + phishing = smishing."),
        ],
    },
    {
        "id": "l2", "emoji": "✉️", "level": 1, "minutes": 4,
        "title": "Leggere bene il mittente",
        "summary": "Il nome che vedi può essere inventato. L'indirizzo, il Reply-To e gli header dicono di più.",
        "cards": [
            {"h": "Nome visualizzato vs indirizzo", "p": "Chiunque può scrivere 'Poste Italiane' come nome. Quello che conta è l'indirizzo vero tra le parentesi angolari: alert@micros0ft-verify.com non è Microsoft."},
            {"h": "Dopo la chiocciola", "p": "Leggi il dominio lettera per lettera. Attenzione a zeri al posto di 'o', 'rn' al posto di 'm', trattini e parole come verifica, supporto, sicurezza."},
            {"h": "Reply-To: dove va la risposta", "p": "Il mittente può sembrare un collega ma le risposte possono finire a un indirizzo Gmail dell'attaccante. Prima di rispondere a una richiesta delicata, controlla."},
            {"h": "SPF, DKIM, DMARC", "p": "Sono controlli tecnici. FAIL è un grosso indizio. PASS invece non garantisce nulla: un dominio simile creato dall'attaccante può passare tutti i test."},
        ],
        "quiz": [
            _q("Quale mittente è più sospetto?",
               ["noreply@github.com", "alert@micros0ft-verify-login.com", "no-reply@slack.com", "hr@acmecorp.it"], 1,
               "Lo zero al posto della 'o' e il dominio extra rivelano un typosquat."),
            _q("SPF, DKIM e DMARC risultano tutti PASS. Cosa puoi dire?",
               ["Il messaggio è sicuramente legittimo", "Il mittente corrisponde al suo dominio, ma il dominio potrebbe essere dell'attaccante", "Il link è sicuro", "L'allegato è sicuro"], 1,
               "I controlli verificano il dominio dichiarato, non le sue intenzioni."),
            _q("Che cosa mostra il campo Reply-To?",
               ["Il server di invio", "Dove andrà la tua risposta", "Il tipo di allegato", "L'orario"], 1,
               "È l'indirizzo che riceve la risposta, spesso diverso dal mittente nelle truffe BEC."),
        ],
    },
    {
        "id": "l3", "emoji": "🔗", "level": 1, "minutes": 4,
        "title": "Link: trova il dominio vero",
        "summary": "Un indirizzo si legge da destra a sinistra, fino alla prima barra.",
        "cards": [
            {"h": "Anatomia di un indirizzo", "p": "In https://accounts.google.com/signin ci sono: protocollo (https), sottodominio (accounts), dominio (google.com) e percorso (/signin). Il dominio decide chi controlla il sito."},
            {"h": "La regola della prima barra", "p": "Guarda quello che c'è prima del primo '/' dopo https://. Le ultime due parole di quella parte (es. google.com) sono il proprietario vero."},
            {"h": "Il trucco del sottodominio", "p": "login.paypal.com.verifica-conto.net sembra PayPal, ma il dominio è verifica-conto.net. L'attaccante ha messo 'paypal.com' solo come sottodominio."},
            {"h": "Dopo il punto interrogativo non conta", "p": "Tutto quello che segue '?' sono parametri. Un indirizzo come https://sito-falso.com/?redirect=https://banca.it mostra il nome vero solo per distrarti."},
        ],
        "quiz": [
            _q("Qual è il vero dominio di https://login.paypal.com.verifica-conto.net/id ?",
               ["paypal.com", "login.paypal.com", "verifica-conto.net", "id"], 2,
               "Prima della prima barra, le ultime due parole sono 'verifica-conto.net'."),
            _q("Il lucchetto nel browser significa che il sito è affidabile?",
               ["Sì, sempre", "No: indica solo che la connessione è cifrata", "Sì, se è verde", "Solo sui siti .com"], 1,
               "Anche i siti di phishing possono avere HTTPS."),
        ],
    },
    {
        "id": "l4", "emoji": "🧠", "level": 1, "minutes": 3,
        "title": "La psicologia dell'inganno",
        "summary": "Le cinque leve emotive che i truffatori usano più spesso.",
        "cards": [
            {"h": "Urgenza", "p": "'Entro 2 ore', 'oggi stesso', 'ultimo avviso'. Il tempo breve ti impedisce di controllare."},
            {"h": "Paura", "p": "Account bloccato, multa, rimborso perso, accesso non autorizzato. Quando hai paura, clicchi senza pensare."},
            {"h": "Autorità", "p": "Il capo, la banca, l'Agenzia delle Entrate. Siamo abituati a obbedire a figure di autorità."},
            {"h": "Curiosità e avidità", "p": "Un premio, un rimborso, un 'documento riservato'. Le promesse allettanti abbassano la guardia."},
        ],
        "quiz": [
            _q("Un messaggio dice: 'Hai 60 minuti per confermare o il conto verrà chiuso'. Quale leva usa?",
               ["Curiosità", "Urgenza e paura", "Avidità", "Nessuna"], 1,
               "Il conto alla rovescia crea panico e ti impedisce di controllare."),
            _q("Cosa fare quando senti molta pressione a decidere subito?",
               ["Agire in fretta", "Fermarti e verificare su un altro canale", "Rispondere subito", "Inoltrare a tutti"], 1,
               "La pressione è il segnale: fermati e verifica."),
        ],
    },
    {
        "id": "l5", "emoji": "📎", "level": 2, "minutes": 4,
        "title": "Allegati pericolosi",
        "summary": "Estensioni doppie, file HTML, macro e archivi: cosa non aprire mai.",
        "cards": [
            {"h": "Conta l'ultima estensione", "p": "fattura.pdf.exe è un programma. Attiva sul tuo computer la visualizzazione delle estensioni dei file."},
            {"h": "Formati a rischio", "p": ".exe, .scr, .js, .lnk, .iso, .img, .html e .svg inviati per email sono quasi sempre da evitare. Anche Word ed Excel con macro possono essere pericolosi."},
            {"h": "HTML smuggling", "p": "Un allegato .html apre una falsa pagina di login o costruisce da solo un file dannoso nel browser, aggirando i filtri di sicurezza."},
            {"h": "Prima di aprire", "p": "Te l'aspettavi? Il mittente è affidabile? Se c'è dubbio, chiedi a voce o su chat interna prima di aprire."},
        ],
        "quiz": [
            _q("Quale file è il più sospetto?",
               ["Report_2026.pdf", "MSA-884_Countersigned.pdf.html", "Presentazione.pptx", "Menu.png"], 1,
               "L'ultima estensione è .html: non è un PDF."),
            _q("Perché i filtri a volte non bloccano un allegato HTML?",
               ["Perché è sicuro", "Perché il contenuto viene costruito solo nel browser", "Perché è piccolo", "Perché è firmato"], 1,
               "Con l'HTML smuggling il contenuto dannoso viene generato sul tuo computer."),
        ],
    },
    {
        "id": "l6", "emoji": "📱", "level": 2, "minutes": 4,
        "title": "Oltre l'email: SMS, chiamate, chat e QR",
        "summary": "Smishing, vishing, truffe su WhatsApp e quishing.",
        "cards": [
            {"h": "SMS e corrieri", "p": "'Pacco in giacenza, paga 1,99 €'. La cifra piccola serve a farti inserire i dati della carta. I corrieri veri non ti chiedono pagamenti con link sconosciuti."},
            {"h": "Telefonate della 'banca'", "p": "Nessuna banca ti chiede PIN, password o codici OTP a voce. Anche se il numero sembra quello giusto, può essere falsificato: riaggancia e richiama tu."},
            {"h": "WhatsApp: 'Ciao mamma'", "p": "Un numero sconosciuto si finge un familiare con il telefono rotto e chiede soldi. Chiama il numero vecchio o fai una domanda che solo la persona vera sa."},
            {"h": "QR code", "p": "Non puoi leggere dove porta. Diffida di adesivi sovrapposti e QR in email inattese. Controlla l'indirizzo mostrato prima di aprirlo."},
        ],
        "quiz": [
            _q("Un operatore ti chiede il codice OTP appena ricevuto. Cosa fai?",
               ["Lo detto se sembra gentile", "Riaggancio e richiamo il numero ufficiale", "Lo mando via chat", "Lo scrivo su un sito"], 1,
               "Un OTP non va mai comunicato: chi lo chiede sta tentando di entrare nel tuo account."),
            _q("Cos'è il quishing?",
               ["Phishing via QR code", "Phishing via voce", "Phishing via email aziendale", "Un antivirus"], 0,
               "QR + phishing = quishing."),
        ],
    },
    {
        "id": "l7", "emoji": "🕴️", "level": 3, "minutes": 5,
        "title": "Attacchi avanzati: BEC, AiTM e MFA fatigue",
        "summary": "Truffe senza link, siti proxy che rubano anche l'MFA e notifiche a raffica.",
        "cards": [
            {"h": "BEC: il capo che chiede un bonifico", "p": "Nessun link, nessun allegato: solo un testo credibile e la richiesta di segretezza. Difesa: telefonata a un numero noto prima di ogni bonifico fuori procedura."},
            {"h": "AiTM: il proxy che ruba l'MFA", "p": "Una pagina identica all'originale inoltra le tue credenziali al sito vero e copia il cookie di sessione. Il dominio è l'unico indizio: controllalo sempre."},
            {"h": "MFA fatigue", "p": "L'attaccante invia decine di notifiche finché approvi per sbaglio. Mai approvare una richiesta che non hai avviato tu."},
            {"h": "La difesa migliore: le passkey", "p": "Le passkey funzionano solo sul sito vero, quindi una pagina falsa non può usarle. Sono la risposta più forte a questi attacchi."},
        ],
        "quiz": [
            _q("Ricevi 15 notifiche MFA che non hai richiesto. Cosa fai?",
               ["Ne approvo una per farle smettere", "Non approvo e segnalo: la password è compromessa", "Le ignoro senza dire nulla", "Disinstallo l'app"], 1,
               "Significa che qualcuno ha la tua password: segnala e cambiala."),
            _q("Perché le passkey resistono bene al phishing?",
               ["Sono più lunghe", "Funzionano solo sul sito autentico", "Sono segrete", "Non usano internet"], 1,
               "Sono legate al dominio vero e non possono essere usate su una pagina falsa."),
        ],
    },
    {
        "id": "l8", "emoji": "🚒", "level": 2, "minutes": 4,
        "title": "Se hai cliccato: cosa fare subito",
        "summary": "Il piano d'emergenza in sei mosse e le abitudini che ti proteggono ogni giorno.",
        "cards": [
            {"h": "Non farti prendere dal panico", "p": "Capita a tutti, anche agli esperti. Conta la velocità con cui reagisci e segnali."},
            {"h": "Le prime mosse", "p": "1) Scollega il dispositivo se hai aperto un file. 2) Cambia la password dal sito ufficiale (scrivendo tu l'indirizzo). 3) Termina le sessioni attive. 4) Controlla regole di inoltro e impostazioni."},
            {"h": "Segnala subito", "p": "Avvisa il reparto IT con orario, mittente, link e cosa hai inserito. Non vergognarti: ogni minuto conta."},
            {"h": "Abitudini che proteggono", "p": "Password manager, MFA o passkey ovunque, aggiornamenti automatici, backup. Quando senti fretta, fermati."},
        ],
        "quiz": [
            _q("Hai inserito la password su un sito falso. Qual è la prima mossa utile?",
               ["Aspettare e vedere", "Cambiare la password dal sito ufficiale e avvisare l'IT", "Spegnere lo schermo", "Cancellare l'email e basta"], 1,
               "Va cambiata subito e va avvisato chi può fermare l'attacco."),
            _q("Perché segnalare subito è importante?",
               ["Per punire i colleghi", "Per bloccare la campagna per tutti", "Non lo è", "Per ricevere punti"], 1,
               "Una segnalazione rapida permette di fermare lo stesso attacco sugli altri."),
        ],
    },
]


def lessons_overview(lessons=None):
    return [
        {k: v for k, v in l.items() if k not in ("cards", "quiz")} | {"quiz_count": len(l["quiz"])}
        for l in (lessons or LESSONS)
    ]


def get_lesson(lesson_id, lessons=None):
    for lesson in (lessons or LESSONS):
        if lesson["id"] == lesson_id:
            return lesson
    return None


def lesson_public(lesson):
    return {
        **{k: v for k, v in lesson.items() if k not in ("quiz",)},
        "quiz": [{"q": x["q"], "options": x["options"]} for x in lesson["quiz"]],
    }
