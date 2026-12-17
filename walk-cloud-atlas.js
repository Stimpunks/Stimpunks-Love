/* =============================================================================
   Cloud Atlas, walked into on Paper Street. Helen Edgar's asks, 2026-12-16:
   "create a room about David Mitchells Cloud Atlas linked from helen's yurt to
   David's mountain cabin in the sky", and then "Build it in 3D".

   IT IS HELEN EDGAR'S ROOM AND HER WORLD (§161), and this is OURS: a drawing of
   her room in card for Paper Street, in the colours her room declares and
   nothing else, which changes nothing on her page and is hers to keep or send
   back, as Cel Street's climb is. You come up the rope ladder from her yurt
   onto the first of six layers of cloud. THE WORLD IS A CLIMB THROUGH CLOUD:
   a thin deep-blue sky, every cloud white on top with its own shade along its
   foot, more cloud at six heights either side, the low sun far off, and no
   floor under any of it. A dotted gold way runs up the middle to a snowy
   summit, where her own page stands under the peak and a cabin with one lit
   window is the way on to David Gray-Hammond's.

   EACH LAYER IS ONE OF THE BOOK'S SIX STORIES, in the book's own order, named
   on a small sign. The names are written here by tools/make-cloud-atlas.py
   out of the room's own data, never by hand. NO LINE OF THE NOVEL IS ANYWHERE
   IN THIS ROOM, and nobody from it is drawn.

   THE STORIES, THE READING, THE ATLAS AND THE FILM ARE HER PAGE'S OWN, lifted
   off it onto four boards beside the layers, so a trailer says how long it
   runs before the press and plays here as it does there, and every picture
   keeps its credit. A long board scrolls in a frame of its own.

   NOTHING MOVES: her page's clouds drift at MAX GLITTER, and here they are
   drawn and still at every setting. Every colour is one her room declares, by
   name (the way back is drawn in her yurt's own). It keeps nothing, sends
   nothing and asks for nothing; her page arrives through Paper Street's
   screen(). tools/make-paper-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';

  // The six stories, in the book's own order: each one's title, and what kind
  // of writing it is and when it is set. Written by tools/make-cloud-atlas.py
  // out of data/cloud-atlas.json; never hand-edit between the markers.
  /* cla:layers:begin */
  var LAYERS = [["The Pacific Journal of Adam Ewing", "a journal · the middle of the nineteenth century"], ["Letters from Zedelghem", "letters · 1931"], ["Half-Lives: The First Luisa Rey Mystery", "a thriller · 1975"], ["The Ghastly Ordeal of Timothy Cavendish", "a comic memoir · the early twenty-first century"], ["An Orison of Sonmi-451", "a recorded testimony · the twenty-second century"], ["Sloosha’s Crossin’ an’ Evrythin’ After", "a story told aloud · a far future"]];
  /* cla:layers:end */

  function el(name, attrs) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }
  function svg(w, h) {
    return el('svg', { viewBox: '0 0 ' + w + ' ' + h, width: w, height: h, 'aria-hidden': 'true', focusable: 'false' });
  }
  function seeded(n) {
    return function () {
      n = (n + 0x6D2B79F5) | 0;
      var t = Math.imul(n ^ (n >>> 15), 1 | n);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function put(s, name, attrs) { var e = el(name, attrs); s.appendChild(e); return e; }
  function n1(v) { return v.toFixed(1); }
  // A round dot, as part of a path, so a great many of them are one element.
  function dot(x, y, r) {
    return 'M' + n1(x - r) + ' ' + n1(y) + ' a' + n1(r) + ' ' + n1(r) + ' 0 1 0 ' + n1(r * 2) + ' 0 a' + n1(r) + ' ' + n1(r) + ' 0 1 0 ' + n1(-r * 2) + ' 0 Z ';
  }
  // One cloud seen from the side: a flat base, heaped highest in the middle.
  // It hands back its outline, to be painted once in shade a little lower and
  // once in white, so every cloud carries its shade along its foot.
  function heap(r, x, y, w) {
    var n = Math.max(4, Math.round(w / 90)), d = '', i;
    for (i = 0; i < n; i++) {
      var t = (i + 0.5) / n, rad = w * (0.045 + 0.1 * Math.pow(Math.sin(Math.PI * t), 0.8)) * (0.85 + r() * 0.3);
      d += dot(x - w / 2 + w * t + (r() - 0.5) * w * 0.03, y - rad * 0.55, rad);
    }
    var bh = w * 0.06;
    return d + 'M' + n1(x - w / 2 + bh) + ' ' + n1(y - bh) + ' H' + n1(x + w / 2 - bh) + ' a' + n1(bh) + ' ' + n1(bh) + ' 0 0 1 0 ' + n1(bh * 2) +
      ' H' + n1(x - w / 2 + bh) + ' a' + n1(bh) + ' ' + n1(bh) + ' 0 0 1 0 ' + n1(-bh * 2) + ' Z ';
  }
  function clouds(s, list) {
    var white = '', shade = '';
    list.forEach(function (c) {
      var d = heap(c.r, c.x, c.y, c.w);
      white += d;
      shade += heap(c.r2, c.x, c.y + c.w * 0.035, c.w * 1.01);
    });
    put(s, 'path', { d: shade, fill: 'var(--cla-under)' });
    put(s, 'path', { d: white, fill: 'var(--cla-cloud)' });
  }
  // Six layers of cloud, stepped up a piece of sky, with a few stars over them.
  function layers(s, r, w, h, top, per) {
    var list = [], stars = '', i, k;
    for (i = 0; i < 70; i++) stars += dot(r() * w, r() * h * 0.6, 2 + r() * 4);
    put(s, 'path', { d: stars, fill: 'var(--cla-pale-2)', 'fill-opacity': '0.7' });
    for (k = 0; k < 6; k++) {
      var y = h - (k + 0.6) / 6.4 * (h - top);
      for (i = 0; i < per; i++) {
        var seed = Math.floor(r() * 1e6);
        list.push({ r: seeded(seed), r2: seeded(seed), x: ((i + 0.2 + r() * 0.6) / per + (k % 2) * 0.5 / per) * w, y: y + (r() - 0.5) * 60, w: 420 + r() * 520 });
      }
    }
    clouds(s, list);
  }

  // Far off: the peak, snow on its top, a lower range either side of it, the
  // low sun to the left, and the layers of cloud across the foot of it all.
  function far(w, h, r) {
    var s = svg(w, h), cx = w * 0.5;
    put(s, 'circle', { cx: w * 0.16, cy: h * 0.78, r: 520, fill: 'var(--cla-sun)', 'fill-opacity': '0.07' });
    put(s, 'circle', { cx: w * 0.16, cy: h * 0.78, r: 300, fill: 'var(--cla-sun)', 'fill-opacity': '0.12' });
    put(s, 'circle', { cx: w * 0.16, cy: h * 0.78, r: 150, fill: 'var(--cla-sun)' });
    put(s, 'path', { fill: 'var(--cla-sky)', d: 'M0 ' + h + ' V' + h * 0.7 + ' L' + w * 0.1 + ' ' + h * 0.52 + ' L' + w * 0.2 + ' ' + h * 0.66 + ' L' + w * 0.3 + ' ' + h * 0.46 +
      ' L' + w * 0.4 + ' ' + h * 0.62 + ' L' + w * 0.62 + ' ' + h * 0.6 + ' L' + w * 0.74 + ' ' + h * 0.42 + ' L' + w * 0.86 + ' ' + h * 0.6 + ' L' + w * 0.95 + ' ' + h * 0.5 + ' L' + w + ' ' + h * 0.58 + ' V' + h + ' Z' });
    put(s, 'path', { fill: 'var(--cla-rock)', d: 'M' + (cx - 2300) + ' ' + h + ' L' + (cx - 900) + ' ' + h * 0.44 + ' L' + (cx - 620) + ' ' + h * 0.52 + ' L' + cx + ' ' + h * 0.08 +
      ' L' + (cx + 520) + ' ' + h * 0.42 + ' L' + (cx + 800) + ' ' + h * 0.36 + ' L' + (cx + 2400) + ' ' + h + ' Z' });
    put(s, 'path', { fill: 'var(--cla-cloud)', d: 'M' + cx + ' ' + h * 0.08 + ' L' + (cx + 300) + ' ' + h * 0.276 + ' L' + (cx + 150) + ' ' + h * 0.25 + ' L' + (cx + 40) + ' ' + h * 0.33 +
      ' L' + (cx - 110) + ' ' + h * 0.25 + ' L' + (cx - 250) + ' ' + h * 0.31 + ' L' + (cx - 330) + ' ' + h * 0.27 + ' Z' });
    put(s, 'path', { fill: 'var(--cla-cloud)', d: 'M' + (cx - 900) + ' ' + h * 0.44 + ' L' + (cx - 780) + ' ' + h * 0.5 + ' L' + (cx - 880) + ' ' + h * 0.49 + ' L' + (cx - 960) + ' ' + h * 0.53 + ' L' + (cx - 1010) + ' ' + h * 0.485 + ' Z' });
    layers(s, r, w, h, h * 0.5, 7);
    return s;
  }
  // Either side: more sky, and the same six layers going up it.
  function side(w, h, r) {
    var s = svg(w, h);
    layers(s, r, w, h, h * 0.12, 5);
    return s;
  }
  // Over her page: the top of the peak, close, snow down its shoulders.
  function peak(w, h) {
    var s = svg(w, h), cx = w / 2;
    put(s, 'path', { fill: 'var(--cla-rock)', d: 'M' + (cx - 1300) + ' ' + h + ' L' + (cx - 300) + ' ' + h * 0.3 + ' L' + cx + ' 40 L' + (cx + 360) + ' ' + h * 0.34 + ' L' + (cx + 1300) + ' ' + h + ' Z' });
    put(s, 'path', { fill: 'var(--cla-cloud)', d: 'M' + cx + ' 40 L' + (cx + 300) + ' ' + h * 0.28 + ' L' + (cx + 150) + ' ' + h * 0.24 + ' L' + (cx + 30) + ' ' + h * 0.36 + ' L' + (cx - 100) + ' ' + h * 0.25 +
      ' L' + (cx - 200) + ' ' + h * 0.32 + ' L' + (cx - 260) + ' ' + h * 0.26 + ' Z' });
    return s;
  }
  // A layer's sign: a post, a board in the sky's own blue, the small gold
  // mark the page puts beside each story, and the story's name on it.
  function storySign(w, h, layer) {
    var s = svg(w, h), k = w / 460, words = String(layer[0] || '').split(' '), lines = [''], i;
    for (i = 0; i < words.length; i++) {
      if (lines[lines.length - 1].length + words[i].length > 21 && lines.length < 3) lines.push('');
      lines[lines.length - 1] += (lines[lines.length - 1] ? ' ' : '') + words[i];
    }
    var bh = (96 + lines.length * 44) * k;
    put(s, 'rect', { x: w / 2 - 7 * k, y: bh - 4, width: 14 * k, height: h - bh + 4, fill: 'var(--cla-rule)' });
    put(s, 'rect', { x: 6, y: 6, width: w - 12, height: bh, rx: 22 * k, fill: 'var(--cla-sky)', stroke: 'var(--cla-rule)', 'stroke-width': 4 });
    put(s, 'circle', { cx: 44 * k, cy: 46 * k, r: 11 * k, fill: 'var(--cla-sun)' });
    put(s, 'path', { d: 'M' + n1(56 * k) + ' ' + n1(38 * k) + ' Q' + n1(66 * k) + ' ' + n1(28 * k) + ' ' + n1(78 * k) + ' ' + n1(24 * k) + ' M' + n1(59 * k) + ' ' + n1(47 * k) + ' Q' + n1(70 * k) + ' ' + n1(43 * k) + ' ' + n1(80 * k) + ' ' + n1(42 * k),
      fill: 'none', stroke: 'var(--cla-sun)', 'stroke-width': 4 * k, 'stroke-linecap': 'round' });
    lines.forEach(function (line, n) {
      var t = put(s, 'text', { x: w / 2, y: (66 + n * 44) * k, 'text-anchor': 'middle', 'font-family': '"Gilda Display", Georgia, serif', 'font-size': 35 * k, fill: 'var(--cla-pale)' });
      t.textContent = line;
    });
    var sub = put(s, 'text', { x: w / 2, y: (70 + lines.length * 44) * k, 'text-anchor': 'middle', 'font-family': '"Albert Sans", sans-serif', 'font-size': 22 * k, fill: 'var(--cla-pale-2)' });
    sub.textContent = String(layer[1] || '').split(' · ')[0];
    return s;
  }
  // A small cloud to sink into.
  function seat(w, h, r) {
    var s = svg(w, h);
    clouds(s, [{ r: r, r2: seeded(5), x: w / 2, y: h - 16, w: w - 30 }]);
    return s;
  }
  // The cabin on the summit, the way on: logs in the sky's blue, snow on its
  // roof, a chimney, a dark door and one lit window, and a board over the
  // door for where it goes.
  var CABIN_BOARD = 250;
  function cabin(w, h) {
    var s = svg(w, h), top = 250, i;
    put(s, 'circle', { cx: w * 0.7, cy: h * 0.62, r: 250, fill: 'var(--cla-sun)', 'fill-opacity': '0.08' });
    put(s, 'rect', { x: w * 0.68, y: 60, width: 54, height: 170, fill: 'var(--cla-rule)' });
    put(s, 'rect', { x: w * 0.68 - 8, y: 48, width: 70, height: 22, rx: 8, fill: 'var(--cla-cloud)' });
    put(s, 'rect', { x: 40, y: top, width: w - 80, height: h - top, fill: 'var(--cla-sky)', stroke: 'var(--cla-rule)', 'stroke-width': 5 });
    for (i = 1; i < 9; i++) put(s, 'path', { d: 'M40 ' + (top + i * (h - top) / 9) + ' H' + (w - 40), stroke: 'var(--cla-rule)', 'stroke-width': 3, fill: 'none' });
    put(s, 'path', { d: 'M6 ' + (top + 14) + ' L' + w / 2 + ' 96 L' + (w - 6) + ' ' + (top + 14) + ' L' + (w - 30) + ' ' + (top + 40) + ' L' + w / 2 + ' 150 L30 ' + (top + 40) + ' Z', fill: 'var(--cla-cloud)' });
    put(s, 'path', { d: 'M30 ' + (top + 40) + ' L' + w / 2 + ' 150 L' + (w - 30) + ' ' + (top + 40) + ' L' + (w - 40) + ' ' + (top + 52) + ' L' + w / 2 + ' 166 L40 ' + (top + 52) + ' Z', fill: 'var(--cla-under)' });
    put(s, 'rect', { x: 70, y: CABIN_BOARD + 60, width: w - 140, height: 130, rx: 12, fill: 'var(--cla-sky-2)', stroke: 'var(--cla-rule)', 'stroke-width': 3 });
    put(s, 'rect', { x: 86, y: h - 280, width: 170, height: 280, fill: 'var(--cla-sky-2)', stroke: 'var(--cla-rule)', 'stroke-width': 5 });
    put(s, 'circle', { cx: 232, cy: h - 140, r: 8, fill: 'var(--cla-sun)' });
    put(s, 'rect', { x: w - 250, y: h - 270, width: 160, height: 150, fill: 'var(--cla-sun)', stroke: 'var(--cla-rule)', 'stroke-width': 8 });
    put(s, 'path', { d: 'M' + (w - 170) + ' ' + (h - 270) + ' V' + (h - 120) + ' M' + (w - 250) + ' ' + (h - 195) + ' H' + (w - 90), stroke: 'var(--cla-rule)', 'stroke-width': 6, fill: 'none' });
    return s;
  }
  // Behind you: the hatch you came up through, the top of the rope ladder
  // standing out of it and her yurt's candlelight in the hole, drawn in her
  // yurt's own colours.
  function wayBack(w, h) {
    var s = svg(w, h), cx = w / 2, cy = h - 110, i;
    put(s, 'ellipse', { cx: cx, cy: cy, rx: w * 0.46, ry: 96, fill: 'var(--candle)', 'fill-opacity': '0.08' });
    put(s, 'ellipse', { cx: cx, cy: cy, rx: w * 0.38, ry: 72, fill: 'var(--hearth)', stroke: 'var(--timber)', 'stroke-width': 26 });
    put(s, 'ellipse', { cx: cx, cy: cy + 8, rx: w * 0.24, ry: 40, fill: 'var(--candle)', 'fill-opacity': '0.3' });
    put(s, 'path', { fill: 'none', stroke: 'var(--tallow-2)', 'stroke-width': 12, 'stroke-linecap': 'round', d: 'M' + (cx - 90) + ' ' + cy + ' V60 M' + (cx + 90) + ' ' + cy + ' V60' });
    for (i = 0; i < 6; i++) put(s, 'path', { fill: 'none', stroke: 'var(--timber)', 'stroke-width': 14, 'stroke-linecap': 'round', d: 'M' + (cx - 96) + ' ' + (cy - 60 - i * 96) + ' H' + (cx + 96) });
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['cloud-atlas.html'] = {
    prefix: 'cla-walk',
    from: 'faery-yurt.html',
    build: function (kit) {
      var r = seeded(1612);
      var F = kit.F;
      var sw = Math.min(kit.W - 24, 940), sh = kit.H - 24;
      var eye = sh / 2;
      var END = 3600;                             // her page, on the summit
      var decor = [];
      // The six layers you walk: stepped left and right, going up.
      var DECKS = [0, 1, 2, 3, 4, 5].map(function (n) { return { x: n % 2 ? 240 : -240, z: 320 + n * 520 }; });

      // Far off, the peak and the range; either side, more sky and cloud.
      // (Paper Street draws nothing further off than fifteen times its focal
      // length, so the far card stands as far back as that allows.)
      var BACK = END + Math.min(1500, Math.max(360, F * 13.5 - END));
      decor.push(kit.item(far(9000, 3400, r), { x: 0, z: BACK, w: 9000, h: 3400 }));
      decor.push(kit.item(side(5200, 2600, r), { x: -2500, z: 1800, w: 5200, h: 2600, turn: kit.LEFT }));
      decor.push(kit.item(side(5200, 2600, r), { x: 2500, z: 1800, w: 5200, h: 2600, turn: kit.RIGHT }));
      decor.push(kit.item(peak(2800, sh + 1500), { x: 0, z: END + 240, w: 2800, h: sh + 1500 }));
      decor.push(kit.item(wayBack(520, 760), { x: 0, z: -320, w: 520, h: 760, turn: Math.PI }));

      // Her page: asked for first, because the small drawings and the boards
      // are lifted off it.
      var page = kit.screen(kit.page, 'Helen’s Cloud Atlas’s own page, on the summit under the peak');

      // Each layer's sign, on the side away from the boards, and small clouds
      // to sink into on the first layer and the last.
      DECKS.forEach(function (d, n) {
        var side2 = n % 2 ? -1 : 1;
        decor.push(kit.item(storySign(330, 420, LAYERS[n] || ['', '']), { x: d.x + side2 * 640, z: d.z + 130, w: 330, h: 420, turn: -side2 * 0.45 }));
      });
      // Each story's small drawing, lifted off her page and stood on a puff
      // of cloud between its sign and the way up: a thing out of the story,
      // never a person, the same six the page draws and Cel Street models (a
      // ship, six lines of music, a power station, a gate standing open, the
      // orison, an observatory). Written out one by one, because the tool
      // finds what a room lifts by its classes as written.
      decor.push(kit.lift(page, '.cla-emb.cla-emb--1', { x: DECKS[0].x + 500, y: 40, z: DECKS[0].z + 40, w: 240, turn: -0.45, cls: 'cla-walk-emblem' }));
      decor.push(kit.lift(page, '.cla-emb.cla-emb--2', { x: DECKS[1].x - 500, y: 40, z: DECKS[1].z + 40, w: 240, turn: 0.45, cls: 'cla-walk-emblem' }));
      decor.push(kit.lift(page, '.cla-emb.cla-emb--3', { x: DECKS[2].x + 500, y: 40, z: DECKS[2].z + 40, w: 240, turn: -0.45, cls: 'cla-walk-emblem' }));
      decor.push(kit.lift(page, '.cla-emb.cla-emb--4', { x: DECKS[3].x - 500, y: 40, z: DECKS[3].z + 40, w: 240, turn: 0.45, cls: 'cla-walk-emblem' }));
      decor.push(kit.lift(page, '.cla-emb.cla-emb--5', { x: DECKS[4].x + 500, y: 40, z: DECKS[4].z + 40, w: 240, turn: -0.45, cls: 'cla-walk-emblem' }));
      decor.push(kit.lift(page, '.cla-emb.cla-emb--6', { x: DECKS[5].x - 500, y: 40, z: DECKS[5].z + 40, w: 240, turn: 0.45, cls: 'cla-walk-emblem' }));
      [[DECKS[0].x - 330, DECKS[0].z - 60, 0.4], [DECKS[5].x + 300, DECKS[5].z - 40, -0.4]].forEach(function (b) {
        decor.push(kit.item(seat(360, 190, r), { x: b[0], z: b[1], w: 360, h: 190, turn: b[2] }));
      });

      // The four boards lifted off her page.
      var BW = 780;
      var board = function (sel, x, z, turn) {
        return kit.lift(page, sel, { x: x, y: 110, z: z, w: BW, turn: turn, cls: 'cla-walk-board' });
      };
      var stories = board('.cla-card.cla-stories', 1180, DECKS[1].z + 80, -0.5);
      var reading = board('.cla-card.cla-reading', -1180, DECKS[2].z + 80, 0.5);
      var atlas = board('.cla-card.cla-atlas', 1180, DECKS[3].z + 80, -0.5);
      var film = board('.cla-card.cla-film', -1180, DECKS[4].z + 80, 0.5);
      // The cabin, the way on, made before her page so the keyboard meets it
      // before the page's own links.
      var hut = kit.door('the-mountain-cabin.html', { art: cabin(560, 760), name: 'On up to David’s cabin', no: 'the summit', label: 'cla-walk-way', cls: 'cla-walk-cabin',
                                                      x: 760, z: END - 330, w: 560, h: 760, turn: -0.6 });
      decor.push(hut);
      var leaf = kit.item(page, { x: 0, z: END, w: sw, h: sh, cls: 'cla-walk-page' });

      var title = function (n) { return (LAYERS[n] || [''])[0]; };
      var onto = function (it, sel) { return { focus: function (o) { var b = it.el.querySelector(sel); if (b) b.focus(o); } }; };
      var stops = [
        kit.stop({ name: 'at the top of the rope ladder, on the first layer of cloud, ' + title(0) + ', the layers stepping up ahead to the summit', spot: { x: 0, z: 0 } }),
        kit.stop({ name: 'on the second layer, ' + title(1) + ', at the six stories in the book’s own order', spot: kit.front(stories, F * 1.4), link: onto(stories, 'a') }, stories),
        kit.stop({ name: 'on the third layer, ' + title(2) + ', at why the book belongs on this street', spot: kit.front(reading, F * 1.4) }, reading),
        kit.stop({ name: 'on the fourth layer, ' + title(3) + ', at the atlas of clouds: a cloud study in oils and photographs of real skies', spot: kit.front(atlas, F * 1.4), link: onto(atlas, 'a') }, atlas),
        kit.stop({ name: 'on the fifth layer, ' + title(4) + ', at the film’s trailers and its music, each saying how long it runs', spot: kit.front(film, F * 1.4), link: onto(film, 'button.facade') }, film),
        kit.stop({ name: 'on the sixth layer, ' + title(5) + ', the last before the summit, a small cloud beside you to sink into', spot: { x: 0, z: DECKS[5].z } }),
        kit.stop({ name: 'on the summit, at the door of David Gray-Hammond’s cabin, one window lit: the way on', spot: kit.front(hut, F * 1.2), link: hut.link }, hut),
        kit.stop({ name: 'on the summit, under the peak, at her own page', spot: { x: 0, z: END - F }, link: page }, leaf)
      ];

      return {
        cls: 'cla-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'Her own page stands on the summit, under the peak, where the gold way ends.',
        // You keep to the cloud: the layers' width, and the summit.
        bounds: function () { return { x: [-640, 640], z: [0, END - F * 0.6] }; },
        ground: function (g, from, to) {
          var rr = seeded(47), i;
          var sky2 = kit.ink('--cla-sky-2'), sky = kit.ink('--cla-sky'), cloud = kit.ink('--cla-cloud'), under = kit.ink('--cla-under'),
              sun = kit.ink('--cla-sun'), rock = kit.ink('--cla-rock');
          kit.quad(g, -8000, 8000, from, to, sky2);
          // No floor: far below and round about, only more cloud, small.
          for (i = 0; i < 180; i++) kit.oval(g, -5200 + rr() * 10400, -700 + rr() * 6000, 60 + rr() * 150, 22 + rr() * 50, i % 3 ? sky : under, i % 3 ? 0.9 : 0.35);
          // The summit: rock under snow.
          kit.oval(g, 0, END - 140, 1180, 560, rock);
          kit.oval(g, 0, END - 110, 1060, 470, under);
          kit.oval(g, 0, END - 90, 1020, 440, cloud);
          // The six layers: each cloud's shade showing along its near edge.
          DECKS.forEach(function (d) {
            kit.oval(g, d.x, d.z - 34, 800, 372, under);
            kit.oval(g, d.x, d.z, 780, 350, cloud);
            for (var k = 0; k < 7; k++) {
              var a = k / 7 * 6.283 + rr();
              kit.oval(g, d.x + Math.cos(a) * 720, d.z + Math.sin(a) * 300 - 20, 170, 84, under);
              kit.oval(g, d.x + Math.cos(a) * 720, d.z + Math.sin(a) * 300, 160, 76, cloud);
            }
          });
          // The gold way up the middle, a dot at a time.
          var way = [[0, 40]].concat(DECKS.map(function (d) { return [d.x * 0.4, d.z]; })).concat([[0, END - 420]]);
          for (i = 0; i < way.length - 1; i++) {
            for (var q = 0; q < 9; q++) {
              var u = q / 9;
              kit.oval(g, way[i][0] + (way[i + 1][0] - way[i][0]) * u, way[i][1] + (way[i + 1][1] - way[i][1]) * u, 20, 11, sun);
            }
          }
        }
      };
    }
  };
})();
