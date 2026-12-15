'use strict';
/* Home, profilo, tema, installazione come app e avvio. */

const FACTS = [
  tr('Oltre 9 attacchi informatici su 10 partono da un messaggio di phishing.'),
  tr('Un lucchetto nel browser non significa che il sito sia onesto: indica solo che la connessione è cifrata.'),
  tr('Nessuna banca ti chiederà mai un codice OTP al telefono.'),
  tr('Leggi gli indirizzi da destra a sinistra fino alla prima barra: lì si nasconde il proprietario vero.'),
  tr("Un'email con SPF, DKIM e DMARC PASS può comunque essere phishing, se arriva da un dominio dell'attaccante."),
  tr("Una cifra piccola da pagare (1,99 €) serve a rubarti i dati completi della carta."),
  tr('Le passkey funzionano solo sul sito vero: sono la difesa più forte contro le pagine false.'),
  tr("Segnalare un phishing non è una figuraccia: protegge tutti i tuoi colleghi."),
];

let META = null;

VIEWS.home = async () => {
  META = await api('/api/meta');
  setRank(META.profile); window.__daily_done = META.daily_done;
  const fact = FACTS[Math.floor(Date.now() / 86400000) % FACTS.length];
  const first = !META.tutorial && !META.profile.answered;
  const card = (ico, title, desc, meta, hash, after) =>
    h('button', { class: 'card card-btn tile', type: 'button', onclick: () => go(hash, after) },
      h('span', { class: 'ico' }, ico), h('h3', {}, title), h('p', {}, desc),
      h('span', { class: 'meta' }, h('span', { class: 'pill sky' }, meta), h('span', { class: 'go' }, tr('Apri →'))));
  const p = META.profile;
  mount(
    META.name_asked ? null : nameCard('', { welcome: true, onDone: () => VIEWS.home() }),
    h('section', { class: 'card hero pop' },
      h('div', {}, h('span', { class: 'eyebrow' }, META.player ? tr('Ciao {name}!', { name: META.player }) : tr('Gioco educativo anti-phishing')),
        h('h1', {}, tr('Impara a riconoscere il '), h('span', {}, 'phishing'), tr(' giocando')),
        h('p', {}, tr('Ti mostriamo messaggi finti ma realistici: email, SMS, chiamate e QR code. Tu scopri se sono truffe e impari perché.')),
        h('div', { class: 'row' },
          first
            ? h('button', { class: 'btn', type: 'button', onclick: () => go('#/play', startTutorial) }, tr('Inizia dal tutorial (2 minuti)'))
            : h('button', { class: 'btn', type: 'button', onclick: () => go('#/play') }, tr('Continua a giocare')),
          h('button', { class: 'btn ghost', type: 'button', onclick: () => go('#/academy') }, tr('Preferisci studiare? Vai all\'Accademia'))),
        h('small', {}, first ? tr('Nessuna registrazione: i progressi si salvano da soli.') : tr('Sei {name} con {xp} XP.', { name: p.name, xp: p.xp }))),
      mascot('happy')),
    h('section', {}, h('div', { class: 'section-head' }, h('h2', {}, tr('Come funziona')), h('p', {}, tr('Ogni partita segue gli stessi tre passi.'))),
      h('ol', { class: 'steps' },
        h('li', {}, h('b', {}, tr('Leggi il messaggio')), h('span', {}, tr('Può essere un\'email, un SMS, un messaggio WhatsApp, una chiamata o un QR code.'))),
        h('li', {}, h('b', {}, tr('Controlla mittente e link')), h('span', {}, tr('Guarda chi scrive davvero e tocca i link per vedere dove portano.'))),
        h('li', {}, h('b', {}, tr('Decidi e scopri perché')), h('span', {}, tr('Scegli Legittimo o Phishing: poi ti spieghiamo gli indizi che c\'erano.'))))),
    h('section', { class: 'card daily' }, h('div', { class: 'didyou' , style: { padding: 0 } }, h('span', { style: { fontSize: '2rem' } }, '📅'), h('div', {}, h('h3', {}, tr('Sfida quotidiana')),
      h('p', { class: 'muted' }, META.daily_done ? tr('Completata oggi. Torna domani per un nuovo set di 5 casi.') : tr('Cinque casi nuovi ogni giorno, uguali per tutti. Bonus XP e serie.')))),
      h('button', { class: 'btn sun', type: 'button', disabled: META.daily_done, onclick: () => go('#/play', () => startShift(true)) }, META.daily_done ? tr('✓ Fatta') : tr('Inizia la sfida'))),
    h('section', {}, h('div', { class: 'section-head' }, h('h2', {}, tr('Allenati')), h('p', {}, tr('Metti alla prova l\'occhio su casi sempre nuovi.'))),
      h('div', { class: 'grid g3' },
        card('🎮', tr('Simulatore'), tr('Casella di posta, sfide e allenamento libero con 1000 casi realistici.'), tr('1000 casi'), '#/play'),
        card('📱', tr('Altri canali'), tr('SMS, WhatsApp, chiamate e QR code: il phishing non è solo email.'), tr('4 canali'), '#/play', () => startTraining('multi')),
        card('🔬', tr('Link Lab'), tr('Un link può sembrare perfetto e portarti altrove. Trova il dominio vero.'), tr('{n} esercizi', { n: META.links }), '#/links'),
        card('🎭', tr('Storie a bivi'), tr('Hai già cliccato? Scegli come reagire e scopri le conseguenze.'), tr('{n} storie', { n: META.stories }), '#/stories'))),
    h('section', {}, h('div', { class: 'section-head' }, h('h2', {}, tr('Impara')), h('p', {}, tr('Per capire le basi e il significato delle parole difficili.'))),
      h('div', { class: 'grid g2' },
        card('🎓', tr('Accademia'), tr('Lezioni brevi con quiz: dalle basi agli attacchi più avanzati.'), tr('{n} lezioni', { n: META.lessons }), '#/academy'),
        card('📖', tr('Glossario'), tr('Ogni termine spiegato in italiano semplice, con esempi e consigli.'), tr('{n} termini', { n: META.terms }), '#/glossary'))),
    h('section', { class: 'card summary' },
      h('div', {}, h('b', {}, `${p.icon || '🌱'} ${p.name}`), h('span', {}, tr('Livello'))),
      h('div', {}, h('b', {}, String(p.xp)), h('span', {}, 'XP')),
      h('div', {}, h('b', {}, META.daily_streak ? `${META.daily_streak} 🔥` : '0'), h('span', {}, tr('Giorni di fila'))),
      h('div', { class: 'bar', title: p.next_name ? tr('Mancano {xp} XP a {name}', { xp: p.next_min - p.xp, name: p.next_name }) : tr('Livello massimo') }, h('i', { style: { width: `${Math.max(3, p.progress || 0)}%` } }))),
    h('section', { class: 'card didyou' }, mascot('thinking', 'sm'), h('div', {}, h('span', { class: 'eyebrow' }, tr('Lo sapevi?')), h('p', { style: { fontWeight: 700 } }, fact))));
};
const statTile = (v, l) => h('div', { class: 'card stat' }, h('b', {}, String(v)), h('span', {}, l));

