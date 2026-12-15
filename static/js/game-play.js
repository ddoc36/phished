'use strict';
/* Arena di gioco: tutorial, allenamento, multicanale, turno in ufficio e sfida quotidiana. */

const play = {
  mode: null, diff: 'Mixed', source: 'mix', channel: 'all', seen: [],
  s: null, answered: false, hinted: false,
  hud: { score: 0, streak: 0 }, shift: null, tut: -1, ui: {},
};

const TUT_STEPS = [
  { mood: 'detective', label: tr('Passo 1 · Il mittente'), target: 'sender-row', next: tr('Avanti: il link →'),
    text: tr("Guarda l'indirizzo evidenziato: security@paypa1-account-update.com. Vedi 'paypa1'? C'è il numero 1 al posto della lettera l!") },
  { mood: 'thinking', label: tr('Passo 2 · Il link'), target: 'case-canvas',
    text: tr("Ora tocca il pulsante blu dentro la mail: vedrai dove porta davvero, senza rischi. Leggi il dominio fino alla prima barra.") },
  { mood: 'alert', label: tr('Passo 3 · Il verdetto'), target: 'verdict-box',
    text: tr("Dominio sbagliato e link HTTP non cifrato: tocca il pulsante rosso PHISHING per concludere l'addestramento!") },
];

const resetRun = () => { play.hud = { score: 0, streak: 0 }; api('/api/run/reset', {}).catch(() => {}); };

VIEWS.play = () => playMenu();

/* ---------- menu missioni ---------- */
function chips(options, current, onPick) {
  const wrap = h('div', { class: 'row' });
  options.forEach(([val, label]) => {
    const b = h('button', { class: 'chip' + (val === current ? ' on' : ''), type: 'button', onclick: () => {
      onPick(val); wrap.querySelectorAll('.chip').forEach((c) => c.classList.remove('on')); b.classList.add('on');
    } }, label);
    wrap.append(b);
  });
  return wrap;
}

function modeCard(ico, title, desc, meta, onclick, feature) {
  return h('button', { class: 'card card-btn tile' + (feature ? ' feature' : ''), type: 'button', onclick },
    h('span', { class: 'ico' }, ico), h('h3', {}, title), h('p', {}, desc),
    h('span', { class: 'meta' }, h('span', { class: 'pill sky' }, meta), h('span', { class: 'go' }, tr('Inizia →'))));
}

