/* =============================================================================
   The Community Showground, walked into on Cel Street, through a field gate at
   the side of the Campgrounds. Helen Edgar's asks, 2026-12-17: "Create a
   community showground in stimpunks world", a stand for each place, and then
   "Build it in 3D".

   A MOWN FIELD ON SHOW DAY, UNDER A HIGH BRIGHT SKY (§164). The Campgrounds you
   come from are dusk and lit by nothing; this is midday and lit by the sun,
   and that is the gate: you step out of the cold field into a bright one. The
   grass is mown in stripes, a hedge runs all the way round, and the marquees
   stand in a horseshoe with their open fronts to the middle, where a
   fingerpost points to each of them.

   A MARQUEE FOR EACH STAND, its roof striped in that stand's own ink and the
   canvas, a flag of the same ink on its pole and the stand's name over its
   open front. INSIDE EACH IS THE STAND ITSELF, lifted off the page by
   kit.lift(): its posters, its board and its table of leaflets, every one the
   link it is there, so nothing about any place is said here that the page
   does not say. The names over the fronts and on the fingerpost are written
   into this file by tools/make-community-showground.py between csg:stands
   markers, never by hand.

   BUNTING runs from pole to pole in the stands' inks. The page itself is on a
   notice board by the gate. Nobody is drawn, nothing is judged (nothing to win,
   no ring, no rope to keep anybody out), nothing is sold.

   NOTHING MOVES and nothing makes a sound. Every colour is one the room
   declares (--csg-*), by name, and the gate back is in the Campgrounds' own.
   It keeps nothing, sends nothing and asks for nothing.
   tools/make-cel-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 13, 374761393) ^ Math.imul(j + 43, 668265263) ^ Math.imul(k + 47, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['community-showground.html'] = {
    name: 'The Community Showground',
    from: 'campgrounds.html',
    // The signs are lettered in the room's own faces.
    faces: ['"Patua One"', '"Andika"'],
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box, cyl = kit.cyl;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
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
      // The horseshoe grows with the stands: room for a marquee and a gap round three
      // quarters of a circle, never smaller than the first field's.
      var R = 3.2, WALL = 2.5, PEAK = 2.0, RING = Math.max(15, (STANDS.length - 1) * (2 * R + 1.8) / (1.5 * Math.PI));
      var C = { x: 0, z: -(RING + 6) }, HW = RING + R + 8, FAR = C.z - RING - R - 7;
      var stops = [], k;

      // A lettered board: a name, and under it a smaller line, in the
      // stand's ink with the paper's lettering.
      function sign(m, lines, w, ink) {
        var h = w * 0.24, pw = 1024, ph = Math.round(pw * h / w);
        var map = kit.paper(pw, ph, function (c, cw, chh) {
          c.fillStyle = kit.ink(ink); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink('--csg-paper');
          c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = Math.round(chh * (lines[1] ? 0.4 : 0.52));
          c.font = '400 ' + px + 'px "Patua One"';
          while (px > 12 && c.measureText(lines[0]).width > cw * 0.92) { px -= 2; c.font = '400 ' + px + 'px "Patua One"'; }
          c.fillText(lines[0], cw / 2, chh * (lines[1] ? 0.37 : 0.5));
          if (!lines[1]) return;
          var p2 = Math.round(chh * 0.2);
          c.font = p2 + 'px "Andika"';
          while (p2 > 10 && c.measureText(lines[1]).width > cw * 0.92) { p2 -= 2; c.font = p2 + 'px "Andika"'; }
          c.fillText(lines[1], cw / 2, chh * 0.76);
        });
        box(w + 0.1, h + 0.1, 0.04, M(m, at(0, 0, -0.024)), '--csg-pole', false);
        kit.sheet(map, w, h, m);
      }

      // ── THE LIGHT: midday, high and bright ──────────────────────────────
      kit.scene.background = kit.col('--csg-sky');
      kit.scene.add(new T.HemisphereLight(kit.col('--csg-paper'), kit.col('--csg-turf'), 2.4));
      var sun = new T.DirectionalLight(kit.col('--csg-paper'), 1.2);
      sun.position.set(8, 20, 6); kit.scene.add(sun);

      // ── THE FIELD: mown in stripes, a hedge all round ───────────────────
      box(2 * HW + 60, 0.1, -FAR + 60, at(0, -0.05, FAR / 2), '--csg-turf', false);
      for (k = -Math.ceil(HW / 3.6); k <= Math.ceil(HW / 3.6); k += 2) box(3.6, 0.012, -FAR, at(k * 3.6 / 2, 0.006, FAR / 2), '--csg-mown', false);
      function hedge(x0, z0, x1, z1) {
        var len = Math.hypot(x1 - x0, z1 - z0), yaw = Math.atan2(x1 - x0, z1 - z0);
        box(1.4, 1.8, len, at((x0 + x1) / 2, 0.9, (z0 + z1) / 2, yaw), '--csg-hedge', false);
        for (var b = 0; b < len / 1.6; b++) {
          var t = (b + 0.5) / (len / 1.6), bx = x0 + (x1 - x0) * t, bz = z0 + (z1 - z0) * t;
          var ball = new T.SphereGeometry(0.75 + hash(b, x0, z0) * 0.3, 8, 6); ball.scale(1, 0.7, 1);
          kit.piece(ball, at(bx, 1.75, bz), '--csg-hedge', false);
        }
      }
      hedge(-HW, 1, -2.2, 1); hedge(2.2, 1, HW, 1);
      hedge(-HW, 1, -HW, FAR); hedge(HW, 1, HW, FAR); hedge(-HW, FAR, HW, FAR);
      // A row of trees beyond the hedge, so the field has a far side.
      for (k = 0; k < 26; k++) {
        var a = k / 26 * Math.PI * 1.3 - Math.PI * 0.65, d = HW + 8 + hash(k, 1, 1) * 8;
        var tx = Math.sin(a) * d, tz = FAR / 2 - Math.cos(a) * d;
        cyl(0.2, 0.28, 2.2, at(tx, 1.1, tz), '--csg-pole', false, 6);
        var crown = new T.SphereGeometry(2 + hash(k, 1, 2) * 1.4, 10, 8); crown.scale(1, 0.85, 1);
        kit.piece(crown, at(tx, 3.6 + hash(k, 1, 3), tz), '--csg-hedge', false);
      }

      // ── THE GATE BACK, in the Campgrounds' own spruce and bark ──────────
      [-2.2, 2.2].forEach(function (x) { box(0.24, 1.7, 0.24, at(x, 0.85, 1), '--bark'); });
      // the gate stands open, swung back on its hinge
      var GA = 0.55, gx = -2.2 + Math.cos(GA), gz = 1 - Math.sin(GA);
      for (k = 0; k < 5; k++) box(2.0, 0.1, 0.06, at(gx, 0.25 + k * 0.28, gz, GA), '--bark', false);
      box(0.1, 1.24, 0.06, at(gx + Math.cos(GA) * 0.9, 0.8, gz - Math.sin(GA) * 0.9, GA), '--bark', false);
      sign(at(0, 2.3, 1.04, Math.PI), ['The Campgrounds', 'the way back, through the gate'], 2.0, '--csg-pole');

      // ── THE PAGE, on a notice board by the gate ─────────────────────────
      var PGW = 3.0, PGH = PGW * 800 / 1180, NY = 0.75 + PGH / 2, NA = 0.4, nb = at(-5, 0, -3.5, NA);
      [-1, 1].forEach(function (s) { box(0.18, NY + PGH / 2 + 0.4, 0.18, M(nb, at(s * (PGW / 2 + 0.15), (NY + PGH / 2 + 0.4) / 2, -0.06)), '--csg-pole'); });
      box(PGW + 0.26, PGH + 0.26, 0.08, M(nb, at(0, NY, -0.06)), '--csg-pole');
      box(PGW + 0.8, 0.1, 0.8, M(nb, at(0, NY + PGH / 2 + 0.45, 0.15, 0, 0.18)), '--csg-flag');
      var frame = kit.screen(1180, 800, PGW, M(nb, at(0, NY, 0)), 'The Community Showground’s own page, on the notice board by the gate');
      stops.push({ name: 'at the notice board by the gate, with the showground’s own page on it', x: -5 + Math.sin(NA) * 3.2, z: -3.5 + Math.cos(NA) * 3.2, yaw: NA, page: kit.page, frame: frame });

      // ── THE MARQUEES, in a horseshoe, their fronts to the middle ────────
      function marquee(s, i, n) {
        var th = (315 - i * 270 / Math.max(n - 1, 1)) * Math.PI / 180;
        var px = C.x + Math.sin(th) * RING, pz = C.z + Math.cos(th) * RING;
        var yaw = Math.atan2(C.x - px, C.z - pz), g = at(px, 0, pz, yaw), ink = INK(s.ink);
        var SEG = 14;                         // the panels round the wall
        for (var q = 0; q < SEG; q++) {
          var mid = (q + 0.5) / SEG * Math.PI * 2;
          var ang = Math.abs(((mid + Math.PI) % (Math.PI * 2)) - Math.PI);
          var pw = 2 * R * Math.sin(Math.PI / SEG) + 0.04, wm = M(g, at(Math.sin(mid) * R, 0, Math.cos(mid) * R, mid));
          if (ang < 0.7) {
            // the open front: the panels rolled up and tied under the valance
            cyl(0.12, 0.12, pw, M(wm, at(0, WALL - 0.32, 0, 0, 0, Math.PI / 2)), '--csg-canvas', false, 8);
          } else {
            box(pw, WALL, 0.05, M(wm, at(0, WALL / 2, 0)), '--csg-canvas', false);
          }
          box(pw, 0.26, 0.06, M(wm, at(0, WALL - 0.13, 0.02)), q % 2 ? ink : '--csg-paper', false);
        }
        // the roof, striped in the stand's ink and the canvas
        for (q = 0; q < 16; q++) {
          kit.piece(new T.ConeGeometry(R + 0.25, PEAK, 2, 1, true, q / 16 * Math.PI * 2, Math.PI * 2 / 16 + 0.01),
            M(g, at(0, WALL + PEAK / 2, 0)), q % 2 ? ink : '--csg-canvas', false);
        }
        // the canvas overhead, seen from inside, in the shade it makes
        kit.flat(new T.CircleGeometry(R, 28), M(g, at(0, WALL - 0.02, 0, 0, Math.PI / 2)), '--csg-shade');
        // the king pole and its flag
        cyl(0.07, 0.09, WALL + PEAK + 0.9, M(g, at(0, (WALL + PEAK + 0.9) / 2, -0.2)), '--csg-pole', false, 8);
        box(0.8, 0.5, 0.03, M(g, at(0.42, WALL + PEAK + 0.6, -0.2)), ink, false);
        // a strip of grass worn into the doorway, and the stand's name over it
        box(2.4, 0.015, 1.6, M(g, at(0, 0.01, R - 0.2)), '--csg-shade', false);
        sign(M(g, at(0, WALL + 0.32, R + 0.12)), [s.name], 2.4, ink);
        // THE STAND ITSELF, lifted off the page, at the back of the marquee
        var stand = LIFT(frame, s.ink, { w: 720, ww: 3.4, h: 860, n: 0, m: M(g, at(0, 0.2, -1.4)), cls: 'csg-cel-lift' });
        var fx = px + Math.sin(yaw) * (R + 1.2), fz = pz + Math.cos(yaw) * (R + 1.2);
        stops.push({ name: 'at the marquee of ' + s.name + ', its stand inside it: the posters, the board and the table of leaflets, every one a link',
          x: fx, z: fz, yaw: yaw, pitch: 0.02, frame: stand.el });
        // A stand whose people have a home on the street has a signpost to it
        // beside the doorway, and standing at it is the way through.
        if (s.room) {
          var sp = M(g, at(R + 0.95, 0, R - 0.1));
          cyl(0.06, 0.07, 2.1, M(sp, at(0, 1.05, 0)), '--csg-pole', false, 6);
          sign(M(sp, at(0, 1.75, 0.08)), [s.room.label, s.room.says], 1.6, ink);
          var sx = px + Math.sin(yaw) * (R + 2.4) + Math.cos(yaw) * (R + 0.95), sz = pz + Math.cos(yaw) * (R + 2.4) - Math.sin(yaw) * (R + 0.95);
          stops.push({ name: 'beside the marquee of ' + s.name + ', at the signpost: ' + s.room.label, room: s.room.says, page: s.room.href,
            x: sx, z: sz, yaw: yaw, pitch: 0.06 });
        }
        return { x: px, z: pz, top: WALL + PEAK + 0.9, yaw: yaw, ink: ink };
      }
      var tents = STANDS.map(function (s, i) { return marquee(s, i, STANDS.length); });

      // ── BUNTING from pole to pole, round the horseshoe ──────────────────
      for (k = 0; k + 1 < tents.length; k++) {
        var p0 = tents[k], p1 = tents[k + 1];
        var y0 = p0.top - 0.4, len = Math.hypot(p1.x - p0.x, p1.z - p0.z), ry = Math.atan2(p1.x - p0.x, p1.z - p0.z);
        var flags = Math.floor(len / 0.6);
        for (var f = 0; f <= flags; f++) {
          var t = f / flags, sag = Math.sin(t * Math.PI) * 1.1;
          var fx2 = p0.x + (p1.x - p0.x) * t, fz2 = p0.z + (p1.z - p0.z) * t, fy = y0 - sag;
          if (f < flags) {
            var t2 = (f + 1) / flags, nx = p0.x + (p1.x - p0.x) * t2, nz = p0.z + (p1.z - p0.z) * t2, ny = y0 - Math.sin(t2 * Math.PI) * 1.1;
            var seg = Math.hypot(nx - fx2, ny - fy, nz - fz2);
            cyl(0.012, 0.012, seg, M(at((fx2 + nx) / 2, (fy + ny) / 2, (fz2 + nz) / 2, ry), at(0, 0, 0, 0, Math.PI / 2 - Math.atan2(ny - fy, Math.hypot(nx - fx2, nz - fz2)))), '--csg-rope', false, 4);
          }
          if (f > 0 && f < flags) {
            var flag = new T.CircleGeometry(0.2, 3);
            kit.flat(flag, at(fx2, fy - 0.17, fz2, ry + Math.PI / 2, 0, -Math.PI / 2), tents[(k + f) % tents.length].ink);
            kit.flat(flag.clone(), at(fx2, fy - 0.17, fz2, ry - Math.PI / 2, 0, -Math.PI / 2), tents[(k + f) % tents.length].ink);
          }
        }
      }

      // ── THE FINGERPOST in the middle, an arm for every stand ────────────
      var STEP = Math.min(0.3, 3.2 / STANDS.length), TOP = 0.9 + STEP * STANDS.length;
      box(0.22, TOP + 0.35, 0.22, at(C.x, (TOP + 0.35) / 2, C.z), '--csg-pole');
      tents.forEach(function (t, i) {
        var ay = Math.atan2(t.x - C.x, t.z - C.z), am = at(C.x, TOP - i * STEP, C.z, ay - Math.PI / 2);
        var map = kit.paper(640, 100, function (c, cw, chh) {
          c.fillStyle = kit.ink(t.ink); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink('--csg-paper'); c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = 52; c.font = '400 ' + px + 'px "Patua One"';
          while (px > 12 && c.measureText(STANDS[i].name).width > cw * 0.9) { px -= 2; c.font = '400 ' + px + 'px "Patua One"'; }
          c.fillText(STANDS[i].name, cw / 2, chh / 2);
        });
        box(1.7, 0.27, 0.05, M(am, at(0.95, 0, 0)), t.ink, false);
        kit.sheet(map, 1.6, 0.25, M(am, at(0.95, 0, 0.03)));
        kit.sheet(map, 1.6, 0.25, M(am, at(0.95, 0, -0.03, Math.PI)));
      });
      stops.splice(1, 0, { name: 'at the fingerpost in the middle of the field, an arm pointing to every marquee', x: C.x, z: C.z + 5, yaw: 0, pitch: 0.12 });

      // ── HAY BALES to sit on, round the fingerpost ───────────────────────
      [[-3.2, 1.4, 0.4], [3.4, 1.2, -0.3], [-2.6, -3.6, 1.2], [2.8, -3.4, -1.1]].forEach(function (b) {
        cyl(0.55, 0.55, 1.1, at(C.x + b[0], 0.55, C.z + b[1], b[2], 0, Math.PI / 2), '--csg-gold');
      });

      stops.unshift({ name: 'just inside the gate from the Campgrounds: a mown field in bright sun, a marquee for every stand in a horseshoe, and bunting between them', x: 0, z: -1.5, yaw: 0, pitch: 0.04 });
      stops.push({ name: 'back at the gate into the Campgrounds', x: 0, z: -1.2, yaw: Math.PI, pitch: 0.04 });

      return {
        start: { x: 0, z: -1.5, yaw: 0 },
        bounds: { x: [-HW + 3, HW - 3], z: [FAR + 3, -0.8] },
        stops: stops
      };
    }
  };
})();
