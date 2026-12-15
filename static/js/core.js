'use strict';
/* Lingua: i testi dell'interfaccia sono scritti in italiano e tradotti con tr().
   window.I18N arriva dalla pagina (vedi phishlib/i18n.py e phishlib/ui_en.json). */
const LANG = document.documentElement.lang || 'en';
const LOCALE = LANG === 'it' ? 'it-IT' : 'en-GB';
function tr(text, vars) {
  const out = (window.I18N && window.I18N[text]) || text;
  return vars ? out.replace(/\{(\w+)\}/g, (m, k) => (k in vars ? vars[k] : m)) : out;
}
/* Nucleo: helper DOM, API, router, mascotte Phishy, toast e coriandoli. */

const $ = (s, r = document) => r.querySelector(s);

function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v == null) continue;
    if (k === 'class') e.className = v;
    else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'style' && typeof v === 'object') Object.assign(e.style, v);
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    e.append(kid.nodeType ? kid : document.createTextNode(kid));
  }
  return e;
}

const CH = {
  email: { icon: '✉️', label: 'Email' },
  sms: { icon: '💬', label: 'SMS' },
  whatsapp: { icon: '🟢', label: 'WhatsApp' },
  call: { icon: '📞', label: tr('Chiamata') },
  qr: { icon: '🔳', label: 'QR code' },
};
const DIFF_LABEL = { Rookie: tr('Facile'), Analyst: tr('Medio'), Expert: tr('Difficile'), Mixed: tr('Misto') };
const DIFF_POINTS = { Rookie: 10, Analyst: 20, Expert: 50 };

async function api(path, body) {
  const opt = body !== undefined
    ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }
    : {};
  const r = await fetch(path, opt);
  if (!r.ok) throw new Error(`${path} ${r.status}`);
  return r.json();
}

/* ---------- mascotte Phishy ---------- */
function phishySVG(mood = 'happy') {
  // Phishy, il pesce furbo: pesce verde con occhiali da detective. Il gruppo .look segue il puntatore, .mouth si anima mentre parla.
  let pupil = '#12102b', lens = '#fbbf24', fillL = 'rgba(255,255,255,.55)';
  let eyes = `<circle cx="20" cy="29" r="2.6" fill="${pupil}"/><circle cx="35" cy="29" r="2.6" fill="${pupil}"/>
    <circle cx="20.9" cy="28.1" r="0.9" fill="#fff"/><circle cx="35.9" cy="28.1" r="0.9" fill="#fff"/>`;
  let mouth = '<path d="M11 40 Q15 44 19 40" stroke="#12102b" stroke-width="2.2" stroke-linecap="round" fill="none"/>';
  let fin = '#22c58b';
  if (mood === 'detective') {
    eyes = `<circle cx="20" cy="29" r="2.6" fill="${pupil}"/><circle cx="35" cy="29" r="3.4" fill="#fff8d6"/><circle cx="35" cy="29" r="1.8" fill="${pupil}"/>
      <line x1="38.5" y1="32.5" x2="44" y2="38" stroke="${lens}" stroke-width="2.6" stroke-linecap="round"/>`;
    mouth = '<path d="M11 41 L18 41" stroke="#12102b" stroke-width="2.2" stroke-linecap="round"/>'; fin = '#d99a12';
  } else if (mood === 'thinking') {
    eyes = `<circle cx="20" cy="27" r="2.5" fill="${pupil}"/><circle cx="35" cy="30" r="2.5" fill="${pupil}"/>`;
    mouth = '<path d="M11 41 Q15 38 19 41" stroke="#12102b" stroke-width="2.2" stroke-linecap="round" fill="none"/>'; fin = '#38bdf8';
  } else if (mood === 'alert') {
    eyes = `<circle cx="20" cy="29" r="3.6" fill="#fff"/><circle cx="35" cy="29" r="3.6" fill="#fff"/><circle cx="20" cy="29" r="1.4" fill="${pupil}"/><circle cx="35" cy="29" r="1.4" fill="${pupil}"/>`;
    mouth = '<ellipse cx="14" cy="41" rx="3" ry="3.4" fill="#fb7185"/>'; fin = '#f43f5e';
  } else if (mood === 'celebrate') {
    eyes = `<path d="M17 31 Q20 26 23 31" stroke="${pupil}" stroke-width="2.4" stroke-linecap="round" fill="none"/>
      <path d="M32 31 Q35 26 38 31" stroke="${pupil}" stroke-width="2.4" stroke-linecap="round" fill="none"/>`;
    mouth = '<path d="M9 39 Q14 47 20 39 Z" fill="#12102b"/>'; fin = '#f59e0b';
  }
  return `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${tr('Phishy, la mascotte')}">
    <path d="M44 34 L61 20 Q58 34 61 48 Z" fill="${fin}"/>
    <path d="M22 18 Q30 7 40 20 Z" fill="${fin}"/>
    <ellipse cx="28" cy="35" rx="23" ry="18" fill="#3df5a7"/>
    <path d="M10 40 Q28 58 46 38 Q40 52 26 53 Q14 52 10 40 Z" fill="#b9fbe0" opacity=".8"/>
    <path d="M31 42 Q41 36 40 48 Q34 49 31 42 Z" fill="${fin}"/>
    <circle cx="20" cy="29" r="6.6" fill="${fillL}" stroke="#12102b" stroke-width="1.8"/><circle cx="35" cy="29" r="6.6" fill="${fillL}" stroke="#12102b" stroke-width="1.8"/>
    <line x1="26.6" y1="29" x2="28.4" y2="29" stroke="#12102b" stroke-width="1.8"/>
    <g class="look">${eyes}</g><g class="mouth">${mouth}</g></svg>`;
}
const mascot = (mood, cls = '') => h('div', { class: `mascot ${cls}`, html: phishySVG(mood), role: 'button', tabindex: 0, title: tr('Parla con Phishy'),
  onclick: () => window.phishyTalk && phishyTalk(), onkeydown: (e) => { if (e.key === 'Enter') window.phishyTalk && phishyTalk(); } });