function playMenu() {
  play.mode = null; play.s = null; phishy.context = null;
  const tutDone = typeof META !== 'undefined' && META && META.tutorial;
  const review = modeCard('🔁', tr('Ripassa i tuoi errori'), tr('Rigioca i casi del catalogo in cui hai sbagliato. Quando li risolvi, escono dalla lista.'), tr('Calcolo…'), startReview);
  api('/api/meta').then((m) => {
    const pill = review.querySelector('.pill');
    if (pill) pill.textContent = m.mistakes ? tr('{n} da ripassare', { n: m.mistakes }) : tr('Nessun errore');
  }).catch(() => {});
  mount(
    pageHead(tr('Gioca'), tr('Come vuoi allenarti?'), tr('In ogni caso ricevi un messaggio: controlli mittente e link, poi scegli se è legittimo o phishing. Subito dopo scopri perché.')),
    h('section', {}, h('div', { class: 'section-head' }, h('h2', {}, tutDone ? tr('Ripassa le basi') : tr('Prima volta? Parti da qui')), h('p', {}, tr('Un caso guidato da Phishy, ci vogliono circa due minuti.'))),
      modeCard('🎓', tr('Tutorial con Phishy'), tr('Ti accompagna passo passo: guardi il mittente, tocchi il link e dai il verdetto.'), tutDone ? tr('Già fatto') : tr('Consigliato'), startTutorial, !tutDone)),
    h('section', {}, h('div', { class: 'section-head' }, h('h2', {}, tr('Scegli una modalità')), h('p', {}, tr('Tutte pescano dai 1000 casi del catalogo, dando la precedenza a quelli che non hai ancora visto.'))),
      h('div', { class: 'grid g2' },
        modeCard('🏢', tr('Turno in ufficio'), tr('Smista una casella di posta con 6 email, come in una giornata di lavoro.'), tr('6 email'), () => startShift(false)),
        modeCard('📅', tr('Sfida quotidiana'), tr('Cinque casi nuovi ogni giorno, uguali per tutti. Bonus XP e serie.'), META_DAILY(), () => startShift(true)),
        modeCard('🎯', tr('Allenamento libero'), tr('Un caso alla volta, a tuo ritmo. Ideale per fare pratica.'), tr('1000 casi'), () => startTraining('all')),
        modeCard('📱', tr('Altri canali'), tr('Allenati su SMS, WhatsApp, chiamate o QR code.'), tr('4 canali'), () => startTraining('multi')))),
    h('section', {}, h('div', { class: 'section-head' }, h('h2', {}, tr('Ripasso')), h('p', {}, tr('Impara dagli sbagli: ogni caso sbagliato torna finché non lo risolvi.'))), review),
    h('section', { class: 'card stack' },
      h('div', { class: 'section-head', style: { marginBottom: 0 } }, h('h3', {}, tr('Difficoltà')), h('p', {}, tr('Vale per tutte le modalità. Ogni risposta giusta vale 10 punti nei casi facili, 20 nei medi e 30 nei difficili.'))),
      chips([['Mixed', tr('Misto')], ['Rookie', `${DIFF_LABEL.Rookie} · 10 pt`], ['Analyst', `${DIFF_LABEL.Analyst} · 20 pt`], ['Expert', `${DIFF_LABEL.Expert} · ${DIFF_POINTS.Expert} pt`]], play.diff, (v) => { play.diff = v; })),
    h('p', { class: 'muted' }, tr('Cerchi una situazione più complessa? Prova le '), h('a', { href: '#/stories' }, tr('storie a bivi')), '.'));
}
const META_DAILY = () => (window.__daily_done ? tr('Completata oggi ✓') : tr('Nuova oggi'));

function startMode(mode) { play.mode = mode; play.seen = []; play.answered = false; resetRun(); }

/* "Ripassa i tuoi errori": ripropone i casi sbagliati finché non li risolvi */
async function startReview() {
  startMode('review');
  play.channel = 'all';
  await loadNext();
}

async function startTraining(kind) {
  startMode(kind === 'multi' ? 'channels' : 'training');
  if (kind === 'multi') {
    mount(pageHead(tr('Multicanale'), tr('Quale canale vuoi allenare?')),
      h('div', { class: 'grid g4' },
        ...[['all', '🎲', tr('Tutti i canali')], ['sms', '💬', 'SMS'], ['whatsapp', '🟢', 'WhatsApp'], ['call', '📞', tr('Chiamate')], ['qr', '🔳', 'QR code']].map(([v, ico, label]) =>
          h('button', { class: 'card card-btn tile', type: 'button', onclick: async () => { play.channel = v === 'all' ? 'multi' : v; await loadNext(); } },
            h('span', { class: 'ico' }, ico), h('h3', {}, label)))),
      h('button', { class: 'btn ghost back', type: 'button', onclick: playMenu }, tr('← Menu')));
    return;
  }
  play.channel = 'all';
  await loadNext();
}

async function loadNext() {
  const review = play.mode === 'review';
  const params = review ? { review: 1, last: play.s ? play.s.id : '' } : { difficulty: play.diff, channel: play.channel };
  let s;
  try { s = await api('/api/next?' + new URLSearchParams(params)); }
  catch (e) {
    if (!review) throw e;
    toast(tr('Non hai errori da ripassare: ottimo lavoro!'), 'good'); playMenu(); return;
  }
  play.seen.push(s.id);
  openCase(s);
}

/* ---------- tutorial ---------- */
async function startTutorial() {
  startMode('tutorial');
  const s = await api('/api/scenario/tutorial');
  play.tut = 0;
  openCase(s);
}

