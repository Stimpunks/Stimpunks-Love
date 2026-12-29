#!/usr/bin/env node
// Serve each room its own part of love.css, and leave love.css alone.
//
// love.css is the one stylesheet anybody edits, and every tool here reads it.
// It is also about 600 KB on the wire, and a page uses one room's section of
// it. So the copy that is SERVED is cut up, at deploy, and nothing in the
// repository changes:
//
//   css/<hash>.css   the base: the faces, the ground rules and every colour,
//                    the dial, the shared furniture (sections 1 to 4)
//   css/<hash>.css   one per room: its own section, then Small screens and
//                    Print, which come last in love.css and have to stay last
//   css/<hash>.css   the CB's colours: its themes' and its profile effects',
//                    which only the radio and the CB's own pages wear (LATE,
//                    below), linked at the foot of the page
//   love.css         the whole file, for the pages that wear many rooms at once
//                    (WHOLE, below), without its comments
//
// Named by what is in them, so a browser keeps one for a year and a change to
// one room is one small file, and so no file name says a room's name: the
// unlisted rooms are unlisted (tools/unlisted.py).
//
// WHICH SECTIONS A PAGE NEEDS is read off the page: a section is needed when one
// of its selectors could match, which is when every class that selector asks for
// is on the page or named by a script of the room's own. Too many sections costs a few
// KB; one too few is a broken room, so an element or an id is taken as there.
// An animation belonging to a section the page does not need comes along by
// itself (the yurt uses five of its subrooms').
//
// IT NEVER LEAVES A DEPLOY HALF DONE. Everything is worked out in memory first.
// A page it is not sure of keeps love.css, and if anything about love.css is not
// as expected it writes nothing, says why, and the site goes out as it was.
//
//   node tools/split-css.mjs --check        work it all out, write nothing;
//                                           fails if any page keeps love.css
//                                           that should not
//   node tools/split-css.mjs --out DIR      write the served copy into DIR
//   node tools/split-css.mjs --deploy       in place, and only on Netlify,
//                                           because it overwrites love.css
// tools/check-split-css.mjs proves the result in Chrome.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

export const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
// The 3D streets lift pieces of every room into their scenes, and the two
// windows hold the radio and a call for whatever room they came from.
export const WHOLE = { 'cel-street.html': 'lifts pieces of every room', 'paper-street.html': 'lifts pieces of every room',
  'call-window.html': 'a window, not a room', 'cb-window.html': 'a window, not a room' };
// EVERY PAGE since 2026-12-28 (Ryan's call, and Helen's yes for her rooms), after
// two mornings of six rooms on trial. The way back, if a room is ever wrong live:
// make this a list of page names, and only those go out in parts, with love.css
// untouched for everybody else; or put one page in WHOLE with its reason.
export const FIRST = null;
// A script on more pages than this is the street's and not a room's.
const OWN = 8;
// THE CB'S COLOURS COME LAST, since 2026-12-28. They were more than a quarter of
// what every page waited for before it could draw anything, and no page's own
// styles name them: the radio does, and a script puts that there. A stylesheet at
// the foot of the page holds up no drawing above it. Chrome holds a deferred
// script until every stylesheet the page asked for is in; Safari's engine does
// not, for these or for any other (measured 2026-12-28 with one held back two
// seconds), so there the radio could be drawn a moment before its colours and take
// them as they land. It is hidden until cb.css is in, which is asked for later and
// is four times the size. A page that IS the CB (the chat, the forums, Tasks, the
// Office and the rest) is drawn in these from the start, and Tasks and the Office
// measure one, so those have them in the head and wait for them as they always did. A colour with one of these names that any
// section or any page's markup does use stays in the base, and so does whatever a
// colour in the base is made of. The low-stimulation modes' versions go with them.
const LATE = /^--(cb|pfx)-/;
const BASE = 4, TAIL = ['Small screens', 'Print'];
const LINK = /<link rel="stylesheet" href="\/?love\.css">/g;
const BANNER = '/* Stimpunks.World. Served without its comments; the stylesheet as it is written, comments and all, is love.css at https://github.com/Stimpunks/Stimpunks-Love */\n';

