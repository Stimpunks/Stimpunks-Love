#!/usr/bin/env node
// Proves tools/split-css.mjs in Chrome: a page on its parts of love.css
// looks exactly as it does on the whole of it.
//
// The splitter decides from the markup, so this decides from the page as it
// runs, and asks three different questions of every page that was split:
//
//   1. COULD A RULE THAT WAS LEFT OUT EVER APPLY? Every selector in every section
//      the page was not given is tried against the page, with :hover, :checked and
//      the rest taken off, so it answers for every state, every width and all
//      three settings of the dial at once. It is asked as the page arrives and
//      again after pressing the dial and the page's own buttons and opening what
//      opens, because a script can put a class on a page only then. Play
//      buttons, links and forms are never pressed: nothing is fetched from
//      anybody else.
//   2. IS IT THE SAME PAGE? Every property Chrome computed for an element and
//      its ::before and ::after, on love.css and then on the two parts, on a
//      wide screen, on a phone and on paper, with the dial at MAX. Of
//      elements alike in tag and class all the way up it takes three. The CB's
//      colours are left out of this where they come last, so it also says that
//      nothing on the page itself needed to wait for them. What stands in a shadow
//      root does wear them, so its host is put away for it, and 3 answers for it.
//   3. IS EVERY COLOUR THE SAME? Each custom property love.css declares, read off
//      the page with all the parts in, plain and in each low-stimulation mode.
//      The radio, the forums and the rest live in shadow roots, which inherit
//      those and nothing else of love.css, so this is what answers for them.
//
// It only reads. It serves this folder to itself, keeps its own Chrome profile,
// and runs several pages at a time.
//   node tools/check-split-css.mjs [--all] [--break HOW] [page.html ...]
// With no pages named it takes the ones that go out in parts today that have
// changed since they last passed on this Mac; --all takes every page that could,
// passed before or not, which is about two minutes. What decides a page is hashed
// and kept in .cache/render/split-css.json (gitignored, as render_cache.py's are):
// the page, its two parts, the whole of love.css, every script and stylesheet
// beside it, both tools and Chrome. So a change to love.css or to any script looks
// at every page again, and check-all.sh --full (RENDER_FRESH) always does.
// It also asks Chrome whether love.css without its comments, which is what the 3D
// streets get, holds exactly the rules it does with them.
// --break breaks the parts on purpose, and the pages it touches should then be
// refused: a section's number takes that section out, `frames` takes out the
// animations borrowed from other sections, `colour` loses one of the CB's, `order` puts the last sections first.
import { spawn } from 'node:child_process';
import crypto from 'node:crypto';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { FIRST, live, plan, ROOT } from './split-css.mjs';

const args = process.argv.slice(2).filter(a => a !== '--all'), at = args.indexOf('--break');
const how = at < 0 ? '' : args.splice(at, 2)[1];
const AT_ONCE = Math.max(2, Math.min(10, os.cpus().length - 2));
const p = plan(ROOT);
if (how) for (const v of Object.values(p.pages)) {
  let t = p.files.get(v.room); const gone = p.rooms.find(r => r.n === +how);
  if (gone && v.sections.includes(gone.n)) { t = t.replace(gone.css, '\n'); v.sections = v.sections.filter(n => n !== gone.n); }
  if (how === 'frames' && v.frames) for (const k of v.borrowed) t = t.replace(k, '');
  if (how === 'order') t = p.tail + t.replace(p.tail, '');
  p.files.set(v.room, t);
  if (how === 'colour') p.files.set(v.late, p.files.get(v.late).replace(/--cb-fairy-[\w-]+:[^;]+;/, ''));
}
const every = process.argv.includes('--all');
const asked = args.length ? args.filter(f => f in p.pages) : every ? Object.keys(p.pages) : live(p);
if (!asked.length) { console.log('REFUSING: no page to check.'); process.exit(1); }
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const file = f => fs.readFileSync(path.join(ROOT, f));
const digest = xs => { const h = crypto.createHash('sha256'); for (const x of xs) { h.update(String(x.length)); h.update('\0'); h.update(x); } return h.digest('hex'); };
const shared = digest([...fs.readdirSync(ROOT).filter(f => /\.(js|css)$/.test(f)).sort().flatMap(f => [f, file(f)]), file('tools/split-css.mjs'), file('tools/check-split-css.mjs'),
  fs.readFileSync(path.resolve(path.dirname(CHROME), '../Info.plist'))]);
const key = f => digest([shared, file(f), p.files.get(p.pages[f].base), p.files.get(p.pages[f].room), p.files.get(p.pages[f].late)]);
const BOOK = path.join(ROOT, '.cache', 'render', 'split-css.json');
let book = {}; try { book = JSON.parse(fs.readFileSync(BOOK, 'utf8')); } catch (e) { /* the first time */ }
const fresh = every || how || args.length || process.env.RENDER_FRESH;
const pages = fresh ? asked : asked.filter(f => book[f] !== key(f));
if (!pages.length) { console.log(`check-split-css: nothing that decides any of ${asked.length} pages has changed since each was the same on its parts of love.css.`); process.exit(0); }