VIEWS.profile = async (arg) => {
  const p = await api('/api/profile'); setRank(p.rank);
  const r = p.rank, chNames = Object.keys(CH);
  const resetBtn = h('button', { class: 'btn ghost small', type: 'button', onclick: () => {
    resetBtn.replaceWith(h('div', { class: 'row' }, h('span', { class: 'muted' }, tr('Sicuro? Perderai tutti i progressi.')),
      h('button', { class: 'btn pink small', type: 'button', onclick: async () => { await api('/api/profile/reset', {}); toast(tr('Progressi azzerati')); VIEWS.profile(); } }, tr('Sì, azzera')),
      h('button', { class: 'btn ghost small', type: 'button', onclick: () => VIEWS.profile() }, tr('Annulla'))));
  } }, tr('Azzera i progressi'));
  mount(pageHead(tr('Profilo'), tr('La tua carriera'), tr('Progressi, precisione per canale, badge e livelli. Vengono salvati in automatico: in fondo alla pagina trovi il tuo codice di salvataggio.')),
    h('section', { class: 'card stack' }, h('div', { class: 'row' }, h('span', { style: { fontSize: '2.6rem' } }, r.icon || '🌱'),
      h('div', {}, h('h2', {}, r.name), h('p', { class: 'muted' }, `${r.xp} XP${r.next_name ? tr(' · prossimo livello: {name} a {xp} XP', { name: r.next_name, xp: r.next_min }) : tr(' · livello massimo raggiunto!')}`))),
      h('div', { class: 'bar' }, h('i', { style: { width: `${Math.max(3, r.progress)}%` } }))),
    h('div', { class: 'grid g4' }, statTile(p.answered, tr('Casi giocati')), statTile(p.accuracy == null ? '—' : `${p.accuracy}%`, tr('Precisione')), statTile(`${p.best_streak} 🔥`, tr('Serie migliore')), statTile(p.best_score, tr('Record punti'))),
    h('div', { class: 'grid g2' },
      h('section', { class: 'card stack' }, h('h3', {}, tr('Precisione per canale')), chNames.map((k) => {
        const [tot, ok] = p.by_channel[k] || [0, 0], pct = tot ? Math.round((ok / tot) * 100) : 0;
        return h('div', { class: 'stack', style: { gap: '4px' } }, h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', {}, `${CH[k].icon} ${CH[k].label}`), h('small', { class: 'mono muted' }, tot ? `${ok}/${tot} · ${pct}%` : tr('non ancora giocato'))), h('div', { class: 'bar' }, h('i', { style: { width: `${pct}%` } })));
      })),
      h('section', { class: 'card stack' }, h('h3', {}, tr('Percorso di apprendimento')),
        h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', {}, tr('🎓 Lezioni')), h('b', {}, `${p.lessons_done}/${p.lessons_total}`)),
        h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', {}, tr('🎭 Storie completate')), h('b', {}, `${Object.keys(p.stories).length}/${p.stories_total}`)),
        h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', {}, tr('🔬 Link risolti')), h('b', {}, `${p.links_correct}/${p.links_done}`)),
        h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', {}, tr('📅 Serie quotidiana')), h('b', {}, `${p.daily_streak} 🔥`)),
        h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', {}, tr('🗂️ Casi del catalogo visti')), h('b', {}, `${p.seen}/${p.catalog_total}`)))),
    h('section', { class: 'stack' }, h('h2', {}, `Badge (${p.badges.filter((b) => b.unlocked).length}/${p.badges.length})`),
      h('div', { class: 'grid g3' }, p.badges.map((b) => h('div', { class: 'card badge' + (b.unlocked ? '' : ' locked') }, h('div', { class: 'ico' }, b.icon), h('div', {}, h('b', {}, b.title), h('p', { class: 'muted', style: { fontSize: '.9rem' } }, b.desc)))))),
    h('section', { class: 'card stack' }, h('h3', {}, tr('Scala dei livelli')), p.ranks.map((x) => h('div', { class: 'rankrow' + (x.name === r.name ? ' on' : '') }, h('span', {}, `${x.icon || ''} ${x.name}`), h('span', { class: 'mono' }, `${x.min} XP`)))),
    nameCard(p.player), await saveCard(), settingsCard(),
    h('div', {}, resetBtn));
  if (arg === 'save') setTimeout(() => { const c = document.getElementById('save-card'); if (c) c.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 120);
};

/* ---------- tema, PWA, avvio ---------- */
(function boot() {
  const root = document.documentElement;
  try { const t = localStorage.getItem('ph-theme'); if (t) root.dataset.theme = t; } catch (e) { /* storage non disponibile */ }
  $('#theme-btn').addEventListener('click', () => {
    const next = root.dataset.theme === 'light' ? 'dark' : 'light';
    root.dataset.theme = next;
    try { localStorage.setItem('ph-theme', next); } catch (e) { /* ignora */ }
  });
  $('#xp-pill').addEventListener('click', () => go('#/profile'));
  $('#lang-select').addEventListener('change', (e) => setLang(e.currentTarget.value));
  const setMenu = (open) => { document.body.classList.toggle('menu-open', open); $('#scrim').hidden = !open; $('#menu-btn').setAttribute('aria-expanded', String(open)); };
  $('#menu-btn').addEventListener('click', () => setMenu(!document.body.classList.contains('menu-open')));
  $('#scrim').addEventListener('click', () => setMenu(false));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });

  const mb = $('#music-btn');
  const syncMusicBtn = () => { mb.textContent = music.on ? '🎵' : '🔇'; mb.title = music.on ? tr('Musica accesa: tocca per spegnere') : tr('Musica spenta: tocca per accendere'); mb.setAttribute('aria-pressed', String(music.on)); };
  music.onChange(syncMusicBtn); syncMusicBtn();
  mb.addEventListener('click', () => music.toggle());
  $('#save-btn').addEventListener('click', () => go('#/profile/save'));

  // Ogni volta che i progressi cambiano: lampeggia l'icona di salvataggio e tieni una copia di riserva su questo dispositivo.
  let backupTimer = null;
  window.onProgress = () => {
    const b = $('#save-btn'); b.classList.add('saved'); setTimeout(() => b.classList.remove('saved'), 1300);
    clearTimeout(backupTimer);
    backupTimer = setTimeout(async () => { try { const r = await fetch('/api/save/export'); localStorage.setItem('ph-backup', await r.text()); } catch (e) { /* ignora */ } }, 2500);
  };
  syncSave();

  let deferred = null;
  window.addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); deferred = e; $('#install-btn').hidden = false; });
  $('#install-btn').addEventListener('click', async () => { if (!deferred) return; deferred.prompt(); await deferred.userChoice; deferred = null; $('#install-btn').hidden = true; });

  if ('serviceWorker' in navigator) navigator.serviceWorker.register('/service-worker.js').catch(() => {});
  window.addEventListener('hashchange', route);
  api('/api/meta').then((m) => setRank(m.profile)).catch(() => {});
  route();
})();

