/* =============================================================================
   Luis's Burrow, walked into on Cel Street. Helen Edgar's ask, 2026-12-17:
   "build luis's burrow in 3d too". Pitch 07 on the campgrounds, Luis's, a
   surprise from Helen, through its post in the field.

   IT IS THE BURROW'S WORLD AND NOBODY ELSE'S (§149): a cave dug in under the
   roots of an old tree. The roots come through the ceiling, the walls are dark
   earth with moss on them, and THE ONLY LIGHT IS THE WOOD: the round mouth
   looks out on it, bright green in the afternoon, and the daylight comes in
   and lies across the floor. Everything inside is soft: no chair and no
   table, only cushions and blankets, orange, apricot and moss green, heaped
   as deep as you like, and pumpkins by the basket. A fox is curled asleep on
   the orange blanket, two rabbits sit together on the long cushion, an owl
   dozes on a root and a dormouse is asleep in a fold of the green blanket.

   ITS PARTS ARE LIFTED OFF ITS PAGE, so they say and do here what they say
   and do there: the coffee machine and its beans on the east wall, the
   bookshelf, the basket of fidgets (wired to luis-burrow.js, so a squeeze
   answers on the toy you pressed), and the telly on the west wall with its
   rack (wired to rack.js, so nothing plays until it is pressed). The room's
   own page hangs on the back wall, facing the mouth.

   NOTHING MOVES. Every colour is one §149 declares, by name. It keeps
   nothing, sends nothing and fetches nothing; its page arrives through Cel
   Street's screen(). The scene is ours, drawn from the page's own words, and
   Luis's and Helen's to keep or send back. tools/make-cel-street.py holds
   each of those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 23, 374761393) ^ Math.imul(j + 61, 668265263) ^ Math.imul(k + 67, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['luis-burrow.html'] = {
    name: 'Luis’s Burrow',
    from: 'campgrounds.html',
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
      var R = 4.4, H = 2.7, SEG = 18;
      // A point on the wall at angle th (0 is the back of the burrow, which
      // faces the mouth), and the turn that faces into the burrow from there.
      var wallAt = function (th, r, y) { return at(r * Math.sin(th), y, -r * Math.cos(th), -th); };

      // THE LIGHT IS THE WOOD's: green afternoon outside the mouth, and the
      // daylight coming in low across the floor. Inside, only what it reaches.
      kit.scene.background = kit.col('--lbw-wood');
      kit.scene.add(new T.HemisphereLight(kit.col('--lbw-glow'), kit.col('--lbw-wall'), 1.1));
      var sun = new T.DirectionalLight(kit.col('--lbw-sun'), 2.0);
      sun.position.set(1.5, 3.2, 12); sun.target.position.set(0, 0, -1);
      sun.castShadow = true;
      sun.shadow.mapSize.set(1024, 1024);
      sun.shadow.camera.left = -8; sun.shadow.camera.right = 8; sun.shadow.camera.top = 8; sun.shadow.camera.bottom = -8;
      sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.03;
      kit.scene.add(sun, sun.target);

      // THE FLOOR, earth under the blankets, and the wood's floor outside.
      kit.flat(new T.CircleGeometry(R + 0.2, 36), at(0, 0.001, 0, 0, -Math.PI / 2), '--lbw-wall');
      box(80, 0.1, 60, at(0, -0.06, R + 30), '--lbw-wood-2', false, false);

      // THE WALLS, dark earth all the way round but for the round mouth at the
      // front, and moss on them, soft enough to lean on.
      for (var q = 0; q < SEG; q++) {
        var th = (q + 0.5) / SEG * Math.PI * 2;
        var front = Math.abs(((th + Math.PI) % (Math.PI * 2)) - Math.PI);
        var pw = 2 * R * Math.sin(Math.PI / SEG) + 0.06;
        if (Math.abs(th - Math.PI) < 0.42) {
          // the mouth: only the earth over it, an arch of it
          box(pw, H - 2.0, 0.5, wallAt(th, R, 2.0 + (H - 2.0) / 2), '--lbw-wall', false);
          continue;
        }
        box(pw, H, 0.5, wallAt(th, R, H / 2), '--lbw-wall', false);
        if (front > 0.9 && hash(q, 1, 1) > 0.35) {
          var moss = new T.CircleGeometry(0.35 + hash(q, 1, 2) * 0.35, 14);
          moss.scale(1.4, 1, 1);
          kit.flat(moss, M(wallAt(th, R - 0.26, 0.7 + hash(q, 1, 3) * 1.2), at(0, 0, 0)), q % 3 ? '--lbw-felt' : '--lbw-moss-2');
        }
      }
      // THE CEILING, earth, low and round, and the roots of the tree through it.
      kit.flat(new T.CircleGeometry(R + 0.3, 36), at(0, H, 0, 0, Math.PI / 2), '--lbw-root');
      for (var k = 0; k < 16; k++) {
        var ra = hash(k, 2, 1) * Math.PI * 2, rd = hash(k, 2, 2) * (R - 0.8);
        var x0 = Math.sin(ra) * rd, z0 = -Math.cos(ra) * rd, drop = 0.35 + hash(k, 2, 3) * 0.6;
        var pts = [new T.Vector3(x0, H, z0), new T.Vector3(x0 + 0.25, H - drop * 0.5, z0 + 0.15), new T.Vector3(x0 + 0.1 - hash(k, 2, 4) * 0.3, H - drop, z0 + 0.4)];
        kit.piece(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 10, 0.05 + hash(k, 2, 5) * 0.05, 6, false), new T.Matrix4(), '--lbw-root', 0.02);
      }
      // One thick root across under the ceiling, where the owl sits.
      var owlRoot = [new T.Vector3(-3.0, H - 0.05, -1.4), new T.Vector3(-1.8, H - 0.6, -1.0), new T.Vector3(-0.6, H - 0.15, -0.8)];
      kit.piece(new T.TubeGeometry(new T.CatmullRomCurve3(owlRoot), 16, 0.12, 8, false), new T.Matrix4(), '--lbw-root', 0.03);

      // THE WOOD outside the mouth: trunks, and the green over them.
      var blob = new T.IcosahedronGeometry(1, 1);
      for (k = 0; k < 40; k++) {
        var wa = (hash(k, 3, 1) - 0.5) * Math.PI * 1.2, wd = R + 4 + hash(k, 3, 2) * 14;
        var wx = Math.sin(wa) * wd, wz = Math.cos(wa) * wd;
        kit.cyl(0.18, 0.3, 6, at(wx, 3, wz), '--lbw-root', 0.03, 8);
        var g2 = blob.clone(), s2 = 1.4 + hash(k, 3, 3) * 1.4; g2.scale(s2, s2 * 0.85, s2);
        kit.piece(g2, at(wx, 5.6 + hash(k, 3, 4) * 2, wz, k), k % 3 ? '--lbw-wood' : '--lbw-wood-2', 0.05);
      }
      // The old tree over the burrow: its trunk on the bank above, and its crown.
      kit.cyl(0.9, 1.2, 6, at(0, H + 3, 0), '--lbw-root', 0.05, 12);
      for (k = 0; k < 10; k++) {
        var ca = hash(k, 4, 1) * Math.PI * 2, cd = hash(k, 4, 2) * 3.5;
        var g3 = blob.clone(), s3 = 1.8 + hash(k, 4, 3) * 1.2; g3.scale(s3, s3 * 0.8, s3);
        kit.piece(g3, at(Math.cos(ca) * cd, H + 6 + hash(k, 4, 4) * 2, Math.sin(ca) * cd, k), k % 2 ? '--lbw-wood' : '--lbw-wood-2', 0.05);
      }
      // The light lying in across the floor from the mouth.
      var patch = new T.CircleGeometry(1.4, 24); patch.scale(1, 1.8, 1);
      kit.flat(patch, at(0, 0.004, R - 1.4, 0, -Math.PI / 2), '--lbw-sun');

      // THE NEST: blankets one over another to the walls, and cushions heaped
      // along them, orange, apricot and moss green, a button in each.
      [[-1.2, -0.6, 2.6, 1.9, 0.3, '--lbw-blanket'], [1.0, -1.2, 2.4, 2.0, -0.2, '--lbw-cushion-2'], [0.2, 0.9, 2.8, 1.8, 0.1, '--lbw-felt'],
       [-1.9, 1.2, 1.8, 1.4, -0.4, '--lbw-cushion'], [1.9, 0.9, 1.6, 1.5, 0.5, '--lbw-blanket']].forEach(function (b, i) {
        box(b[2], 0.08, b[3], at(b[0], 0.04 + i * 0.012, b[1], b[4]), b[5], false);
      });
      var CUSH = ['--lbw-cushion', '--lbw-cushion-2', '--lbw-felt', '--lbw-blanket'];
      for (k = 0; k < 14; k++) {
        var ct = (k + 0.5) / 14 * Math.PI * 1.55 + Math.PI * 0.225 + Math.PI;
        var cr = R - 0.75 - hash(k, 5, 1) * 0.3, cs = 0.32 + hash(k, 5, 2) * 0.2;
        if (Math.abs(((ct % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2) - Math.PI) < 0.6) continue;
        var cg = new T.SphereGeometry(cs, 14, 10); cg.scale(1.3, 0.55, 1.1);
        var cx = cr * Math.sin(ct), cz = -cr * Math.cos(ct);
        kit.piece(cg, at(cx, cs * 0.5 + 0.06, cz, -ct + hash(k, 5, 3)), CUSH[k % CUSH.length], 0.015);
        kit.cyl(0.04, 0.04, 0.02, at(cx, cs * 1.07 + 0.06, cz), '--lbw-ink-2', false, 8);
      }
      // The long cushion, where the two rabbits sit.
      var lc = new T.CapsuleGeometry(0.28, 1.8, 6, 12); lc.rotateZ(Math.PI / 2); lc.scale(1, 0.6, 1);
      kit.piece(lc, at(1.6, 0.22, -1.7, 0.5), '--lbw-cushion-2', 0.015);

      // WHO CURLS UP HERE. The fox, asleep on the orange blanket, nose under tail.
      var fx = -1.2, fz = -0.6;
      var fb = new T.SphereGeometry(0.28, 14, 10); fb.scale(1.25, 0.6, 1);
      kit.piece(fb, at(fx, 0.25, fz, 0.6), '--lbw-fox', 0.015);
      var tail = new T.TorusGeometry(0.24, 0.09, 8, 16, Math.PI * 1.1);
      kit.piece(tail, at(fx + 0.05, 0.2, fz + 0.05, 0.6, -Math.PI / 2), '--lbw-fox', 0.012);
      kit.piece(new T.SphereGeometry(0.06, 8, 6), at(fx - 0.05, 0.2, fz + 0.3, 0.6), '--lbw-fluff', false);
      [-1, 1].forEach(function (s) {
        kit.piece(new T.ConeGeometry(0.05, 0.12, 6), at(fx - 0.24 + s * 0.06, 0.42, fz + 0.12, 0, 0, s * 0.3), '--lbw-fox', false);
      });
      // Two rabbits together on the long cushion.
      [[1.2, -1.5], [1.75, -1.85]].forEach(function (p, i) {
        var rb = new T.SphereGeometry(0.17, 12, 8); rb.scale(1, 0.9, 1.2);
        kit.piece(rb, at(p[0], 0.55, p[1], i), '--lbw-fluff', 0.012);
        kit.piece(new T.SphereGeometry(0.1, 10, 8), at(p[0] + 0.12, 0.7, p[1] + 0.12), '--lbw-fluff', 0.01);
        [-1, 1].forEach(function (s) {
          var ear = new T.CapsuleGeometry(0.025, 0.16, 4, 6);
          kit.piece(ear, at(p[0] + 0.12 + s * 0.04, 0.87, p[1] + 0.1, 0, 0, s * 0.2), '--lbw-fluff', false);
        });
      });
      // The owl, dozing on the root under the ceiling.
      var ob = new T.SphereGeometry(0.17, 12, 10); ob.scale(1, 1.25, 1);
      kit.piece(ob, at(-1.8, H - 0.45, -1.0), '--lbw-owl', 0.012);
      kit.piece(new T.SphereGeometry(0.12, 10, 8), at(-1.8, H - 0.2, -0.98), '--lbw-owl', 0.01);
      // The dormouse, asleep in a fold of the green blanket.
      var dm = new T.SphereGeometry(0.07, 10, 8); dm.scale(1.3, 0.8, 1);
      kit.piece(dm, at(0.5, 0.15, 1.0), '--lbw-cushion-2', 0.008);
      // Pumpkins on the blanket by the basket, two orange and one green.
      [[-2.4, -2.0, '--lbw-blanket', 0.26], [-2.0, -2.5, '--lbw-blanket', 0.2], [-2.75, -2.55, '--lbw-wood-2', 0.22]].forEach(function (p) {
        var pg = new T.SphereGeometry(p[3], 14, 10); pg.scale(1.2, 0.8, 1.2);
        kit.piece(pg, at(p[0], p[3] * 0.8, p[1]), p[2], 0.012);
        kit.cyl(0.025, 0.03, 0.09, at(p[0], p[3] * 1.6 + 0.04, p[1]), '--lbw-root', false, 6);
      });

      // THE PAGE on the back wall, facing the mouth, and the parts of it that
      // are things in the burrow, lifted off it onto the walls round about.
      var PGW = 2.4, PGH = PGW * 800 / 1180;
      var pageM = wallAt(0, R - 0.3, 1.35);
      box(PGW + 0.2, PGH + 0.2, 0.06, M(pageM, at(0, 0, -0.05)), '--lbw-root', false);
      var frame = kit.screen(1180, 800, PGW, pageM, 'Luis’s Burrow’s own page, on the back wall of the burrow');
      var TV = -Math.PI / 2, COFFEE = Math.PI / 2, SHELF = Math.PI * 0.27, BASKET = -Math.PI * 0.27;
      // the telly on the west wall: a dark set, and the room's own rack on it
      box(2.2, 1.6, 0.12, wallAt(TV, R - 0.3, 1.3), '--lbw-tv', false);
      var telly = kit.lift(frame, '.lbw-tv', { w: 900, ww: 1.9, h: 760, m: wallAt(TV, R - 0.38, 1.3), cls: 'lbw-cel-lift' });
      var coffee = kit.lift(frame, '.lbw-part.lbw-coffee', { w: 760, ww: 1.7, h: 860, m: wallAt(COFFEE, R - 0.38, 1.3), cls: 'lbw-cel-lift' });
      var shelf = kit.lift(frame, '.lbw-part.lbw-bookshelf', { w: 760, ww: 1.6, h: 860, m: wallAt(SHELF, R - 0.38, 1.3), cls: 'lbw-cel-lift' });
      var basket = kit.lift(frame, '.lbw-part.lbw-basket', { w: 760, ww: 1.6, h: 860, m: wallAt(BASKET, R - 0.38, 1.3), cls: 'lbw-cel-lift' });
      kit.wire(frame, 'rack.js');
      kit.wire(frame, 'luis-burrow.js');

      var near = function (th, d) { return { x: (R - d) * Math.sin(th), z: -(R - d) * Math.cos(th), yaw: -th }; };
      var st = function (name, th, d, extra) {
        var p = near(th, d), o = { name: name, x: p.x, z: p.z, yaw: p.yaw, pitch: -0.05 };
        for (var key in extra) o[key] = extra[key];
        return o;
      };
      return {
        start: { x: 0, z: R - 1.0, yaw: 0 },
        bounds: { x: [-R + 0.9, R - 0.9], z: [-R + 0.9, R + 1.4] },
        stops: [
          { name: 'just inside the round mouth, out of the wood, the cushions heaped ahead', x: 0, z: R - 1.0, yaw: 0 },
          { name: 'by the fox, asleep on the orange blanket, nose under tail', x: fx + 1.0, z: fz + 1.2, yaw: Math.PI * 0.25, pitch: -0.4 },
          { name: 'by the long cushion, where the two rabbits sit together', x: 0.6, z: -0.4, yaw: -Math.PI * 0.2, pitch: -0.3 },
          { name: 'under the owl, dozing on a root under the ceiling', x: -1.2, z: 0.3, yaw: Math.PI * 0.2, pitch: 0.4 },
          st('at the coffee machine and its beans, on the east wall', COFFEE, 2.5, { frame: coffee.el }),
          st('at the bookshelf', SHELF, 2.5, { frame: shelf.el }),
          st('at the back wall, with the burrow’s own page on it', 0, 2.2, { page: kit.page, frame: frame }),
          st('at the basket of fidgets, by the pumpkins', BASKET, 2.5, { frame: basket.el }),
          st('at the telly on the west wall, with what is on it', TV, 2.5, { frame: telly.el }),
          // Helen Edgar's ask, 2026-12-17: the way to the Community Showground, where AMASE has a stand.
          { name: 'at the mouth of the burrow, facing out: the way over the campgrounds to the Community Showground, where AMASE has a stand', room: 'The Community Showground', page: 'community-showground.html', x: 0, z: R - 0.4, yaw: Math.PI, pitch: 0 }
        ]
      };
    }
  };
})();
