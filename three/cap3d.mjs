import { chromium } from 'playwright'; import fs from 'fs'; import { spawn } from 'child_process';
const job = JSON.parse(fs.readFileSync(process.argv[2])), VW = job.w || 1280, VH = job.h || 720, tx = {}; for (const f of fs.readdirSync('tex')) tx[f.slice(0, -4)] = 'data:image/png;base64,' + fs.readFileSync('tex/' + f).toString('base64');
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: VW, height: VH } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() == 'error' && console.log('CON', m.text().slice(0, 300)));
await p.setContent('<body style="margin:0"></body>'); await p.evaluate(([t, d, w, h]) => { window.TEX = t; window.DIM = d; window.VW = w; window.VH = h; }, [tx, JSON.parse(fs.readFileSync('dim.json')), VW, VH]); await p.addScriptTag({ path: 'party3d.bundle.js' }); await p.waitForFunction('window.READY'); await p.evaluate('pre()');
const get = async t => Buffer.from((await p.evaluate(t => frame(t), t)).split(',')[1], 'base64');
for (const j of job.jobs) { await p.evaluate(j => load(j.kind, ...j.args), j); await get(0); await p.waitForTimeout(700);
  if (j.prev) { let i = 0; for (const t of j.prev) fs.writeFileSync(`prev/${String(i++).padStart(2, '0')}.jpg`, await get(t)); continue; }
  if (fs.existsSync(j.out)) continue; const n = Math.round(j.dur * 30), ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', j.out + '.part.mp4'], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) if (!ff.stdin.write(await get(i / 30))) await new Promise(r => ff.stdin.once('drain', r)); ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.renameSync(j.out + '.part.mp4', j.out); console.log('JOB', j.out, n); }
await b.close(); console.log('ALLJOBS');
