'use strict';
/* Glossario: elenco di schede compatte con filtri e flashcard; ogni termine ha la sua pagina di dettaglio (#/glossary/<termine>). */

const gl = { data: null, q: '', cat: 'all', level: 0, letter: '', view: 'list', last: '', flash: { order: [], i: 0, flip: false } };

const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const initialOf = (t) => norm(t.term)[0].toUpperCase();

VIEWS.glossary = async (arg) => {
  if (!gl.data) gl.data = await api('/api/glossary');
  const t = arg ? resolveTerm(decodeURIComponent(arg)) : null;
  if (t) buildTermPage(t); else buildGlossary();
};

function resolveTerm(name) {
  const t = gl.data.terms;
  return t.find((x) => x.term === name) || t.find((x) => x.term.startsWith(name + ' (') || x.term.startsWith(name + ' ')) || null;
}

function matches(t) {
  if (gl.cat !== 'all' && t.cat !== gl.cat) return false;
  if (gl.level && t.level !== gl.level) return false;
  if (gl.letter && initialOf(t) !== gl.letter) return false;
  if (gl.q) {
    const q = norm(gl.q);
    return [t.term, t.short, t.long, t.example].some((f) => norm(f).includes(q));
  }
  return true;
}

function buildGlossary() {
  const { categories, terms } = gl.data;
  const catOf = Object.fromEntries(categories.map((c) => [c.id, c]));
  const input = h('input', { type: 'search', id: 'gl-q', placeholder: tr('Cerca un termine, es. "typosquatting", "MFA", "QR"…'), value: gl.q, autocomplete: 'off', 'aria-label': tr('Cerca nel glossario'),
    oninput: (e) => { gl.q = e.target.value; renderGlList(); } });
  const catChips = h('div', { class: 'row' });
  const lvlChips = h('div', { class: 'row' });
  const alpha = h('div', { class: 'alpha' });
  const list = h('div', { class: 'grid g2', id: 'gl-list' });
  const count = h('span', { class: 'pill sky' });

  const drawFilters = () => {
    catChips.replaceChildren(...[{ id: 'all', label: tr('Tutte'), emoji: '📚' }, ...categories].map((c) => {
      const n = c.id === 'all' ? terms.length : terms.filter((t) => t.cat === c.id).length;
      return h('button', { class: 'chip' + (gl.cat === c.id ? ' on' : ''), type: 'button', onclick: () => { gl.cat = c.id; gl.letter = ''; drawFilters(); renderGlList(); } }, `${c.emoji} ${c.label} (${n})`);
    }));
    lvlChips.replaceChildren(...[[0, tr('Tutti i livelli')], [1, tr('🟢 Base')], [2, tr('🟡 Intermedio')], [3, tr('🔴 Avanzato')]].map(([v, label]) =>
      h('button', { class: 'chip' + (gl.level === v ? ' on' : ''), type: 'button', onclick: () => { gl.level = v; gl.letter = ''; drawFilters(); renderGlList(); } }, label)));
    const avail = new Set(terms.filter((t) => (gl.cat === 'all' || t.cat === gl.cat) && (!gl.level || t.level === gl.level)).map(initialOf));
    alpha.replaceChildren(...'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'.split('').filter((l) => avail.has(l) || l === gl.letter).map((l) =>
      h('button', { class: gl.letter === l ? 'on' : '', type: 'button', onclick: () => { gl.letter = gl.letter === l ? '' : l; drawFilters(); renderGlList(); } }, l)));
  };

  function renderGlList() {
    const shown = terms.filter(matches);
    count.textContent = `${shown.length} ${shown.length === 1 ? 'termine' : 'termini'}`;
    if (gl.view === 'flash') return renderFlash(shown);
    if (!shown.length) { list.className = 'stack'; list.replaceChildren(h('div', { class: 'card stack', style: { alignItems: 'center', textAlign: 'center' } }, h('span', { style: { fontSize: '2.4rem' } }, '🕵️'),
      h('h3', {}, tr('Nessun termine trovato')), h('p', { class: 'muted' }, tr('Prova con un\'altra parola o azzera i filtri.')), h('button', { class: 'btn', type: 'button', onclick: () => { Object.assign(gl, { q: '', cat: 'all', level: 0, letter: '' }); buildGlossary(); } }, tr('Azzera i filtri')))); return; }
    list.className = 'grid g2';
    list.replaceChildren(...shown.map((t) => termCard(t, catOf)));
  }

  function renderFlash(shown) {
    const f = gl.flash;
    if (!f.order.length || f.order.some((n) => !shown.find((t) => t.term === n)) || shown.length !== f.order.length) { f.order = shown.map((t) => t.term).sort(() => Math.random() - .5); f.i = 0; f.flip = false; }
    list.className = 'stack';
    if (!f.order.length) { list.replaceChildren(h('p', { class: 'muted' }, tr('Nessun termine con questi filtri.'))); return; }
    const t = shown.find((x) => x.term === f.order[f.i]);
    const card = h('div', { class: 'flash' + (f.flip ? ' flip' : '') },
      h('div', { class: 'flash-inner', tabindex: 0, role: 'button', 'aria-label': tr('Gira la carta'), onclick: () => { f.flip = !f.flip; card.classList.toggle('flip', f.flip); },
        onkeydown: (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); f.flip = !f.flip; card.classList.toggle('flip', f.flip); } } },
        h('div', { class: 'face' }, h('span', { style: { fontSize: '2rem' } }, catOf[t.cat].emoji), h('h2', {}, t.term), levelPill(t.level), h('small', { class: 'muted' }, tr('Tocca per girare la carta'))),
        h('div', { class: 'face back' }, h('p', { style: { fontWeight: 700 } }, t.short), h('p', { class: 'muted' }, tr('Esempio: {text}', { text: t.example })))));
    list.replaceChildren(card, h('div', { class: 'row', style: { justifyContent: 'center' } },
      h('button', { class: 'btn ghost', type: 'button', onclick: () => { f.i = (f.i - 1 + f.order.length) % f.order.length; f.flip = false; renderFlash(shown); } }, tr('← Prima')),
      h('span', { class: 'mono muted' }, `${f.i + 1} / ${f.order.length}`),
      h('button', { class: 'btn', type: 'button', onclick: () => { f.i = (f.i + 1) % f.order.length; f.flip = false; renderFlash(shown); } }, tr('Dopo →')),
      h('button', { class: 'btn sky', type: 'button', onclick: () => { f.order = []; renderGlList(); } }, tr('🔀 Mescola'))));
  }

  const day = Math.floor(Date.now() / 86400000), tod = terms[day % terms.length];
  const todCard = h('div', { class: 'card daily' }, h('div', { class: 'didyou' }, h('span', { style: { fontSize: '2rem' } }, '⭐'), h('div', {}, h('span', { class: 'eyebrow', style: { color: 'var(--sun)' } }, tr('Termine del giorno')), h('h3', {}, tod.term), h('p', { class: 'muted' }, tod.short))),
    h('button', { class: 'btn sun', type: 'button', onclick: () => openTerm(tod.term) }, tr('Leggi la scheda →')));

  const viewBtns = h('div', { class: 'row' },
    h('button', { class: 'chip' + (gl.view === 'list' ? ' on' : ''), type: 'button', onclick: () => { gl.view = 'list'; buildGlossary(); } }, tr('📚 Elenco')),
    h('button', { class: 'chip' + (gl.view === 'flash' ? ' on' : ''), type: 'button', onclick: () => { gl.view = 'flash'; gl.flash.order = []; buildGlossary(); } }, tr('🃏 Flashcard')));

  mount(pageHead(tr('Glossario'), tr('Tutte le parole del phishing'), tr('Definizioni in italiano semplice, con esempi reali e consigli per riconoscere ogni trucco. Apri un termine per leggere la spiegazione completa, l\'esempio e come riconoscerlo.')),
    h('div', { class: 'search' }, input), h('div', { class: 'row', style: { justifyContent: 'space-between' } }, viewBtns, count),
    h('div', { class: 'stack', style: { gap: '10px' } }, catChips, lvlChips, alpha), gl.view === 'list' && !gl.q ? todCard : null, list);
  drawFilters(); renderGlList();
  if (gl.last) {
    const el = document.querySelector(`[data-term="${CSS.escape(gl.last)}"]`); gl.last = '';
    if (el) { el.classList.add('glow'); el.scrollIntoView({ block: 'center' }); setTimeout(() => el.classList.remove('glow'), 2200); }
  }
}