/* ---------- salvataggio dei progressi ---------- */
async function syncSave() {
  // Se questo dispositivo ricorda un codice diverso e il profilo attuale è vuoto, ripristina i progressi.
  try {
    const info = await api('/api/save/info');
    let stored = null; try { stored = localStorage.getItem('ph-code'); } catch (e) { /* ignora */ }
    if (stored && stored !== info.code && info.fresh) {
      let restored = false;
      try { await api('/api/save/load', { code: stored }); restored = true; } catch (e) {
        try {
          const backup = localStorage.getItem('ph-backup');
          if (backup) { await api('/api/save/import', { profile: JSON.parse(backup).profile }); restored = true; }
        } catch (e2) { /* nessuna copia utilizzabile */ }
      }
      if (restored) { toast(tr('Progressi ripristinati 💾')); const m = await api('/api/meta'); setRank(m.profile); route(); }
    }
    const now = await api('/api/save/info');
    try { localStorage.setItem('ph-code', now.code); } catch (e) { /* ignora */ }
  } catch (e) { /* offline: si riprova al prossimo avvio */ }
}

async function saveCard() {
  const info = await api('/api/save/info');
  const msg = h('p', { role: 'status', style: { minHeight: '1.4em' } });
  const say = (t, ok) => { msg.textContent = t; msg.style.color = ok === false ? 'var(--pink)' : 'var(--mint)'; };
  const codeBox = h('div', { class: 'codebox mono', id: 'save-code', tabindex: 0 }, info.code);
  const copyBtn = h('button', { class: 'btn small', type: 'button', onclick: async () => {
    try { await navigator.clipboard.writeText(info.code); say(tr('Codice copiato negli appunti.')); }
    catch (e) { const r = document.createRange(); r.selectNodeContents(codeBox); const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); say(tr('Seleziona e copia il codice a mano.')); }
  } }, tr('📋 Copia il codice'));
  const input = h('input', { class: 'field mono', id: 'load-code', type: 'text', placeholder: 'PH-XXXX-XXXX-XXXX', autocomplete: 'off', maxlength: 24, 'aria-label': tr('Codice di salvataggio da caricare') });
  let armed = false;
  const loadBtn = h('button', { class: 'btn sky small', type: 'button', onclick: async () => {
    if (!input.value.trim()) return say(tr('Scrivi prima un codice.'), false);
    if (!armed) { armed = true; loadBtn.textContent = tr('Conferma e sostituisci'); return say(tr('Il salvataggio di questo dispositivo verrà sostituito. Premi ancora per confermare.'), false); }
    try {
      const d = await api('/api/save/load', { code: input.value });
      try { localStorage.setItem('ph-code', d.code); } catch (e) { /* ignora */ }
      toast(tr('Progressi caricati 💾')); const m = await api('/api/meta'); setRank(m.profile); VIEWS.profile();
    } catch (e) { armed = false; loadBtn.textContent = tr('Carica'); say(tr('Codice non trovato. Controlla di averlo scritto giusto.'), false); }
  } }, tr('Carica'));
  const file = h('input', { type: 'file', accept: 'application/json,.json', id: 'import-file', class: 'sr', onchange: async (e) => {
    const f = e.target.files[0]; if (!f) return;
    try {
      const obj = JSON.parse(await f.text());
      await api('/api/save/import', { profile: obj.profile || obj });
      toast(tr('File importato 💾')); const m = await api('/api/meta'); setRank(m.profile); VIEWS.profile();
    } catch (err) { say(tr('Questo file non è un salvataggio valido.'), false); }
  } });
  const when = info.saved ? tr('Ultimo salvataggio: {when}.', { when: new Date(info.updated * 1000).toLocaleString(LOCALE) }) : tr('Nessun salvataggio ancora: gioca un caso e il tuo profilo verrà creato.');
  return h('section', { class: 'card stack', id: 'save-card' },
    h('h3', {}, tr('💾 Salvataggio dei progressi')),
    h('p', { class: 'muted' }, tr('Ogni risposta viene salvata da sola sul server, e il tuo browser ricorda il codice. Annotalo o copialo: con questo codice ritrovi tutto su un altro dispositivo o dopo aver cancellato i dati del browser.')),
    codeBox, h('div', { class: 'row' }, copyBtn, h('small', { class: 'muted' }, when)),
    h('div', { class: 'stack', style: { gap: '8px' } }, h('b', {}, tr('Ho già un codice')), h('div', { class: 'row' }, input, loadBtn)),
    h('div', { class: 'row' }, h('a', { class: 'btn ghost small', href: '/api/save/export', download: tr('phished-progressi.json') }, tr('⬇️ Scarica il file dei progressi')),
      h('label', { class: 'btn ghost small', for: 'import-file' }, tr('📂 Importa un file')), file),
    msg);
}

