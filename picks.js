/* picks.js: several records moved at once, from a list or a board (Ryan's asks,
   2027-01-01): the office's grant requests by stage and cases by status, and
   then Tasks, by status, priority or person. One file, as comments.js and
   preview.js are, because three lists and three boards use it.

   A checkbox on every row and card, Select all, and a bar that moves what is
   selected. ONLY WHAT THE FILTERS SHOW STAYS SELECTED, so nothing out of sight
   is ever moved. IT ASKS FIRST, saying how many, from where and to where. Every
   row says where the page showed it (`was`), so the server can leave alone any
   that somebody moved meanwhile, and the bar says how many. PUT THEM BACK undoes
   the last move while the page is open, and is kept nowhere.

   It sets no colour, keeps nothing and talks to no server of its own: a page
   makes one with a prefix for its classes (of- or tk-), its view, its own way of
   asking its server (call, why) and its own question box (sure). What is being
   moved is a `kind`:
     one, many          what to call them          title(x)     one's name
     what               what a move changes, in a word (stage, status, person)
     value(x)           where one is now           same(a, b)   if not ===
     places(mine)       where they can go: { value, label, open }
     extra(x, to, day)  anything else its row carries
     keep(x)            what Put them back sends so one is as it was
     day, dayed         the day kept when one stops being open, if there is one
     isOpen(x)          whether it is open now     sum(list)    what they come to
     most               the most at a time         note         said before a move
     pack(rows)         the request                ask          the list's own view
     read(), write(b)   the page's list, and a fresh answer put in its place */
