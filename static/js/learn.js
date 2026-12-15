'use strict';
/* Laboratorio link, storie a bivi e accademia. */

/* ================= LABORATORIO LINK ================= */
const lab = { seen: [], item: null, sel: null, done: false };

VIEWS.links = async () => { await nextLink(); };

async function nextLink() {
  const it = await api('/api/links/next?exclude=' + lab.seen.slice(-6).join(','));
  lab.item = it; lab.seen.push(it.id); lab.sel = null; lab.done = false;
  renderLab();
}

function anatomyCard() {
  const parts = [['https://', tr('protocollo'), 'var(--surface2)'], ['accounts.', tr('sottodominio'), 'var(--surface2)'], ['google.com', tr('DOMINIO VERO'), 'var(--mint)'], ['/signin', tr('percorso'), 'var(--surface2)']];
  return h('details', { class: 'card' }, h('summary', { style: { cursor: 'pointer', fontWeight: 800 } }, tr('📐 Ripasso: com\'è fatto un indirizzo?')),
    h('div', { class: 'row', style: { marginTop: '12px', alignItems: 'flex-start' } }, parts.map(([t, l, bg]) =>
      h('div', { style: { textAlign: 'center' } }, h('div', { class: 'mono', style: { background: bg, color: bg === 'var(--mint)' ? 'var(--mint-ink)' : 'var(--ink)', borderRadius: '8px', padding: '4px 8px' } }, t), h('small', { class: 'muted' }, l)))),
    h('p', { class: 'muted', style: { marginTop: '10px' } }, tr('Regola d\'oro: guarda ciò che sta prima della prima barra dopo "https://", e leggi da destra a sinistra. Le ultime due parole sono il proprietario vero.')));
}

function renderLab(res) {
  const it = lab.item;
  const segs = it.parts.map((p, i) => {
    let cls = 'seg';
    if (res) { cls += ' locked'; if (i === res.domain_index) cls += ' right'; else if (i === lab.sel) cls += ' wrong'; }
    else if (i === lab.sel) cls += ' sel';
    return h('button', { class: cls, type: 'button', onclick: () => { if (lab.done) return; lab.sel = i; renderLab(); } }, p);
  });
  const nodes = [
    pageHead(tr('Laboratorio'), tr('Trova il dominio vero'), tr('Un link può sembrare perfetto e portarti altrove. Allena l\'occhio: tocca il pezzo che decide chi controlla il sito, poi dai il verdetto.')),
    h('div', { class: 'card stack pop' },
      h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', { class: 'pill sky' }, tr('🔬 Caso')), h('small', { class: 'muted' }, it.context)),
      h('b', {}, tr('1 · Tocca la parte che decide DOVE arrivi davvero')),
      h('div', { class: 'urlbox' }, segs),
      h('b', {}, tr('2 · Il link è sicuro?')),
      h('div', { class: 'grid g2' },
        h('button', { class: 'btn', type: 'button', disabled: lab.sel == null || lab.done, onclick: () => answerLab('safe') }, tr('✅ Sicuro')),
        h('button', { class: 'btn pink', type: 'button', disabled: lab.sel == null || lab.done, onclick: () => answerLab('trap') }, tr('🚨 Trappola'))),
      lab.sel == null ? h('small', { class: 'muted' }, tr('Prima scegli un pezzo dell\'indirizzo.')) : null),
  ];
  if (res) nodes.push(h('div', { class: `card stack pop ${res.domain_ok && res.verdict_ok ? '' : ''}`, style: { borderColor: res.points === 100 ? 'var(--mint)' : 'var(--pink)' } },
    h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('h2', {}, res.points === 100 ? tr('Perfetto!') : res.points === 50 ? tr('Mezzo punto') : tr('Da rivedere')), h('span', { class: `pill ${res.points ? 'mint' : 'pink'}` }, `+${res.points || 5} XP`)),
    h('p', {}, tr('{d} Dominio · {v} Verdetto (era {what})', { d: res.domain_ok ? '✅' : '❌', v: res.verdict_ok ? '✅' : '❌', what: res.safe ? tr('sicuro') : tr('una trappola') })), h('p', {}, res.why),
    h('div', { class: 'row' }, h('button', { class: 'btn', type: 'button', onclick: nextLink }, tr('Prossimo link →')))));
  nodes.push(anatomyCard());
  mount(nodes);
}

