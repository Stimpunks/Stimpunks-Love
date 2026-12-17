/* =============================================================================
   Luis's Burrow, walked into on Paper Street: pitch 07 on the campgrounds,
   Luis's, a surprise from Helen Edgar. Helen's ask, 2026-12-17: "build luis's
   burrow in 3d too".

   IT IS THE BURROW'S WORLD AND NOBODY ELSE'S (§149): a cave dug in under the
   roots of an old tree, cut out of card. The walls are dark earth with moss on
   them, the roots come down from the ceiling, and THE ONLY LIGHT IS THE WOOD,
   behind you through the round mouth, lying in a pale patch across the floor.
   Everything inside is soft: cushions and blankets heaped to the walls, a fox
   asleep on the orange blanket, two rabbits on the long cushion, an owl on a
   root and pumpkins by the basket. The burrow's own page hangs on the back
   wall; the coffee machine, the bookshelf, the basket of fidgets and the
   telly are lifted off it onto the walls either side, and work as they do
   there (the basket through luis-burrow.js, the telly's rack through
   rack.js, nothing playing until it is pressed).

   NOTHING MOVES. Every colour is one §149 declares, by name. It keeps
   nothing, sends nothing and fetches nothing; its page arrives through Paper
   Street's screen(). The scene is ours, and Luis's and Helen's to keep or
   send back. tools/make-paper-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';

  function seeded(n) {
    return function () {
      n = (n + 0x6D2B79F5) | 0;
      var t = Math.imul(n ^ (n >>> 15), 1 | n);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  function el(name, attrs) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }
  function svg(w, h) {
    return el('svg', { viewBox: '0 0 ' + w + ' ' + h, width: w, height: h, 'aria-hidden': 'true', focusable: 'false' });
  }

  // A stretch of the burrow's wall: dark earth, moss on it, and roots coming
  // down over it from the ceiling.
  function wall(r, w, h) {
    var s = svg(w, h);
    s.appendChild(el('rect', { x: 0, y: 0, width: w, height: h, fill: 'var(--lbw-wall)' }));
    for (var i = 0; i < w * h / 60000; i++) {
      s.appendChild(el('ellipse', { cx: r() * w, cy: h * 0.25 + r() * h * 0.65, rx: 40 + r() * 70, ry: 24 + r() * 30, fill: r() > 0.5 ? 'var(--lbw-felt)' : 'var(--lbw-moss-2)', opacity: '0.9' }));
    }
    for (i = 0; i < w / 120; i++) {
      var x = r() * w, d = 80 + r() * 200;
      s.appendChild(el('path', { d: 'M' + x + ' 0 q' + (20 - r() * 40) + ' ' + d / 2 + ' ' + (r() * 30 - 15) + ' ' + d, fill: 'none', stroke: 'var(--lbw-root)', 'stroke-width': 8 + r() * 10, 'stroke-linecap': 'round' }));
    }
    return s;
  }

  // The nest: a heap of cushions and blankets, a button in each cushion.
  function nest(r, w, h) {
    var s = svg(w, h), C = ['var(--lbw-cushion)', 'var(--lbw-cushion-2)', 'var(--lbw-felt)', 'var(--lbw-blanket)'];
    s.appendChild(el('ellipse', { cx: w / 2, cy: h - 40, rx: w / 2 - 6, ry: 40, fill: 'var(--lbw-blanket)' }));
    for (var i = 0; i < 7; i++) {
      var cx = 60 + r() * (w - 120), cy = h - 60 - r() * (h - 130), rx = 50 + r() * 40;
      s.appendChild(el('ellipse', { cx: cx, cy: cy, rx: rx, ry: rx * 0.55, fill: C[i % C.length], stroke: 'var(--lbw-ink-2)', 'stroke-width': 3 }));
      s.appendChild(el('circle', { cx: cx, cy: cy, r: 6, fill: 'var(--lbw-ink-2)' }));
    }
    return s;
  }

  // The fox, asleep on the orange blanket, nose under tail.
  function fox(w, h) {
    var s = svg(w, h);
    s.appendChild(el('ellipse', { cx: w / 2, cy: h - 22, rx: w / 2 - 4, ry: 22, fill: 'var(--lbw-blanket)' }));
    s.appendChild(el('ellipse', { cx: w / 2, cy: h - 52, rx: w * 0.33, ry: 30, fill: 'var(--lbw-fox)' }));
    s.appendChild(el('path', { d: 'M' + (w * 0.2) + ' ' + (h - 46) + ' q' + (w * 0.3) + ' 40 ' + (w * 0.62) + ' 6', fill: 'none', stroke: 'var(--lbw-fox)', 'stroke-width': 26, 'stroke-linecap': 'round' }));
    s.appendChild(el('circle', { cx: w * 0.84, cy: h - 40, r: 10, fill: 'var(--lbw-fluff)' }));
    s.appendChild(el('path', { d: 'M' + (w * 0.24) + ' ' + (h - 76) + ' l10 -22 l10 22 Z', fill: 'var(--lbw-fox)' }));
    return s;
  }

  // Two rabbits together on the long cushion.
  function rabbits(w, h) {
    var s = svg(w, h);
    s.appendChild(el('rect', { x: 4, y: h - 50, width: w - 8, height: 46, rx: 23, fill: 'var(--lbw-cushion-2)' }));
    [w * 0.36, w * 0.64].forEach(function (cx) {
      s.appendChild(el('ellipse', { cx: cx, cy: h - 74, rx: 36, ry: 30, fill: 'var(--lbw-fluff)' }));
      s.appendChild(el('circle', { cx: cx + 18, cy: h - 104, r: 20, fill: 'var(--lbw-fluff)' }));
      s.appendChild(el('rect', { x: cx + 10, y: h - 160, width: 9, height: 44, rx: 4, fill: 'var(--lbw-fluff)' }));
      s.appendChild(el('rect', { x: cx + 22, y: h - 156, width: 9, height: 40, rx: 4, fill: 'var(--lbw-fluff)' }));
    });
    return s;
  }

  // The owl on its root, and pumpkins by the basket.
  function owl(w, h) {
    var s = svg(w, h);
    s.appendChild(el('path', { d: 'M0 ' + (h - 20) + ' Q' + (w / 2) + ' ' + (h - 50) + ' ' + w + ' ' + (h - 14), fill: 'none', stroke: 'var(--lbw-root)', 'stroke-width': 22, 'stroke-linecap': 'round' }));
    s.appendChild(el('ellipse', { cx: w / 2, cy: h - 80, rx: 34, ry: 46, fill: 'var(--lbw-owl)' }));
    s.appendChild(el('circle', { cx: w / 2, cy: h - 132, r: 26, fill: 'var(--lbw-owl)' }));
    return s;
  }
  function pumpkins(w, h) {
    var s = svg(w, h);
    [[w * 0.3, 'var(--lbw-blanket)', 46], [w * 0.62, 'var(--lbw-blanket)', 36], [w * 0.82, 'var(--lbw-wood-2)', 32]].forEach(function (p) {
      s.appendChild(el('ellipse', { cx: p[0], cy: h - p[2] * 0.8, rx: p[2] * 1.25, ry: p[2] * 0.8, fill: p[1], stroke: 'var(--lbw-ink-2)', 'stroke-width': 3 }));
      s.appendChild(el('rect', { x: p[0] - 4, y: h - p[2] * 1.7 - 14, width: 8, height: 18, fill: 'var(--lbw-root)' }));
    });
    return s;
  }
  // A board on a root by the mouth, the way to the showground.
  function waypost(w, h) {
    var s = svg(w, h);
    s.appendChild(el('rect', { x: w / 2 - 10, y: 150, width: 20, height: h - 150, fill: 'var(--lbw-root)' }));
    s.appendChild(el('rect', { x: 6, y: 6, width: w - 12, height: 170, rx: 14, fill: 'var(--lbw-moss)', stroke: 'var(--lbw-root)', 'stroke-width': 6 }));
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['luis-burrow.html'] = {
    prefix: 'lbw-walk',
    from: 'campgrounds.html',
    build: function (kit) {
      var r = seeded(149);
      var F = kit.F;
      var sw = Math.min(kit.W - 24, 1000), sh = kit.H - 24;
      var END = 1900 + F;                       // the back wall
      var HALF = 1000, eye = sh / 2, decor = [];
      var WH = Math.max(sh + 200, 820);

      decor.push(kit.item(wall(r, HALF * 2 + 300, WH), { x: 0, z: END + 20, w: HALF * 2 + 300, h: WH }));
      decor.push(kit.item(wall(r, END + 300, WH), { x: -HALF, z: (END + 300) / 2, w: END + 300, h: WH, turn: kit.LEFT }));
      decor.push(kit.item(wall(r, END + 300, WH), { x: HALF, z: (END + 300) / 2, w: END + 300, h: WH, turn: kit.RIGHT }));
      var heap = kit.item(nest(r, 900, 300), { x: 0, z: END * 0.42, w: 900, h: 300 });
      decor.push(heap);
      var curled = kit.item(fox(320, 170), { x: -380, z: END * 0.3, w: 320, h: 170 });
      decor.push(curled);
      var bunnies = kit.item(rabbits(360, 200), { x: 460, z: END * 0.5, w: 360, h: 200, turn: kit.RIGHT / 4 });
      decor.push(bunnies);
      decor.push(kit.item(owl(260, 300), { x: -520, z: END * 0.55, y: WH - 360, w: 260, h: 300 }));
      decor.push(kit.item(pumpkins(320, 140), { x: -700, z: END * 0.72, w: 320, h: 140, turn: kit.LEFT / 3 }));

      // Helen Edgar's ask, 2026-12-17: the way to the Community Showground, where AMASE has a stand.
      var fair = kit.door('community-showground.html', { art: waypost(400, 420), name: 'Out to the showground', no: 'The Community Showground', label: 'lbw-walk-way', cls: 'lbw-walk-post',
                                                         x: 640, z: 1150, w: 400, h: 420, turn: kit.RIGHT / 4 });
      decor.push(fair);

      // The page first among the lifts, because every lift comes off it.
      var page = kit.screen(kit.page, 'Luis’s Burrow’s own page, on the back wall');
      var frame = kit.item(page, { x: 0, z: END, w: sw, h: sh, cls: 'lbw-walk-frame' });
      var coffee = kit.lift(page, '.lbw-part.lbw-coffee', { x: HALF - 30, y: 80, z: END * 0.72, w: 760, turn: kit.RIGHT, cls: 'lbw-walk-board' });
      var shelf = kit.lift(page, '.lbw-part.lbw-bookshelf', { x: HALF - 30, y: 80, z: END * 0.32, w: 760, turn: kit.RIGHT, cls: 'lbw-walk-board' });
      var telly = kit.lift(page, '.lbw-tv', { x: -HALF + 30, y: 80, z: END * 0.32, w: 860, turn: kit.LEFT, cls: 'lbw-walk-board' });
      var basket = kit.lift(page, '.lbw-part.lbw-basket', { x: -HALF + 30, y: 80, z: END * 0.82, w: 760, turn: kit.LEFT, cls: 'lbw-walk-board' });
      kit.wire(page, 'rack.js');
      kit.wire(page, 'luis-burrow.js');

      var stops = [
        kit.stop({ name: 'just inside the round mouth, out of the wood, the cushions heaped ahead', spot: { x: 0, z: 0 } }),
        kit.stop({ name: 'by the post at the mouth, the way out to the Community Showground, where AMASE has a stand', spot: kit.front(fair, 620), link: fair.link }, fair),
        kit.stop({ name: 'by the fox, asleep on the orange blanket, nose under tail', spot: kit.front(curled, 600) }, curled),
        kit.stop({ name: 'at the telly on the west wall, with what is on it', spot: kit.front(telly, F * 1.2) }, telly),
        kit.stop({ name: 'at the bookshelf on the east wall', spot: kit.front(shelf, F * 1.2) }, shelf),
        kit.stop({ name: 'by the two rabbits on the long cushion', spot: kit.front(bunnies, 600) }, bunnies),
        kit.stop({ name: 'at the coffee machine and its beans, on the east wall', spot: kit.front(coffee, F * 1.2) }, coffee),
        kit.stop({ name: 'at the basket of fidgets, by the pumpkins', spot: kit.front(basket, F * 1.2) }, basket),
        kit.stop({ name: 'at the back wall, with the burrow’s own page on it', spot: { x: 0, z: END - F }, link: page }, frame)
      ];

      return {
        cls: 'lbw-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'Its own page hangs on the back wall, past the cushions.',
        bounds: function () { return { x: [-HALF + 200, HALF - 200], z: [0, END - F] }; },
        ground: function (g, near, far) {
          kit.quad(g, -4000, 4000, near, far, kit.ink('--lbw-wood-2'));
          kit.quad(g, -HALF, HALF, -200, END + 20, kit.ink('--lbw-wall'));
          // Blankets one over another, to the walls.
          kit.quad(g, -HALF + 80, -60, END * 0.2, END * 0.62, kit.ink('--lbw-blanket'));
          kit.quad(g, 40, HALF - 80, END * 0.25, END * 0.7, kit.ink('--lbw-cushion-2'));
          kit.quad(g, -500, 500, END * 0.6, END * 0.95, kit.ink('--lbw-felt'));
          // The wood's light, lying in through the mouth.
          kit.oval(g, 0, 300, 420, 260, kit.ink('--lbw-sun'), 0.5);
        }
      };
    }
  };
})();
