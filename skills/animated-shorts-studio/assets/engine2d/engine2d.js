// Flat Shorts engine: fast-cut 2D explainer Shorts on a 1080x1920 canvas.
// Every frame is a pure function of (board, frame index): no Math.random(), so renders repeat exactly.
// The board comes from scripts/flat_short.py (storyboard + timings); this file only draws.

const DW = 1080, DH = 1920; // design space; scaled to the output size
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const easeOut = (t) => 1 - Math.pow(1 - clamp(t, 0, 1), 3);
const backOut = (t) => { t = clamp(t, 0, 1); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
const HAND = '"Hand", "Comic Sans MS", cursive';
const BOLD = '"Inter Black", "Inter", "Arial Black", "DejaVu Sans", sans-serif';
const EMOJI = '"Noto Color Emoji", "Apple Color Emoji", "Segoe UI Emoji", sans-serif';

export class Flat {
  constructor(canvas, board) {
    this.c = canvas; this.g = canvas.getContext('2d'); this.b = board;
    this.fps = board.fps || 30; this.k = canvas.width / DW;
    this.a = board.art; this.ink = board.art.ink || '#141824';
    this.stickerCache = new Map();
    const gc = document.createElement('canvas'); gc.width = gc.height = 160; const gx = gc.getContext('2d'); const d = gx.createImageData(160, 160);
    for (let i = 0; i < d.data.length; i += 4) { const v = hash(i * 0.73) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
    gx.putImageData(d, 0, 0); this.grain = this.g.createPattern(gc, 'repeat');
  }

  // ---------- primitives ----------
  label(text, x, y, size, t, { color, rot = -3, align = 'center', maxW = 900, maxH = 620 } = {}) {
    if (!text) return; const g = this.g; const p = backOut(t / 0.35);
    if (p <= 0) return;
    g.save(); g.translate(x, y); g.rotate((rot * Math.PI) / 180); g.scale(p, p);
    let s = size; g.font = `${s}px ${HAND}`;
    const lines = String(text).toUpperCase().split('\n');
    maxH = Math.min(maxH, 2 * Math.min(y - 40, DH * 0.86 - y));
    while ((Math.max(...lines.map((l) => g.measureText(l).width)) > maxW || lines.length * s * 1.02 > maxH) && s > 40) { s -= 4; g.font = `${s}px ${HAND}`; }
    g.textAlign = align; g.textBaseline = 'middle'; g.lineJoin = 'round';
    lines.forEach((l, i) => {
      const ly = (i - (lines.length - 1) / 2) * s * 1.02;
      g.lineWidth = s * 0.16; g.strokeStyle = this.ink; g.strokeText(l, 0, ly);
      g.fillStyle = color || this.a.accent; g.fillText(l, 0, ly);
    });
    g.restore();
  }

  sticker(emoji, size) { // emoji with a white sticker border and dark ink edge, cached per size
    const key = `${emoji}|${size}`; if (this.stickerCache.has(key)) return this.stickerCache.get(key);
    const pad = Math.ceil(size * 0.25), S = Math.ceil(size * 1.3 + pad * 2);
    const base = document.createElement('canvas'); base.width = base.height = S; const b = base.getContext('2d');
    b.font = `${size}px ${EMOJI}`; b.textAlign = 'center'; b.textBaseline = 'middle'; b.fillText(emoji, S / 2, S / 2 + size * 0.06);
    const out = document.createElement('canvas'); out.width = out.height = S; const o = out.getContext('2d');
    const ring = (r, filter) => { o.filter = filter; for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; o.drawImage(base, Math.cos(a) * r, Math.sin(a) * r); } o.filter = 'none'; };
    ring(size * 0.075, 'brightness(0)');
    ring(size * 0.05, 'brightness(0) invert(1)');
    o.drawImage(base, 0, 0);
    this.stickerCache.set(key, out); return out;
  }

  icon(emoji, x, y, size, t, { bob = 1, delay = 0, shadow = true } = {}) {
    if (!emoji) return; const g = this.g; const p = backOut((t - delay) / 0.4); if (p <= 0) return;
    const img = this.sticker(emoji, Math.round(size)); const by = Math.sin((t + delay) * 3.2) * 10 * bob;
    if (shadow) { g.save(); g.globalAlpha = 0.25 * p; g.fillStyle = '#000'; g.beginPath(); g.ellipse(x, y + size * 0.62, size * 0.38 * p, size * 0.07, 0, 0, Math.PI * 2); g.fill(); g.restore(); }
    g.save(); g.translate(x, y + by); g.rotate(Math.sin(t * 2.1 + delay) * 0.05); g.scale(p, p);
    g.drawImage(img, -img.width / 2, -img.height / 2); g.restore();
  }

  // ---------- backgrounds ----------
  fill(c) { this.g.fillStyle = c; this.g.fillRect(0, 0, DW, DH); }
  grad(top, bottom) { const gr = this.g.createLinearGradient(0, 0, 0, DH); gr.addColorStop(0, top); gr.addColorStop(1, bottom); this.g.fillStyle = gr; this.g.fillRect(0, 0, DW, DH); }
  dots(base, dot, t) {
    this.fill(base); const g = this.g; g.fillStyle = dot; const off = (t * 20) % 60;
    for (let y = -60; y < DH + 60; y += 60) for (let x = -60; x < DW + 60; x += 60) { g.beginPath(); g.arc(x + ((y / 60) % 2) * 30 + off, y + off, 5, 0, Math.PI * 2); g.fill(); }
  }
  stripes(base, stripe, t) {
    this.fill(base); const g = this.g; g.save(); g.fillStyle = stripe; g.translate(DW / 2, DH / 2); g.rotate(-0.6);
    const off = (t * 40) % 160; for (let x = -2000; x < 2000; x += 160) g.fillRect(x + off, -2000, 70, 4000); g.restore();
  }
  burst(base, ray, t) {
    this.fill(base); const g = this.g; g.save(); g.translate(DW / 2, DH * 0.45); g.rotate(t * 0.25); g.fillStyle = ray;
    for (let i = 0; i < 18; i++) { g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, 2400, (i / 18) * Math.PI * 2, ((i + 0.5) / 18) * Math.PI * 2); g.closePath(); g.fill(); }
    g.restore();
    const v = g.createRadialGradient(DW / 2, DH * 0.45, 100, DW / 2, DH * 0.45, 1300); v.addColorStop(0, 'rgba(255,255,255,0.18)'); v.addColorStop(1, 'rgba(0,0,0,0.25)'); g.fillStyle = v; g.fillRect(0, 0, DW, DH);
  }
  pattern(kind, t) {
    const a = this.a;
    if (kind === 'stripes') this.stripes(a.dark, a.dark2, t);
    else if (kind === 'burst') this.burst(a.pop, a.pop2, t);
    else this.dots(a.dark, a.dark2, t);
  }

  // Themed places behind the presenter. Each is drawn from shapes + emoji, tinted by the art direction.
  place(t, seed) {
    const g = this.g, a = this.a, P = a.place;
    const scene = { // sky, ground colour, ground height, decor emoji, particles
      ocean: ['#0d2b4a', '#06182b', '#1a3550', 0.86, ['🪸', '🐚', '🪨'], 'bubbles', ['🐟', '🐠']],
      lab: ['#2a3550', '#1c2438', '#3a4562', 0.84, ['🧪', '⚗️', '🔬'], 'none', []],
      space: ['#0b0b2a', '#1c1044', '#2a2050', 0.88, ['🪐', '🌑'], 'stars', ['☄️']],
      forest: ['#8fd3ff', '#d9f2ff', '#4f9a4a', 0.8, ['🌲', '🌳', '🍄'], 'leaves', ['🐦']],
      city: ['#ffb36b', '#ffd9a0', '#5a5f70', 0.84, ['🏢', '🏬', '🚕'], 'none', []],
      desert: ['#ffcf7a', '#fff0c8', '#e2b062', 0.8, ['🌵', '🏜️', '🦎'], 'heat', []],
      history: ['#e8d5ae', '#f4e7c9', '#b9975f', 0.84, ['🏛️', '📜', '🏺'], 'dust', []],
      home: ['#ffe2c2', '#fff3e3', '#c98a5a', 0.82, ['🪴', '🛋️', '🖼️'], 'none', []],
      sky: ['#6fc3ff', '#d6f0ff', '#8cc152', 0.88, ['☁️'], 'clouds', ['✈️']],
      farm: ['#9fdcff', '#e6f7ff', '#7cbf4f', 0.8, ['🌾', '🚜', '🐄'], 'leaves', ['🐝']],
    }[P] || [a.dark, a.dark2, a.dark2, 0.84, [], 'none', []];
    const [sky, sky2, ground, gy, decor, parts, swimmers] = scene; this.groundY = gy;
    this.grad(sky, sky2);
    if (P === 'ocean') { g.save(); g.globalAlpha = 0.09; g.fillStyle = '#bfe8ff'; for (let i = 0; i < 6; i++) { const x = 100 + i * 180 + Math.sin(t * 0.5 + i) * 30; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 120, 0); g.lineTo(x + 360, DH); g.lineTo(x + 200, DH); g.fill(); } g.restore(); }
    if (P === 'city') for (let i = 0; i < 9; i++) { const w = 110 + hash(i) * 60, h = 400 + hash(i + 3) * 500, x = i * 125 - 20; g.fillStyle = i % 2 ? '#3d4256' : '#4a5068'; g.fillRect(x, DH * gy - h, w, h); g.fillStyle = '#ffd98a'; for (let r = 0; r < h / 90 - 1; r++) for (let c = 0; c < 2; c++) if (hash(i * 9 + r * 3 + c) > 0.4) g.fillRect(x + 22 + c * 45, DH * gy - h + 40 + r * 90, 24, 36); }
    if (P === 'forest' || P === 'farm' || P === 'sky') { g.fillStyle = '#7fbf5f'; for (let i = 0; i < 4; i++) { g.beginPath(); g.arc(i * 380 - 60, DH * gy + 120, 420, Math.PI, 0); g.fill(); } }
    if (P === 'desert') { g.fillStyle = '#fff6c0'; g.beginPath(); g.arc(800, 420, 140, 0, Math.PI * 2); g.fill(); g.fillStyle = '#e9bf72'; g.beginPath(); g.ellipse(250, DH * gy + 40, 600, 160, 0, Math.PI, 0); g.fill(); }
    if (P === 'history') { g.fillStyle = '#d9c29a'; for (const x of [140, 940]) { g.fillRect(x - 55, 520, 110, DH * gy - 520); g.fillRect(x - 85, 490, 170, 50); } }
    // ground
    g.fillStyle = ground; g.beginPath(); g.moveTo(0, DH * gy); for (let x = 0; x <= DW; x += 60) g.lineTo(x, DH * gy + Math.sin(x * 0.01 + seed) * 14); g.lineTo(DW, DH); g.lineTo(0, DH); g.fill();
    g.strokeStyle = this.ink; g.lineWidth = 6; g.beginPath(); g.moveTo(0, DH * gy); for (let x = 0; x <= DW; x += 60) g.lineTo(x, DH * gy + Math.sin(x * 0.01 + seed) * 14); g.stroke();
    // particles
    g.save();
    if (parts === 'bubbles') { g.strokeStyle = 'rgba(200,240,255,0.6)'; g.lineWidth = 4; for (let i = 0; i < 26; i++) { const x = hash(i) * DW + Math.sin(t * 2 + i) * 12; const y = DH - ((t * (50 + hash(i + 1) * 70) + hash(i + 2) * DH) % DH); g.beginPath(); g.arc(x, y, 6 + hash(i + 3) * 12, 0, Math.PI * 2); g.stroke(); } }
    if (parts === 'stars') for (let i = 0; i < 90; i++) { g.globalAlpha = 0.4 + 0.6 * Math.abs(Math.sin(t * 2 + i)); g.fillStyle = '#fff'; g.fillRect(hash(i) * DW, hash(i + 7) * DH * gy, 4, 4); }
    if (parts === 'dust' || parts === 'heat') { g.fillStyle = 'rgba(255,255,255,0.5)'; for (let i = 0; i < 30; i++) { g.beginPath(); g.arc((hash(i) * DW + t * 25 * (1 + hash(i + 4))) % DW, hash(i + 9) * DH * 0.8, 3, 0, Math.PI * 2); g.fill(); } }
    if (parts === 'clouds' || parts === 'leaves') { g.globalAlpha = 0.9; g.font = `120px ${EMOJI}`; for (let i = 0; i < 3; i++) g.fillText('☁️', ((hash(i) * DW + t * 30 * (i + 1)) % (DW + 300)) - 150, 200 + i * 170); }
    if (parts === 'leaves') { g.globalAlpha = 1; g.font = `56px ${EMOJI}`; for (let i = 0; i < 8; i++) { const y = ((t * (60 + hash(i + 40) * 50) + hash(i + 41) * DH) % (DH * gy)); g.save(); g.translate(hash(i + 42) * DW + Math.sin(t * 1.5 + i) * 40, y); g.rotate(t + i); g.fillText('🍃', 0, 0); g.restore(); } }
    g.restore();
    for (let i = 0; i < (swimmers || []).length * 2; i++) { const e = swimmers[i % swimmers.length]; const sp = 90 + hash(i + seed) * 80; const x = ((hash(i + 11) * DW + t * sp) % (DW + 200)) - 100; this.icon(e, x, 250 + hash(i + 5 + seed) * 700, 70, 1, { bob: 0.6, shadow: false }); }
    // decor on the ground, left and right of the presenter
    decor.forEach((e, i) => { const x = [110, 970, 860, 230][i % 4]; this.icon(e, x, DH * gy - 45, 120 - (i % 2) * 25, 1, { bob: 0, shadow: false }); });
  }

  // The recurring presenter: simple 2D figure with ink outline, blinking and mouth driven by the voice.
  host(x, y, s, t, mouth, { point = 0, look = 0 } = {}) {
    const g = this.g, h = this.b.host || {}, ink = this.ink, lw = 7;
    g.save(); g.translate(x, y + Math.sin(t * 2.4) * 6); g.scale(s, s);
    g.lineJoin = 'round'; g.lineCap = 'round'; g.lineWidth = lw; g.strokeStyle = ink;
    const shape = (fn, fill) => { g.beginPath(); fn(); if (fill) { g.fillStyle = fill; g.fill(); } g.stroke(); };
    // legs + shoes
    for (const sx of [-1, 1]) { shape(() => { g.moveTo(sx * 28, 60); g.lineTo(sx * 32, 230); }); shape(() => g.ellipse(sx * 40, 236, 30, 14, 0, 0, Math.PI * 2), ink); }
    // body / coat
    shape(() => { g.moveTo(-95, 80); g.quadraticCurveTo(-110, -60, -55, -95); g.lineTo(55, -95); g.quadraticCurveTo(110, -60, 95, 80); g.quadraticCurveTo(0, 100, -95, 80); g.closePath(); }, h.coat || '#e9eef5');
    if (h.shirt) shape(() => { g.moveTo(-28, -95); g.lineTo(0, -20); g.lineTo(28, -95); }, h.shirt);
    shape(() => { g.moveTo(0, -40); g.lineTo(0, 75); });
    if (h.pocket !== false) shape(() => g.rect(35, -10, 34, 28), h.coat || '#e9eef5');
    // arms: left relaxed, right points toward an icon when asked
    shape(() => { g.moveTo(-80, -70); g.quadraticCurveTo(-125, -10, -112, 40); });
    shape(() => g.arc(-112, 48, 15, 0, Math.PI * 2), h.skin || '#f3d3b5');
    const pa = lerp(0.2, -1.1, easeOut(point)); const ex = 80 + Math.cos(pa) * 105, ey = -70 + Math.sin(pa) * 105 + 60 * (1 - point);
    shape(() => { g.moveTo(80, -70); g.quadraticCurveTo(lerp(125, 140, point), lerp(-10, -90, point), ex, ey); });
    shape(() => g.arc(ex, ey, 15, 0, Math.PI * 2), h.skin || '#f3d3b5');
    // head
    g.save(); g.translate(look * 8, 0);
    const hy = -205; const hairC = h.hair || '#2b1d14';
    if (h.hairStyle === 'bun') shape(() => g.arc(0, hy - 118, 36, 0, Math.PI * 2), hairC);
    if (h.hairStyle === 'long') shape(() => { g.ellipse(0, hy + 20, 118, 135, 0, Math.PI, 0); g.lineTo(118, hy + 90); g.lineTo(-118, hy + 90); g.closePath(); }, hairC);
    shape(() => g.arc(0, hy, 110, 0, Math.PI * 2), h.skin || '#f3d3b5');
    if (h.hairStyle !== 'bald') shape(() => { g.arc(0, hy, 110, Math.PI * 1.05, Math.PI * 1.95); g.quadraticCurveTo(20, hy - 50, -100, hy - 40); g.closePath(); }, hairC);
    if (h.hat === 'explorer' || h.hat === 'cowboy') { const hc = h.hatColor || '#8a6a3a'; shape(() => g.ellipse(0, hy - 78, 150, 26, 0, 0, Math.PI * 2), hc); shape(() => { g.moveTo(-80, hy - 82); g.quadraticCurveTo(-78, hy - 175, 0, hy - 170); g.quadraticCurveTo(78, hy - 175, 80, hy - 82); g.closePath(); }, hc); g.fillStyle = h.bandColor || '#3a2a1a'; g.fillRect(-79, hy - 112, 158, 20); }
    else if (h.hat === 'cap') { const hc = h.hatColor || '#d33'; shape(() => { g.arc(0, hy - 40, 112, Math.PI, 0); g.closePath(); }, hc); shape(() => g.ellipse(80, hy - 42, 90, 18, 0, 0, Math.PI * 2), hc); }
    else if (h.hat === 'tophat') { const hc = h.hatColor || '#1b1b22'; shape(() => g.ellipse(0, hy - 88, 135, 22, 0, 0, Math.PI * 2), hc); shape(() => g.rect(-75, hy - 250, 150, 162), hc); }
    else if (h.hat === 'crown') { shape(() => { g.moveTo(-80, hy - 85); g.lineTo(-90, hy - 190); g.lineTo(-40, hy - 130); g.lineTo(0, hy - 205); g.lineTo(40, hy - 130); g.lineTo(90, hy - 190); g.lineTo(80, hy - 85); g.closePath(); }, '#ffd23f'); }
    else if (h.hat === 'helmet') { shape(() => { g.arc(0, hy - 30, 125, Math.PI, 0); g.closePath(); }, h.hatColor || '#f2c14e'); }
    // face
    const blink = ((t + 0.7) % 3.3) < 0.12 ? 0.15 : 1;
    for (const sx of [-1, 1]) {
      g.fillStyle = ink; g.beginPath(); g.ellipse(sx * 38, hy + 5, 11, 15 * blink, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = 'rgba(240,120,110,0.35)'; g.beginPath(); g.ellipse(sx * 62, hy + 45, 20, 12, 0, 0, Math.PI * 2); g.fill();
      if (h.glasses) { g.lineWidth = 6; g.strokeStyle = ink; g.beginPath(); g.arc(sx * 38, hy + 5, 30, 0, Math.PI * 2); g.stroke(); }
    }
    if (h.glasses) { g.beginPath(); g.moveTo(-8, hy + 2); g.lineTo(8, hy + 2); g.stroke(); }
    g.lineWidth = lw; g.strokeStyle = ink;
    if (mouth > 0.12) shape(() => g.ellipse(0, hy + 58, 18, 6 + mouth * 20, 0, 0, Math.PI * 2), '#7a2b2b');
    else shape(() => { g.arc(0, hy + 44, 22, Math.PI * 0.2, Math.PI * 0.8); });
    g.restore(); g.restore();
  }

  captions(words, lt) {
    if (!words || !words.length || this.b.captions === false) return;
    const g = this.g; const per = this.b.captionWords || 3;
    let idx = words.findIndex((w) => lt < w.end + 0.08); if (idx < 0) idx = words.length - 1;
    if (lt < words[0].start - 0.05) return;
    const c0 = Math.floor(idx / per) * per; const chunk = words.slice(c0, c0 + per);
    const since = lt - chunk[0].start; const p = backOut(since / 0.18);
    let size = 92; g.font = `${size}px ${BOLD}`;
    const txt = chunk.map((w) => w.w.toUpperCase());
    const space = size * 0.3; let total = txt.reduce((s, w) => s + g.measureText(w).width, 0) + space * (txt.length - 1);
    while (total > 940 && size > 50) { size -= 4; g.font = `${size}px ${BOLD}`; total = txt.reduce((s, w) => s + g.measureText(w).width, 0) + space * (txt.length - 1); }
    // the bottom ~14% sits under the Shorts UI: keep the caption's lower edge above 0.86 (applied after sizing)
    let cy = this.b.captionY || (this.groundY && this.groundY < 1 ? this.groundY + 0.07 : 0.76);
    cy = Math.min(cy, 0.86 - (size * 0.6) / DH);
    g.save(); g.translate(DW / 2, DH * cy); g.scale(lerp(0.85, 1, p), lerp(0.85, 1, p));
    let x = -total / 2; g.textBaseline = 'middle'; g.lineJoin = 'round';
    txt.forEach((w, i) => {
      const active = c0 + i === idx && lt >= chunk[i].start - 0.05;
      g.lineWidth = size * 0.2; g.strokeStyle = this.ink; g.strokeText(w, x, 0);
      g.fillStyle = active ? this.a.caption : '#ffffff'; g.fillText(w, x, 0);
      x += g.measureText(w).width + space;
    });
    g.restore();
  }

  // ---------- shot templates ----------
  drawShot(s, lt, frame) {
    const a = this.a, d = s.duration, env = s.env ? s.env[Math.min(s.env.length - 1, Math.floor(lt * this.fps))] || 0 : 0;
    const seed = Number(String(s.id).replace(/\D/g, '')) || 1;
    switch (s.template) {
      case 'title': {
        this.pattern(s.bg || 'dots', lt);
        const words = s.words || []; const shown = words.filter((w) => lt >= w.start - 0.1).map((w) => w.w).join(' ');
        this.label(wrap(shown || s.label || '', 14), DW / 2, DH * 0.42, 150, 1, { color: '#ffffff', rot: -2 });
        if (s.icon) this.icon(s.icon, DW / 2, DH * 0.68, 260, lt, { delay: 0.2 });
        return false; // title carries its own words: no captions
      }
      case 'bigtext': {
        this.pattern(s.bg || 'burst', lt);
        const words = s.words || [];
        const text = words.length ? words.filter((w) => lt >= w.start - 0.1).map((w) => w.w).join(' ') : (s.label || '');
        this.label(wrap(text, 16), DW / 2, DH * 0.45, 130, 1, { color: '#ffffff', rot: -3 });
        if (s.icon) this.icon(s.icon, DW / 2, DH * 0.7, 220, lt, { delay: 0.3 });
        return false;
      }
      case 'versus': {
        const half = d * 0.45; const g = this.g;
        g.fillStyle = a.vsTop; g.fillRect(0, 0, DW, DH / 2); g.fillStyle = a.vsBottom; g.fillRect(0, DH / 2, DW, DH / 2);
        g.strokeStyle = this.ink; g.lineWidth = 10; g.beginPath(); g.moveTo(0, DH / 2); g.lineTo(DW, DH / 2); g.stroke();
        this.label(s.left || '', DW * 0.62, DH * 0.1, 90, lt, { color: '#ffffff' });
        this.icon(s.icon, DW * 0.3, DH * 0.26, 220, lt, { delay: 0.05 });
        if (lt > half * 0.6) {
          this.label(s.right || '', DW * 0.36, DH * 0.6, 90, lt - half * 0.6, { color: '#ffffff' });
          this.icon(s.icon2 || s.icon, DW * 0.7, DH * 0.82, 220, lt - half * 0.6, {});
        }
        const p = backOut((lt - 0.15) / 0.3); if (p > 0) { g.save(); g.translate(DW / 2, DH / 2); g.scale(p, p); g.fillStyle = a.accent; g.strokeStyle = this.ink; g.lineWidth = 10; g.beginPath(); g.arc(0, 0, 80, 0, Math.PI * 2); g.fill(); g.stroke(); g.restore(); this.label('VS', DW / 2, DH / 2, 90, 1, { color: '#ffffff', rot: 0 }); }
        if (s.stamp) this.stamp(s.stamp, DW / 2, DH * 0.3, lt - d * 0.55);
        return true;
      }
      case 'icon': case 'stamp': {
        this.pattern(s.bg || 'stripes', lt);
        this.label(s.label, DW / 2, DH * 0.17, 120, lt);
        this.icon(s.icon, DW / 2, DH * 0.42, 380, lt, { delay: 0.08 });
        if (s.template === 'stamp' || s.stamp) this.stamp(s.stamp || s.label, DW / 2, DH * 0.44, lt - Math.min(0.6, d * 0.4));
        return true;
      }
      case 'closeup': {
        this.place(lt, seed);
        this.groundY = 0.81; // close-up: captions sit low, over the coat, never on the face
        const zoom = lerp(1.9, 2.05, lt / d);
        this.host(DW / 2, DH * 0.66 + 170 * zoom, zoom, lt, env, { look: Math.sin(lt) * 0.5 });
        this.label(s.label, DW / 2, DH * 0.12, 110, lt);
        return true;
      }
      default: { // 'host': presenter in the themed place, optional prop icon they point at
        this.place(lt, seed);
        const side = seed % 2 ? 1 : -1; const hasIcon = !!s.icon;
        this.host(DW / 2 - (hasIcon ? side * 150 : 0), DH * this.groundY - 250 * 1.25, 1.25, lt, env, { point: hasIcon ? clamp((lt - 0.2) / 0.4, 0, 1) * (side > 0 ? 1 : 0.6) : 0 });
        if (hasIcon) this.icon(s.icon, DW / 2 + side * 255, DH * 0.4, 230, lt, { delay: 0.25 });
        this.label(s.label, DW / 2, DH * 0.12, 110, lt);
        return true;
      }
    }
  }

  stamp(text, x, y, t) {
    if (t <= 0 || !text) return; const g = this.g; const p = clamp(t / 0.16, 0, 1); const sc = lerp(2.4, 1, easeOut(p));
    g.save(); g.translate(x, y); g.rotate(-0.22); g.scale(sc, sc); g.globalAlpha = p;
    g.font = `120px ${HAND}`; const w = g.measureText(String(text).toUpperCase()).width + 70;
    g.strokeStyle = this.a.stamp || '#ff3b5c'; g.lineWidth = 12; g.strokeRect(-w / 2, -80, w, 160);
    g.fillStyle = this.a.stamp || '#ff3b5c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(text).toUpperCase(), 0, 6);
    g.restore();
  }

  renderFrame(frame) {
    const t = frame / this.fps; const shots = this.b.shots;
    // the shot is the last one that has started by this frame (compared in whole frames, so rounding
    // in start/duration can never make a cut land a frame late)
    let i = 0; for (let j = 0; j < shots.length; j++) if (Math.round(shots[j].start * this.fps) <= frame) i = j;
    const s = shots[i]; const lt = t - s.start; const g = this.g;
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#000'; g.fillRect(0, 0, this.c.width, this.c.height);
    // cut style: a short zoom punch on every cut, plus a slow push through the shot
    const punch = 1 + 0.1 * (1 - easeOut(lt / 0.2)); const push = 1 + 0.03 * clamp(lt / s.duration, 0, 1);
    const z = punch * push; const rot = (i % 2 ? 1 : -1) * 0.015 * (1 - easeOut(lt / 0.2));
    g.setTransform(this.k, 0, 0, this.k, 0, 0);
    g.translate(DW / 2, DH / 2); g.rotate(rot); g.scale(z, z); g.translate(-DW / 2, -DH / 2);
    this.groundY = null; const caps = this.drawShot(s, lt, frame);
    g.setTransform(this.k, 0, 0, this.k, 0, 0);
    if (caps) this.captions(s.words, lt);
    // grain + vignette + fades
    g.save(); g.globalAlpha = this.a.grain ?? 0.06; g.globalCompositeOperation = 'overlay'; g.translate((frame * 37) % 160, (frame * 53) % 160); g.fillStyle = this.grain; g.fillRect(-160, -160, DW + 320, DH + 320); g.restore();
    const vg = g.createRadialGradient(DW / 2, DH / 2, DH * 0.3, DW / 2, DH / 2, DH * 0.75); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = vg; g.fillRect(0, 0, DW, DH);
    const fade = Math.max(clamp(1 - t / 0.2, 0, 1), clamp(1 - (this.b.total - t) / 0.35, 0, 1)); if (fade > 0) { g.fillStyle = `rgba(0,0,0,${fade})`; g.fillRect(0, 0, DW, DH); }
    return { shot: s.id, t };
  }
}

function wrap(text, n) { // greedy wrap by characters, for hand-lettered titles
  const out = []; let line = '';
  for (const w of String(text).split(/\s+/)) { if ((line + ' ' + w).trim().length > n && line) { out.push(line); line = w; } else line = (line + ' ' + w).trim(); }
  if (line) out.push(line); return out.join('\n');
}