/* ---------- nome del giocatore: i casi sono scritti per lui ---------- */
function nameCard(player, { welcome = false, onDone = null } = {}) {
  const input = h('input', { class: 'field', type: 'text', maxlength: 30, autocomplete: 'given-name', value: player || '',
    placeholder: tr('Il tuo nome'), 'aria-label': tr('Il tuo nome'), style: { fontFamily: 'var(--font-body)' } });
  const send = async (name) => {
    try {
      const r = await fetch('/api/profile/name', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name }) });
      const d = await r.json();
      if (!r.ok) { toast(d.error, 'warn'); input.focus(); return; }
      if (d.player) toast(tr('Piacere, {name}! I prossimi casi saranno indirizzati a te.', { name: d.player }), 'good');
      if (onDone) onDone(d.player);
    } catch (e) { toast(tr('Connessione persa, riprova'), 'warn'); }
  };
  input.addEventListener('keydown', (e) => { if (e.key === 'Enter') send(input.value); });
  return h('section', { class: 'card stack' + (welcome ? ' pop' : '') },
    h('h3', {}, welcome ? tr('👋 Come ti chiami?') : tr('👤 Il tuo nome')),
    h('p', { class: 'muted' }, tr('Lo usiamo per scrivere i casi a te: le truffe vere conoscono il tuo nome, quindi è bene allenarsi così. Resta solo in questo salvataggio.')),
    h('div', { class: 'row' }, input,
      h('button', { class: 'btn small', type: 'button', onclick: () => send(input.value) }, tr('Salva')),
      welcome ? h('button', { class: 'btn ghost small', type: 'button', onclick: () => send('') }, tr('Salta')) : null));
}

