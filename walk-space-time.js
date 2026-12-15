/* =============================================================================
   Space Time, walked into on Paper Street. Helen Edgar's ask, 2026-12-15:
   "Yes, Paper Street", once the room stood on Cel Street.

   IT IS HELEN EDGAR'S ROOM AND HER WORLD (§160), and this is OURS: a drawing of
   her room in card for Paper Street, in the colours her room declares and
   nothing else, which changes nothing on her page and is hers to keep or send
   back, as Cel Street's deck is. You come through the round window of old
   light from her yurt onto a round deck floating in a deep field. THE WORLD IS
   OLD LIGHT, and a colour is an age: the far galaxies are ember red, the ones
   between are topaz, the near spirals are blue-white, and nothing here is lit
   by a lamp. A path of stones runs down the middle of the deck from the Moon
   out to the deep field, each in the colour of its distance; the deck's three
   rings are the same three ages, near at the middle and far at the rim. Her
   own page stands at the far side with one near spiral galaxy over it.

   THE MUSIC, THE FILMS, THE PICTURES AND THE RESEARCH ARE HER PAGE'S OWN,
   lifted off it onto four boards round the deck, so a film says how long it
   runs before the press and plays here as it does there, every picture keeps
   its credit, and every line of research keeps its link. A long board scrolls
   in a frame of its own. Nobody is drawn, and no photograph is used as
   anything but itself.

   NOTHING MOVES: her page's stars twinkle at MAX GLITTER, and here they are
   drawn and still at every setting. Every colour is one her room declares, by
   name (the way back is drawn in her yurt's own). It keeps nothing, sends
   nothing and asks for nothing; her page arrives through Paper Street's
   screen(). tools/make-paper-street.py holds each of those.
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

  // A four-pointed star.
  function sparkle(x, y, r) {
    var t = r * 0.24;
    return 'M' + n1(x) + ' ' + n1(y - r) + ' L' + n1(x + t) + ' ' + n1(y - t) + ' L' + n1(x + r) + ' ' + n1(y) + ' L' + n1(x + t) + ' ' + n1(y + t) +
      ' L' + n1(x) + ' ' + n1(y + r) + ' L' + n1(x - t) + ' ' + n1(y + t) + ' L' + n1(x - r) + ' ' + n1(y) + ' L' + n1(x - t) + ' ' + n1(y - t) + ' Z ';
  }
  // A round dot, as part of a path, so a thousand of them are one element.
  function dot(x, y, r) {
    return 'M' + n1(x - r) + ' ' + n1(y) + ' a' + n1(r) + ' ' + n1(r) + ' 0 1 0 ' + n1(r * 2) + ' 0 a' + n1(r) + ' ' + n1(r) + ' 0 1 0 ' + n1(-r * 2) + ' 0 Z ';
  }
  // A far galaxy seen at a lean: an oval, its points worked out here, so
  // nothing is turned after it is drawn.
  function leaning(x, y, rx, ry, a) {
    var c = Math.cos(a), s = Math.sin(a), d = '';
    for (var i = 0; i < 12; i++) {
      var t = i / 12 * 6.2832, px = Math.cos(t) * rx, py = Math.sin(t) * ry;
      d += (i ? 'L' : 'M') + n1(x + px * c - py * s) + ' ' + n1(y + px * s + py * c) + ' ';
    }
    return d + 'Z ';
  }
  // A near spiral galaxy, face on and a little flattened: a soft halo, two
  // arms of blue-white dots winding out, and a pale core.
  function spiral(s, r, x, y, R, lean, dots) {
    var c = Math.cos(lean), sn = Math.sin(lean), d = '', fine = '', i;
    put(s, 'path', { d: leaning(x, y, R * 1.05, R * 0.5, lean), fill: 'var(--spt-near)', 'fill-opacity': '0.07' });
    for (i = 0; i < dots; i++) {
      var arm = i % 2, t = 0.5 + r() * 8.2, rad = R * t / 8.7 + (r() - 0.5) * R * 0.09;
      var a = t + arm * Math.PI + (r() - 0.5) * 0.3;
      var px = Math.cos(a) * rad, py = Math.sin(a) * rad * 0.46;
      var gx = x + px * c - py * sn, gy = y + px * sn + py * c;
      if (i % 4) d += dot(gx, gy, R * (0.008 + r() * 0.016)); else fine += dot(gx, gy, R * (0.004 + r() * 0.006));
    }
    put(s, 'path', { d: d, fill: 'var(--spt-near)', 'fill-opacity': '0.9' });
    put(s, 'path', { d: fine, fill: 'var(--spt-ink)', 'fill-opacity': '0.85' });
    put(s, 'path', { d: leaning(x, y, R * 0.2, R * 0.11, lean), fill: 'var(--spt-near)', 'fill-opacity': '0.5' });
    put(s, 'path', { d: leaning(x, y, R * 0.1, R * 0.06, lean), fill: 'var(--spt-ink)' });
  }
  // A handful of far galaxies, ember red, and the topaz ones between.
  function scatter(s, r, w, h, far, mid, top) {
    var d = '', m = '', i;
    for (i = 0; i < far; i++) d += leaning(r() * w, top + r() * (h - top), 7 + r() * 22, 3 + r() * 7, r() * 3.14);
    for (i = 0; i < mid; i++) m += leaning(r() * w, top + r() * (h - top), 14 + r() * 30, 5 + r() * 11, r() * 3.14);
    put(s, 'path', { d: d, fill: 'var(--spt-far)', 'fill-opacity': '0.85' });
    put(s, 'path', { d: m, fill: 'var(--spt-mid)', 'fill-opacity': '0.9' });
  }
  // A pillar of dust standing in the field, darker than what is behind it,
  // with one new star at its head.
  function pillar(s, r, x, base, w, h) {
    var d = 'M' + n1(x - w / 2) + ' ' + base, y = base, k;
    for (k = 0; k < 7; k++) { y -= h / 7; d += ' Q' + n1(x - w * (0.62 - k * 0.05) + r() * 30) + ' ' + n1(y + h / 14) + ' ' + n1(x - w * (0.42 - k * 0.05)) + ' ' + n1(y); }
    d += ' Q' + n1(x) + ' ' + n1(y - h * 0.12) + ' ' + n1(x + w * 0.12) + ' ' + n1(y);
    for (k = 6; k >= 0; k--) { y += h / 7; d += ' Q' + n1(x + w * (0.6 - k * 0.05) - r() * 30) + ' ' + n1(y - h / 14) + ' ' + n1(x + w * (0.5 - k * 0.04)) + ' ' + n1(y); }
    put(s, 'path', { d: d + ' Z', fill: 'var(--spt-panel)', stroke: 'var(--spt-line)', 'stroke-width': 5, 'stroke-linejoin': 'round' });
    put(s, 'path', { d: sparkle(x - w * 0.06, base - h - 60, 34), fill: 'var(--spt-near)' });
    put(s, 'circle', { cx: x - w * 0.06, cy: base - h - 60, r: 90, fill: 'var(--spt-near)', 'fill-opacity': '0.08' });
  }

  // Far off: the deep field. Red galaxies in their thousands, a pale cluster
  // with red arcs bent round it, a few stars in front of all of it.
  function field(w, h, r) {
    var s = svg(w, h), i;
    scatter(s, r, w, h, 620, 90, 0);
    var cx = w * 0.5, cy = h * 0.3, pale = '';
    for (i = 0; i < 9; i++) pale += leaning(cx + (r() - 0.5) * 360, cy + (r() - 0.5) * 220, 26 + r() * 40, 18 + r() * 22, r() * 3.14);
    put(s, 'circle', { cx: cx, cy: cy, r: 520, fill: 'var(--spt-ink)', 'fill-opacity': '0.04' });
    put(s, 'path', { d: pale, fill: 'var(--spt-ink)', 'fill-opacity': '0.85' });
    for (i = 0; i < 9; i++) {
      var a = r() * 6.283, rad = 300 + r() * 320, sweep = 0.22 + r() * 0.3;
      put(s, 'path', { fill: 'none', stroke: 'var(--spt-far)', 'stroke-width': 7 + r() * 6, 'stroke-linecap': 'round',
        d: 'M' + n1(cx + Math.cos(a) * rad) + ' ' + n1(cy + Math.sin(a) * rad) + ' A' + n1(rad) + ' ' + n1(rad) + ' 0 0 1 ' +
           n1(cx + Math.cos(a + sweep) * rad) + ' ' + n1(cy + Math.sin(a + sweep) * rad) });
    }
    var stars = '', points = '';
    for (i = 0; i < 150; i++) stars += dot(r() * w, r() * h * 0.9, 2 + r() * 4);
    for (i = 0; i < 16; i++) points += sparkle(r() * w, r() * h * 0.7, 18 + r() * 22);
    put(s, 'path', { d: stars, fill: 'var(--spt-ink)', 'fill-opacity': '0.8' });
    put(s, 'path', { d: points, fill: 'var(--spt-ink)' });
    return s;
  }
  // Either side: nearer sky. Dust standing in it, the topaz galaxies, and the
  // near spirals, blue-white.
  function side(w, h, r, spirals) {
    var s = svg(w, h), i;
    scatter(s, r, w, h * 0.95, 150, 70, 0);
    [[0.2, 620, 1300], [0.56, 520, 1050], [0.84, 700, 1500]].forEach(function (p) { pillar(s, r, w * p[0], h, p[1], p[2] + r() * 200); });
    spirals.forEach(function (g) { spiral(s, r, w * g[0], h * g[1], g[2], g[3], 150); });
    var stars = '';
    for (i = 0; i < 60; i++) stars += dot(r() * w, r() * h * 0.8, 2 + r() * 4);
    put(s, 'path', { d: stars, fill: 'var(--spt-ink)', 'fill-opacity': '0.8' });
    return s;
  }
  // Over her page: the one near galaxy, large.
  function overhead(w, h, r) {
    var s = svg(w, h);
    put(s, 'circle', { cx: w / 2, cy: 560, r: 640, fill: 'var(--spt-near)', 'fill-opacity': '0.05' });
    spiral(s, r, w / 2, 560, 760, -0.32, 560);
    return s;
  }
  // The telescope: a tripod and a tube tipped up at the near galaxy.
  function scope(w, h) {
    var s = svg(w, h), hx = w * 0.5, hy = h * 0.5;
    put(s, 'path', { fill: 'none', stroke: 'var(--spt-line)', 'stroke-width': 14, 'stroke-linecap': 'round',
      d: 'M' + hx + ' ' + hy + ' L' + (hx - 150) + ' ' + (h - 8) + ' M' + hx + ' ' + hy + ' L' + (hx + 150) + ' ' + (h - 8) + ' M' + hx + ' ' + hy + ' L' + (hx + 10) + ' ' + (h - 4) });
    put(s, 'path', { fill: 'none', stroke: 'var(--spt-ink-2)', 'stroke-width': 58, 'stroke-linecap': 'butt', d: 'M' + (hx - 170) + ' ' + (hy + 130) + ' L' + (hx + 190) + ' ' + (hy - 190) });
    put(s, 'path', { fill: 'none', stroke: 'var(--spt-mid)', 'stroke-width': 62, 'stroke-linecap': 'butt', 'stroke-dasharray': '16 150',
      d: 'M' + (hx - 160) + ' ' + (hy + 121) + ' L' + (hx + 190) + ' ' + (hy - 190) });
    put(s, 'path', { fill: 'none', stroke: 'var(--spt-near)', 'stroke-width': 70, 'stroke-linecap': 'butt', d: 'M' + (hx + 180) + ' ' + (hy - 181) + ' L' + (hx + 196) + ' ' + (hy - 195) });
    put(s, 'path', { fill: 'none', stroke: 'var(--spt-line)', 'stroke-width': 26, 'stroke-linecap': 'round', d: 'M' + (hx - 170) + ' ' + (hy + 130) + ' L' + (hx - 212) + ' ' + (hy + 168) });
    put(s, 'circle', { cx: hx, cy: hy, r: 22, fill: 'var(--spt-line)' });
    return s;
  }
  // A beanbag to lie back in and look up.
  function beanbag(w, h) {
    var s = svg(w, h);
    put(s, 'path', { fill: 'var(--spt-panel)', stroke: 'var(--spt-line)', 'stroke-width': 6, 'stroke-linejoin': 'round',
      d: 'M' + w * 0.06 + ' ' + (h - 6) + ' Q' + w * -0.02 + ' ' + h * 0.5 + ' ' + w * 0.24 + ' ' + h * 0.26 + ' Q' + w * 0.5 + ' ' + h * 0.02 + ' ' + w * 0.74 + ' ' + h * 0.2 +
         ' Q' + w * 1.03 + ' ' + h * 0.5 + ' ' + w * 0.94 + ' ' + (h - 6) + ' Z' });
    put(s, 'path', { fill: 'none', stroke: 'var(--spt-line)', 'stroke-width': 5, 'stroke-linecap': 'round',
      d: 'M' + w * 0.3 + ' ' + h * 0.46 + ' Q' + w * 0.5 + ' ' + h * 0.66 + ' ' + w * 0.72 + ' ' + h * 0.44 });
    return s;
  }
  // Behind you: the round window back into her yurt, its candlelight in the
  // glass, drawn in her yurt's own colours.
  function wayBack(w, h) {
    var s = svg(w, h), cx = w / 2, cy = h * 0.5, R = w * 0.42;
    put(s, 'circle', { cx: cx, cy: cy, r: R + 60, fill: 'var(--candle)', 'fill-opacity': '0.07' });
    put(s, 'circle', { cx: cx, cy: cy, r: R, fill: 'var(--hearth)', stroke: 'var(--timber)', 'stroke-width': 34 });
    put(s, 'circle', { cx: cx, cy: cy + R * 0.2, r: R * 0.66, fill: 'var(--candle)', 'fill-opacity': '0.16' });
    put(s, 'circle', { cx: cx, cy: cy + R * 0.3, r: R * 0.34, fill: 'var(--candle)', 'fill-opacity': '0.3' });
    put(s, 'path', { fill: 'none', stroke: 'var(--timber)', 'stroke-width': 12, d: 'M' + cx + ' ' + (cy - R) + ' V' + (cy + R) + ' M' + (cx - R) + ' ' + cy + ' H' + (cx + R) });
    put(s, 'circle', { cx: cx, cy: cy, r: R, fill: 'none', stroke: 'var(--candle)', 'stroke-width': 4 });
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['space-time.html'] = {
    prefix: 'spt-walk',
    from: 'faery-yurt.html',
    build: function (kit) {
      var r = seeded(1310);
      var F = kit.F;
      var sw = Math.min(kit.W - 24, 940), sh = kit.H - 24;
      var eye = sh / 2;
      var CZ = 1750, RX = 1650, RZ = 1950;       // the deck: its middle and its two radii
      var END = 3400;                             // her page, at the far side
      var decor = [];

      // Far off, the deep field; either side, the nearer sky. (Paper Street
      // draws nothing further off than fifteen times its focal length, so the
      // field stands as far back as that allows and no further.)
      var BACK = END + Math.min(1500, Math.max(360, F * 13.5 - END));
      decor.push(kit.item(field(9000, 3400, r), { x: 0, z: BACK, w: 9000, h: 3400 }));
      decor.push(kit.item(side(5200, 2600, r, [[0.3, 0.2, 250, 0.5], [0.62, 0.34, 190, -0.4], [0.86, 0.16, 280, 0.2]]),
        { x: -2500, z: CZ, w: 5200, h: 2600, turn: kit.LEFT }));
      decor.push(kit.item(side(5200, 2600, r, [[0.16, 0.18, 270, -0.3], [0.44, 0.36, 200, 0.6], [0.74, 0.2, 240, -0.1]]),
        { x: 2500, z: CZ, w: 5200, h: 2600, turn: kit.RIGHT }));
      decor.push(kit.item(overhead(2800, sh + 1500, r), { x: 0, z: END + 240, w: 2800, h: sh + 1500 }));
      decor.push(kit.item(wayBack(760, 900), { x: 0, z: -320, w: 760, h: 900, turn: Math.PI }));

      // The telescope and the beanbags, near the window, out of the boards' way.
      var tele = kit.item(scope(520, 660), { x: -860, z: 330, w: 520, h: 660, turn: 0.7 });
      decor.push(tele);
      [[820, 300, -0.6], [560, 150, -0.3], [-520, 130, 0.3]].forEach(function (b) {
        decor.push(kit.item(beanbag(400, 220), { x: b[0], z: b[1], w: 400, h: 220, turn: b[2] }));
      });

      // Her page, and the four boards lifted off it.
      var page = kit.screen(kit.page, 'Helen’s Space Time’s own page, at the far side of the deck');
      var BW = 780;
      var board = function (sel, x, z, turn) {
        return kit.lift(page, sel, { x: x, y: 110, z: z, w: BW, turn: turn, cls: 'spt-walk-board' });
      };
      var music = board('.spt-card.spt-music', -1180, 1500, 0.5);
      var films = board('.spt-card.spt-films', 1180, 1500, -0.5);
      var light = board('.spt-card.spt-light', -1080, 2600, 0.5);
      var facts = board('.spt-card.spt-research', 1080, 2600, -0.5);
      var leaf = kit.item(page, { x: 0, z: END, w: sw, h: sh, cls: 'spt-walk-page' });

      var onto = function (it, sel) { return { focus: function (o) { var b = it.el.querySelector(sel); if (b) b.focus(o); } }; };
      var stops = [
        kit.stop({ name: 'on the deck, just inside the round window, the path of old light running ahead: the Moon’s stone first, its light a second old, then the Sun’s, eight minutes and twenty seconds', spot: { x: 0, z: 0 } }),
        kit.stop({ name: 'part way along the path, at the stones for Proxima Centauri, 4.24 years, and the Orion Nebula, about 1,500 years, both still blue-white', spot: { x: 0, z: 1250 } }),
        kit.stop({ name: 'at the music that moves round you: Helen’s own picks as films, and playlists as sound bars', spot: kit.front(music, F * 1.4), link: onto(music, 'button.facade') }, music),
        kit.stop({ name: 'at the films of deep space, the long slow ones and the short flights', spot: kit.front(films, F * 1.4), link: onto(films, 'button.facade') }, films),
        kit.stop({ name: 'further along the path, at the topaz stones for the Andromeda Galaxy, 2.5 million years, and the Sombrero Galaxy, 30 million years', spot: { x: 0, z: 2150 } }),
        kit.stop({ name: 'at the pictures from the telescopes, each with how old its light is', spot: kit.front(light, F * 1.4), link: onto(light, 'a') }, light),
        kit.stop({ name: 'at the facts and research, each line with where it was read', spot: kit.front(facts, F * 1.4), link: onto(facts, 'a') }, facts),
        kit.stop({ name: 'at the telescope, tipped up at the near galaxy, with beanbags by it to lie back in', spot: kit.front(tele, F * 1.1) }, tele),
        kit.stop({ name: 'at the last stone, ember red, for the deep field, up to 13.1 billion years, with her own page at the far side of the deck and the near galaxy over it', spot: { x: 0, z: END - F }, link: page }, leaf)
      ];

      return {
        cls: 'spt-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'Her own page stands at the far side of the deck, where the path of old light ends.',
        // You keep to the deck, which is round: narrower at the window and at
        // her page, widest across its middle.
        bounds: function (at) {
          var z = at ? at.z : 0, k = 1 - Math.pow((z - CZ) / RZ, 2);
          var half = Math.max(260, RX * Math.sqrt(Math.max(k, 0)) - 320);
          return { x: [-half, half], z: [0, END - F * 0.6] };
        },
        ground: function (g, from, to) {
          var rr = seeded(29), i;
          var deep = kit.ink('--spt-deep'), panel = kit.ink('--spt-panel'), line = kit.ink('--spt-line'),
              near = kit.ink('--spt-near'), mid = kit.ink('--spt-mid'), far = kit.ink('--spt-far'), ink = kit.ink('--spt-ink');
          kit.quad(g, -8000, 8000, from, to, deep);
          // Under the deck and round it, the field goes on: far light, small.
          for (i = 0; i < 260; i++) kit.oval(g, -5000 + rr() * 10000, -600 + rr() * 6400, 14 + rr() * 30, 5 + rr() * 9, i % 7 ? far : mid, 0.7);
          // The deck, its rim, and its three rings: near, between, far.
          kit.oval(g, 0, CZ, RX, RZ, line);
          kit.oval(g, 0, CZ, RX - 34, RZ - 34, panel);
          [[0.92, far], [0.62, mid], [0.32, near]].forEach(function (ring) {
            kit.oval(g, 0, CZ, RX * ring[0], RZ * ring[0], ring[1], 0.5);
            kit.oval(g, 0, CZ, RX * ring[0] - 12, RZ * ring[0] - 12, panel);
          });
          // The path of old light: seven stones, each in the colour of its
          // distance, a pale point at the middle of each.
          [[330, near], [760, near], [1190, near], [1620, near], [2050, mid], [2480, mid], [2910, far]].forEach(function (st) {
            kit.oval(g, 0, st[0], 150, 86, st[1], 0.28);
            kit.oval(g, 0, st[0], 112, 62, st[1], 0.95);
            kit.oval(g, 0, st[0], 22, 13, ink, 0.9);
          });
        }
      };
    }
  };
})();
