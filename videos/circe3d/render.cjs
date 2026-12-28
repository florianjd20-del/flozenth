// Rendert die three.js-Szene Bild für Bild in Headless-Chromium und baut das MP4.
//   node render.cjs                      -> circe3d.mp4 (mit song.m4a, falls vorhanden)
//   node render.cjs --preview 1,5,9,13   -> preview_<sek>.jpg
const { chromium } = require('playwright');
const http = require('http');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const DIR = __dirname, FPS = 24, DAUER = 17.4;
const TYPEN = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript' };

const server = http.createServer((req, res) => {
  const p = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(DIR) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPEN[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const url = `http://127.0.0.1:${server.address().port}/index.html`;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 720, height: 1280 } });
  page.on('pageerror', e => console.error('Seitenfehler:', e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.bereit === true, null, { timeout: 60000 });

  const grab = async (sec, datei, q = 0.93) => {
    const data = await page.evaluate(([s, q]) => { window.renderAt(s); return document.querySelector('canvas').toDataURL('image/jpeg', q); }, [sec, q]);
    fs.writeFileSync(datei, Buffer.from(data.split(',')[1], 'base64'));
  };

  const i = process.argv.indexOf('--preview');
  if (i > 0) {
    for (const s of process.argv[i + 1].split(',').map(Number)) await grab(s, path.join(DIR, `preview_${s}.jpg`));
  } else {
    const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'circe-'));
    const n = Math.round(DAUER * FPS);
    const t0 = Date.now();
    for (let k = 0; k < n; k++) {
      await grab(k / FPS, path.join(tmp, String(k).padStart(4, '0') + '.jpg'), 0.95);
      if (k % 48 === 0) console.log(`Bild ${k}/${n}  (${((Date.now() - t0) / 1000 / (k + 1)).toFixed(2)} s/Bild)`);
    }
    const args = ['-v', 'error', '-y', '-framerate', String(FPS), '-i', path.join(tmp, '%04d.jpg')];
    const song = path.join(DIR, 'song.m4a');
    if (fs.existsSync(song)) args.push('-i', song, '-c:a', 'aac', '-b:a', '192k', '-shortest');
    args.push('-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', path.join(DIR, 'circe3d.mp4'));
    execFileSync('ffmpeg', args, { stdio: 'inherit' });
    console.log('fertig:', path.join(DIR, 'circe3d.mp4'));
  }
  await browser.close();
  server.close();
})();