async function answerLab(v) {
  if (lab.done || lab.sel == null) return;
  lab.done = true;
  const res = await api('/api/links/answer', { id: lab.item.id, domain_index: lab.sel, verdict: v });
  setRank(res.rank); announceBadges(res.new_badges);
  if (res.points === 100) confetti(60);
  phishySay(res.points === 100 ? tr('Dominio trovato e verdetto giusto! Che occhio!') : res.points ? tr('Mezzo punto. Rileggi dove finisce il vero dominio.') : tr('Questa era dura. Leggi la spiegazione e riprova.'), res.points === 100 ? 'celebrate' : res.points ? 'thinking' : 'alert');
  renderLab(res);
}

/* ================= STORIE A BIVI ================= */
const story = { id: null, title: '', points: 0, node: null };

VIEWS.stories = async () => {
  const list = await api('/api/stories');
  mount(pageHead(tr('Simulazioni'), tr('Storie a bivi'), tr('Situazioni reali in cui le tue scelte hanno conseguenze. Nessun giusto o sbagliato facile: conta il metodo.')),
    h('div', { class: 'grid g3' }, list.map((s) => h('button', { class: 'card card-btn tile', type: 'button', onclick: () => startStory(s.id) },
      h('span', { class: 'ico' }, s.emoji), h('h3', {}, s.title), h('p', {}, s.summary),
      h('span', { class: 'meta row' }, levelPill(s.level), h('span', { class: 'pill' }, `${s.minutes} min`), h('span', { class: 'stars', style: { marginLeft: 'auto', color: 'var(--sun)' } }, stars(s.stars)))))));
};

async function startStory(id) {
  const d = await api(`/api/stories/${id}/start`);
  Object.assign(story, { id, title: d.title, points: 0, node: d.node });
  mount(h('button', { class: 'btn ghost small back', type: 'button', onclick: () => VIEWS.stories() }, tr('← Storie')),
    h('div', { class: 'card stack pop' }, h('div', { class: 'row' }, mascot('alert', 'sm'), h('div', {}, h('span', { class: 'eyebrow' }, tr('Simulazione')), h('h1', { style: { fontSize: '1.8rem' } }, d.title))),
      h('p', { style: { fontSize: '1.1rem' } }, d.intro), h('button', { class: 'btn', type: 'button', onclick: renderStoryNode }, tr('Inizia →'))));
}

function renderStoryNode() {
  const n = story.node;
  if (n.end) return renderStoryEnd(n);
  const btns = n.choices.map((c, i) => h('button', { class: 'choice', type: 'button', onclick: () => pickChoice(i, btns) }, c.label));
  const box = h('div', { class: 'stack' });
  box.append(h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', { class: 'eyebrow' }, n.title), h('span', { class: 'pill sun' }, tr('Punteggio {n}', { n: story.points }))),
    h('p', { style: { fontSize: '1.1rem' } }, n.text), ...btns, h('div', { id: 'story-feedback' }));
  mount(h('button', { class: 'btn ghost small back', type: 'button', onclick: () => VIEWS.stories() }, tr('← Storie')), h('div', { class: 'card pop' }, box));
}