class Unexpected extends Error {}
const must = (ok, why) => { if (!ok) throw new Unexpected(why); };

// Comments out, by a scanner and not a pattern, so one inside a string stays.
export function strip(s) {
  let o = '', i = 0, q = '';
  while (i < s.length) {
    const c = s[i];
    if (q) { o += c; if (c === '\\') o += s[++i] ?? ''; else if (c === q) q = ''; i++; }
    else if (c === '"' || c === "'") { q = c; o += c; i++; }
    else if (c === '/' && s[i + 1] === '*') { const e = s.indexOf('*/', i + 2); must(e > 0, 'a comment that never ends'); i = e + 2; }
    else { o += c; i++; }
  }
  must(!q, 'a string that never ends');
  return o.replace(/[ \t]+$/gm, '').replace(/\n{2,}/g, '\n').trim() + '\n';
}

// Top-level rules as [prelude, whole text], braces counted outside strings.
function rules(s) {
  const out = []; let i = 0, start = 0, depth = 0, q = '', open = 0;
  for (; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === '\\') i++; else if (c === q) q = ''; continue; }
    if (c === '"' || c === "'") q = c;
    else if (c === '{') { if (!depth++) open = i; }
    else if (c === '}') { must(--depth >= 0, 'a } with no {'); if (!depth) { out.push([s.slice(start, open).trim(), s.slice(start, i + 1).trim()]); start = i + 1; } }
    else if (c === ';' && !depth) { out.push([s.slice(start, i).trim(), s.slice(start, i + 1).trim()]); start = i + 1; }
  }
  must(!depth && !s.slice(start).trim(), 'braces that do not balance');
  return out;
}

// The selectors in a section, inside @media too, each split at its top-level commas.
const parts = (t, on) => { const out = []; let d = 0, q = '', a = 0;
  for (let i = 0; i < t.length; i++) { const c = t[i];
    if (q) { if (c === '\\') i++; else if (c === q) q = ''; } else if (c === '"' || c === "'") q = c;
    else if (c === '(' || c === '[') d++; else if (c === ')' || c === ']') d--;
    else if (c === on && !d) { out.push(t.slice(a, i)); a = i + 1; } }
  out.push(t.slice(a)); return out; };