function termCard(t, catOf) {
  const href = '#/glossary/' + encodeURIComponent(t.term);
  return h('article', { class: 'card term', 'data-term': t.term },
    h('header', {}, h('h3', {}, t.term), levelPill(t.level)),
    h('span', { class: 'pill', style: { alignSelf: 'flex-start' } }, `${catOf[t.cat].emoji} ${catOf[t.cat].label}`),
    h('p', { class: 'short' }, t.short),
    h('a', { class: 'btn ghost small term-open', href, onclick: () => { gl.last = t.term; }, 'aria-label': tr('Leggi la scheda: {term}', { term: t.term }) }, tr('Leggi la scheda →')));
}

function termPage(t) { return '#/glossary/' + encodeURIComponent(t.term); }

function buildTermPage(t) {
  const { categories, terms } = gl.data;
  const cat = categories.find((c) => c.id === t.cat);
  const same = terms.filter((x) => x.cat === t.cat);
  const i = same.indexOf(t);
  const prev = same[(i - 1 + same.length) % same.length], next = same[(i + 1) % same.length];
  const rel = t.related.map((r) => resolveTerm(r)).filter((r) => r && r !== t);
  const back = h('a', { class: 'btn ghost small', href: '#/glossary', onclick: () => { gl.last = t.term; } }, tr('← Tutto il glossario'));
  mount(
    h('div', { class: 'term-page' },
      h('nav', { class: 'row', 'aria-label': tr('Percorso') }, back, h('span', { class: 'muted small' }, `${cat.emoji} ${cat.label} · ${tr('{n} di {total}', { n: i + 1, total: same.length })}`)),
      h('header', { class: 'term-head' },
        h('div', { class: 'row', style: { gap: '8px' } }, h('span', { class: 'pill' }, `${cat.emoji} ${cat.label}`), levelPill(t.level)),
        h('h1', {}, t.term),
        h('p', { class: 'lead' }, t.short)),
      h('section', { class: 'card stack term-sec' }, h('span', { class: 'eyebrow' }, tr('Spiegazione')), h('p', {}, t.long)),
      h('section', { class: 'card stack term-sec' }, h('span', { class: 'eyebrow' }, tr('Esempio')), h('p', {}, t.example)),
      h('section', { class: 'card stack term-sec term-spot' }, h('span', { class: 'eyebrow' }, tr('Come riconoscerlo e difenderti')), h('p', {}, t.spot)),
      rel.length ? h('section', { class: 'stack', style: { gap: '10px' } }, h('span', { class: 'eyebrow' }, tr('Vedi anche')),
        h('div', { class: 'row' }, rel.map((r) => h('a', { class: 'chip', href: termPage(r) }, r.term)))) : null,
      h('div', { class: 'term-nav' },
        h('a', { class: 'card tile', href: termPage(prev) }, h('small', { class: 'muted' }, tr('← Precedente')), h('b', {}, prev.term)),
        h('a', { class: 'card tile', href: termPage(next), style: { textAlign: 'right' } }, h('small', { class: 'muted' }, tr('Successivo →')), h('b', {}, next.term))),
      h('div', { class: 'card row', style: { justifyContent: 'space-between' } },
        h('span', {}, tr('Hai capito il trucco? Mettilo alla prova su un caso vero.')),
        h('a', { class: 'btn', href: '#/play' }, tr('Vai a giocare')))));
}

function openTerm(name) {
  const t = resolveTerm(name);
  go('#/glossary/' + encodeURIComponent(t ? t.term : name));
}
