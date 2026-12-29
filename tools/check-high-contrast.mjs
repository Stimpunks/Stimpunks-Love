#!/usr/bin/env node
// Opens every page in high contrast mode and refuses what the mode took away.
//
// HIGH CONTRAST MODE (forced colours; Windows calls it a contrast theme) swaps every
// word, ground and edge for a few colours the visitor chose. That is what they asked
// for and nothing here minds it. What it also does is take away anything a room said
// with a ground and nothing else, and the page goes on looking finished: on
// 2026-12-29 the row the arrow keys were on in the Teleport list looked like every
// other row, a spoiler was an empty space, and more than half the job markers were
// drawn in very nearly the visitor's own background. No other checker renders the
// mode, so nothing had ever said so.
//
// Each page is drawn three times: as it is, in a dark palette and in a light one. A
// FAULT IS SOMETHING THAT WAS THERE BEFORE THE MODE AND IS NOT THERE IN IT, so a
// drawing that is faint on purpose in its own room is not one. It asks:
//
//   CHOSEN    A control that stays pressed, picked or ticked still looks it.
//   WORDS     Words on a chosen control, or on anything that keeps its own colours
//             (forced-color-adjust: none), are 4.5:1 against what they stand on.
//   EDGE      A button that had an edge or a ground still has one.
//   RING      The focus ring is there and is 3:1 against the visitor's background.
//   DRAWING   A drawing something of which reached 3:1 still has something that does.
//             Read off the pixels, because what shows is what is painted.
//   SAMPLE    A set of colour samples is still a set of colours.
//   SPOILER   A hidden spoiler is still a bar.
//
// THE RADIO IS ASKED TOO, signed on with a pass that is nobody's: every answer of
// /cb/ is made up here in the page and nothing is sent anywhere. Its lists, its
// themes, its dial, its picker and the chat page.
//
// WHAT IT CANNOT SEE: Tasks, the Office and the forums signed on, a call, and a real
// Windows PC. This is Chrome's own version of the mode.
//
// IF THIS REFUSES: CLAUDE.md's HIGH CONTRAST MODE says which rule each fault wants.
// The shared parts are at the foot of love.css §4 and of cb.css; a room's sample or
// pale drawing is said in the room's own section, inside @media (forced-colors:
// active) and nowhere else. Never forced-color-adjust: none on a whole room.
//
//   node tools/check-high-contrast.mjs [--all] [--break HOW] [page.html ... | radio]
// A page whose bytes, scripts, stylesheets, this file and Chrome are what they were
// when it last passed on this Mac is not drawn again (.cache/render/, gitignored);
// --all and check-all.sh --full (RENDER_FRESH) draw every one. --break takes one of
// the fixes out as it is served, and the check should then refuse: chosen, edge,
// spoiler, drawing, sample, ring, words or list.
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
const AT_ONCE = Math.max(2, Math.min(8, os.cpus().length - 4));
const SCALE = 0.5, TALLEST = 32000;

// ── What --break takes out, inside the forced-colors blocks and nowhere else ──
const BREAK = {
  chosen: [/background: Highlight !important; border-color: Highlight !important;/g, ''],
  list: [/, \[role="option"\]/g, ''],
  edge: [/outline: 1px solid ButtonText;/g, ''],
  spoiler: [/\[data-spoiler="hidden"\] \{[^}]*\}/g, ''],
  drawing: [/filter: var\(--fc-edge\);|(?<=svg \{ )forced-color-adjust: none;[^}]*/g, ''],
  sample: [/(\.bmb-swatch|\.kld__swatch|\.fo-ink__chip|\.cb-swatch) \{ forced-color-adjust: none;/g, '$1 {'],
  ring: [/outline-color: CanvasText !important;/g, ''],
  words: [/color: HighlightText !important;/g, ''],
};
if (how && !BREAK[how]) { console.log(`REFUSING: --break takes one of ${Object.keys(BREAK).join(', ')}.`); process.exit(1); }
const broken = css => {
  let out = '', i = 0, j;
  while ((j = css.indexOf('@media (forced-colors: active) {', i)) >= 0) {
    let k = css.indexOf('{', j) + 1, deep = 1;
    for (; deep; k++) deep += css[k] === '{' ? 1 : css[k] === '}' ? -1 : 0;
    out += css.slice(i, j) + css.slice(j, k).replace(...BREAK[how]); i = k;
  }
  return out + css.slice(i);
};

