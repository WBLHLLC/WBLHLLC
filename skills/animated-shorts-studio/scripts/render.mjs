#!/usr/bin/env node
// Render an episode.json to a silent vertical MP4 (captions burned in), or to
// per-shot stills + a contact sheet for fast critic review.
//
//   node scripts/render.mjs --episode ep/episode.json --voice ep/voice/voice.json --out ep/v1/video.mp4
//   node scripts/render.mjs --episode ep/episode.json --stills ep/v1/stills     (fast: one frame per shot)
//
// Options: --scale 0.5 (preview res), --shots s1,s4 (subset), --quality 0.92
import { createServer } from 'node:http';
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { dirname, join, resolve, extname, basename } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, arr) => {
  if (a.startsWith('--')) acc.push([a.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]);
  return acc;
}, []));
if (!args.episode) { console.error('usage: render.mjs --episode episode.json [--voice voice.json] (--out video.mp4 | --stills dir)'); process.exit(1); }
if (!existsSync(join(ROOT, 'node_modules/three'))) { console.error(`three.js missing: run "npm install" in ${ROOT}`); process.exit(1); }

const episode = JSON.parse(readFileSync(args.episode, 'utf8'));
const voice = args.voice && existsSync(args.voice) ? JSON.parse(readFileSync(args.voice, 'utf8')) : { shots: {} };
const fps = Number(args.fps || episode.format?.fps || 30);
const scale = Number(args.scale || 1);
const W = Math.round((episode.format?.width || 1080) * scale / 2) * 2;
const H = Math.round((episode.format?.height || 1920) * scale / 2) * 2;

