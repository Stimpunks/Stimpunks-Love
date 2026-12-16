/* =============================================================================
   Horizons Cafe, walked into on Paper Street, through a door in David
   Gray-Hammond's mountain cabin. Helen Edgar's ask, 2026-12-16: an annexe to
   David's cabin with a cafe, posters about everything on NeuroHub Horizons,
   tables like an event, wall display boards, armchairs, a lot of plants and
   snowy mountains, "share on cel street and paper street".

   IT IS BUILT FOR DAVID (§163), at Helen's ask, and it is his to keep, change
   or send back: a drawing of the annexe in card, in the colours the room
   declares and nothing else, which changes nothing on its page.

   A LONG BRIGHT ROOM IN THE MORNING. White walls either side with windows cut
   in them, a timber floor, the counter and its coffee machine on the right as
   you come in, armchairs and plants all the way down, and the room's own page
   at the far end under one long window.

   THE WINDOWS DRAWN IN THE WALLS ARE DRAWINGS, and say nothing about any real
   mountain. THE REAL VIEW IS THE PAGE'S OWN: its photographs of the Dolomites
   from Wikimedia Commons, lifted off the page onto a board with every maker
   and licence under each. The poster wall, the display boards and the tables
   are lifted off it the same way, so every poster and leaflet is the link it
   is there. A long board scrolls in a frame of its own.

   NOTHING MOVES. Every colour is one the room declares, by name (the way back
   is drawn in the cabin's own). It keeps nothing, sends nothing and asks for
   nothing; its page arrives through Paper Street's screen().
   tools/make-paper-street.py holds each of those.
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
  function put(s, name, attrs) { var e = el(name, attrs); s.appendChild(e); return e; }
  function n0(v) { return Math.round(v); }

  // One window: sky, a range with snow on its tops, a snowfield with a few
  // pines, and a timber frame with a sill.
  function pane(s, x, y, w, h, n) {
    var tops = n % 2 ? [[0.16, 0.22], [0.46, 0.36], [0.76, 0.14]] : [[0.2, 0.34], [0.5, 0.16], [0.82, 0.3]];
    put(s, 'rect', { x: x, y: y, width: w, height: h, fill: 'var(--hzc-sky)' });
    var d = 'M' + x + ' ' + (y + h) + ' L' + x + ' ' + n0(y + h * 0.58);
    tops.forEach(function (t, i) {
      var nx = i < 2 ? tops[i + 1][0] : 1;
      d += ' L' + n0(x + t[0] * w) + ' ' + n0(y + t[1] * h) + ' L' + n0(x + (t[0] + nx) / 2 * w) + ' ' + n0(y + h * 0.54);
    });
    put(s, 'path', { d: d + ' L' + (x + w) + ' ' + n0(y + h * 0.5) + ' L' + (x + w) + ' ' + (y + h) + ' Z', fill: 'var(--hzc-rock)' });
    tops.forEach(function (t) {
      var sx = x + t[0] * w, sy = y + t[1] * h;
      put(s, 'path', { fill: 'var(--hzc-snow)', d: 'M' + n0(sx) + ' ' + n0(sy) + ' L' + n0(sx + 0.075 * w) + ' ' + n0(sy + 0.17 * h) + ' L' + n0(sx + 0.035 * w) + ' ' + n0(sy + 0.13 * h) +
        ' L' + n0(sx) + ' ' + n0(sy + 0.2 * h) + ' L' + n0(sx - 0.035 * w) + ' ' + n0(sy + 0.13 * h) + ' L' + n0(sx - 0.075 * w) + ' ' + n0(sy + 0.17 * h) + ' Z' });
    });
    put(s, 'path', { fill: 'var(--hzc-snow)', d: 'M' + x + ' ' + (y + h) + ' V' + n0(y + 0.76 * h) + ' Q' + n0(x + 0.3 * w) + ' ' + n0(y + 0.64 * h) + ' ' + n0(x + 0.56 * w) + ' ' + n0(y + 0.76 * h) +
      ' T' + (x + w) + ' ' + n0(y + 0.72 * h) + ' V' + (y + h) + ' Z' });
    for (var k = 0; k < 5; k++) {
      var px = x + (0.08 + k * 0.2 + (n % 2) * 0.05) * w, py = y + (0.82 + (k % 2) * 0.06) * h, ps = h * 0.09;
      put(s, 'path', { fill: 'var(--hzc-pine)', d: 'M' + n0(px) + ' ' + n0(py - ps) + ' L' + n0(px + ps * 0.4) + ' ' + n0(py) + ' H' + n0(px - ps * 0.4) + ' Z' });
    }
    put(s, 'rect', { x: x, y: y, width: w, height: h, fill: 'none', stroke: 'var(--hzc-wood)', 'stroke-width': 22 });
    put(s, 'path', { d: 'M' + (x + w / 2) + ' ' + y + ' V' + (y + h) + ' M' + x + ' ' + n0(y + h * 0.36) + ' H' + (x + w), fill: 'none', stroke: 'var(--hzc-wood)', 'stroke-width': 14 });
    put(s, 'rect', { x: x - 26, y: y + h, width: w + 52, height: 24, fill: 'var(--hzc-wood)' });
  }
  // A small poster: a sheet in one of the three inks, with lines for its words.
  function sheet(s, x, y, w, h, ink) {
    put(s, 'rect', { x: x, y: y, width: w, height: h, rx: 5, fill: 'var(' + ink + ')' });
    put(s, 'circle', { cx: x + w / 2, cy: y + 14, r: 7, fill: 'var(--hzc-crema)' });
    put(s, 'path', { fill: 'none', stroke: 'var(--hzc-paper)', 'stroke-width': 7, 'stroke-linecap': 'round',
      d: 'M' + (x + 18) + ' ' + (y + h * 0.3) + ' H' + (x + w - 18) + ' M' + (x + 18) + ' ' + (y + h * 0.45) + ' H' + (x + w * 0.66) + ' M' + (x + 18) + ' ' + (y + h * 0.72) + ' H' + (x + w - 18) + ' M' + (x + 18) + ' ' + (y + h * 0.84) + ' H' + (x + w * 0.5) });
  }
  var INKS = ['--hzc-pine', '--hzc-coffee', '--hzc-board'];
  // A wall: white, a skirting, windows of drawn peaks, and posters between.
  function wall(w, h, count, first) {
    var s = svg(w, h), wy = h - 1060, ww = 620, gap = (w - count * ww) / (count + 1);
    put(s, 'rect', { x: 0, y: 0, width: w, height: h, fill: 'var(--hzc-paper)' });
    put(s, 'rect', { x: 0, y: 0, width: w, height: 70, fill: 'var(--hzc-wood)' });
    put(s, 'rect', { x: 0, y: h - 46, width: w, height: 46, fill: 'var(--hzc-wood)' });
    for (var i = 0; i < count; i++) {
      var x = gap + i * (ww + gap);
      pane(s, n0(x), wy, ww, 560, i + first);
      if (i < count - 1) {
        sheet(s, n0(x + ww + gap / 2 - 150), wy + 20, 130, 190, INKS[(i + first) % 3]);
        sheet(s, n0(x + ww + gap / 2 + 20), wy + 20, 130, 190, INKS[(i + first + 1) % 3]);
        sheet(s, n0(x + ww + gap / 2 - 65), wy + 250, 130, 190, INKS[(i + first + 2) % 3]);
      }
    }
    return s;
  }
  // A terracotta pot.
  function pot(s, x, y, k) {
    put(s, 'path', { fill: 'var(--hzc-terra)', d: 'M' + n0(x - 60 * k) + ' ' + n0(y - 96 * k) + ' H' + n0(x + 60 * k) + ' L' + n0(x + 44 * k) + ' ' + y + ' H' + n0(x - 44 * k) + ' Z' });
  }
  // A plant of round leaves on long stalks.
  function leafy(w, h) {
    var s = svg(w, h), x = w / 2, k = w / 320;
    pot(s, x, h, k);
    [[-104, -216, 44], [-40, -296, 48], [48, -280, 48], [112, -200, 44], [0, -192, 40], [-136, -128, 36], [136, -120, 36], [-70, -150, 34], [76, -160, 34]].forEach(function (p) {
      put(s, 'path', { d: 'M' + x + ' ' + n0(h - 96 * k) + ' L' + n0(x + p[0] * k) + ' ' + n0(h + p[1] * k), fill: 'none', stroke: 'var(--hzc-leaf)', 'stroke-width': 6 * k });
      put(s, 'circle', { cx: n0(x + p[0] * k), cy: n0(h + p[1] * k), r: n0(p[2] * k), fill: 'var(--hzc-leaf)' });
    });
    return s;
  }
  // A plant of tall pointed leaves.
  function tall(w, h) {
    var s = svg(w, h), x = w / 2, k = w / 260;
    pot(s, x, h, k);
    [[-48, 0.7], [-18, 0.94], [20, 0.84], [52, 0.64], [0, 0.54], [-76, 0.46], [78, 0.44]].forEach(function (p) {
      var top = h - 96 * k - (h - 110 * k) * p[1], bx = x + p[0] * 0.4 * k, tx = x + p[0] * 1.5 * k, my = (top + h - 96 * k) / 2;
      put(s, 'path', { fill: 'var(--hzc-leaf)', d: 'M' + n0(bx - 8 * k) + ' ' + n0(h - 96 * k) + ' Q' + n0(x + p[0] * k - 34 * k) + ' ' + n0(my) + ' ' + n0(tx) + ' ' + n0(top) +
        ' Q' + n0(x + p[0] * k + 34 * k) + ' ' + n0(my) + ' ' + n0(bx + 8 * k) + ' ' + n0(h - 96 * k) + ' Z' });
    });
    return s;
  }
  // A plant hung from the ceiling, trailing: its card reaches from the
  // ceiling down, so the cord is the whole of its top.
  function hung(w, h) {
    var s = svg(w, h), x = w / 2, y = h - 330;
    put(s, 'path', { d: 'M' + x + ' 0 V' + y, fill: 'none', stroke: 'var(--hzc-coffee)', 'stroke-width': 4 });
    put(s, 'path', { fill: 'var(--hzc-terra)', d: 'M' + (x - 62) + ' ' + y + ' H' + (x + 62) + ' L' + (x + 40) + ' ' + (y + 80) + ' H' + (x - 40) + ' Z' });
    [[-70, 220], [-26, 310], [28, 260], [72, 190]].forEach(function (p) {
      put(s, 'path', { d: 'M' + n0(x + p[0] * 0.5) + ' ' + (y + 8) + ' Q' + n0(x + p[0] * 2) + ' ' + n0(y + p[1] * 0.5) + ' ' + n0(x + p[0] * 1.5) + ' ' + n0(y + p[1]), fill: 'none', stroke: 'var(--hzc-leaf)', 'stroke-width': 6 });
      [0.3, 0.55, 0.78, 1].forEach(function (t) { put(s, 'circle', { cx: n0(x + p[0] * (0.5 + t)), cy: n0(y + p[1] * t), r: 22, fill: 'var(--hzc-leaf)' }); });
    });
    return s;
  }
  // A cup, steam and all.
  function cup(s, x, y, k) {
    put(s, 'path', { fill: 'var(--hzc-snow)', stroke: 'var(--hzc-ink-2)', 'stroke-width': 3, d: 'M' + n0(x - 22 * k) + ' ' + n0(y - 34 * k) + ' H' + n0(x + 22 * k) + ' L' + n0(x + 16 * k) + ' ' + y + ' H' + n0(x - 16 * k) + ' Z' });
    put(s, 'path', { fill: 'none', stroke: 'var(--hzc-rock)', 'stroke-width': 4, 'stroke-linecap': 'round', d: 'M' + n0(x - 8 * k) + ' ' + n0(y - 46 * k) + ' q-10 -16 0 -30 M' + n0(x + 8 * k) + ' ' + n0(y - 46 * k) + ' q10 -16 0 -30' });
  }
  // A deep armchair with a cushion, and a small table with a cup beside it.
  function armchair(w, h, ink) {
    var s = svg(w, h), b = h;
    put(s, 'rect', { x: 60, y: b - 34, width: 26, height: 34, fill: 'var(--hzc-coffee)' });
    put(s, 'rect', { x: 394, y: b - 34, width: 26, height: 34, fill: 'var(--hzc-coffee)' });
    put(s, 'rect', { x: 70, y: b - 400, width: 340, height: 310, rx: 90, fill: 'var(' + ink + ')' });
    put(s, 'rect', { x: 14, y: b - 250, width: 110, height: 220, rx: 46, fill: 'var(' + ink + ')' });
    put(s, 'rect', { x: 356, y: b - 250, width: 110, height: 220, rx: 46, fill: 'var(' + ink + ')' });
    put(s, 'rect', { x: 104, y: b - 180, width: 272, height: 110, rx: 38, fill: 'var(--hzc-ink)', 'fill-opacity': '0.16' });
    put(s, 'rect', { x: 166, y: b - 300, width: 150, height: 130, rx: 30, fill: 'var(--hzc-cushion)' });
    put(s, 'rect', { x: w - 96, y: b - 196, width: 14, height: 196, fill: 'var(--hzc-coffee)' });
    put(s, 'ellipse', { cx: w - 90, cy: b - 200, rx: 84, ry: 16, fill: 'var(--hzc-wood)' });
    cup(s, w - 90, b - 212, 1.2);
    return s;
  }
  // The counter: a felt-green front, a timber top, the coffee machine, cups,
  // a cake under a dome and a plant.
  function counter(w, h) {
    var s = svg(w, h), top = h - 420;
    put(s, 'rect', { x: 20, y: top + 30, width: w - 40, height: h - top - 30, fill: 'var(--hzc-board)' });
    for (var i = 1; i < 6; i++) put(s, 'path', { d: 'M' + n0(20 + i * (w - 40) / 6) + ' ' + (top + 30) + ' V' + h, stroke: 'var(--hzc-pine)', 'stroke-width': 5, fill: 'none' });
    put(s, 'rect', { x: 0, y: top, width: w, height: 34, rx: 8, fill: 'var(--hzc-wood)' });
    put(s, 'rect', { x: 80, y: top - 210, width: 280, height: 210, rx: 22, fill: 'var(--hzc-ink)' });
    put(s, 'rect', { x: 120, y: top - 170, width: 200, height: 34, rx: 8, fill: 'var(--hzc-rock)' });
    put(s, 'path', { d: 'M170 ' + (top - 100) + ' v44 M270 ' + (top - 100) + ' v44', stroke: 'var(--hzc-rock)', 'stroke-width': 12, 'stroke-linecap': 'round', fill: 'none' });
    cup(s, 170, top - 2, 1); cup(s, 270, top - 2, 1);
    [460, 540, 620].forEach(function (x) { cup(s, x, top - 2, 1.3); });
    put(s, 'ellipse', { cx: 800, cy: top - 6, rx: 110, ry: 12, fill: 'var(--hzc-snow)', stroke: 'var(--hzc-ink-2)', 'stroke-width': 3 });
    put(s, 'rect', { x: 730, y: top - 70, width: 140, height: 60, rx: 10, fill: 'var(--hzc-cushion)' });
    put(s, 'path', { d: 'M700 ' + (top - 12) + ' V' + (top - 90) + ' Q800 ' + (top - 190) + ' 900 ' + (top - 90) + ' V' + (top - 12), fill: 'none', stroke: 'var(--hzc-rock)', 'stroke-width': 5 });
    return s;
  }
  // A table laid like a stall: a coffee-brown cloth to the floor, leaflets
  // standing on it, and a stack of books.
  function stallTable(w, h) {
    var s = svg(w, h), top = h - 330;
    put(s, 'rect', { x: 0, y: top, width: w, height: 26, rx: 6, fill: 'var(--hzc-wood)' });
    put(s, 'path', { d: 'M14 ' + (top + 26) + ' H' + (w - 14) + ' L' + (w - 4) + ' ' + h + ' H4 Z', fill: 'var(--hzc-coffee)' });
    [[60, '--hzc-pine'], [200, '--hzc-board'], [340, '--hzc-paper']].forEach(function (p) {
      put(s, 'rect', { x: p[0], y: top - 170, width: 110, height: 160, rx: 5, fill: 'var(' + p[1] + ')', stroke: 'var(--hzc-line)', 'stroke-width': 3 });
      put(s, 'path', { d: 'M' + (p[0] + 16) + ' ' + (top - 130) + ' H' + (p[0] + 94) + ' M' + (p[0] + 16) + ' ' + (top - 104) + ' H' + (p[0] + 70), stroke: 'var(--hzc-crema)', 'stroke-width': 7, 'stroke-linecap': 'round', fill: 'none' });
    });
    [['--hzc-coffee', 0], ['--hzc-board', 1], ['--hzc-pine', 2], ['--hzc-terra', 3]].forEach(function (b) {
      put(s, 'rect', { x: 500 + b[1] * 6, y: top - 34 - b[1] * 34, width: 190 - b[1] * 12, height: 32, fill: 'var(' + b[0] + ')' });
    });
    cup(s, w - 90, top - 2, 1.3);
    return s;
  }
  // The far wall: one long window, the whole range in it.
  function farWall(w, h) {
    var s = svg(w, h);
    put(s, 'rect', { x: 0, y: 0, width: w, height: h, fill: 'var(--hzc-paper)' });
    put(s, 'rect', { x: 0, y: 0, width: w, height: 70, fill: 'var(--hzc-wood)' });
    var ww = (w - 300) / 3;
    for (var i = 0; i < 3; i++) pane(s, n0(150 + i * ww), 150, n0(ww), n0(h * 0.42), i);
    return s;
  }
  // Behind you: the door back into the cabin, in the cabin's own night, the
  // fire's light low in it.
  function wayBack(w, h) {
    var s = svg(w, h);
    put(s, 'rect', { x: 0, y: 0, width: w, height: h, fill: 'var(--efw-log)' });
    put(s, 'rect', { x: 40, y: 40, width: w - 80, height: h - 40, fill: 'var(--efw-night)' });
    put(s, 'ellipse', { cx: w * 0.56, cy: h - 150, rx: 110, ry: 80, fill: 'var(--efw-flame)', 'fill-opacity': '0.5' });
    put(s, 'ellipse', { cx: w * 0.56, cy: h - 140, rx: 56, ry: 44, fill: 'var(--efw-heart)', 'fill-opacity': '0.7' });
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['horizons-cafe.html'] = {
    prefix: 'hzc-walk',
    from: 'the-mountain-cabin.html',
    build: function (kit) {
      var F = kit.F;
      var sw = Math.min(kit.W - 24, 960), sh = kit.H - 24;
      var eye = sh / 2 + 30;
      var END = 5400 + F;                      // the room's own page, under the long window
      var WIDE = 1500;                         // from the middle to each wall
      var decor = [];
      var WH = Math.max(1500, sh + 760);

      decor.push(kit.item(farWall(3000, WH), { x: 0, z: END + 30, w: 3000, h: WH }));
      decor.push(kit.item(wall(END - 200, WH, 6, 0), { x: -WIDE, z: 200 + (END - 200) / 2, w: END - 200, h: WH, turn: kit.LEFT }));
      decor.push(kit.item(wall(END - 200, WH, 6, 1), { x: WIDE, z: 200 + (END - 200) / 2, w: END - 200, h: WH, turn: kit.RIGHT }));
      decor.push(kit.item(wayBack(520, 900), { x: 0, z: -320, w: 520, h: 900, turn: Math.PI }));

      // The room's page: asked for first, because the boards are lifted off it.
      var page = kit.screen(kit.page, 'Horizons Cafe’s own page, at the far end under the long window');

      // The counter, on the right as you come in.
      var bar = kit.item(counter(1000, 660), { x: WIDE - 420, z: 700, w: 1000, h: 660, turn: -1.0 });
      decor.push(bar);

      // The four boards lifted off the page.
      var BW = 800;
      var board = function (sel, x, z, turn) {
        return kit.lift(page, sel, { x: x, y: 90, z: z, w: BW, turn: turn, cls: 'hzc-walk-board' });
      };
      var posters = board('.hzc-card.hzc-wall', -1060, 1300, 0.6);
      var boards = board('.hzc-card.hzc-display', 1060, 2300, -0.6);
      var stall = board('.hzc-card.hzc-stall', -1060, 3300, 0.6);
      var views = board('.hzc-card.hzc-views', 1060, 4300, -0.6);
      // A table laid like a stall, in front of the tables' board.
      decor.push(kit.item(stallTable(760, 520), { x: -1120, z: 2650, w: 620, h: 430, turn: 0.6 }));

      // Armchairs, and plants all the way down.
      var chairA = kit.item(armchair(560, 420, '--hzc-chair'), { x: 1150, z: 1500, w: 400, h: 300, turn: -0.7 });
      var chairB = kit.item(armchair(560, 420, '--hzc-terra'), { x: -1150, z: 2050, w: 400, h: 300, turn: 0.7 });
      var chairC = kit.item(armchair(560, 420, '--hzc-chair'), { x: 1150, z: 3450, w: 400, h: 300, turn: -0.7 });
      decor.push(chairA, chairB, chairC);
      [[-1320, 560, 1], [-1000, 420, 0], [1330, 1850, 1], [-1330, 1750, 0], [1330, 2850, 0], [-1330, 3850, 1], [1330, 3850, 1], [-1330, 4500, 0], [-820, END - 60, 1], [820, END - 60, 0], [1300, 4900, 0], [-1300, 5000, 1]].forEach(function (p, n) {
        var big = 0.55 + (n % 3) * 0.15;
        decor.push(p[2] ? kit.item(tall(n0(300 * big), n0(680 * big)), { x: p[0], z: p[1], w: n0(300 * big), h: n0(680 * big) })
                        : kit.item(leafy(n0(380 * big), n0(480 * big)), { x: p[0], z: p[1], w: n0(380 * big), h: n0(480 * big) }));
      });
      [[-760, 1000], [780, 1900], [-760, 2900], [780, 3800], [-700, 4700], [700, 5000]].forEach(function (p) {
        decor.push(kit.item(hung(300, WH - 620), { x: p[0], z: p[1], w: 300, h: WH - 620, y: 620 }));
      });

      var leaf = kit.item(page, { x: 0, z: END, w: sw, h: sh, cls: 'hzc-walk-page' });

      var onto = function (it, sel) { return { focus: function (o) { var b = it.el.querySelector(sel); if (b) b.focus(o); } }; };
      var stops = [
        kit.stop({ name: 'just inside the door from David’s cabin: a long bright room, windows down both walls, plants everywhere, and the room’s own page at the far end', spot: { x: 0, z: 0 } }),
        kit.stop({ name: 'at the counter, the coffee machine and the cups on it, a cake under a dome', spot: kit.front(bar, F * 1.3) }, bar),
        kit.stop({ name: 'at the poster wall, a poster for each thing on Horizons, every one a link to it', spot: kit.front(posters, F * 1.4), link: onto(posters, 'a') }, posters),
        kit.stop({ name: 'at an armchair with a cushion, a cup on the small table beside it', spot: kit.front(chairA, F * 1.2) }, chairA),
        kit.stop({ name: 'at the display boards: the courses, the tools, publishing, and what to watch and listen to', spot: kit.front(boards, F * 1.4), link: onto(boards, 'a') }, boards),
        kit.stop({ name: 'at the tables, laid out like a stall at an event, every leaflet a link', spot: kit.front(stall, F * 1.4), link: onto(stall, 'a') }, stall),
        kit.stop({ name: 'at the real view: photographs of the Dolomites in snow, each with its maker and licence under it', spot: kit.front(views, F * 1.4), link: onto(views, 'a') }, views),
        kit.stop({ name: 'at the far end, under the long window, at the room’s own page', spot: { x: 0, z: END - F }, link: page }, leaf)
      ];

      return {
        cls: 'hzc-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'The room’s own page is at the far end, under the long window.',
        bounds: function () { return { x: [-WIDE + 700, WIDE - 700], z: [0, END - F * 0.6] }; },
        ground: function (g, from, to) {
          kit.quad(g, -6000, 6000, from, to, kit.ink('--hzc-snow'));
          var a = Math.max(from, -200), b = Math.min(to, END + 30);
          kit.quad(g, -WIDE, WIDE, a, b, kit.ink('--hzc-wood'));
          var seam = kit.ink('--hzc-coffee');
          for (var x = -WIDE; x < WIDE; x += 165) kit.quad(g, x, x + 4, a, b, seam, 0.5);
          kit.oval(g, 0, 2700, 460, 1500, kit.ink('--hzc-board'), 1);
          kit.oval(g, 0, 2700, 380, 1400, kit.ink('--hzc-pine'), 1);
        }
      };
      function n0(v) { return Math.round(v); }
    }
  };
})();