function applyTutStep(i) {
  const st = TUT_STEPS[i]; play.tut = i;
  document.querySelectorAll('.spot').forEach((e) => e.classList.remove('spot'));
  const t = document.getElementById(st.target); if (t) { t.classList.add('spot'); t.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); }
  say(st.mood, st.label, st.text);
  const bar = play.ui.tut; bar.hidden = false;
  bar.querySelector('.tut-count').textContent = tr('PASSO {i} DI {n}', { i: i + 1, n: TUT_STEPS.length });
  bar.querySelector('i').style.width = `${((i + 1) / TUT_STEPS.length) * 100}%`;
  const nb = bar.querySelector('button.next'); nb.hidden = !st.next; if (st.next) nb.textContent = st.next;
}
function tutHook(kind) {
  if (play.mode !== 'tutorial') return;
  if (kind === 'link' && play.tut <= 1) applyTutStep(2);
}
function endTutorialUI() {
  document.querySelectorAll('.spot').forEach((e) => e.classList.remove('spot'));
  if (play.ui.tut) play.ui.tut.hidden = true;
}

/* ---------- turno in ufficio / sfida quotidiana ---------- */
async function startShift(daily) {
  startMode(daily ? 'daily' : 'shift');
  const d = await api('/api/shift' + (daily ? '?daily=1' : `?n=6&difficulty=${play.diff}`));
  play.shift = { items: d.items, results: {}, health: 100, daily, finished: false };
  play.s = null;
  renderInbox();
}

function playScreenOrInbox() { if (play.s) renderCaseScreen(); else if (play.shift) renderInbox(); else playMenu(); }

function renderInbox() {
  const sh = play.shift, done = Object.keys(sh.results).length, total = sh.items.length;
  const all = done === total || sh.health <= 0;
  const rows = sh.items.map((it) => {
    const r = sh.results[it.id];
    return h('button', { class: 'mailrow' + (r ? ` done ${r.correct ? 'ok' : 'ko'}` : ''), type: 'button', disabled: !!r || all, onclick: () => openShiftItem(it.id) },
      h('div', { class: 'avatar' }, it.channel === 'email' ? initials(it.sender_name) : CH[it.channel].icon),
      h('div', { class: 'txt' }, h('b', {}, it.subject || it.sender_name), h('small', {}, `${it.sender_name} — ${it.preview}`)),
      h('div', { class: 'row', style: { gap: '6px' } }, r ? h('span', { class: `pill ${r.correct ? 'mint' : 'pink'}` }, r.correct ? tr('✓ corretto') : tr('✕ errato')) : h('span', { class: 'pill' }, it.time)));
  });
  const nodes = [
    h('div', { class: 'row', style: { justifyContent: 'space-between' } },
      h('button', { class: 'btn ghost small', type: 'button', onclick: playMenu }, tr('← Menu')),
      h('span', { class: 'pill sky' }, sh.daily ? tr('📅 Sfida quotidiana') : tr('🏢 Turno in ufficio'))),
    pageHead(sh.daily ? tr('Sfida del giorno') : tr('Turno in ufficio'), tr('Posta in arrivo'), tr('Apri ogni messaggio, analizzalo e segna se è legittimo o phishing. Un phishing non individuato fa scendere molto la sicurezza aziendale.')),
    h('div', { class: 'card stack', style: { gap: '8px' } },
      h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('b', {}, tr('🏢 Sicurezza aziendale')), h('span', { class: 'mono' }, `${Math.max(0, sh.health)}%`)),
      h('div', { class: 'bar' + (sh.health < 50 ? ' danger' : '') }, h('i', { style: { width: `${Math.max(0, sh.health)}%` } })),
      h('small', { class: 'muted' }, tr('{done} di {total} messaggi gestiti', { done, total }))),
    h('div', { class: 'inbox' }, rows),
  ];
  if (all) nodes.push(shiftSummary());
  mount(nodes);
  if (all && !sh.finished) finishShift();
}

function initials(name) { return (name || '?').split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0].toUpperCase()).join(''); }

