/* =============================================================================
   The Left Hand of Darkness, walked into on Paper Street. Helen Edgar's asks,
   2026-12-16: "Create a new room ABOUT URSULA LE GUIN AND LEFT HAND DARKNESS",
   "CONNECT FROM RYANS ROOM TO MY FAERY YURT", and then "build it in 3D on Cel
   Street and Paper Street".

   IT IS HELEN EDGAR'S ROOM AND HER WORLD (§162), and this is OURS: a drawing of
   her room in card for Paper Street, in the colours her room declares and
   nothing else, which changes nothing on her page and is hers to keep or send
   back, as Cel Street's crossing is. You come out of her yurt into the night,
   onto a sheet of ice, and walk towards the day. THE WORLD IS THE TWO HANDS:
   the near half of the walk is night, stars and a pale moon over it, and the
   far half is daylight, with a dark disc in its sky, so each half holds a
   spot of the other as her page does. The ground changes once, at a small
   dark tent with a sledge beside it, and never blends. Two sets of tracks run
   side by side the whole way, and nobody is drawn.

   NO LINE OF THE NOVEL IS ANYWHERE IN THIS ROOM, the line its title comes
   from included: it is Ursula K. Le Guin's and in copyright.

   SEVEN PARTS OF HER PAGE ARE LIFTED OFF IT onto boards beside the tracks, in
   the order you meet them walking from the dark to the light, so a film says
   how long it runs before the press and plays here as it does there, and
   every photograph keeps its credit. A long board scrolls in a frame of its
   own. At the light end her own page stands on the ice, and beside it a cabin
   on wheels is the way on to Ryan Boren's Solarpunk Hermitage, whose
   favourite book this is.

   NOTHING MOVES: her page's stars come and go at MAX GLITTER, and here they
   are drawn and still at every setting. Every colour is one her room
   declares, by name (the way back is drawn in her yurt's own). It keeps
   nothing, sends nothing and asks for nothing; her page arrives through Paper
   Street's screen(). tools/make-paper-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';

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
  // A line of far hills along the foot of a piece of sky.
  function hills(s, r, w, h, ink, edge) {
    var d = 'M0 ' + h + ' V' + n1(h * 0.82), x = 0;
    while (x < w) { var step = 260 + r() * 420; d += ' Q' + n1(x + step / 2) + ' ' + n1(h * (0.6 + r() * 0.16)) + ' ' + n1(x + step) + ' ' + n1(h * (0.8 + r() * 0.06)); x += step; }
    put(s, 'path', { d: d + ' V' + h + ' Z', fill: ink, stroke: edge || 'none', 'stroke-width': edge ? 4 : 0 });
  }

  // Far off, ahead: the day. A pale sky with a dark disc in it, and hills.
  function far(w, h, r) {
    var s = svg(w, h);
    put(s, 'rect', { width: w, height: h, fill: 'var(--lhd-sky)' });
    put(s, 'circle', { cx: w * 0.36, cy: h * 0.34, r: 190, fill: 'var(--lhd-night)' });
    hills(s, r, w, h, 'var(--lhd-shade)');
    return s;
  }
  // Either side: the sky in its two halves, with one curved line between
  // them. `flip` says which end of the card the night is at.
  function side(w, h, r, flip) {
    var s = svg(w, h), i, stars = '';
    var X = function (f) { return n1(flip ? w - w * f : w * f); }, Y = function (f) { return n1(h * f); };
    put(s, 'rect', { width: w, height: h, fill: 'var(--lhd-sky)' });
    put(s, 'path', { fill: 'var(--lhd-night)', d: 'M' + X(0) + ' 0 H' + X(0.5) + ' C' + X(0.6) + ' ' + Y(0.2) + ' ' + X(0.62) + ' ' + Y(0.42) + ' ' + X(0.5) + ' ' + Y(0.55) +
      ' C' + X(0.38) + ' ' + Y(0.68) + ' ' + X(0.4) + ' ' + Y(0.88) + ' ' + X(0.5) + ' ' + h + ' H' + X(0) + ' Z' });
    for (i = 0; i < 90; i++) { var sx = r() * 0.44; stars += dot(flip ? w - w * sx : w * sx, r() * h * 0.7, 2 + r() * 4); }
    put(s, 'path', { d: stars, fill: 'var(--lhd-frost)', 'fill-opacity': '0.8' });
    put(s, 'circle', { cx: X(0.22), cy: h * 0.26, r: 120, fill: 'var(--lhd-snow)' });
    put(s, 'circle', { cx: X(0.78), cy: h * 0.26, r: 120, fill: 'var(--lhd-night)' });
    put(s, 'path', { fill: 'var(--lhd-night-2)', stroke: 'var(--lhd-line)', 'stroke-width': 4,
      d: 'M' + X(0) + ' ' + h + ' V' + Y(0.84) + ' Q' + X(0.12) + ' ' + Y(0.66) + ' ' + X(0.25) + ' ' + Y(0.82) + ' Q' + X(0.36) + ' ' + Y(0.92) + ' ' + X(0.44) + ' ' + Y(0.86) + ' V' + h + ' Z' });
    put(s, 'path', { fill: 'var(--lhd-shade)',
      d: 'M' + X(0.5) + ' ' + h + ' V' + Y(0.86) + ' Q' + X(0.64) + ' ' + Y(0.68) + ' ' + X(0.78) + ' ' + Y(0.83) + ' Q' + X(0.9) + ' ' + Y(0.92) + ' ' + X(1) + ' ' + Y(0.8) + ' V' + h + ' Z' });
    return s;
  }
  // A small sign on a post, in the night's own ink so it reads in both halves.
  function post(w, h, name, sub) {
    var s = svg(w, h), k = w / 460;
    put(s, 'rect', { x: w / 2 - 7 * k, y: 150 * k, width: 14 * k, height: h - 150 * k, fill: 'var(--lhd-ink-2)' });
    put(s, 'rect', { x: 6, y: 6, width: w - 12, height: 150 * k, rx: 18 * k, fill: 'var(--lhd-night)', stroke: 'var(--lhd-frost)', 'stroke-width': 4 });
    var t = put(s, 'text', { x: w / 2, y: 70 * k, 'text-anchor': 'middle', 'font-family': '"Forum", Georgia, serif', 'font-size': 44 * k, fill: 'var(--lhd-snow)' });
    t.textContent = name;
    var u = put(s, 'text', { x: w / 2, y: 118 * k, 'text-anchor': 'middle', 'font-family': '"Golos Text", sans-serif', 'font-size': 22 * k, fill: 'var(--lhd-frost)' });
    u.textContent = sub;
    return s;
  }
  // The tent, where the dark meets the light: dark, with the stove's glow in
  // its doorway.
  function tent(w, h) {
    var s = svg(w, h);
    put(s, 'ellipse', { cx: w / 2, cy: h - 30, rx: w * 0.46, ry: 40, fill: 'var(--lhd-stove)', 'fill-opacity': '0.1' });
    put(s, 'path', { d: 'M20 ' + (h - 10) + ' L' + w / 2 + ' 20 L' + (w - 20) + ' ' + (h - 10) + ' Z', fill: 'var(--lhd-night)', stroke: 'var(--lhd-ink)', 'stroke-width': 6, 'stroke-linejoin': 'round' });
    put(s, 'path', { d: 'M' + (w / 2 - 44) + ' ' + (h - 10) + ' L' + w / 2 + ' ' + (h - 170) + ' L' + (w / 2 + 44) + ' ' + (h - 10) + ' Z', fill: 'var(--lhd-stove)' });
    return s;
  }
  // The sledge: two runners turned up at the front, a bed, a lashed load.
  function sledge(w, h) {
    var s = svg(w, h);
    put(s, 'path', { fill: 'none', stroke: 'var(--lhd-ink)', 'stroke-width': 12, 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
      d: 'M40 ' + (h - 20) + ' Q14 ' + (h - 20) + ' 10 ' + (h - 70) + ' M40 ' + (h - 20) + ' H' + (w - 20) + ' M90 ' + (h - 20) + ' V' + (h - 70) + ' M' + (w - 80) + ' ' + (h - 20) + ' V' + (h - 70) + ' M60 ' + (h - 70) + ' H' + (w - 40) });
    put(s, 'rect', { x: 100, y: h - 150, width: w - 210, height: 80, rx: 14, fill: 'var(--lhd-shade)', stroke: 'var(--lhd-ink)', 'stroke-width': 6 });
    put(s, 'path', { fill: 'none', stroke: 'var(--lhd-ink)', 'stroke-width': 6, d: 'M' + (w * 0.4) + ' ' + (h - 150) + ' V' + (h - 70) + ' M' + (w * 0.62) + ' ' + (h - 150) + ' V' + (h - 70) });
    return s;
  }
  // The cabin on wheels at the light end, the way on: pale boards, a panel
  // on its roof, a door, a lit window, three sunflowers, and a board over
  // the door for where it goes.
  function cabin(w, h) {
    var s = svg(w, h), top = 250, i;
    put(s, 'path', { d: 'M20 ' + (top + 10) + ' L90 ' + (top - 90) + ' H' + (w - 60) + ' L' + (w - 20) + ' ' + (top + 10) + ' Z', fill: 'var(--lhd-ink-2)' });
    put(s, 'path', { d: 'M130 ' + (top - 20) + ' L160 ' + (top - 76) + ' H' + (w - 120) + ' L' + (w - 100) + ' ' + (top - 20) + ' Z', fill: 'var(--lhd-ink)' });
    put(s, 'rect', { x: 40, y: top, width: w - 80, height: h - top - 90, fill: 'var(--lhd-ice)', stroke: 'var(--lhd-ink)', 'stroke-width': 6 });
    put(s, 'rect', { x: 70, y: top + 26, width: w - 140, height: 130, rx: 12, fill: 'var(--lhd-night)', stroke: 'var(--lhd-frost)', 'stroke-width': 3 });
    put(s, 'rect', { x: 86, y: h - 390, width: 170, height: 300, fill: 'var(--lhd-deep)', stroke: 'var(--lhd-ink)', 'stroke-width': 5 });
    put(s, 'circle', { cx: 232, cy: h - 240, r: 8, fill: 'var(--lhd-stove)' });
    put(s, 'rect', { x: w - 250, y: h - 370, width: 150, height: 140, fill: 'var(--lhd-stove)', stroke: 'var(--lhd-ink)', 'stroke-width': 8 });
    for (i = 0; i < 2; i++) {
      put(s, 'circle', { cx: 130 + i * (w - 260), cy: h - 60, r: 56, fill: 'var(--lhd-ink)' });
      put(s, 'circle', { cx: 130 + i * (w - 260), cy: h - 60, r: 18, fill: 'var(--lhd-shade)' });
    }
    return s;
  }
  function flower(w, h) {
    var s = svg(w, h);
    put(s, 'rect', { x: w / 2 - 5, y: w / 2, width: 10, height: h - w / 2, fill: 'var(--lhd-ink)' });
    put(s, 'circle', { cx: w / 2, cy: w / 2, r: w * 0.44, fill: 'var(--lhd-stove)', stroke: 'var(--lhd-ink)', 'stroke-width': 5 });
    put(s, 'circle', { cx: w / 2, cy: w / 2, r: w * 0.18, fill: 'var(--lhd-ink)' });
    return s;
  }
  // Behind you: her yurt's doorway in the dark, candlelight in it, drawn in
  // her yurt's own colours.
  function wayBack(w, h) {
    var s = svg(w, h), cx = w / 2;
    put(s, 'path', { d: 'M10 ' + h + ' V' + (h * 0.46) + ' Q' + cx + ' ' + (-h * 0.08) + ' ' + (w - 10) + ' ' + (h * 0.46) + ' V' + h + ' Z', fill: 'var(--canvas-2)' });
    put(s, 'path', { d: 'M10 ' + (h * 0.46) + ' H' + (w - 10), stroke: 'var(--timber)', 'stroke-width': 14, fill: 'none' });
    put(s, 'ellipse', { cx: cx, cy: h - 30, rx: 230, ry: 60, fill: 'var(--candle)', 'fill-opacity': '0.12' });
    put(s, 'path', { d: 'M' + (cx - 100) + ' ' + h + ' V' + (h - 330) + ' Q' + cx + ' ' + (h - 420) + ' ' + (cx + 100) + ' ' + (h - 330) + ' V' + h + ' Z', fill: 'var(--candle)', stroke: 'var(--timber)', 'stroke-width': 20 });
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['the-left-hand-of-darkness.html'] = {
    prefix: 'lhd-walk',
    from: 'faery-yurt.html',
    build: function (kit) {
      var r = seeded(1969);
      var F = kit.F;
      var sw = Math.min(kit.W - 24, 940), sh = kit.H - 24;
      var eye = sh / 2;
      var END = 4200;                             // her page, at the light end
      var MID = 1900;                             // where the dark meets the light
      var decor = [];

      // Far off, the day; either side, the sky in its two halves.
      // (Paper Street draws nothing further off than fifteen times its focal
      // length, so the far card stands as far back as that allows.)
      var BACK = END + Math.min(1500, Math.max(360, F * 13.5 - END));
      decor.push(kit.item(far(9000, 3000, r), { x: 0, z: BACK, w: 9000, h: 3000 }));
      decor.push(kit.item(side(6400, 2600, r, false), { x: -2700, z: MID, w: 6400, h: 2600, turn: kit.LEFT }));
      decor.push(kit.item(side(6400, 2600, r, true), { x: 2700, z: MID, w: 6400, h: 2600, turn: kit.RIGHT }));
      decor.push(kit.item(wayBack(700, 760), { x: 0, z: -340, w: 700, h: 760, turn: Math.PI }));

      // The tent and the sledge, on the line.
      var camp = kit.item(tent(520, 420), { x: 520, z: MID + 60, w: 520, h: 420, turn: -0.3 });
      decor.push(camp);
      decor.push(kit.item(sledge(420, 190), { x: 150, z: MID - 150, w: 420, h: 190, turn: 0.5 }));
      decor.push(kit.item(post(420, 520, 'The crossing', 'where the dark meets the light'), { x: 900, z: MID + 140, w: 420, h: 520, turn: -0.45 }));

      // Her page, and the seven boards lifted off it, dark to light.
      var page = kit.screen(kit.page, 'Helen’s The Left Hand of Darkness’s own page, on the ice at the light end');
      var BW = 780;
      var board = function (sel, side2, z) {
        return kit.lift(page, sel, { x: side2 * 1180, y: 110, z: z, w: BW, turn: -side2 * 0.5, cls: 'lhd-walk-board' });
      };
      var voice = board('.lhd-card.lhd-voice', -1, 420);
      var reading = board('.lhd-card.lhd-reading', 1, 880);
      var he = board('.lhd-card.lhd-he', -1, 1340);
      var crossing = board('.lhd-card.lhd-spot--dark', -1, MID + 120);
      var ice = board('.lhd-card.lhd-ice', 1, 2560);
      var book = board('.lhd-card.lhd-book', -1, 3020);
      var author = board('.lhd-card.lhd-author', 1, 3480);
      var world = board('.lhd-card.lhd-world', -1, 3480);
      // The cabin, the way on, made before her page so the keyboard meets it
      // before the page's own links.
      var hut = kit.door('solarpunk-hermitage.html', { art: cabin(600, 760), name: 'On to Ryan’s hermitage', no: 'the light end', label: 'lhd-walk-way', cls: 'lhd-walk-cabin',
                                                       x: 820, z: END - 330, w: 600, h: 760, turn: -0.6 });
      decor.push(hut);
      [0, 1, 2].forEach(function (k) {
        decor.push(kit.item(flower(110, 420 + k * 50), { x: 400 + k * 80, z: END - 520 - k * 40, w: 110, h: 420 + k * 50, turn: -0.4 }));
      });
      var leaf = kit.item(page, { x: 0, z: END, w: sw, h: sh, cls: 'lhd-walk-page' });

      var onto = function (it, sel) { return { focus: function (o) { var b = it.el.querySelector(sel); if (b) b.focus(o); } }; };
      var stops = [
        kit.stop({ name: 'outside the yurt in the dark, on the ice, two sets of tracks leading away towards the day', spot: { x: 0, z: 0 } }),
        kit.stop({ name: 'in the dark half, at Le Guin in her own voice, each film saying how long it runs', spot: kit.front(voice, F * 1.4), link: onto(voice, 'button.facade') }, voice),
        kit.stop({ name: 'in the dark half, at why the book belongs on this street', spot: kit.front(reading, F * 1.4), link: onto(reading, 'a') }, reading),
        kit.stop({ name: 'in the dark half, at why everybody in the book is called he, and how its author thought again', spot: kit.front(he, F * 1.4), link: onto(he, 'a') }, he),
        kit.stop({ name: 'at the tent and the sledge, where the dark meets the light', spot: kit.front(camp, F * 1.3) }, camp),
        kit.stop({ name: 'on the line, at the crossing: two people, one sledge, eighty days over the ice', spot: kit.front(crossing, F * 1.4), link: onto(crossing, 'a') }, crossing),
        kit.stop({ name: 'in the light half, at photographs of real ice, each credited under itself', spot: kit.front(ice, F * 1.4), link: onto(ice, 'a') }, ice),
        kit.stop({ name: 'in the light half, at what the book is', spot: kit.front(book, F * 1.4), link: onto(book, 'a') }, book),
        kit.stop({ name: 'in the light half, at who Ursula K. Le Guin was', spot: kit.front(author, F * 1.4), link: onto(author, 'a') }, author),
        kit.stop({ name: 'in the light half, at the worlds round Gethen: the Ekumen, the ansible and its two religions', spot: kit.front(world, F * 1.4), link: onto(world, 'a') }, world),
        kit.stop({ name: 'at the door of a cabin on wheels in full daylight, sunflowers beside it: the way on to Ryan’s Solarpunk Hermitage', spot: kit.front(hut, F * 1.2), link: hut.link }, hut),
        kit.stop({ name: 'at the light end, at her own page', spot: { x: 0, z: END - F }, link: page }, leaf)
      ];

      return {
        cls: 'lhd-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'Its own page stands on the ice at the light end, where the tracks stop.',
        // You keep to the ice between the boards.
        bounds: function () { return { x: [-640, 640], z: [0, END - F * 0.6] }; },
        ground: function (g, from, to) {
          var rr = seeded(47), i;
          var night = kit.ink('--lhd-night'), sky = kit.ink('--lhd-sky'), drift = kit.ink('--lhd-drift'), shade = kit.ink('--lhd-shade'), ink2 = kit.ink('--lhd-ink-2');
          // Past the ice, each half's own sky; the ground changes once.
          kit.quad(g, -8000, 8000, from, MID, night);
          kit.quad(g, -8000, 8000, MID, to, sky);
          kit.quad(g, -2600, 2600, from, to, drift);
          // Ridges the wind has carved, and the line between the halves.
          for (i = 0; i < 70; i++) kit.oval(g, -2400 + rr() * 4800, -300 + rr() * (END + 600), 90 + rr() * 160, 10 + rr() * 16, shade, 0.5);
          kit.quad(g, -2600, 2600, MID - 5, MID + 5, shade);
          // The two sets of tracks, side by side.
          [-70, 70].forEach(function (tx) {
            [-14, 14].forEach(function (off) {
              for (var q = 0; q < 80; q++) {
                var tz = 30 + q * 52;
                if (tz > END - 380) break;
                kit.oval(g, tx + off + Math.sin(tz * 0.004) * 18, tz, 5, 16, ink2);
              }
            });
          });
        }
      };
    }
  };
})();
