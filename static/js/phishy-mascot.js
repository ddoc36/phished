'use strict';
/* Phishy, la mascotte parlante: fumetto con effetto macchina da scrivere, bocca animata,
   bocca che si muove mentre parla, occhi che seguono il puntatore, menu di interazioni, quiz lampo,
   termini a caso dal glossario e commenti automatici. */

const phishy = { open: false, hideT: null, typeT: null, typing: false, active: false,
  last: Date.now(), pokes: [], seen: new Set(), streak: 0, context: null };

const B_TIPS = [
  tr('Leggi gli indirizzi da destra a sinistra, fino alla prima barra: lì c\'è il proprietario vero.'),
  tr('Se un messaggio ti mette fretta, fermati: la fretta è l\'arma preferita dei truffatori.'),
  tr('Nessuna banca ti chiede PIN, password o codici OTP, né per telefono né per messaggio.'),
  tr('Il lucchetto nel browser non vuol dire che il sito sia sicuro, solo che la connessione è cifrata.'),
  tr('Un PASS su SPF, DKIM e DMARC non basta: l\'attaccante può avere un dominio suo con tutti i controlli a posto.'),
  tr('Per verificare una richiesta insolita usa un altro canale: richiama tu a un numero che già conosci.'),
  tr('Un allegato conta per l\'ultima estensione: fattura.pdf.html è una pagina web, non un PDF.'),
  tr('Diffida di un QR code incollato sopra un altro: potrebbe essere un adesivo messo da un truffatore.'),
  tr('Se hai cliccato, non vergognarti: cambia subito la password dal sito ufficiale e avvisa chi di dovere.'),
  tr('Le passkey funzionano solo sul sito vero, quindi sono ottime contro le pagine false.'),
  tr('Un password manager non compila i campi su un sito falso: se non propone nulla, controlla il dominio.'),
  tr('Non condividere mai i codici di verifica che ricevi, nemmeno con un amico: servono per entrare nel tuo account.'),
];
const B_JOKES = [
  tr('Qual è la password preferita dei pesci? Abbocca123. 🐟'),
  tr('Il phisher manda mille email e ne aspetta una. Altro che pazienza: è un pescatore!'),
  tr('Perché i bot non cadono nel phishing? Hanno già troppi link nel loro codice. 🤖'),
  tr('Il mio firewall è così bravo che ha bloccato anche me. Dice che era un tentativo sospetto di simpatia.'),
  tr('Cosa dice un\'email di phishing a una vera? "Sembri proprio come me!" E la vera: "Sì, ma io non ti chiedo la password."'),
  tr('Quanti hacker servono per cambiare una lampadina? Nessuno: ti scrivono che si è già fulminata e ti chiedono la carta per ripararla.'),
];
const B_QUIZ = [
  { q: tr('Se il lucchetto del browser è chiuso, il sito è sicuro.'), a: false, why: tr('Il lucchetto indica solo che la connessione è cifrata. Anche i siti di phishing possono averlo.') },
  { q: tr('Una banca può chiederti il codice OTP al telefono.'), a: false, why: tr('Mai: chi ti chiede un OTP sta cercando di entrare nel tuo conto.') },
  { q: tr('Un\'email con SPF, DKIM e DMARC PASS può essere comunque phishing.'), a: true, why: tr('Sì: i controlli verificano il dominio dichiarato, non le sue intenzioni.') },
  { q: tr('In https://login.banca.com.verifica.net il dominio vero è banca.com.'), a: false, why: tr('Il dominio vero è verifica.net: tutto ciò che sta a sinistra è solo un sottodominio.') },
  { q: tr('Un allegato chiamato fattura.pdf.html è un PDF.'), a: false, why: tr('Conta l\'ultima estensione: è una pagina web e può eseguire codice nel browser.') },
  { q: tr('Segnalare un phishing quando non hai cliccato è inutile.'), a: false, why: tr('Segnalare protegge gli altri: il tuo avviso può bloccare la campagna per tutti.') },
  { q: tr('Le passkey funzionano anche su un sito falso.'), a: false, why: tr('Sono legate al sito vero: su una pagina falsa semplicemente non funzionano.') },
  { q: tr('Il numero mostrato durante una chiamata può essere falsificato.'), a: true, why: tr('Si chiama spoofing: per questo conviene riagganciare e richiamare tu.') },
  { q: tr('Se un collega ti manda un link strano, è sicuramente sicuro.'), a: false, why: tr('L\'account del collega potrebbe essere stato rubato: verifica con un altro canale.') },
  { q: tr('Una cifra piccola da pagare, tipo 1,99 €, può essere un trucco per rubare la carta.'), a: true, why: tr('La cifra bassa abbassa la guardia, ma la pagina raccoglie i dati completi della carta.') },
  { q: tr('Un QR code nasconde l\'indirizzo finché non lo scansioni.'), a: true, why: tr('Per questo conviene controllare l\'indirizzo che il telefono mostra prima di aprirlo.') },
  { q: tr('Dopo aver inserito la password su un sito falso, cambiarla subito è una buona prima mossa.'), a: true, why: tr('Sì, da un sito aperto da te, e poi avvisa il reparto IT.') },
];
const B_GREET = {
  home: tr('Benvenuto in Phished! Qui impari a non farti pescare. Prova il tutorial o gioca una sfida. Toccami quando vuoi un consiglio.'),
  play: tr('Scegli una missione. Se è la tua prima volta, il tutorial ti guida passo passo.'),
  links: tr('Qui alleni l\'occhio sui link: trova il dominio vero, poi dimmi se è una trappola.'),
  stories: tr('Queste storie ti mettono nei guai veri. Ogni scelta ha una conseguenza!'),
  academy: tr('Lezioni brevi e quiz. Completane quattro e ottieni il badge Secchione.'),
  glossary: tr('Cerca qualsiasi parola: la spiego con esempi. Prova anche le flashcard!'),
  profile: tr('Questi sono i tuoi progressi. Salvali con il codice qui sotto per non perderli mai.'),
};
const B_HELP = {
  home: tr('Da qui puoi iniziare il tutorial, giocare la sfida quotidiana o esplorare il glossario.'),
  play: tr('Scegli una missione. Il turno in ufficio è come una vera casella di posta, la sfida quotidiana cambia ogni giorno.'),
  links: tr('Tocca il pezzo dell\'indirizzo che decide chi controlla il sito: di solito sono le ultime due parole prima della prima barra.'),
  stories: tr('Scegli una storia e decidi cosa fare. Non esiste una risposta unica: conta il metodo.'),
  academy: tr('Leggi le carte una alla volta e poi rispondi al quiz. Per superarlo bastano due risposte su tre.'),
  glossary: tr('Usa la ricerca o i filtri. Apri una scheda per leggere spiegazione, esempio e come riconoscerlo.'),
  profile: tr('Qui trovi livello, badge e il tuo codice di salvataggio. Puoi anche scaricare il file dei progressi.'),
};
const B_CHANNEL_HELP = {
  email: tr('Parti dal mittente: tocca la riga per vedere l\'indirizzo e guarda cosa c\'è dopo la chiocciola. Poi tocca i link per vedere dove portano.'),
  sms: tr('Guarda il mittente e cosa chiede. Un numero privato che si finge un\'azienda, una cifra piccola da pagare o un numero da richiamare sono campanelli d\'allarme.'),
  whatsapp: tr('Chiediti: il numero è in rubrica? Mi chiede soldi, codici o un link inatteso? Tocca il link per vedere dove porta.'),
  call: tr('Nessuna banca o ufficio ti chiede codici, password o pagamenti strani a voce. Il numero mostrato si può falsificare.'),
  qr: tr('Guarda se il codice è un adesivo sopra un altro o un supporto stampato dal locale. Poi guarda dove porta davvero.'),
};

