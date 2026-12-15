"""Simulazioni a bivi: scenari reali in cui le tue scelte hanno conseguenze."""


def _c(label, nxt, points, feedback):
    return {"label": label, "next": nxt, "points": points, "feedback": feedback}


def _end(stars, title, text):
    return {"end": True, "stars": stars, "title": title, "text": text}


STORIES = {
    "clicked": {
        "id": "clicked", "emoji": "💥", "level": 2, "minutes": 3,
        "title": "Ho inserito la password!",
        "summary": "Due minuti fa hai inserito le credenziali su una pagina falsa. Cosa fai adesso?",
        "intro": "Sono le 10:42. Hai cliccato un link in una mail 'urgente' e inserito email e password. Poi hai notato che l'indirizzo era strano. Il cuore batte forte.",
        "start": "n1",
        "nodes": {
            "n1": {
                "title": "Il primo minuto",
                "text": "La pagina si è ricaricata sulla home di un sito normale. Nessun errore. Che cosa fai per prima cosa?",
                "choices": [
                    _c("Chiudo la scheda e faccio finta di nulla", "e_bad", -30, "Chi ha rubato la password può entrare subito. Ignorare il problema gli dà tempo."),
                    _c("Vado sul sito ufficiale scrivendo io l'indirizzo e cambio la password", "n2", 30, "Ottima mossa: l'indirizzo scritto a mano evita altre trappole e rende inutile la password rubata."),
                    _c("Spengo il computer e vado a pranzo", "n_off", -10, "Spegnere non aiuta: la password è già nelle mani sbagliate."),
                ],
            },
            "n_off": {
                "title": "Ancora in tempo",
                "text": "Al rientro ricordi la mail. Nel frattempo, l'attaccante ha avuto un'ora di vantaggio. Cosa fai ora?",
                "choices": [
                    _c("Cambio la password dal sito ufficiale e avviso l'IT", "n2", 15, "Meglio tardi che mai: ora si può limitare il danno."),
                    _c("Aspetto di vedere se succede qualcosa", "e_bad", -25, "Gli attaccanti agiscono in silenzio: spesso creano regole di inoltro per rubare la posta."),
                ],
            },
            "n2": {
                "title": "Password cambiata",
                "text": "La nuova password è impostata. L'attaccante potrebbe però avere già una sessione attiva o aver cambiato impostazioni. Cosa controlli?",
                "choices": [
                    _c("Termino tutte le sessioni attive e controllo le regole di inoltro e le app collegate", "n3", 30, "Perfetto: così chi era già dentro viene buttato fuori e non lascia una porta aperta."),
                    _c("Penso basti così", "e_ok", -5, "Sei stato rapido, ma restano aperte le sessioni già attive e possibili regole nascoste."),
                ],
            },
            "n3": {
                "title": "Segnalare",
                "text": "L'account è ripulito. Ora devi decidere se coinvolgere l'IT.",
                "choices": [
                    _c("Segnalo subito con orario, mittente e link", "e_great", 40, "Esattamente: la tua segnalazione permette di bloccare il dominio e avvisare gli altri colleghi."),
                    _c("Aspetto lunedì, non voglio disturbare", "e_ok", -10, "Nel frattempo la stessa mail può colpire altre persone. Segnalare subito è sempre meglio."),
                ],
            },
            "e_bad": _end(1, "L'attaccante è entrato",
                          "Dopo qualche ora l'attaccante ha letto la tua posta e inviato mail dal tuo account. Lezione: ogni minuto conta, ignorare non è mai una buona scelta."),
            "e_ok": _end(2, "Danno limitato",
                         "Te la sei cavata, ma avresti potuto fare di più. Lezione: cambiare la password è solo il primo passo; serve anche chiudere le sessioni e segnalare."),
            "e_great": _end(3, "Reazione da professionista",
                            "Hai fermato l'attacco in meno di un'ora e hai protetto i colleghi. Lezione: reagire in fretta, con metodo e senza vergogna."),
        },
    },
    "ceo": {
        "id": "ceo", "emoji": "💼", "level": 2, "minutes": 3,
        "title": "Il capo chiede un bonifico",
        "summary": "Una richiesta urgente e riservata dal CEO. Fidarsi o verificare?",
        "intro": "Sono le 11:20. Arriva una mail da 'Richard Vance (CEO)': è in riunione riservata e ti chiede un bonifico urgente a un nuovo fornitore entro l'una. Vuole massima discrezione.",
        "start": "n1",
        "nodes": {
            "n1": {
                "title": "La richiesta",
                "text": "La mail dice: 'Rispondimi qui e ti mando l'IBAN. Non chiamarmi, sono in riunione. Resta tra noi.' Cosa fai?",
                "choices": [
                    _c("Rispondo subito: il capo ha sempre ragione", "n_reply", -30, "Rispondere conferma all'attaccante che sei un bersaglio disponibile."),
                    _c("Controllo mittente e Reply-To", "n2", 20, "Ottima abitudine: controllare l'indirizzo vero è il primo passo."),
                    _c("Chiamo il CEO su un numero che già conosco", "n3", 40, "È la mossa migliore: una verifica fuori banda smonta la truffa in pochi secondi."),
                ],
            },
            "n_reply": {
                "title": "Arriva l'IBAN",
                "text": "L'attaccante risponde con un IBAN estero e ti ricorda la scadenza delle 13:00. Cosa fai?",
                "choices": [
                    _c("Faccio il bonifico", "e_bad", -50, "Il denaro è partito verso un conto dei truffatori. Recuperarlo è quasi impossibile."),
                    _c("Mi fermo e chiamo il CEO sul numero interno", "n3", 25, "Ti sei fermato in tempo: è sempre meglio tardi che mai."),
                ],
            },
            "n2": {
                "title": "Il Reply-To è sospetto",
                "text": "Il mittente sembra interno ma il Reply-To è un indirizzo Gmail, e il Return-Path è di un server esterno. Cosa deduci?",
                "choices": [
                    _c("Può essere solo un problema tecnico", "e_ok", -10, "Gli indizi indicano una truffa: non minimizzarli."),
                    _c("È un tentativo di BEC: verifico con il CEO sul numero interno", "n3", 25, "Perfetto: gli indizi tecnici e il contesto vanno nella stessa direzione."),
                ],
            },
            "n3": {
                "title": "Il CEO non sa nulla",
                "text": "Il CEO risponde alla chiamata: non ha scritto nessuna mail. Qual è il passo successivo?",
                "choices": [
                    _c("Segnalo la mail al reparto sicurezza e avviso l'amministrazione", "e_great", 40, "Così blocchi la campagna e proteggi anche chi lavora in finanza."),
                    _c("Cancello la mail e passo oltre", "e_ok", -5, "Hai evitato il danno ma non hai avvisato nessuno: altri colleghi potrebbero cadere nella trappola."),
                ],
            },
            "e_bad": _end(1, "Bonifico perso",
                          "Il denaro è sparito. Lezione: nessuna scadenza giustifica di saltare la procedura. Verifica sempre prima di pagare."),
            "e_ok": _end(2, "Rischio sfiorato",
                         "Hai evitato la truffa ma senza metodo. Lezione: segnala sempre e verifica con un canale indipendente."),
            "e_great": _end(3, "Truffa sventata",
                            "Hai verificato fuori banda e segnalato. Lezione: la richiesta fuori procedura è il campanello d'allarme."),
        },
    },
    "bank": {
        "id": "bank", "emoji": "📞", "level": 1, "minutes": 3,
        "title": "La telefonata della 'banca'",
        "summary": "Un operatore gentile ti dice che c'è un movimento sospetto sul tuo conto.",
        "intro": "Sono le 18:05. Squilla il telefono: il numero sembra proprio quello della tua banca. Una voce calma si presenta come 'Marco, ufficio antifrode'.",
        "start": "n1",
        "nodes": {
            "n1": {
                "title": "Il movimento sospetto",
                "text": "'Abbiamo bloccato un bonifico da 1.850 € verso l'estero. Per annullarlo devo verificare la sua identità. Mi conferma il codice che sta per ricevere?'",
                "choices": [
                    _c("Gli detto il codice: voglio annullare il bonifico", "e_bad", -50, "Quel codice in realtà autorizzava un bonifico vero. Una banca non chiede mai OTP a voce."),
                    _c("Dico che richiamo io e riaggancio", "n2", 40, "Esatto: il numero mostrato può essere falsificato, richiamare tu è l'unica garanzia."),
                    _c("Chiedo il suo numero di matricola", "n_prove", 5, "Può essere inventato: non è una prova valida, e intanto continui a parlare con lui."),
                ],
            },
            "n_prove": {
                "title": "Pressione crescente",
                "text": "'Matricola 40291. Mi sbrighi, ha solo due minuti prima che il bonifico parta.' La voce si fa insistente.",
                "choices": [
                    _c("Detto il codice per sicurezza", "e_bad", -50, "La fretta è la leva dell'attaccante. Mai dare un OTP."),
                    _c("Riaggancio e chiamo il numero sulla mia carta", "n2", 30, "La scelta giusta, anche se un po' in ritardo."),
                ],
            },
            "n2": {
                "title": "Richiamo la banca",
                "text": "Chiami il numero scritto sul retro della carta. L'operatore vero conferma che nessun reparto antifrode ti ha contattato.",
                "choices": [
                    _c("Blocco la carta e segnalo il tentativo di truffa", "e_great", 40, "Eccellente: hai chiuso la porta e permesso alla banca di allertare altri clienti."),
                    _c("Ringrazio e chiudo", "e_ok", 0, "Hai evitato la truffa ma non hai segnalato il tentativo."),
                ],
            },
            "e_bad": _end(1, "Conto svuotato",
                          "Con il codice l'attaccante ha autorizzato un bonifico vero. Lezione: nessuna banca chiede OTP o PIN al telefono."),
            "e_ok": _end(2, "Truffa evitata",
                         "Ottimo istinto. In più, ricordati di segnalare: aiuti la banca a proteggere gli altri clienti."),
            "e_great": _end(3, "Vishing sconfitto",
                            "Hai interrotto la chiamata, verificato sul canale ufficiale e segnalato. Reazione da manuale."),
        },
    },
}


def stories_overview(stories=None):
    return [
        {k: v for k, v in s.items() if k not in ("nodes", "start", "intro")} | {"intro": s["intro"]}
        for s in (stories or STORIES).values()
    ]


def node_public(story_id, node_id, stories=None):
    story = (stories or STORIES).get(story_id)
    if not story:
        return None
    node = story["nodes"].get(node_id)
    if not node:
        return None
    if node.get("end"):
        return {"id": node_id, **node}
    return {
        "id": node_id,
        "title": node["title"],
        "text": node["text"],
        "choices": [{"label": c["label"]} for c in node["choices"]],
    }
