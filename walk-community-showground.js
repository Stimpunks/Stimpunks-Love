/* =============================================================================
   The Community Showground, walked into on Paper Street, through a field gate
   at the side of the Campgrounds. Helen Edgar's asks, 2026-12-17: "Create a
   community showground in stimpunks world", a stand for each place, and then
   "Build it in 3D".

   A MOWN FIELD ON SHOW DAY (§164), drawn in card: a high pale sky, grass mown
   in stripes, a hedge along the far side with trees over it, and the marquees
   down both sides of a wide way between them, each with its roof striped in
   its own stand's ink and the canvas, a flag of that ink on its pole and its
   front open. THE STAND ITSELF stands in the doorway of each, lifted off the
   page onto a board: its posters, its board and its table of leaflets, every
   one the link it is there, so nothing about a place is said here that the
   page does not say. A long board scrolls in a frame of its own. The page is
   at the far end, on a notice board under a little roof.

   The stands' names and inks are written into this file by
   tools/make-community-showground.py between csg:stands markers, never by
   hand. Nobody is drawn, nothing is judged, nothing is sold.

   NOTHING MOVES. Every colour is one the room declares, by name. It keeps
   nothing, sends nothing and asks for nothing; its page arrives through Paper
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
  function put(s, name, attrs) { var e = el(name, attrs); s.appendChild(e); return e; }
  function n0(v) { return Math.round(v); }

  // A marquee, seen from the front: canvas walls, a pitched roof striped in
  // the stand's ink, a valance of scallops, the king pole with its flag, and
  // the front open on the shade inside.
  function marquee(w, h, ink) {
    var s = svg(w, h), roofTop = 120, eave = n0(h * 0.38), m = w / 2;
    put(s, 'rect', { x: m - 7, y: 10, width: 14, height: roofTop, fill: 'var(--csg-pole)' });
    put(s, 'path', { d: 'M' + (m + 7) + ' 14 H' + (m + 110) + ' L' + (m + 80) + ' 44 L' + (m + 110) + ' 74 H' + (m + 7) + ' Z', fill: 'var(' + ink + ')' });
    var stripes = 10;
    for (var i = 0; i < stripes; i++) {
      var x0 = 30 + (w - 60) * i / stripes, x1 = 30 + (w - 60) * (i + 1) / stripes;
      put(s, 'path', { d: 'M' + m + ' ' + roofTop + ' L' + n0(x0) + ' ' + eave + ' L' + n0(x1) + ' ' + eave + ' Z', fill: i % 2 ? 'var(--csg-canvas)' : 'var(' + ink + ')' });
    }
    put(s, 'rect', { x: 40, y: eave, width: w - 80, height: h - eave, fill: 'var(--csg-canvas)' });
    put(s, 'rect', { x: 120, y: eave + 30, width: w - 240, height: h - eave - 30, fill: 'var(--csg-shade)' });
    var sc = 'M30 ' + eave;
    for (var x = 30; x < w - 30; x += 50) sc += ' Q' + (x + 25) + ' ' + (eave + 54) + ' ' + Math.min(x + 50, w - 30) + ' ' + eave;
    put(s, 'path', { d: sc + ' Z', fill: 'var(' + ink + ')' });
    // the walls rolled up and tied either side of the opening
    [90, w - 90].forEach(function (cx) { put(s, 'rect', { x: cx - 20, y: eave + 30, width: 40, height: 70, rx: 20, fill: 'var(--csg-canvas)', stroke: 'var(--csg-line)', 'stroke-width': 3 }); });
    return s;
  }
  // A signpost to a stand's home elsewhere on the street: a post and a board
  // in the stand's ink. The words are the way's own, laid over it.
  function signpost(w, h, ink) {
    var s = svg(w, h), m = w / 2;
    put(s, 'rect', { x: m - 9, y: 40, width: 18, height: h - 40, fill: 'var(--csg-pole)' });
    put(s, 'rect', { x: 6, y: 20, width: w - 12, height: 250, rx: 18, fill: 'var(' + ink + ')' });
    put(s, 'rect', { x: 20, y: 34, width: w - 40, height: 222, rx: 12, fill: 'var(--csg-paper)' });
    return s;
  }
  // Bunting: a rope with flags in every stand's ink.
  function bunting(w, inks) {
    var s = svg(w, 160);
    put(s, 'path', { d: 'M0 20 Q' + (w / 2) + ' 120 ' + w + ' 20', fill: 'none', stroke: 'var(--csg-rope)', 'stroke-width': 4 });
    var n = Math.floor(w / 70);
    for (var i = 1; i < n; i++) {
      var t = i / n, x = w * t, y = 20 + 200 * t * (1 - t);
      put(s, 'path', { d: 'M' + n0(x - 22) + ' ' + n0(y) + ' H' + n0(x + 22) + ' L' + n0(x) + ' ' + n0(y + 46) + ' Z', fill: 'var(' + inks[i % inks.length] + ')' });
    }
    return s;
  }
  // The hedge along the far side, with trees over it.
  function hedge(w, h) {
    var s = svg(w, h);
    for (var x = 0, k = 0; x < w + 200; x += 260 + (k * 53) % 120, k++) {
      put(s, 'rect', { x: x - 14, y: h - 420, width: 28, height: 300, fill: 'var(--csg-pole)' });
      put(s, 'ellipse', { cx: x, cy: h - 470 - (k * 37) % 90, rx: 150 + (k * 29) % 60, ry: 130, fill: 'var(--csg-hedge)' });
    }
    put(s, 'rect', { x: 0, y: h - 200, width: w, height: 200, rx: 60, fill: 'var(--csg-hedge)' });
    return s;
  }
  // The notice board at the far end, under a little roof.
  function noticeLegs(w, h, ph) {
    var s = svg(w, h);
    put(s, 'rect', { x: 40, y: 0, width: 30, height: h, fill: 'var(--csg-pole)' });
    put(s, 'rect', { x: w - 70, y: 0, width: 30, height: h, fill: 'var(--csg-pole)' });
    put(s, 'rect', { x: 0, y: 40, width: w, height: ph + 40, rx: 8, fill: 'var(--csg-pole)' });
    put(s, 'path', { d: 'M-10 44 L' + (w / 2) + ' 0 L' + (w + 10) + ' 44 Z', fill: 'var(--csg-flag)' });
    return s;
  }
  // A hay bale to sit on.
  function bale(w, h) {
    var s = svg(w, h);
    put(s, 'rect', { x: 0, y: 0, width: w, height: h, rx: 18, fill: 'var(--csg-gold)' });
    [0.33, 0.66].forEach(function (t) { put(s, 'path', { d: 'M' + n0(w * t) + ' 0 V' + h, stroke: 'var(--csg-rope)', 'stroke-width': 6 }); });
    return s;
  }

  window.lovePaperRooms = window.lovePaperRooms || {};
  window.lovePaperRooms['community-showground.html'] = {
    prefix: 'csg-walk',
    from: 'campgrounds.html',
    build: function (kit) {
      var F = kit.F;
      // csg:stands:begin
      var STANDS = [{"name": "Horizons Cafe", "ink": "fir", "room": {"href": "horizons-cafe.html", "label": "Go up to Horizons Cafe", "says": "the whole room, at the top of the cable car"}}, {"name": "Autistic Realms Retreat", "ink": "rose", "room": {"href": "faery-yurt.html", "label": "Walk over to the Faery Yurt", "says": "Helen’s own home on the campgrounds"}}, {"name": "Grove Gathering", "ink": "moss", "room": {"href": "the-bough-house.html", "label": "Walk over to the Bough House", "says": "Jess’s tree house on the campgrounds"}}, {"name": "Stimpunks Offerings", "ink": "flag", "room": {"href": "solarpunk-hermitage.html", "label": "Walk over to the Solarpunk Hermitage", "says": "Ryan’s cabin on the campgrounds"}}, {"name": "Aut Collab Cafe", "ink": "tea"}, {"name": "Thriving Autistic Tea House", "ink": "sea"}, {"name": "AMASE Atrium", "ink": "heather", "room": {"href": "luis-burrow.html", "label": "Walk over to Luis’s Burrow", "says": "Luis’s home on the campgrounds"}}, {"name": "Writing the Dawn", "ink": "dawn"}, {"name": "Jade Farrington", "ink": "jade"}, {"name": "Courtney Chameleon", "ink": "chameleon"}, {"name": "Bex Milgate", "ink": "bex"}, {"name": "Melanie Gruben Therapy", "ink": "melanie"}, {"name": "Laura Hellfeld", "ink": "laura"}, {"name": "Aurora Autistic Consulting", "ink": "aurora"}, {"name": "Tigger Pritchard", "ink": "tigger"}, {"name": "The Sensory Projects", "ink": "sensory"}, {"name": "Viv Dawes Autistic Advocate", "ink": "viv"}, {"name": "Randimals", "ink": "randimals"}, {"name": "Spectrum Space", "ink": "spectrum"}];
      function INK(k) { return { fir: '--csg-fir', rose: '--csg-rose', moss: '--csg-moss', flag: '--csg-flag', tea: '--csg-tea', sea: '--csg-sea', heather: '--csg-heather', dawn: '--csg-dawn', jade: '--csg-jade', chameleon: '--csg-chameleon', bex: '--csg-bex', melanie: '--csg-melanie', laura: '--csg-laura', aurora: '--csg-aurora', tigger: '--csg-tigger', sensory: '--csg-sensory', viv: '--csg-viv', randimals: '--csg-randimals', spectrum: '--csg-spectrum' }[k]; }
      function LIFT(from, k, o) {
        switch (k) {
          case 'fir': return kit.lift(from, '.csg-stand.csg-stand--fir', o);
          case 'rose': return kit.lift(from, '.csg-stand.csg-stand--rose', o);
          case 'moss': return kit.lift(from, '.csg-stand.csg-stand--moss', o);
          case 'flag': return kit.lift(from, '.csg-stand.csg-stand--flag', o);
          case 'tea': return kit.lift(from, '.csg-stand.csg-stand--tea', o);
          case 'sea': return kit.lift(from, '.csg-stand.csg-stand--sea', o);
          case 'heather': return kit.lift(from, '.csg-stand.csg-stand--heather', o);
          case 'dawn': return kit.lift(from, '.csg-stand.csg-stand--dawn', o);
          case 'jade': return kit.lift(from, '.csg-stand.csg-stand--jade', o);
          case 'chameleon': return kit.lift(from, '.csg-stand.csg-stand--chameleon', o);
          case 'bex': return kit.lift(from, '.csg-stand.csg-stand--bex', o);
          case 'melanie': return kit.lift(from, '.csg-stand.csg-stand--melanie', o);
          case 'laura': return kit.lift(from, '.csg-stand.csg-stand--laura', o);
          case 'aurora': return kit.lift(from, '.csg-stand.csg-stand--aurora', o);
          case 'tigger': return kit.lift(from, '.csg-stand.csg-stand--tigger', o);
          case 'sensory': return kit.lift(from, '.csg-stand.csg-stand--sensory', o);
          case 'viv': return kit.lift(from, '.csg-stand.csg-stand--viv', o);
          case 'randimals': return kit.lift(from, '.csg-stand.csg-stand--randimals', o);
          case 'spectrum': return kit.lift(from, '.csg-stand.csg-stand--spectrum', o);
        }
      }
      // csg:stands:end
      var sw = Math.min(kit.W - 24, 940), sh = kit.H - 24;
      var eye = sh / 2 + 30, UP = 120;
      var GAP = 1100, FIRST = 900;
      var END = FIRST + Math.ceil(STANDS.length / 2) * GAP + 600 + F;
      var decor = [];
      var inks = STANDS.map(function (s) { return INK(s.ink); });

      decor.push(kit.item(hedge(9000, 1100), { x: 0, z: END + 1600, w: 9000, h: 1100 }));
      decor.push(kit.item(noticeLegs(sw + 60, sh + UP + 60, sh), { x: 0, z: END + 10, w: sw + 60, h: sh + UP + 60 }));

      // The page first, because every stand is lifted off it.
      var page = kit.screen(kit.page, 'The Community Showground’s own page, on the notice board at the far end');

      var stops = [kit.stop({ name: 'just inside the gate from the Campgrounds: a mown field in bright sun, a marquee for every stand down both sides, bunting between them, and the showground’s own page at the far end', spot: { x: 0, z: 0 } })];
      var MW = 1200, MH = 1300;
      STANDS.forEach(function (s, i) {
        var side = i % 2 ? 1 : -1, z = FIRST + Math.floor(i / 2) * GAP + (i % 2) * GAP / 2;
        var x = side * 1250, turn = side < 0 ? kit.LEFT / 2.6 : kit.RIGHT / 2.6, ink = INK(s.ink);
        var tent = kit.item(marquee(MW, MH, ink), { x: x, z: z + 40, w: MW, h: MH, turn: turn });
        decor.push(tent);
        var board = LIFT(page, s.ink, { x: x - side * 40, y: 60, z: z, w: 760, turn: turn, cls: 'csg-walk-board' });
        stops.push(kit.stop({ name: 'at the marquee of ' + s.name + ', its stand in the doorway: the posters, the board and the table of leaflets, every one a link',
          spot: kit.front(board, F * 1.3), link: { focus: function (o) { var a = board.el.querySelector('a'); if (a) a.focus(o); } } }, board));
        if (s.room) {
          var post = kit.door(s.room.href, { art: signpost(420, 760, ink), name: s.room.label, no: s.room.says, label: 'csg-walk-way', cls: 'csg-walk-post',
                                             x: side * 520, z: z - 420, w: 420, h: 760, turn: turn });
          decor.push(post);
          stops.push(kit.stop({ name: 'beside the marquee of ' + s.name + ', at the signpost: ' + s.room.label, spot: kit.front(post), link: post.link }, post));
        }
      });
      // Bunting across the way between each pair, and bales to sit on.
      for (var z = FIRST + 300; z < END - 600; z += GAP) {
        decor.push(kit.item(bunting(2400, inks), { x: 0, z: z, y: MH - 260, w: 2400, h: 160 }));
      }
      [[-640, FIRST + 1500], [680, FIRST + 2600], [-660, FIRST + 3700]].forEach(function (p) {
        if (p[1] < END - 400) decor.push(kit.item(bale(300, 170), { x: p[0], z: p[1], w: 300, h: 170 }));
      });

      var notice = kit.item(page, { x: 0, z: END, y: UP, w: sw, h: sh, cls: 'csg-walk-page' });
      stops.push(kit.stop({ name: 'at the far end, at the notice board with the showground’s own page on it', spot: kit.front(notice), link: page }, notice));

      return {
        cls: 'csg-walk',
        eye: eye,
        horizon: 0.5,
        start: { x: 0, z: 0 },
        stops: stops,
        decor: decor,
        arrive: 'A mown field in bright sun, a marquee for every stand down both sides. The showground’s own page is on the notice board at the far end.',
        bounds: function () { return { x: [-900, 900], z: [0, END - F * 0.6] }; },
        // Grass mown in stripes, the way between the marquees worn pale.
        ground: function (g, from, to) {
          kit.quad(g, -6000, 6000, from, to, kit.ink('--csg-turf'));
          var mown = kit.ink('--csg-mown');
          for (var x = -6000; x < 6000; x += 600) kit.quad(g, x, x + 300, Math.max(from, -200), Math.min(to, END + 1600), mown);
          kit.quad(g, -260, 260, Math.max(from, 0), Math.min(to, END), kit.ink('--csg-shade'), 0.6);
        }
      };
    }
  };
})();
