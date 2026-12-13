// Render the Blueprint Velocity engine to MP4 with headless Chromium.
// node render_web.js OUTFILE [--fps 30] [--stills t1,t2,...] [--from s --to e]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const out = process.argv[2], fps = +arg('--fps', 30), stills = arg('--stills'), WORKERS = +arg('--workers', 4);
const url = 'file://' + path.join(__dirname, 'index.html');

async function page(browser) {
  const p = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto(url); await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => Promise.all([...document.fonts].map(f => f.load())));
  return p;
}
async function grab(p, t, q = 0.93) {
  const b64 = await p.evaluate(([t, q]) => { renderFrame(t); return document.getElementById('c').toDataURL('image/jpeg', q).slice(23); }, [t, q]);
  return Buffer.from(b64, 'base64');
}
(async () => {
  const browser = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] });
  if (stills) {
    const p = await page(browser);
    for (const t of stills.split(',').map(Number)) fs.writeFileSync(path.join(out, `w_${t.toFixed(2)}.jpg`), await grab(p, t));
    await browser.close(); return;
  }
  const p0 = await page(browser); const total = +arg('--to', await p0.evaluate(() => TOTAL)), start = +arg('--from', 0); await p0.close();
  const nf = Math.round((total - start) * fps), per = Math.ceil(nf / WORKERS), parts = [];
  await Promise.all([...Array(WORKERS)].map(async (_, w) => {
    const f0 = w * per, f1 = Math.min(nf, f0 + per); if (f0 >= f1) return;
    const part = `${out}.part${w}.mp4`; parts[w] = part;
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', part]);
    let p = await page(browser);
    for (let f = f0; f < f1; f++) {
      if ((f - f0) % 600 === 599) { await p.close().catch(() => { }); p = await page(browser); } // recycle to keep memory flat
      let buf;
      for (let tries = 0; ; tries++) {
        try { buf = await grab(p, start + f / fps); break; }
        catch (e) { if (tries > 3) throw e; console.log(`worker ${w} frame ${f} retry: ${String(e.message).slice(0, 80)}`); await p.close().catch(() => { }); p = await page(browser); }
      }
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (w === 0 && f % 300 === 0) console.log(`progress ${Math.round(100 * f / f1)}%`);
    }
    await p.close().catch(() => { });
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }));
  await browser.close();
  const lst = out + '.txt'; fs.writeFileSync(lst, parts.filter(Boolean).map(p => `file '${path.resolve(p)}'`).join('\n'));
  await new Promise(r => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], { stdio: 'inherit' }).on('close', r));
  parts.filter(Boolean).forEach(p => fs.unlinkSync(p)); fs.unlinkSync(lst); console.log('done', out);
})();
