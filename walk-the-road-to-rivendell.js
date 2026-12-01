/* =============================================================================
   The Road to Rivendell, walked into on Paper Street. Helen Edgar's ask,
   2026-12-01, of the two things left after the room went up: "do this".

   IT IS HELEN EDGAR'S ROOM AND HER WORLD (§153), and this is OURS: a drawing of
   her valley in card for Paper Street, in the colours her room declares and
   nothing else, which changes nothing on her page and is hers to keep or send
   back, as Cel Street's valley is. You come through the stone arch from her
   yurt onto the last of the road, at dusk. The dotted road runs ahead to a
   narrow bridge with no walls over the river; cliffs stand on both sides with
   firs on them and white falls coming down, WHICH ARE THE LIGHT; far off there
   are two ranges of peaks with snow on them under a sky of stars and one great
   star, and no moon. Over the bridge is the terrace of the house: a pavilion
   on the left with the map standing in it, a loggia on the right with the
   writing desk, trees in autumn gold and russet, lamps on slender posts, and
   at the far end the hall, its arches lit, with her own page standing in its
   great doorway.

   THE MAP AND THE DESK ARE HER PAGE'S OWN, lifted off it, so the map is the
   map and the desk writes Tengwar here as it does there (tengwar.js and
   rivendell.js, which her page loads, are run against the lifted desk). Every
   drawing here is ours, of what the books plainly describe, and is no copy of
   the films' valley or of anybody's painting. Nobody is drawn.

   NOTHING MOVES: her page's stars twinkle and its falls run at MAX GLITTER,
   and here they are drawn and still at every setting. Every colour is one her
   room declares, by name. It keeps nothing, sends nothing and asks for nothing;
   her page arrives through Paper Street's screen(). tools/make-paper-street.py
   holds each of those.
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

  // A four-pointed star.
  function sparkle(x, y, r) {
    var t = r * 0.26;
    return 'M' + x + ' ' + (y - r) + ' L' + (x + t) + ' ' + (y - t) + ' L' + (x + r) + ' ' + y + ' L' + (x + t) + ' ' + (y + t) +
      ' L' + x + ' ' + (y + r) + ' L' + (x - t) + ' ' + (y + t) + ' L' + (x - r) + ' ' + y + ' L' + (x - t) + ' ' + (y - t) + ' Z';
  }
  // A fir: three tiers on a foot at (x, y).
  function fir(x, y, h) {
    var w = h * 0.36, d = '';
    [[1, 0.56, 0.55], [0.74, 0.28, 0.8], [0.48, 0, 1]].forEach(function (t) {
      d += 'M' + x + ' ' + (y - h * t[0]) + ' L' + (x + w * t[2]) + ' ' + (y - h * t[1]) + ' L' + (x - w * t[2]) + ' ' + (y - h * t[1]) + ' Z ';
    });
    return d;
  }
  // A pointed arch standing on (x, y), w wide and h tall.
  function pointed(x, y, w, h) {
    return 'M' + x + ' ' + y + ' V' + (y - h * 0.52) + ' Q' + (x + w * 0.06) + ' ' + (y - h * 0.86) + ' ' + (x + w / 2) + ' ' + (y - h) +
      ' Q' + (x + w * 0.94) + ' ' + (y - h * 0.86) + ' ' + (x + w) + ' ' + (y - h * 0.52) + ' V' + y + ' Z ';
  }
  // A roof with hollow sides and a point.
  function tent(x1, x2, y, h) {
    var cx = (x1 + x2) / 2, w = x2 - x1;
    return 'M' + (x1 - 8) + ' ' + y + ' Q' + (x1 + w * 0.34) + ' ' + (y - h * 0.2) + ' ' + cx + ' ' + (y - h) +
      ' Q' + (x2 - w * 0.34) + ' ' + (y - h * 0.2) + ' ' + (x2 + 8) + ' ' + y + ' Z ';
  }
  // White water coming down: a wide soft light, the white, two strands, and
  // the mist it makes at its foot.
  function fall(s, x1, y1, x2, y2, w) {
    var mx = (x1 + x2) / 2 + w * 0.6, my = (y1 + y2) / 2, d = 'M' + x1 + ' ' + y1 + ' Q' + mx + ' ' + my + ' ' + x2 + ' ' + y2;
    put(s, 'path', { d: d, fill: 'none', stroke: 'var(--rvd-fall)', 'stroke-width': w * 3.4, 'stroke-linecap': 'round', 'stroke-opacity': '0.12' });
    put(s, 'path', { d: d, fill: 'none', stroke: 'var(--rvd-fall)', 'stroke-width': w, 'stroke-linecap': 'round' });
    [-1, 1].forEach(function (k) {
      put(s, 'path', { fill: 'none', stroke: 'var(--rvd-fall)', 'stroke-width': Math.max(2, w * 0.2), 'stroke-linecap': 'round', 'stroke-opacity': '0.6',
        d: 'M' + (x1 + k * w * 0.8) + ' ' + (y1 + 10) + ' Q' + (mx + k * w) + ' ' + my + ' ' + (x2 + k * w) + ' ' + (y2 - 6) });
    });
    put(s, 'ellipse', { cx: x2, cy: y2 + 4, rx: w * 5, ry: w * 1.8, fill: 'var(--rvd-fall)', 'fill-opacity': '0.16' });
    put(s, 'ellipse', { cx: x2, cy: y2 + 2, rx: w * 2.4, ry: w * 0.8, fill: 'var(--rvd-fall)', 'fill-opacity': '0.5' });
  }
  // A lit lamp: a halo and a point.
  function lamp(s, x, y, r) {
    put(s, 'circle', { cx: x, cy: y, r: r * 3.4, fill: 'var(--rvd-star)', 'fill-opacity': '0.2' });
    put(s, 'circle', { cx: x, cy: y, r: r, fill: 'var(--rvd-fall)' });
  }
  // A tree in autumn: a pale trunk and a cloud of leaves.
  function leaves(s, r, x, y, sz, inks) {
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-stone)', 'stroke-width': Math.max(4, sz * 0.09), 'stroke-linecap': 'round', 'stroke-opacity': '0.8',
      d: 'M' + x + ' ' + y + ' C' + (x - sz * 0.1) + ' ' + (y - sz * 0.5) + ' ' + (x + sz * 0.12) + ' ' + (y - sz * 0.8) + ' ' + x + ' ' + (y - sz * 1.1) +
         ' M' + x + ' ' + (y - sz * 0.62) + ' L' + (x - sz * 0.34) + ' ' + (y - sz) + ' M' + x + ' ' + (y - sz * 0.76) + ' L' + (x + sz * 0.3) + ' ' + (y - sz * 1.08) });
    for (var i = 0; i < 26; i++) {
      var a = r() * 6.283, d = r() * sz * 0.6;
      put(s, 'ellipse', { cx: x + Math.cos(a) * d, cy: y - sz * 1.2 + Math.sin(a) * d * 0.72, rx: sz * (0.16 + r() * 0.16), ry: sz * (0.12 + r() * 0.1),
        fill: 'var(' + inks[i % inks.length] + ')', 'fill-opacity': String(0.75 + r() * 0.25) });
    }
  }

  // The far peaks: two ranges, the further one snowed, under the stars and
  // the one great star.
  function peaks(w, h, r) {
    var s = svg(w, h), i, x;
    for (i = 0; i < 260; i++) put(s, 'circle', { cx: r() * w, cy: r() * h * 0.5, r: 2 + r() * 4, fill: 'var(--rvd-fall)', 'fill-opacity': String(0.5 + r() * 0.4) });
    for (i = 0; i < 22; i++) put(s, 'path', { d: sparkle(r() * w, r() * h * 0.42, 14 + r() * 16), fill: i % 3 ? 'var(--rvd-star)' : 'var(--rvd-fall)' });
    var gx = w * 0.56, gy = h * 0.16;
    put(s, 'circle', { cx: gx, cy: gy, r: 150, fill: 'var(--rvd-fall)', 'fill-opacity': '0.1' });
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-fall)', 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-opacity': '0.55',
      d: 'M' + gx + ' ' + (gy - 220) + ' V' + (gy + 220) + ' M' + (gx - 220) + ' ' + gy + ' H' + (gx + 220) +
         ' M' + (gx - 120) + ' ' + (gy - 120) + ' L' + (gx + 120) + ' ' + (gy + 120) + ' M' + (gx + 120) + ' ' + (gy - 120) + ' L' + (gx - 120) + ' ' + (gy + 120) });
    put(s, 'path', { d: sparkle(gx, gy, 76), fill: 'var(--rvd-fall)' });
    put(s, 'circle', { cx: gx, cy: gy, r: 14, fill: 'var(--rvd-star)' });
    var far = 'M0 ' + h, caps = '', tops = [];
    for (x = 0; x <= w; x += w / 14) {
      var top = h * (0.34 + r() * 0.26), val = h * (0.66 + r() * 0.1);
      tops.push([x + w / 28, top]);
      far += ' L' + x + ' ' + val + ' L' + (x + w / 28) + ' ' + top;
    }
    far += ' L' + w + ' ' + h + ' Z';
    put(s, 'path', { d: far, fill: 'var(--rvd-rock)', 'fill-opacity': '0.5' });
    tops.forEach(function (t) {
      var d = h * 0.09, k = w / 28 * 0.3;
      caps += 'M' + t[0] + ' ' + t[1] + ' L' + (t[0] + k) + ' ' + (t[1] + d) + ' L' + (t[0] + k * 0.3) + ' ' + (t[1] + d * 0.7) + ' L' + t[0] + ' ' + (t[1] + d * 1.1) +
        ' L' + (t[0] - k * 0.4) + ' ' + (t[1] + d * 0.7) + ' L' + (t[0] - k) + ' ' + (t[1] + d) + ' Z ';
    });
    put(s, 'path', { d: caps, fill: 'var(--rvd-fall)', 'fill-opacity': '0.9' });
    var near = 'M0 ' + h;
    for (x = 0; x <= w; x += w / 22) near += ' L' + x + ' ' + h * (0.74 + r() * 0.08) + ' L' + (x + w / 44) + ' ' + h * (0.6 + r() * 0.1);
    put(s, 'path', { d: near + ' L' + w + ' ' + h + ' Z', fill: 'var(--rvd-slate)' });
    put(s, 'rect', { x: 0, y: h * 0.86, width: w, height: h * 0.14, fill: 'var(--rvd-fall)', 'fill-opacity': '0.08' });
    return s;
  }

  // A cliff: dark and wooded, its rock scored, firs on its ledges, and falls
  // coming down it where the list says.
  function cliff(w, h, r, falls) {
    var s = svg(w, h), d = 'M0 ' + h, x = 0, i;
    while (x < w) { d += ' L' + x + ' ' + (h * 0.06 + r() * h * 0.16); x += 90 + r() * 150; }
    put(s, 'path', { d: d + ' L' + w + ' ' + h * 0.14 + ' L' + w + ' ' + h + ' Z', fill: 'var(--rvd-pine)' });
    var rock = '', ledge = '';
    for (i = 0; i < 150; i++) {
      var rx = r() * w, ry = h * 0.26 + r() * h * 0.7;
      rock += 'M' + rx + ' ' + ry + ' l' + (r() * 12 - 6) + ' ' + (40 + r() * 90) + ' ';
      if (i % 3 === 0) ledge += 'M' + (rx - 30) + ' ' + ry + ' q30 -10 ' + (60 + r() * 60) + ' 4 ';
    }
    put(s, 'path', { d: rock, fill: 'none', stroke: 'var(--rvd-deep)', 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-opacity': '0.5' });
    put(s, 'path', { d: ledge, fill: 'none', stroke: 'var(--rvd-rock)', 'stroke-width': 3, 'stroke-linecap': 'round', 'stroke-opacity': '0.45' });
    var firs = [];
    for (i = 0; i < 70; i++) firs.push([h * 0.28 + r() * h * 0.72, r() * w]);
    firs.sort(function (a, b) { return a[0] - b[0]; });
    var fd = '';
    firs.forEach(function (f) {
      var clear = falls.every(function (fl) { return Math.abs(f[1] - fl[0] * w) > 110; });
      if (clear) fd += fir(f[1], f[0], 70 + f[0] / h * 150);
    });
    put(s, 'path', { d: fd, fill: 'var(--rvd-deep)' });
    falls.forEach(function (fl) { fall(s, fl[0] * w, fl[1] * h, fl[0] * w + 12, fl[2] * h, fl[3]); });
    return s;
  }

  // The hall at the far end: a terrace wall, a row of pointed arches all lit,
  // tall windows over them, a dome, a slim tower, and the great doorway where
  // her page stands.
  function hall(w, h, doorW, doorH) {
    var s = svg(w, h), cx = w / 2, base = h, i, x;
    var wall = { fill: 'var(--rvd-rock)', stroke: 'var(--rvd-stone)', 'stroke-width': 4, 'stroke-linejoin': 'round' };
    var roof = { fill: 'var(--rvd-deep)', stroke: 'var(--rvd-stone)', 'stroke-width': 4, 'stroke-linejoin': 'round' };
    function add(name, a, style) { for (var k in style) a[k] = style[k]; return put(s, name, a); }
    var top = base - doorH - 330, mid = base - doorH - 60;
    add('path', { d: tent(cx - 560, cx - 250, top + 40, 150) + tent(cx + 250, cx + 560, top + 40, 150) }, roof);
    add('rect', { x: cx - 600, y: top + 40, width: 1200, height: base - top - 40 }, wall);
    add('rect', { x: 20, y: mid + 140, width: w - 40, height: base - mid - 140 }, wall);
    add('path', { d: tent(40, cx - 620, mid + 140, 120) + tent(cx + 620, w - 40, mid + 140, 120) }, roof);
    add('path', { d: 'M' + (cx - 260) + ' ' + (top + 40) + ' Q' + (cx - 240) + ' ' + (top - 190) + ' ' + cx + ' ' + (top - 220) +
      ' Q' + (cx + 240) + ' ' + (top - 190) + ' ' + (cx + 260) + ' ' + (top + 40) + ' Z' }, roof);
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-stone)', 'stroke-width': 4, d: 'M' + cx + ' ' + (top - 220) + ' V' + (top - 300) });
    put(s, 'path', { d: sparkle(cx, top - 320, 26), fill: 'var(--rvd-star)' });
    var tx = cx + 700;
    add('rect', { x: tx, y: top - 260, width: 130, height: base - top + 260 }, wall);
    add('path', { d: tent(tx - 10, tx + 140, top - 260, 330) }, roof);
    put(s, 'circle', { cx: tx + 65, cy: top - 604, r: 9, fill: 'var(--rvd-star)' });
    put(s, 'ellipse', { cx: cx, cy: base - 90, rx: w * 0.46, ry: 120, fill: 'var(--rvd-star)', 'fill-opacity': '0.12' });
    var lit = '';
    for (x = 70; x + 90 < w - 40; x += 128) {
      if (x + 90 > cx - doorW / 2 - 90 && x < cx + doorW / 2 + 90) continue;
      lit += pointed(x, base - 20, 90, Math.min(260, base - mid - 190));
    }
    for (i = 0; i < 9; i++) {
      x = cx - 560 + i * 130;
      if (Math.abs(x + 30 - cx) < doorW / 2 + 80 && mid - 40 > base - doorH - 110) continue;
      lit += pointed(x, mid + 60, 60, 190);
    }
    [0, 1, 2].forEach(function (k) { lit += pointed(tx + 42, top - 80 + k * 300, 46, 130); });
    lit += pointed(cx - 110, top - 20, 44, 90) + pointed(cx - 22, top - 20, 44, 90) + pointed(cx + 66, top - 20, 44, 90);
    put(s, 'path', { d: lit, fill: 'var(--rvd-star)' });
    // The great doorway, dark, with a carved surround.
    put(s, 'path', { d: pointed(cx - doorW / 2 - 70, base, doorW + 140, doorH + 230), fill: 'var(--rvd-stone)' });
    put(s, 'path', { d: pointed(cx - doorW / 2 - 30, base, doorW + 60, doorH + 170), fill: 'var(--rvd-deep)' });
    put(s, 'path', { d: sparkle(cx, base - doorH - 196, 20), fill: 'var(--rvd-star)' });
    return s;
  }

  // The pavilion the map stands in: slender pillars either side, a dome over
  // them with a star on it, and the middle left open.
  function pavilion(w, h) {
    var s = svg(w, h), spring = h * 0.3;
    put(s, 'path', { fill: 'var(--rvd-deep)', stroke: 'var(--rvd-stone)', 'stroke-width': 5, 'stroke-linejoin': 'round',
      d: 'M10 ' + spring + ' Q' + w * 0.12 + ' ' + h * 0.07 + ' ' + w / 2 + ' ' + h * 0.05 + ' Q' + w * 0.88 + ' ' + h * 0.07 + ' ' + (w - 10) + ' ' + spring + ' Z' });
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-stone)', 'stroke-width': 3, 'stroke-opacity': '0.6',
      d: 'M' + w * 0.3 + ' ' + spring + ' Q' + w * 0.34 + ' ' + h * 0.12 + ' ' + w / 2 + ' ' + h * 0.07 + ' M' + w * 0.7 + ' ' + spring + ' Q' + w * 0.66 + ' ' + h * 0.12 + ' ' + w / 2 + ' ' + h * 0.07 });
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-stone)', 'stroke-width': 4, d: 'M' + w / 2 + ' ' + h * 0.05 + ' V' + h * 0.015 });
    put(s, 'path', { d: sparkle(w / 2, h * 0.012 + 14, 16), fill: 'var(--rvd-star)' });
    put(s, 'rect', { x: 0, y: spring, width: w, height: 30, fill: 'var(--rvd-stone)' });
    [0.03, 0.09, 0.91, 0.97].forEach(function (k) {
      put(s, 'rect', { x: w * k - 13, y: spring + 30, width: 26, height: h - spring - 60, fill: 'var(--rvd-stone)' });
      put(s, 'rect', { x: w * k - 22, y: spring + 30, width: 44, height: 18, fill: 'var(--rvd-stone)' });
      put(s, 'rect', { x: w * k - 22, y: h - 48, width: 44, height: 18, fill: 'var(--rvd-stone)' });
    });
    put(s, 'rect', { x: 0, y: h - 30, width: w, height: 30, fill: 'var(--rvd-rock)' });
    return s;
  }

  // The loggia the desk stands in: one pointed arch of stone with leaves
  // grown up it.
  function loggia(w, h, r) {
    var s = svg(w, h);
    put(s, 'path', { 'fill-rule': 'evenodd', fill: 'var(--rvd-stone)', d: pointed(0, h, w, h - 10) + pointed(46, h, w - 92, h - 110) });
    put(s, 'path', { d: sparkle(w / 2, 96, 18), fill: 'var(--rvd-star)' });
    for (var i = 0; i < 46; i++) {
      var side = i % 2 ? 1 : -1, t = r(), y = h - t * h * 0.62, x = w / 2 + side * (w / 2 - 22 - r() * 16);
      put(s, 'ellipse', { cx: x, cy: y, rx: 13, ry: 8, fill: i % 3 ? 'var(--rvd-leaf)' : 'var(--rvd-ember)', 'fill-opacity': '0.9' });
    }
    return s;
  }

  // A tree by itself, and a lamp on a slender post.
  function tree(w, h, r, inks) { var s = svg(w, h); leaves(s, r, w / 2, h, h * 0.44, inks); return s; }
  function post(w, h) {
    var s = svg(w, h);
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-stone)', 'stroke-width': 9, 'stroke-linecap': 'round', d: 'M' + w / 2 + ' ' + h + ' V' + h * 0.2 });
    put(s, 'path', { fill: 'none', stroke: 'var(--rvd-stone)', 'stroke-width': 5, d: 'M' + (w / 2 - 26) + ' ' + h + ' H' + (w / 2 + 26) + ' M' + (w / 2 - 20) + ' ' + h * 0.2 + ' Q' + w / 2 + ' ' + h * 0.06 + ' ' + (w / 2 + 20) + ' ' + h * 0.2 });
    lamp(s, w / 2, h * 0.16, 15);
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['the-road-to-rivendell.html'] = {
    prefix: 'rvd-walk',
    from: 'faery-yurt.html',
    build: function (kit) {
      var r = seeded(3018);
      var F = kit.F;
      var sw = Math.min(kit.W - 24, 940), sh = kit.H - 24;
      var eye = sh / 2;
      var RIVER = 1300, FAR = 1750;               // the river, bank to bank
      var END = 4300 + F;                          // the hall's doorway
      var HALF = 190;                              // half the bridge's width
      var decor = [];

      // Far off: the peaks and the stars. Either side: the cliffs, their falls.
      // (Paper Street draws nothing further off than fifteen times its focal
      // length, so the peaks stand as far back as that allows and no further.)
      var BACK = END + Math.min(1400, Math.max(320, F * 13.5 - END));
      decor.push(kit.item(peaks(9000, 3000, r), { x: 0, z: BACK, w: 9000, h: 3000 }));
      [-1, 1].forEach(function (side) {
        decor.push(kit.item(cliff(4200, 2300, r, side < 0 ? [[0.3, 0.12, 0.96, 34], [0.72, 0.2, 0.7, 20]] : [[0.62, 0.1, 0.94, 30], [0.24, 0.24, 0.66, 16]]),
          { x: side * 1950, z: 2300, w: 4200, h: 2300, turn: side < 0 ? kit.LEFT : kit.RIGHT }));
        decor.push(kit.item(cliff(3600, 2000, r, [[0.5, 0.14, 0.9, 22]]), { x: side * 2700, z: END + 260, w: 3600, h: 2200, turn: side * 0.5 }));
      });

      // The bridge's lamps, and the terrace's: trees in autumn leaf between.
      var lamps = [[-HALF - 60, RIVER - 40], [HALF + 60, RIVER - 40], [-HALF - 60, FAR + 40], [HALF + 60, FAR + 40], [-620, 3500], [620, 3500]];
      lamps.forEach(function (p) { decor.push(kit.item(post(120, 560), { x: p[0], z: p[1], w: 120, h: 560 })); });
      [[-1150, 2300, 620, ['--rvd-leaf', '--rvd-leaf', '--rvd-ember']], [1180, 2250, 660, ['--rvd-ember', '--rvd-leaf']],
       [-520, 3900, 560, ['--rvd-leaf', '--rvd-ember']], [560, 3950, 600, ['--rvd-leaf', '--rvd-leaf', '--rvd-ember']],
       [-1500, 3300, 700, ['--rvd-ember', '--rvd-leaf']], [1520, 3350, 680, ['--rvd-leaf', '--rvd-ember']],
       [-760, 700, 520, ['--rvd-leaf', '--rvd-ember']], [820, 620, 540, ['--rvd-ember', '--rvd-leaf', '--rvd-leaf']]
      ].forEach(function (t) { decor.push(kit.item(tree(t[2] * 0.9, t[2], r, t[3]), { x: t[0], z: t[1], w: t[2] * 0.9, h: t[2] })); });

      // The hall, and her page in its doorway.
      decor.push(kit.item(hall(3000, sh + 760, sw, sh), { x: 0, z: END + 90, w: 3000, h: sh + 760 }));
      var page = kit.screen(kit.page, 'Helen’s Road to Rivendell’s own page, standing in the hall’s great doorway');

      // The pavilion on the left, with the map off her page standing in it; the
      // loggia on the right, with her writing desk.
      var MAPW = 900, mapAt = { x: -1020, z: 2900 };
      decor.push(kit.item(pavilion(MAPW + 220, 1120), { x: mapAt.x - 14, z: mapAt.z + 30, w: MAPW + 220, h: 1120, turn: 0.5 }));
      var map = kit.lift(page, '.rvd-chart', { x: mapAt.x, y: 130, z: mapAt.z, w: MAPW, turn: 0.5, cls: 'rvd-walk-map' });
      var DESKW = 620, deskAt = { x: 1020, z: 2900 };
      decor.push(kit.item(loggia(DESKW + 200, 1180, r), { x: deskAt.x + 14, z: deskAt.z + 30, w: DESKW + 200, h: 1180, turn: -0.5 }));
      var desk = kit.lift(page, '.rvd-desk', { x: deskAt.x, y: 110, z: deskAt.z, w: DESKW, turn: -0.5, cls: 'rvd-walk-desk' });
      var leaf = kit.item(page, { x: 0, z: END, w: sw, h: sh, cls: 'rvd-walk-page' });
      kit.wire(page, 'tengwar.js');
      kit.wire(page, 'rivendell.js');

      var onto = function (it, sel) { return { focus: function (o) { var b = it.el.querySelector(sel); if (b) b.focus(o); } }; };
      var stops = [
        kit.stop({ name: 'through the stone arch, on the last of the road, the valley opening ahead', spot: { x: 0, z: 0 } }),
        kit.stop({ name: 'on the bridge, over the river, falls coming down the cliffs on both sides', spot: { x: 0, z: (RIVER + FAR) / 2 - F * 0.5 } }),
        kit.stop({ name: 'in the pavilion, at the map of the west of Middle-earth', spot: kit.front(map, F * 1.5), link: onto(map, '.rvd-chart') }, map),
        kit.stop({ name: 'in the loggia, at the writing desk, where your words are written in Tengwar', spot: kit.front(desk, F * 1.3), link: onto(desk, 'textarea') }, desk),
        kit.stop({ name: 'before the hall, its arches lit, with her own page standing in the great doorway', spot: { x: 0, z: END - F }, link: page }, leaf)
      ];

      return {
        cls: 'rvd-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'Her own page stands in the great doorway of the hall, over the bridge at the far end of the terrace.',
        // On the bridge you keep between its edges; either side of it there is
        // the road's ledge and the terrace.
        bounds: function (at) {
          var over = at && at.z > RIVER - 30 && at.z < FAR + 30;
          return { x: over ? [-HALF + 30, HALF - 30] : [-1250, 1250], z: [0, END - F * 0.6] };
        },
        ground: function (g, from, to) {
          var rr = seeded(11), i;
          var dusk = kit.ink('--rvd-dusk'), slate = kit.ink('--rvd-slate'), stone = kit.ink('--rvd-stone'), water = kit.ink('--rvd-water'),
              white = kit.ink('--rvd-fall'), gold = kit.ink('--rvd-leaf'), russet = kit.ink('--rvd-ember'), star = kit.ink('--rvd-star'), pine = kit.ink('--rvd-pine');
          kit.quad(g, -6000, 6000, from, to, dusk);
          // The near ledge, grass darker on it, and the road dotted along it.
          for (i = 0; i < 90; i++) kit.oval(g, -1700 + rr() * 3400, rr() * (RIVER - 60), 70 + rr() * 110, 30 + rr() * 40, pine, 0.35);
          for (i = 0; i < 16; i++) kit.oval(g, Math.sin(i * 0.7) * 40, 80 + i * (RIVER - 140) / 16, 13, 13, star, 0.95);
          // The river, the falls' white coming in at both sides, and the light
          // of the great star lying down the middle of it.
          kit.quad(g, -6000, 6000, RIVER, FAR, water);
          kit.quad(g, -6000, 6000, RIVER, RIVER + 26, slate);
          kit.quad(g, -6000, 6000, FAR - 26, FAR, slate);
          for (i = 0; i < 110; i++) kit.oval(g, -3000 + rr() * 6000, RIVER + 40 + rr() * (FAR - RIVER - 80), 50 + rr() * 90, 5, white, 0.5);
          [-1, 1].forEach(function (side) {
            kit.oval(g, side * 1700, (RIVER + FAR) / 2, 520, 200, white, 0.22);
            kit.oval(g, side * 1900, (RIVER + FAR) / 2, 260, 110, white, 0.5);
          });
          for (i = 0; i < 8; i++) kit.oval(g, 420 + rr() * 60, RIVER + 50 + i * (FAR - RIVER - 100) / 8, 26 + rr() * 20, 5, star, 0.8);
          // The bridge: pale stone, no walls, a kerb's line either side.
          kit.quad(g, -HALF, HALF, RIVER - 40, FAR + 40, stone);
          kit.quad(g, -HALF, -HALF + 14, RIVER - 40, FAR + 40, slate);
          kit.quad(g, HALF - 14, HALF, RIVER - 40, FAR + 40, slate);
          for (i = 1; i < 7; i++) kit.quad(g, -HALF + 14, HALF - 14, RIVER - 40 + i * (FAR - RIVER + 80) / 7, RIVER - 37 + i * (FAR - RIVER + 80) / 7, slate);
          // The terrace: paved, a ring of paler stone before the hall, and
          // fallen leaves over all of it.
          kit.quad(g, -2600, 2600, FAR, END + 600, slate);
          for (i = 1; i < 9; i++) kit.quad(g, -2600, 2600, FAR + i * (END - FAR) / 9, FAR + 4 + i * (END - FAR) / 9, dusk);
          kit.oval(g, 0, 3300, 520, 380, stone, 0.5);
          kit.oval(g, 0, 3300, 440, 320, slate, 1);
          kit.oval(g, 0, 3300, 120, 90, star, 0.35);
          kit.oval(g, 0, END - 40, sw * 0.7, 260, star, 0.14);
          for (i = 0; i < 150; i++) kit.oval(g, -1700 + rr() * 3400, FAR + 60 + rr() * (END - FAR), 12, 7, i % 3 ? gold : russet, 0.9);
          for (i = 0; i < 30; i++) kit.oval(g, -1000 + rr() * 2000, rr() * RIVER, 11, 6, i % 2 ? gold : russet, 0.85);
        }
      };
    }
  };
})();