const bpick = (a) => a[Math.floor(Math.random() * a.length)];
const bpref = (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } };
const bsetPref = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* ignora */ } };
const bplain = (t) => t.replace(/[\u{1F000}-\u{1FFFF}☀-➿️‍]/gu, '').replace(/\s+/g, ' ').trim();


/* ---------- interfaccia ---------- */
const phishyDock = h('div', { id: 'phishy-dock' },
  h('div', { class: 'phishy-bubble', id: 'phishy-bubble', hidden: true, role: 'status', 'aria-live': 'polite' },
    h('button', { class: 'phishy-x', type: 'button', 'aria-label': tr('Chiudi il fumetto'), onclick: () => phishyHide() }, '✕'),
    h('small', { class: 'phishy-label mono', id: 'phishy-label', hidden: true }),
    h('div', { id: 'phishy-text' }),
    h('div', { class: 'phishy-actions', id: 'phishy-actions', hidden: true })),
  h('button', { class: 'phishy-btn', id: 'phishy-btn', type: 'button', 'aria-label': tr('Parla con Phishy'), title: tr('Parla con Phishy'), onclick: onMascotClick },
    h('span', { id: 'phishy-face', html: phishySVG('happy') })));
document.body.append(phishyDock);

function setTalking() { $('#phishy-face').classList.toggle('talking', phishy.typing); }
function setMood() { /* Phishy resta sempre uguale: nessun cambio di faccia */ }