async function pickChoice(i, btns) {
  btns.forEach((b) => { b.disabled = true; });
  const d = await api('/api/stories/step', { story: story.id, node: story.node.id, choice: i });
  story.points += d.points;
  phishySay(d.feedback, d.points > 0 ? 'happy' : 'alert');
  btns[i].classList.add(d.points > 0 ? 'right' : 'wrong');
  $('#story-feedback').replaceChildren(h('div', { class: 'tip pop', style: { borderColor: d.points > 0 ? 'var(--mint)' : 'var(--pink)' } }, h('span', {}, d.points > 0 ? '👍' : '👎'), h('span', {}, d.feedback, ` (${d.points > 0 ? '+' : ''}${d.points})`)),
    h('button', { class: 'btn', type: 'button', style: { marginTop: '12px' }, onclick: () => { story.node = d.node; renderStoryNode(); } }, tr('Continua →')));
}

async function renderStoryEnd(n) {
  const r = await api('/api/stories/finish', { story: story.id, node: n.id });
  setRank(r.rank); announceBadges(r.new_badges);
  if (n.stars === 3) confetti(120);
  mount(h('div', { class: 'card stack pop', style: { borderColor: n.stars === 3 ? 'var(--mint)' : n.stars === 2 ? 'var(--sun)' : 'var(--pink)' } },
    h('div', { class: 'row' }, mascot(n.stars === 3 ? 'celebrate' : n.stars === 2 ? 'happy' : 'alert', 'sm'), h('div', {}, h('span', { class: 'eyebrow' }, tr('Finale')), h('h1', { style: { fontSize: '1.9rem' } }, n.title))),
    h('div', { class: 'stars', style: { color: 'var(--sun)', fontSize: '2rem' } }, stars(n.stars)),
    h('p', { style: { fontSize: '1.1rem' } }, n.text),
    h('div', { class: 'row' }, h('span', { class: 'pill sun' }, tr('Punteggio {n}', { n: story.points })), r.xp ? h('span', { class: 'pill mint' }, `+${r.xp} XP`) : h('span', { class: 'pill' }, tr('Nessun XP nuovo'))),
    h('div', { class: 'row' }, h('button', { class: 'btn', type: 'button', onclick: () => startStory(story.id) }, tr('🔁 Riprova')), h('button', { class: 'btn ghost', type: 'button', onclick: () => VIEWS.stories() }, tr('Altre storie')))));
}

/* ================= ACCADEMIA ================= */
const lesson = { data: null, i: 0, answers: [], result: null };

VIEWS.academy = async (id) => {
  if (id) return openLesson(id);
  const list = await api('/api/lessons');
  const done = list.filter((l) => l.done).length;
  mount(pageHead(tr('Accademia'), tr('Impara tutto sul phishing'), tr('Lezioni brevi con quiz finale. Completale tutte per ottenere il titolo di Laureato.')),
    h('div', { class: 'card stack', style: { gap: '8px' } }, h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('b', {}, tr('🎓 Il tuo percorso')), h('span', { class: 'mono' }, `${done}/${list.length}`)),
      h('div', { class: 'bar' }, h('i', { style: { width: `${(done / list.length) * 100}%` } }))),
    h('div', { class: 'grid g3' }, list.map((l) => h('button', { class: 'card card-btn tile', type: 'button', onclick: () => { location.hash = `#/academy/${l.id}`; } },
      h('div', { class: 'row', style: { justifyContent: 'space-between' } }, h('span', { class: 'ico' }, l.emoji), l.done ? h('span', { class: 'pill mint' }, tr('✓ completata')) : levelPill(l.level)),
      h('h3', {}, l.title), h('p', {}, l.summary), h('span', { class: 'meta' }, h('span', { class: 'pill' }, tr('{min} min · {n} domande', { min: l.minutes, n: l.quiz_count })))))));
};

async function openLesson(id) {
  lesson.data = await api('/api/lessons/' + id); lesson.i = 0; lesson.answers = []; lesson.result = null;
  renderLesson();
}

