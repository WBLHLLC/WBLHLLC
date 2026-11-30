// Animated Shorts Studio — deterministic Three.js episode renderer.
// Everything on screen is a pure function of (episode, timeline, frame index),
// so any frame can be re-rendered identically. No Math.random() anywhere.
import * as THREE from 'three';

// ---------- small helpers ----------
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2); // easeInOutCubic
const easeOut = (t) => 1 - Math.pow(1 - t, 3);
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function strHash(s) { let h = 0; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) | 0; return Math.abs(h); }
function noise1(t, seed = 0) { // smooth deterministic 1D noise in [-1,1]
  const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f);
  return lerp(hash(i + seed * 17.3), hash(i + 1 + seed * 17.3), u) * 2 - 1;
}
const col = (c, fallback = '#888888') => new THREE.Color(c || fallback);

// ---------- materials ----------
let TOON_GRADIENT = null;
function toonGradient() {
  if (TOON_GRADIENT) return TOON_GRADIENT;
  const data = new Uint8Array([90, 160, 225, 255]);
  TOON_GRADIENT = new THREE.DataTexture(data, data.length, 1, THREE.RedFormat);
  TOON_GRADIENT.minFilter = TOON_GRADIENT.magFilter = THREE.NearestFilter;
  TOON_GRADIENT.needsUpdate = true; TOON_GRADIENT.userData.shared = true;
  return TOON_GRADIENT;
}
const matCache = new Map();
function toon(color, opts = {}) {
  const key = `${color}|${opts.emissive || ''}|${opts.flat ? 1 : 0}`;
  if (matCache.has(key)) return matCache.get(key);
  const m = opts.flat
    ? new THREE.MeshBasicMaterial({ color: col(color) })
    : new THREE.MeshToonMaterial({ color: col(color), gradientMap: toonGradient() });
  if (opts.emissive) { m.emissive = col(opts.emissive); m.emissiveIntensity = opts.emissiveIntensity ?? 1; }
  m.userData.shared = true; matCache.set(key, m);
  return m;
}
const OUTLINE_MAT = new THREE.MeshBasicMaterial({ color: 0x15110f, side: THREE.BackSide }); OUTLINE_MAT.userData.shared = true;

function mesh(geo, color, { outline = 0.0, shadow = true, emissive, flat } = {}) {
  const m = new THREE.Mesh(geo, toon(color, { emissive, flat }));
  m.castShadow = shadow; m.receiveShadow = true;
  if (outline > 0) { // inverted-hull outline: cheap, reads well on phones
    const o = new THREE.Mesh(geo, OUTLINE_MAT);
    o.scale.setScalar(1 + outline);
    o.castShadow = false;
    m.add(o);
  }
  return m;
}

function textTexture(text, { bg = '#f4e3c1', fg = '#2b1d14', font = 'bold 120px "DejaVu Sans", Arial', w = 1024, h = 256, border = '#2b1d14' } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  if (border) { g.lineWidth = 14; g.strokeStyle = border; g.strokeRect(7, 7, w - 14, h - 14); }
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  let size = parseInt(font.match(/(\d+)px/)?.[1] || 120, 10);
  const fam = font.replace(/\d+px/, '');
  const lines = String(text).split('\n');
  do { g.font = fam.replace('bold', `bold ${size}px`); size -= 4; }
  while ((Math.max(...lines.map((l) => g.measureText(l).width)) > w * 0.88 || lines.length * size * 1.15 > h * 0.84) && size > 16);
  const lh = (size + 4) * 1.15;
  lines.forEach((l, i) => g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * lh));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// ---------- painted textures (flat colour, dark seams; tinted by material colour) ----------
