'use strict';
/* Musica di sottofondo in stile "coding": lo-fi hip hop a 78 bpm, generata dal vivo con WebAudio
   (nessun file audio). Accordi tipo Rhodes, basso, cassa, rullante, hi-hat con swing, piccole
   melodie pentatoniche casuali con eco e un leggero fruscio di nastro. */

const music = (() => {
  const BPM = 78, STEP = 60 / BPM / 4;                 // durata di una semicroma
  const PROG = [                                       // due progressioni da 4 battute, in alternanza
    [{ b: 45, c: [57, 60, 64, 67, 71] }, { b: 41, c: [53, 57, 60, 64, 67] }, { b: 48, c: [55, 59, 60, 62, 64] }, { b: 43, c: [53, 57, 59, 62, 64] }],
    [{ b: 38, c: [53, 57, 60, 64, 67] }, { b: 43, c: [53, 57, 59, 62, 64] }, { b: 48, c: [55, 59, 60, 62, 64] }, { b: 45, c: [57, 60, 64, 67, 71] }],
  ];
  const SCALE = [69, 72, 74, 76, 79, 81, 84];          // la minore pentatonica
  const hz = (m) => 440 * Math.pow(2, (m - 69) / 12);

  const m = { on: false, vol: 0.5, playing: false, listeners: [] };
  let ctx, master, duck, volG, bus, echo, noiseBuf, analyser, timer, step = 0, nextT = 0, mel = 3;

  function pref(k, d) { try { const v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function setPref(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* ignora */ } }
  m.on = pref('ph-music', '1') === '1';
  m.vol = Math.max(0, Math.min(1, parseFloat(pref('ph-vol', '0.5')) || 0.5));

  function build() {
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -18; comp.ratio.value = 3;
    analyser = ctx.createAnalyser(); analyser.fftSize = 1024;
    volG = ctx.createGain(); duck = ctx.createGain(); master = ctx.createGain();
    volG.gain.value = m.vol * 0.9; duck.gain.value = 1; master.gain.value = 0.0001;
    master.connect(duck); duck.connect(volG); volG.connect(comp); comp.connect(analyser); analyser.connect(ctx.destination);
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 3800; lp.Q.value = 0.4;
    bus = ctx.createGain(); bus.connect(lp); lp.connect(master);
    const d = ctx.createDelay(1); d.delayTime.value = STEP * 3;
    const fb = ctx.createGain(); fb.gain.value = 0.36;
    const dl = ctx.createBiquadFilter(); dl.type = 'lowpass'; dl.frequency.value = 1900;
    echo = ctx.createGain(); echo.gain.value = 0.55;
    echo.connect(d); d.connect(dl); dl.connect(fb); fb.connect(d); dl.connect(lp);
    noiseBuf = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const data = noiseBuf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const hiss = ctx.createBufferSource(); hiss.buffer = noiseBuf; hiss.loop = true;
    const hf = ctx.createBiquadFilter(); hf.type = 'bandpass'; hf.frequency.value = 3200; hf.Q.value = 0.5;
    const hg = ctx.createGain(); hg.gain.value = 0.0035;
    hiss.connect(hf); hf.connect(hg); hg.connect(master); hiss.start();
  }

  function env(g, t, a, d, peak) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + a);
    g.gain.exponentialRampToValueAtTime(0.0001, t + a + d);
  }
  function tone(type, f, t, a, d, peak, dest, detune) {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.type = type; o.frequency.value = f; if (detune) o.detune.value = detune;
    env(g, t, a, d, peak); o.connect(g); g.connect(dest); o.start(t); o.stop(t + a + d + 0.05);
  }
  function noise(t, dur, type, freq, peak) {
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noiseBuf; f.type = type; f.frequency.value = freq;
    env(g, t, 0.002, dur, peak); s.connect(f); f.connect(g); g.connect(bus);
    s.start(t, Math.random() * 1.5); s.stop(t + dur + 0.05);
  }
  const kick = (t) => {
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(44, t + 0.12);
    env(g, t, 0.003, 0.26, 0.55); o.connect(g); g.connect(bus); o.start(t); o.stop(t + 0.4);
  };
  const snare = (t) => { noise(t, 0.16, 'bandpass', 1800, 0.14); tone('triangle', 185, t, 0.002, 0.1, 0.1, bus); };
  const hat = (t, v) => noise(t, 0.04, 'highpass', 7200, 0.03 * v);
  function chord(c, t, vel) {
    c.c.forEach((n, i) => {
      const dt = t + i * 0.012;
      tone('sine', hz(n), dt, 0.012, 1.7, 0.05 * vel, bus, i % 2 ? 5 : -5);
      tone('triangle', hz(n + 12), dt, 0.004, 0.45, 0.011 * vel, bus, 8);
    });
  }
  function bass(c, t) { tone('sine', hz(c.b), t, 0.01, 0.5, 0.26, bus); tone('triangle', hz(c.b), t, 0.01, 0.3, 0.05, bus); }
  function pluck(t) {
    mel = Math.max(0, Math.min(SCALE.length - 1, mel + [-2, -1, -1, 0, 1, 1, 2][Math.floor(Math.random() * 7)]));
    const f = hz(SCALE[mel]);
    tone('triangle', f, t, 0.004, 0.55, 0.065, bus); tone('sine', f * 2, t, 0.004, 0.25, 0.012, echo);
    tone('triangle', f, t, 0.004, 0.55, 0.03, echo);
  }

  function playStep(i, t) {
    const s = i % 16, c = PROG[Math.floor(i / 64) % PROG.length][Math.floor(i / 16) % 4], r = Math.random();
    if (s === 0) chord(c, t, 1); else if (s === 10) chord(c, t, 0.5);
    if (s === 0 || (s === 7 && r < 0.75) || (s === 10 && r < 0.85) || (s === 14 && r < 0.3)) bass(c, t);
    if (s === 0 || s === 10 || (s === 7 && r < 0.3)) kick(t);
    if (s === 4 || s === 12) snare(t);
    if (s % 2 === 0) hat(t, s % 4 === 0 ? 1 : 0.55); else if (r < 0.25) hat(t, 0.3);
    if ([2, 3, 6, 8, 11, 14].includes(s) && r < 0.33) pluck(t);
  }

  function tick() {
    while (nextT < ctx.currentTime + 0.16) {
      playStep(step, nextT + (step % 2 ? STEP * 0.14 : 0));     // swing sulle semicrome dispari
      nextT += STEP; step++;
    }
  }

  function emit() { m.listeners.forEach((fn) => { try { fn(m); } catch (e) { /* ignora */ } }); }

  m.start = async () => {
    if (m.playing) return;
    try {
      if (!ctx) build();
      await ctx.resume();
      m.playing = true; nextT = ctx.currentTime + 0.1;
      master.gain.cancelScheduledValues(ctx.currentTime);
      master.gain.setValueAtTime(master.gain.value, ctx.currentTime);
      master.gain.linearRampToValueAtTime(0.9, ctx.currentTime + 1.5);
      clearInterval(timer); timer = setInterval(tick, 30);
    } catch (e) { m.playing = false; }
    emit();
  };
  m.stop = () => {
    if (!m.playing) return;
    m.playing = false; clearInterval(timer);
    master.gain.cancelScheduledValues(ctx.currentTime);
    master.gain.setValueAtTime(master.gain.value, ctx.currentTime);
    master.gain.linearRampToValueAtTime(0.0001, ctx.currentTime + 0.5);
    setTimeout(() => { if (!m.playing) ctx.suspend(); }, 600);
    emit();
  };
  m.toggle = () => { m.on = !m.on; setPref('ph-music', m.on ? '1' : '0'); if (m.on) m.start(); else m.stop(); emit(); return m.on; };
  m.setVol = (v) => {
    m.vol = Math.max(0, Math.min(1, v)); setPref('ph-vol', String(m.vol));
    if (volG) volG.gain.setTargetAtTime(m.vol * 0.9, ctx.currentTime, 0.05);
  };
  m.duck = (on) => { if (duck) duck.gain.setTargetAtTime(on ? 0.28 : 1, ctx.currentTime, 0.12); };
  m.onChange = (fn) => m.listeners.push(fn);
  m.level = () => {                                    // livello effettivo del segnale (per i test)
    if (!analyser) return 0;
    const buf = new Float32Array(analyser.fftSize); analyser.getFloatTimeDomainData(buf);
    return Math.sqrt(buf.reduce((a, x) => a + x * x, 0) / buf.length);
  };

  /* La musica parte al primo tocco (i browser vietano l'audio automatico) e si ferma se la scheda è in background. */
  const unlock = () => { if (m.on) m.start(); removeEventListener('pointerdown', unlock); removeEventListener('keydown', unlock); };
  addEventListener('pointerdown', unlock); addEventListener('keydown', unlock);
  document.addEventListener('visibilitychange', () => {
    if (!ctx || !m.playing) return;
    if (document.hidden) ctx.suspend(); else ctx.resume();
  });
  return m;
})();