// ---- timeline: voice length drives shot length unless a shot pins its duration ----
const LEAD = 0.25, TAIL = 0.35;
function estimateWords(text, dur) { // fallback word timings when the TTS gave none
  const ws = String(text || '').split(/\s+/).filter(Boolean); if (!ws.length) return [];
  const weights = ws.map((w) => w.replace(/[^\w']/g, '').length + 2 + (/[.,!?;:]$/.test(w) ? 3 : 0));
  const sum = weights.reduce((a, b) => a + b, 0); let t = 0;
  return ws.map((w, i) => { const d = (weights[i] / sum) * dur; const o = { w: w.replace(/^["'(]+|["')]+$/g, ''), start: t, end: t + d * 0.92 }; t += d; return o; });
}
let cursor = 0;
const TRACK = voice.mode === 'track'; // audio-first: the user's voiceover sets every shot's timing
if (TRACK) {
  const ids = episode.shots.map((s, i) => s.id || `s${i + 1}`);
  const missing = Object.keys(voice.shots).filter((id) => !ids.includes(id));
  const extra = ids.filter((id) => !voice.shots[id]);
  if (missing.length || extra.length) {
    console.error(`episode shots must match voice.json shots in audio-first mode. missing in episode: [${missing}] not in voice: [${extra}]`);
    process.exit(1);
  }
  episode.shots.sort((x, y) => voice.shots[x.id].start - voice.shots[y.id].start);
}
const tlShots = episode.shots.map((s, i) => {
  const id = s.id || `s${i + 1}`;
  const v = voice.shots?.[id];
  const text = s.line?.text;
  const estDur = text ? text.split(/\s+/).length / 2.6 : 0;
  const speechDur = v?.duration ?? estDur;
  const duration = TRACK ? v.duration : Number(s.duration || (text ? speechDur + LEAD + TAIL : 2.0));
  const entry = {
    id, start: TRACK ? v.start : cursor, duration, speaker: s.line?.speaker || (TRACK ? voice.speaker : undefined), title: s.title, titleY: s.titleY,
    transition: s.transition, shake: s.shake, musicStop: s.musicStop,
    voiceOffset: TRACK ? 0 : LEAD, audio: TRACK ? null : (v?.file || null), envelope: v?.envelope || null,
    words: v?.words?.length ? v.words : (text ? estimateWords(text, speechDur) : []),
  };
  cursor = TRACK ? v.end : cursor + duration; return entry;
});
const timeline = { fps, width: W, height: H, total: TRACK ? voice.duration : cursor, track: TRACK ? voice.track : null, shots: tlShots };
const totalFrames = Math.ceil(timeline.total * fps);

// ---- word cues: any time field may be "@word" (or "@word#2" for its 2nd occurrence, "@word+0.3" to offset) ----
// resolves to shot-relative seconds, 0.05 s before the word is heard (reactions land just ahead of the word).
const normW = (w) => String(w).toLowerCase().replace(/[^a-z0-9']/g, '');
function cue(val, ts) {
  if (typeof val !== 'string' || !val.startsWith('@')) return val;
  const m = val.slice(1).match(/^([^#+-]+)(?:#(\d+))?([+-][\d.]+)?$/);
  if (!m) throw new Error(`bad word cue "${val}" in shot ${ts.id}`);
  const hits = ts.words.filter((w) => normW(w.w) === normW(m[1]));
  const hit = hits[(Number(m[2] || 1)) - 1];
  if (!hit) throw new Error(`word cue "${val}" not found in shot ${ts.id} (words: ${ts.words.map((w) => w.w).join(' ')})`);
  return Math.max(0, hit.start + (ts.voiceOffset || 0) - 0.05 + Number(m[3] || 0));
}
for (const s of episode.shots) {
  const ts = tlShots.find((x) => x.id === (s.id || `s${episode.shots.indexOf(s) + 1}`)); if (!ts) continue;
  for (const a of s.actors || []) {
    for (const k of ['actionStart', 'moveStart', 'moveEnd']) if (a[k] !== undefined) a[k] = cue(a[k], ts);
    for (const x of a.actions || []) x.at = cue(x.at ?? 0, ts);
  }
  if (s.camera?.at !== undefined) s.camera.at = cue(s.camera.at, ts);
  for (const k of s.shake || []) k.at = cue(k.at ?? 0, ts);
  for (const f of s.sfx || []) f.at = cue(f.at ?? 0, ts);
  for (const p of s.props || []) if (p.anim) { if (p.anim.start !== undefined) p.anim.start = cue(p.anim.start, ts); if (p.anim.end !== undefined) p.anim.end = cue(p.anim.end, ts); }
  ts.sfx = s.sfx || []; ts.musicStop = !!s.musicStop; ts.shake = s.shake;
}

// ---- tiny static server for the engine page + three.js ----
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json' };
const server = createServer((req, res) => {
  const p = resolve(ROOT, '.' + decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !existsSync(p) || statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(readFileSync(p));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const { chromium } = require('playwright');
const launchOpts = { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] };
if (process.env.CHROME_PATH) launchOpts.executablePath = process.env.CHROME_PATH;
const browser = await chromium.launch(launchOpts);
const page = await browser.newPage({ viewport: { width: 400, height: 400 } });
page.on('pageerror', (e) => console.error('[page]', e.message));
page.on('crash', () => { console.error('[page] the browser tab crashed (usually out of memory); nothing after this frame was rendered'); });
page.on('console', (m) => { if (m.type() === 'error' && !/favicon|404/.test(m.text())) console.error('[page]', m.text()); });
await page.goto(`http://127.0.0.1:${port}/assets/engine/index.html`);
await page.waitForFunction(() => window.STUDIO_READY === true);
await page.evaluate(([ep, tl, w, h]) => window.STUDIO_INIT(ep, tl, w, h), [episode, timeline, W, H]);
const q = Number(args.quality || 0.92);
const grab = async (i) => Buffer.from((await page.evaluate(([f, qq]) => window.STUDIO_FRAME(f, qq), [i, q])).split(',')[1], 'base64');

const only = args.shots ? new Set(String(args.shots).split(',')) : null;
const t0 = Date.now();

if (args.stills) {
  // One frame per shot (at 45% of the shot) + first/last frames for motion shots, then a contact sheet.
  mkdirSync(args.stills, { recursive: true });
  const files = [];
  for (const s of tlShots) {
    if (only && !only.has(s.id)) continue;
    const marks = args.motion ? [0.08, 0.5, 0.92] : [0.45];
    for (const m of marks) {
      const f = Math.min(totalFrames - 1, Math.floor((s.start + s.duration * m) * fps));
      const name = join(args.stills, `${s.id}${marks.length > 1 ? '_' + Math.round(m * 100) : ''}.jpg`);
      writeFileSync(name, await grab(f)); files.push(name);
    }
  }
  const cols = Math.min(files.length, args.motion ? 3 : 4);
  const sheet = join(args.stills, 'contact_sheet.jpg');
  const inputs = files.flatMap((f) => ['-i', f]);
  const tileW = 360, tileH = Math.round(360 * H / W);
  const filt = files.map((_, i) => `[${i}:v]scale=${tileW}:${tileH},drawtext=text='${basename(files[i], '.jpg')}':x=10:y=10:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6[v${i}]`).join(';');
  const layout = files.map((_, i) => `${(i % cols) * tileW}_${Math.floor(i / cols) * tileH}`).join('|');
  const r = spawnSync('ffmpeg', ['-loglevel', 'error', '-y', ...inputs, '-filter_complex', `${filt};${files.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${files.length}:layout=${layout}:fill=black`, '-frames:v', '1', '-q:v', '3', sheet]);
  if (files.length > 1 && r.status !== 0) console.error(String(r.stderr));
  if (files.length === 1) spawnSync('cp', [files[0], sheet]);
  console.log(JSON.stringify({ stills: files.length, contact_sheet: sheet, seconds: (Date.now() - t0) / 1000 }));
} else {
  const out = args.out || 'video.mp4'; mkdirSync(dirname(resolve(out)), { recursive: true });
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  let frames = 0;
  for (let i = 0; i < totalFrames; i++) {
    const t = i / fps; const s = tlShots.find((x) => t >= x.start && t < x.start + x.duration);
    if (only && s && !only.has(s.id)) continue;
    const buf = await grab(i);
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    frames++;
    if (frames % (fps * 2) === 0) process.stderr.write(`\r  rendered ${frames}/${totalFrames} frames (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end(); await new Promise((r) => ff.on('close', r));
  const tlPath = join(dirname(resolve(out)), 'timeline.json');
  writeFileSync(tlPath, JSON.stringify({ ...timeline, shots: tlShots.map(({ envelope, ...rest }) => rest) }, null, 1));
  process.stderr.write('\n');
  console.log(JSON.stringify({ video: out, timeline: tlPath, frames, seconds_long: +timeline.total.toFixed(2), render_seconds: (Date.now() - t0) / 1000 }));
}
await browser.close(); server.close();