function shiftSummary() {
  const sh = play.shift, res = Object.values(sh.results), ok = res.filter((r) => r.correct).length;
  const great = sh.health > 70, bad = sh.health <= 0;
  return h('div', { class: 'card pop stack', style: { borderColor: bad ? 'var(--pink)' : 'var(--mint)' } },
    h('div', { class: 'row' }, mascot(bad ? 'alert' : great ? 'celebrate' : 'happy', 'sm'),
      h('div', {}, h('h2', {}, bad ? tr("L'azienda è stata compromessa") : great ? tr('Turno concluso: ottimo lavoro!') : tr('Turno concluso')),
        h('p', { class: 'muted' }, tr('{ok} su {n} verdetti corretti · sicurezza finale {pct}%.', { ok, n: res.length, pct: Math.max(0, sh.health) })))),
    h('div', { id: 'shift-bonus' }, h('span', { class: 'muted' }, tr('Calcolo del bonus…'))),
    h('div', { class: 'row' },
      h('button', { class: 'btn', type: 'button', onclick: () => startShift(sh.daily && false) }, tr('🔁 Nuovo turno')),
      h('button', { class: 'btn ghost', type: 'button', onclick: playMenu }, tr('Menu'))));
}

async function finishShift() {
  const sh = play.shift; sh.finished = true;
  const res = Object.values(sh.results), ok = res.filter((r) => r.correct).length;
  try {
    const d = await api('/api/shift/finish', { daily: sh.daily, correct: ok, total: res.length });
    setRank(d.rank); announceBadges(d.new_badges);
    const box = document.getElementById('shift-bonus');
    if (box) box.replaceChildren(d.already ? h('span', { class: 'muted' }, tr("Hai già completato la sfida di oggi: bonus già incassato."))
      : d.bonus ? h('span', { class: 'pill sun' }, `+${d.bonus} XP bonus${d.streak ? tr(' · serie di {n} giorni 🔥', { n: d.streak }) : ''}`) : h('span', { class: 'muted' }, tr('Completa tutti i casi correttamente per un bonus XP.')));
    if (sh.daily && !d.already) window.__daily_done = true;
    if (ok === res.length) confetti();
  } catch (e) { /* offline: nessun bonus */ }
}

async function openShiftItem(id) {
  const s = await api('/api/scenario/' + id);
  openCase(s);
}

/* ---------- apertura caso e schermata ---------- */
function openCase(s) {
  play.s = s; play.answered = false; play.hinted = false;
  phishy.context = () => {
    if (play.answered) return { mood: 'happy', text: tr('Hai già dato il verdetto: leggi le prove qui sotto e passa al prossimo caso.') };
    return { mood: 'detective', text: B_CHANNEL_HELP[s.channel] };
  };
  renderCaseScreen();
}

function firstLinkId(s) {
  const b = s.body.find((x) => x.link);
  return b ? b.link : 'l1';
}

function say(mood, label, text) {
  phishySay(text, mood, { label, pin: innerWidth > 900 && play.mode === 'tutorial' && play.tut >= 0 && !play.answered });
}

