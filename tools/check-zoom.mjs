#!/usr/bin/env node
// Opens every page at 200% and 400% browser zoom and refuses what zoom broke.
//
// Ryan's ask, 2027-01-01, for blurry sight. Zooming a 1280px window makes it 640px
// wide and 400 tall at 200%, and 320 by 256 at 400%, which is the size WCAG 1.4.10
// (Reflow) asks a page to work at. The first run found every room readable and the
// CB's bar over two fifths of it, a mirror that covered the rails it was for, and
// some ends of links cut off. Short is as much the trouble as narrow, and nothing
// else here draws a short window.
//
//   SIDEWAYS  The page is wider than the window, or words or a control run off it.
//   CUT OFF   Words end outside the box that clips them.
//   OVER      Two pieces of writing on top of each other.
//   COVERED   Something that stays put while the page scrolls (fixed or sticky)
//             takes more of the window than MOST allows, the CB's bar included.
//   RADIO     Signed on, the radio folded, Small and Normal leaves the room its share.
//
// What is the same at full size is not zoom's doing and is not refused. A box that
// scrolls is a way to read what is in it. Words in a 3D street's stage run past it on
// purpose. NOT LOOKED AT: a game or a 3D room once it is running, the CB's own pages
// signed on, and any browser but Chrome.
//
//   node tools/check-zoom.mjs                  pages changed since they last passed
//   node tools/check-zoom.mjs --all            every page
//   node tools/check-zoom.mjs the-den.html     one page
//   node tools/check-zoom.mjs --break short    without the short-window rules, to see it refuse
import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';

const HERE = fileURLToPath(import.meta.url), ROOT = path.resolve(path.dirname(HERE), '..');
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const args = process.argv.slice(2).filter(a => a !== '--all'), at = args.indexOf('--break');
const how = at < 0 ? '' : args.splice(at, 2)[1];
const fresh = process.argv.includes('--all') || how || args.length || process.env.RENDER_FRESH;
const AT_ONCE = Math.max(2, Math.min(6, os.cpus().length - 4));
if (how && how !== 'short') { console.log('REFUSING: --break takes short.'); process.exit(1); }
const SHORT = '@media (max-width: 340px), (max-height: 320px)';
const ZOOMS = [[1280, 800, ''], [640, 400, '200%'], [320, 256, '400%']];
// The most of the window, in hundredths, that one thing which stays put may take.
const MOST = { 640: 36, 320: 36 };
// The chat page is the radio, the whole window on purpose.
const WHOLE = { 'chat.html': /./ };

// ── This Mac's record ──
const sha = x => crypto.createHash('sha256').update(x).digest('hex'), seen = {};
const file = f => seen[f] ??= fs.existsSync(path.join(ROOT, f)) ? sha(fs.readFileSync(path.join(ROOT, f))) : 'missing';
const plist = path.resolve(path.dirname(CHROME), '../Info.plist');
if (!fs.existsSync(CHROME)) { console.log('REFUSING: no Chrome, so nothing can be drawn.'); process.exit(1); }
const base = sha(fs.readFileSync(HERE)) + sha(fs.readFileSync(plist));
const key = (page, files) => sha([base, page, ...files.map(f => f + file(f))].join('\n'));
const BOOK = path.join(ROOT, '.cache', 'render', 'check-zoom.json');
let book = {}; try { book = JSON.parse(fs.readFileSync(BOOK, 'utf8')); } catch (e) { /* the first time */ }

const RADIO = 'radio';
const every = [RADIO, ...fs.readdirSync(ROOT).filter(f => f.endsWith('.html') && !f.startsWith('.')).sort()];
const asked = args.length ? args : every;
const lost = asked.filter(f => !every.includes(f));
if (lost.length) { console.log(`REFUSING: no page called ${lost.join(', ')}.`); process.exit(1); }
const pages = fresh ? asked : asked.filter(f => !book[f] || book[f].key !== key(f, book[f].files));
if (!pages.length) { console.log(`check-zoom: nothing that decides any of ${asked.length - 1} pages or the radio has changed since each passed at both zooms.`); process.exit(0); }

