import { chromium } from 'playwright'; import fs from 'fs'; import { spawn } from 'child_process';
const job = JSON.parse(fs.readFileSync(process.argv[2])), VW = job.w || 1280, VH = job.h || 720, tx = {}; for (const f of fs.readdirSync(job.tex || 'tex').filter(f => f.endsWith('.png'))) tx[f.slice(0, -4)] = 'data:image/png;base64,' + fs.readFileSync((job.tex || 'tex') + '/' + f).toString('base64');
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: VW, height: VH } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() == 'error' && console.log('CON', m.text().slice(0, 300)));
await p.setContent('<body style="margin:0"></body>'); await p.evaluate(([t, d, w, h, ss]) => { window.TEX = t; window.DIM = d; window.VW = w; window.VH = h; window.SS = ss; }, [tx, JSON.parse(fs.readFileSync(job.tex ? job.tex + '/dim.json' : 'dim.json')), VW, VH, job.ss || 1]); await p.addScriptTag({ path: 'party3d.bundle.js' }); await p.waitForFunction('window.READY'); await p.evaluate('pre()');
const get = async t => Buffer.from((await p.evaluate(t => frame(t), t)).split(',')[1], 'base64');

const j = job.jobs.find(q => q.kind == process.argv[3]); await p.evaluate(j => { window.JENV = j.env || null; window.P3 = !!j.p3; load(j.kind, ...j.args); }, j); await get(0); await p.waitForTimeout(900);
const T = async (n, f) => { const t = Date.now(); for (let i = 0; i < 8; i++) await f(5 + i / 30); console.log(n, (Date.now() - t) / 8); };

await p.evaluate(() => { window.OF = HTMLCanvasElement.prototype.toDataURL; window.Q = 1; HTMLCanvasElement.prototype.toDataURL = function () { const t = performance.now(), g = this.getContext('webgl2'); const px = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); window.R1 = performance.now(); if (window.Q == 0) return ''; const s = window.OF.call(this, 'image/jpeg', window.Q); window.R2 = performance.now(); return s; }; });

const M = async n => { await p.evaluate(() => { window.Q = 0; frame(5); }); let r = 0; for (let i = 0; i < 5; i++) r += await p.evaluate(t => { const t0 = performance.now(); frame(t); return R1 - t0; }, 5 + i / 30) / 5; console.log(n, r.toFixed(0)); };
await M('base'); console.log(await p.evaluate(() => JSON.stringify(window.RINFO?.() || 0))); await b.close();