function renderCaseScreen() {
  const s = play.s, ui = play.ui = {};
  const inShift = play.mode === 'shift' || play.mode === 'daily';
  ui.xray = h('div', { hidden: true });
  ui.debrief = h('div', { hidden: true });
  ui.score = h('b', {}, String(play.hud.score)); ui.streak = h('b', {}, `${play.hud.streak} 🔥`);
  ui.tut = h('div', { class: 'stack', hidden: true, style: { gap: '8px', marginTop: '10px' } },
    h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('small', { class: 'mono tut-count' }), h('button', { class: 'chip', type: 'button', onclick: () => { endTutorialUI(); startTraining('all'); } }, tr('Salta'))),
    h('div', { class: 'bar' }, h('i', {})),
    h('button', { class: 'btn sky block next', type: 'button', onclick: () => applyTutStep(play.tut + 1) }, tr('Avanti')));
  ui.hint = h('button', { class: 'btn ghost small', type: 'button', hidden: play.mode === 'tutorial', onclick: askHint }, tr('💡 Indizio (punti dimezzati)'));
  ui.verdict = h('div', { class: 'card stack', id: 'verdict-box' },
    h('b', { class: 'mono muted', style: { textAlign: 'center', fontSize: '.75rem', letterSpacing: '.08em' } }, tr('DECIDI')),
    h('div', { class: 'verdicts' },
      h('button', { class: 'btn', id: 'btn-legit', type: 'button', onclick: () => verdict(false) }, tr('✅ LEGITTIMO')),
      h('button', { class: 'btn pink', id: 'btn-phish', type: 'button', onclick: () => verdict(true) }, tr('🚨 PHISHING'))));

  const top = h('div', { class: 'hud' },
    h('div', { class: 'row' },
      h('button', { class: 'btn ghost small', type: 'button', onclick: () => { endTutorialUI(); if (inShift) { play.s = null; renderInbox(); } else playMenu(); } }, inShift ? tr('← Posta') : tr('← Menu')),
      h('span', { class: 'pill sky' }, `${CH[s.channel].icon} ${CH[s.channel].label}`),
      h('span', { class: 'pill' }, s.id === 'tutorial' ? tr('TUTORIAL') : `${DIFF_LABEL[s.difficulty]} · ${DIFF_POINTS[s.difficulty]} pt`.toUpperCase()),
      s.no ? h('span', { class: 'pill', title: tr('Numero del caso nel catalogo') }, tr('Caso {no} di {total}', { no: s.no, total: s.total })) : null),
    h('div', { class: 'row' },
      h('span', { class: 'hud-pill' }, h('small', {}, tr('Punti')), ui.score),
      h('span', { class: 'hud-pill' }, h('small', {}, tr('Serie')), ui.streak),
      play.shift && inShift ? h('span', { class: 'hud-pill' }, h('small', {}, tr('Azienda')), h('b', {}, `${Math.max(0, play.shift.health)}%`)) : null));

  const aside = h('div', { class: 'aside' },
    h('div', { class: 'card coach' }, h('div', { class: 'coach-top' }, mascot('detective'),
      h('div', {}, h('b', {}, tr('Phishy ')), h('span', { class: 'pill sky' }, play.mode === 'tutorial' ? tr('GUIDA') : tr('CO-PILOTA')), h('div', {}, h('small', { class: 'mono muted' }, tr('Toccami per parlare')))), h('span', { style: { marginLeft: 'auto' } }, ui.hint)), ui.tut),
    ui.verdict);

  mount(top, h('div', { class: 'play-grid' }, h('div', {}, renderCase(s), ui.xray, ui.debrief), aside));
  say('happy', tr('Analisi in corso'), s.channel === 'email' ? tr("Tocca il mittente per vedere l'indirizzo e tocca i link per vedere dove portano. Poi decidi.") : tr('Non fidarti del nome mostrato: guarda il numero e tocca i link per vedere dove portano.'));
  if (play.mode === 'tutorial') applyTutStep(play.tut < 0 ? 0 : play.tut);
}

/* ---------- rendering dei canali ---------- */
function renderCase(s) {
  if (s.channel === 'email') return emailCard(s);
  if (s.channel === 'sms' || s.channel === 'whatsapp') return chatCard(s);
  if (s.channel === 'call') return callCard(s);
  return qrCard(s);
}

function blockNode(b, ctx) {
  if (b.type === 'p') return h('p', {}, b.text);
  if (b.type === 'cta') return h('button', { class: 'ctabtn', type: 'button', onclick: () => inspect('link', b.link) }, `${b.label} ↗`);
  if (b.type === 'link') return h('button', { class: (ctx === 'mail' ? 'linktok' : 'linkbtn') + (b.small ? ' small' : ''), type: 'button', onclick: () => inspect('link', b.link) }, b.label);
  if (b.type === 'kv') return h('dl', { class: 'mailkv' }, ...b.rows.flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v)]));
  if (b.type === 'sig') return h('p', { class: 'mailsig' }, ...b.text.split('\n').flatMap((t, i) => (i ? [h('br'), t] : [t])));
  if (b.type === 'small') return h('p', { class: 'mailfoot' }, b.text);
  return null;
}