/* ---------- parlare ---------- */
function phishySay(text, mood, opts) {
  mood = mood || 'happy'; opts = opts || {};
  clearTimeout(phishy.hideT); clearInterval(phishy.typeT);
  const bubble = $('#phishy-bubble'), txt = $('#phishy-text'), act = $('#phishy-actions'), lab = $('#phishy-label');
  setMood(mood);
  bubble.hidden = false; bubble.classList.remove('pop'); void bubble.offsetWidth; bubble.classList.add('pop');
  lab.textContent = opts.label || ''; lab.hidden = !opts.label;
  const actions = opts.actions || [];
  act.replaceChildren(...actions.map(([label, fn]) => h('button', { class: 'chip', type: 'button', onclick: fn }, label)));
  act.hidden = !actions.length;
  phishy.open = !!opts.menu;
  const chars = Array.from(text); let i = 0;
  txt.textContent = ''; phishy.typing = true; setTalking();
  phishy.typeT = setInterval(() => {
    i += 2; txt.textContent = chars.slice(0, i).join('');
    if (i >= chars.length) { clearInterval(phishy.typeT); txt.textContent = text; phishy.typing = false; setTalking(); }
  }, 24);
  phishy.last = Date.now();
  if (!opts.pin && !actions.length) phishy.hideT = setTimeout(phishyHide, Math.max(6500, text.length * 80));
}
function phishyHide() {
  clearTimeout(phishy.hideT); clearInterval(phishy.typeT);
  phishy.typing = false; phishy.open = false; $('#phishy-bubble').hidden = true;
}

/* ---------- interazioni ---------- */
function onMascotClick() {
  phishy.active = true;
  const now = Date.now();
  phishy.pokes = phishy.pokes.filter((t) => now - t < 2500).concat(now);
  if (phishy.pokes.length >= 5) {
    phishy.pokes = [];
    const f = $('#phishy-face'); f.classList.add('spin'); setTimeout(() => f.classList.remove('spin'), 900);
    phishySay(bpick([tr('Ehi, piano! Mi gira la testa! 😵'), tr('Basta solletico, sono un robot serio!'), tr('Ahia! Se continui ti faccio un quiz a sorpresa!')]), 'alert');
    return;
  }
  if (!$('#phishy-bubble').hidden && phishy.open) { phishyHide(); return; }
  phishyMenu();
}
function phishyTalk() { phishy.active = true; phishyMenu(); }

function phishyMenu() {
  phishySay(bpick([tr('Eccomi! Cosa facciamo?'), tr('Dimmi, come posso aiutarti?'), tr('Sono qui! Un consiglio o un quiz?')]), 'happy', {
    pin: true, menu: true,
    actions: [
      [tr('🆘 Aiutami qui'), helpHere], [tr('💡 Consiglio'), actionTip], [tr('🎯 Quiz lampo'), quickQuiz],
      [tr('📖 Termine a caso'), randomTerm], [tr('😄 Barzelletta'), actionJoke],
      [(typeof music !== 'undefined' && music.on) ? tr('🎵 Musica: sì') : tr('🎵 Musica: no'), toggleMusic],
    ],
  });
}
const back = [tr('⬅ Menu'), phishyMenu];

