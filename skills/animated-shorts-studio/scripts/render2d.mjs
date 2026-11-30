#!/usr/bin/env node
// Render a flat-short board.json (from flat_short.py) to a silent MP4, or to stills + a contact sheet.
//   node scripts/render2d.mjs --board out/board.json --out out/video.mp4 [--scale 0.5]
//   node scripts/render2d.mjs --board out/board.json --stills out/stills
import { createServer } from 'node:http';
import { readFileSync, writeFileSync, mkdirSync, existsSync, statSync } from 'node:fs';
import { dirname, join, resolve, extname, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = Object.fromEntries(process.argv.slice(2).reduce((acc, a, i, arr) => {
  if (a.startsWith('--')) acc.push([a.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return acc; }, []));
if (!args.board) { console.error('usage: render2d.mjs --board board.json (--out video.mp4 | --stills dir) [--scale 0.5]'); process.exit(1); }
const board = JSON.parse(readFileSync(args.board, 'utf8'));
if (!board.shots?.length) { console.error('board has no shots (no speech found in the voice track?)'); process.exit(1); }
const fps = board.fps || 30, scale = Number(args.scale || 1);
const W = Math.round(1080 * scale / 2) * 2, H = Math.round(1920 * scale / 2) * 2;
const totalFrames = Math.ceil(board.total * fps);

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.ttf': 'font/ttf' };
const ALLOWED = resolve(ROOT, 'assets', 'engine2d') + sep; // the page, its engine and its font; nothing else
const server = createServer((req, res) => {
  let p;
  try { p = resolve(ROOT, '.' + decodeURIComponent(new URL(req.url, 'http://x').pathname)); } catch { res.writeHead(400); return res.end(); }
  if (!p.startsWith(ALLOWED) || !existsSync(p) || statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'content-type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(readFileSync(p));
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const { chromium } = require('playwright');
const launchOpts = {}; if (process.env.CHROME_PATH) launchOpts.executablePath = process.env.CHROME_PATH;
const browser = await chromium.launch(launchOpts);
const page = await browser.newPage({ viewport: { width: 400, height: 400 } });
page.on('pageerror', (e) => console.error('[page]', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/assets/engine2d/index.html`);
await page.waitForFunction(() => window.FLAT_READY === true);
await page.evaluate(([b, w, h]) => window.FLAT_INIT(b, w, h), [board, W, H]);
const grab = async (i) => Buffer.from((await page.evaluate(([f, q]) => window.FLAT_FRAME(f, q), [i, Number(args.quality || 0.92)])).split(',')[1], 'base64');
const t0 = Date.now();

if (args.stills) {
  mkdirSync(args.stills, { recursive: true }); const files = [];
  for (const s of board.shots) { const f = join(args.stills, `${s.id}.jpg`); writeFileSync(f, await grab(Math.floor((s.start + s.duration * 0.6) * fps))); files.push(f); }
  const cols = Math.min(6, files.length), rows = Math.ceil(files.length / cols), tw = 270, th = 480;
  const inputs = files.flatMap((f) => ['-i', f]);
  const esc = (x) => String(x).replace(/[^A-Za-z0-9 _-]/g, ''); // drawtext-safe label
  const filt = files.map((_, i) => `[${i}:v]scale=${tw}:${th},drawtext=text='${esc(board.shots[i].id)} ${esc(board.shots[i].template)}':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6[v${i}]`).join(';');
  const layout = files.map((_, i) => `${(i % cols) * tw}_${Math.floor(i / cols) * th}`).join('|');
  const sheet = join(args.stills, 'contact_sheet.jpg');
  const r = files.length > 1
    ? spawnSync('ffmpeg', ['-loglevel', 'error', '-y', ...inputs, '-filter_complex', `${filt};${files.map((_, i) => `[v${i}]`).join('')}xstack=inputs=${files.length}:layout=${layout}:fill=black`, '-frames:v', '1', '-q:v', '3', sheet])
    : spawnSync('ffmpeg', ['-loglevel', 'error', '-y', '-i', files[0], '-vf', `scale=${tw}:${th}`, sheet]);
  if (r.status !== 0 || !existsSync(sheet)) { console.error('contact sheet failed: ' + String(r.stderr || '').slice(-400)); process.exit(1); }
  console.log(JSON.stringify({ stills: files.length, contact_sheet: sheet, seconds: (Date.now() - t0) / 1000 }));
} else {
  const out = args.out || 'video.mp4'; mkdirSync(dirname(resolve(out)), { recursive: true });
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < totalFrames; i++) {
    const buf = await grab(i); if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % (fps * 5) === 0) process.stderr.write(`\r  frame ${i}/${totalFrames} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end(); const code = await new Promise((r) => ff.on('close', r));
  if (code !== 0) { console.error(`ffmpeg exited with ${code}; video not written`); process.exit(1); }
  const tl = { fps, width: W, height: H, total: board.total, track: board.track, shots: board.shots.map(({ id, start, duration, sfx, musicStop }) => ({ id, start, duration, sfx, musicStop, voiceOffset: 0 })) };
  const tlPath = join(dirname(resolve(out)), 'timeline.json'); writeFileSync(tlPath, JSON.stringify(tl, null, 1));
  process.stderr.write('\n');
  console.log(JSON.stringify({ video: out, timeline: tlPath, frames: totalFrames, render_seconds: (Date.now() - t0) / 1000 }));
}
await browser.close(); server.close();
