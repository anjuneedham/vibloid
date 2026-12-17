// Renders the "Internet Is Dying" animation to MP4 (clean + captioned) with headless Chromium + FFmpeg.
// Usage: node tools/dead-internet/render.mjs long|short [--preview t1,t2,...]
import { createRequire } from 'node:module';
const { chromium } = createRequire(process.cwd() + '/')('playwright');
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const mode = process.argv[2] || 'long';
const previewArg = process.argv.indexOf('--preview');
const FPS = 30;
const [W, H] = mode === 'short' ? [1080, 1920] : [1920, 1080];
const outDir = join(here, '../../output/dead-internet');
mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 400, height: 400 } });
await page.setContent(`<html><body style="margin:0"><canvas id="c" width="${W}" height="${H}"></canvas></body></html>`);
await page.addScriptTag({ content: readFileSync(join(here, 'scenes.js'), 'utf8') });
await page.evaluate(() => document.fonts.ready);
const total = await page.evaluate((m) => (m === 'short' ? VIDEO.SHORT : VIDEO.LONG).reduce((a, s) => a + s[1], 0), mode);

const frame = (t) => page.evaluate(([t, m]) => {
  const c = document.getElementById('c'), ctx = c.getContext('2d');
  const tl = m === 'short' ? VIDEO.SHORT : VIDEO.LONG;
  const { cap, u } = VIDEO.render(ctx, c.width, c.height, t, tl);
  const clean = c.toDataURL('image/jpeg', 0.93);
  VIDEO.drawCaption(ctx, c.width, c.height, u, cap);
  return [clean, c.toDataURL('image/jpeg', 0.93)];
}, [t, mode]);
const buf = (d) => Buffer.from(d.slice(d.indexOf(',') + 1), 'base64');

if (previewArg > 0) {
  for (const t of process.argv[previewArg + 1].split(',').map(Number)) {
    const [, cap] = await frame(t);
    writeFileSync(join(outDir, `preview-${mode}-${t}.jpg`), buf(cap));
  }
  await browser.close(); process.exit(0);
}

const enc = (name) => {
  const p = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', join(outDir, name)], { stdio: ['pipe', 'inherit', 'inherit'] });
  return p;
};
const a = enc(`internet-dying-${mode}-clean.mp4`), b = enc(`internet-dying-${mode}-captions.mp4`);
const write = (p, d) => new Promise((r) => (p.stdin.write(d) ? r() : p.stdin.once('drain', r)));
const N = Math.round(total * FPS);
for (let f = 0; f < N; f++) {
  const [c1, c2] = await frame(f / FPS);
  await Promise.all([write(a, buf(c1)), write(b, buf(c2))]);
  if (f % 300 === 0) console.log(`${mode}: ${f}/${N}`);
}
a.stdin.end(); b.stdin.end();
await Promise.all([a, b].map((p) => new Promise((r) => p.on('close', r))));
await browser.close();
console.log(`done: ${total}s`);