function actionTip() { phishySay(bpick(B_TIPS), 'thinking', { actions: [[tr('💡 Un altro'), actionTip], back] }); }
function actionJoke() { phishySay(bpick(B_JOKES), 'celebrate', { actions: [[tr('😄 Un\'altra'), actionJoke], back] }); }

function helpHere() {
  const route = (location.hash || '#/home').split('/')[1] || 'home';
  const c = phishy.context && phishy.context();
  phishySay(c ? c.text : (B_HELP[route] || B_HELP.home), c ? c.mood : 'detective', { actions: [back] });
}

function quickQuiz() {
  const q = bpick(B_QUIZ);
  phishySay(tr('Quiz lampo! Vero o falso? ') + q.q, 'thinking', { actions: [[tr('✅ Vero'), () => answerQuick(q, true)], [tr('❌ Falso'), () => answerQuick(q, false)]] });
}
function answerQuick(q, v) {
  const ok = q.a === v;
  phishy.streak = ok ? phishy.streak + 1 : 0;
  if (ok) confetti(phishy.streak >= 3 ? 70 : 30);
  phishySay((ok ? tr('Esatto! ') : tr('Mmm, no. ')) + q.why + (phishy.streak >= 2 ? tr(' Serie di {n}! 🔥', { n: phishy.streak }) : ''), ok ? 'celebrate' : 'alert',
    { actions: [[tr('🎯 Un altro'), quickQuiz], back] });
}

async function randomTerm() {
  try {
    if (!gl.data) gl.data = await api('/api/glossary');
    const t = bpick(gl.data.terms);
    phishySay(`${t.term}. ${t.short}`, 'thinking', { actions: [[tr('📖 Apri nel glossario'), () => { phishyHide(); openTerm(t.term); }], [tr('🎲 Un altro'), randomTerm], back] });
  } catch (e) { phishySay(tr('Non riesco a leggere il glossario in questo momento. Riprova tra poco.'), 'alert', { actions: [back] }); }
}

function toggleMusic() {
  const on = music.toggle();
  phishySay(on ? tr('Musica accesa! Buon coding e buon allenamento. 🎧') : tr('Musica spenta.'), 'celebrate', { actions: [back] });
}

/* ---------- occhi, commenti automatici, rotte ---------- */
document.addEventListener('pointermove', (e) => {
  const f = $('#phishy-face'), r = f.getBoundingClientRect();
  const dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 280);
  f.style.setProperty('--lx', (dx / d * 2.6 * k).toFixed(2)); f.style.setProperty('--ly', (dy / d * 2.2 * k).toFixed(2));
}, { passive: true });
['pointerdown', 'keydown'].forEach((ev) => addEventListener(ev, () => { phishy.active = true; phishy.last = Date.now(); }, { passive: true }));

setInterval(() => {   // se resti fermo a lungo, Phishy ti dà un consiglio (solo scritto)
  if (!document.hidden && Date.now() - phishy.last > 70000 && $('#phishy-bubble').hidden) phishySay(bpick(B_TIPS), 'thinking');
}, 20000);

function phishyOnRoute(name) {
  phishy.context = null;
  if (phishy.seen.has(name) || !B_GREET[name]) return;
  phishy.seen.add(name);
  const first = phishy.seen.size === 1 && !bpref('ph-visited', '');
  bsetPref('ph-visited', '1');
  setTimeout(() => { if ($('#phishy-bubble').hidden || phishy.seen.size === 1) phishySay((first ? tr('Ciao, sono Phishy, il tuo co-pilota! ') : (name === 'home' && RANK && RANK.player ? tr('Ciao {name}! ', { name: RANK.player }) : '')) + B_GREET[name], 'happy'); }, 600);
}