function emailCard(s) {
  const rows = s.body.map((b) => blockNode(b, 'mail'));
  return h('article', { class: 'card mail' },
    h('div', { class: 'strip' },
      h('span', { class: 'pill' }, tr('Ricevuta alle {time}', { time: s.time }))),
    h('div', { class: 'envelope' },
      h('h2', {}, s.subject),
      h('div', { class: 'sender', id: 'sender-row' }, h('div', { class: 'avatar' }, initials(s.sender_name)),
        h('div', { style: { minWidth: 0 } }, h('small', { class: 'muted' }, tr('Da')),
          h('div', { class: 'row', style: { gap: '6px' } }, h('b', {}, s.sender_name), h('span', { class: 'addr' }, `<${s.sender_addr}>`))))),
    h('div', { class: 'canvas', id: 'case-canvas' }, rows,
      s.attachment ? h('button', { class: 'attach', type: 'button', onclick: () => inspect('attachment') }, h('span', {}, '📎'), h('span', {}, h('b', {}, s.attachment.filename), h('small', {}, tr('{size} · tocca per vedere i dettagli', { size: s.attachment.size })))) : null));
}

function chatCard(s) {
  const kids = [h('div', { class: 'stamp' }, tr('Oggi · {time}', { time: s.time }))];
  s.body.forEach((b) => {
    if (b.type === 'p') kids.push(h('div', { class: 'msg' }, b.text));
    else if (b.type === 'line') kids.push(h('div', { class: 'msg' }, b.text));
    else if (b.type === 'link') kids.push(h('div', { class: 'msg' }, h('button', { class: 'linkbtn', type: 'button', onclick: () => inspect('link', b.link) }, b.label)));
  });
  return h('article', { class: `phone ${s.channel}` },
    h('div', { class: 'phone-top', id: 'sender-row' }, h('div', { class: 'avatar' }, s.channel === 'sms' ? '💬' : '🟢'),
      h('div', { class: 'who' }, h('b', {}, s.sender_name), h('small', {}, s.sender_addr))),
    h('div', { class: 'thread', id: 'case-canvas' }, kids));
}

function callCard(s) {
  return h('article', { class: 'callscreen' },
    h('div', { class: 'avatar' }, '📞'), h('h2', {}, s.sender_name), h('div', { class: 'num' }, s.sender_addr), h('small', { class: 'mono' }, tr('Chiamata in arrivo · {time}', { time: s.time })),
    h('div', { id: 'case-canvas', class: 'stack', style: { gap: '8px', marginTop: '10px' } }, s.body.filter((b) => b.type === 'line').map((b) => h('div', { class: 'speech' }, `🗣️ ${b.text}`))));
}

function qrSVG(seed) {
  let x = 2463534242; for (const ch of seed) x = (x * 31 + ch.charCodeAt(0)) >>> 0;
  const rnd = () => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; };
  const n = 21, finder = (r, c) => (r < 8 && c < 8) || (r < 8 && c > 12) || (r > 12 && c < 8);
  let out = '';
  const ring = (ox, oy) => { out += `<rect x="${ox}" y="${oy}" width="7" height="7"/><rect x="${ox + 1}" y="${oy + 1}" width="5" height="5" fill="#fff"/><rect x="${ox + 2}" y="${oy + 2}" width="3" height="3"/>`; };
  ring(0, 0); ring(14, 0); ring(0, 14);
  for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) if (!finder(r, c) && rnd() > .5) out += `<rect x="${c}" y="${r}" width="1" height="1"/>`;
  return `<svg class="qr" viewBox="-1 -1 23 23" fill="#1f1b3a" aria-label="${tr('Codice QR')}">${out}</svg>`;
}