/* ---------- toast, coriandoli, rank ---------- */
function toast(msg, kind = 'info') {
  const t = h('div', { class: `toast ${kind}` }, msg);
  $('#toasts').append(t);
  setTimeout(() => t.remove(), 4300);
}
function announceBadges(list) { (list || []).forEach((b) => toast(tr('{icon} Nuovo badge: {title}', { icon: b.icon, title: b.title }), 'badge')); }

function confetti(n = 80) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const c = $('#confetti'), ctx = c.getContext('2d');
  c.width = innerWidth; c.height = innerHeight;
  const cols = ['#3df5a7', '#ffd23f', '#ff5d8f', '#4cc9f0', '#9b6bff'];
  const ps = Array.from({ length: n }, () => ({
    x: innerWidth / 2 + (Math.random() - .5) * 240, y: innerHeight * .38, vx: (Math.random() - .5) * 10, vy: -Math.random() * 10 - 3,
    s: 6 + Math.random() * 6, c: cols[Math.floor(Math.random() * cols.length)], r: Math.random() * 6, vr: (Math.random() - .5) * .4,
  }));
  let f = 0;
  (function tick() {
    ctx.clearRect(0, 0, c.width, c.height);
    ps.forEach((p) => {
      p.vy += .35; p.x += p.vx; p.y += p.vy; p.r += p.vr;
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.r); ctx.fillStyle = p.c; ctx.fillRect(-p.s / 2, -p.s / 2, p.s, p.s * .6); ctx.restore();
    });
    if (++f < 110) requestAnimationFrame(tick); else ctx.clearRect(0, 0, c.width, c.height);
  })();
}

let RANK = null;
function setRank(r) {
  if (!r) return;
  RANK = r;
  $('#xp-text').textContent = `${r.name} · ${r.xp} XP`;
  $('#xp-pill').firstChild.textContent = `${r.icon || '🌱'} `;
  if (window.onProgress) window.onProgress();
}

/* ---------- router ---------- */
const VIEWS = {};
let PENDING = null;

function mount(...nodes) {
  $('#view').replaceChildren(...nodes.flat(Infinity).filter(Boolean));
}

async function route() {
  const [, name = 'welcome', arg] = (location.hash || '#/welcome').split('/');
  const view = VIEWS[name] || VIEWS.welcome;
  document.body.classList.toggle('landing', name === 'welcome' || !VIEWS[name]);
  document.querySelectorAll('#nav a').forEach((a) => a.classList.toggle('active', a.dataset.route === (VIEWS[name] ? name : 'welcome')));
  const act = document.querySelector('#nav a.active');
  if (act) { $('#crumb-title').textContent = act.querySelector('b').textContent; $('#crumb-sub').textContent = act.querySelector('small').textContent; }
  document.body.classList.remove('menu-open'); $('#scrim').hidden = true; $('#menu-btn').setAttribute('aria-expanded', 'false');
  if (name !== 'play' && window.phishyHide) phishyHide();
  const after = PENDING; PENDING = null;
  try { await view(arg); } catch (e) { console.error(e); mount(h('div', { class: 'card' }, h('h2', {}, tr('Ops, qualcosa non ha funzionato')), h('p', { class: 'muted' }, tr('Controlla la connessione e riprova.')))); }
  if (after) after();
  window.scrollTo({ top: 0 });
  if (window.phishyOnRoute) phishyOnRoute(VIEWS[name] ? name : 'welcome');
}

function go(hash, after) {
  PENDING = after || null;
  if (location.hash === hash) route(); else location.hash = hash;
}

const pageHead = (eyebrow, title, text) => h('div', { class: 'page-head' }, h('span', { class: 'eyebrow' }, eyebrow), h('h1', {}, title), text && h('p', {}, text));
const levelPill = (l) => h('span', { class: `pill ${['', 'mint', 'sun', 'pink'][l]}` }, ['', tr('Base'), tr('Intermedio'), tr('Avanzato')][l]);
const stars = (n) => '★'.repeat(n) + '☆'.repeat(3 - n);