function selectors(text) {
  const out = new Set();
  for (const [pre, all] of rules(text)) {
    if (/^@(media|supports|container|layer)\b/.test(pre) && all.endsWith('}')) for (const x of selectors(all.slice(all.indexOf('{') + 1, -1))) out.add(x);
    else if (!pre.startsWith('@')) for (const x of parts(pre, ',')) out.add(x.trim());
  }
  return out;
}
// What a selector cannot match without: a list of classes, and for each :is(),
// :where() or :has() a choice of such lists; and the words of an attribute it
// names, which have to be somewhere in the page or its scripts. :not() asks for
// nothing, and an element or an id is taken as there.
function needs(sel) {
  const all = [], any = [], text = []; let i = 0;
  while (i < sel.length) {
    const c = sel[i];
    if (c === '[') {
      const e = sel.indexOf(']', i); must(e > 0, `a [ that never closes in ${sel}`);
      const v = /^\[[\w-]+[~^$*|]?=\s*(["'])(.*)\1\s*i?$/.exec(sel.slice(i, e)); if (v && v[2]) text.push(v[2]);
      i = e + 1; continue;
    }
    const fn = /^:(is|where|has|not|[\w-]+)\(/.exec(sel.slice(i));
    if (fn) {
      let d = 1, k = i + fn[0].length; const a = k;
      while (d && k < sel.length) { if (sel[k] === '(') d++; else if (sel[k] === ')') d--; k++; }
      must(!d, `a ( that never closes in ${sel}`);
      if (['is', 'where', 'has'].includes(fn[1])) any.push(parts(sel.slice(a, k - 1), ',').map(needs));
      i = k; continue;
    }
    const m = /^\.(-?[_a-zA-Z][\w-]*)/.exec(sel.slice(i));
    if (m) { all.push(m[1]); i += m[0].length; } else i++;
  }
  return { all, any, text };
}
const could = (n, has, said) => n.all.every(c => has.has(c)) && n.text.every(t => said.includes(t)) && n.any.every(a => a.some(x => could(x, has, said)));

export function sections(css) {
  const heads = [...css.matchAll(/^\/\* §(\d+) ── ([^\n]*)/gm)].map(m => ({ n: +m[1], at: m.index, title: m[2].replace(/[ ─*/]+$/, '') }));
  must(heads.length > BASE + TAIL.length, 'no numbered sections');
  heads.forEach((h, i) => must(h.n === i + 1, `§${h.n} where §${i + 1} should be`));
  must(!strip(css.slice(0, heads[0].at)).trim(), 'rules before §1');
  heads.forEach((h, i) => { h.css = strip(css.slice(h.at, heads[i + 1]?.at ?? css.length)); h.rules = rules(h.css); });
  TAIL.forEach((t, i) => must(heads.at(i - TAIL.length).title.startsWith(t), `the last sections are not ${TAIL.join(' and ')}`));
  must(rules(strip(css)).length === heads.reduce((a, h) => a + h.rules.length, 0), 'the sections do not add up to the file');
  return heads;
}

const read = (root, f) => fs.readFileSync(path.join(root, f), 'utf8');
const hash = s => crypto.createHash('sha256').update(s).digest('hex').slice(0, 16);
// css/ is one folder down, so a file named beside love.css is named from the top.
const fromTop = s => s.replace(/url\((['"]?)(?!['"]?(?:#|\/|data:|https?:))/g, 'url($1/');

// The CB's colours out of the base: [the base without them, them].
function late(base, others) {
  const names = t => [...t.matchAll(/--[\w-]+/g)].map(m => m[0]);
  const holds = r => /^(:root|html\[data-low\])$/.test(r[0]);
  const lines = all => parts(all.slice(all.indexOf('{') + 1, all.lastIndexOf('}')), ';').map(x => x.trim()).filter(Boolean);
  const said = new Map(), stay = new Set(others.flatMap(names)), rs = base.flatMap(s => s.rules);
  for (const r of rs) if (!holds(r)) names(r[1]).forEach(n => stay.add(n));
    else for (const d of lines(r[1])) { const n = (/^(--[\w-]+)\s*:/.exec(d) || [])[1], made = names(d);
      if (n) { said.set(n, [...(said.get(n) || []), ...made.slice(1)]); if (!LATE.test(n)) stay.add(n); } else made.forEach(x => stay.add(x)); }
  for (const n of stay) for (const x of said.get(n) || []) stay.add(x);   // a Set hands on what is added while it is walked
  const goes = d => { const n = (/^(--[\w-]+)\s*:/.exec(d) || [])[1]; return n && !stay.has(n); };
  const cut = want => rs.map(r => { if (!holds(r)) return want ? '' : r[1]; const l = lines(r[1]).filter(d => goes(d) === want); return l.length ? `${r[0]} {\n${l.map(d => `  ${d};\n`).join('')}}` : ''; }).filter(Boolean).join('\n') + '\n';
  const out = [cut(false), cut(true)], count = t => rules(t).filter(holds).reduce((a, r) => a + lines(r[1]).length, 0);
  must(count(out[0]) + count(out[1]) === rs.filter(holds).reduce((a, r) => a + lines(r[1]).length, 0), 'the colours do not add up to the ones in the base');
  return out;
}

export function plan(root = ROOT) {
  const secs = sections(read(root, 'love.css'));
  const base = secs.slice(0, BASE), tail = secs.slice(-TAIL.length), rooms = secs.slice(BASE, -TAIL.length);
  for (const r of rooms) {
    must(!r.rules.some(([p]) => /^(@font-face|@property|@import|@layer)/.test(p)), `§${r.n} has a rule that belongs in the base`);
    r.asks = [...selectors(r.css)].map(needs);
    must(r.asks.length || !r.rules.length, `§${r.n} has no selector in it`);
  }
  const frames = new Map();
  for (const s of secs) for (const [p, all] of s.rules) { const m = p.match(/^@keyframes\s+([\w-]+)/); if (m) { must(!frames.has(m[1]), `@keyframes ${m[1]} twice`); frames.set(m[1], { s, all }); } }

  const files = new Map(), pages = {}, kept = {}, last = tail.map(s => s.css).join('');
  const add = text => { const f = `css/${hash(text)}.css`; files.set(f, text); return f; };
  const all = fs.readdirSync(root).filter(f => /^[\w-]+\.html$/.test(f)).sort();
  const live = Object.fromEntries(all.map(f => [f, read(root, f).replace(/<!--[\s\S]*?-->/g, '')]));
  const [first, after] = late(base, [...rooms.map(s => s.css), last, ...Object.keys(live).filter(f => !(f in WHOLE)).map(f => live[f])]);
  must(rules(after).length > 0, 'no CB colours to put last');
  const baseFile = add(BANNER + fromTop(first)), lateFile = add(BANNER + after);
  const loads = f => [...new Set([...live[f].matchAll(/<script\b[^>]*\bsrc=["']\/?([\w-]+\.js)/g)].map(m => m[1]))].filter(x => fs.existsSync(path.join(root, x)));
  const by = new Map(); for (const f of all) for (const x of loads(f)) by.set(x, (by.get(x) || 0) + 1);
  const scripts = new Map();
  const script = f => {               // what a script says, and the classes it could put on a page
    if (!scripts.has(f)) { const t = read(root, f); scripts.set(f, { t, names: [...t.matchAll(/[A-Za-z_]\w*(?:-+\w+)+|[A-Za-z]\w*__[\w-]+/g)].map(m => m[0]) }); }
    return scripts.get(f);
  };
  for (const page of all) {
    const html = read(root, page), links = html.match(LINK) || [];
    if (page in WHOLE) { kept[page] = WHOLE[page]; continue; }
    if (links.length !== 1) { kept[page] = `${links.length} links to love.css where one was expected`; continue; }
    if (['head', 'body'].some(t => html.split(`\n</${t}>`).length !== 2)) { kept[page] = 'not one </head> and one </body>, each on a line of its own'; continue; }
    if (/<script\b(?=[^>]*\bsrc=)(?![^>]*\bdefer\b)/.test(live[page])) { kept[page] = 'a script that is not deferred, which could look for a CB colour before it is there'; continue; }
    const names = new Set([...live[page].matchAll(/\bclass=("([^"]*)"|'([^']*)')/g)].flatMap(m => (m[2] ?? m[3]).split(/\s+/)));
    // A script many pages load (love.js, rack.js) names classes of rooms it is not
    // in, so only a room's own scripts count here. check-split-css.mjs is what
    // sees a shared script put another room's class on a page.
    for (const f of loads(page)) if (by.get(f) <= OWN) for (const n of script(f).names) names.add(n);
    const said = live[page] + loads(page).map(f => script(f).t).join('');
    const need = new Set(rooms.filter(r => r.asks.some(n => could(n, names, said))));
    if (!need.size) { kept[page] = 'no section of its own that this could find'; continue; }
    const mine = rooms.filter(r => need.has(r));         // in love.css's order
    let text = mine.map(r => r.css).join('');
    const extra = [];
    for (const [name, k] of frames) if (rooms.includes(k.s) && !need.has(k.s) && new RegExp(`(^|[\\s:,])${name}([\\s;,}]|$)`, 'm').test(text)) extra.push(k.all);
    text = BANNER + fromTop([...extra.map(x => x + '\n'), text, last].join(''));
    const roomFile = add(text);
    const wears = [...html.matchAll(/<link rel="stylesheet" href="\/?([\w-]+\.css)"/g)].some(m => m[1] !== 'love.css' && /--(cb|pfx)-/.test(read(root, m[1])))
      || /<[^>]*\bdata-cb-dock\b/.test(live[page]) || loads(page).some(f => f !== 'notice.js' && by.get(f) <= OWN && script(f).t.includes("'/cb.css"));   // the notice is one line on somebody else's page
    pages[page] = { base: baseFile, room: roomFile, late: lateFile, head: wears, sections: mine.map(r => r.n), frames: extra.length, borrowed: extra,
      html: html.replace(LINK, () => `<link rel="stylesheet" href="/${baseFile}">\n<link rel="stylesheet" href="/${roomFile}">`)
        .replace(wears ? /^<\/head>/m : /^<\/body>/m, tag => `<link rel="stylesheet" href="/${lateFile}">\n${tag}`) };
  }
  must(Object.keys(pages).length > 0, 'not one page could be split');
  return { files, pages, kept, whole: BANNER + strip(read(root, 'love.css')), rooms, tail: last, base: baseFile, late: lateFile };
}

// The pages that go out in parts today.
export const live = p => Object.keys(p.pages).filter(f => !FIRST || FIRST.includes(f));

function write(dir, p) {
  const going = live(p), used = new Set(going.flatMap(f => [p.pages[f].base, p.pages[f].room, p.pages[f].late]));
  fs.mkdirSync(path.join(dir, 'css'), { recursive: true });
  for (const f of used) fs.writeFileSync(path.join(dir, f), p.files.get(f));   // the parts before anything points at them
  if (!FIRST) fs.writeFileSync(path.join(dir, 'love.css'), p.whole);
  for (const f of going) fs.writeFileSync(path.join(dir, f), p.pages[f].html);
}

if (process.argv[1] && path.resolve(process.argv[1]) === path.resolve(new URL(import.meta.url).pathname)) {
  const [mode, arg] = process.argv.slice(2);
  try {
    if (mode === '--deploy') must(process.env.NETLIFY === 'true', '--deploy overwrites love.css, so it only runs on Netlify');
    const p = plan(), n = Object.keys(p.pages).length;
    if (FIRST) for (const f of FIRST) must(f in p.pages, `${f} is on the list in FIRST and cannot be split`);
    const odd = Object.entries(p.kept).filter(([f]) => !(f in WHOLE));
    if (mode === '--out') {
      must(arg && path.resolve(arg) !== ROOT && !ROOT.startsWith(path.resolve(arg) + path.sep), '--out needs a folder that is not this repository');
      fs.mkdirSync(arg, { recursive: true });
      must(!fs.readdirSync(arg).length, `${arg} is not empty`);
      execFileSync('sh', ['-c', 'git ls-files -z --cached --others --exclude-standard | tar --null -T - -cf - | tar -xf - -C "$1"', 'sh', path.resolve(arg)], { cwd: ROOT });
      write(arg, p);
    } else if (mode === '--deploy') write(ROOT, p);
    else must(mode === '--check', 'say --check, --out DIR or --deploy');
    console.log(`split-css: ${live(p).length} pages go out on the base, their own part and the CB's colours${FIRST ? ` (the list in FIRST), and ${n} could` : ''}; ${Object.keys(p.kept).length} always keep love.css.`);
    for (const [f, why] of odd) console.log(`  ${f}: ${why}`);
    if (mode === '--check' && odd.length) process.exit(1);
  } catch (e) {
    if (!(e instanceof Unexpected)) { if (mode !== '--deploy') throw e; }
    console.log(`split-css: NOT SPLIT, nothing written: ${e.message}`);
    // On a deploy the site still goes out, on love.css, exactly as it was.
    process.exit(mode === '--deploy' && process.env.NETLIFY === 'true' ? 0 : 1);
  }
}