// ── This Mac's record ──
const sha = x => crypto.createHash('sha256').update(x).digest('hex'), seen = {};
const file = f => seen[f] ??= fs.existsSync(path.join(ROOT, f)) ? sha(fs.readFileSync(path.join(ROOT, f))) : 'missing';
const plist = path.resolve(path.dirname(CHROME), '../Info.plist');
if (!fs.existsSync(CHROME)) { console.log('REFUSING: no Chrome, so nothing can be drawn.'); process.exit(1); }
const base = sha(fs.readFileSync(HERE)) + sha(fs.readFileSync(plist));
const key = (page, files) => sha([base, page, ...files.map(f => f + file(f))].join('\n'));
const BOOK = path.join(ROOT, '.cache', 'render', 'check-high-contrast.json');
let book = {}; try { book = JSON.parse(fs.readFileSync(BOOK, 'utf8')); } catch (e) { /* the first time */ }

const RADIO = 'radio';
const every = [RADIO, ...fs.readdirSync(ROOT).filter(f => f.endsWith('.html') && !f.startsWith('.')).sort()];
const asked = args.length ? args : every;
const lost = asked.filter(f => !every.includes(f));
if (lost.length) { console.log(`REFUSING: no page called ${lost.join(', ')}.`); process.exit(1); }
const pages = fresh ? asked : asked.filter(f => !book[f] || book[f].key !== key(f, book[f].files));
if (!pages.length) { console.log(`check-high-contrast: nothing that decides any of ${asked.length - 1} pages or the radio has changed since each passed in the mode.`); process.exit(0); }