function qrCard(s) {
  const link = s.body.find((b) => b.type === 'qr');
  return h('article', { class: 'poster', id: 'sender-row' },
    h('span', { class: 'pill', style: { background: '#e8e5f7', color: '#1f1b3a' } }, `${s.sender_name} · ${s.sender_addr}`),
    h('div', { id: 'case-canvas', class: 'stack', style: { alignItems: 'center' } }, s.body.filter((b) => b.type === 'p').map((b) => h('p', {}, b.text)),
      h('div', { html: qrSVG(s.id) })),
    h('div', { class: 'row', style: { justifyContent: 'center' } },
      h('button', { class: 'ctabtn', type: 'button', onclick: () => inspect('link', link ? link.link : 'l1') }, `📷 ${link ? link.label : 'Scansiona'}`)));
}

/* ---------- mittente e link: si mostrano semplicemente al tocco ---------- */
async function inspect(kind, ref) {
  const s = play.s; if (!s) return;
  let d;
  try { d = await api(`/api/inspect/${s.id}/${kind}` + (ref ? `?ref=${encodeURIComponent(ref)}` : '')); }
  catch (e) { toast(tr('Non disponibile per questo caso'), 'warn'); return; }
  showReveal(kind, d);
  if (play.mode === 'tutorial') tutHook(kind);
}

function showReveal(kind, d) {
  const el = play.ui.xray; el.hidden = false;
  let title, body;
  if (kind === 'attachment') {
    title = tr('📎 Allegato');
    body = h('div', { class: 'url' }, `${d.filename} (${d.type})`);
  } else {
    title = tr('🔗 Il link porta a');
    body = h('div', { class: 'url' }, d.url);
  }
  el.replaceChildren(h('div', { class: 'card xray pop', style: { marginTop: '0' } },
    h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('b', { class: 'mono' }, title), h('button', { class: 'chip', type: 'button', onclick: () => { el.hidden = true; } }, '✕')), body));
  el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

async function askHint() {
  if (play.answered || !play.s) return;
  try {
    const d = await api('/api/hint/' + play.s.id);
    play.hinted = true; say('thinking', tr('Indizio di Phishy'), d.hint); ui_hintUsed();
  } catch (e) { toast(tr('Indizio non disponibile'), 'warn'); }
}
const ui_hintUsed = () => { if (play.ui.hint) { play.ui.hint.textContent = tr('💡 Indizio usato'); play.ui.hint.disabled = true; } };

/* ---------- verdetto e debrief ---------- */
async function verdict(saysPhish) {
  if (play.answered) return; play.answered = true;
  document.querySelectorAll('#verdict-box .btn').forEach((b) => { b.disabled = true; });
  let res;
  try { res = await api('/api/answer', { id: play.s.id, verdict: saysPhish ? 'phish' : 'legit', mode: play.mode, hinted: play.hinted }); }
  catch (e) { play.answered = false; document.querySelectorAll('#verdict-box .btn').forEach((b) => { b.disabled = false; }); toast(tr('Connessione persa, riprova'), 'warn'); return; }
  afterAnswer(res);
}

function afterAnswer(res) {
  const s = play.s;
  setRank(res.rank); announceBadges(res.new_badges);
  if (res.tutorial) { endTutorialUI(); } else {
    play.hud.score = res.run_score; play.hud.streak = res.streak;
    play.ui.score.textContent = String(res.run_score); play.ui.streak.textContent = `${res.streak} 🔥`;
  }
  if (play.shift && (play.mode === 'shift' || play.mode === 'daily')) {
    play.shift.results[s.id] = { correct: res.correct, impact: res.impact };
    play.shift.health = Math.max(0, Math.min(100, play.shift.health + res.impact));
  }
  if (res.correct) { confetti(res.streak >= 3 ? 140 : 70); say('celebrate', res.tutorial ? tr('Tutorial completato! 🎉') : tr('Serie x{n} 🔥', { n: res.streak }), res.is_phishing ? tr("Ottima intuizione: hai fermato quella trappola!") : tr('Giusto: era un messaggio autentico. Evitare i falsi allarmi conta quanto prendere i phishing.')); }
  else say('alert', tr('Questa è andata storta'), res.is_phishing ? tr("Quel phishing è passato: guarda le prove qui sotto e rifai il percorso.") : tr('Falso allarme: il messaggio era autentico. Vedi perché nelle prove.'));
  renderDebrief(res);
}

