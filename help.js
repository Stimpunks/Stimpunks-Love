/* =============================================================================
   HELP, BESIDE THE APP. Ryan's ask, 2027-01-02: pressing Help left the app, and
   in the chat that lost whatever was written and not sent. Now it opens the CB
   guide in a panel down the right-hand side, with the app still working beside
   it, and over the whole window where there is no room for both.

   THE GUIDE IS THE ONLY COPY OF ITS WORDS. This asks for cb-guide.html, once a
   page, on the first press, and shows one section of it: the heading and what
   is under it until the next. Nothing is written into the page from a string;
   the sections are the guide's own elements, brought over.

   NOT A MODAL BESIDE THE APP, because help says press this and then that, and a
   modal covers the button it is talking about. Over the whole window it is one,
   so the keyboard cannot wander into an app nobody can see.

   A LINK IN IT never takes the app away: one to another part of the guide opens
   in the panel, and any other opens in a new tab. Help itself is still a link to
   the guide (apps.js), so a press with a key held opens it as ever.

   It wears the app's own colours, keeps nothing and moves nothing.
   tools/check-apps.py holds this. help.css is its look, and the room the app
   makes for it is --cb-help-w, in cb.css, apps.css and call.js.
   ============================================================================= */
(function () {
  'use strict';
  if (window.loveHelp) return;

  var GUIDE = '/cb-guide.html', APP_LEAST = 800;
  var host, box, body, pick, backBtn, whole, said, guide = null, asked = false;
  var sheets = 2, wanted = null;
  var from = null, app = null, watch = null, at = '', been = [], modal = false;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function button(words, act) {
    var b = el('button', 'cb-btn', words);
    b.type = 'button';
    b.addEventListener('click', act);
    return b;
  }

  function make() {
    host = el('div', 'cb-help-host');
    var root = host.attachShadow({ mode: 'open' });
    ['/cb.css?v=6ecff6f78e', '/help.css?v=11a1f3928e'].forEach(function (href) {
      var l = el('link');
      l.rel = 'stylesheet';
      l.href = href;
      ['load', 'error'].forEach(function (k) {
        l.addEventListener(k, function () { if (--sheets === 0 && wanted) { var a = wanted; wanted = null; open(a); } });
      });
      root.appendChild(l);
    });
    box = el('dialog', 'hp');
    box.setAttribute('aria-labelledby', 'hp-name');
    var head = el('div', 'hp-head'), row = el('div', 'hp-row'), name = el('h2', 'hp-name', 'Help: the CB guide');
    name.id = 'hp-name';
    row.appendChild(name);
    row.appendChild(button('Close', shut));
    head.appendChild(row);
    var tools = el('div', 'hp-row hp-tools'), lab = el('label', 'sr', 'Part of the guide');
    lab.htmlFor = 'hp-pick';
    pick = el('select', 'cb-say hp-pick');
    pick.id = 'hp-pick';
    pick.addEventListener('change', function () { go(pick.value); });
    backBtn = button('Back', function () { var b = been.pop(); show(b.id); body.scrollTop = b.y; });
    backBtn.hidden = true;
    [lab, pick, backBtn].forEach(function (x) { tools.appendChild(x); });
    head.appendChild(tools);
    body = el('div', 'hp-body');
    body.tabIndex = -1;
    body.setAttribute('role', 'region');
    body.setAttribute('aria-label', 'The guide');
    body.addEventListener('click', follow);
    said = el('p', 'hp-said');
    said.setAttribute('role', 'status');
    var foot = el('p', 'hp-foot');
    whole = el('a', null, 'Open the whole guide');
    whole.target = '_blank';
    whole.rel = 'noopener';
    foot.appendChild(whole);
    foot.appendChild(document.createTextNode(' in a new tab. Links to other pages open in one too.'));
    [head, said, body, foot].forEach(function (x) { box.appendChild(x); });
    // Its keys are its own, and Escape puts it away beside the app as well as over it.
    box.addEventListener('keydown', function (e) {
      e.stopPropagation();
      if (e.key === 'Escape' && !e.defaultPrevented) { e.preventDefault(); shut(); }
    });
    box.addEventListener('cancel', function (e) { e.preventDefault(); shut(); });
    root.appendChild(box);
    document.body.appendChild(host);
    window.addEventListener('resize', function (e) { if (e.isTrusted) room(); });
    // Text size, from Comfort, makes the panel wider.
    new MutationObserver(room).observe(document.documentElement, { attributes: true, attributeFilter: ['style'] });
  }

  /* ── The room it takes ── */

  function width() {
    var size = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--ease-text')) || 1;
    return Math.round(Math.min(400 * size, window.innerWidth * .4));
  }
  var had = 0;
  function give(w) {
    if (w === had) return;
    had = w;
    var d = document.documentElement;
    if (w) d.style.setProperty('--cb-help-w', w + 'px'); else d.style.removeProperty('--cb-help-w');
    if (app) app.toggleAttribute('data-help', !!w);
    window.loveHelp.room = w;
    // The radio, a call and the chat's columns each find their place again on a resize.
    window.dispatchEvent(new Event('resize'));
  }
  function room() {
    if (!box || !box.open) return;
    var w = width(), over = window.innerWidth - w < APP_LEAST || window.innerHeight < 420;
    if (over !== modal) {
      var held = host.shadowRoot.activeElement, y = body.scrollTop;
      box.close();
      up(over);
      if (held) held.focus({ preventScroll: true });
      body.scrollTop = y;
    }
    give(over ? 0 : w);
  }
  function up(over) {
    modal = over;
    box.classList.toggle('hp--over', over);
    if (over) box.showModal(); else box.show();
  }

  /* ── The app's colours ── */

  function dress() {
    ['data-scheme', 'data-low'].forEach(function (k) {
      var v = app && app.getAttribute(k);
      if (v) host.setAttribute(k, v); else host.removeAttribute(k);
    });
  }

  /* ── The guide ── */

  function heads() { return Array.prototype.slice.call(guide.querySelectorAll('main > h2[id]')); }
  // The heading whose section an id is in: its own, or the nearest before it.
  function partOf(id) {
    var t = guide.getElementById(id);
    while (t && t.parentElement && t.parentElement.tagName !== 'MAIN') t = t.parentElement;
    while (t && !(t.tagName === 'H2' && t.id)) t = t.previousElementSibling;
    return t;
  }
  // Its tables have a row's name over its words, which is what fits; the roles keep them tables.
  function table(t) {
    var say = function (sel, role) { Array.prototype.forEach.call(t.querySelectorAll(sel), function (x) { x.setAttribute('role', role); }); };
    t.setAttribute('role', 'table');
    say('thead, tbody', 'rowgroup'); say('tr', 'row'); say('th', 'columnheader'); say('td', 'cell');
  }
  function show(id) {
    var h = partOf(id) || heads()[0], n = h;
    at = id;
    body.textContent = '';
    do { body.appendChild(document.importNode(n, true)); n = n.nextElementSibling; } while (n && n.tagName !== 'H2' && !n.querySelector('h2'));
    Array.prototype.forEach.call(body.querySelectorAll('table'), table);
    Array.prototype.forEach.call(body.querySelectorAll('a[href]'), function (a) {
      if (inGuide(a)) return;
      a.target = '_blank';
      a.rel = 'noopener';
      a.appendChild(el('span', 'sr', ' (opens in a new tab)'));
    });
    body.firstElementChild.tabIndex = -1;
    pick.value = h.id;
    whole.href = GUIDE + '#' + id;
    backBtn.hidden = !been.length;
    var to = host.shadowRoot.getElementById(id);
    body.scrollTop = 0;
    if (to && to !== body.firstElementChild && body.contains(to)) {
      if (!/^(A|BUTTON)$/.test(to.tagName)) to.tabIndex = -1;
      // By hand: scrollIntoView can move the app behind it too.
      body.scrollTop = to.getBoundingClientRect().top - body.getBoundingClientRect().top;
      return to;
    }
    return body.firstElementChild;
  }
  function go(id) {
    been.push({ id: at, y: body.scrollTop });
    var to = show(id);
    if (host.shadowRoot.activeElement !== pick) to.focus({ preventScroll: true });
  }
  // The part a link names, when it is a link to the guide.
  function inGuide(a) {
    var u;
    try { u = new URL(a.getAttribute('href'), location.origin + GUIDE); } catch (e) { return ''; }
    if (u.origin !== location.origin || u.pathname.replace(/\.html$/, '') !== GUIDE.replace(/\.html$/, '')) return '';
    return guide.getElementById(u.hash.slice(1)) ? u.hash.slice(1) : '';
  }
  function follow(e) {
    var a = e.target.closest('a[href]'), id = a && inGuide(a);
    if (!id || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    go(id);
  }
  function load(id) {
    if (asked) return;
    asked = true;
    said.textContent = 'Opening the guide.';
    fetch(GUIDE).then(function (r) { if (!r.ok) throw new Error(); return r.text(); }).then(function (t) {
      guide = new DOMParser().parseFromString(t, 'text/html');
      heads().forEach(function (h) { var o = el('option', null, h.textContent); o.value = h.id; pick.appendChild(o); });
      said.textContent = '';
      var to = show(id);
      if (box.open) to.focus({ preventScroll: true });
    }).catch(function () {
      asked = false;
      guide = null;
      said.textContent = 'The guide would not open. Close this and press Help again, or open the whole guide, under this.';
    });
  }

  /* ── Opening and closing ── */

  function open(link) {
    if (!host) make();
    // Until it has its look it is a box at the foot of the page, and giving it the keyboard scrolls there.
    if (sheets) { wanted = link; return; }
    var id = (link.hash || '').slice(1), same = box.open;
    from = link;
    app = link.getRootNode().host || null;
    if (watch) watch.disconnect();
    if (app) { watch = new MutationObserver(dress); watch.observe(app, { attributes: true, attributeFilter: ['data-scheme', 'data-low'] }); }
    dress();
    whole.href = GUIDE + '#' + id;
    if (!same) {
      var w = width(), over = window.innerWidth - w < APP_LEAST || window.innerHeight < 420;
      up(over);
      give(over ? 0 : w);
    }
    body.focus({ preventScroll: true });
    if (!guide) { load(id); return; }
    // Shut and opened again, it is where it was left.
    if (!same && at) return;
    been = [];
    show(id).focus({ preventScroll: true });
  }
  function shut() {
    if (!box.open) return;
    box.close();
    give(0);
    if (from && from.isConnected) from.focus({ preventScroll: true });
  }

  window.loveHelp = { open: open, shut: shut, room: 0 };
}());