// ── A server and a Chrome of its own ──
const TYPE = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', jpg: 'image/jpeg', woff2: 'font/woff2' };
const server = http.createServer((q, a) => {
  const f = decodeURIComponent(new URL(q.url, 'http://x').pathname).slice(1) || 'index.html', p = path.join(ROOT, f);
  if (!p.startsWith(ROOT + path.sep) || f.split('/').some(x => x.startsWith('.')) || !fs.existsSync(p) || !fs.statSync(p).isFile()) { a.writeHead(404); return a.end(); }
  a.writeHead(200, { 'content-type': TYPE[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'max-age=600' });
  a.end(how && f.endsWith('.css') ? broken(fs.readFileSync(p, 'utf8')) : fs.readFileSync(p));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
// The radio signs on at an address of its own, so its pass is in no other page's storage.
const HOME = `http://127.0.0.1:${server.address().port}/`, ELSEWHERE = HOME.replace('127.0.0.1', 'localhost');
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'high-contrast-'));
const port = 14100 + Math.floor(Math.random() * 400);
const chrome = spawn(CHROME, ['--headless=new', '--hide-scrollbars', '--mute-audio', '--disable-background-timer-throttling',
  '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', `--remote-debugging-port=${port}`, `--user-data-dir=${prof}`, 'about:blank'], { stdio: 'ignore' });
const nap = ms => new Promise(r => setTimeout(r, ms));
let up; for (let t = 0; t < 60 && !up; t++) { await nap(250); try { up = await (await fetch(`http://127.0.0.1:${port}/json/version`)).json(); } catch (e) { /* not yet */ } }
if (!up) { console.log('REFUSING: Chrome did not start.'); process.exit(1); }

// ── Everything in this function runs in the page ──
function inPage() {
  const nums = c => (String(c).match(/[\d.]+/g) || [0, 0, 0, 0]).map(Number);
  const alpha = c => { const a = nums(c); return a.length > 3 ? a[3] : 1; };
  const lum = a => { const f = v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(a[0]) + .7152 * f(a[1]) + .0722 * f(a[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const over = (a, b) => { const k = a.length > 3 ? a[3] : 1; return [0, 1, 2].map(i => a[i] * k + b[i] * (1 - k)); };
  const box = e => e.getBoundingClientRect();
  const shows = e => e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && box(e).width > 1 && box(e).height > 1;
  const kind = e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const says = e => (e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 36);
  const parts = ps => ps ? (c => c.content !== 'none' && c.content !== 'normal') : () => true;
  const edged = (e, ps) => { const c = getComputedStyle(e, ps); return parts(ps)(c) && (['Top', 'Right', 'Bottom', 'Left'].some(s => parseFloat(c[`border${s}Width`]) > 0 && !/none|hidden/.test(c[`border${s}Style`])) || (c.outlineStyle !== 'none' && parseFloat(c.outlineWidth) > 0)); };
  const LOOKS = ['color', 'backgroundColor', 'backgroundImage', 'borderTopWidth', 'borderTopStyle', 'borderTopColor', 'borderRightWidth', 'borderRightColor', 'borderBottomWidth', 'borderBottomStyle', 'borderBottomColor', 'borderLeftWidth', 'borderLeftColor',
    'outlineStyle', 'outlineWidth', 'outlineColor', 'boxShadow', 'textDecorationLine', 'fontWeight', 'fontStyle', 'opacity', 'fill', 'stroke', 'strokeWidth', 'display', 'visibility', 'transform', 'width', 'height', 'padding'];
  // A ground is compared as it is seen, on the visitor's own: the mode leaves a
  // see-through ground see-through and makes any other the background colour, and
  // read as written those two differ while looking exactly alike.
  let canvas = [255, 255, 255];
  const as = (c, n) => n === 'backgroundColor' ? over(nums(c[n]), canvas).map(Math.round).join() : c[n];
  const look = e => { let s = ''; (function go(x) { for (const ps of [null, '::before', '::after']) { const c = getComputedStyle(x, ps); if (parts(ps)(c)) s += LOOKS.map(n => as(c, n)).join('|') + (ps ? c.content : '') + '\n'; } for (const k of x.children) go(k); })(e); return s; };

  window.__still = () => {
    const css = '*, *::before, *::after { transition: none !important; animation: none !important; caret-color: transparent !important; content-visibility: visible !important; }';
    (function walk(r) { const s = document.createElement('style'); s.textContent = css; (r === document ? document.head : r).append(s); r.querySelectorAll('*').forEach(e => e.shadowRoot && walk(e.shadowRoot)); })(document);
    document.querySelectorAll('.doors > li').forEach(l => l.setAttribute('data-near', ''));
  };
  window.__drawings = () => {
    const out = []; (function walk(r) { for (const e of r.querySelectorAll('*')) { if (e.shadowRoot) walk(e.shadowRoot);
      if (e.tagName !== 'svg' || e.ownerSVGElement || !shows(e)) continue; const b = box(e); if (b.width < 14 || b.height < 14) continue;
      const c = e.closest('button, a, summary') || e.parentElement || e; out.push({ x: b.x + scrollX, y: b.y + scrollY, w: b.width, h: b.height, in: kind(c) + (typeof e.className.baseVal === 'string' && e.className.baseVal ? ' svg.' + e.className.baseVal.split(/\s+/)[0] : ' svg'), says: says(c) }); } })(document);
    return out;
  };
  window.__ask = () => {
    const all = [], roots = [document];
    for (let i = 0; i < roots.length; i++) for (const e of roots[i].querySelectorAll('*')) { all.push(e); if (e.shadowRoot) roots.push(e.shadowRoot); }
    const forced = matchMedia('(forced-colors: active)').matches, d = document.createElement('i');
    d.style.cssText = 'background: Canvas; position: absolute'; document.body.append(d); canvas = nums(getComputedStyle(d).backgroundColor); d.remove();
    const out = { forced, chosen: {}, words: [], bare: {}, ring: {}, samples: {}, spoiler: null };
    const ctl = all.filter(e => e.matches('a[href], button, summary, input:not([type=hidden]), select, textarea, [role=button], [role=tab], [role=option], [role=radio], [role=checkbox], [role=switch]') && shows(e));

    // WORDS
    if (forced) for (const e of all) {
      if (e instanceof SVGElement || ![...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) || !shows(e)) continue;
      const c = getComputedStyle(e); if (c.forcedColorAdjust !== 'none' && !e.closest('[aria-pressed=true], [aria-selected=true], [aria-checked=true], [aria-current]')) continue;
      const under = []; let x = e, solid = canvas;
      for (; x; x = x.parentElement || x.getRootNode().host) { const b = nums(getComputedStyle(x).backgroundColor), k = b.length > 3 ? b[3] : 1; if (k >= .999) { solid = b; break; } if (k) under.push(b); }
      const g = under.reverse().reduce((s, b) => over(b, s), solid), r = ratio(over(nums(c.color), g), g);
      if (r < 4.495) out.words.push(`${kind(e)} “${says(e)}” ${r.toFixed(2)}`);
    }
    // EDGE
    for (const e of ctl) {
      if (!e.matches('button, [role=button], [role=tab], [role=switch], summary')) continue;
      const own = nums(getComputedStyle(e).backgroundColor), line = x => /underline/.test(getComputedStyle(x).textDecorationLine), kids = [...e.querySelectorAll('*')].filter(shows);
      if (!(edged(e) || edged(e, '::before') || edged(e, '::after') || (alpha(getComputedStyle(e).backgroundColor) > 0 && ratio(over(own, canvas), canvas) > 1.2) || line(e) || kids.some(x => line(x) || edged(x)))) out.bare[kind(e)] ??= says(e);
    }
    // CHOSEN: say it is, say it is not, and see whether anything drawn moved.
    const n = {}, flip = (e, a, on, off) => {
      const k = `${kind(e)} [${a}]`; n[k] = (n[k] || 0) + 1; if (n[k] > 2) return;
      const was = e.getAttribute(a), b = e.parentElement || e; e.setAttribute(a, on); const x = look(b); e.setAttribute(a, off); const y = look(b);
      if (was === null) e.removeAttribute(a); else e.setAttribute(a, was);
      out.chosen[k] = { shows: x !== y, says: says(e) };
    };
    for (const e of ctl) { for (const a of ['aria-pressed', 'aria-selected', 'aria-checked']) if (e.hasAttribute(a)) flip(e, a, 'true', 'false'); if (e.hasAttribute('aria-current')) flip(e, 'aria-current', 'page', 'false'); }
    for (const e of all) {
      if (!e.matches('input[type=radio], input[type=checkbox]')) continue;
      const l = e.closest('label') || (e.id && e.getRootNode().querySelector(`label[for="${CSS.escape(e.id)}"]`)) || e.parentElement; if (!l || !l.checkVisibility()) continue;
      const k = `${kind(e)} in ${kind(l)} [checked]`; n[k] = (n[k] || 0) + 1; if (n[k] > 2) continue;
      const was = e.checked, mate = e.type === 'radio' && e.name ? [...e.getRootNode().querySelectorAll(`input[name="${CSS.escape(e.name)}"]`)].find(x => x.checked) : null;
      const own = shows(e) && getComputedStyle(e).appearance !== 'none' && box(e).width > 8, b = l.parentElement;
      e.checked = true; const x = look(b); e.checked = false; const y = look(b); e.checked = was; if (mate) mate.checked = true;
      out.chosen[k] = { shows: own || x !== y, says: says(l) };
    }
    // SAMPLE: several of a kind, small and all but wordless, told apart by ground.
    const kinds = {};
    for (const e of all) { if (e instanceof SVGElement || !e.className || !shows(e) || box(e).width > 90 || box(e).height > 60 || e.children.length > 1 || e.textContent.trim().length > 2 || !e.closest('label, button')) continue; const c = getComputedStyle(e); if (alpha(c.backgroundColor)) (kinds[kind(e)] ??= new Set()).add(c.backgroundColor + (e.textContent.trim() ? c.color : '')); }
    for (const k in kinds) out.samples[k] = kinds[k].size;
    // SPOILER
    for (const r of roots) { const e = r.querySelector('[data-spoiler="hidden"]'); if (e) { const v = ratio(over(nums(getComputedStyle(e).backgroundColor), canvas), canvas); out.spoiler = Math.min(out.spoiler ?? 99, v); } }
    // RING, last, because it moves the keyboard.
    const was = document.activeElement;
    for (const e of ctl) { if (e.matches('[role=option]')) continue; const k = kind(e) + (e.matches('[aria-pressed=true], [aria-selected=true], [aria-checked=true], [aria-current]') ? ' (chosen)' : ''); if (out.ring[k]) continue; e.focus({ preventScroll: true, focusVisible: true }); if (e.getRootNode().activeElement !== e) continue;
      const c = getComputedStyle(e); out.ring[k] = { r: c.outlineStyle === 'none' || !parseFloat(c.outlineWidth) ? 0 : ratio(over(nums(c.outlineColor), canvas), canvas), says: says(e) }; }
    was?.focus?.({ preventScroll: true });
    return out;
  };
  window.__files = () => [...new Set(performance.getEntriesByType('resource').map(r => new URL(r.name)).filter(u => u.origin === location.origin && !u.pathname.startsWith('/cb/')).map(u => decodeURIComponent(u.pathname.slice(1))))].filter(f => /\.(js|css|json|woff2|svg)$/.test(f)).sort();
}

// The radio's made-up answers. Nobody here is anybody, and nothing leaves the page.
function signedOn() {
  const now = Date.now(), t = n => now - n * 6e4;
  try { localStorage.setItem('love-cb', JSON.stringify({ handle: 'Tester', pass: `cb2.acct.VGVzdGVy.1.${Math.floor(now / 1000) + 2e6}.x`, base: false, roles: [], claimed: true, folded: false, aloud: false, size: 'large', band: 'world', seen: true })); } catch (e) { /* no storage */ }
  const messages = [{ id: 'a1', handle: 'Robin', text: 'Hello @Tester, meet me in #the-den', t: t(15), claimed: true, at: ['Tester'], reactions: [{ emoji: '❤️', name: 'heart', who: ['Robin', 'Tester'] }] }, { id: 'a2', handle: 'Tester', text: 'On my way. ||A spoiler|| and a [link](https://example.com/x)', t: t(10), claimed: true }];
  const say = { '/cb/channel': { messages, now, calls: true, v: '1', rule: { keep: 100, days: 14 }, beacons: [], roles: [], going: [], mention: ['moderator'] }, '/cb/unread': { channels: {}, world: now, dms: [], hush: { ignored: [], blocked: [] } }, '/cb/online': { people: [], calls: [], callHeard: true }, '/cb/here': { here: [], call: [] }, '/cb/rooms': { rooms: [] }, '/cb/events': { events: [] } };
  const real = window.fetch;
  window.fetch = function (u) { const p = new URL(typeof u === 'string' ? u : u.url, location.href).pathname; return p.startsWith('/cb/') ? Promise.resolve(new Response(JSON.stringify(say[p] || {}), { status: 200, headers: { 'content-type': 'application/json' } })) : real.apply(this, arguments); };
}
const SR = `[...document.querySelectorAll('*')].find(e => e.shadowRoot && e.shadowRoot.querySelector('.cb-radio'))?.shadowRoot`;
const press = re => `[...s.querySelectorAll('button')].find(b => ${re}.test(b.textContent)).click()`;
// where, what to do there, and what has to be on the radio afterwards or the look was at nothing
const RADIO_LOOKS = [
  ['zine-table.html', '0', '[data-spoiler="hidden"]'],
  ['zine-table.html', `s.querySelector('.cb-tp').click()`, '[role=option][aria-selected=true]'],
  ['zine-table.html', `(() => { const t = s.querySelector('textarea'); t.focus(); t.value = '#the'; t.selectionStart = t.selectionEnd = 4; t.dispatchEvent(new InputEvent('input', { bubbles: true })); })()`, '[role=option][aria-selected=true]'],
  ['zine-table.html', press('/Glitter dial/'), '.cb-dial [aria-pressed=true]'],
  ['zine-table.html', press('/^Themes/'), '.cb-scheme-choice[aria-pressed=true] .cb-swatch'],
  ['zine-table.html', `[...s.querySelectorAll('.cb-fico')].pop().click()`, '.cb-picker__tab[aria-selected=true]'],
  ['chat.html', '0', '.cb-chan[aria-current]'],
];

// ── Pictures: a PNG read without a library, eight bits a channel ──
function png(buf) {
  let w, h, ch; const bits = [];
  for (let i = 8; i < buf.length;) { const n = buf.readUInt32BE(i), t = buf.toString('latin1', i + 4, i + 8), d = buf.subarray(i + 8, i + 8 + n); if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); ch = d[9] === 6 ? 4 : 3; } if (t === 'IDAT') bits.push(d); i += 12 + n; }
  const raw = zlib.inflateSync(Buffer.concat(bits)), row = w * ch, px = Buffer.alloc(row * h);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (row + 1)], s = y * (row + 1) + 1, o = y * row;
    for (let x = 0; x < row; x++) {
      const a = x >= ch ? px[o + x - ch] : 0, b = y ? px[o + x - row] : 0, c = x >= ch && y ? px[o + x - row - ch] : 0, p = a + b - c, pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
      px[o + x] = raw[s + x] + (f === 1 ? a : f === 2 ? b : f === 3 ? (a + b) >> 1 : f === 4 ? (pa <= pb && pa <= pc ? a : pb <= pc ? b : c) : 0);
    }
  }
  return { w, h, ch, px };
}
const chan = Array.from({ length: 256 }, (_, v) => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; });
// The best contrast at least a hundredth of a drawing reaches, against `ground` or,
// in the room as it is, against whatever most of the drawing is.
function best(im, s, ground) {
  const x0 = Math.max(0, Math.floor(s.x * SCALE)), y0 = Math.max(0, Math.floor(s.y * SCALE)), x1 = Math.min(im.w, Math.floor((s.x + s.w) * SCALE)), y1 = Math.min(im.h, Math.floor((s.y + s.h) * SCALE));
  if (x1 - x0 < 4 || y1 - y0 < 4) return null;
  const l = [], many = new Map();
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const i = (y * im.w + x) * im.ch, v = .2126 * chan[im.px[i]] + .7152 * chan[im.px[i + 1]] + .0722 * chan[im.px[i + 2]]; l.push(v); const k = Math.round(v * 200); many.set(k, (many.get(k) || 0) + 1); }
  const g = ground ?? [...many].sort((a, b) => b[1] - a[1])[0][0] / 200;
  return l.map(v => (Math.max(v, g) + .05) / (Math.min(v, g) + .05)).sort((a, b) => b - a)[Math.ceil(l.length * .01) - 1];
}