// Grey-scale canvases multiplied by the mesh colour, so one texture serves every palette.
const TEX_CACHE = new Map();
function paintTex(kind) {
  if (TEX_CACHE.has(kind)) return TEX_CACHE.get(kind);
  const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d');
  const grey = (v) => { const x = Math.round(clamp(v, 0, 1) * 255); return `rgb(${x},${x},${x})`; };
  const seam = 0.42;
  if (kind === 'cobble') {
    g.fillStyle = grey(seam); g.fillRect(0, 0, N, N);
    const rows = 12, rh = N / rows;
    for (let r = 0; r < rows; r++) {
      let x = (r % 2) * rh * 0.5 - rh; let i = 0;
      while (x < N + rh) {
        const w = rh * (0.85 + hash(r * 31 + i * 7) * 0.45); const v = 0.78 + hash(r * 13 + i * 3) * 0.2;
        g.fillStyle = grey(v); const pad = rh * 0.09; const rr = rh * 0.3;
        g.beginPath(); g.roundRect(x + pad, r * rh + pad, w - pad * 2, rh - pad * 2, rr); g.fill();
        g.fillStyle = grey(v + 0.08); g.beginPath(); g.roundRect(x + pad * 2, r * rh + pad * 1.6, (w - pad * 4) * 0.6, rh * 0.18, rr * 0.4); g.fill();
        x += w; i++;
      }
    }
  } else if (kind === 'siding') {
    g.fillStyle = grey(0.95); g.fillRect(0, 0, N, N);
    for (let y = 0; y < N; y += N / 16) { g.fillStyle = grey(0.8); g.fillRect(0, y + N / 16 - 6, N, 4); g.fillStyle = grey(0.6); g.fillRect(0, y + N / 16 - 2, N, 2); }
  } else if (kind === 'brick') {
    g.fillStyle = grey(0.62); g.fillRect(0, 0, N, N);
    const rows = 16, rh = N / rows, bw = N / 4;
    for (let r = 0; r < rows; r++) for (let i = -1; i < 5; i++) { g.fillStyle = grey(0.82 + hash(r * 17 + i) * 0.16); g.fillRect(i * bw + (r % 2) * bw / 2 + 3, r * rh + 3, bw - 6, rh - 6); }
  } else if (kind === 'plaster') {
    g.fillStyle = grey(0.93); g.fillRect(0, 0, N, N);
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(0,0,0,${0.012 + hash(i) * 0.012})`; g.beginPath(); g.ellipse(hash(i + 1) * N, hash(i + 2) * N, 20 + hash(i + 3) * 60, 10 + hash(i + 4) * 30, hash(i + 5) * 3, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = grey(0.7); g.fillRect(0, N - 3, N, 3); g.fillRect(N - 3, 0, 3, N);
  } else if (kind === 'planks') {
    g.fillStyle = grey(0.5); g.fillRect(0, 0, N, N);
    const rows = 8, rh = N / rows;
    for (let r = 0; r < rows; r++) for (let i = -1; i < 3; i++) { const off = hash(r * 5) * N; g.fillStyle = grey(0.8 + hash(r * 9 + i) * 0.16); g.fillRect(((i * N / 2 + off) % (N * 1.5)) - N / 4 + 2, r * rh + 2, N / 2 - 4, rh - 4); }
  } else if (kind === 'asphalt') {
    g.fillStyle = grey(0.9); g.fillRect(0, 0, N, N);
    for (let i = 0; i < 2500; i++) { g.fillStyle = grey(0.75 + hash(i * 1.7) * 0.3); g.fillRect(hash(i * 2.3) * N, hash(i * 3.1) * N, 3, 3); }
  } else if (kind === 'grass') {
    g.fillStyle = grey(0.92); g.fillRect(0, 0, N, N);
    for (let i = 0; i < 900; i++) { const x = hash(i * 1.3) * N, y = hash(i * 2.9) * N; g.strokeStyle = grey(0.7 + hash(i) * 0.15); g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (hash(i + 9) - 0.5) * 8, y - 10); g.stroke(); }
  } else if (kind === 'tiles') {
    g.fillStyle = grey(0.55); g.fillRect(0, 0, N, N);
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.fillStyle = grey(0.86 + hash(i * 4 + j) * 0.1); g.fillRect(i * N / 4 + 3, j * N / 4 + 3, N / 4 - 6, N / 4 - 6); }
  } else { g.fillStyle = '#fff'; g.fillRect(0, 0, N, N); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.userData.shared = true; TEX_CACHE.set(kind, t); return t;
}
const PAINT_MATS = new Map();
function paintedMat(color, kind) {
  const key = `${color}|${kind}`; if (PAINT_MATS.has(key)) return PAINT_MATS.get(key);
  const m = new THREE.MeshToonMaterial({ color: col(color), map: paintTex(kind), gradientMap: toonGradient() });
  m.userData.shared = true; PAINT_MATS.set(key, m); return m;
}
// tbox: a box whose UVs are in metres / tile, so texture density is constant whatever its size.
function tboxGeo(w, h, d, tile = 2) {
  const geo = new THREE.BoxGeometry(w, h, d); const uv = geo.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]]; // px nx py ny pz nz
  for (let f = 0; f < 6; f++) for (let v = 0; v < 4; v++) { const i = f * 4 + v; uv.setXY(i, uv.getX(i) * dims[f][0] / tile, uv.getY(i) * dims[f][1] / tile); }
  return geo;
}
function tbox(w, h, d, color, kind, tile = 2) {
  const m = new THREE.Mesh(tboxGeo(w, h, d, tile), paintedMat(color, kind)); m.castShadow = true; m.receiveShadow = true; return m;
}
function tplane(w, h, color, kind, tile = 2) {
  const geo = new THREE.PlaneGeometry(w, h); const uv = geo.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / tile, uv.getY(i) * h / tile);
  const m = new THREE.Mesh(geo, paintedMat(color, kind)); m.receiveShadow = true; return m;
}

// ---------- characters ----------
// An original, simple stylised figure. Proportions are driven by the character
// spec so every channel can give its cast its own silhouette.
export function buildCharacter(spec = {}) {
  const s = {
    skin: '#f0c4a0', outfit: '#3a5a8c', pants: '#2f2f38', shoes: '#1d1a18', hair: '#3b2a1a',
    hat: 'none', hatColor: '#5a3d2b', height: 1.0, build: 'regular', headSize: 1.0,
    mustache: false, glasses: false, beard: false, eyeColor: '#15110f', blush: true, ...spec,
  };
  const OUT = 0.045;
  const root = new THREE.Group();
  const body = new THREE.Group(); root.add(body);
  const widen = s.build === 'round' ? 1.35 : s.build === 'slim' ? 0.85 : s.build === 'broad' ? 1.2 : 1.0;
  const H = s.height;

  // legs (pivot at hip)
  const legLen = 0.62 * H, legR = 0.085 * Math.sqrt(widen);
  const mkLeg = (x) => {
    const pivot = new THREE.Group(); pivot.position.set(x, legLen + 0.05, 0);
    const leg = mesh(new THREE.CapsuleGeometry(legR, legLen - 2 * legR, 4, 10), s.pants, { outline: OUT });
    leg.position.y = -legLen / 2; pivot.add(leg);
    const shoe = mesh(new THREE.SphereGeometry(0.11, 14, 10), s.shoes, { outline: OUT });
    shoe.scale.set(1, 0.6, 1.5); shoe.position.set(0, -legLen + 0.02, 0.05); pivot.add(shoe);
    body.add(pivot); return pivot;
  };
  const legL = mkLeg(0.11 * widen), legR_ = mkLeg(-0.11 * widen);

  // torso
  const torsoH = 0.62 * H, torsoR = 0.24 * widen;
  const torso = mesh(new THREE.CapsuleGeometry(torsoR, torsoH - 2 * torsoR * 0.6, 6, 16), s.outfit, { outline: OUT });
  torso.scale.z = 0.78; torso.position.y = legLen + torsoH / 2 + 0.02; body.add(torso);

  // arms (pivot at shoulder)
  const armLen = 0.52 * H;
  const shoulderY = legLen + torsoH * 0.92;
  const mkArm = (side) => {
    const pivot = new THREE.Group(); pivot.position.set(side * (torsoR + 0.05), shoulderY, 0);
    const arm = mesh(new THREE.CapsuleGeometry(0.065, armLen - 0.13, 4, 10), s.outfit, { outline: OUT });
    arm.position.y = -armLen / 2; pivot.add(arm);
    const hand = mesh(new THREE.SphereGeometry(0.075, 12, 10), s.skin, { outline: OUT });
    hand.position.y = -armLen; pivot.add(hand);
    pivot.rotation.z = side * 0.12;
    body.add(pivot); return pivot;
  };
  const armL = mkArm(1), armR = mkArm(-1);

  // head
  const head = new THREE.Group();
  const headR = 0.3 * s.headSize;
  head.position.y = shoulderY + 0.07 + headR; body.add(head);
  const skull = mesh(new THREE.SphereGeometry(headR, 28, 20), s.skin, { outline: OUT });
  skull.scale.set(1, 1.05, 0.95); head.add(skull);
  const nose = mesh(new THREE.SphereGeometry(headR * 0.16, 12, 10), s.skin, { outline: OUT * 0.6 });
  nose.position.set(0, -headR * 0.05, headR * 0.95); nose.scale.set(1, 0.9, 1.1); head.add(nose);
  const eyes = [];
  for (const x of [-1, 1]) {
    const eye = new THREE.Group(); eye.position.set(x * headR * 0.34, headR * 0.15, headR * 0.86);
    const white = mesh(new THREE.SphereGeometry(headR * 0.17, 14, 12), '#fbfaf5', { shadow: false, flat: true });
    white.scale.z = 0.5; eye.add(white);
    const pupil = mesh(new THREE.SphereGeometry(headR * 0.095, 12, 10), s.eyeColor, { shadow: false, flat: true });
    pupil.position.z = headR * 0.07; eye.add(pupil);
    const glint = mesh(new THREE.SphereGeometry(headR * 0.03, 8, 6), '#ffffff', { shadow: false, flat: true });
    glint.position.set(headR * 0.03, headR * 0.04, headR * 0.15); eye.add(glint);
    head.add(eye); eyes.push(eye);
    const brow = mesh(new THREE.BoxGeometry(headR * 0.36, headR * 0.07, headR * 0.06), s.hair, { shadow: false });
    brow.position.set(x * headR * 0.34, headR * 0.42, headR * 0.86); brow.rotation.z = -x * 0.08; head.add(brow);
    eye.userData.brow = brow;
    if (s.blush) {
      const b = mesh(new THREE.CircleGeometry(headR * 0.12, 16), '#e98a7a', { shadow: false, flat: true });
      b.position.set(x * headR * 0.55, -headR * 0.15, headR * 0.83); b.rotation.y = x * 0.55;
      b.material = b.material.clone(); b.material.transparent = true; b.material.opacity = 0.45; head.add(b);
    }
  }
  const mouth = mesh(new THREE.SphereGeometry(headR * 0.16, 14, 10), '#4a1f1a', { shadow: false, flat: true });
  mouth.position.set(0, -headR * 0.42, headR * 0.86); mouth.scale.set(1.1, 0.18, 0.4); head.add(mouth);
  if (s.mustache) {
    const m = mesh(new THREE.CapsuleGeometry(headR * 0.08, headR * 0.42, 4, 8), s.hair, { outline: OUT * 0.5 });
    m.rotation.z = Math.PI / 2; m.position.set(0, -headR * 0.24, headR * 0.93); head.add(m);
  }
  if (s.beard) {
    const b = mesh(new THREE.SphereGeometry(headR * 0.55, 16, 12, 0, Math.PI * 2, Math.PI * 0.45, Math.PI * 0.55), s.hair, { outline: OUT * 0.5 });
    b.position.set(0, -headR * 0.15, headR * 0.25); b.scale.set(1.25, 1.1, 1.1); head.add(b);
  }
  if (s.glasses) {
    for (const x of [-1, 1]) {
      const r = mesh(new THREE.TorusGeometry(headR * 0.21, headR * 0.05, 8, 20), '#15110f', { shadow: false, flat: true });
      r.position.set(x * headR * 0.34, headR * 0.15, headR * 0.97); head.add(r);
    }
  }
  // hair / hats
  const hairCap = mesh(new THREE.SphereGeometry(headR * 1.03, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), s.hair, { outline: OUT, shadow: false });
  hairCap.rotation.x = -0.25; head.add(hairCap);
  if (s.hairStyle === 'bun') { const b = mesh(new THREE.SphereGeometry(headR * 0.38, 18, 14), s.hair, { outline: OUT, shadow: false }); b.position.set(0, headR * 0.95, -headR * 0.35); head.add(b); }
  else if (s.hairStyle === 'ponytail') { const t = mesh(new THREE.CapsuleGeometry(headR * 0.18, headR * 0.8, 4, 10), s.hair, { outline: OUT, shadow: false }); t.position.set(0, headR * 0.1, -headR * 1.05); t.rotation.x = 0.35; head.add(t); }
  else if (s.hairStyle === 'puffs') { for (const x of [-1, 1]) { const b = mesh(new THREE.SphereGeometry(headR * 0.36, 16, 12), s.hair, { outline: OUT, shadow: false }); b.position.set(x * headR * 0.85, headR * 0.7, -headR * 0.1); head.add(b); } }
  else if (s.hairStyle === 'long') { const l = mesh(new THREE.SphereGeometry(headR * 1.08, 24, 16, Math.PI * 0.6, Math.PI * 0.8, Math.PI * 0.15, Math.PI * 0.6), s.hair, { outline: OUT, shadow: false }); l.scale.y = 1.35; l.position.y = -headR * 0.15; head.add(l); }
  if (s.hat === 'fedora' || s.hat === 'tophat' || s.hat === 'bowler') {
    const brim = mesh(new THREE.CylinderGeometry(headR * 1.45, headR * 1.45, headR * 0.07, 28), s.hatColor, { outline: OUT, shadow: false });
    brim.position.y = headR * 0.72; head.add(brim);
    const crownH = s.hat === 'tophat' ? headR * 1.2 : headR * 0.62;
    const crown = s.hat === 'bowler'
      ? mesh(new THREE.SphereGeometry(headR * 0.95, 20, 14, 0, Math.PI * 2, 0, Math.PI / 2), s.hatColor, { outline: OUT, shadow: false })
      : mesh(new THREE.CylinderGeometry(headR * 0.85, headR * 0.95, crownH, 24), s.hatColor, { outline: OUT, shadow: false });
    crown.position.y = headR * 0.74 + (s.hat === 'bowler' ? 0 : crownH / 2); head.add(crown);
    const band = mesh(new THREE.CylinderGeometry(headR * 0.96, headR * 0.96, headR * 0.12, 24), '#1d1a18', { shadow: false });
    band.position.y = headR * 0.83; head.add(band);
  } else if (s.hat === 'cap') {
    const c = mesh(new THREE.SphereGeometry(headR * 1.06, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.42), s.hatColor, { outline: OUT, shadow: false });
    c.position.y = headR * 0.16; head.add(c);
    const bill = mesh(new THREE.CylinderGeometry(headR * 0.7, headR * 0.7, headR * 0.06, 20, 1, false, -Math.PI / 2, Math.PI), s.hatColor, { outline: OUT, shadow: false });
    bill.position.set(0, headR * 0.5, headR * 0.95); bill.rotation.x = 0.18; bill.scale.z = 1.3; head.add(bill);
  } else if (s.hat === 'beanie') {
    const c = mesh(new THREE.SphereGeometry(headR * 1.08, 24, 14, 0, Math.PI * 2, 0, Math.PI * 0.4), s.hatColor, { outline: OUT, shadow: false });
    c.position.y = headR * 0.3; c.scale.y = 1.1; head.add(c);
    const pom = mesh(new THREE.SphereGeometry(headR * 0.22, 12, 10), '#f2efe6', { outline: OUT, shadow: false });
    pom.position.y = headR * 1.48; head.add(pom);
  }

  root.userData = { body, head, armL, armR, legL, legR: legR_, mouth, eyes, torso, spec: s, legLen, headY: head.position.y };
  return root;
}

// ---------- props ----------
function buildProp(p) {
  const g = new THREE.Group();
  const c = p.color;
  switch (p.type) {
    case 'crate': { const b = mesh(new THREE.BoxGeometry(0.7, 0.7, 0.7), c || '#b07a45', { outline: 0.03 }); b.position.y = 0.35; g.add(b); break; }
    case 'tree': {
      const trunk = mesh(new THREE.CylinderGeometry(0.12, 0.16, 1.4, 10), '#6b4a2f', { outline: 0.04 }); trunk.position.y = 0.7; g.add(trunk);
      for (let i = 0; i < 3; i++) { const f = mesh(new THREE.SphereGeometry(0.75 - i * 0.15, 14, 10), c || ['#4f8a3c', '#5c9a45', '#6aaa50'][i], { outline: 0.03 }); f.position.set((i - 1) * 0.25, 1.7 + i * 0.35, 0); g.add(f); }
      break;
    }
    case 'lamp': {
      const pole = mesh(new THREE.CylinderGeometry(0.05, 0.07, 3.2, 8), '#2a2a2e', { outline: 0.05 }); pole.position.y = 1.6; g.add(pole);
      const bulb = mesh(new THREE.SphereGeometry(0.2, 12, 10), '#fff2c4', { emissive: '#ffd27a', shadow: false }); bulb.position.y = 3.25; g.add(bulb);
      const light = new THREE.PointLight(0xffc874, 0, 7, 1.6); light.position.y = 3.1; light.userData.isPracticalLamp = true; g.add(light);
      break;
    }
    case 'car': {
      const body = mesh(new THREE.BoxGeometry(2.2, 0.55, 1.0), c || '#d9a43b', { outline: 0.03 }); body.position.y = 0.5; g.add(body);
      const top = mesh(new THREE.BoxGeometry(1.2, 0.45, 0.9), c || '#d9a43b', { outline: 0.03 }); top.position.set(-0.1, 0.98, 0); g.add(top);
      const glass = mesh(new THREE.BoxGeometry(1.22, 0.3, 0.92), '#9cc7d8', { shadow: false }); glass.position.set(-0.1, 1.0, 0); g.add(glass);
      for (const x of [-0.7, 0.7]) for (const z of [-0.5, 0.5]) { const w = mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.16, 14), '#1d1a18', { outline: 0.04 }); w.rotation.x = Math.PI / 2; w.position.set(x, 0.22, z); g.add(w); }
      break;
    }
    case 'bench': {
      const seat = mesh(new THREE.BoxGeometry(1.6, 0.08, 0.45), '#8a5a35', { outline: 0.04 }); seat.position.y = 0.45; g.add(seat);
      const back = mesh(new THREE.BoxGeometry(1.6, 0.4, 0.06), '#8a5a35', { outline: 0.04 }); back.position.set(0, 0.75, -0.2); g.add(back);
      for (const x of [-0.7, 0.7]) { const l = mesh(new THREE.BoxGeometry(0.06, 0.45, 0.4), '#2a2a2e'); l.position.set(x, 0.22, 0); g.add(l); }
      break;
    }
    case 'table': {
      const top = mesh(new THREE.BoxGeometry(1.4, 0.08, 0.8), c || '#9b6b43', { outline: 0.03 }); top.position.y = 0.78; g.add(top);
      for (const x of [-0.6, 0.6]) for (const z of [-0.32, 0.32]) { const l = mesh(new THREE.BoxGeometry(0.07, 0.78, 0.07), '#5b3d26'); l.position.set(x, 0.39, z); g.add(l); }
      break;
    }
    case 'sign': case 'newspaper': case 'poster': case 'screen': {
      const w = p.w || (p.type === 'newspaper' ? 1.4 : 2.4), h = p.h || (p.type === 'newspaper' ? 1.9 : 0.7);
      const opts = p.type === 'newspaper' ? { bg: '#efe6d2', fg: '#1d1a18', h: 1380, w: 1024, font: 'bold 150px "DejaVu Serif", serif' }
        : p.type === 'screen' ? { bg: '#14202b', fg: '#7fe0ff', border: '#0a0f14' } : { bg: p.bg || '#f4e3c1', fg: p.fg || '#2b1d14' };
      const tex = textTexture(p.text || '', { ...opts, w: 1024, h: Math.max(128, Math.min(2048, Math.round(1024 * h / w))), font: (opts.font || 'bold 160px "DejaVu Sans", Arial').replace(/\d+px/, '200px') });
      const board = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
      board.position.y = p.type === 'sign' ? 0 : h / 2; g.add(board);
      if (p.type !== 'sign') { const back = mesh(new THREE.BoxGeometry(w + 0.06, h + 0.06, 0.04), '#1d1a18', { shadow: true }); back.position.set(0, board.position.y, -0.03); g.add(back); }
      break;
    }
    case 'cylinder': { const cy = mesh(new THREE.CylinderGeometry(p.r || 0.5, p.r || 0.5, p.h || 1, 28), c || '#999999', { outline: 0.02 }); cy.position.y = (p.h || 1) / 2; g.add(cy); break; }
    case 'sphere': { const sp = mesh(new THREE.SphereGeometry(p.r || 0.5, 24, 16), c || '#999999', { outline: 0.03 }); sp.position.y = p.r || 0.5; g.add(sp); break; }
    case 'wave': { // a rolling blob of liquid: elongated stretched spheres
      const w = p.w || 8, h = p.h || 2;
      for (let i = 0; i < 6; i++) { const b = mesh(new THREE.SphereGeometry(1, 20, 14), c || '#5a3214', { outline: 0.02 }); b.scale.set(w / 5, h * (0.7 + hash(i) * 0.5), 1.4); b.position.set((i - 2.5) * w / 6, h * 0.35, (hash(i + 3) - 0.5) * 0.8); g.add(b); }
      break;
    }
    case 'box': default: {
      const b = mesh(new THREE.BoxGeometry(p.w || 1, p.h || 1, p.d || 1), c || '#999999', { outline: 0.03 }); b.position.y = (p.h || 1) / 2; g.add(b);
    }
  }
  return g;
}

// ---------- sets ----------
function buildingFacade(x, z, w, h, color, night, seed, pal = {}) {
  const g = new THREE.Group();
  const wallKind = pal.wallTex || 'plaster';
  const b = tbox(w, h, 3, color, wallKind, wallKind === 'siding' ? 2.4 : 2); b.position.set(0, h / 2, -1.5); g.add(b);
  const cornice = mesh(new THREE.BoxGeometry(w + 0.3, 0.35, 3.3), pal.trimLight || '#efe6d2', { shadow: false }); cornice.position.set(0, h + 0.1, -1.5); g.add(cornice);
  const cols = Math.max(1, Math.floor(w / 1.4)), rows = Math.max(1, Math.floor((h - 1.5) / 1.8));
  const shutter = pal.shutters ? pal.shutters[seed % pal.shutters.length] : null;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const lit = night && hash(seed + r * 7 + c * 13) > 0.45;
    const wx = (c - (cols - 1) / 2) * 1.4, wy = 2.2 + r * 1.8;
    const frame = mesh(new THREE.BoxGeometry(0.82, 1.1, 0.08), pal.trimLight || '#efe6d2', { shadow: false }); frame.position.set(wx, wy, 0.03); g.add(frame);
    const win = mesh(new THREE.BoxGeometry(0.62, 0.9, 0.06), lit ? '#ffd98a' : (pal.glass || '#5f86a8'), { shadow: false, emissive: lit ? '#ffb84d' : undefined }); win.position.set(wx, wy, 0.07); g.add(win);
    const bar = mesh(new THREE.BoxGeometry(0.05, 0.9, 0.04), pal.trimLight || '#efe6d2', { shadow: false }); bar.position.set(wx, wy, 0.1); g.add(bar);
    if (shutter) for (const sx of [-1, 1]) { const sh = mesh(new THREE.BoxGeometry(0.3, 1.0, 0.05), shutter, { shadow: false }); sh.position.set(wx + sx * 0.58, wy, 0.06); g.add(sh); }
  }
  g.position.set(x, 0, z);
  return g;
}

// Far layers so wide and low shots never end in a blank sky: painted clouds, hills, trees.
const CLOUD_TEX = { t: null };
function cloudTex() {
  if (CLOUD_TEX.t) return CLOUD_TEX.t;
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  const blobs = [[150, 150, 80], [240, 115, 105], [340, 140, 85], [410, 165, 55], [90, 175, 50]];
  g.fillStyle = '#ffffff'; for (const [x, y, r] of blobs) { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); }
  g.fillRect(70, 160, 380, 50);
  g.globalCompositeOperation = 'source-atop'; const gr = g.createLinearGradient(0, 120, 0, 215); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(150,170,200,0.55)'); g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
  g.globalCompositeOperation = 'destination-out'; g.fillRect(0, 210, 512, 46);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.userData.shared = true; CLOUD_TEX.t = t; return t;
}
function buildBackdrop(g, pal, night, opts = {}) {
  const hillCol = pal.hills || '#7fae62';
  for (let i = 0; i < 9; i++) {
    const r = 30 + hash(i + 50) * 30; const h = mesh(new THREE.SphereGeometry(r, 32, 16), i % 2 ? hillCol : (pal.hills2 || '#6f9e58'), { shadow: false });
    h.position.set((i - 4) * 38 + (hash(i) - 0.5) * 20, -r * (0.72 + hash(i + 3) * 0.12), -95 - hash(i + 7) * 50); h.castShadow = false; g.add(h);
  }
  if (opts.mountains) for (let i = 0; i < 5; i++) {
    const hgt = 60 + hash(i + 70) * 40; const m = mesh(new THREE.ConeGeometry(hgt * 0.8, hgt, 7), pal.mountain || '#8a97b0', { shadow: false });
    m.position.set((i - 2) * 90 + hash(i) * 30, hgt / 2 - 5, -230); m.castShadow = false; g.add(m);
    const cap = mesh(new THREE.ConeGeometry(hgt * 0.8 * 0.28, hgt * 0.28, 7), '#f4f6fa', { shadow: false }); cap.position.set(m.position.x, hgt - 5 - hgt * 0.14 + 0.2, -230); cap.castShadow = false; g.add(cap);
  }
  for (let i = 0; i < 26; i++) { // cypress + round trees between town and hills
    const cypress = hash(i + 200) > 0.5; const z = -28 - hash(i + 210) * 40; const x = (hash(i + 220) - 0.5) * 120;
    const t = new THREE.Group();
    if (cypress) { const f = mesh(new THREE.CapsuleGeometry(0.9, 5, 4, 10), pal.treeDark || '#2f5a3a', { shadow: false }); f.position.y = 3.4; t.add(f); }
    else { const tr = mesh(new THREE.CylinderGeometry(0.25, 0.35, 2, 8), '#6b4a2f', { shadow: false }); tr.position.y = 1; t.add(tr); const f = mesh(new THREE.SphereGeometry(2.2, 14, 10), pal.tree || '#4f8a3c', { shadow: false }); f.position.y = 3.4; t.add(f); }
    t.position.set(x, 0, z); t.scale.setScalar(1 + hash(i + 230) * 0.8); g.add(t);
  }
  if (!night) for (let i = 0; i < 7; i++) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.5), new THREE.MeshBasicMaterial({ map: cloudTex(), transparent: true, fog: false, depthWrite: false }));
    const s = 45 + hash(i + 300) * 40; m.scale.set(s, s, 1); m.position.set((i - 3) * 75 + (hash(i + 310) - 0.5) * 40, 35 + hash(i + 320) * 45, -300); m.userData.noInk = true; g.add(m);
  }
}

function buildSet(shot, ctx) {
  const set = shot.set || 'street';
  const night = (shot.time || ctx.lightPreset) === 'night';
  const g = new THREE.Group();
  const pal = ctx.palette;
  const paintGround = (color, kind, tile = 2, size = 400) => { const m = tplane(size, size, color, kind, tile); m.rotation.x = -Math.PI / 2; g.add(m); return m; };
  const ground = (color, size = 60) => { const m = mesh(new THREE.PlaneGeometry(size, size), color, { shadow: false }); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; g.add(m); return m; };

  if (set === 'street' || set === 'shop') {
    paintGround(pal.road, pal.roadTex || 'asphalt', pal.roadTex === 'cobble' ? 1.4 : 3);
    const walk = tbox(60, 0.12, 4.5, pal.sidewalk, 'tiles', 1.5); walk.castShadow = false; walk.position.set(0, 0.06, -1.6); g.add(walk);
    buildBackdrop(g, pal, night, { mountains: !!pal.mountains });
    const colors = pal.buildings;
    let x = -18;
    for (let i = 0; x < 18; i++) {
      const w = 3 + Math.floor(hash(i + 3) * 3), h = 5 + hash(i + 9) * 5;
      g.add(buildingFacade(x + w / 2, -4, w, h, colors[i % colors.length], night, i, pal));
      x += w + 0.1;
    }
    for (let i = -2; i <= 2; i++) { const l = buildProp({ type: 'lamp' }); l.position.set(i * 6 + 3, 0, -0.2); g.add(l); }
    for (let i = -14; i <= 14; i += 3) { const d = mesh(new THREE.BoxGeometry(1.2, 0.02, 0.15), '#e8e2d0', { shadow: false }); d.position.set(i, 0.01, 4); g.add(d); }
    if (set === 'shop') {
      const front = mesh(new THREE.BoxGeometry(5, 3.4, 0.3), pal.shopFront, { outline: 0.01 }); front.position.set(0, 1.7, -3.7); g.add(front);
      const win = mesh(new THREE.BoxGeometry(3.4, 1.6, 0.1), '#a9d3e0', { shadow: false, emissive: night ? '#ffcf7a' : undefined }); win.position.set(0, 1.5, -3.5); g.add(win);
      const awn = mesh(new THREE.BoxGeometry(5.4, 0.1, 1.4), pal.awning, { outline: 0.02 }); awn.position.set(0, 3.0, -2.95); awn.rotation.x = 0.28; g.add(awn);
      const sign = buildProp({ type: 'sign', text: shot.signText || ctx.episode.shopName || 'OPEN', w: 3.6, h: 0.75, bg: '#f4e3c1' });
      sign.position.set(0, 3.75, -3.5); g.add(sign);
    }
  } else if (set === 'room' || set === 'office' || set === 'kitchen') {
    let floor;
    if (pal.floorTex === 'planks') floor = tplane(14, 14, pal.floorA, 'planks', 1.6);
    else {
      const floorTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { x.fillStyle = (i + j) % 2 ? pal.floorA : pal.floorB; x.fillRect(i * 32, j * 32, 32, 32); } x.fillStyle = 'rgba(0,0,0,0.35)'; for (let i = 0; i <= 8; i++) { x.fillRect(i * 32 - 1, 0, 2, 256); x.fillRect(0, i * 32 - 1, 256, 2); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(5, 5); t.colorSpace = THREE.SRGBColorSpace; return t; })();
      floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshToonMaterial({ map: floorTex, gradientMap: toonGradient() }));
    }
    floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; g.add(floor);
    const back = tbox(14, 5, 0.2, pal.wall, pal.interiorWallTex || 'plaster', 2.5); back.castShadow = false; back.position.set(0, 2.5, -4); g.add(back);
    for (const sx of [-1, 1]) { const side = tbox(0.2, 5, 10, pal.wall2, pal.interiorWallTex || 'plaster', 2.5); side.castShadow = false; side.position.set(sx * 6, 2.5, 0); g.add(side); }
    const trim = mesh(new THREE.BoxGeometry(14, 0.25, 0.25), pal.trim, { shadow: false }); trim.position.set(0, 0.12, -3.85); g.add(trim);
    const win = mesh(new THREE.BoxGeometry(2.2, 1.6, 0.1), night ? '#1c2a4a' : '#bfe3f0', { shadow: false, emissive: night ? undefined : '#bfe3f0' }); win.position.set(-2.4, 2.6, -3.88); g.add(win);
    const frameM = mesh(new THREE.BoxGeometry(2.4, 1.8, 0.05), pal.trim, { shadow: false }); frameM.position.set(-2.4, 2.6, -3.92); g.add(frameM);
    if (set === 'office') { const d = buildProp({ type: 'table', color: '#7a5a3e' }); d.position.set(2, 0, -2.6); g.add(d); const s = buildProp({ type: 'screen', text: shot.screenText || ':)', w: 0.9, h: 0.55 }); s.position.set(2, 0.82, -2.8); g.add(s); }
    if (set === 'kitchen') { const c = mesh(new THREE.BoxGeometry(5, 0.95, 0.8), '#d8d2c4', { outline: 0.01 }); c.position.set(2.5, 0.47, -3.4); g.add(c); }
    const pic = buildProp({ type: 'poster', text: shot.posterText || '★', w: 1.0, h: 1.2 }); pic.position.set(2.6, 1.9, -3.85); g.add(pic);
  } else if (set === 'plaza') { // period town square with one grand building (hotel, bank, palace, town hall)
    paintGround(pal.road, 'cobble', 1.8);
    buildBackdrop(g, pal, night, { mountains: !!pal.mountains });
    const grand = new THREE.Group(); const GW = 12, GH = 9;
    const body = tbox(GW, GH, 4, pal.grandWall || '#efe7d4', 'siding', 2.4); body.position.set(0, GH / 2, -2); grand.add(body);
    const cornice = mesh(new THREE.BoxGeometry(GW + 0.5, 0.45, 4.4), pal.trimLight || '#f6efdf', { shadow: false }); cornice.position.set(0, GH + 0.2, -2); grand.add(cornice);
    for (let r = 0; r < 2; r++) for (let c = 0; c < 6; c++) { if (r === 0 && (c === 2 || c === 3)) continue;
      const wx = (c - 2.5) * 1.9, wy = 2.4 + r * 3.6;
      const fr = mesh(new THREE.BoxGeometry(1.05, 1.9, 0.1), pal.trimLight || '#f6efdf', { shadow: false }); fr.position.set(wx, wy, 0.03); grand.add(fr);
      const gl = mesh(new THREE.BoxGeometry(0.8, 1.6, 0.08), night ? '#ffd98a' : (pal.glass || '#5f86a8'), { shadow: false, emissive: night ? '#ffb84d' : undefined }); gl.position.set(wx, wy, 0.07); grand.add(gl);
      for (const sx of [-1, 1]) { const sh = mesh(new THREE.BoxGeometry(0.38, 1.8, 0.06), (pal.shutters || ['#3f8a8c'])[0], { shadow: false }); sh.position.set(wx + sx * 0.75, wy, 0.07); grand.add(sh); }
    }
    const balc = mesh(new THREE.BoxGeometry(GW - 1, 0.18, 1.0), pal.trimLight || '#f6efdf', { outline: 0.01 }); balc.position.set(0, 4.6, 0.45); grand.add(balc);
    for (let i = 0; i < 40; i++) { const bar = mesh(new THREE.BoxGeometry(0.06, 0.75, 0.06), '#1d1a18', { shadow: false }); bar.position.set(-GW / 2 + 1 + i * (GW - 2) / 39, 5.05, 0.9); grand.add(bar); }
    const rail = mesh(new THREE.BoxGeometry(GW - 1, 0.08, 0.08), '#1d1a18', { shadow: false }); rail.position.set(0, 5.42, 0.9); grand.add(rail);
    const door = mesh(new THREE.BoxGeometry(2.2, 3.0, 0.1), pal.door || '#f2d34f', { shadow: false }); door.position.set(0, 1.5 + 0.35, 0.05); grand.add(door);
    const porch = mesh(new THREE.BoxGeometry(4.6, 0.25, 2.2), pal.trimLight || '#f6efdf', { outline: 0.01 }); porch.position.set(0, 3.7, 1.1); grand.add(porch);
    for (const sx of [-1, 1]) { const colm = mesh(new THREE.CylinderGeometry(0.22, 0.26, 3.6, 16), pal.trimLight || '#f6efdf', { outline: 0.03 }); colm.position.set(sx * 1.9, 1.8 + 0.35, 2.0); grand.add(colm); }
    for (let i = 0; i < 3; i++) { const st = mesh(new THREE.BoxGeometry(3.4 - i * 0.4, 0.12, 0.45), '#dcd4c2', { shadow: false }); st.position.set(0, 0.06 + i * 0.12, 1.2 - i * 0.4 + 0.8); grand.add(st); }
    const signG = buildProp({ type: 'sign', text: shot.signText || ctx.episode.shopName || 'GRAND HOTEL', w: 5.2, h: 1.0, bg: pal.signBg || '#1f2a44', fg: pal.signFg || '#f2d34f' });
    signG.position.set(0, 3.9, 2.25); grand.add(signG);
    grand.position.set(0, 0, -5); g.add(grand);
    const colors = pal.buildings;
    for (const side of [-1, 1]) { let x = side * (GW / 2 + 0.2); for (let i = 0; i < 3; i++) { const w = 4 + Math.floor(hash(i + side * 9) * 3), h = 6 + hash(i + side * 5) * 4; g.add(buildingFacade(x + side * w / 2, -5.5, w, h, colors[(i + (side > 0 ? 2 : 0)) % colors.length], night, i + 10 * side, pal)); x += side * (w + 0.1); } }
    for (const lx of [-4.2, 4.2]) { const l = buildProp({ type: 'lamp' }); l.position.set(lx, 0, 0.6); g.add(l); }
  } else if (set === 'park') {
    paintGround(pal.grass, 'grass', 2.5);
    buildBackdrop(g, pal, night, { mountains: !!pal.mountains });
    const path = mesh(new THREE.PlaneGeometry(3, 60), pal.path, { shadow: false }); path.rotation.x = -Math.PI / 2; path.rotation.z = 0.3; path.position.y = 0.01; path.receiveShadow = true; g.add(path);
    for (let i = 0; i < 16; i++) { const t = buildProp({ type: 'tree' }); t.position.set((hash(i) - 0.5) * 16, 0, -3.5 - hash(i + 40) * 10); t.scale.setScalar(0.8 + hash(i + 7) * 0.7); g.add(t); }
    const b = buildProp({ type: 'bench' }); b.position.set(2.5, 0, -2.2); g.add(b);
  } else { // 'void' / studio sweep
    const sweep = mesh(new THREE.CylinderGeometry(12, 12, 12, 48, 1, true, Math.PI * 0.5, Math.PI), pal.sweep, { shadow: false });
    sweep.material = sweep.material.clone(); sweep.material.side = THREE.BackSide; sweep.position.set(0, 6, 0); sweep.receiveShadow = true; g.add(sweep);
    ground(pal.sweep);
  }
  for (const p of shot.props || []) {
    const pr = buildProp(p); const [x = 0, y = 0, z = 0] = p.pos || [];
    pr.position.set(x, y, z); pr.rotation.y = THREE.MathUtils.degToRad(p.rot || 0); if (p.scale) pr.scale.setScalar(p.scale);
    g.add(pr);
    if (p.anim) ctx.animProps.push({ obj: pr, p });
  }
  return g;
}

// ---------- lighting ----------
export const LIGHT_PRESETS = { // sky[1] (horizon) always equals the fog colour so distance melts into sky
  day:            { sky: ['#6fb2e6', '#d6ebf3'], hemi: ['#dfefff', '#8a7a5c', 1.1], key: ['#fff4e0', 2.4, [6, 10, 6]],  rim: ['#bfe0ff', 0.8], fog: ['#d6ebf3', 40, 320], exposure: 1.0 },
  golden:         { sky: ['#f08a4b', '#ffd9a0'], hemi: ['#ffd9a8', '#6a4a3a', 0.9], key: ['#ffb36b', 2.8, [-8, 5, 6]], rim: ['#ff8a4a', 1.6], fog: ['#ffd9a0', 30, 260], exposure: 1.05 },
  night:          { sky: ['#0b1230', '#2a2f5a'], hemi: ['#4a5a9a', '#141018', 0.55], key: ['#9fb4ff', 0.9, [5, 9, 4]],  rim: ['#7aa0ff', 1.4], fog: ['#2a2f5a', 20, 200], exposure: 1.15, practicals: 3.2 },
  'interior-warm':{ sky: ['#f2d6b0', '#f7e7cf'], hemi: ['#ffe8c8', '#5a4030', 1.0], key: ['#ffd29a', 2.2, [-3, 6, 5]], rim: ['#ffe0b0', 1.0], fog: ['#f7e7cf', 16, 40], exposure: 1.0 },
  moody:          { sky: ['#2a2230', '#4a3a48'], hemi: ['#8a7a9a', '#20181c', 0.5], key: ['#ffc48a', 2.6, [-4, 6, 3]], rim: ['#6ab0ff', 2.0], fog: ['#4a3a48', 12, 120], exposure: 1.1, practicals: 2.0 },
};

function skyTexture([top, bottom]) {
  const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, top); gr.addColorStop(1, bottom); g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function buildLights(scene, presetName, overrides = {}) {
  const p = { ...(LIGHT_PRESETS[presetName] || LIGHT_PRESETS.day), ...overrides };
  scene.background = skyTexture(p.sky);
  scene.fog = new THREE.Fog(p.fog[0], p.fog[1], p.fog[2]);
  const hemi = new THREE.HemisphereLight(p.hemi[0], p.hemi[1], p.hemi[2]); scene.add(hemi);
  const key = new THREE.DirectionalLight(p.key[0], p.key[1]); key.position.set(...p.key[2]);
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -0.0006; key.shadow.normalBias = 0.02;
  const sc = key.shadow.camera; sc.left = -12; sc.right = 12; sc.top = 12; sc.bottom = -12; sc.near = 0.5; sc.far = 40;
  key.shadow.radius = 4; scene.add(key); scene.add(key.target);
  const rim = new THREE.DirectionalLight(p.rim[0], p.rim[1]); rim.position.set(-p.key[2][0] * 0.6, 4, -8); scene.add(rim);
  const fill = new THREE.DirectionalLight('#ffffff', 0.25); fill.position.set(0, 2, 10); scene.add(fill);
  scene.traverse((o) => { if (o.userData.isPracticalLamp) o.intensity = p.practicals || 0; });
  return p;
}

// ---------- palettes (art direction) ----------
export const PALETTES = {
  'warm-retro': { wallTex: 'brick', shutters: ['#2f5d50', '#6b3a2c'], road: '#5d5a5f', sidewalk: '#c9bba3', buildings: ['#c96f4a', '#e0b062', '#7a9e8e', '#b5574b', '#d99a6c', '#8a6f9e'], shopFront: '#2f5d50', awning: '#c9463d', floorA: '#e9dcc3', floorB: '#3c5a7a', wall: '#e9c99a', wall2: '#dbb886', trim: '#6b4a2f', grass: '#79a85a', path: '#d9c7a3', sweep: '#f0d9b5' },
  'pastel-pop': { road: '#7b7f95', sidewalk: '#f1e4f3', buildings: ['#ffb3c7', '#b3e0ff', '#c9f2b8', '#ffe29a', '#d7c2ff', '#ffc9a3'], shopFront: '#ff7aa2', awning: '#5ec8e5', floorA: '#fdf1f6', floorB: '#bcd9ff', wall: '#ffe7ef', wall2: '#f8d7e6', trim: '#9a7ab8', grass: '#a6e08a', path: '#fbe9c8', sweep: '#ffe9f1' },
  'noir':       { road: '#2a2a2e', sidewalk: '#6a6a70', buildings: ['#3a3a42', '#4a4650', '#2e3238', '#55505a'], shopFront: '#22262c', awning: '#7a2a2a', floorA: '#3a3a40', floorB: '#1e1e22', wall: '#4a4650', wall2: '#3e3a44', trim: '#1a1a1e', grass: '#3a4a3a', path: '#5a5a60', sweep: '#3a3a42' },
  // 1850s-1930s European / American town: cobbles, clapboard, shutters. Best for history stories.
  'old-town':   { road: '#b8ad9a', roadTex: 'cobble', sidewalk: '#ddd3c0', buildings: ['#efe7d4', '#e8c98f', '#cfe0dc', '#e6b8a2', '#f3ead6'], wallTex: 'siding', shutters: ['#3f8a8c', '#2f5d7a', '#7a3b34', '#4d7a4a'], trimLight: '#f8f2e4', glass: '#5c8fbf', grandWall: '#f1ead8', door: '#f2d34f', signBg: '#1f2a44', signFg: '#f2d34f', shopFront: '#2f5d50', awning: '#b5463d', floorA: '#c99a6a', floorB: '#8a5a35', floorTex: 'planks', wall: '#efe0c4', wall2: '#e4d2b0', trim: '#5a3a24', grass: '#86b35e', path: '#d9c7a3', sweep: '#efe0c4', hills: '#86b35e', hills2: '#77a352', tree: '#4f8a3c', treeDark: '#2f5a3a', mountains: true },
  'sunny-suburb': { road: '#6f6f74', sidewalk: '#e7e1d3', buildings: ['#f2c14e', '#f78154', '#4d9078', '#5fa8d3', '#e7e1d3'], shopFront: '#4d9078', awning: '#f78154', floorA: '#f4ede0', floorB: '#d9a066', wall: '#fff3d6', wall2: '#f6e3b8', trim: '#8a5a3c', grass: '#8cc152', path: '#ead7a8', sweep: '#fff3d6' },
};

// ---------- camera ----------
const SHOT_DIST = { extreme: 1.7, closeup: 2.7, medium: 4.2, 'medium-wide': 5.5, wide: 8.5, establishing: 14 };
function lensToFov(mm, aspect) { // vertical fov for portrait frames using a 36x24 sensor rotated
  const sensorV = aspect < 1 ? 36 : 24; return THREE.MathUtils.radToDeg(2 * Math.atan(sensorV / 2 / mm));
}

// ---------- captions ----------
function drawCaptions(g, W, H, words, t, style) {
  if (!words?.length) return;
  // group into chunks of up to N words; show the chunk containing time t
  const N = style.wordsPerChunk || 3;
  const chunks = []; for (let i = 0; i < words.length; i += N) chunks.push(words.slice(i, i + N));
  const chunk = chunks.find((c) => t >= c[0].start - 0.05 && t < c[c.length - 1].end + 0.12);
  if (!chunk) return;
  const size = Math.round(W * (style.size || 0.085));
  g.font = `900 ${size}px ${style.font || '"Inter Display", "DejaVu Sans", Arial'}`;
  g.textAlign = 'left'; g.textBaseline = 'middle';
  const space = size * 0.28;
  const texts = chunk.map((w) => (style.uppercase === false ? w.w : w.w.toUpperCase()));
  const widths = texts.map((s) => g.measureText(s).width);
  // wrap into lines that fit 88% width
  const lines = [[]]; let lw = 0;
  texts.forEach((s, i) => { if (lw + widths[i] > W * 0.86 && lines[lines.length - 1].length) { lines.push([]); lw = 0; } lines[lines.length - 1].push(i); lw += widths[i] + space; });
  const y0 = H * (style.y || 0.70) - ((lines.length - 1) * size * 1.15) / 2;
  lines.forEach((line, li) => {
    const total = line.reduce((a, i) => a + widths[i], 0) + space * (line.length - 1);
    let x = (W - total) / 2;
    for (const i of line) {
      const w = chunk[i]; const active = t >= w.start && t < w.end + 0.02;
      const pop = active ? 1 + 0.12 * Math.max(0, 1 - (t - w.start) / 0.12) : 1;
      g.save(); g.translate(x + widths[i] / 2, y0 + li * size * 1.15); g.scale(pop, pop);
      g.lineJoin = 'round'; g.lineWidth = size * 0.2; g.strokeStyle = '#0d0b0a'; g.strokeText(texts[i], -widths[i] / 2, 0);
      g.fillStyle = active ? (style.highlight || '#ffd23f') : (style.color || '#ffffff'); g.fillText(texts[i], -widths[i] / 2, 0);
      g.restore(); x += widths[i] + space;
    }
  });
}

function drawTitleCard(g, W, H, text, t, dur, yFrac = 0.16) {
  if (!text) return;
  const a = clamp(t / 0.25, 0, 1) * clamp((dur - t) / 0.25, 0, 1);
  const size = Math.round(W * 0.072);
  g.save(); g.globalAlpha = a;
  g.font = `900 ${size}px "Inter Display", "DejaVu Sans", Arial`; g.textAlign = 'center'; g.textBaseline = 'middle';
  const lines = String(text).split('\n'); const pad = size * 0.5;
  const w = Math.max(...lines.map((l) => g.measureText(l).width)) + pad * 2, h = lines.length * size * 1.2 + pad;
  const y = H * yFrac;
  g.fillStyle = '#ffd23f'; g.strokeStyle = '#0d0b0a'; g.lineWidth = size * 0.12;
  g.beginPath(); g.roundRect((W - w) / 2, y - h / 2, w, h, size * 0.3); g.fill(); g.stroke();
  g.fillStyle = '#0d0b0a'; lines.forEach((l, i) => g.fillText(l, W / 2, y + (i - (lines.length - 1) / 2) * size * 1.2));
  g.restore();
}

// ---------- the studio ----------
// Free everything a shot's scene owns (geometry, per-shot materials, sign/screen/sky textures, shadow
// maps). Shared cached materials and textures are marked userData.shared and kept. Without this a
// long episode slowly fills GPU memory and the headless browser crashes near the end.
function disposeScene(scene) {
  const freeTex = (t) => { if (t && !t.userData?.shared) t.dispose(); };
  scene.traverse((o) => {
    o.geometry?.dispose?.();
    for (const m of [].concat(o.material || [])) {
      if (m.userData?.shared) continue;
      for (const key of ['map', 'emissiveMap', 'alphaMap']) freeTex(m[key]);
      m.dispose();
    }
    if (o.isLight && o.shadow?.map) { o.shadow.map.dispose(); o.shadow.map = null; }
  });
  if (scene.background?.isTexture) freeTex(scene.background);
}

export class Studio {
  constructor(canvas, outCanvas, episode, timeline) {
    this.ep = episode; this.tl = timeline;
    this.W = outCanvas.width; this.H = outCanvas.height; this.fps = timeline.fps;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    this.renderer.setPixelRatio(1); this.renderer.setSize(this.W, this.H, false);
    this.renderer.shadowMap.enabled = true; this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace; this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.out = outCanvas.getContext('2d');
    this.glCanvas = canvas;
    this.camera = new THREE.PerspectiveCamera(40, this.W / this.H, 0.1, 700);
    this.look = episode.style?.look || 'ink'; // 'ink' (outlines + depth of field) | 'classic'
    if (this.look === 'ink') this.setupPost();
    this.cache = new Map();
    this.palette = PALETTES[episode.style?.palette] || PALETTES['warm-retro'];
    this.grain = episode.style?.grain ?? 0.035;
  }

  sceneFor(si) {
    if (this.cache.has(si)) return this.cache.get(si);
    for (const [k, v] of this.cache) if (Math.abs(k - si) > 1) { disposeScene(v.scene); this.cache.delete(k); }
    const shot = this.ep.shots[si];
    const scene = new THREE.Scene();
    const preset = shot.lighting?.preset || ({ night: 'night', golden: 'golden', interior: 'interior-warm' }[shot.time]) || (['room', 'office', 'kitchen'].includes(shot.set) ? 'interior-warm' : 'day');
    const ctx = { palette: this.palette, episode: this.ep, lightPreset: preset, animProps: [] };
    scene.add(buildSet(shot, ctx));
    const actors = {};
    for (const a of shot.actors || []) {
      const spec = this.ep.characters?.[a.id] || {};
      const c = buildCharacter(spec); scene.add(c); actors[a.id] = { obj: c, cfg: a };
    }
    const light = buildLights(scene, preset, shot.lighting?.overrides);
    const entry = { scene, actors, light, shot, animProps: ctx.animProps };
    this.cache.set(si, entry);
    return entry;
  }

  actorPose(entry, id, t, dur, speakingEnv) {
    const { obj, cfg } = entry.actors[id];
    const u = obj.userData; const seed = strHash(id);
    const from = cfg.pos || [0, 0, 0]; const to = cfg.to || from;
    // one action, or a sequence: "actions": [{"action": "idle", "at": 0}, {"action": "celebrate", "at": 1.3}]
    let action = cfg.action || 'idle', actStart = cfg.actionStart ?? 0;
    if (Array.isArray(cfg.actions)) for (const a of cfg.actions) if (t >= (a.at ?? 0)) { action = a.action; actStart = a.at ?? 0; }
    const moveStart = cfg.moveStart ?? 0, moveEnd = cfg.moveEnd ?? dur;
    const mt = clamp((t - moveStart) / Math.max(0.01, moveEnd - moveStart), 0, 1);
    const walking = action === 'walk' || action === 'run';
    const k = walking ? (cfg.easeWalk === false ? mt : lerp(mt, ease(mt), 0.35)) : 0;
    const x = lerp(from[0], to[0], k), z = lerp(from[2], to[2], k);
    obj.position.set(x, from[1] || 0, z);
    // facing
    let yaw = 0; const face = cfg.face ?? (walking && (to[0] !== from[0] || to[2] !== from[2]) ? 'path' : 'camera');
    if (face === 'path') yaw = Math.atan2(to[0] - from[0], to[2] - from[2]);
    else if (face === 'left') yaw = -Math.PI / 2; else if (face === 'right') yaw = Math.PI / 2; else if (face === 'away') yaw = Math.PI;
    else if (typeof face === 'number') yaw = THREE.MathUtils.degToRad(face);
    else if (face !== 'camera' && entry.actors[face]) { const o = entry.actors[face].obj.position; yaw = Math.atan2(o.x - x, o.z - z); }
    else if (face === 'camera') { const c = this.camera.position; yaw = Math.atan2(c.x - x, c.z - z) * 0.6; }
    obj.rotation.y = yaw;
    // reset
    u.body.position.y = 0; u.body.rotation.set(0, 0, 0); u.head.rotation.set(0, 0, 0);
    u.armL.rotation.set(0, 0, 0.12); u.armR.rotation.set(0, 0, -0.12); u.legL.rotation.set(0, 0, 0); u.legR.rotation.set(0, 0, 0);
    // breathing + idle sway
    const breath = Math.sin(t * 2.2 + seed) * 0.012; u.body.position.y = breath; u.head.rotation.z = noise1(t * 0.5, seed) * 0.05; u.head.rotation.y = noise1(t * 0.4, seed + 3) * 0.12;
    const walkActive = walking && t >= moveStart && t <= moveEnd && (to[0] !== from[0] || to[2] !== from[2]);
    if (walkActive) {
      const speed = action === 'run' ? 13 : 8.5; const ph = t * speed; const amp = action === 'run' ? 0.9 : 0.55;
      u.legL.rotation.x = Math.sin(ph) * amp; u.legR.rotation.x = -Math.sin(ph) * amp;
      u.armL.rotation.x = -Math.sin(ph) * amp * 0.8; u.armR.rotation.x = Math.sin(ph) * amp * 0.8;
      u.body.position.y = Math.abs(Math.cos(ph)) * 0.05; u.body.rotation.x = action === 'run' ? 0.15 : 0.04;
    }
    const at = t - actStart; const p = clamp(at / 0.35, 0, 1); const pk = easeOut(p);
    if (at >= 0) switch (action) {
      case 'wave': u.armR.rotation.z = lerp(-0.12, -2.6, easeOut(p)); u.armR.rotation.x = Math.sin(at * 9) * 0.35 * p; break;
      case 'point': u.armR.rotation.x = lerp(0, -1.5, easeOut(p)); u.armR.rotation.z = -0.2; break;
      case 'shrug': { const s = Math.sin(clamp(at / 0.9, 0, 1) * Math.PI); u.armL.rotation.z = 0.12 + s * 0.9; u.armR.rotation.z = -0.12 - s * 0.9; u.armL.rotation.x = u.armR.rotation.x = -s * 0.6; u.head.rotation.z += s * 0.2; break; }
      case 'jump': { const j = Math.max(0, Math.sin(clamp(at / 0.6, 0, 1) * Math.PI)); u.body.position.y += j * 0.55; u.armL.rotation.z = 0.12 + j * 2.4; u.armR.rotation.z = -0.12 - j * 2.4; break; }
      case 'surprised': { const s = easeOut(p); u.body.position.y += Math.sin(clamp(at / 0.3, 0, 1) * Math.PI) * 0.15; u.armL.rotation.z = 0.12 + s * 0.7; u.armR.rotation.z = -0.12 - s * 0.7; u.armL.rotation.x = u.armR.rotation.x = -s * 2.1; u.body.rotation.x = -0.08 * s; u.head.rotation.x = -0.15 * s; break; }
      case 'sit': { u.legL.rotation.x = u.legR.rotation.x = -1.5 * pk; u.body.position.y = -u.legLen * 0.55 * pk; break; }
      case 'think': { u.armR.rotation.x = -1.75 * pk; u.armR.rotation.z = lerp(-0.12, 0.55, pk); u.armR.rotation.y = -0.4 * pk; u.head.rotation.z += 0.12 * pk; u.head.rotation.x = -0.08 * pk; break; }
      case 'celebrate': { const b = Math.abs(Math.sin(at * 6)); u.armL.rotation.z = lerp(0.12, 2.6, pk); u.armR.rotation.z = lerp(-0.12, -2.6, pk); u.body.position.y += b * 0.15 * pk; break; }
      case 'facepalm': { u.armR.rotation.x = -2.35 * pk; u.armR.rotation.z = lerp(-0.12, 0.3, pk); u.head.rotation.x = 0.25 * pk; u.body.rotation.x = 0.06 * pk; break; }
      case 'sad': { u.head.rotation.x = 0.2 * pk; u.body.rotation.x = 0.1 * pk; u.armL.rotation.z = lerp(0.12, 0.05, pk); u.armR.rotation.z = lerp(-0.12, -0.05, pk); break; }
      default: break;
    }
    // talking: mouth follows the voice envelope; gentle gestures
    const env = speakingEnv ? speakingEnv : 0;
    u.mouth.scale.y = 0.18 + env * 0.95; u.mouth.scale.x = 1.1 - env * 0.25;
    if (env > 0.02 && ['idle', 'talk'].includes(action)) {
      u.head.rotation.x += Math.sin(t * 7 + seed) * 0.05 * env;
      if (action === 'talk' || cfg.gesture !== false) {
        const gph = t * 1.7 + seed; const gA = Math.max(0, Math.sin(gph)) * 0.55;
        u.armR.rotation.x = -gA; u.armR.rotation.z = -0.12 - gA * 0.4;
        u.armL.rotation.x = -Math.max(0, Math.sin(gph + 2.1)) * 0.35;
      }
    }
    // blink every ~3.2s with per-character offset; brows react
    const bt = (t + (seed % 97) / 30) % 3.2; const blink = bt < 0.12 ? Math.sin((bt / 0.12) * Math.PI) : 0;
    for (const e of u.eyes) e.scale.y = 1 - blink * 0.9;
    const browLift = action === 'surprised' ? 0.06 : action === 'sad' ? -0.03 : env * 0.02;
    for (const e of u.eyes) e.userData.brow.position.y = 0.3 * 0.42 * (u.spec.headSize || 1) + browLift;
  }

  placeCamera(entry, t, dur) {
    const cam = entry.shot.camera || {};
    const targetId = cam.target || (cam.targets ? null : Object.keys(entry.actors)[0]);
    const tgt = new THREE.Vector3(0, 1.4, 0);
    if (Array.isArray(cam.target)) tgt.set(...cam.target);
    else if (typeof targetId === 'string' && entry.actors[targetId]) {
      const a = entry.actors[targetId].obj; tgt.copy(a.position); tgt.y += a.userData.headY * (cam.shot === 'wide' || cam.shot === 'establishing' ? 0.6 : 0.92);
    } else if (Array.isArray(cam.targets) || cam.targets === 'all') {
      const ids = cam.targets === 'all' ? Object.keys(entry.actors) : cam.targets; tgt.set(0, 0, 0);
      const found = ids.filter((id) => entry.actors[id]); found.forEach((id) => tgt.add(entry.actors[id].obj.position)); tgt.divideScalar(Math.max(1, found.length)); tgt.y = 1.3;
    }
    let dist = cam.distance || SHOT_DIST[cam.shot || 'medium'] || 3.6;
    let yaw = THREE.MathUtils.degToRad(cam.angle ?? 0); // 0 = straight on (+z), positive = camera swings right
    let height = cam.height ?? (cam.shot === 'top' ? 7 : 0.0); // relative to target
    const low = cam.low ? -0.9 : 0; const high = cam.high ? 1.6 : 0;
    const p = ease(clamp(t / dur, 0, 1));
    switch (cam.move) {
      case 'push-in': dist *= lerp(1.0, cam.amount ?? 0.62, p); break;
      case 'pull-out': dist *= lerp(cam.amount ?? 0.62, 1.0, p); break;
      case 'orbit': yaw += THREE.MathUtils.degToRad(lerp(-1, 1, p) * (cam.amount ?? 25)); break;
      case 'pan-left': tgt.x += lerp(1, -1, p) * (cam.amount ?? 1.5); break;
      case 'pan-right': tgt.x += lerp(-1, 1, p) * (cam.amount ?? 1.5); break;
      case 'crane-up': height += lerp(0, cam.amount ?? 2.5, p); break;
      case 'crane-down': height += lerp(cam.amount ?? 2.5, 0, p); break;
      case 'punch-in': { const q = clamp((t - (cam.at ?? 0)) / 0.18, 0, 1); dist *= lerp(1, cam.amount ?? 0.7, easeOut(q)); break; }
      default: break;
    }
    const pos = new THREE.Vector3(tgt.x + Math.sin(yaw) * dist, tgt.y + height + low + high + (cam.shot === 'wide' ? 0.6 : 0.05), tgt.z + Math.cos(yaw) * dist);
    // handheld: subtle smooth noise, on by default at low strength (feels alive)
    const hh = cam.handheld ?? (cam.move === 'handheld' ? 1 : 0.25);
    if (hh > 0) { pos.x += noise1(t * 0.9, 1) * 0.035 * hh * dist; pos.y += noise1(t * 1.1, 2) * 0.025 * hh * dist; tgt.x += noise1(t * 0.7, 3) * 0.02 * hh * dist; }
    for (const k of entry.shot.shake || []) { // impact kick: ~7 frames of decaying shake
      const dt = t - (k.at ?? 0);
      if (dt >= 0 && dt < 0.25) { const d = (1 - dt / 0.25) * 0.06 * (k.amount ?? 1) * Math.max(1, dist * 0.4); pos.x += Math.sin(dt * 95) * d; pos.y += Math.cos(dt * 120) * d * 0.7; }
    }
    if (cam.shot === 'over-shoulder' && cam.over && entry.actors[cam.over]) {
      const o = entry.actors[cam.over].obj.position; const dir = new THREE.Vector3().subVectors(o, tgt).setY(0).normalize();
      pos.copy(o).addScaledVector(dir, 1.1); pos.y = 1.6; pos.x += 0.45;
    }
    this.camera.fov = lensToFov(cam.lens || (cam.shot === 'closeup' || cam.shot === 'extreme' ? 50 : cam.shot === 'wide' || cam.shot === 'establishing' ? 24 : 35), this.W / this.H);
    this.camera.aspect = this.W / this.H; this.camera.updateProjectionMatrix();
    this.camera.position.copy(pos); this.camera.lookAt(tgt);
    this.focusDist = typeof cam.focus === 'number' ? cam.focus : (typeof cam.focus === 'string' && entry.actors[cam.focus] ? pos.distanceTo(entry.actors[cam.focus].obj.position.clone().setY(1.4)) : pos.distanceTo(tgt));
    this.aperture = cam.aperture ?? (this.ep.style?.dof ?? 1);
    if (cam.dutch) this.camera.rotateZ(THREE.MathUtils.degToRad(cam.dutch));
  }

  // ---------- post: ink lines + depth of field ----------
  // 1) normal+depth pass (scene.overrideMaterial, fog/sky off)  2) colour pass (MSAA, linear HalfFloat)
  // 3) ink: near side of depth jumps + creases from normal dot, fading with distance; linear depth -> alpha
  // 4) DOF gather with per-sample CoC test (sharp subjects never bleed into blur), then tone map + sRGB.
  setupPost() {
    const W = this.W, H = this.H;
    const depthTex = new THREE.DepthTexture(W, H); depthTex.type = THREE.UnsignedIntType;
    this.rtNormal = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthTexture: depthTex, depthBuffer: true });
    this.rtColor = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
    this.rtInk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
    this.normalMat = new THREE.MeshNormalMaterial();
    this.postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
    const st = this.ep.style || {};
    this.inkMat = new THREE.ShaderMaterial({
      uniforms: { tColor: { value: null }, tNormal: { value: null }, tDepth: { value: null }, res: { value: new THREE.Vector2(W, H) },
        near: { value: 0.1 }, far: { value: 700 }, inkW: { value: Math.max(1, H / 1920 * (st.inkWidth ?? 2.2)) },
        inkStrength: { value: st.ink ?? 1 }, inkColor: { value: new THREE.Color(st.inkColor || '#17120f').convertSRGBToLinear() }, fade: { value: new THREE.Vector2(st.inkFade?.[0] ?? 60, st.inkFade?.[1] ?? 260) } },
      vertexShader: vs,
      fragmentShader: `#include <packing>
        varying vec2 vUv; uniform sampler2D tColor, tNormal, tDepth; uniform vec2 res, fade; uniform float near, far, inkW, inkStrength; uniform vec3 inkColor;
        float lz(vec2 uv){ return -perspectiveDepthToViewZ(texture2D(tDepth, uv).x, near, far); }
        void main(){
          vec3 c = texture2D(tColor, vUv).rgb; float z = lz(vUv);
          vec4 nc = texture2D(tNormal, vUv); vec3 n = normalize(nc.xyz * 2.0 - 1.0);
          float ink = 0.0;
          for (int i = 0; i < 8; i++) {
            float a = float(i) * 0.785398; vec2 o = vec2(cos(a), sin(a)) * inkW / res;
            float zn = lz(vUv + o);
            ink = max(ink, smoothstep(0.035, 0.09, (zn - z) / z));            // silhouette: near side only
            vec3 nn = normalize(texture2D(tNormal, vUv + o).xyz * 2.0 - 1.0);
            float sameSurf = 1.0 - smoothstep(0.02, 0.05, abs(zn - z) / z);
            ink = max(ink, smoothstep(0.82, 0.55, dot(n, nn)) * sameSurf * step(0.5, nc.a)); // creases
          }
          ink *= 1.0 - smoothstep(fade.x, fade.y, z);
          ink *= step(z, far * 0.98);
          gl_FragColor = vec4(mix(c, inkColor, ink * inkStrength), z);
        }`,
      depthTest: false, depthWrite: false,
    });
    this.dofMat = new THREE.ShaderMaterial({
      uniforms: { tInk: { value: null }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, maxCoc: { value: H / 1920 * 14 }, aperture: { value: 1 } },
      vertexShader: vs,
      fragmentShader: `varying vec2 vUv; uniform sampler2D tInk; uniform vec2 res; uniform float focus, maxCoc, aperture;
        float coc(float z){ return clamp(abs(1.0 - focus / max(z, 0.01)) * maxCoc * aperture, 0.0, maxCoc * 1.4); }
        void main(){
          vec4 c0 = texture2D(tInk, vUv); float r = coc(c0.a);
          vec3 col = c0.rgb;
          if (r > 0.6) {
            vec3 acc = c0.rgb; float wsum = 1.0;
            for (int i = 1; i < 48; i++) {
              float fi = float(i); float rad = sqrt(fi / 48.0) * r; float th = fi * 2.39996;
              vec4 s = texture2D(tInk, vUv + vec2(cos(th), sin(th)) * rad / res);
              float w = step(rad, coc(s.a) + 0.5);                       // per-sample CoC test
              acc += s.rgb * w; wsum += w;
            }
            col = acc / wsum;
          }
          gl_FragColor = vec4(col, 1.0);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`,
      depthTest: false, depthWrite: false,
    });
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.inkMat); this.quad.frustumCulled = false;
    this.postScene = new THREE.Scene(); this.postScene.add(this.quad);
  }

  renderInk(scene) {
    const r = this.renderer;
    // normal + depth (alpha = 1 marks real geometry; cloud cards and sky are skipped)
    const bg = scene.background, fog = scene.fog; scene.background = null; scene.fog = null;
    const hidden = []; scene.traverse((o) => { if (o.userData.noInk && o.visible) { o.visible = false; hidden.push(o); } });
    scene.overrideMaterial = this.normalMat;
    r.setRenderTarget(this.rtNormal); r.setClearColor(0x8080ff, 0); r.clear(); r.render(scene, this.camera);
    scene.overrideMaterial = null; scene.background = bg; scene.fog = fog; for (const o of hidden) o.visible = true;
    // colour (linear)
    r.setRenderTarget(this.rtColor); r.setClearColor(0x000000, 1); r.clear(); r.render(scene, this.camera);
    // ink
    Object.assign(this.inkMat.uniforms, {}); const u = this.inkMat.uniforms;
    u.tColor.value = this.rtColor.texture; u.tNormal.value = this.rtNormal.texture; u.tDepth.value = this.rtNormal.depthTexture;
    u.near.value = this.camera.near; u.far.value = this.camera.far;
    this.quad.material = this.inkMat; r.setRenderTarget(this.rtInk); r.render(this.postScene, this.postCam);
    // dof -> screen
    const d = this.dofMat.uniforms; d.tInk.value = this.rtInk.texture; d.focus.value = this.focusDist || 5; d.aperture.value = this.aperture ?? 1;
    this.quad.material = this.dofMat; r.setRenderTarget(null); r.render(this.postScene, this.postCam);
  }

  renderFrame(frame) {
    const t = frame / this.fps;
    const si = this.tl.shots.findIndex((s) => t >= s.start && t < s.start + s.duration);
    const idx = si < 0 ? this.tl.shots.length - 1 : si;
    const ts = this.tl.shots[idx]; const lt = t - ts.start;
    const entry = this.sceneFor(idx);
    // voice envelope -> speaking actor's mouth
    const speaker = ts.speaker; const env = ts.envelope ? ts.envelope[Math.floor((lt - (ts.voiceOffset || 0)) * this.fps)] || 0 : 0;
    this.placeCamera(entry, lt, ts.duration); // camera first so 'face: camera' uses this frame's camera
    for (const id of Object.keys(entry.actors)) this.actorPose(entry, id, lt, ts.duration, id === speaker ? env : 0);
    this.placeCamera(entry, lt, ts.duration);
    for (const { obj, p } of entry.animProps) { // prop tweens: move / turn / grow, plus optional bob and spin
      const an = p.anim; const k = (an.ease === 'linear' ? (x) => x : an.ease === 'out' ? easeOut : ease)(clamp((lt - (an.start ?? 0)) / Math.max(0.01, (an.end ?? ts.duration) - (an.start ?? 0)), 0, 1));
      const from = p.pos || [0, 0, 0], to = an.to || from;
      obj.position.set(lerp(from[0], to[0], k), lerp(from[1] || 0, to[1] || 0, k), lerp(from[2], to[2], k));
      if (an.bob) obj.position.y += Math.sin(lt * 6) * an.bob;
      obj.rotation.y = THREE.MathUtils.degToRad(lerp(p.rot || 0, an.rotTo ?? (p.rot || 0), k) + (an.spin || 0) * lt);
      if (an.tiltTo !== undefined) obj.rotation.z = THREE.MathUtils.degToRad(lerp(0, an.tiltTo, k));
      const s0 = p.scale ?? 1, s1 = an.scaleTo ?? s0; const sc = lerp(s0, s1, k);
      if (Array.isArray(an.scaleAxes)) obj.scale.set(an.scaleAxes[0] ? sc : s0, an.scaleAxes[1] ? sc : s0, an.scaleAxes[2] ? sc : s0); else obj.scale.setScalar(sc);
    }
    if (this.look === 'ink') this.renderInk(entry.scene); else this.renderer.render(entry.scene, this.camera);
    // composite: 3D frame + grade + grain + vignette + captions
    const g = this.out; const W = this.W, H = this.H;
    g.globalAlpha = 1; g.drawImage(this.glCanvas, 0, 0, W, H);
    const vg = g.createRadialGradient(W / 2, H * 0.48, H * 0.25, W / 2, H / 2, H * 0.75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(10,6,4,${this.ep.style?.vignette ?? 0.38})`); g.fillStyle = vg; g.fillRect(0, 0, W, H);
    if (this.grain > 0) { // deterministic grain: tiled noise offset per frame
      if (!this.grainTile) { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const d = x.createImageData(128, 128); for (let i = 0; i < d.data.length; i += 4) { const v = hash(i * 0.37) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); this.grainTile = g.createPattern(c, 'repeat'); }
      g.save(); g.globalAlpha = this.grain; g.globalCompositeOperation = 'overlay'; g.translate((frame * 37) % 128, (frame * 53) % 128); g.fillStyle = this.grainTile; g.fillRect(-128, -128, W + 256, H + 256); g.restore();
    }
    if (ts.transition === 'flash' && lt < 0.2) { g.fillStyle = `rgba(255,255,255,${1 - lt / 0.2})`; g.fillRect(0, 0, W, H); } // time jump
    // fades at very start / end of the episode
    const fadeA = Math.max(clamp(1 - t / 0.3, 0, 1), clamp(1 - (this.tl.total - t) / 0.4, 0, 1));
    if (fadeA > 0) { g.fillStyle = `rgba(0,0,0,${fadeA})`; g.fillRect(0, 0, W, H); }
    if (this.ep.captions !== false) drawCaptions(g, W, H, (ts.words || []).map((w) => ({ ...w, start: w.start + (ts.voiceOffset || 0), end: w.end + (ts.voiceOffset || 0) })), lt, this.ep.captionStyle || {});
    if (ts.title) drawTitleCard(g, W, H, ts.title, lt, ts.duration, ts.titleY ?? 0.16);
    return { shot: ts.id, t };
  }
}