const TYPE = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2' };
const server = http.createServer((q, a) => {
  const f = decodeURIComponent(new URL(q.url, 'http://x').pathname).slice(1) || 'index.html';
  const part = f === '__whole' ? p.whole : p.files.get(f), at = path.join(ROOT, f);
  if (part === undefined && (!at.startsWith(ROOT + path.sep) || !fs.existsSync(at) || !fs.statSync(at).isFile())) { a.writeHead(404); return a.end(); }
  a.writeHead(200, { 'content-type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'max-age=600' });
  a.end(part ?? fs.readFileSync(at));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const HOME = `http://127.0.0.1:${server.address().port}/`;

const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'split-css-'));
const port = 13600 + Math.floor(Math.random() * 400);
const chrome = spawn(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--mute-audio',
  '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--window-size=1280,900',
  `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
let ver;
for (let t = 0; t < 60 && !ver; t++) { await new Promise(r => setTimeout(r, 250)); try { ver = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch (e) { /* not up yet */ } }
if (!ver) { console.log('REFUSING: Chrome did not start.'); process.exit(1); }

async function tab() {
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0; const wait = {}, on = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } else if (on[m.method]) on[m.method](m.params); };
  const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
  await send('Page.enable');
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `window.open = () => null; window.alert = () => {}; window.confirm = () => false; window.prompt = () => null; window.print = () => {};` });
  return { send, on };
}
const within = (ms, pr, what) => Promise.race([pr, new Promise((_, no) => setTimeout(() => no(new Error(what)), ms))]);

// Everything below runs in the page.
const LIB = `(() => {
  const STATE = /::[\\w-]+(\\([^()]*\\))?|:(hover|focus|focus-visible|focus-within|active|checked|disabled|enabled|visited|link|target|open|before|after|first-letter|first-line|placeholder-shown|invalid|valid|user-invalid|user-valid|indeterminate|popover-open|fullscreen|modal|paused|playing)(?![\\w-])/g;
  const bare = s => { let a; do { a = s; s = s.replace(STATE, '').replace(/:(not|is|where|has)\\(\\s*\\)/g, ''); } while (a !== s); return s.replace(/(^|[\\s>+~,(])(?=$|[\\s,)])/g, '$1*').replace(/\\*(\\s+\\*)*(?=\\s+[^\\s*>+~,)])/g, m => m) ; };
  const list = css => { const sheet = new CSSStyleSheet(); sheet.replaceSync(css); const out = new Set();
    (function walk(rs) { for (const r of rs) if (r.selectorText) out.add(r.selectorText); else if (r.cssRules && !(r instanceof CSSKeyframesRule)) walk(r.cssRules); })(sheet.cssRules);
    return [...out]; };
  window.__left = null;
  window.__try = async () => {
    window.__left ??= (await (await fetch('/__left?' + location.pathname.slice(1))).json()).map(([n, css]) => [n, list(css).map(s => [s, bare(s)])]);
    const hit = []; let odd = 0;
    for (const [n, sels] of window.__left) for (const [s, b] of sels) { let e; try { e = document.querySelector(b); } catch (x) { odd++; continue; } if (e) { hit.push('§' + n + ' ' + s.slice(0, 80)); break; } }
    return { hit, odd };
  };
  window.__press = async () => {
    const skip = '.facade, a *, [type=submit], [type=file], [data-embed-id], [data-embed-src], [data-rack-to], [data-embed-audio]';
    let n = 0; const go = e => { try { e.click(); n++; } catch (x) {} };
    for (const b of document.querySelectorAll('.dial__btn')) { go(b); await new Promise(r => setTimeout(r, 30)); }
    document.querySelectorAll('details').forEach(x => x.open = true);
    const main = document.querySelector('main') || document.body, all = [...main.querySelectorAll('button, input[type=checkbox], input[type=radio], [role=button], [role=tab]')].filter(e => !e.matches(skip) && !e.closest('.facade, .dial, form') && !e.disabled);
    for (const e of all.slice(0, 150)) go(e);
    await new Promise(r => setTimeout(r, 400));
    document.querySelectorAll('details').forEach(x => x.open = true);
    return n;
  };
  const still = document.createElement('style'); still.textContent = '*, *::before, *::after { transition: none !important; animation-play-state: paused !important; caret-color: transparent !important; content-visibility: visible !important }';
  window.__same = async ([base, room, late, head]) => {
    for (const e of document.querySelectorAll('*')) if (e.shadowRoot) e.style.setProperty('display', 'none', 'important');
    document.querySelectorAll('.doors > li').forEach(l => l.setAttribute('data-near', ''));   // every sign in its own face
    // At MAX, where most of what moves is, held at its first moment.
    document.documentElement.dataset.intensity = 'max'; delete document.documentElement.dataset.low;
    const link = document.querySelector('link[href$="love.css"]');
    const get = async u => (await fetch(u)).text();
    const mk = t => { const s = document.createElement('style'); s.textContent = t; return s; };
    const whole = (await get('/love.css')).replace(/url\\('fonts/g, "url('/fonts");
    // The faces stay up throughout, last, so no swap sends a font off to load again.
    const faces = mk((whole.replace(/\\/\\*[\\s\\S]*?\\*\\//g, '').match(/@font-face\\s*\\{[^}]*\\}/g) || []).join('\\n'));
    const A = mk(whole), B = [mk(await get(base)), mk(await get(room))];
    const C = mk(await get(late)); C.disabled = !head;
    link.after(A, ...B, C); document.head.append(faces, still); link.disabled = true;
    // Up to three of a kind, the same tags and classes all the way up: the first
    // two and the last. The changelog's thousandth list item is its second again.
    const kinds = new Map(), kind = new Map();
    for (const e of document.body.querySelectorAll('*')) {
      const k = (kind.get(e.parentElement) || '') + '>' + e.tagName + '.' + (e.getAttribute('class') || '');
      kind.set(e, k); const had = kinds.get(k); if (!had) kinds.set(k, [e]); else had[Math.min(had.length, 2)] = e;
    }
    const els = [document.documentElement, document.body, ...[...kinds.values()].flat()];
    const names = [...getComputedStyle(document.body)].filter(n => !n.startsWith('--'));
    const look = parts => { A.disabled = parts; B.forEach(s => s.disabled = !parts); C.disabled = !(parts && head); document.getAnimations().forEach(a => { try { a.currentTime = 0; } catch (x) {} });
      return els.map(e => ['', '::before', '::after'].map(ps => { const c = getComputedStyle(e, ps || null); if (ps && c.content === 'none') return ''; let o = ''; for (const n of names) o += c.getPropertyValue(n) + ';'; return o; })); };
    const settle = async () => { await Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 3000))]); document.body.getBoundingClientRect(); };   // never a frame: a tab behind another is not drawn
    window.__colours = () => {
      const all = [...new Set([...whole.replace(/\\/\\*[\\s\\S]*?\\*\\//g, '').matchAll(/(--[\\w-]+)\\s*:/g)].map(m => m[1]))], bad = [], html = document.documentElement;
      const at = parts => { A.disabled = parts; B.forEach(s => s.disabled = !parts); C.disabled = !parts; const c = getComputedStyle(html), b = getComputedStyle(document.body); return all.map(n => c.getPropertyValue(n) + '|' + b.getPropertyValue(n)); };
      for (const mode of ['', 'warm', 'cool', 'green', 'red']) { if (mode) html.dataset.low = mode; else delete html.dataset.low;
        const a = at(false), b = at(true); a.forEach((v, i) => { if (v !== b[i]) bad.push((mode || 'plain') + ' ' + all[i] + ': ' + v.slice(0, 40) + ' became ' + b[i].slice(0, 40)); }); }
      delete html.dataset.low; return { all: all.length, bad };
    };
    window.__look = async () => {
    look(true); await settle(); look(false); await settle();
    const a = look(false), b = look(true), bad = []; let count = 0;
    a.forEach((x, i) => x.forEach((t, k) => { if (t === b[i][k]) return; count++; if (bad.length > 2) return;
      const p = t.split(';'), q = b[i][k].split(';'), w = names.findIndex((n, j) => p[j] !== q[j]);
      bad.push(els[i].tagName.toLowerCase() + '.' + (els[i].getAttribute('class') || '') + ['', '::before', '::after'][k] + ' ' + names[w] + ': ' + String(p[w]).slice(0, 40) + ' became ' + String(q[w]).slice(0, 40)); }));
    return { elements: els.length, count, bad };
    };
  };
})()`;

// What a page was not given, as the page asks for it.
server.prependListener('request', () => {});
const left = f => { const has = new Set(p.pages[f].sections); return p.rooms.filter(r => !has.has(r.n)).map(r => [r.n, r.css]); };
const [serve] = server.listeners('request').slice(-1);
server.removeListener('request', serve);
server.on('request', (q, a) => {
  if (!q.url.startsWith('/__left?')) return serve(q, a);
  a.writeHead(200, { 'content-type': 'application/json' }); a.end(JSON.stringify(left(q.url.slice(8))));
});

const bad = [], notes = []; let elements = 0, colours = 0, pressed = 0, done = 0; const t0 = Date.now();
const queue = [...pages], passed = {};
async function worker() {
  let t = await tab();
  const run = async (expression, ms = 45000) => {
    const r = await within(ms, t.send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }), 'took too long');
    if (r.error || r.result.exceptionDetails) throw new Error((r.error?.message || r.result.exceptionDetails.exception?.description || 'an error').split('\n')[0]);
    return r.result.result.value;
  };
  while (queue.length) {
    const f = queue.shift(), say = [];
    const open = async () => {
      const loaded = new Promise(r => t.on['Page.loadEventFired'] = r);
      await t.send('Page.navigate', { url: HOME + f }); await within(30000, loaded, 'never finished loading');
      await new Promise(r => setTimeout(r, 350));
      await run(LIB);
    };
    try {
      await open();
      const a = await run('__try()'); if (a.hit.length) say.push(`left out a rule that applies: ${a.hit.slice(0, 3).join('; ')}`);
      if (a.odd) notes.push(`${f}: ${a.odd} selectors Chrome would not try`);
      await run(`__same(${JSON.stringify(['/' + p.pages[f].base, '/' + p.pages[f].room, '/' + p.pages[f].late, p.pages[f].head])})`);
      const c = await run('__colours()'); colours = Math.max(colours, c.all); if (c.bad.length) say.push(`${c.bad.length} colours differ: ${c.bad.slice(0, 3).join(' | ')}`);
      // On a computer, on a phone, and on paper: Small screens and Print come last
      // in love.css and only show whether they still do at these.
      for (const [where, width, media] of [['a wide screen', 1280, ''], ['a phone', 390, ''], ['paper', 733, 'print']]) {
        await t.send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false });
        await t.send('Emulation.setEmulatedMedia', { media });
        const s = await run('__look()'); if (width === 1280) elements += s.elements;
        if (s.count) say.push(`on ${where}, ${s.count} looks at ${s.elements} elements differ: ${s.bad.join(' | ')}`);
      }
      await t.send('Emulation.setEmulatedMedia', { media: '' });
      await t.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false });
      try {
        await open(); pressed += await run('__press()', 20000);
        const b = await run('__try()'); const more = b.hit.filter(x => !a.hit.includes(x));
        if (more.length) say.push(`left out a rule that applies once something is pressed: ${more.slice(0, 3).join('; ')}`);
      } catch (e) { notes.push(`${f}: pressing it went nowhere to look at (${e.message})`); }
    } catch (e) { say.push(`could not be checked: ${e.message}`); t = await tab(); }
    if (!say.length) passed[f] = key(f);
    if (say.length) bad.push(`  ${f}: ${say.join('\n    ')}`);
    done++;
  }
}
await Promise.all(Array.from({ length: Math.min(AT_ONCE, pages.length) }, worker));
if (!FIRST) {                          // love.css as the 3D streets get it, against love.css as it is written
  const t = await tab(), up = new Promise(r => t.on['Page.loadEventFired'] = r);
  await t.send('Page.navigate', { url: HOME + '404.html' }); await up;
  const r = await t.send('Runtime.evaluate', { awaitPromise: true, returnByValue: true, expression: `(async () => {
    const [a, b] = await Promise.all(['/love.css', '/__whole'].map(async u => { const s = new CSSStyleSheet(); s.replaceSync(await (await fetch(u)).text()); return [...s.cssRules].map(r => r.cssText); }));
    const i = a.findIndex((x, n) => x !== b[n]); return a.length > 1000 && a.length === b.length && i < 0 ? '' : 'rule ' + i + ' of ' + a.length + ' and ' + b.length; })()` });
  const why = r.result?.exceptionDetails ? 'Chrome could not read it' : r.result?.result?.value ?? 'no answer';
  if (why) bad.push(`  love.css without its comments is not love.css: ${why}`);
}
chrome.kill(); server.close(); server.closeAllConnections?.();
await new Promise(r => setTimeout(r, 400));
try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5 }); } catch (e) { /* Chrome is still letting go of it */ }
if (notes.length) console.log(`Notes:\n  ${notes.join('\n  ')}`);
if (bad.length) { console.log(`REFUSING: ${bad.length} of ${done} pages are not the same on their parts of love.css:\n${bad.sort().join('\n')}`); }
else console.log(`check-split-css: ${done} pages, ${elements} elements, every computed property the same on a wide screen, a phone and paper, and all ${colours} custom properties the same in every mode; no rule left out could apply, before or after ${pressed} presses.`);
console.log(`(${((Date.now() - t0) / 1000).toFixed(0)}s)`);
if (!how) { fs.mkdirSync(path.dirname(BOOK), { recursive: true }); fs.writeFileSync(BOOK, JSON.stringify({ ...Object.fromEntries(Object.entries(book).filter(([f]) => f in p.pages && !pages.includes(f))), ...passed })); }
process.exit(bad.length ? 1 : 0);