// ── A page, three ways ──
async function tab() {
  const t = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let id = 0, loaded; const wait = {};
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { wait[m.id]?.(m); delete wait[m.id]; } else if (m.method === 'Page.loadEventFired') loaded?.(); };
  const send = (method, params = {}) => new Promise((yes, no) => { const i = ++id, k = setTimeout(() => no(new Error(`${method} took too long`)), 60000); wait[i] = m => { clearTimeout(k); m.error ? no(new Error(m.error.message)) : yes(m.result); }; ws.send(JSON.stringify({ id: i, method, params })); });
  const run = async expression => { const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception?.description || 'an error').split('\n')[0]); return r.result.value; };
  await send('Page.enable'); await send('Emulation.setFocusEmulationEnabled', { enabled: true });
  const size = (height, deviceScaleFactor) => send('Emulation.setDeviceMetricsOverride', { width: 1280, height, deviceScaleFactor, mobile: false });
  const open = async (f, way, home = HOME) => {
    await size(900, 1);
    await send('Emulation.setEmulatedMedia', { features: [{ name: 'forced-colors', value: way === 'plain' ? 'none' : 'active' }, { name: 'prefers-color-scheme', value: way === 'light' ? 'light' : 'dark' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
    const up = new Promise(r => loaded = r); await send('Page.navigate', { url: home + f });
    if (await Promise.race([up.then(() => 1), nap(30000)]) !== 1) throw new Error('never finished loading');
    await run(`(${inPage})(); __still(); Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 3000))]).then(() => 1)`); await nap(500);
  };
  const shot = async () => {
    const tall = await run('document.documentElement.scrollHeight'); await size(Math.min(TALLEST, tall), SCALE); await nap(300);
    const drawings = await run('__drawings()'), r = await send('Page.captureScreenshot', { format: 'png' }); await size(900, 1);
    return { drawings, im: png(Buffer.from(r.data, 'base64')) };
  };
  return { send, run, open, shot, close: async () => { ws.close(); await fetch(`http://127.0.0.1:${port}/json/close/${t.id}`); } };
}
const WAYS = ['dark', 'light'];
let counted = { controls: 0, drawings: 0, skipped: 0 };
function judge(way, a, b, say) {
  if (!b.forced) throw new Error('the mode did not come on');
  for (const [k, v] of Object.entries(b.chosen)) { if (!v.shows && a.chosen[k]?.shows) say.push(`CHOSEN   ${k} “${v.says}” looks the same chosen or not`); counted.controls++; }
  for (const w of new Set(b.words)) say.push(`WORDS    ${w} against what it stands on`);
  for (const k in b.bare) if (!(k in a.bare)) say.push(`EDGE     ${k} “${b.bare[k]}” has no edge left`);
  for (const [k, v] of Object.entries(b.ring)) if (v.r < 3 && a.ring[k]?.r) say.push(`RING     ${k} “${v.says}” ${v.r ? `is ${v.r.toFixed(2)} against the ${way} background` : 'has no ring'}`);
  for (const k in b.samples) if (a.samples[k] >= 3 && b.samples[k] * 2 < a.samples[k]) say.push(`SAMPLE   ${k}: ${a.samples[k]} colours have become ${b.samples[k]}`);
  for (const k in a.samples) if (a.samples[k] >= 3 && !(k in b.samples)) say.push(`SAMPLE   ${k}: its colours have gone`);
  if (b.spoiler !== null && b.spoiler < 3) say.push('SPOILER  a hidden spoiler is an empty space');
}
async function page(f, t) {
  const say = [];
  await t.open(f, 'plain'); const A = await t.shot(), a = await t.run('__ask()'), files = await t.run('__files()');
  for (const way of WAYS) {
    await t.open(f, way); const B = await t.shot(); judge(way, a, await t.run('__ask()'), say);
    if (A.drawings.length !== B.drawings.length) { say.push(`DRAWING  ${A.drawings.length} drawings as it is and ${B.drawings.length} in the ${way} palette, so they could not be compared`); continue; }
    B.drawings.forEach((s, i) => { const was = best(A.im, A.drawings[i]), is = best(B.im, s, way === 'dark' ? 0 : 1); if (was === null || is === null) { counted.skipped++; return; } counted.drawings++;
      if (was >= 3 && is < 2.95) say.push(`DRAWING  ${s.in}${s.says ? ` “${s.says}”` : ''} reaches ${is.toFixed(2)} in the ${way} palette and ${was.toFixed(1)} in its room`); });
  }
  return { say, files };
}
async function radio(t) {
  await t.send('Page.addScriptToEvaluateOnNewDocument', { source: `(${signedOn})()` });
  const say = [], files = new Set(['zine-table.html', 'chat.html']);
  const lookAt = async ([f, act, need], way) => {
    await t.open(f, way, ELSEWHERE);
    for (let i = 0; i < 40 && !await t.run(`!!${SR}?.querySelector('.cb-msg')`); i++) await nap(250);
    await t.run(`(() => { const s = ${SR}; ${act}; return 1; })()`); await nap(700); await t.run('__still()');
    if (!await t.run(`!!${SR}.querySelector(${JSON.stringify(need)})`)) throw new Error(`the radio has no ${need} on ${f} any more; the look this takes at it wants bringing up to date`);
    return t.run('__ask()');
  };
  for (const l of RADIO_LOOKS) { const a = await lookAt(l, 'plain'); for (const x of await t.run('__files()')) files.add(x); for (const way of WAYS) judge(way, a, await lookAt(l, way), say); }
  return { say, files: [...files].sort() };
}

const bad = [], passed = {}, queue = [...pages].sort((x, y) => (y === RADIO) - (x === RADIO)), t0 = Date.now(); let done = 0;
async function worker() {
  while (queue.length) {
    const f = queue.shift(); let r;
    // A page that refuses is looked at once more before anybody is told: on a busy Mac a picture can be taken before the page is painted.
    for (let go = 0; go < 2 && (!r || r.say.length); go++) { let t; try { t = await tab(); r = f === RADIO ? await radio(t) : await page(f, t); } catch (e) { r = { say: [`could not be looked at: ${e.message}`], files: [] }; } await t?.close().catch(() => {}); }
    if (r.say.length) { const u = [...new Set(r.say)]; bad.push(`  ${f}\n    ${u.slice(0, 12).join('\n    ')}${u.length > 12 ? `\n    … and ${u.length - 12} more` : ''}`); }
    else passed[f] = { key: key(f, f === RADIO ? r.files : [f, ...r.files]), files: f === RADIO ? r.files : [f, ...r.files] };
    done++;
  }
}
await Promise.all(Array.from({ length: Math.min(AT_ONCE, pages.length) }, worker));
chrome.kill(); server.close(); server.closeAllConnections?.(); await nap(400);
try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5 }); } catch (e) { /* Chrome is still letting go of it */ }
if (!how) { fs.mkdirSync(path.dirname(BOOK), { recursive: true }); fs.writeFileSync(BOOK, JSON.stringify({ ...Object.fromEntries(Object.entries(book).filter(([f]) => every.includes(f) && !pages.includes(f))), ...passed })); }
const took = `(${((Date.now() - t0) / 1000).toFixed(0)}s, ${asked.length - pages.length} unchanged since they last passed on this Mac)`;
if (bad.length) { console.log(`REFUSING: ${bad.length} of ${done} looked at lose something in high contrast mode:\n${bad.sort().join('\n')}\n\nSay it again in the visitor's colours, inside @media (forced-colors: active): see HIGH CONTRAST MODE in CLAUDE.md.\n${took}`); process.exit(1); }
console.log(`check-high-contrast: ${done} looked at in a dark palette and a light one, ${counted.controls} kinds of control and ${counted.drawings} drawings, and nothing lost.${counted.skipped ? ` ${counted.skipped} drawings were too small or too far down to read.` : ''} ${took}`);
process.exit(0);