function renderDebrief(res) {
  const s = play.s, el = play.ui.debrief; el.hidden = false;
  const inShift = play.mode === 'shift' || play.mode === 'daily';
  const who = res.rank && res.rank.player;
  const head = who
    ? (res.correct ? (res.is_phishing ? tr('Bel colpo, {name}! Phishing fermato', { name: who }) : tr('Giusto, {name}! Messaggio sicuro', { name: who }))
      : (res.is_phishing ? tr('Mancato, {name}! Era phishing', { name: who }) : tr('Falso allarme, {name}! Era sicuro', { name: who })))
    : (res.correct ? (res.is_phishing ? tr('Bel colpo! Phishing fermato') : tr('Giusto! Messaggio sicuro')) : (res.is_phishing ? tr('Mancato! Era phishing') : tr('Falso allarme! Era sicuro')));
  const pts = res.tutorial ? `+${res.delta} XP` : `${res.delta > 0 ? '+' : ''}${res.delta} PT`;
  const sub = res.tutorial ? tr('Hai completato il tutorial. Adesso tocca ai casi veri!')
    : res.correct ? [res.streak_bonus ? tr('+{n} bonus serie', { n: res.streak_bonus }) : null].filter(Boolean).join(' · ') || tr('Verdetto pulito, continua così.')
      : tr('Rivedi le prove per allenare l\'occhio.');
  const ev = res.evidence, evItems = [];
  (ev.links || []).forEach((l) => evItems.push(h('div', { class: 'ev-item' }, `🔗 ${l.url}`), h('small', { class: 'muted' }, l.hint)));
  if (ev.attachment) evItems.push(h('div', { class: 'ev-item' }, `📎 ${ev.attachment.filename}`), h('small', { class: 'muted' }, ev.attachment.hint));
  if (ev.origin) evItems.push(h('div', { class: 'ev-item' }, `🕵️ ${ev.origin}`));
  const r = res.rank;
  const nextBtn = res.tutorial ? h('button', { class: 'btn', type: 'button', onclick: () => startTraining('all') }, tr('Inizia a giocare →'))
    : inShift ? h('button', { class: 'btn', type: 'button', onclick: () => { play.s = null; renderInbox(); } }, tr('Torna alla posta →'))
      : h('button', { class: 'btn', type: 'button', onclick: () => loadNext() }, tr('Prossimo caso →'));
  el.replaceChildren(h('section', { class: `card debrief ${res.correct ? 'good' : 'bad'} pop` },
    h('div', { class: 'debrief-head' },
      h('div', { class: 'row' }, h('div', { class: 'badge-ico' }, res.correct ? '✓' : '✕'), h('div', {}, h('h2', {}, head), h('small', { class: 'muted' }, sub))),
      h('span', { class: `pill ${res.correct ? 'mint' : 'pink'}`, style: { fontSize: '1rem' } }, pts)),
    h('div', { class: 'row' }, nextBtn),
    h('div', { class: 'labeled' }, h('small', {}, tr('Tecnica')), h('b', {}, res.technique)),
    h('div', {}, h('h3', { style: { marginBottom: '8px' } }, tr('Perché? Le prove')), h('ul', { class: 'why' }, res.why.map((w) => h('li', {}, h('span', {}, s.id && res.is_phishing ? '▸' : '✓'), h('span', {}, w))))),
    h('div', { class: 'tip' }, h('span', {}, '💡'), h('span', {}, h('b', {}, tr('Trucco da difensore: ')), res.tip)),
    evItems.length ? h('details', { class: 'ev' }, h('summary', {}, tr('Mostra tutte le prove tecniche')), evItems) : null,
    h('div', { class: 'stack', style: { gap: '4px' } },
      h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('small', { class: 'mono muted' }, tr('Livello: {name}', { name: r.name })), h('small', { class: 'mono muted' }, r.next_name ? `${r.xp} / ${r.next_min} XP` : tr('Livello massimo'))),
      h('div', { class: 'bar' }, h('i', { style: { width: `${Math.max(4, r.progress)}%` } })))));
  el.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