// ── A server and a Chrome of its own ──
const TYPE = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2' };
const server = http.createServer((q, a) => {
  const f = decodeURIComponent(new URL(q.url, 'http://x').pathname).slice(1) || 'index.html', p = path.join(ROOT, f);
  if (!p.startsWith(ROOT + path.sep) || f.split('/').some(x => x.startsWith('.')) || !fs.existsSync(p) || !fs.statSync(p).isFile()) { a.writeHead(404); return a.end(); }
  a.writeHead(200, { 'content-type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'max-age=600' });
  a.end(how && f === 'cb.css' ? fs.readFileSync(p, 'utf8').replace(SHORT, '@media (max-width: 1px)') : how && f === 'love.css' ? fs.readFileSync(p, 'utf8').replaceAll('and (max-height: 500px)', 'and (max-height: 1px)') : fs.readFileSync(p));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
// The radio signs on at an address of its own, so its pass is in no other page's storage.
const HOME = `http://127.0.0.1:${server.address().port}/`, ELSEWHERE = HOME.replace('127.0.0.1', 'localhost');
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'zoom-'));
const port = 14600 + Math.floor(Math.random() * 400);
const chrome = spawn(CHROME, ['--headless=new', '--hide-scrollbars', '--mute-audio', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost', '--disable-background-timer-throttling',
  '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const nap = ms => new Promise(r => setTimeout(r, ms));
let up; for (let t = 0; t < 60 && !up; t++) { await nap(250); try { up = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch (e) { /* not yet */ } }
if (!up) { console.log('REFUSING: Chrome did not start.'); process.exit(1); }

// ── Everything in this function runs in the page ──
const probe=async()=>{
 const W=innerWidth,H=innerHeight,cs=new Map(),C=e=>{let c=cs.get(e);if(!c)cs.set(e,c=getComputedStyle(e));return c;};
 document.querySelectorAll('.doors > li').forEach(l=>l.setAttribute('data-near',''));
 const st=document.createElement('style');st.textContent='.doors > li{content-visibility:visible!important}';document.head.append(st);
 await Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,1500))]);await new Promise(r=>setTimeout(r,250));
 const name=e=>{let n=e.tagName.toLowerCase();const c=(typeof e.className==='string'?e.className:e.className?.baseVal||'').trim().split(/\s+/).filter(Boolean).slice(0,2).join('.');return n+(c?'.'+c:'');};
 const out={page:0,wide:[],cut:[],lap:[],fix:[]};
 const sw=document.scrollingElement.scrollWidth;if(sw>W+1)out.page=sw;
 const texts=[];const wk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;const seen=new Map();
 while(n=wk.nextNode()){const t=n.nodeValue.trim();if(t.length<2)continue;const e=n.parentElement;if(/^(SCRIPT|STYLE|NOSCRIPT|OPTION|TEMPLATE)$/.test(e.tagName)||e.closest('svg,[aria-hidden="true"],[hidden],.skip,[data-ps-stage]'))continue;const c=C(e);if(c.visibility!=='visible'||!e.checkVisibility({opacityProperty:true}))continue;
  const r=document.createRange();r.selectNodeContents(n);const rs=[...r.getClientRects()].filter(x=>x.width>1&&x.height>3);if(!rs.length)continue;
  // clip chain
  let sc=false,clip=null,fixed=false,sr=false;for(let p=e;p&&p!==document.documentElement;p=p.parentElement){const k=C(p);if(k.position==='fixed'||k.position==='sticky')fixed=true;const b=p.getBoundingClientRect();if((b.width<=2||b.height<=2)&&k.overflow!=='visible'||k.clipPath.startsWith('inset(50')||/rect\(0/.test(k.clip)){sr=true;break;}
   if(p===document.body)break;if(/auto|scroll/.test(k.overflowX)||/auto|scroll/.test(k.overflowY)){sc=true;break;}if(!clip&&(/hidden|clip/.test(k.overflowX)||/hidden|clip/.test(k.overflowY)))clip=[p,b,k];}
  if(sr)continue;const mx=Math.max(...rs.map(x=>x.right)),mn=Math.min(...rs.map(x=>x.left));
  if(!sc&&(mx>W+2||mn<-2))out.wide.push([name(e),Math.round(mx>W+2?mx-W:mn),t.slice(0,40)]);
  if(clip&&!sc){const b=clip[1];const ox=Math.max(mx-b.right,b.left-mn),oy=Math.max(...rs.map(x=>x.bottom))-b.bottom;if(ox>3||oy>5)out.cut.push([name(clip[0]),Math.round(Math.max(ox,oy)),t.slice(0,40),clip[2].textOverflow==='ellipsis'||clip[2].webkitLineClamp!=='none'?'ellipsis':'']);}
  if(!fixed&&!sc&&!(clip&&C(clip[0]).position==='fixed')){const fs=parseFloat(c.fontSize);for(const x of rs){const m=(x.top+x.bottom)/2;texts.push([x.left,m-fs*.38,x.right,m+fs*.38,e,t,n]);}}}
 texts.sort((a,b)=>a[1]-b[1]);const had=new Set();
 for(let i=0;i<texts.length;i++){const a=texts[i];for(let j=i+1;j<texts.length&&texts[j][1]<a[3];j++){const b=texts[j];if(a[6]===b[6]||a[4].contains(b[4])||b[4].contains(a[4]))continue;const w=Math.min(a[2],b[2])-Math.max(a[0],b[0]),h=Math.min(a[3],b[3])-Math.max(a[1],b[1]);if(w>4&&h>.4*Math.min(a[3]-a[1],b[3]-b[1])){const k=name(a[4])+'|'+name(b[4]);if(!had.has(k)){had.add(k);out.lap.push([name(a[4])+' over '+name(b[4]),Math.round(h),a[5].slice(0,24)+' / '+b[5].slice(0,24)]);}}}}
 // controls and pictures past the edge
 for(const e of document.querySelectorAll('button,a,input,select,textarea,img,video,iframe,table,pre')){if(e.closest('[aria-hidden="true"],[hidden],.skip,svg,[data-ps-stage]'))continue;const b=e.getBoundingClientRect();if(b.width<3||b.height<3||!e.checkVisibility())continue;const c=C(e);if(c.visibility!=='visible')continue;let sc=false;for(let p=e;p&&p!==document.body;p=p.parentElement){const k=C(p);if(/auto|scroll/.test(k.overflowX)||p.getBoundingClientRect().width<=2)sc=true;}if(!sc&&(b.right>W+2||b.left<-2))out.wide.push([name(e),Math.round(b.right>W+2?b.right-W:b.left),(e.textContent||e.alt||e.title||'').trim().slice(0,40)]);}
 const roots=[document,...[...document.querySelectorAll('*')].filter(e=>e.shadowRoot).map(e=>e.shadowRoot)];
 for(const r of roots)for(const e of r.querySelectorAll('*')){const c=getComputedStyle(e);if(c.position!=='fixed'&&c.position!=='sticky')continue;if(c.pointerEvents==='none'||c.visibility!=='visible')continue;const b=e.getBoundingClientRect();if(b.width<20||b.height<10)continue;const w=Math.min(b.right,W)-Math.max(b.left,0);if(w<1||b.height>H*3)continue;const sh=Math.round(100*Math.min(b.height,H)*w/(W*H));if(sh>=(c.position==='sticky'?25:15))out.fix.push([name(e)+' '+c.position,sh,Math.round(w)+'x'+Math.round(b.height)]);}
 const d=(l)=>{const m=new Map();for(const x of l){const k=x[0];if(!m.has(k))m.set(k,[...x,1]);else{const y=m.get(k);if(Math.abs(x[1])>Math.abs(y[1]))y[1]=x[1];y[y.length-1]++;}}return[...m.values()];};
 out.wide=d(out.wide);out.cut=d(out.cut);out.fix=d(out.fix);return out;};
const filesIn = () => [...new Set(performance.getEntriesByType('resource').map(r => new URL(r.name)).filter(u => u.origin === location.origin && !u.pathname.startsWith('/cb/')).map(u => decodeURIComponent(u.pathname.slice(1))))].filter(f => /\.(js|css|json|woff2|svg|webp|jpg|png)$/.test(f)).sort();

async function tab() {
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0, loaded; const wait = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { wait[m.id]?.(m); delete wait[m.id]; } else if (m.method === 'Page.loadEventFired') loaded?.(); };
  const send = (method, params = {}) => new Promise(r => { wait[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
  const run = async expression => { const r = (await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception?.description || 'an error').split('\n')[0]); return r.result.value; };
  await send('Page.enable'); await send('Emulation.setFocusEmulationEnabled', { enabled: true });
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  const open = async (f, W, H, home = HOME) => {
    await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
    const up = new Promise(r => { loaded = () => r(true); setTimeout(() => r(false), 20000); });
    await send('Page.navigate', { url: home + f }); if (!await up) throw new Error(`${f} did not load`);
  };
  return { send, run, open };
}

const faults = [], passed = {}, queue = pages.filter(f => f !== RADIO);
async function work() {
  const t = await tab(); let f;
  while ((f = queue.shift())) {
    const mine = []; let base, files = [];
    for (const [W, H, zoom] of ZOOMS) {
      await t.open(f, W, H); const r = await t.run(`(${probe})()`);
      files = [...new Set([...files, ...await t.run(`(${filesIn})()`)])];
      if (!zoom) { base = r; continue; }
      const was = k => new Set(base[k].map(x => x[0])), say = (k, x, s) => mine.push(`${f} at ${zoom}  ${k}  ${s}`);
      if (r.page) say('SIDEWAYS', 0, `the page is ${r.page}px wide in a window of ${W}px`);
      for (const x of r.wide) if (!was('wide').has(x[0])) say('SIDEWAYS', x, `${x[0]} runs ${Math.abs(x[1])}px off the window: “${x[2]}”`);
      for (const x of r.cut) if (!was('cut').has(x[0]) && !x[3]) say('CUT OFF', x, `${x[0]} cuts ${x[1]}px off “${x[2]}”`);
      for (const x of r.lap) if (!was('lap').has(x[0])) say('OVER', x, `${x[0]} by ${x[1]}px: “${x[2]}”`);
      for (const x of r.fix) if (x[1] > MOST[W] && !WHOLE[f]?.test(x[0])) say('COVERED', x, `${x[0]} takes ${x[1]}% of the window (${x[2]}), and ${MOST[W]}% is the most`);
    }
    faults.push(...mine); if (!mine.length) passed[f] = { files, key: key(f, files) };
  }
}

// The radio, signed on, in a room, at 400%: how much of the window it leaves.
async function radio() {
  const t = await tab(), mine = []; let files = [], last;
  for (const [what, state, most] of [['folded', { folded: true }, 20], ['at Small', { folded: false, size: 'small' }, 62], ['at Normal', { folded: false, size: 'normal' }, 62]]) {
    if (last) await t.send('Page.removeScriptToEvaluateOnNewDocument', { identifier: last });
    const src = `localStorage.setItem('love-cb', JSON.stringify(Object.assign({ handle: 'Tester', pass: 'cb2.acct.VGVzdGVy.1.' + (Math.floor(Date.now() / 1000) + 2e6) + '.x', base: false, roles: [], claimed: true, band: 'world' }, ${JSON.stringify(state)})));`
      + `const real = window.fetch; window.fetch = function (u) { const p = new URL(typeof u === 'string' ? u : u.url, location.href).pathname; return p.startsWith('/cb/') ? Promise.resolve(new Response(JSON.stringify(p === '/cb/channel' ? { messages: [{ id: 'a1', handle: 'Robin', text: 'Hello', t: Date.now() - 6e4, claimed: true }], now: Date.now(), v: '1', beacons: [], roles: [], going: [], mention: [] } : {}), { status: 200, headers: { 'content-type': 'application/json' } })) : real.apply(this, arguments); };`;
    last = (await t.send('Page.addScriptToEvaluateOnNewDocument', { source: src })).result.identifier;
    await t.open('the-den.html', 320, 256, ELSEWHERE);
    const r = await t.run(`(async () => { let b; for (let i = 0; i < 40 && !b; i++) { await new Promise(r => setTimeout(r, 150)); b = [...document.querySelectorAll('*')].find(e => e.shadowRoot && e.shadowRoot.querySelector('.cb-radio:not(.cb-guest)'))?.shadowRoot; }
      if (!b) return null; await new Promise(r => setTimeout(r, 700)); const x = b.querySelector('.cb-radio').getBoundingClientRect(), bar = b.querySelector('.cb-bar');
      return { tall: Math.round(100 * x.height / innerHeight), off: x.left < 0 || x.right > innerWidth + 1, rows: new Set([...bar.querySelectorAll('a,button')].filter(e => e.getClientRects().length).map(e => Math.round((e.getBoundingClientRect().top + e.getBoundingClientRect().bottom) / 24))).size }; })()`);
    files = [...new Set([...files, ...await t.run(`(${filesIn})()`)])];
    if (!r) { mine.push(`the radio ${what}: it never came, so nothing was looked at`); continue; }
    if (r.tall > most) mine.push(`the radio ${what} at 400%  COVERED  it is ${r.tall}% of the window’s height, and ${most}% is the most`);
    if (r.off) mine.push(`the radio ${what} at 400%  SIDEWAYS  it runs off the window`);
    if (r.rows > 1) mine.push(`the radio ${what} at 400%  COVERED  its bar is in ${r.rows} rows`);
  }
  faults.push(...mine); if (!mine.length) passed[RADIO] = { files, key: key(RADIO, files) };
}

const began = Date.now(); let broke = null;
try { await Promise.all([...Array.from({ length: Math.min(AT_ONCE, queue.length) }, work), ...(pages.includes(RADIO) ? [radio()] : [])]); } catch (e) { broke = e; }
chrome.kill(); server.close(); await nap(500); fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
if (broke) { console.log('REFUSING: ' + broke.message); process.exit(1); }
if (!how) { fs.mkdirSync(path.dirname(BOOK), { recursive: true }); fs.writeFileSync(BOOK, JSON.stringify({ ...Object.fromEntries(Object.entries(book).filter(([f]) => every.includes(f) && !pages.includes(f))), ...passed })); }
if (faults.length) { console.log(`REFUSING: ${faults.length} thing${faults.length > 1 ? 's' : ''} that browser zoom broke.\n  ` + faults.sort().join('\n  ')); process.exit(1); }
console.log(`check-zoom: ${pages.length} looked at, at 200% and 400%, and nothing off the window, cut off, written over or covering the page. (${Math.round((Date.now() - began) / 1000)}s, ${asked.length - pages.length} unchanged)`);
process.exit(0);
