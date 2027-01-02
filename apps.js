/* =============================================================================
   The CB's apps, and the way between them. Ryan's ask, 2026-12-31: Tasks, the
   Office, the Desk and the forums lost the page around them, as the chat did
   on 2026-10-30, and all five have the same switcher: Chat, Forums, Tasks,
   Office, Desk. One file, so there is one list of them (rack.js's rule).

   loveApps.nav(here)       the switcher. The chat's is in the radio (cb.js).
   loveApps.bar(here)       the switcher and, beside it, the way back to the
                            street, Bodymind break and the Glitter dial, which
                            were in the page's nav line. For the four pages.
   loveApps.help(here)      Help, a link to that app's own section of the CB guide
                            (Ryan's ask, 2027-01-02), which a press opens beside
                            the app instead of leaving it (help.js). Last on the bar; the chat
                            puts it on its bar and under You itself (cb.js).
   loveApps.street()        ← Street, the way back, on every bar; the chat puts it
                            on its own (cb.js; Ryan's ask, 2027-01-02).
   loveApps.about(box)      the page's own line about who can open it and what
                            it keeps, moved to the foot of the app: one copy.
   loveApps.know(me)        what the server said this pass reaches.

   IT OFFERS ONLY WHAT SOMEBODY CAN OPEN, and that is the page keeping quiet,
   never the lock: every app's own function refuses whoever may not read it.
   Until a server has said, it goes by the pass and roles the radio keeps.

   THE DIAL IS THE PAGE'S OWN, not a second one: make-dials.py leaves its box on
   the page, and love.js opens it from the button made here.

   Its look is cb.css's, in the radio's seven colours; apps.css is the page
   behind it. It keeps nothing, sends nothing and moves nothing.
   tools/check-apps.py holds all of this.
   ============================================================================= */
(function () {
  'use strict';

  // [key, its words, its address, its section of the CB guide]
  var APPS = [
    ['chat', 'Chat', '/chat.html', 'chat'],
    ['forum', 'Forums', '/forum.html#/', 'forums'],
    ['tasks', 'Tasks', '/tasks.html#/', 'tasks'],
    ['office', 'Office', '/office.html#/dashboard', 'office'],
    ['desk', 'Desk', '/desk.html#/dashboard', 'desk'],
  ];
  // Who reads tasks and the office: TASK_SEE in netlify/cb/lib.mjs.
  var TEAM = ['director', 'board', 'administrator'];
  var said = null, navs = [];

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function reach() {
    if (said) return said;
    var s = null;
    try { s = JSON.parse(localStorage.getItem('love-cb') || 'null'); } catch (e) { /* a private window */ }
    var base = !!(s && /^cb2\.base\./.test(s.pass || '')), roles = (s && Array.isArray(s.roles) && s.roles) || [];
    var team = base && TEAM.some(function (r) { return roles.indexOf(r) >= 0; });
    return { tasks: team, office: team, desk: base };
  }
  function draw(n) {
    var can = reach();
    n.links.forEach(function (x) {
      x.a.hidden = x.key !== n.here && can[x.key] === false;
    });
  }
  function drawAll() { navs.forEach(draw); }

  function nav(here) {
    var box = el('nav', 'cb-apps');
    box.setAttribute('aria-label', 'The CB’s apps');
    var n = { here: here, links: [] };
    APPS.forEach(function (x) {
      var a = el('a', 'cb-btn cb-apps__link', x[1]);
      a.href = x[2];
      if (x[0] === here) a.setAttribute('aria-current', 'page');
      box.appendChild(a);
      n.links.push({ key: x[0], a: a });
    });
    navs.push(n);
    draw(n);
    return box;
  }

  // The guide beside the app (help.js), asked for on the first press of Help.
  function beside(a) {
    if (window.loveHelp) { window.loveHelp.open(a); return; }
    var s = el('script');
    s.src = '/help.js';
    s.addEventListener('load', function () { window.loveHelp.open(a); });
    s.addEventListener('error', function () { s.remove(); location.href = a.href; });
    document.head.appendChild(s);
  }

  function opens(a) {
    a.addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      beside(a);
    });
    return a;
  }

  // It says it is the guide, because the forums' Help desk is where people answer.
  function help(here) {
    var a = el('a', 'cb-btn cb-apps__link', 'Help');
    APPS.forEach(function (x) { if (x[0] === here) a.href = '/cb-guide.html#' + x[3]; });
    a.title = 'Help: the CB guide';
    return opens(a);
  }

  function street() {
    var a = el('a', 'cb-btn cb-apps__link backlink', '← Street');
    a.href = '/';
    a.title = 'Back to the street';
    return a;
  }

  function bar(here) {
    var box = el('div', 'cb-apps-bar'), more = el('div', 'cb-apps-more');
    box.appendChild(nav(here));
    // Break on a phone, the word the folded radio has for it, so the three keep to one row.
    var rest = el('button', 'cb-btn');
    rest.setAttribute('aria-label', 'Bodymind break');
    rest.appendChild(el('span', 'cb-apps__long', 'Bodymind break'));
    rest.appendChild(el('span', 'cb-apps__short', 'Break'));
    rest.type = 'button';
    rest.setAttribute('aria-haspopup', 'dialog');
    rest.addEventListener('click', function () { if (window.loveTakeBreak) window.loveTakeBreak(rest); });
    var dial = window.loveApps.dial = el('button', 'cb-btn', 'Glitter dial');
    dial.type = 'button';
    dial.setAttribute('aria-expanded', 'false');
    [street(), rest, dial, help(here)].forEach(function (x) { more.appendChild(x); });
    box.appendChild(more);
    return box;
  }

  /* The page behind the app is the app's own case, whichever theme it wears,
     so pulling past the end of it shows no other colour. */
  function ground(root) {
    if (!root || !root.host) return;
    function lay() {
      var c = getComputedStyle(root.host).getPropertyValue('--cb-case');
      if (c) document.documentElement.style.background = document.body.style.background = c;
    }
    new MutationObserver(lay).observe(root.host, { attributes: true, attributeFilter: ['data-scheme'] });
    Array.prototype.forEach.call(root.querySelectorAll('link'), function (l) { l.addEventListener('load', lay); });
    document.addEventListener('love-low', lay);
    lay();
  }

  function about(box) {
    var p = document.querySelector('[data-app-about]');
    if (!p) return;
    p.className = 'cb-apps-about';
    var how = p.querySelector('a[href^="cb-guide.html#"]');
    if (how) opens(how);
    box.appendChild(p);
    ground(box.getRootNode());
  }

  window.loveApps = {
    nav: nav,
    bar: bar,
    help: help,
    street: street,
    about: about,
    dial: null,
    know: function (me) {
      if (!me) return;
      said = { tasks: !!me.tasks, office: !!me.office, desk: !!me.mod };
      drawAll();
    },
  };
  window.addEventListener('storage', function (e) { if (!e.key || e.key === 'love-cb') drawAll(); });
}());
