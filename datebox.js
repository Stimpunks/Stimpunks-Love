/* datebox.js: the CB's one calendar, for every box that takes a day (Ryan's ask,
   2027-01-02). Safari draws its own at 139 by 148 points whatever the page does, and
   Firefox's is fixed too, so with Text size up the dates were the one thing nobody
   could read; and Safari writes today, pale, in an EMPTY box, which reads as chosen.

   window.loveDate(input) takes an <input type="date"> that is already in its form and
   turns it into a box you can type a day in, with a button that opens the calendar.
   WHAT USES THE BOX DOES NOT CHANGE: input.value is still 2027-01-02 or nothing, read
   and set, and a day chosen sends input and change as the browser's own did.

   AN EMPTY BOX SAYS "No day". A DAY IS WRITTEN WITH ITS MONTH IN LETTERS, so nobody
   has to know whose 01/02 it is; numbers typed are read in the reader's own order.
   WORDS THAT ARE NO DAY ARE NEVER DROPPED: the box says so, and its form does not
   send until they are put right, because these forms switch the browser's check off.

   The calendar is a dialog (the ARIA date picker pattern): arrows move by day and
   week, Home and End to the week's ends, Page Up and Page Down by month, with Shift
   by year, Enter chooses, Escape puts it away. Nothing in it moves. It sets no
   colour, keeps nothing and asks no server; cb.css dresses it, and its sizes are
   multiplied by Text size like everything else's.

   window.loveTime(input) is the same for an <input type="time"> (Ryan's ask, the same
   day): a box to type 7:30 pm, 19:30 or noon in, and a button that opens the hours, the
   minutes and, where the reader's clock has them, AM and PM, as radio buttons, so arrows
   move in each and Tab goes between them. Its value is still 19:30 or nothing. ONLY Use
   CHANGES THE BOX, whose button says the time it would put there. */
