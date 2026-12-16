/* =============================================================================
   Horizons Cafe, walked into on Cel Street, through a door in David
   Gray-Hammond's mountain cabin. Helen Edgar's ask, 2026-12-16: "create an
   annexe to david's mountain cabin with a cafe space and coffee shop for him
   to share everything on here https://horizons.neurohubcommunity.org/ ...
   posters up about everything on offer, tables and cosy arm chairs ... lots
   of plants around and mountain views of snowy mountains - not ai real wiki
   commons photos ... tables like an event ... wall display boards ... share
   on cel street and paper street".

   IT IS BUILT FOR DAVID (§163), at Helen's ask, and it is his to keep, change
   or send back. It is a drawing of the annexe for Cel Street, in the colours
   the room declares and nothing else, and it changes nothing on its page.

   A BRIGHT ROOM AT THE SUMMIT IN THE MORNING. White walls, a timber floor and
   beams, and daylight: the cabin it opens off is night, and this is its
   daylight half. THE WINDOWS ARE THE PAGE'S OWN PHOTOGRAPHS, lifted off it by
   kit.lift(): real photographs of the Dolomites from Wikimedia Commons, each
   with its maker and licence under it, never a picture made by a machine and
   never a drawing passed off as a view. The long one fills the far wall, and
   three armchairs face it.

   THE POSTER WALL, THE DISPLAY BOARDS AND THE TABLES ARE THE PAGE'S OWN TOO,
   lifted off it, so every poster and leaflet is the link it is there and
   nothing about Horizons is said here that the page does not say. A long
   table under a coffee-brown cloth stands in front of the tables' board,
   with leaflets and books on it, and a second by the counter. The counter
   has a coffee machine and cups; the room's own page hangs behind it, where
   a menu would.

   PLANTS EVERYWHERE: in terracotta pots on the floor, on the sills and the
   tables, and hung from the beams. Nobody is drawn.

   NOTHING MOVES and nothing makes a sound. Every colour is one the room
   declares (--hzc-*), by name; the door back is in the cabin's own. It keeps
   nothing, sends nothing and asks for nothing. tools/make-cel-street.py holds
   each of those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 11, 374761393) ^ Math.imul(j + 37, 668265263) ^ Math.imul(k + 41, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['horizons-cafe.html'] = {
    name: 'Horizons Cafe',
    from: 'the-mountain-cabin.html',
    // The signs are lettered in the room's own faces.
    faces: ['"Young Serif"', '"Atkinson Hyperlegible Next"'],
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box, cyl = kit.cyl;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
      var E = Math.PI / 2, LEFT = E, RIGHT = -E;
      var W = 14, D = 14, H = 3.5, L = -W / 2, R = W / 2, BACK = -D;
      var stops = [], s;

      function ball(r, sx, sy, sz, seg) { var g = new T.SphereGeometry(r, seg || 12, 9); g.scale(sx, sy, sz); return g; }
      // A lettered sign: a name, and under it a smaller line, on the felt
      // green of a display board in a timber frame.
      function sign(m, lines, w) {
        var h = w * 0.2, pw = 1024, ph = Math.round(pw * h / w);
        var map = kit.paper(pw, ph, function (c, cw, chh) {
          c.fillStyle = kit.ink('--hzc-board'); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink('--hzc-snow');
          c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = Math.round(chh * 0.4);
          c.font = '400 ' + px + 'px "Young Serif"';
          while (px > 12 && c.measureText(lines[0]).width > cw * 0.92) { px -= 2; c.font = '400 ' + px + 'px "Young Serif"'; }
          c.fillText(lines[0], cw / 2, chh * 0.36);
          c.fillStyle = kit.ink('--hzc-crema');
          var p2 = Math.round(chh * 0.2);
          c.font = p2 + 'px "Atkinson Hyperlegible Next"';
          while (p2 > 10 && c.measureText(lines[1]).width > cw * 0.92) { p2 -= 2; c.font = p2 + 'px "Atkinson Hyperlegible Next"'; }
          c.fillText(lines[1], cw / 2, chh * 0.76);
        });
        box(w + 0.1, h + 0.1, 0.04, M(m, at(0, 0, -0.024)), '--hzc-wood', false);
        kit.sheet(map, w, h, m);
      }
      // A terracotta pot, and in it either round leaves on long stalks or
      // tall pointed ones.
      function plant(x, y, z, k, kind, seed) {
        cyl(0.17 * k, 0.12 * k, 0.26 * k, at(x, y + 0.13 * k, z), '--hzc-terra', false, 14);
        cyl(0.19 * k, 0.19 * k, 0.04 * k, at(x, y + 0.27 * k, z), '--hzc-terra', false, 14);
        var n, a, d;
        if (kind === 'tall') {
          for (n = 0; n < 7; n++) {
            a = n / 7 * Math.PI * 2 + hash(n, seed, 1); d = 0.07 * k;
            var hh = (0.7 + hash(n, seed, 2) * 0.7) * k;
            kit.piece(new T.ConeGeometry(0.055 * k, hh, 5), at(x + Math.sin(a) * d, y + 0.27 * k + hh / 2, z + Math.cos(a) * d, a, 0.16), '--hzc-leaf', false);
          }
        } else {
          for (n = 0; n < 11; n++) {
            a = n / 11 * Math.PI * 2 + hash(n, seed, 3); d = (0.16 + hash(n, seed, 4) * 0.24) * k;
            var ly = y + (0.5 + hash(n, seed, 5) * 0.55) * k;
            kit.piece(ball(0.11 * k, 1, 0.3, 1), at(x + Math.sin(a) * d, ly, z + Math.cos(a) * d, a, 0.5), '--hzc-leaf', false);
            cyl(0.008 * k, 0.008 * k, ly - y - 0.27 * k, at(x + Math.sin(a) * d * 0.5, (ly + y + 0.27 * k) / 2, z + Math.cos(a) * d * 0.5), '--hzc-leaf', false, 4);
          }
        }
      }
      // A plant hung from a beam, trailing.
      function hung(x, z, seed) {
        var y = H - 0.95;
        cyl(0.006, 0.006, 0.8, at(x, H - 0.45, z), '--hzc-coffee', false, 4);
        cyl(0.17, 0.11, 0.2, at(x, y, z), '--hzc-terra', false, 12);
        for (var n = 0; n < 6; n++) {
          var a = n / 6 * Math.PI * 2 + hash(n, seed, 6), len = 3 + Math.floor(hash(n, seed, 7) * 4);
          for (var q = 0; q < len; q++) {
            var d = 0.16 + q * 0.035;
            kit.piece(ball(0.07, 1, 0.5, 1, 8), at(x + Math.sin(a) * d, y + 0.08 - q * 0.17, z + Math.cos(a) * d), '--hzc-leaf', false);
          }
        }
      }
      // A cup and saucer.
      function cup(x, y, z) {
        cyl(0.075, 0.075, 0.012, at(x, y + 0.006, z), '--hzc-snow', false, 14);
        cyl(0.045, 0.034, 0.07, at(x, y + 0.047, z), '--hzc-snow', false, 12);
        cyl(0.038, 0.038, 0.004, at(x, y + 0.083, z), '--hzc-coffee', false, 12);
      }

      // ── THE LIGHT: morning, at altitude ─────────────────────────────────
      kit.scene.background = kit.col('--hzc-sky');
      kit.scene.add(new T.HemisphereLight(kit.col('--hzc-snow'), kit.col('--hzc-paper'), 2.6));
      var sun = new T.DirectionalLight(kit.col('--hzc-paper'), 1.1);
      sun.position.set(5, 9, -3); kit.scene.add(sun);

      // ── THE ROOM: a timber floor, white walls, beams ────────────────────
      box(W, 0.1, D, at(0, -0.05, -D / 2), '--hzc-wood', false);
      for (s = 1; s < 14; s++) box(0.02, 0.012, D, at(L + s, 0.004, -D / 2), '--hzc-coffee', false);
      box(W + 0.4, 0.12, D + 0.4, at(0, H + 0.06, -D / 2), '--hzc-paper', false);
      box(0.12, H, D, at(L - 0.06, H / 2, -D / 2), '--hzc-paper', false);
      box(0.12, H, D, at(R + 0.06, H / 2, -D / 2), '--hzc-paper', false);
      box(W, H, 0.12, at(0, H / 2, BACK - 0.06), '--hzc-paper', false);
      box(W, H, 0.12, at(0, H / 2, 0.06), '--hzc-paper', false);
      for (s = 0; s < 5; s++) box(W, 0.2, 0.2, at(0, H - 0.1, -1.4 - s * 2.8), '--hzc-wood', false);
      // A skirting of timber round the foot of every wall.
      box(W, 0.16, 0.04, at(0, 0.08, BACK + 0.02), '--hzc-wood', false);
      box(0.04, 0.16, D, at(L + 0.02, 0.08, -D / 2), '--hzc-wood', false);
      box(0.04, 0.16, D, at(R - 0.02, 0.08, -D / 2), '--hzc-wood', false);

      // ── THE ROOM'S OWN PAGE, behind the counter where a menu would hang ──
      var PGW = 2.9, PGH = PGW * 800 / 1180, CZ = -2.9;
      var frame = kit.screen(1180, 800, PGW, at(R - 0.03, 1.28 + PGH / 2, CZ, RIGHT), 'Horizons Cafe’s own page, on the wall behind the counter');
      box(0.06, PGH + 0.16, PGW + 0.16, at(R - 0.01, 1.28 + PGH / 2, CZ), '--hzc-wood', false);
      // The counter: a timber front, a pale top, the machine, cups and a plant.
      box(0.7, 1.0, 3.6, at(R - 1.55, 0.5, CZ), '--hzc-board', false);
      box(0.86, 0.06, 3.76, at(R - 1.55, 1.03, CZ), '--hzc-wood', false);
      box(0.46, 0.42, 0.62, at(R - 1.5, 1.27, CZ - 1.1), '--hzc-ink', false);
      box(0.5, 0.05, 0.66, at(R - 1.5, 1.5, CZ - 1.1), '--hzc-rock', false);
      [-0.16, 0.16].forEach(function (dz) { cyl(0.02, 0.02, 0.12, at(R - 1.76, 1.2, CZ - 1.1 + dz), '--hzc-rock', false, 6); });
      for (s = 0; s < 5; s++) cup(R - 1.6 + (s % 2) * 0.16, 1.06, CZ - 0.3 + s * 0.2);
      plant(R - 1.5, 1.06, CZ + 1.4, 0.6, 'round', 3);
      // A cake stand under a glass dome, drawn plain.
      cyl(0.2, 0.2, 0.02, at(R - 1.55, 1.2, CZ + 0.75), '--hzc-snow', false, 18);
      cyl(0.03, 0.06, 0.14, at(R - 1.55, 1.12, CZ + 0.75), '--hzc-snow', false, 10);
      cyl(0.13, 0.13, 0.09, at(R - 1.55, 1.255, CZ + 0.75), '--hzc-cushion', false, 16);
      stops.push({ name: 'at the counter, the coffee machine and the cups on it, with the room’s own page on the wall behind where a menu would hang',
        x: R - 3.6, z: CZ, yaw: RIGHT, pitch: 0.06, page: kit.page, frame: frame });

      // ── THE WALLS: the page's own posters, boards and photographs ───────
      // (px wide, metres wide, px high at most; a long one scrolls in place.)
      function onWall(sel, n, m, w, ww, h) {
        return kit.lift(frame, sel, { w: w, ww: ww, h: h, n: n, m: m, cls: 'hzc-cel-lift' });
      }
      // The poster wall, on the left as you come in.
      var posters = onWall('.hzc-card.hzc-wall', 0, at(L + 0.03, 0.42, -3.3, LEFT), 1000, 3.7, 760);
      sign(at(L + 0.04, 3.28, -3.3, LEFT), ['The poster wall', 'one for everything Horizons offers'], 2.3);
      stops.push({ name: 'at the poster wall, a poster for each thing on Horizons, every one a link to it', x: L + 3.3, z: -3.3, yaw: LEFT, frame: posters.el });
      // A window between the posters and the boards.
      var winA = onWall('.hzc-plate', 1, at(L + 0.03, 0.75, -7.2, LEFT), 560, 2.3, 0);
      box(0.3, 0.06, 2.5, at(L + 0.15, 0.7, -7.2), '--hzc-wood', false);
      plant(L + 0.18, 0.73, -6.2, 0.4, 'round', 11);
      plant(L + 0.18, 0.73, -8.2, 0.4, 'tall', 12);
      stops.push({ name: 'at the window by the posters: a real photograph of a cable car station on a snowy ridge in the Dolomites, credited under itself', x: L + 2.8, z: -7.2, yaw: LEFT, frame: winA.el });
      // The display boards, at the far end of the left wall.
      var boards = onWall('.hzc-card.hzc-display', 0, at(L + 0.03, 0.42, -11.1, LEFT), 960, 3.5, 740);
      sign(at(L + 0.04, 3.2, -11.1, LEFT), ['The display boards', 'the courses, the tools, publishing, and what to watch'], 2.6);
      stops.push({ name: 'at the display boards: the courses, the tools, publishing, and what to watch and listen to, each line linked to where it was read', x: L + 3.3, z: -11.1, yaw: LEFT, frame: boards.el });
      // Two windows on the right wall, past the counter.
      var winB = onWall('.hzc-plate', 2, at(R - 0.03, 0.6, -7.3, RIGHT), 560, 2.3, 0);
      var winC = onWall('.hzc-plate', 3, at(R - 0.03, 0.75, -11.2, RIGHT), 560, 2.3, 0);
      [-7.3, -11.2].forEach(function (z, n) {
        box(0.3, 0.06, 2.5, at(R - 0.15, n ? 0.7 : 0.55, z), '--hzc-wood', false);
        plant(R - 0.18, n ? 0.73 : 0.58, z + 1.0, 0.4, n ? 'round' : 'tall', 20 + n);
        plant(R - 0.18, n ? 0.73 : 0.58, z - 1.0, 0.36, 'round', 24 + n);
      });
      stops.push({ name: 'at the window past the counter: a real photograph of three peaks side by side under a clear sky, credited under itself', x: R - 2.8, z: -7.3, yaw: RIGHT, frame: winB.el });
      stops.push({ name: 'at the window by the far corner: a real photograph of a small chapel in deep snow under a sharp peak, credited under itself', x: R - 2.8, z: -11.2, yaw: RIGHT, frame: winC.el });
      // The tall window, on the wall you came in through.
      var winD = onWall('.hzc-plate', 4, at(-4.3, 0.5, -0.03, Math.PI), 520, 2.1, 0);
      plant(-5.9, 0, -0.7, 1.1, 'tall', 31);
      plant(-2.7, 0, -0.6, 0.8, 'round', 32);

      // ── THE FAR WALL: the long window, and three armchairs facing it ────
      var long = onWall('.hzc-plate', 0, at(0, 0.5, BACK + 0.03), 1100, 5.4, 0);
      box(5.8, 0.07, 0.34, at(0, 0.45, BACK + 0.17), '--hzc-wood', false);
      [-2.5, -1.2, 1.3, 2.5].forEach(function (x, n) { plant(x, 0.49, BACK + 0.2, 0.36, n % 2 ? 'tall' : 'round', 40 + n); });
      var velvet = kit.cloth('velvet', '--hzc-chair', '--hzc-board', 4), knit = kit.cloth('knit', '--hzc-terra', '--hzc-coffee', 5),
          weave = kit.cloth('weave', '--hzc-cushion', '--hzc-wood', 6), pile = kit.cloth('pile', '--hzc-board', '--hzc-pine', 4);
      kit.fabric(new T.CylinderGeometry(3.6, 3.6, 0.03, 40), at(0, 0.016, BACK + 3.1), pile);
      var seats = [];
      function armchair(x, z, yaw, cloth, say) {
        var m = at(x, 0, z, yaw + Math.PI);
        [[-0.36, -0.3], [0.36, -0.3], [-0.36, 0.3], [0.36, 0.3]].forEach(function (p) { cyl(0.03, 0.025, 0.14, M(m, at(p[0], 0.07, p[1])), '--hzc-coffee', false, 6); });
        kit.fabric(new T.BoxGeometry(0.98, 0.28, 0.86), M(m, at(0, 0.28, 0)), cloth);
        kit.fabric(new T.BoxGeometry(0.98, 0.78, 0.2), M(m, at(0, 0.72, -0.36, 0, -0.14)), cloth);
        [-0.44, 0.44].forEach(function (dx) { kit.fabric(new T.BoxGeometry(0.18, 0.36, 0.8), M(m, at(dx, 0.52, 0.02)), cloth); });
        var pad = kit.fabric(ball(0.34, 1, 0.34, 1, 14), M(m, at(0, 0.47, 0.06)), cloth);
        kit.fabric(new T.BoxGeometry(0.4, 0.36, 0.12), M(m, at(0, 0.7, -0.2, 0, -0.3)), weave);
        var seat = kit.sit({ x: x, z: z, yaw: yaw, say: say, up: 'Get up out of the armchair', squash: pad,
          at: [kit.touch(1.0, 1.0, 0.9, at(x, 0.5, z))], sat: 'You sink into the armchair, a cup on the table beside you and the mountains in the window.' });
        seats.push(seat);
        return seat;
      }
      var AZ = BACK + 3.2;
      armchair(-2.5, AZ, 0.22, velvet, 'Sit in the blue armchair');
      armchair(0, AZ + 0.3, 0, knit, 'Sit in the rust armchair');
      armchair(2.5, AZ, -0.22, velvet, 'Sit in the other blue armchair');
      // A small round table between each pair, with cups and a plant.
      [-1.25, 1.25].forEach(function (x, n) {
        cyl(0.03, 0.03, 0.5, at(x, 0.25, AZ - 0.1), '--hzc-coffee', false, 8);
        cyl(0.2, 0.2, 0.02, at(x, 0.01, AZ - 0.1), '--hzc-coffee', false, 14);
        cyl(0.34, 0.34, 0.035, at(x, 0.52, AZ - 0.1), '--hzc-wood', false, 20);
        cup(x - 0.14, 0.54, AZ - 0.02); cup(x + 0.14, 0.54, AZ - 0.16);
        if (n) plant(x, 0.54, AZ - 0.3, 0.26, 'round', 50);
      });
      plant(L + 0.9, 0, BACK + 0.9, 1.4, 'tall', 51);
      plant(L + 1.9, 0, BACK + 0.7, 0.9, 'round', 52);
      plant(R - 0.9, 0, BACK + 0.9, 1.3, 'round', 53);
      plant(R - 1.9, 0, BACK + 0.7, 1.0, 'tall', 54);
      stops.push({ name: 'at the long window on the far wall: a real photograph of the whole snowy range, with three armchairs facing it', x: 0, z: BACK + 5.4, yaw: 0, pitch: 0.02, frame: long.el, acts: seats });

      // ── THE EVENT TABLES, in the middle of the room ─────────────────────
      // The page's own tables, on a board standing behind a long table laid
      // with leaflets and books under a coffee-brown cloth.
      var TX = -2.4, TZ = -6.6;
      var stall = onWall('.hzc-card.hzc-stall', 0, at(TX, 0.95, TZ - 0.5), 960, 3.0, 560);
      [-1.5, 1.5].forEach(function (dx) { box(0.08, 2.9, 0.08, at(TX + dx, 1.45, TZ - 0.56), '--hzc-wood', false); });
      box(3.1, 0.08, 0.1, at(TX, 0.9, TZ - 0.56), '--hzc-wood', false);
      sign(at(TX, 3.02, TZ - 0.5), ['The tables', 'pick up whatever you like'], 2.0);
      function eventTable(x, z, len, seed) {
        box(len, 0.05, 0.95, at(x, 0.76, z), '--hzc-wood', false);
        box(len + 0.04, 0.62, 0.02, at(x, 0.45, z + 0.48), '--hzc-coffee', false);
        [-1, 1].forEach(function (sd) { box(0.02, 0.62, 0.95, at(x + sd * (len / 2 + 0.01), 0.45, z), '--hzc-coffee', false); });
        var inks = ['--hzc-pine', '--hzc-paper', '--hzc-board', '--hzc-crema', '--hzc-coffee', '--hzc-snow'];
        var n = Math.floor(len / 0.42);
        for (var i = 0; i < n; i++) {
          var lx = x - len / 2 + 0.3 + i * (len - 0.6) / Math.max(1, n - 1), kind = (i + seed) % 4;
          if (kind === 0) {
            // a stack of books
            for (var b = 0; b < 3; b++) box(0.26 - b * 0.02, 0.045, 0.19, at(lx, 0.81 + b * 0.046, z - 0.05, (hash(i, b, seed) - 0.5) * 0.5), inks[(i + b * 2) % 6], false);
          } else if (kind === 1) {
            // a leaflet standing in a holder
            box(0.2, 0.3, 0.012, at(lx, 0.94, z - 0.12, 0, -0.2), inks[i % 6], false);
            box(0.22, 0.03, 0.08, at(lx, 0.8, z - 0.1), '--hzc-wood', false);
          } else if (kind === 2) {
            // a fan of leaflets lying flat
            for (var f = 0; f < 3; f++) box(0.15, 0.006, 0.21, at(lx - 0.07 + f * 0.07, 0.79 + f * 0.007, z + 0.12, (f - 1) * 0.3), inks[(i + f) % 6], false);
          } else {
            box(0.2, 0.3, 0.012, at(lx, 0.94, z - 0.2, 0.2, -0.2), inks[(i + 2) % 6], false);
            box(0.22, 0.03, 0.08, at(lx, 0.8, z - 0.18, 0.2), '--hzc-wood', false);
            cup(lx + 0.05, 0.785, z + 0.2);
          }
        }
      }
      eventTable(TX, TZ + 0.15, 3.5, 0);
      plant(TX + 1.5, 0.785, TZ - 0.12, 0.34, 'round', 60);
      plant(TX - 2.4, 0, TZ - 0.3, 1.0, 'tall', 61);
      stops.push({ name: 'at the tables, laid out like a stall at an event: the courses, the books and research, work, and what is free, every leaflet a link', x: TX, z: TZ + 3.1, yaw: 0, pitch: 0.03, frame: stall.el });
      // A second table by the counter, books and leaflets only.
      eventTable(2.9, -7.2, 2.6, 2);
      plant(2.9, 0.785, -7.5, 0.3, 'tall', 62);
      plant(4.6, 0, -6.6, 0.9, 'round', 63);

      // ── PLANTS HUNG FROM THE BEAMS, and a few more on the floor ─────────
      [[-4.2, -1.4], [3.4, -1.4], [-0.6, -4.2], [4.8, -4.2], [-5.0, -7.0], [0.9, -7.0], [-3.2, -9.8], [3.6, -9.8], [-0.4, -12.6], [5.2, -12.6], [-5.4, -12.6]].forEach(function (p, n) { hung(p[0], p[1], 70 + n); });
      plant(R - 0.8, 0, -0.8, 1.2, 'round', 90);
      plant(1.5, 0, -0.6, 0.9, 'tall', 91);
      plant(L + 0.7, 0, -5.5, 1.0, 'round', 92);
      plant(L + 0.7, 0, -9.0, 1.1, 'tall', 93);

      // ── THE DOOR BACK INTO THE CABIN, in the cabin's own night ──────────
      box(1.2, 2.2, 0.08, at(0, 1.1, -0.02), '--efw-night', false);
      box(1.4, 0.12, 0.14, at(0, 2.26, -0.05), '--efw-log', false);
      [-0.66, 0.66].forEach(function (dx) { box(0.12, 2.2, 0.14, at(dx, 1.1, -0.05), '--efw-log', false); });
      var ember = kit.flat(new T.PlaneGeometry(0.5, 0.34), at(0.1, 0.5, -0.07, Math.PI), '--efw-flame');
      ember.material.transparent = true; ember.material.opacity = 0.55;
      sign(at(0, 2.78, -0.08, Math.PI), ['David’s cabin', 'the way back, through the door'], 2.0);

      // ── WHERE TO STAND, in the order you would walk it ──────────────────
      stops.unshift({ name: 'just inside the door from David’s cabin: daylight, posters on the left, the counter on the right, tables in the middle, and the mountains in the far window', x: 0, z: -1.5, yaw: 0, pitch: 0.02 });
      stops.push({ name: 'at the tall window by the door: a real photograph of rock towers standing straight up out of the snow, credited under itself', x: -4.3, z: -2.9, yaw: Math.PI, frame: winD.el });
      stops.push({ name: 'back at the door into David’s cabin, the fire’s light in it', x: 0, z: -2.0, yaw: Math.PI, pitch: 0.02 });

      return {
        start: { x: 0, z: -1.5, yaw: 0 },
        bounds: { x: [L + 0.9, R - 0.9], z: [BACK + 1.2, -0.8] },
        stops: stops
      };
    }
  };
})();