(function () {
  'use strict';

  window.lovePicks = function (o) {
    var p = o.p, view = o.view, picked = {}, chosen = null, pickDay = '', undo = null, told = '';

    function el(tag, cls, text) {
      var e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text != null) e.textContent = text;
      return e;
    }
    function today() {
      var d = new Date(), two = function (n) { return (n < 10 ? '0' : '') + n; };
      return d.getFullYear() + '-' + two(d.getMonth() + 1) + '-' + two(d.getDate());
    }
    function off() { picked = {}; chosen = null; pickDay = ''; undo = null; told = ''; }
    function only(list) {
      var keep = {};
      list.forEach(function (x) { if (picked[x.id]) keep[x.id] = true; });
      picked = keep;
    }
    // Every box for what is selected, one task's two boxes in a grouped list among them.
    function sync() {
      Array.prototype.forEach.call(view.querySelectorAll('[data-pick]'), function (c) { c.checked = !!picked[c.getAttribute('data-pick')]; });
    }
    function box(kind, x, changed) {
      var l = el('label', p + '-picklab'), c = el('input', p + '-pick');
      c.type = 'checkbox'; c.checked = !!picked[x.id];
      c.setAttribute('aria-label', 'Select ' + kind.title(x));
      c.setAttribute('data-pick', x.id);
      c.addEventListener('change', function () { if (c.checked) picked[x.id] = true; else delete picked[x.id]; told = ''; sync(); changed(); });
      l.appendChild(c);
      return l;
    }
    function bar() {
      var b = el('div', p + '-bulk');
      b.setAttribute('role', 'group'); b.setAttribute('aria-label', 'Move several at once');
      return b;
    }

    /* The bar. w.list() is everything that can be selected, w.all says its Select
       all (none on a board, where each column has its own), w.shown how many of
       the list are drawn, w.redraw draws the view again after a move. */
    function draw(into, w) {
      into.textContent = '';
      var kind = w.kind, list = w.list(), mine = list.filter(function (x) { return picked[x.id]; }), n = mine.length;
      var same = kind.same || function (a, b) { return a === b; };
      function many(c) { return c + ' ' + (c === 1 ? kind.one : kind.many); }
      into.classList.toggle(p + '-bulk--on', n > 0);
      function again(focus) {
        sync(); draw(into, w);
        if (w.changed) w.changed();
        var f = focus && into.querySelector('[data-bulk="' + focus + '"]');
        if (f) f.focus();
      }
      function button(words, key, press) {
        var b = el('button', 'cb-btn ' + p + '-small', words); b.type = 'button'; b.setAttribute('data-bulk', key);
        b.addEventListener('click', function () { press(b); });
        return b;
      }
      if (told) {
        var t = el('p', p + '-bulk__told', told); t.tabIndex = -1; t.setAttribute('data-bulk', 'told');
        into.appendChild(t);
        if (undo) into.appendChild(button('Put them back', 'undo', function (b) { b.disabled = true; send(undo, null, function () { b.disabled = false; }); }));
      }
      if (!list.length) return;
      into.appendChild(el('p', p + '-bulk__n', !n ? (w.all ? 'Select ' + kind.many + ' to move several at once.' : 'Select cards, or a whole column, to move several at once.')
        : many(n) + ' selected' + (kind.sum ? ' · ' + kind.sum(mine) : '')
          + (w.shown && list.slice(w.shown()).some(function (x) { return picked[x.id]; }) ? ', some of them further down than the list shows yet' : '')));
      if (w.all && n < list.length) into.appendChild(button('Select all ' + list.length + ' that match', 'all', function () { list.forEach(function (x) { picked[x.id] = true; }); told = ''; again('to'); }));
      if (!n) return;
      into.appendChild(button('Clear the selection', 'none', function () { picked = {}; told = ''; again(w.all ? 'all' : null); }));
      if (kind.most && n > kind.most) { into.appendChild(el('p', 'cb-quiet', 'Up to ' + kind.most + ' at a time. Select fewer, or narrow the filters.')); return; }
      var places = kind.places(mine);
      var lab = el('label', p + '-move'); lab.appendChild(el('span', null, 'Move to '));
      var to = el('select', 'cb-say'); to.setAttribute('data-bulk', 'to');
      // By place in the list, because nobody is a person a task can go to.
      var none = el('option', null, 'Choose a ' + kind.what); none.value = '-1'; to.appendChild(none);
      places.forEach(function (x, i) { var op = el('option', null, x.label); op.value = String(i); to.appendChild(op); });
      var at = places.findIndex(function (x) { return chosen === kind.what + '\n' + x.value; });
      to.value = String(at);
      to.addEventListener('change', function () { var x = places[+to.value]; chosen = x ? kind.what + '\n' + x.value : null; again('to'); });
      lab.appendChild(to); into.appendChild(lab);
      var place = places[at];
      if (!place) return;
      var going = mine.filter(function (x) { return !same(kind.value(x), place.value); });
      if (!going.length) { into.appendChild(el('p', 'cb-quiet', (n === 1 ? 'It is' : 'They are all') + ' already at ' + place.label + '.')); return; }
      // The day is for those still open: one already decided or closed keeps the day it has.
      var opens = kind.day ? going.filter(kind.isOpen).length : 0, decides = !!kind.day && !place.open && opens > 0, dd = null;
      if (decides) {
        var dl = el('div', p + '-move'), dw = el('label', null, kind.day + ' '); dw.htmlFor = p + '-bulk-day'; dl.appendChild(dw);
        dd = el('input', 'cb-say'); dd.type = 'date'; dd.value = pickDay || today(); dd.id = p + '-bulk-day'; dd.setAttribute('data-bulk', 'day');
        dd.addEventListener('change', function () { pickDay = dd.value; if (into.querySelector('.' + p + '-sure')) again('day'); });
        dl.appendChild(dd); into.appendChild(dl); window.loveDate(dd);
      }
      var label = function (v) { var x = places.filter(function (y) { return same(y.value, v); })[0]; return x ? x.label : v; };
      into.appendChild(button('Move ' + going.length + ' to ' + place.label, 'go', function (b) {
        var from = {}, order = [];
        going.forEach(function (x) { var v = label(kind.value(x)); if (!from[v]) { from[v] = 0; order.push(v); } from[v]++; });
        var day = decides ? (dd.value || today()) : null;
        var words = 'Move ' + many(going.length) + (kind.sum ? ' (' + kind.sum(going) + ')' : '') + ' from '
          + (order.length === 1 ? order[0] : order.map(function (x) { return x + ' (' + from[x] + ')'; }).join(', ')) + ' to ' + place.label + '?'
          + (day ? (opens === going.length ? ' Each' : ' Each of the ' + opens + ' still open') + ' will say it ' + kind.dayed + ' ' + o.dayWords(day) + '.' : '')
          + (kind.day && !place.open && opens < going.length ? ' Any already ' + kind.day.toLowerCase() + ' keep the day they have.' : '')
          + kind.note;
        o.sure(into, words, 'Move ' + going.length + ' to ' + place.label, function (back) {
          send(going.map(function (x) { return Object.assign({ id: x.id, was: kind.value(x), to: place.value }, kind.extra ? kind.extra(x, place, day) : {}); }), place.label, back);
        }, b);
      }));

      // `where` is what the place is called, or null when they are being put back.
      function send(rows, where, back) {
        var was = {};
        kind.read().forEach(function (x) { was[x.id] = x; });
        o.call(null, kind.pack(rows)).then(function (r) {
          if (!into.isConnected) return;
          if (r.status !== 200) {
            back();
            told = o.why(r, 'They may not have moved. Open this page again to see.');
            again('told');
            return;
          }
          var moved = r.body.moved || [], left = r.body.left || [];
          undo = where === null || !moved.length ? null : moved.map(function (x) {
            return Object.assign({ id: x.id, was: kind.value(x), to: kind.value(was[x.id]) }, kind.keep(was[x.id]));
          });
          moved.forEach(function (x) {
            var all = kind.read(), k = all.findIndex(function (y) { return y.id === x.id; });
            if (k >= 0) all[k] = x;
            delete picked[x.id];
          });
          // One left alone is somebody else's change now, so it is not still selected.
          left.forEach(function (x) { delete picked[x.id]; });
          var gone = left.filter(function (x) { return x.why === 'deleted'; }).length, other = left.length - gone;
          told = (where === null ? 'Put ' + many(moved.length) + ' back.' : 'Moved ' + many(moved.length) + ' to ' + where + '.')
            + (other ? ' ' + other + (other === 1 ? ' was' : ' were') + ' left, because somebody moved ' + (other === 1 ? 'it' : 'them') + ' after this page opened.' : '')
            + (gone ? ' ' + gone + (gone === 1 ? ' has' : ' have') + ' been deleted since.' : '');
          chosen = null; pickDay = '';
          function done() {
            w.redraw();
            var f = view.querySelector('[data-bulk="told"]');
            if (f) f.focus();
          }
          if (!left.length) return done();
          // Somebody else changed some of these, so the list is read again.
          return o.call(kind.ask).then(function (r2) {
            if (!into.isConnected) return;
            if (r2.status === 200) kind.write(r2.body);
            done();
          });
        });
      }
    }

    /* A board's bar, its cards' boxes and each column's Select all, which says
       what it will do next without the board being drawn again. */
    function board(into, kind, items, redraw) {
      only(items);
      var buttons = [];
      var w = { kind: kind, list: function () { return items; }, redraw: redraw, changed: function () { buttons.forEach(function (f) { f(); }); } };
      function changed() { sync(); draw(into, w); w.changed(); }
      draw(into, w);
      return {
        pick: function (x) { return box(kind, x, changed); },
        column: function (here, name) {
          var b = el('button', 'cb-btn ' + p + '-small'); b.type = 'button';
          var whole = function () { return here.every(function (x) { return picked[x.id]; }); };
          function words() {
            b.textContent = whole() ? 'Clear these ' + here.length : 'Select all ' + here.length;
            b.setAttribute('aria-label', b.textContent + ' at ' + name);
          }
          words(); buttons.push(words);
          b.addEventListener('click', function () {
            var drop = whole();
            here.forEach(function (x) { if (drop) delete picked[x.id]; else picked[x.id] = true; });
            told = '';
            changed();
          });
          return b;
        },
      };
    }

    return { off: off, only: only, box: box, bar: bar, draw: draw, board: board };
  };
})();