/* ---------- lingua ---------- */
async function setLang(code) {
  if (code === LANG) return;
  try { await api('/api/lang', { lang: code }); location.reload(); }
  catch (e) { toast(tr('Connessione persa, riprova'), 'warn'); }
}

function settingsCard() {
  const mus = h('button', { class: 'btn small', type: 'button' });
  const sync = () => {
    mus.textContent = music.on ? tr('🎵 Musica: accesa') : tr('🔇 Musica: spenta'); mus.classList.toggle('ghost', !music.on);
  };
  mus.onclick = () => { music.toggle(); sync(); };
  sync();
  const vol = h('input', { type: 'range', min: 0, max: 100, value: Math.round(music.vol * 100), id: 'vol', 'aria-label': tr('Volume della musica'), oninput: (e) => music.setVol(e.target.value / 100) });
  const langBtn = (code, label) => h('button', { class: 'btn small' + (LANG === code ? '' : ' ghost'), type: 'button', 'aria-pressed': String(LANG === code), onclick: () => setLang(code) }, label);
  const langCard = h('section', { class: 'card stack' }, h('h3', {}, tr('🌍 Lingua')),
    h('p', { class: 'muted' }, tr('Scegli la lingua del gioco. I progressi restano gli stessi.')),
    h('div', { class: 'row' }, langBtn('en', '🇬🇧 English'), langBtn('it', '🇮🇹 Italiano')));
  return [langCard, h('section', { class: 'card stack' }, h('h3', {}, tr('🎧 Audio')),
    h('p', { class: 'muted' }, tr('Musica lo-fi da coding generata dal vivo, con volume regolabile.')),
    h('div', { class: 'row' }, mus), h('label', { class: 'row', for: 'vol' }, h('span', {}, tr('Volume musica')), vol))];
}