function renderLesson() {
  const L = lesson.data, n = L.cards.length, i = lesson.i;
  const back = h('button', { class: 'btn ghost small back', type: 'button', onclick: () => { location.hash = '#/academy'; } }, tr('← Accademia'));
  if (i >= n) return renderQuiz(back);
  const c = L.cards[i];
  mount(back,
    h('div', { class: 'row' }, h('span', { style: { fontSize: '2rem' } }, L.emoji), h('div', {}, h('span', { class: 'eyebrow' }, tr('Lezione · {min} min', { min: L.minutes })), h('h1', { style: { fontSize: '1.8rem' } }, L.title))),
    h('div', { class: 'card lesson-card pop' }, h('span', { class: 'pill sky' }, tr('Carta {i} di {n}', { i: i + 1, n })), h('h2', {}, c.h), h('p', {}, c.p)),
    h('div', { class: 'dots' }, L.cards.map((_, k) => h('i', { class: k <= i ? 'on' : '' }))),
    h('div', { class: 'row', style: { justifyContent: 'space-between' } },
      h('button', { class: 'btn ghost', type: 'button', disabled: i === 0, onclick: () => { lesson.i--; renderLesson(); } }, tr('← Indietro')),
      h('button', { class: 'btn', type: 'button', onclick: () => { lesson.i++; renderLesson(); } }, i === n - 1 ? tr('Vai al quiz 🎯') : tr('Avanti →'))));
}

function renderQuiz(back) {
  const L = lesson.data, res = lesson.result;
  const qs = L.quiz.map((q, qi) => {
    const opts = q.options.map((o, oi) => {
      let cls = 'choice';
      if (res) { if (oi === res.results[qi].answer) cls += ' right'; else if (oi === lesson.answers[qi]) cls += ' wrong'; }
      else if (lesson.answers[qi] === oi) cls += ' sel';
      return h('button', { class: cls, type: 'button', disabled: !!res, onclick: () => { lesson.answers[qi] = oi; renderQuiz(back); } }, o);
    });
    return h('div', { class: 'card stack' }, h('b', {}, `${qi + 1}. ${q.q}`), opts, res ? h('p', { class: 'muted' }, (res.results[qi].correct ? '✅ ' : '❌ ') + res.results[qi].why) : null);
  });
  const ready = L.quiz.every((_, k) => lesson.answers[k] != null);
  mount(back, pageHead(tr('Quiz'), L.title, tr('Rispondi a tutte le domande per completare la lezione.')), qs,
    res ? h('div', { class: 'card stack pop', style: { borderColor: res.passed ? 'var(--mint)' : 'var(--pink)' } },
      h('h2', {}, res.passed ? tr('Lezione superata! {score}/{total}', { score: res.score, total: res.total }) : tr('Ci sei quasi: {score}/{total}', { score: res.score, total: res.total })),
      res.xp ? h('span', { class: 'pill mint' }, `+${res.xp} XP`) : null,
      h('div', { class: 'row' }, h('button', { class: 'btn', type: 'button', onclick: () => { if (res.passed) location.hash = '#/academy'; else { lesson.i = 0; lesson.answers = []; lesson.result = null; renderLesson(); } } }, res.passed ? tr('Torna all\'Accademia') : tr('Ripassa e riprova')), res.passed ? null : h('button', { class: 'btn ghost', type: 'button', onclick: () => { lesson.answers = []; lesson.result = null; renderQuiz(back); } }, tr('Rifai il quiz'))))
      : h('button', { class: 'btn block', type: 'button', disabled: !ready, onclick: submitQuiz }, tr('Verifica le risposte')));
  window.__quizBack = back;
}

async function submitQuiz() {
  const r = await api(`/api/lessons/${lesson.data.id}/quiz`, { answers: lesson.answers });
  lesson.result = r; setRank(r.rank); announceBadges(r.new_badges);
  if (r.passed) confetti(90);
  phishySay(r.passed ? tr('Lezione superata, {score} su {total}! Bravissimo.', { score: r.score, total: r.total }) : tr('{score} su {total}: ripassa le carte e riprova, ce la fai.', { score: r.score, total: r.total }), r.passed ? 'celebrate' : 'thinking');
  renderQuiz(window.__quizBack);
}