(function () {
  'use strict';

  var n = 0, DAY = 864e5, LOW = 1900, HIGH = 2199;
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  // A day is noon UTC of it, so no clock change can move it.
  function at(y, m, d) { var x = new Date(Date.UTC(y, m, d, 12)); return x; }
  function two(v) { return (v < 10 ? '0' : '') + v; }
  function iso(d) { return d.getUTCFullYear() + '-' + two(d.getUTCMonth() + 1) + '-' + two(d.getUTCDate()); }
  function real(y, m, d) {
    if (y < LOW || y > HIGH || m < 0 || m > 11 || d < 1) return null;
    var x = at(y, m, d);
    return x.getUTCMonth() === m ? x : null;
  }
  function fromIso(s) { var m = /^(\d{4})-(\d{1,2})-(\d{1,2})$/.exec(String(s || '').trim()); return m ? real(+m[1], +m[2] - 1, +m[3]) : null; }
  function today() { var d = new Date(); return at(d.getFullYear(), d.getMonth(), d.getDate()); }
  function plus(d, days) { return new Date(d.getTime() + days * DAY); }
  function months(d, by) {
    var y = d.getUTCFullYear(), m = d.getUTCMonth() + by, last = at(y, m + 1, 0).getUTCDate();
    return at(y, m, Math.min(d.getUTCDate(), last));
  }
  function inside(d) { var y = d.getUTCFullYear(); return y >= LOW && y <= HIGH; }
  function fmt(o, lang) { o.timeZone = 'UTC'; o.calendar = 'gregory'; o.numberingSystem = 'latn'; return new Intl.DateTimeFormat(lang, o); }
  var shown = fmt({ day: 'numeric', month: 'short', year: 'numeric' }), whole = fmt({ weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }),
    heading = fmt({ month: 'long', year: 'numeric' }), wkLong = fmt({ weekday: 'long' }), wkShort = fmt({ weekday: 'short' });
  // The reader's own order for 1/2/2027, and their first day of the week.
  var order = fmt({ day: 'numeric', month: 'numeric', year: 'numeric' }).formatToParts(today()).map(function (p) { return { day: 'd', month: 'm', year: 'y' }[p.type] || ''; }).join('');
  var first = (function () {
    try { var l = new Intl.Locale(navigator.language), w = l.getWeekInfo ? l.getWeekInfo() : l.weekInfo; if (w && w.firstDay) return w.firstDay % 7; } catch (e) { /* an older browser */ }
    return order.charAt(0) === 'm' ? 0 : 1;
  })();
  var names = [];
  function plain(s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f.]/g, ''); }
  [undefined, 'en'].forEach(function (lang) {
    ['long', 'short'].forEach(function (how) { var f = fmt({ month: how, day: 'numeric' }, lang);
      for (var i = 0; i < 12; i++) f.formatToParts(at(2027, i, 1)).forEach(function (p) { if (p.type === 'month' && /[^\d\s]/.test(p.value)) names.push([plain(p.value), i]); }); });
  });

  /* What somebody typed, as a day: 2027-01-02, 2 Jan, January 2 2027, 1/2/27 in
     their own order, today, tomorrow or yesterday. Null for anything else. */
  function read(raw) {
    var s = plain(String(raw || '').trim()).replace(/[\u200e\u200f\u061c]/g, '').replace(/[\u5e74\u6708\ub144\uc6d4]/g, '/').replace(/[\u65e5\uc77c]/g, '');
    if (!s) return null;
    var near = { today: 0, tomorrow: 1, yesterday: -1 }[s];
    if (near !== undefined) return plus(today(), near);
    var d = fromIso(s);
    if (d) return d;
    var nums = (s.match(/\d+/g) || []), word = (s.replace(/\d+(st|nd|rd|th)\b/g, ' ').match(/[^\d\s,\/\-]+/g) || []);
    var year = function (v) { return v == null ? today().getUTCFullYear() : v.length === 4 ? +v : v.length === 2 ? 2000 + +v : NaN; };
    var month = null;
    word.forEach(function (w) { if (month === null) names.forEach(function (x) { if (month === null && (x[0] === w || (w.length >= 3 && x[0].indexOf(w) === 0))) month = x[1]; }); });
    if (month !== null) {
      if (nums.length < 1 || nums.length > 2) return null;
      if (nums[0].length === 4) nums.reverse();
      return nums[0].length > 2 ? null : real(year(nums[1]), month, +nums[0]);
    }
    if (word.length || nums.length < 2 || nums.length > 3) return null;
    var o = nums[0].length === 4 ? 'ymd' : nums.length === 2 ? order.replace('y', '') : order, got = {};
    if (o.length !== nums.length) return null;
    nums.forEach(function (v, i) { got[o.charAt(i)] = v; });
    return real(year(got.y), +got.m - 1, +got.d);
  }

  function icon(d) {
    var NS = 'http://www.w3.org/2000/svg', s = document.createElementNS(NS, 'svg'), p = document.createElementNS(NS, 'path');
    s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true'); s.setAttribute('class', 'cb-date__art');
    p.setAttribute('d', d);
    p.setAttribute('fill', 'none'); p.setAttribute('stroke', 'currentColor'); p.setAttribute('stroke-width', '2'); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round');
    s.appendChild(p);
    return s;
  }

  /* What the two boxes share. k says how its own is read: read(words) and from(value)
     give a thing or null, value(thing) what the page is told, words(thing) what the box
     shows; none, why, open, art and choose are its words and picture; panel(box, use,
     close) fills the dialog and gives back a function called each time it opens. */
  function dress(input, k) {
    if (!input || input.loveDated || !input.parentNode) return input;
    var was = input.value, raw = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value'), id = 'cb-date-' + (++n);
    input.loveDated = true;
    input.type = 'text';
    input.autocomplete = 'off'; input.spellcheck = false; input.placeholder = k.none; input.maxLength = 40;
    function typed() { return raw.get.call(input); }
    // What was written here last and what it stood for: a language whose own words read() does not know is never misread.
    var wrote = { words: '', thing: null };
    function write(d) { raw.set.call(input, d ? k.words(d) : ''); wrote = { words: typed(), thing: d || null }; }
    function understood() { return wrote.thing && typed() === wrote.words ? wrote.thing : k.read(typed()); }
    Object.defineProperty(input, 'value', {
      configurable: true,
      get: function () { var d = understood(); return d ? k.value(d) : ''; },
      set: function (v) { write(k.from(v)); tell(''); }
    });
    var wrap = el('span', 'cb-date');
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(input);
    var open = el('button', 'cb-btn cb-date__open'); open.type = 'button';
    open.setAttribute('aria-haspopup', 'dialog');
    open.setAttribute('aria-label', k.open + (named() ? ': ' + named() : ''));
    open.appendChild(icon(k.art));
    wrap.appendChild(open);
    var said = el('span', 'cb-date__said'); said.id = id + '-said'; said.setAttribute('role', 'alert');
    wrap.appendChild(said);
    // Found by its for, because a form is often dressed before it is on the page.
    function named() { var l = input.id && input.getRootNode().querySelector('label[for="' + CSS.escape(input.id) + '"]'); return l ? l.textContent.trim() : ''; }
    function unread() { return !!typed().trim() && !understood(); }
    function tell(words) {
      if (!said) return;
      said.textContent = words;
      if (words) { input.setAttribute('aria-invalid', 'true'); input.setAttribute('aria-errormessage', said.id); } else { input.removeAttribute('aria-invalid'); input.removeAttribute('aria-errormessage'); }
    }
    // Written out as it was understood, before anybody using the box hears of it; nobody hears of words that are no day.
    input.addEventListener('change', function (e) { if (unread()) { e.stopImmediatePropagation(); tell(k.why()); } else { write(understood()); tell(''); } }, true);
    input.addEventListener('input', function () { if (said.textContent && !unread()) tell(''); });
    input.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown' && e.altKey) { e.preventDefault(); show(); } });
    var form = null;
    function guard() {
      if (!input.form || form === input.form) return;
      form = input.form;
      form.addEventListener('submit', function (e) { if (input.isConnected && unread()) { e.preventDefault(); e.stopImmediatePropagation(); tell(k.why()); input.focus(); } }, true);
    }
    guard();
    input.addEventListener('focus', guard);

    var box = null, opened;
    function use(d) {
      write(d); tell('');
      box.close();
      input.dispatchEvent(new Event('input', { bubbles: true }));
      input.dispatchEvent(new Event('change', { bubbles: true }));
    }
    function place() {
      var r = wrap.getBoundingClientRect(), b = box.getBoundingClientRect(), W = document.documentElement.clientWidth, H = window.innerHeight;
      var top = r.bottom + 6;
      if (top + b.height > H - 8) top = r.top - b.height - 6 >= 8 ? r.top - b.height - 6 : Math.max(8, H - 8 - b.height);
      box.style.top = top + 'px';
      box.style.left = Math.max(8, Math.min(r.left, W - b.width - 8)) + 'px';
    }
    function make() {
      box = el('dialog', 'cb-dp');
      box.setAttribute('aria-label', k.choose + (named() ? ': ' + named() : ''));
      opened = k.panel(box, use, place, id);
      // Its keys are its own: Escape here puts it away and not what it is over.
      box.addEventListener('keydown', function (e) { e.stopPropagation(); });
      box.addEventListener('click', function (e) {
        e.stopPropagation();
        var r = box.getBoundingClientRect();
        // A press from the keyboard has no place, and is never a press outside.
        if (e.target === box && (e.clientX || e.clientY) && (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)) box.close();
      });
      ['input', 'change', 'submit', 'cancel'].forEach(function (x) { box.addEventListener(x, function (e) { e.stopPropagation(); }); });
      box.addEventListener('close', function (e) { e.stopPropagation(); window.removeEventListener('resize', place); open.focus(); });
      wrap.appendChild(box);
    }
    function show() {
      if (!box) make();
      if (box.open) return;
      box.showModal();
      opened(understood()); place();
      window.addEventListener('resize', place);
    }
    open.addEventListener('click', show);
    write(k.from(was));
    return input;
  }
  function button(words, label, act, cls) {
    var b = el('button', 'cb-btn' + (cls ? ' ' + cls : ''), words); b.type = 'button';
    if (label) b.setAttribute('aria-label', label);
    b.addEventListener('click', act);
    return b;
  }

  function calendar(box, use, place, id) {
    var title, days, on, had;
    function draw(focus) {
      var chosen = had ? iso(had) : '', now = iso(today()), m = on.getUTCMonth(), y = on.getUTCFullYear();
      if (title.textContent !== heading.format(on)) title.textContent = heading.format(on);
      var start = at(y, m, 1); start = plus(start, -((start.getUTCDay() - first + 7) % 7));
      days.textContent = '';
      var head = el('div', 'cb-dp__row'); head.setAttribute('role', 'row');
      for (var i = 0; i < 7; i++) { var h = el('span', 'cb-dp__wk', wkShort.format(plus(start, i))); h.setAttribute('role', 'columnheader'); h.setAttribute('aria-label', wkLong.format(plus(start, i))); head.appendChild(h); }
      days.appendChild(head);
      for (var d = start; d.getUTCMonth() === m || d <= at(y, m, 1); ) {
        var row = el('div', 'cb-dp__row'); row.setAttribute('role', 'row');
        for (i = 0; i < 7; i++, d = plus(d, 1)) {
          if (d.getUTCMonth() !== m) { var gap = el('span', 'cb-dp__gap'); gap.setAttribute('role', 'gridcell'); row.appendChild(gap); continue; }
          var key = iso(d), c = el('button', 'cb-dp__day', String(d.getUTCDate())); c.type = 'button';
          c.setAttribute('role', 'gridcell'); c.setAttribute('data-day', key);
          c.setAttribute('aria-label', whole.format(d) + (key === now ? ', today' : ''));
          c.setAttribute('aria-selected', String(key === chosen));
          if (key === now) c.setAttribute('data-today', '');
          c.tabIndex = key === iso(on) ? 0 : -1;
          row.appendChild(c);
        }
        days.appendChild(row);
      }
      if (focus) days.querySelector('[tabindex="0"]').focus();
    }
    function go(d, focus) { if (inside(d)) { on = d; draw(focus); place(); } }
    var bar = el('div', 'cb-dp__bar');
    title = el('h2', 'cb-dp__month'); title.id = id + '-month'; title.setAttribute('aria-live', 'polite');
    bar.appendChild(button('\u00AB', 'The year before', function () { go(months(on, -12)); }, 'cb-dp__to'));
    bar.appendChild(button('\u2039', 'The month before', function () { go(months(on, -1)); }, 'cb-dp__to'));
    bar.appendChild(title);
    bar.appendChild(button('\u203A', 'The month after', function () { go(months(on, 1)); }, 'cb-dp__to'));
    bar.appendChild(button('\u00BB', 'The year after', function () { go(months(on, 12)); }, 'cb-dp__to'));
    days = el('div', 'cb-dp__days'); days.setAttribute('role', 'grid'); days.setAttribute('aria-labelledby', title.id);
    days.addEventListener('click', function (e) { var b = e.target.closest('[data-day]'); if (b) use(fromIso(b.getAttribute('data-day'))); });
    days.addEventListener('keydown', function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      var back = (on.getUTCDay() - first + 7) % 7, rtl = getComputedStyle(days).direction === 'rtl' ? -1 : 1;
      var d = { ArrowLeft: plus(on, -rtl), ArrowRight: plus(on, rtl), ArrowUp: plus(on, -7), ArrowDown: plus(on, 7), Home: plus(on, -back), End: plus(on, 6 - back),
        PageUp: months(on, e.shiftKey ? -12 : -1), PageDown: months(on, e.shiftKey ? 12 : 1) }[e.key];
      if (d) { e.preventDefault(); go(d, true); }
    });
    var foot = el('div', 'cb-dp__foot');
    foot.appendChild(button('Today', null, function () { use(today()); }));
    foot.appendChild(button('No day', null, function () { use(null); }));
    foot.appendChild(button('Close', null, function () { box.close(); }));
    [bar, days, foot].forEach(function (x) { box.appendChild(x); });
    return function (now) { had = now; on = now || today(); draw(true); };
  }

  // ── A time, as { h, m } on a clock of twenty-four hours ──
  var twelve = new Intl.DateTimeFormat(undefined, { hour: 'numeric' }).resolvedOptions().hour12;
  var clock = fmt({ hour: 'numeric', minute: '2-digit' });
  function onClock(t) { return new Date(Date.UTC(2027, 0, 1, t.h, t.m)); }
  // The reader's own words for the two halves of the day.
  var half = [9, 21].map(function (h) { var p = fmt({ hour: 'numeric', hour12: true }).formatToParts(onClock({ h: h, m: 0 })).filter(function (x) { return x.type === 'dayPeriod'; })[0]; return p ? p.value : h < 12 ? 'AM' : 'PM'; });
  function hm(h, m) { return h >= 0 && h < 24 && m >= 0 && m < 60 ? { h: h, m: m } : null; }
  function fromClock(s) { var x = /^(\d{1,2}):(\d{2})(:\d{2})?$/.exec(String(s || '').trim()); return x ? hm(+x[1], +x[2]) : null; }
  function readTime(raw) {
    var s = plain(String(raw || '')).replace(/[\s\u200e\u200f\u061c]+/g, '');
    // Some languages put the half of the day first.
    half.forEach(function (w) { w = plain(w).replace(/\s+/g, ''); if (w && s.length > w.length && s.indexOf(w) === 0) s = s.slice(w.length) + w; });
    if (s === 'noon' || s === 'midday') return hm(12, 0);
    if (s === 'midnight') return hm(0, 0);
    // plain() takes the full stops out, so 7.30 is 730, which is read with the rest.
    var x = /^(\d{1,2})(?:[:h]?(\d{2}))?h?(\D*)$/.exec(s);
    if (!x) return null;
    var h = +x[1], m = x[2] ? +x[2] : 0, tail = x[3], pm = null;
    if (tail) {
      if (/^(am|a)$/.test(tail) || tail === plain(half[0]).replace(/\s+/g, '')) pm = false;
      else if (/^(pm|p)$/.test(tail) || tail === plain(half[1]).replace(/\s+/g, '')) pm = true;
      else if (tail !== 'uhr') return null;
    }
    if (pm === null) return hm(h, m);
    return h < 1 || h > 12 ? null : hm(h % 12 + (pm ? 12 : 0), m);
  }
  function hours(box, use, place, id) {
    var at = null, groups = {}, go;
    function group(key, legend, list) {
      var f = el('fieldset', 'cb-dp__set cb-dp__set--' + key);
      f.appendChild(el('legend', 'cb-dp__legend', legend));
      var row = el('div', 'cb-dp__opts'); f.appendChild(row);
      groups[key] = { row: row, boxes: {} };
      list.forEach(function (o) { option(key, o[0], o[1]); });
      return f;
    }
    function option(key, value, words) {
      var l = el('label', 'cb-dp__opt'), r = el('input'); r.type = 'radio'; r.name = id + '-' + key; r.value = String(value);
      r.addEventListener('change', function () { pick(key, value); });
      l.appendChild(r); l.appendChild(el('span', null, words));
      groups[key].row.appendChild(l); groups[key].boxes[value] = r;
      return l;
    }
    function pick(key, v) {
      if (key === 'm') at.m = v;
      else if (key === 'half') at.h = at.h % 12 + 12 * v;
      else at.h = twelve ? v % 12 + (at.h >= 12 ? 12 : 0) : v;
      say();
    }
    function say() { go.textContent = 'Use ' + clock.format(onClock(at)); }
    var hs = [], ms = [], i;
    if (twelve) { hs.push([12, '12']); for (i = 1; i < 12; i++) hs.push([i, String(i)]); } else for (i = 0; i < 24; i++) hs.push([i, two(i)]);
    for (i = 0; i < 60; i += 5) ms.push([i, two(i)]);
    box.appendChild(group('h', 'Hour', hs));
    box.appendChild(group('m', 'Minutes', ms));
    if (twelve) box.appendChild(group('half', half.join(' or '), [[0, half[0]], [1, half[1]]]));
    var foot = el('div', 'cb-dp__foot');
    go = button('', null, function () { use(at); }, 'cb-dp__use');
    foot.appendChild(go);
    foot.appendChild(button('No time', null, function () { use(null); }));
    foot.appendChild(button('Close', null, function () { box.close(); }));
    box.appendChild(foot);
    // Enter on a radio would send the form this stands in.
    box.addEventListener('keydown', function (e) { if (e.key === 'Enter' && e.target.type === 'radio') { e.preventDefault(); use(at); } });
    return function (now) {
      var d = new Date();
      at = now ? { h: now.h, m: now.m } : { h: (d.getHours() + 1) % 24, m: 0 };
      // A minute between the fives, typed or from an event already made, has a button while it is the time.
      var odd = groups.m.row.querySelector('[data-odd]');
      if (odd) { delete groups.m.boxes[odd.querySelector('input').value]; odd.remove(); }
      if (at.m % 5) option('m', at.m, two(at.m)).setAttribute('data-odd', '');
      var h = groups.h.boxes[twelve ? at.h % 12 || 12 : at.h];
      h.checked = true; groups.m.boxes[at.m].checked = true;
      if (twelve) groups.half.boxes[at.h >= 12 ? 1 : 0].checked = true;
      say(); h.focus();
    };
  }

  function loveDate(input) {
    return dress(input, { read: read, from: fromIso, value: iso, words: function (d) { return shown.format(d); }, none: 'No day', open: 'Open the calendar', choose: 'Choose a day', panel: calendar,
      art: 'M4 6h16v14H4zM4 10.5h16M8 3v5M16 3v5M8 14h.01M12 14h.01M16 14h.01M8 17h.01M12 17h.01',
      why: function () { return 'That is not a day I can read. Try ' + shown.format(today()) + ', or use the calendar.'; } });
  }
  function loveTime(input) {
    return dress(input, { read: readTime, from: fromClock, value: function (t) { return two(t.h) + ':' + two(t.m); }, words: function (t) { return clock.format(onClock(t)); }, none: 'No time', open: 'Open the clock', choose: 'Choose a time', panel: hours,
      art: 'M12 3.5a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17M12 7v5.5l3.5 2',
      why: function () { return 'That is not a time I can read. Try ' + clock.format(onClock({ h: 19, m: 30 })) + ', or use the clock.'; } });
  }
  loveTime.read = function (s) { var t = readTime(s); return t ? two(t.h) + ':' + two(t.m) : ''; };
  loveDate.read = function (s) { var d = read(s); return d ? iso(d) : ''; };
  window.loveDate = loveDate;
  window.loveTime = loveTime;
})();
