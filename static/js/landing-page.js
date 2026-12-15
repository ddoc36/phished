'use strict';
/* Landing page: spiega il progetto e porta alla home con il pulsante "Inizia". */

const LOGO_P = '<svg viewBox="0 0 64 64" width="32" height="32" aria-hidden="true"><path d="M20 10 H34 a12 12 0 0 1 0 24 H20" fill="none" stroke="#3df5a7" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path d="M20 10 V46 a9 9 0 0 0 18 0 V42" fill="none" stroke="#ff4d6d" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path d="M33 46 l5 -6 l5 6" fill="none" stroke="#ff4d6d" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/></svg>';

VIEWS.welcome = async () => {
  // "Inizia": se non ci conosciamo ancora, prima chiede il nome (si può saltare), poi apre la home.
  const start = async () => {
    let meta = null;
    try { meta = await api('/api/meta'); } catch (e) { /* offline: si va direttamente alla home */ }
    if (!meta || meta.name_asked) { go('#/home'); return; }
    const box = h('div', { class: 'name-modal', role: 'dialog', 'aria-modal': 'true', 'aria-label': tr('Come ti chiami?') },
      h('div', { class: 'name-modal-card' }, nameCard('', { welcome: true, onDone: () => { box.remove(); go('#/home'); } })));
    box.addEventListener('click', (e) => { if (e.target === box) box.remove(); });
    document.body.append(box);
    const field = box.querySelector('input'); if (field) field.focus();
  };
  const scrollTo = (id) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' });

  /* piccola email d'esempio: l'utente prova il gesto base del gioco */
  const verdict = h('p', { class: 'lp-verdict', 'aria-live': 'polite' }, tr('Tocca una risposta per provare.'));
  const answer = (isPhish) => {
    verdict.className = 'lp-verdict ' + (isPhish ? 'good' : 'bad');
    verdict.textContent = isPhish
      ? tr('Giusto! Il nome dice PayPal, ma l\'indirizzo è paypa1-sicurezza.com, con un 1 al posto della l. È phishing.')
      : tr('Guarda meglio il mittente: l\'indirizzo è paypa1-sicurezza.com, con un 1 al posto della l. È phishing.');
  };
  const mock = h('div', { class: 'lp-mail', role: 'group', 'aria-label': tr('Esempio di email sospetta') },
    h('div', { class: 'lp-mail-bar' }, h('span', {}), h('span', {}), h('span', {}), h('small', {}, tr('Posta in arrivo'))),
    h('div', { class: 'lp-mail-body' },
      h('div', { class: 'lp-from' }, h('small', {}, tr('Da')), h('b', {}, tr('Supporto PayPal')),
        h('code', {}, 'assistenza@paypa1-sicurezza.com')),
      h('h3', {}, tr('Azione richiesta: il tuo conto è limitato')),
      h('p', {}, tr('Abbiamo rilevato un accesso insolito. Per evitare la sospensione del conto, conferma subito i tuoi dati entro 24 ore.')),
      h('span', { class: 'lp-fake-btn' }, tr('Verifica il conto ora')),
      h('div', { class: 'lp-choices' },
        h('button', { class: 'btn ghost small', type: 'button', onclick: () => answer(false) }, tr('Legittima')),
        h('button', { class: 'btn pink small', type: 'button', onclick: () => answer(true) }, tr('Phishing'))),
      verdict));

  const feat = (ico, title, text) => h('article', { class: 'lp-feat' }, h('span', { class: 'ico', 'aria-hidden': 'true' }, ico), h('h3', {}, title), h('p', {}, text));

  mount(h('div', { class: 'lp' },
    h('header', { class: 'lp-top' },
      h('a', { class: 'brand', href: '#/welcome', 'aria-label': 'Phished!' }, h('span', { class: 'brand-logo', html: LOGO_P }), h('span', { class: 'brand-name' }, tr('Phish'), h('b', {}, 'ed!'))),
      h('nav', { class: 'lp-links', 'aria-label': tr('Sezioni della pagina') },
        h('button', { type: 'button', onclick: () => scrollTo('lp-progetto') }, tr('Il progetto')),
        h('button', { type: 'button', onclick: () => scrollTo('lp-come') }, tr('Come funziona')),
        h('button', { type: 'button', onclick: () => scrollTo('lp-dentro') }, tr('Cosa trovi'))),
      h('div', { class: 'row', style: { gap: '8px' } },
        h('button', { class: 'btn small', type: 'button', onclick: start }, tr('Inizia')))),

    h('section', { class: 'lp-hero' },
      h('div', { class: 'lp-hero-text' },
        h('span', { class: 'eyebrow' }, tr('Gioco educativo anti-phishing')),
        h('h1', {}, tr('Non farti '), h('span', {}, tr('pescare.'))),
        h('p', {}, tr('Phished! ti allena a riconoscere le truffe online con messaggi finti ma realistici: email, SMS, chiamate e QR code. Giochi, sbagli senza rischi e impari gli indizi che contano.')),
        h('div', { class: 'row' },
          h('button', { class: 'btn lp-start', type: 'button', onclick: start }, tr('Inizia')),
          h('button', { class: 'btn ghost', type: 'button', onclick: () => scrollTo('lp-progetto') }, tr('Scopri il progetto'))),
        h('small', {}, tr('Gratis, senza registrazione. I progressi si salvano da soli.'))),
      mock),

    h('section', { class: 'lp-strip', 'aria-label': tr('In breve') },
      h('div', {}, h('b', {}, '1000'), h('span', {}, tr('casi realistici da risolvere'))),
      h('div', {}, h('b', {}, '4'), h('span', {}, tr('canali: email, SMS, chiamate, QR'))),
      h('div', {}, h('b', {}, '70+'), h('span', {}, tr('marchi noti nelle simulazioni'))),
      h('div', {}, h('b', {}, '0'), h('span', {}, tr('account da creare')))),

    h('section', { class: 'lp-sec', id: 'lp-progetto' },
      h('div', { class: 'lp-sec-head' }, h('span', { class: 'eyebrow' }, tr('Il progetto')), h('h2', {}, tr('Il phishing funziona perché ha fretta'))),
      h('div', { class: 'lp-cols' },
        h('p', {}, tr('Un messaggio finto che sembra arrivare dalla tua banca, dal corriere o dal tuo capo. Ti mette ansia, ti chiede di cliccare, pagare o inserire una password. Basta un attimo di distrazione.')),
        h('p', {}, tr('Leggere una guida non basta: l\'occhio si allena con la pratica. Phished! è un simulatore: ogni caso è nuovo, il messaggio sembra vero e dopo la tua risposta ti mostriamo quali indizi c\'erano e perché.')),
        h('p', {}, tr('Non serve essere esperti. Si parte da zero con un tutorial di due minuti, poi la difficoltà cresce insieme a te.')))),

    h('section', { class: 'lp-sec', id: 'lp-come' },
      h('div', { class: 'lp-sec-head' }, h('span', { class: 'eyebrow' }, tr('Come funziona')), h('h2', {}, tr('Tre passi, ogni volta'))),
      h('ol', { class: 'steps' },
        h('li', {}, h('b', {}, tr('Leggi il messaggio')), h('span', {}, tr('Ricevi un\'email, un SMS, un messaggio o una chiamata come nella vita reale, con mittente e indirizzo ben visibili.'))),
        h('li', {}, h('b', {}, tr('Controlla mittente e link')), h('span', {}, tr('Guarda chi scrive davvero. Tocca un link per vedere dove ti porterebbe, senza correre rischi.'))),
        h('li', {}, h('b', {}, tr('Decidi e scopri perché')), h('span', {}, tr('Scegli Legittimo o Phishing. Subito dopo ti spieghiamo ogni indizio e guadagni punti esperienza.'))))),

    h('section', { class: 'lp-sec', id: 'lp-dentro' },
      h('div', { class: 'lp-sec-head' }, h('span', { class: 'eyebrow' }, tr('Cosa trovi')), h('h2', {}, tr('Tutto per imparare giocando'))),
      h('div', { class: 'lp-feats' },
        feat('🎮', tr('Simulatore'), tr('Casella di posta con 1000 casi realistici, sfida quotidiana e tre livelli di difficoltà.')),
        feat('📱', tr('Altri canali'), tr('SMS, WhatsApp, chiamate e QR code: le truffe non arrivano solo per email.')),
        feat('🔬', tr('Link Lab'), tr('Un link può sembrare perfetto e portare altrove. Impara a trovare il dominio vero.')),
        feat('🎭', tr('Storie a bivi'), tr('Hai già cliccato? Scegli come reagire e scopri le conseguenze.')),
        feat('🎓', tr('Accademia'), tr('Lezioni brevi con quiz, dalle basi agli attacchi più avanzati.')),
        feat('📖', tr('Glossario'), tr('Ogni parola difficile spiegata in italiano semplice, con esempi e consigli.')))),

    h('section', { class: 'lp-sec lp-phishy' },
      h('div', { class: 'lp-phishy-art' }, mascot('happy')),
      h('div', { class: 'lp-sec-head' }, h('span', { class: 'eyebrow' }, tr('La mascotte')), h('h2', {}, tr('Phishy ti fa da guida')),
        h('p', {}, tr('Un pesce furbo con gli occhiali da detective. Ti dà un suggerimento quando sei bloccato, commenta le tue risposte e ti racconta curiosità sul phishing. Toccalo per parlarci.')),
        h('p', { class: 'muted' }, tr('Con il codice di salvataggio puoi riprendere i progressi su un altro dispositivo.')))),

    h('section', { class: 'lp-final' },
      h('h2', {}, tr('Pronto a smascherare la prossima truffa?')),
      h('p', {}, tr('Il primo caso ti aspetta. Ci vogliono due minuti.')),
      h('button', { class: 'btn lp-start', type: 'button', onclick: start }, tr('Inizia')))));
};
