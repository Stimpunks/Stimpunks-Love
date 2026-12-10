/* =============================================================================
   The Road to Rivendell, walked into on Cel Street, through the stone arch in
   the Faery Yurt. Helen Edgar's asks, 2026-12-01: "a Lord of the Rings Portal
   with a map and rivendell and an elvish translator to my yurt area", then
   "Yes, build 3D" and "i need it much more like lord of the rings and more
   magical. - far more detail".

   IT IS HELEN EDGAR'S ROOM (§153), and this is OURS: a drawing of a hidden
   valley at dusk for Cel Street, in the colours her room declares and nothing
   else, which changes nothing on her page and is hers to keep or send back.
   MIDDLE-EARTH IS J. R. R. TOLKIEN'S, and nothing here is copied: the valley
   is our own design of an elven valley, never the films' sets or anybody's
   painting, no line of the books is lettered anywhere, and every sign and
   plaque carries a name or our own plain words.

   THE WATERFALLS ARE THE LIGHT, as on her page. You come in on the last
   stretch of the road, on a ledge under a cliff, with a narrow stone bridge
   ahead over a river far below. Cliffs rise out of sight on both sides, pines
   dark on them, and white water comes down them everywhere: thin threads, a
   broad low cascade, a fall in two steps, and one great fall far up the gorge
   behind the house. Each has a brighter core, mist at its foot and a pool.
   Far snowy peaks, a deep sky, a great many stars and one great evening star
   with rays, and no moon. Over the bridge is a paved terrace of pale carved
   stone with a balustrade round it, birches and beeches in autumn gold and
   russet, fallen leaves on the paving, and silver lamps on slender posts.
   On it stands an open pavilion, eight clustered pillars under pointed arches
   and a ribbed dome painted inside with stars, with a round stone table and a
   vellum map on it, and the page's own map standing between the two back
   pillars. To the right is the writing desk, with quills, an inkwell and
   leaves of vellum, where the page's own desk writes English words in
   Tengwar. To the left a harp, benches and cushions. Across the court is the
   hall: a great pointed doorway with her room's own page standing in it, the
   films' trailers in the bay to its left and the records in the bay to its
   right, and above and behind it the house climbing the cliff: arcades of lit
   windows, steep roofs, a domed turret, a tall slim tower, and wings higher up
   joined by stairs and little bridges.

   WHAT MOVES IS WHAT MOVES ON HER PAGE, AND WHAT YOU ASK FOR. Her page says
   that at MAX the stars twinkle slowly, the falls shimmer and the mist
   drifts, and nothing else moves; so here, at MAX, the stars twinkle and the
   light on the falls shimmers (the kit's lights, each in its own slow time),
   and the mist rises at the feet of the falls (the kit's rise), and each has
   its switch. The small lights over the water drift only once somebody
   presses Let the lights drift. The falls are heard only once somebody
   presses Listen to the falls (cel-sounds.js, arithmetic and nothing
   recorded), and the harp sounds when a string is touched. Nothing flashes.

   HER PAGE'S OWN MAP, DESK, TRAILERS AND RECORDS ARE LIFTED off it by
   kit.lift(), with tengwar.js and rivendell.js, which her page loads, run
   against the desk, so the desk writes here as it does there, keeps nothing
   and sends nothing; a trailer or a record reaches YouTube only when its own
   button is pressed, and says how long it runs first, because it is the
   page's own markup. A headset shows only the picture, so the table carries a
   drawn map, and every place has a lettered sign and the desk a plaque in our
   own words. Every colour is one the room declares (--rvd-*), by name, and
   the glimpse back through the arch is in the yurt's own. It keeps nothing,
   sends nothing and fetches nothing. tools/make-cel-street.py holds each of
   those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 11, 374761393) ^ Math.imul(j + 37, 668265263) ^ Math.imul(k + 41, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }
  // The map on the table, drawn from the same shapes as the page's map is
  // (tools/make-road-to-rivendell.py), on a sheet 1000 by 760.
  var COAST = [[250, -10], [236, 40], [262, 70], [300, 62], [318, 86], [284, 108], [238, 104], [196, 122], [170, 160], [150, 205], [128, 232], [150, 244], [186, 240], [150, 262], [120, 276], [112, 318], [128, 352], [160, 372], [196, 392], [222, 410], [238, 438], [254, 462], [262, 492], [270, 520], [250, 548], [218, 580], [204, 604], [232, 618], [276, 610], [318, 622], [360, 640], [404, 652], [446, 646], [474, 662], [506, 668], [548, 684], [584, 700], [596, 726], [570, 752], [540, 775]];
  var RANGES = [[[160, 120], [150, 160], [146, 205]], [[140, 285], [146, 325], [160, 362]],
    [[532, 112], [526, 150], [540, 195], [552, 240], [540, 285], [532, 330], [530, 372], [520, 415], [506, 452]],
    [[566, 108], [620, 100], [680, 108], [735, 102], [770, 112]],
    [[396, 590], [440, 572], [486, 560], [530, 556], [576, 562], [622, 566], [656, 562]],
    [[742, 484], [790, 476], [840, 480], [892, 486], [930, 480]],
    [[738, 500], [732, 540], [738, 580], [734, 620], [752, 648], [800, 656], [850, 650], [896, 656]]];
  var RIVERS = [[[588, 118], [600, 170], [596, 235], [606, 300], [604, 360], [616, 420], [640, 468], [646, 505], [668, 540], [684, 562], [672, 600], [646, 640], [616, 672], [590, 698]],
    [[304, 196], [326, 230], [336, 268], [318, 310], [280, 350], [240, 384], [220, 406]],
    [[538, 256], [500, 290], [452, 340], [408, 396], [350, 430], [296, 450], [256, 462]],
    [[504, 472], [470, 500], [410, 512], [340, 512], [272, 520]]];
  var WOODS = [[[648, 140], [700, 128], [756, 138], [776, 190], [770, 250], [762, 320], [740, 380], [690, 404], [646, 388], [630, 330], [640, 260], [632, 190]],
    [[528, 408], [562, 400], [580, 428], [566, 458], [534, 456], [520, 432]], [[560, 350], [592, 346], [602, 370], [584, 386], [558, 378]]];
  var ROAD = [[284, 268], [332, 270], [372, 266], [430, 262], [480, 258], [516, 256], [538, 252]];

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['the-road-to-rivendell.html'] = {
    name: 'The Road to Rivendell',
    from: 'faery-yurt.html',
    // Helen's call, 2026-11-11: her rooms open in the real look, smooth and
    // lit, no inked edges, the same colours; Look under the stage flips it.
    look: 'real',
    // Dusk: less of the engine's even light, so the falls, the lamps and the
    // lit windows are what you see by.
    dusk: 0.55,
    // The signs and plaques are lettered in the room's own faces.
    faces: ['"Cormorant Garamond"', '"Crimson Pro"'],
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box, cyl = kit.cyl;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
      var ID = new T.Matrix4(), UP = new T.Vector3(0, 1, 0), DEG = Math.PI / 180;
      var V3 = function (x, y, z) { return new T.Vector3(x, y, z); };
      var WATER = -9, TX = 10.5, TZ0 = 1, TZ1 = -21, PZ = -7.5, PR = 3.0;
      var stops = [];

      // ── Helpers ────────────────────────────────────────────────────────
      // Unlit paint (the falls, the stars' haloes, the far peaks, the lit
      // windows): gathered by ink and by how see-through, one mesh to each.
      var paints = {};
      function glow(ink, geo, m, op) { var k = ink + '|' + (op == null ? 1 : op); (paints[k] = paints[k] || []).push([geo, m]); }
      function mergedPos(parts) {
        var arrs = [], n = 0;
        parts.forEach(function (p) {
          var g = p[0].index ? p[0].toNonIndexed() : p[0].clone();
          g.applyMatrix4(p[1]); arrs.push(g.attributes.position.array); n += g.attributes.position.array.length;
        });
        var pos = new Float32Array(n), o = 0;
        arrs.forEach(function (a) { pos.set(a, o); o += a.length; });
        var out = new T.BufferGeometry(); out.setAttribute('position', new T.BufferAttribute(pos, 3));
        return out;
      }
      // Rock: a shape with its corners pushed about, the same push for corners
      // that meet, then cut into flat faces.
      function jit(g, amt, seed) {
        var p = g.attributes.position;
        for (var i = 0; i < p.count; i++) {
          var x = p.getX(i), y = p.getY(i), z = p.getZ(i);
          var a = Math.round(x * 31), b = Math.round(y * 31), c = Math.round(z * 31);
          p.setXYZ(i, x + (hash(a, b, c + seed) - 0.5) * amt, y + (hash(b, c, a + seed) - 0.5) * amt * 0.4, z + (hash(c, a, b + seed) - 0.5) * amt);
        }
        var out = g.index ? g.toNonIndexed() : g; out.computeVertexNormals(); return out;
      }
      function crag(x, base, z, r, h, ink, seed, sides) {
        var g = new T.CylinderGeometry(r * (0.3 + hash(seed, 1, 1) * 0.45), r, h, sides || 6, 3);
        kit.piece(jit(g, r * 0.5, seed), at(x, base + h / 2, z, hash(seed, 1, 2) * 6.3, (hash(seed, 1, 3) - 0.5) * 0.12, (hash(seed, 1, 4) - 0.5) * 0.12), ink, false);
      }
      function rod(a, b, r, ink, seg, r2) {
        var d = new T.Vector3().subVectors(b, a), g = new T.CylinderGeometry(r2 == null ? r : r2, r, d.length(), seg || 6);
        g.applyQuaternion(new T.Quaternion().setFromUnitVectors(UP, d.clone().normalize()));
        kit.piece(g, at((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2), ink, false);
      }
      // A pointed arch: the band of stone round it, and what fills it.
      function fillShape(a, r) {
        var th = Math.acos((r - a) / r), sh = new T.Shape();
        sh.moveTo(a, 0); sh.absarc(-(r - a), 0, r, 0, th, false); sh.absarc(r - a, 0, r, Math.PI - th, Math.PI, false); sh.lineTo(a, 0);
        return sh;
      }
      function bandShape(a, r, t) {
        var to = Math.acos((r - a) / (r + t)), ti = Math.acos((r - a) / r), sh = new T.Shape();
        sh.moveTo(a + t, 0); sh.absarc(-(r - a), 0, r + t, 0, to, false); sh.absarc(r - a, 0, r + t, Math.PI - to, Math.PI, false);
        sh.lineTo(-a, 0); sh.absarc(r - a, 0, r, Math.PI, Math.PI - ti, true); sh.absarc(-(r - a), 0, r, ti, 0, true); sh.lineTo(a + t, 0);
        return sh;
      }
      function apex(a, r) { return Math.sqrt(r * r - (r - a) * (r - a)); }
      function band(a, r, t, depth, m, ink) {
        kit.piece(new T.ExtrudeGeometry(bandShape(a, r, t), { depth: depth, bevelEnabled: false, curveSegments: 12 }), m, ink, false);
      }
      function poly(pts) { var sh = new T.Shape(); sh.moveTo(pts[0][0], pts[0][1]); for (var i = 1; i < pts.length; i++) sh.lineTo(pts[i][0], pts[i][1]); return new T.ShapeGeometry(sh); }
      function starGeo(r, rays, inner) { var pts = []; for (var i = 0; i < rays * 2; i++) { var a = i / (rays * 2) * Math.PI * 2, rr = i % 2 ? r * (inner || 0.36) : r; pts.push([Math.sin(a) * rr, Math.cos(a) * rr]); } return poly(pts); }
      // A leaf, cut in stone or grown.
      function leaf(m, s, ink) { var g = new T.SphereGeometry(s, 6, 4); g.scale(0.6, 1.5, 0.4); kit.piece(g, m, ink, false); }

      // A SIGN IN WEBGL, for a headset, which shows no page: words lettered
      // in Cormorant Garamond, the falls' white on the valley's slate, on a
      // board of carved stone with a gold edge. Its middle at m, facing +z.
      function sign(m, lines, w) {
        var two = lines.length > 1, h = two ? 0.3 : 0.18, pw = 1024, ph = Math.round(pw * h / w);
        var map = kit.paper(pw, ph, function (c, cw, chh) {
          c.fillStyle = kit.ink('--rvd-slate'); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink('--rvd-fall');
          c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = Math.round(0.085 / w * pw);
          c.font = 'italic 600 ' + px + 'px "Cormorant Garamond"';
          if (two) { c.fillText(lines[0], cw / 2, chh * 0.33); c.fillStyle = kit.ink('--rvd-ink-2'); c.font = (px * 0.62) + 'px "Crimson Pro"'; c.fillText(lines[1], cw / 2, chh * 0.73); }
          else c.fillText(lines[0], cw / 2, chh / 2 + px * 0.06);
        });
        glow('--rvd-star', new T.PlaneGeometry(w + 0.09, h + 0.09), M(m, at(0, 0, -0.03)));
        box(w + 0.06, h + 0.06, 0.03, M(m, at(0, 0, -0.016)), '--rvd-stone', false);
        kit.sheet(map, w, h, m);
      }
      function plaque(m, o) {
        var hh = kit.plaque({ title: o.title, lines: o.lines, face: '"Crimson Pro"', ink: '--rvd-ink', ground: '--rvd-slate', edge: '--rvd-rock', w: o.w, size: o.size || 40, m: M(m, at(0, 0, 0.012)) });
        box(o.w + 0.08, hh + 0.08, 0.04, M(m, at(0, 0, -0.012)), '--rvd-stone', false);
      }

      // ── DUSK ───────────────────────────────────────────────────────────
      // The sun has left the valley and no lamp could light it: a cool light
      // off the sky, and the falls' own light from the sides.
      kit.scene.background = kit.col('--rvd-deep');
      kit.scene.add(new T.HemisphereLight(kit.col('--rvd-water'), kit.col('--rvd-slate'), 1.15));
      var sky = new T.DirectionalLight(kit.col('--rvd-fall'), 0.85);
      sky.position.set(-14, 30, 16);
      kit.scene.add(sky);
      var fallLightL = new T.PointLight(kit.col('--rvd-fall'), 260, 60, 1.5);
      fallLightL.position.set(-17, 6, -6);
      kit.scene.add(fallLightL);
      var fallLightR = new T.PointLight(kit.col('--rvd-fall'), 60, 30, 1.5);
      fallLightR.position.set(11.6, 5, -13.5);
      kit.scene.add(fallLightR);
      var doorLight = new T.PointLight(kit.col('--rvd-star'), 16, 12, 1.5);
      doorLight.position.set(0, 3.2, -19.2);
      kit.scene.add(doorLight);
      var deskLight = new T.PointLight(kit.col('--rvd-star'), 5, 5, 1.5);
      deskLight.position.set(7.9, 1.7, -7.1);
      kit.scene.add(deskLight);

      // THE SKY: a deep top, the dusk still along the horizon, a great many
      // stars and one great evening star with rays, and no moon.
      var horizon = kit.flat(new T.CylinderGeometry(285, 285, 110, 40, 1, true), at(0, 30, -10), '--rvd-dusk');
      horizon.material.side = T.BackSide;
      var upper = kit.flat(new T.CylinderGeometry(284, 284, 70, 40, 1, true), at(0, 118, -10), '--rvd-dusk');
      upper.material.side = T.BackSide; upper.material.transparent = true; upper.material.opacity = 0.45;
      var starsSmall = [], starsBig = [];
      for (var s = 0; s < 420; s++) {
        var az = hash(s, 2, 1) * Math.PI * 2, el = (9 + Math.pow(hash(s, 2, 2), 0.8) * 80) * DEG, sr = 262;
        var sp = [Math.sin(az) * Math.cos(el) * sr, Math.sin(el) * sr, -10 - Math.cos(az) * Math.cos(el) * sr];
        (s % 7 ? starsSmall : starsBig).push(sp);
      }
      var EV = V3(-46, 150, -212);
      [[9, 8, 0.3, 1], [5, 4, 0.2, 1]].forEach(function (st, n) { glow(n ? '--rvd-fall' : '--rvd-star', starGeo(st[0], st[1], st[2]), at(EV.x, EV.y, EV.z + n * 0.5, 0.2, 0.5)); });
      [[26, 0.07], [15, 0.1]].forEach(function (h2, n) { glow('--rvd-fall', new T.CircleGeometry(h2[0], 28), at(EV.x, EV.y, EV.z - 1 - n, 0.2, 0.5), h2[1]); });

      // FAR PEAKS, two ranks of them with snow on their heads, painted flat
      // as they are on her page; the further rank paler in the haze.
      for (var pk = 0; pk < 34; pk++) {
        var farRank = pk % 2, pa = pk / 34 * Math.PI * 2 + hash(pk, 3, 1) * 0.12, pr = farRank ? 236 + hash(pk, 3, 2) * 18 : 168 + hash(pk, 3, 2) * 30;
        var ph = (farRank ? 120 : 78) + hash(pk, 3, 3) * 60, pw = 46 + hash(pk, 3, 4) * 40;
        var px = Math.sin(pa) * pr, pz = -10 - Math.cos(pa) * pr;
        var cone = jit(new T.ConeGeometry(pw, ph, 6, 2), pw * 0.5, pk + 300);
        glow(farRank ? '--rvd-rock' : '--rvd-slate', cone, at(px, ph / 2 - 14, pz, pa), farRank ? 0.5 : 1);
        var cap = jit(new T.ConeGeometry(pw * 0.36, ph * 0.3, 6, 1), pw * 0.16, pk + 400);
        glow('--rvd-fall', cap, at(px * 0.985, ph * 0.86 - 14, pz * 0.985 - 0.15, pa), farRank ? 0.55 : 0.8);
      }

      // ── THE GORGE: water far below, and the rock ───────────────────────
      box(140, 0.4, 150, at(5, WATER - 0.5, -30), '--rvd-deep', false, false);
      var water = kit.flat(new T.PlaneGeometry(140, 150), at(5, WATER, -30, 0, -Math.PI / 2), '--rvd-water');
      water.material.transparent = true; water.material.opacity = 0.42;
      // Foam running with the river, under the bridge and away to the right.
      for (var fo = 0; fo < 60; fo++) {
        var fx = -22 + hash(fo, 5, 1) * 64, fz = 1.6 + hash(fo, 5, 2) * 9.6;
        glow('--rvd-fall', new T.PlaneGeometry(0.6 + hash(fo, 5, 3) * 2.2, 0.06), at(fx, WATER + 0.03, fz, (hash(fo, 5, 4) - 0.5) * 0.3, -Math.PI / 2), 0.4);
      }
      // The shelf the house stands on, its two faces buttressed.
      box(60.5, 9.6, 31, at(19.75, -4.82, -14.5), '--rvd-slate', false);
      for (var bt = 0; bt < 9; bt++) {
        var bx = -8.6 + bt * 2.4 + (bt > 4 ? 2.9 : 0);
        box(0.7, 9.2, 0.5, at(bx, -4.7, TZ0 + 0.2), '--rvd-rock', false);
        if (bt !== 4) band(0.72, 1.3, 0.14, 0.3, at(bx + 1.2, -3.6, TZ0 + 0.02), '--rvd-rock');
      }
      for (bt = 0; bt < 9; bt++) {
        box(0.5, 9.2, 0.7, at(-TX - 0.2, -4.7, -1.2 - bt * 2.4), '--rvd-rock', false);
        band(0.72, 1.3, 0.14, 0.3, at(-TX - 0.02, -3.6, -2.4 - bt * 2.4, -Math.PI / 2), '--rvd-rock');
      }
      // Rocks at the foot of the shelf and the cliffs, in the water.
      for (var rk = 0; rk < 46; rk++) {
        var rx0 = rk < 20 ? -9 + hash(rk, 6, 1) * 40 : rk < 32 ? -11.5 - hash(rk, 6, 1) * 2 : -22 + hash(rk, 6, 1) * 50;
        var rz0 = rk < 20 ? 1.6 + hash(rk, 6, 2) * 1.4 : rk < 32 ? -20 + hash(rk, 6, 2) * 20 : 10.2 + hash(rk, 6, 2) * 1.2;
        crag(rx0, WATER - 0.4, rz0, 0.5 + hash(rk, 6, 3) * 0.9, 0.9 + hash(rk, 6, 4) * 1.6, rk % 3 ? '--rvd-slate' : '--rvd-rock', rk + 40, 5);
      }

      // THE CLIFFS. Each is ranks of crags, taller the further back, pines on
      // their heads and ledges; the near ranks slate, the far ones darker.
      var pineSpots = [];
      function pine(x, y, z, s, n) {
        var ink = n % 4 === 0 ? '--rvd-dusk' : '--rvd-pine';
        cyl(0.05 * s, 0.08 * s, 0.6 * s, at(x, y + 0.3 * s, z), '--rvd-deep', false, 5);
        for (var t = 0; t < 3; t++) kit.piece(new T.ConeGeometry((0.85 - t * 0.22) * s, (1.5 - t * 0.2) * s, 6), at(x, y + (1.1 + t * 0.85) * s, z, n + t), ink, false);
      }
      function cliff(x0, z0, x1, z1, n, base, h0, h1, r, outX, outZ, seed) {
        for (var rank = 0; rank < 3; rank++) {
          for (var i = 0; i < n; i++) {
            var u = (i + hash(i, seed, rank) * 0.7) / n, k = seed * 100 + rank * 40 + i;
            var x = x0 + (x1 - x0) * u + outX * rank * r * 1.5, z = z0 + (z1 - z0) * u + outZ * rank * r * 1.5;
            var h = (h0 + (h1 - h0) * hash(k, 7, 1)) * (1 + rank * 0.55);
            crag(x, base, z, r * (0.9 + hash(k, 7, 2) * 0.7), h, rank === 2 ? '--rvd-dusk' : hash(k, 7, 3) > 0.7 ? '--rvd-rock' : '--rvd-slate', k, 6 + (k % 2));
            if (hash(k, 7, 4) > 0.3) pineSpots.push([x - outX * r * 0.2 + (hash(k, 7, 5) - 0.5) * r, base + h * (0.94 - hash(k, 7, 6) * 0.05), z - outZ * r * 0.2 + (hash(k, 7, 7) - 0.5) * r, 1.4 + hash(k, 7, 8) * 1.8]);
            if (rank === 0 && hash(k, 7, 9) > 0.45) {
              // A lower shoulder in front of it, with a tree on that too.
              var sx = x - outX * r * 0.9, sz = z - outZ * r * 0.9, shh = h * (0.25 + hash(k, 7, 10) * 0.3);
              crag(sx, base, sz, r * 0.7, shh, '--rvd-slate', k + 7, 5);
              pineSpots.push([sx, base + shh * 0.94, sz, 1.1 + hash(k, 7, 11) * 1.2]);
            }
          }
        }
      }
      // Left of the gorge, from behind you to the far end.
      cliff(-27, 14, -27, -74, 22, WATER - 1, 34, 58, 4.4, -1, 0, 1);
      // The far end of the gorge, behind the great fall.
      cliff(-40, -78, 14, -82, 14, WATER - 1, 60, 84, 5, 0, -1, 2);
      // Right of the house, climbing away, on the shelf.
      cliff(15.5, 0, 17, -44, 13, -0.4, 16, 34, 3.6, 1, 0, 3);
      // Behind the house.
      cliff(-9, -37, 18, -40, 8, -0.4, 34, 52, 4.2, 0, -1, 4);
      // The cliff you came out of, either side of the ledge and behind it.
      cliff(-44, 14.5, -4.5, 14.5, 11, WATER - 1, 14, 30, 3.4, 0, 1, 5);
      cliff(4.5, 14.5, 46, 14.5, 11, WATER - 1, 14, 32, 3.4, 0, 1, 6);
      cliff(-5, 21, 5, 21, 4, -0.4, 12, 20, 2.6, 0, 1, 7);
      // Across the river on the right, where it goes round the bend.
      cliff(44, 12, 46, -6, 5, WATER - 1, 30, 46, 4.6, 1, 0, 8);
      pineSpots.forEach(function (p, n) { pine(p[0], p[1], p[2], p[3], n); });
      // The ledge's own rock, under your feet and down to the water.
      box(96, 9.6, 12, at(1, -4.82, 18), '--rvd-slate', false);
      [[-3.9, 12.6, 1.5, 3.4], [3.9, 12.7, 1.4, 2.6], [-4.6, 15.5, 1.8, 5.2], [4.5, 15.2, 1.7, 4.4], [-3.9, 18.2, 1.6, 6.5], [3.9, 18.3, 1.6, 7], [-2.2, 19.6, 1.6, 8], [2.2, 19.7, 1.6, 8.5]].forEach(function (c, n) {
        crag(c[0], -0.3, c[1], c[2], c[3], n % 3 ? '--rvd-slate' : '--rvd-rock', 700 + n, 6);
      });

      // ── THE FALLS ──────────────────────────────────────────────────────
      // Each is a veil with a brighter core and loose threads beside it, a
      // lip of rock at its head, mist at its foot and foam on the pool. The
      // light that shimmers on them (at MAX, or when asked) hangs down each.
      var shimmer = [], mists = [], fallHits = [];
      function fall(x, top, z, h, w, ry, seed, land) {
        var foot = land == null ? WATER : land, m = at(x, top - h / 2, z, ry);
        glow('--rvd-fall', new T.PlaneGeometry(w, h), m, 0.3);
        glow('--rvd-fall', new T.PlaneGeometry(w * 0.52, h), M(m, at((hash(seed, 8, 1) - 0.5) * w * 0.2, 0, 0.05)));
        for (var t = 0; t < 5; t++) {
          var th = h * (0.25 + hash(seed, 8, t + 2) * 0.5);
          glow('--rvd-fall', new T.PlaneGeometry(w * 0.07, th), M(m, at((hash(seed, 9, t) - 0.5) * w * 1.25, h / 2 - th / 2 - hash(seed, 10, t) * h * 0.2, 0.09)), 0.8);
        }
        // The lip it comes over, and the wet rock either side of it.
        crag(x - Math.cos(ry) * w * 0.9, top - 1.2, z + Math.sin(ry) * w * 0.9, w * 0.7, 2.6, '--rvd-slate', seed + 31, 5);
        crag(x + Math.cos(ry) * w * 0.9, top - 1.4, z - Math.sin(ry) * w * 0.9, w * 0.7, 2.8, '--rvd-slate', seed + 32, 5);
        // Mist, standing; three of its puffs are kept, to rise when asked.
        var out = V3(Math.sin(ry), 0, Math.cos(ry));
        for (var p = 0; p < 6; p++) {
          var pr = w * (0.9 + hash(seed, 11, p) * 1.1), puff = new T.SphereGeometry(pr, 10, 7); puff.scale(1.3, 0.55, 1.3);
          var pp = V3(x + out.x * (0.6 + p * 0.35) + (hash(seed, 12, p) - 0.5) * w * 1.6, foot + pr * 0.3 + hash(seed, 13, p) * w * 0.8, z + out.z * (0.6 + p * 0.35) + (hash(seed, 14, p) - 0.5) * w * 1.6);
          if (p < 2 && w > 1.3) {
            var pm = kit.flat(puff, at(pp.x, pp.y + pr * 0.4, pp.z), '--rvd-fall');
            pm.material.transparent = true; pm.material.opacity = 0.1; pm.material.depthWrite = false;
            mists.push({ meshes: [pm], lift: 2.2 + w * 0.5, period: 9 + hash(seed, 15, p) * 6 });
          } else glow('--rvd-fall', puff, at(pp.x, pp.y, pp.z), 0.11);
        }
        glow('--rvd-fall', new T.CircleGeometry(w * 1.7, 18), at(x + out.x * 0.8, foot + 0.05, z + out.z * 0.8, 0, -Math.PI / 2), 0.4);
        glow('--rvd-fall', new T.RingGeometry(w * 2.1, w * 2.5, 22), at(x + out.x * 0.8, foot + 0.04, z + out.z * 0.8, 0, -Math.PI / 2), 0.22);
        var nb = Math.max(4, Math.round(h / 3.2));
        for (var b = 0; b < nb; b++) shimmer.push([x + out.x * 0.25 + Math.cos(ry) * (hash(seed, 16, b) - 0.5) * w * 0.8, top - (b + hash(seed, 17, b)) * h / nb, z + out.z * 0.25 - Math.sin(ry) * (hash(seed, 16, b) - 0.5) * w * 0.8]);
      }
      var E = Math.PI / 2;
      // Down the left cliff into the basin: a thin thread, the tall one, a
      // fall in two steps, and a broad low cascade.
      fall(-22.6, 15, 7.5, 24, 1.3, E, 1);
      fall(-22.4, 28, -3.5, 37, 2.8, E + 0.12, 2);
      fall(-23.2, 38, -15.5, 24, 3.2, E, 3, 14);
      crag(-22, 9, -15.5, 3.4, 5.5, '--rvd-slate', 801, 6);
      fall(-21.2, 14, -15.2, 23, 4.2, E, 4);
      fall(-22.6, 7, -27, 16, 6, E - 0.1, 5);
      fall(-23, 22, -40, 31, 1.6, E - 0.25, 6);
      // The great fall, far up the gorge, behind the house and to its left.
      fall(-16, 66, -72, 75, 8.5, 0.18, 7);
      fall(-27, 40, -74.5, 49, 2.2, 0.3, 8);
      // On the right: down the cliff into a pool beside the terrace, out of
      // the pool along a channel, and off the shelf into the river.
      fall(13.9, 24, -13.5, 24, 1.7, -E, 9, 0.05);
      fall(13.4, 0.1, TZ0 + 0.12, 9.1, 1.5, 0, 10);
      fall(24, 44, -30, 30, 1.6, -E + 0.5, 11, 14);
      // Behind you, down the cliff you came out of, either side of the bridge.
      fall(-9.5, 9, 11.85, 18, 1.3, Math.PI, 12);
      fall(15, 14, 11.9, 23, 1.9, Math.PI, 13);
      // Out of the terrace's own wall on the left, the court's water going home.
      fall(-TX - 0.3, -1.2, -15, 7.8, 1.2, -E, 14);
      // The pool beside the terrace on the right, in a ring of rock, and the
      // channel out of it under a little bridge of one stone.
      box(2.4, 0.3, 14, at(12.1, -0.1, -7.5), '--rvd-deep', false, false);
      var pool = kit.flat(new T.PlaneGeometry(2.2, 13.6), at(12.1, 0.07, -7.4, 0, -Math.PI / 2), '--rvd-water');
      pool.material.transparent = true; pool.material.opacity = 0.5;
      for (var pe = 0; pe < 12; pe++) crag(13.6 + hash(pe, 18, 1) * 0.5, -0.2, -15.8 + pe * 1.4, 0.7, 0.8 + hash(pe, 18, 2) * 1.6, pe % 2 ? '--rvd-slate' : '--rvd-rock', 820 + pe, 5);
      // Haze across the far gorge and over the basin, so far things are far.
      [[-12, 12, -48, 110, 62, 0, 0.07], [-12, 8, -62, 110, 70, 0, 0.07], [-19, -4, -20, 70, 12, E, 0.05]].forEach(function (hz) {
        glow('--rvd-fall', new T.PlaneGeometry(hz[3], hz[4]), at(hz[0], hz[1], hz[2], hz[5]), hz[6]);
      });
      glow('--rvd-fall', new T.PlaneGeometry(26, 60), at(-17, WATER + 1.4, -24, 0, -Math.PI / 2), 0.07);

      // ── THE LEDGE YOU COME IN ON, and the way back ──────────────────────
      box(7.4, 0.3, 6.9, at(0, -0.15, 15.3), '--rvd-ink-2', false);
      for (var ls = 0; ls < 5; ls++) box(7.2, 0.006, 0.05, at(0, 0.004, 12.6 + ls * 1.35), '--rvd-rock', false, false);
      // The road's last stones, pale in the dusk, leading to the bridge.
      for (ls = 0; ls < 9; ls++) glow('--rvd-star', new T.CircleGeometry(0.07, 8), at((hash(ls, 19, 1) - 0.5) * 0.5, 0.012, 17.6 - ls * 0.62, 0, -Math.PI / 2), 0.85);
      // The arch you came through, the yurt's own warm light in it.
      var back = at(0, 0, 18.25, Math.PI), BA = 0.85, BR = 1.5, BS = 1.55, BT = 0.2, btop = BS + apex(BA + BT, BR + BT);
      box(2.9, btop + 0.5, 0.5, M(back, at(0, (btop + 0.5) / 2, -0.3)), '--rvd-slate', false);
      glow('--tent', new T.PlaneGeometry(BA * 2, BS), M(back, at(0, BS / 2, 0.01)));
      glow('--tent', new T.ShapeGeometry(fillShape(BA, BR), 12), M(back, at(0, BS, 0.01)));
      glow('--candle', new T.CircleGeometry(0.42, 20), M(back, at(0, 1.5, 0.02)), 0.35);
      glow('--candle', new T.CircleGeometry(0.2, 16), M(back, at(0, 1.5, 0.03)), 0.7);
      for (ls = 0; ls < 7; ls++) glow(ls % 2 ? '--candle' : '--ember-2', new T.CircleGeometry(0.035, 8), M(back, at(-0.6 + ls * 0.2, 2.25 - Math.sin(ls / 6 * Math.PI) * 0.22, 0.03)));
      band(BA, BR, BT, 0.3, M(back, at(0, BS, 0)), '--rvd-stone');
      [-1, 1].forEach(function (sd) {
        box(BT, BS, 0.3, M(back, at(sd * (BA + BT / 2), BS / 2, 0.15)), '--rvd-stone', false);
        cyl(0.045, 0.05, BS - 0.2, M(back, at(sd * (BA + 0.02), BS / 2 + 0.05, 0.34)), '--rvd-ink-2', false, 8);
        cyl(0.08, 0.05, 0.12, M(back, at(sd * (BA + 0.02), BS - 0.04, 0.34)), '--rvd-stone', false, 8);
        cyl(0.07, 0.09, 0.1, M(back, at(sd * (BA + 0.02), 0.05, 0.34)), '--rvd-stone', false, 8);
        for (var cr = 1; cr < 7; cr++) {
          var ca = Math.acos((BR - BA) / (BR + BT)) * cr / 7.2;
          leaf(M(back, at(sd * (-(BR - BA) + Math.cos(ca) * (BR + BT + 0.02)), BS + Math.sin(ca) * (BR + BT + 0.02), 0.2, 0, 0, sd * (ca - Math.PI / 2 + 0.5))), 0.07, '--rvd-stone');
        }
      });
      glow('--rvd-star', starGeo(0.15, 8), M(back, at(0, btop + 0.06, 0.32)));
      glow('--rvd-fall', starGeo(0.07, 4), M(back, at(0, btop + 0.06, 0.33)));
      sign(M(back, at(0, btop + 0.45, 0.36)), ['The Faery Yurt', 'the way back, through the arch'], 1.5);
      plaque(at(-3.05, 1.5, 15.6, E - 0.25), { title: 'The Road to Rivendell', w: 1.25, size: 38, lines: [
        'Middle-earth is J. R. R. Tolkien’s. This valley is our own drawing of a hidden valley at dusk, made for Helen Edgar’s room off her yurt. It is not the films’ valley and not a copy of anybody’s painting.',
        'Over the bridge: a map, a desk that writes your words in Elvish letters, a harp, and the films’ trailers and music in the hall.'] });
      stops.push({ name: 'on the last stretch of the road, on a ledge under the cliff, the bridge ahead and the valley opening', x: 0, z: 15.6, yaw: 0 });

      // ── THE BRIDGE: narrow, of pale stone, three pointed arches under it ─
      var BL = 11.4, BZ = 0.8;
      box(2.9, 0.5, BL, at(0, -0.25, BZ + BL / 2), '--rvd-stone', false);
      box(2.2, 0.012, BL, at(0, 0.006, BZ + BL / 2), '--rvd-ink-2', false, false);
      for (var bj = 0; bj < 15; bj++) box(2.2, 0.004, 0.04, at(0, 0.014, BZ + 0.4 + bj * 0.76), '--rvd-rock', false, false);
      [-1, 1].forEach(function (sd) {
        // The low kerb, thick, with a rolled top and a stud every stride.
        box(0.34, 0.3, BL, at(sd * 1.28, 0.15, BZ + BL / 2), '--rvd-stone', false);
        var roll = new T.CylinderGeometry(0.1, 0.1, BL, 8); roll.rotateX(E);
        kit.piece(roll, at(sd * 1.28, 0.32, BZ + BL / 2), '--rvd-stone', false);
        for (var sdn = 0; sdn < 8; sdn++) kit.piece(new T.SphereGeometry(0.09, 8, 6), at(sd * 1.28, 0.44, BZ + 0.5 + sdn * 1.48), '--rvd-stone', false);
        // The spandrel under it, three pointed arches cut out of one wall.
        var a = 1.38, r = 2.2, ah = apex(a, r), th = Math.acos((r - a) / r), sh = new T.Shape(), vb = -5.2;
        sh.moveTo(0, -0.5); sh.lineTo(BL, -0.5); sh.lineTo(BL, vb);
        for (var k = 2; k >= 0; k--) {
          var cx = BL / 6 + k * BL / 3;
          sh.lineTo(cx + a, vb); sh.absarc(cx - (r - a), vb, r, 0, th, false); sh.absarc(cx + (r - a), vb, r, Math.PI - th, Math.PI, false);
        }
        sh.lineTo(0, vb); sh.lineTo(0, -0.5);
        kit.piece(new T.ExtrudeGeometry(sh, { depth: 0.3, bevelEnabled: false, curveSegments: 10 }), at(sd > 0 ? 1.45 : -1.15, 0, BZ, -E), '--rvd-stone', false);
        // A moulding along its top, and a carved boss over each arch's point.
        box(0.1, 0.14, BL, at(sd * 1.5, -0.6, BZ + BL / 2), '--rvd-ink-2', false);
        for (k = 0; k < 3; k++) glow('--rvd-star', starGeo(0.2, 8), at(sd * 1.47, vb + ah + 0.55, BZ + BL / 6 + k * BL / 3, sd * E), 0.8);
      });
      // The piers, down into the river, a cutwater on each side of each.
      [BL / 3, 2 * BL / 3].forEach(function (pzz) {
        box(2.9, 4.6, 0.9, at(0, -7.5, BZ + pzz), '--rvd-stone', false);
        [-1, 1].forEach(function (sd) { kit.piece(new T.CylinderGeometry(0.6, 0.7, 4.6, 3), at(sd * 1.75, -7.5, BZ + pzz, sd * E), '--rvd-stone', false); });
        glow('--rvd-fall', new T.RingGeometry(1.7, 2.1, 20), at(0, WATER + 0.05, BZ + pzz, 0, -Math.PI / 2), 0.3);
      });
      box(2.9, 4.6, 0.5, at(0, -7.5, BZ + 0.25), '--rvd-stone', false);
      box(2.9, 4.6, 0.5, at(0, -7.5, BZ + BL - 0.25), '--rvd-stone', false);
      var midBridge = { name: 'on the bridge, over the river, falls coming down the cliffs on both sides', x: 0, z: 6.5, yaw: 0 };
      stops.push(midBridge);
      var bridgeLeft = { name: 'at the bridge’s left kerb, looking up the gorge at the falls and the pool they fill', x: -0.5, z: 5.2, yaw: E + 0.35, pitch: 0.05 };
      stops.push(bridgeLeft);

      // ── THE TERRACE: paving, a balustrade, lamps, trees ─────────────────
      box(TX * 2, 0.3, TZ0 - TZ1, at(0, -0.15, (TZ0 + TZ1) / 2), '--rvd-ink-2', false);
      for (var jx = -6; jx <= 6; jx++) box(0.03, 0.004, TZ0 - TZ1, at(jx * 1.6, 0.003, (TZ0 + TZ1) / 2), '--rvd-rock', false, false);
      for (var jz = 0; jz < 14; jz++) box(TX * 2, 0.004, 0.03, at(0, 0.003, TZ0 - 0.8 - jz * 1.6), '--rvd-rock', false, false);
      // A star of darker stone set in the paving where the bridge lands, and
      // a ring of it round the pavilion.
      kit.piece(starGeo(1.5, 8, 0.45), at(0, 0.008, -1.2, 0, -Math.PI / 2), '--rvd-slate', false, false);
      kit.piece(starGeo(0.7, 8, 0.45), at(0, 0.011, -1.2, Math.PI / 8, -Math.PI / 2), '--rvd-stone', false, false);
      kit.piece(new T.RingGeometry(PR + 0.75, PR + 0.95, 48), at(0, 0.008, PZ, 0, -Math.PI / 2), '--rvd-slate', false, false);
      function balustrade(xa, za, xb, zb) {
        var len = Math.hypot(xb - xa, zb - za), ry = Math.atan2(-(zb - za), xb - xa), mx = (xa + xb) / 2, mz = (za + zb) / 2, mm = at(mx, 0, mz, ry);
        box(len, 0.14, 0.26, M(mm, at(0, 0.07, 0)), '--rvd-stone', false);
        box(len, 0.1, 0.24, M(mm, at(0, 0.95, 0)), '--rvd-stone', false);
        var rail = new T.CylinderGeometry(0.07, 0.07, len, 8); rail.rotateZ(E);
        kit.piece(rail, M(mm, at(0, 1.03, 0)), '--rvd-stone', false);
        var n = Math.max(2, Math.round(len / 0.34));
        for (var i = 0; i < n; i++) {
          var u = -len / 2 + (i + 0.5) * len / n;
          cyl(0.028, 0.05, 0.4, M(mm, at(u, 0.34, 0)), '--rvd-stone', false, 6);
          cyl(0.05, 0.028, 0.36, M(mm, at(u, 0.72, 0)), '--rvd-stone', false, 6);
        }
        var posts = Math.max(1, Math.round(len / 3.2));
        for (i = 0; i <= posts; i++) {
          var pu = -len / 2 + i * len / posts;
          box(0.3, 1.14, 0.3, M(mm, at(pu, 0.57, 0)), '--rvd-stone', false);
          kit.piece(new T.ConeGeometry(0.16, 0.34, 4), M(mm, at(pu, 1.31, 0, Math.PI / 4)), '--rvd-stone', false);
          kit.piece(new T.SphereGeometry(0.06, 8, 6), M(mm, at(pu, 1.5, 0)), '--rvd-ink-2', false);
        }
      }
      balustrade(-TX + 0.15, TZ0 - 0.15, -1.75, TZ0 - 0.15);
      balustrade(1.75, TZ0 - 0.15, TX - 0.15, TZ0 - 0.15);
      balustrade(-TX + 0.15, TZ0 - 0.15, -TX + 0.15, TZ1 + 0.3);
      balustrade(TX - 0.15, TZ0 - 0.15, TX - 0.15, -11.2);
      balustrade(TX - 0.15, -16.2, TX - 0.15, TZ1 + 0.3);
      // SILVER LAMPS on slender posts: a stem, a bud of four leaves, and the
      // light in it. The light itself is the kit's, so it can be turned down.
      var lampHeads = [], lampGlow = [];
      function lamp(x, z, h) {
        h = h || 2.5;
        cyl(0.07, 0.11, 0.12, at(x, 0.06, z), '--rvd-stone', false, 8);
        cyl(0.03, 0.05, h - 0.3, at(x, (h - 0.3) / 2 + 0.1, z), '--rvd-stone', false, 6);
        kit.piece(new T.SphereGeometry(0.05, 8, 6), at(x, h * 0.45, z), '--rvd-ink-2', false);
        for (var k = 0; k < 4; k++) {
          var arc = new T.TorusGeometry(0.17, 0.012, 5, 10, Math.PI * 0.8);
          kit.piece(arc, at(x, h - 0.02, z, k * E, 0, -Math.PI * 0.4 + E), '--rvd-stone', false);
        }
        kit.piece(new T.ConeGeometry(0.03, 0.16, 6), at(x, h + 0.26, z), '--rvd-stone', false);
        lampHeads.push([x, h, z]);
        lampGlow.push([new T.SphereGeometry(0.3, 12, 8), at(x, h, z)]);
      }
      [[-1.7, 12.5], [1.7, 12.5], [-1.75, -0.1], [1.75, -0.1], [-4.3, -4.2], [4.3, -4.2], [-3.3, -19.4], [3.3, -19.4], [8.9, -5.3, 2.1], [-9.2, -9.7, 2.3], [-9.2, -17.5], [9.2, -18.8]].forEach(function (l) { lamp(l[0], l[1], l[2]); });
      lampGlow.forEach(function (g) { glow('--rvd-fall', g[0], g[1], 0.1); });
      var washA = new T.PointLight(kit.col('--rvd-fall'), 12, 9, 1.5); washA.position.set(0, 2.9, 6.5); kit.scene.add(washA);
      var washB = new T.PointLight(kit.col('--rvd-fall'), 16, 11, 1.5); washB.position.set(0, 3.4, -2.6); kit.scene.add(washB);
      var washC = new T.PointLight(kit.col('--rvd-fall'), 16, 11, 1.5); washC.position.set(-6.5, 3, -9); kit.scene.add(washC);
      var washD = new T.PointLight(kit.col('--rvd-fall'), 16, 12, 1.5); washD.position.set(0, 3.2, -15); kit.scene.add(washD);

      // TREES in autumn: a pale trunk, a few boughs, a crown of gold and
      // russet; and their leaves fallen on the paving.
      function tree(x, z, s, seed, base) {
        var b0 = base || 0, th = 2.3 * s;
        cyl(0.07 * s, 0.13 * s, th, at(x, b0 + th / 2, z, 0, 0, (hash(seed, 20, 1) - 0.5) * 0.12), '--rvd-stone', false, 7);
        for (var mk = 0; mk < 5; mk++) cyl(0.1 * s, 0.1 * s, 0.03, at(x, b0 + 0.4 + mk * 0.38 * s, z), '--rvd-slate', false, 7);
        for (var bq = 0; bq < 4; bq++) {
          var ba = bq * 1.7 + seed, bl = (0.9 + hash(seed, 21, bq) * 0.7) * s;
          rod(V3(x, b0 + th * (0.72 + bq * 0.07), z), V3(x + Math.cos(ba) * bl, b0 + th + bl * 0.55, z + Math.sin(ba) * bl), 0.045 * s, '--rvd-stone', 5, 0.02 * s);
        }
        for (var c = 0; c < 34; c++) {
          var ca2 = hash(seed, 22, c) * 6.3, cr2 = Math.sqrt(hash(seed, 23, c)) * 1.5 * s, cy = b0 + th + (hash(seed, 24, c) - 0.25) * 1.9 * s;
          var blob = new T.SphereGeometry((0.34 + hash(seed, 25, c) * 0.3) * s, 6, 4); blob.scale(1, 0.68, 1);
          kit.piece(blob, at(x + Math.cos(ca2) * cr2, cy, z + Math.sin(ca2) * cr2, c), hash(seed, 26, c) > 0.36 ? '--rvd-leaf' : '--rvd-ember', false);
        }
      }
      function planter(x, z) {
        cyl(0.62, 0.5, 0.5, at(x, 0.25, z), '--rvd-stone', false, 8);
        cyl(0.68, 0.68, 0.07, at(x, 0.53, z), '--rvd-stone', false, 8);
        cyl(0.55, 0.55, 0.03, at(x, 0.56, z), '--rvd-deep', false, 8);
      }
      [[-8.6, -1.6, 1.25], [8.6, -1.6, 1.15], [-8.5, -12.6, 1.35], [4.4, -14.2, 1.0], [-4.4, -14.2, 1.05], [8.7, -19.2, 1.2]].forEach(function (t, n) { planter(t[0], t[1]); tree(t[0], t[1], t[2], n + 3, 0.5); });
      // Wild ones off the terrace: on the ledge's rocks, on the shelf to the right, across the pool.
      [[-4.9, 13.4, 1.0, 3.2], [4.8, 16.4, 1.1, 4.2], [14.6, -3.5, 1.3, 1.6], [15.2, -20.5, 1.5, 2.4], [13.5, 2.5, 0.9, 0.4]].forEach(function (t, n) { tree(t[0], t[1], t[2], n + 20, t[3]); });
      for (var lf = 0; lf < 420; lf++) {
        var lx = (hash(lf, 27, 1) - 0.5) * 2 * (TX - 0.4), lz = TZ1 + 0.5 + hash(lf, 27, 2) * (TZ0 - TZ1 - 1);
        if (lf > 380) { lx = (hash(lf, 27, 1) - 0.5) * 2; lz = 1 + hash(lf, 27, 2) * 16; }
        var lg = new T.CircleGeometry(0.035 + hash(lf, 27, 3) * 0.03, 5); lg.scale(1, 1.6, 1);
        kit.piece(lg, at(lx, 0.016 + (lf % 5) * 0.0006, lz, hash(lf, 27, 4) * 6.3, -Math.PI / 2), lf % 3 ? '--rvd-leaf' : '--rvd-ember', false, false);
      }
      stops.push({ name: 'at the head of the terrace, off the bridge, the pavilion ahead and the hall behind it', x: 0, z: -1.4, yaw: 0 });

      // ── A CLUSTERED PILLAR, with a leafy capital; a creeper up some ─────
      function pillar(x, z, h, r, seed, vine) {
        cyl(r * 2.0, r * 2.2, 0.14, at(x, 0.07, z), '--rvd-stone', false, 8);
        cyl(r * 1.5, r * 1.8, 0.14, at(x, 0.21, z), '--rvd-stone', false, 8);
        cyl(r * 0.8, r * 0.88, h - 0.6, at(x, 0.28 + (h - 0.6) / 2, z), '--rvd-stone', false, 10);
        for (var k = 0; k < 4; k++) {
          var ka = k * E + Math.PI / 4;
          cyl(r * 0.28, r * 0.3, h - 0.66, at(x + Math.cos(ka) * r * 0.92, 0.3 + (h - 0.66) / 2, z + Math.sin(ka) * r * 0.92), '--rvd-ink-2', false, 6);
        }
        cyl(r * 1.28, r * 1.28, 0.05, at(x, h * 0.52, z), '--rvd-stone', false, 10);
        cyl(r * 1.9, r * 1.0, 0.34, at(x, h - 0.2, z), '--rvd-stone', false, 8);
        for (k = 0; k < 8; k++) leaf(at(x + Math.cos(k * E / 2) * r * 1.5, h - 0.2, z + Math.sin(k * E / 2) * r * 1.5, -k * E / 2 + E, -0.5), r * 0.55, '--rvd-stone');
        box(r * 3.9, 0.1, r * 3.9, at(x, h + 0.02, z, seed), '--rvd-stone', false);
        if (vine) for (var v = 0; v < 34; v++) {
          var va = v * 0.62 + seed, vy = 0.3 + v * (h - 0.5) / 34;
          leaf(at(x + Math.cos(va) * r * 1.2, vy, z + Math.sin(va) * r * 1.2, -va, 0.3, v), 0.07, v % 6 === 0 ? '--rvd-ember' : v % 4 === 0 ? '--rvd-leaf' : '--rvd-pine');
        }
      }

      // ── THE PAVILION: eight pillars, pointed arches, a ribbed dome ──────
      var PH = 3.0, pil = [];
      for (var pi = 0; pi < 8; pi++) {
        var pang = (pi + 0.5) * Math.PI / 4;
        pil.push([Math.sin(pang) * PR, PZ - Math.cos(pang) * PR]);
        pillar(pil[pi][0], pil[pi][1], PH, 0.19, pi, pi % 2 === 1);
      }
      var chord = 2 * PR * Math.sin(Math.PI / 8), AA = chord / 2 - 0.2, AR = 1.55, top = PH + 0.07 + apex(AA + 0.17, AR + 0.17);
      for (pi = 0; pi < 8; pi++) {
        var p0 = pil[pi], p1 = pil[(pi + 1) % 8], mx = (p0[0] + p1[0]) / 2, mz = (p0[1] + p1[1]) / 2, ry = Math.atan2(-(p1[1] - p0[1]), p1[0] - p0[0]);
        var am = at(mx, PH + 0.07, mz, ry);
        band(AA, AR, 0.17, 0.3, M(am, at(0, 0, -0.15)), '--rvd-stone');
        band(AA - 0.05, AR - 0.05, 0.05, 0.36, M(am, at(0, 0, -0.18)), '--rvd-ink-2');
        // A leaf cut at every hand's breadth up the arch, and a star at its point.
        [-1, 1].forEach(function (sd) {
          for (var cr = 1; cr < 5; cr++) {
            var ca = Math.acos((AR - AA) / (AR + 0.17)) * cr / 5.2;
            leaf(M(am, at(sd * (-(AR - AA) + Math.cos(ca) * (AR + 0.19)), Math.sin(ca) * (AR + 0.19), 0, 0, 0, sd * (ca - E + 0.5))), 0.06, '--rvd-stone');
          }
        });
        glow('--rvd-star', starGeo(0.12, 8), M(am, at(0, apex(AA + 0.17, AR + 0.17) + 0.16, 0.17)));
        glow('--rvd-star', starGeo(0.12, 8), M(am, at(0, apex(AA + 0.17, AR + 0.17) + 0.16, -0.17, Math.PI)));
      }
      // The ring the dome stands on, the dome, its ribs and its star.
      function ringSolid(r0, r1, y0, y1, ink) { kit.piece(new T.LatheGeometry([new T.Vector2(r0, y0), new T.Vector2(r1, y0), new T.Vector2(r1, y1), new T.Vector2(r0, y1), new T.Vector2(r0, y0)], 8), at(0, 0, PZ), ink, false); }
      ringSolid(PR - 0.32, PR + 0.32, top + 0.05, top + 0.45, '--rvd-stone');
      ringSolid(PR - 0.4, PR + 0.42, top + 0.45, top + 0.55, '--rvd-ink-2');
      var prof = [], DH = 2.9, DB = top + 0.55;
      for (var dp = 0; dp <= 12; dp++) { var du = dp / 12; prof.push(new T.Vector2((PR + 0.3) * Math.pow(Math.cos(du * E), 0.8) + 0.02, DB + DH * Math.pow(du, 0.9) * (1 + 0.16 * Math.sin(du * Math.PI)))); }
      kit.piece(new T.LatheGeometry(prof, 24), at(0, 0, PZ), '--rvd-slate', false);
      var inner = prof.map(function (p) { return new T.Vector2(Math.max(0.01, p.x - 0.14), p.y - 0.1); }).reverse();
      kit.piece(new T.LatheGeometry(inner, 24), at(0, 0, PZ), '--rvd-dusk', false);
      for (pi = 0; pi < 8; pi++) {
        var ra = (pi + 0.5) * Math.PI / 4;
        for (dp = 0; dp < 12; dp++) rod(V3(Math.sin(ra) * (prof[dp].x + 0.03), prof[dp].y, PZ - Math.cos(ra) * (prof[dp].x + 0.03)), V3(Math.sin(ra) * (prof[dp + 1].x + 0.03), prof[dp + 1].y, PZ - Math.cos(ra) * (prof[dp + 1].x + 0.03)), 0.05, '--rvd-stone', 5);
      }
      cyl(0.02, 0.12, 1.1, at(0, DB + DH + 0.75, PZ), '--rvd-stone', false, 6);
      glow('--rvd-star', starGeo(0.34, 8), at(0, DB + DH + 1.45, PZ));
      glow('--rvd-star', starGeo(0.34, 8), at(0, DB + DH + 1.45, PZ, E));
      // Stars painted inside the dome, gold on its dusk.
      for (var ds = 0; ds < 46; ds++) {
        var dsu = 0.12 + hash(ds, 30, 1) * 0.8, dsa = hash(ds, 30, 2) * 6.3, dpi = Math.min(11, Math.floor(dsu * 12)), dr = inner[12 - dpi].x - 0.06;
        glow(ds % 4 ? '--rvd-star' : '--rvd-fall', starGeo(0.04 + hash(ds, 30, 3) * 0.05, 4), at(Math.sin(dsa) * dr, inner[12 - dpi].y - 0.03, PZ - Math.cos(dsa) * dr, 0, E));
      }
      // Its floor: a round of pale stone, a darker ring, and a star.
      kit.piece(new T.CircleGeometry(PR + 0.45, 40), at(0, 0.006, PZ, 0, -Math.PI / 2), '--rvd-stone', false, false);
      kit.piece(new T.RingGeometry(1.75, 1.95, 40), at(0, 0.009, PZ, 0, -Math.PI / 2), '--rvd-slate', false, false);
      // THE ROUND TABLE, of stone on a carved foot, and on it a vellum map
      // drawn in sepia and red: the coast, the mountains, the rivers, the
      // woods, the road in dots and a star where it ends.
      cyl(0.5, 0.62, 0.12, at(0, 0.06, PZ), '--rvd-stone', false, 12);
      cyl(0.2, 0.3, 0.56, at(0, 0.4, PZ), '--rvd-stone', false, 10);
      for (var tl = 0; tl < 8; tl++) leaf(at(Math.sin(tl * E / 2) * 0.3, 0.62, PZ + Math.cos(tl * E / 2) * 0.3, tl * E / 2, -0.6), 0.1, '--rvd-stone');
      cyl(1.05, 0.95, 0.1, at(0, 0.75, PZ), '--rvd-stone', false, 28);
      kit.piece(new T.TorusGeometry(1.03, 0.03, 6, 36), at(0, 0.8, PZ, 0, E), '--rvd-ink-2', false);
      var chart = kit.paper(1000, 760, function (c) {
        function line(pts, close) { c.beginPath(); pts.forEach(function (p, i) { if (i) c.lineTo(p[0], p[1]); else c.moveTo(p[0], p[1]); }); if (close) c.closePath(); }
        c.fillStyle = kit.ink('--rvd-page'); c.fillRect(0, 0, 1000, 760);
        c.strokeStyle = kit.ink('--rvd-pen'); c.lineWidth = 6; c.strokeRect(14, 14, 972, 732); c.lineWidth = 2; c.strokeRect(26, 26, 948, 708);
        c.lineJoin = 'round'; c.lineCap = 'round';
        c.globalAlpha = 0.16; c.fillStyle = kit.ink('--rvd-water'); line(COAST.concat([[26, 734], [26, 26]]), true); c.fill(); c.globalAlpha = 1;
        c.lineWidth = 4; line(COAST); c.stroke();
        c.strokeStyle = kit.ink('--rvd-water'); c.lineWidth = 3.4; RIVERS.forEach(function (r) { line(r); c.stroke(); });
        c.fillStyle = kit.ink('--rvd-pine'); c.globalAlpha = 0.55; WOODS.forEach(function (w) { line(w, true); c.fill(); }); c.globalAlpha = 1;
        c.strokeStyle = kit.ink('--rvd-pen'); c.lineWidth = 2.6;
        RANGES.forEach(function (rg, ri) {
          for (var i = 0; i < rg.length - 1; i++) for (var t = 0; t < 3; t++) {
            var x = rg[i][0] + (rg[i + 1][0] - rg[i][0]) * t / 3 + (hash(i, ri, t) - 0.5) * 8, y = rg[i][1] + (rg[i + 1][1] - rg[i][1]) * t / 3, h = 11 + hash(t, i, ri) * 7;
            c.beginPath(); c.moveTo(x - h * 0.8, y + h * 0.5); c.lineTo(x, y - h * 0.6); c.lineTo(x + h * 0.8, y + h * 0.5); c.stroke();
            c.beginPath(); c.moveTo(x, y - h * 0.6); c.lineTo(x + h * 0.2, y + h * 0.3); c.stroke();
          }
        });
        c.strokeStyle = kit.ink('--rvd-red'); c.lineWidth = 4; c.setLineDash([3, 10]); line(ROAD); c.stroke(); c.setLineDash([]);
        c.fillStyle = kit.ink('--rvd-red');
        c.beginPath(); for (var i = 0; i < 16; i++) { var a = i / 16 * Math.PI * 2, r = i % 2 ? 5 : 14; c.lineTo(538 + Math.sin(a) * r, 252 - Math.cos(a) * r); } c.closePath(); c.fill();
        [[284, 268], [372, 266], [430, 262]].forEach(function (p) { c.beginPath(); c.arc(p[0], p[1], 5, 0, Math.PI * 2); c.fill(); });
        c.font = 'italic 600 30px "Cormorant Garamond"'; c.textAlign = 'left';
        c.fillText('Rivendell', 556, 240);
        c.fillStyle = kit.ink('--rvd-pen'); c.font = 'italic 24px "Cormorant Garamond"';
        c.fillText('The Shire', 222, 300); c.fillText('Mirkwood', 660, 268); c.fillText('Rohan', 566, 508); c.fillText('Gondor', 520, 630); c.fillText('Mordor', 800, 590);
        c.font = '600 22px "Cormorant Garamond"'; c.textAlign = 'center';
        c.fillText('T H E   W E S T   O F   M I D D L E - E A R T H', 500, 62);
        // A compass, a ring and eight points, in the corner.
        c.strokeStyle = kit.ink('--rvd-pen'); c.lineWidth = 2; c.beginPath(); c.arc(880, 150, 44, 0, Math.PI * 2); c.stroke();
        c.fillStyle = kit.ink('--rvd-red'); c.beginPath(); for (i = 0; i < 16; i++) { a = i / 16 * Math.PI * 2; r = i % 4 === 0 ? 58 : i % 2 ? 9 : 30; c.lineTo(880 + Math.sin(a) * r, 150 - Math.cos(a) * r); } c.closePath(); c.fill();
      });
      kit.sheet(chart, 1.5, 1.14, at(0, 0.812, PZ + 0.05, 0, -E));
      // Things laid on it: a ring of brass for measuring by, two river stones
      // to hold the corners down (one can be picked up), and a small lamp.
      kit.piece(new T.TorusGeometry(0.13, 0.012, 6, 24), at(0.62, 0.83, PZ - 0.42, 0, E), '--rvd-star', false);
      kit.piece(new T.TorusGeometry(0.08, 0.008, 6, 20), at(0.62, 0.835, PZ - 0.42, 0, E), '--rvd-star', false);
      var stoneG = new T.DodecahedronGeometry(0.07, 0); stoneG.scale(1.3, 0.6, 1);
      kit.piece(stoneG.clone(), at(-0.7, 0.85, PZ - 0.44, 0.5), '--rvd-rock', false);
      var pebble = kit.facets(stoneG, at(0.7, 0.85, PZ + 0.52, 1.1), '--rvd-rock');
      kit.hold(pebble, { say: 'a river stone' });
      lampHeads.push([-0.66, 1.02, PZ + 0.5]);
      cyl(0.02, 0.05, 0.16, at(-0.66, 0.9, PZ + 0.5), '--rvd-stone', false, 6);
      var tableLight = new T.PointLight(kit.col('--rvd-fall'), 4, 5, 1.5); tableLight.position.set(-0.4, 1.5, PZ + 0.4); kit.scene.add(tableLight);
      // Low stone seats round the table, a cushion on each.
      var velvet = kit.cloth('velvet', '--rvd-pine', '--rvd-water', 4), weave = kit.cloth('weave', '--rvd-slate', '--rvd-star', 5), weave2 = kit.cloth('weave', '--rvd-ember', '--rvd-leaf', 5), knit = kit.cloth('knit', '--rvd-rock', '--rvd-fall', 4);
      var tableSeats = [];
      [[-1.75, 0.55, 0], [1.75, 0.55, 1], [-1.2, 1.6, 2], [1.2, 1.6, 3]].forEach(function (c) {
        var sx = c[0], sz = PZ + c[1], yaw = Math.atan2(sx, sz - PZ);
        cyl(0.34, 0.3, 0.36, at(sx, 0.18, sz), '--rvd-stone', false, 10);
        var cg = new T.SphereGeometry(0.33, 18, 10); cg.scale(1, 0.3, 1);
        var cm = kit.fabric(cg, at(sx, 0.42, sz), [velvet, weave, weave2, knit][c[2]]);
        tableSeats.push(kit.sit({ x: sx, z: sz, yaw: yaw, say: 'Sit at the map table', up: 'Stand up from the table', squash: cm,
          at: [kit.touch(0.7, 0.5, 0.7, at(sx, 0.45, sz))], sat: 'You sit on a cushion at the round table, the map in front of you.' }));
      });

      // HER ROOM'S OWN PAGE, standing in the hall's great doorway across the
      // court (the hall is built further down; the page is hung first because
      // everything lifted off it is lifted out of this frame).
      var PGW = 2.9, PGH = PGW * 800 / 1180;
      var frame = kit.screen(1180, 800, PGW, at(0, 0.62 + PGH / 2, TZ1 + 0.16), 'The Road to Rivendell\u2019s own page, standing in the hall\u2019s great doorway', [-TX, TX, TZ1, -11.4]);

      // THE PAGE'S OWN MAP, standing between the two back pillars on a plinth
      // of carved stone, so the map you read is the one her page draws.
      var MZ = PZ - PR * Math.cos(Math.PI / 8) - 0.05;
      box(2.3, 0.7, 0.34, at(0, 0.35, MZ - 0.1), '--rvd-stone', false);
      box(2.4, 0.08, 0.42, at(0, 0.72, MZ - 0.1), '--rvd-ink-2', false);
      var theMap = kit.lift(frame, '.rvd-chart', { w: 1000, ww: 2.05, m: at(0, 0.78, MZ, 0), zone: [-4.6, 4.6, MZ + 0.1, -2.2] });
      sign(at(0, 2.78, MZ + 0.03), ['The map', 'the west of Middle-earth, our own drawing'], 1.5);
      stops.push({ name: 'in the pavilion, at the round table, with the map of the west of Middle-earth standing behind it', x: 0, z: PZ + 2.1, yaw: 0, pitch: -0.03, frame: theMap.el, acts: tableSeats });

      // ── THE WRITING DESK, in a loggia on the right of the terrace ────────
      // dk faces the terrace: its +z is the world's -x. Two pillars and a
      // pergola with a creeper over it, a back wall of stone, a desk on
      // trestles with a writing slope, leaves of vellum written on, an inkwell
      // with a quill in it (which can be picked up), books, a scroll, a lamp.
      var dk = at(8.35, 0, PZ, -E);
      function dkw(lx, lz) { return [8.35 - lz, PZ + lx]; }
      box(3.4, 3.5, 0.3, M(dk, at(0, 1.75, -0.8)), '--rvd-slate', false);
      box(3.6, 0.16, 0.4, M(dk, at(0, 3.56, -0.8)), '--rvd-stone', false);
      band(1.3, 1.9, 0.14, 0.12, M(dk, at(0, 1.9, -0.66)), '--rvd-stone');
      [-1.45, 1.45].forEach(function (lx, n) { var w = dkw(lx, 0.95); pillar(w[0], w[1], 2.9, 0.15, n + 11, true); });
      [-1.45, 0, 1.45].forEach(function (lx) { var a0 = dkw(lx, 1.05), a1 = dkw(lx, -0.75); rod(V3(a0[0], 3.05, a0[1]), V3(a1[0], 3.35, a1[1]), 0.05, '--rvd-stone', 5); });
      for (var pg = 0; pg < 7; pg++) { var g0 = dkw(-1.7, 0.9 - pg * 0.26), g1 = dkw(1.7, 0.9 - pg * 0.26); rod(V3(g0[0], 3.1 + pg * 0.045, g0[1]), V3(g1[0], 3.1 + pg * 0.045, g1[1]), 0.025, '--rvd-ink-2', 4); }
      for (pg = 0; pg < 60; pg++) { var gw = dkw((hash(pg, 31, 1) - 0.5) * 3.4, 1.0 - hash(pg, 31, 2) * 1.7); leaf(at(gw[0], 3.2 + hash(pg, 31, 3) * 0.2 - (hash(pg, 31, 4) > 0.8 ? 0.4 : 0), gw[1], pg, hash(pg, 31, 5) * 2), 0.08, pg % 5 === 0 ? '--rvd-ember' : pg % 3 === 0 ? '--rvd-leaf' : '--rvd-pine'); }
      box(1.85, 0.07, 0.86, M(dk, at(0, 0.8, 0)), '--rvd-stone', false);
      [-0.78, 0.78].forEach(function (lx) {
        box(0.1, 0.78, 0.72, M(dk, at(lx, 0.39, 0)), '--rvd-stone', false);
        band(0.2, 0.3, 0.04, 0.12, M(dk, at(lx - 0.06, 0.2, 0, E)), '--rvd-ink-2');
      });
      box(1.5, 0.05, 0.06, M(dk, at(0, 0.16, 0.2)), '--rvd-stone', false);
      box(1.15, 0.03, 0.62, M(dk, at(-0.12, 0.9, 0.06, 0, 0.16)), '--rvd-rock', false);
      var script = kit.paper(256, 340, function (c) {
        c.fillStyle = kit.ink('--rvd-page'); c.fillRect(0, 0, 256, 340);
        c.strokeStyle = kit.ink('--rvd-pen'); c.lineWidth = 2.2; c.lineCap = 'round';
        for (var row = 0; row < 9; row++) {
          var y = 52 + row * 31; c.beginPath(); c.moveTo(34, y - 12); c.lineTo(34 + 188 * (row === 8 ? 0.55 : 1), y - 12); c.stroke();
          for (var k = 0; k < (row === 8 ? 7 : 13); k++) { var x = 40 + k * 14.4, hh = 6 + hash(row, k, 3) * 9; c.beginPath(); c.moveTo(x, y - 12); c.bezierCurveTo(x - 3, y - 12 + hh, x + 9, y - 12 + hh, x + 7, y - 9); c.stroke(); if (hash(row, k, 4) > 0.6) { c.beginPath(); c.arc(x + 4, y - 20, 1.6, 0, 6.3); c.fill(); } }
        }
        c.fillStyle = kit.ink('--rvd-red'); c.beginPath(); for (var i = 0; i < 16; i++) { var a = i / 16 * 6.283, r = i % 2 ? 4 : 11; c.lineTo(128 + Math.sin(a) * r, 22 - Math.cos(a) * r); } c.fill();
      });
      kit.sheet(script, 0.3, 0.4, M(dk, at(-0.2, 0.928, 0.07, 0.12, -E + 0.16)));
      kit.sheet(script, 0.3, 0.4, M(dk, at(0.22, 0.922, 0.1, -0.2, -E + 0.16)));
      kit.sheet(script, 0.3, 0.4, M(dk, at(0.6, 0.842, 0.2, 0.5, -E)));
      cyl(0.05, 0.06, 0.08, M(dk, at(0.66, 0.875, -0.24)), '--rvd-deep', false, 10);
      kit.piece(new T.TorusGeometry(0.05, 0.008, 5, 14), M(dk, at(0.66, 0.916, -0.24, 0, E)), '--rvd-star', false);
      function quillGeo() {
        var sh = new T.CylinderGeometry(0.004, 0.007, 0.3, 5); sh.translate(0, 0.15, 0);
        var pl = new T.SphereGeometry(0.05, 8, 5); pl.scale(0.5, 2.6, 0.12); pl.translate(0.012, 0.3, 0);
        var a = sh.toNonIndexed(), b = pl.toNonIndexed(), pos = new Float32Array(a.attributes.position.array.length + b.attributes.position.array.length), nor = new Float32Array(pos.length);
        pos.set(a.attributes.position.array, 0); pos.set(b.attributes.position.array, a.attributes.position.array.length);
        nor.set(a.attributes.normal.array, 0); nor.set(b.attributes.normal.array, a.attributes.normal.array.length);
        var out = new T.BufferGeometry(); out.setAttribute('position', new T.BufferAttribute(pos, 3)); out.setAttribute('normal', new T.BufferAttribute(nor, 3));
        return out;
      }
      var quill = kit.facets(quillGeo(), M(dk, at(0.66, 0.88, -0.24, 0, 0.18, -0.3)), '--rvd-fall');
      kit.hold(quill, { say: 'a quill pen' });
      kit.piece(quillGeo(), M(dk, at(-0.5, 0.955, 0.12, 0.6, E - 0.2, 0)), '--rvd-ink-2', false);
      [['--rvd-red', 0.36], ['--rvd-pine', 0.32], ['--rvd-pen', 0.28]].forEach(function (bk, n) {
        box(bk[1], 0.05, 0.24, M(dk, at(-0.64, 0.862 + n * 0.054, -0.2, 0.1 + n * 0.22)), bk[0], false);
        box(bk[1] - 0.02, 0.036, 0.01, M(dk, at(-0.64, 0.862 + n * 0.054, -0.2, 0.1 + n * 0.22)).multiply(at(0, 0, 0.12)), '--rvd-page', false);
      });
      var scrollG = new T.CylinderGeometry(0.035, 0.035, 0.4, 10); scrollG.rotateZ(E);
      var scroll = kit.facets(scrollG, M(dk, at(0.1, 0.875, -0.3, 0.25)), '--rvd-page');
      kit.hold(scroll, { say: 'a rolled leaf of vellum' });
      cyl(0.02, 0.05, 0.3, M(dk, at(-0.05, 0.99, -0.34)), '--rvd-stone', false, 6);
      var dl = new T.Vector3().setFromMatrixPosition(M(dk, at(-0.05, 1.22, -0.34)));
      lampHeads.push([dl.x, dl.y, dl.z]);
      // The page's own desk, standing behind the desk's top like an open
      // folio, with her page's two scripts run against it.
      var theDesk = kit.lift(frame, '.rvd-desk', { w: 720, ww: 1.7, m: M(dk, at(0, 1.0, -0.55)), zone: [3.4, TX, -12.2, -2.8] });
      sign(M(dk, at(0, 3.0, -0.62)), ['The writing desk', 'your words, in Elvish letters'], 1.5);
      plaque(M(dk, at(-2.35, 1.45, -0.2, 0.5)), { title: 'The writing desk', w: 1.0, size: 40, lines: [
        'Type something in English and the desk writes the same words in Tengwar, the letters Tolkien made for his Elves.',
        'It writes; it does not translate. The words are still English, in Elvish letters. It keeps nothing and sends nothing.',
        'A headset shows the valley and not the desk itself: the desk is on a screen, here and on the room’s page.'] });
      var dss = dkw(0, 1.05);
      cyl(0.24, 0.2, 0.46, at(dss[0], 0.23, dss[1]), '--rvd-stone', false, 10);
      var stoolCush = new T.SphereGeometry(0.24, 16, 10); stoolCush.scale(1, 0.3, 1);
      var stoolMesh = kit.fabric(stoolCush, at(dss[0], 0.5, dss[1]), weave);
      var deskSeat = kit.sit({ x: dss[0], z: dss[1], yaw: -E, say: 'Sit at the writing desk', up: 'Stand up from the desk', squash: stoolMesh,
        at: [kit.touch(0.6, 0.6, 0.6, at(dss[0], 0.5, dss[1]))], sat: 'You sit on the stool at the writing desk, the vellum and the quills in front of you.' });
      stops.push({ name: 'at the writing desk in its loggia, quills and vellum on it, where your words are written in Tengwar', x: 6.1, z: PZ, yaw: -E, frame: theDesk.el, acts: [deskSeat] });

      // ── THE HARP, benches and cushions, on the left of the terrace ───────
      var hm = at(-8.25, 0, PZ, E);
      function hw(lx, lz) { return [-8.25 + lz, PZ - lx]; }
      kit.fabric(new T.CylinderGeometry(1.9, 1.9, 0.02, 32), M(hm, at(0, 0.014, 0.9)), kit.cloth('pile', '--rvd-slate', '--rvd-water', 8), false);
      kit.piece(new T.TorusGeometry(1.9, 0.03, 5, 40), M(hm, at(0, 0.02, 0.9, 0, E)), '--rvd-star', false);
      box(0.6, 0.1, 0.3, M(hm, at(0.02, 0.05, 0)), '--rvd-leaf', false);
      cyl(0.04, 0.045, 1.75, M(hm, at(-0.35, 0.93, 0)), '--rvd-leaf', false, 8);
      kit.piece(new T.SphereGeometry(0.06, 8, 6), M(hm, at(-0.35, 1.84, 0)), '--rvd-star', false);
      box(0.14, Math.hypot(0.65, 1.33), 0.2, M(hm, at(0.075, 0.785, 0, 0, 0, -Math.atan2(0.65, 1.33))), '--rvd-leaf', false);
      function hrod(a, b, r) { var pa = new T.Vector3(a[0], a[1], 0).applyMatrix4(hm), pb = new T.Vector3(b[0], b[1], 0).applyMatrix4(hm); rod(pa, pb, r, '--rvd-leaf', 6); }
      hrod([-0.35, 1.8], [0.05, 1.78], 0.04); hrod([0.05, 1.78], [0.42, 1.48], 0.04);
      for (var hl = 0; hl < 5; hl++) leaf(M(hm, at(-0.35, 0.5 + hl * 0.28, 0.05, 0, 0, 0.5)), 0.05, '--rvd-star');
      var strung = 0;
      function pluckAt(k) {
        var snd = window.loveCelSounds, n = snd && snd.pluck ? snd.pluck(k) : null;
        return n ? 'The harp, ' + n + '.' : 'The harp’s sound has not loaded yet; try again in a moment.';
      }
      for (var hs = -0.26; hs < 0.36; hs += 0.06) {
        var foot = 0.12 + (hs + 0.25) / 0.65 * 1.33 + 0.05, head = hs < 0.05 ? 1.8 - (hs + 0.35) / 0.4 * 0.02 : 1.78 - (hs - 0.05) / 0.37 * 0.3;
        if (head - foot > 0.08) {
          box(0.009, head - foot - 0.05, 0.009, M(hm, at(hs, (head + foot) / 2, 0)), '--rvd-fall', false);
          (function (k) { kit.strum(kit.touch(0.045, head - foot - 0.05, 0.08, M(hm, at(hs, (head + foot) / 2, 0))), function () { return pluckAt(k); }); })(strung++);
        }
      }
      var harpAt = new T.Vector3().setFromMatrixPosition(M(hm, at(0, 1, 0)));
      kit.spatial(function () { var sd = window.loveCelSounds; return sd ? sd.output('harp') : null; }, harpAt);
      var harpRun = kit.press({ say: 'Run a hand up the harp’s strings', press: function () {
        var snd = window.loveCelSounds;
        if (!snd || !snd.run) return 'The harp’s sound has not loaded yet; try again in a moment.';
        snd.run(strung);
        return 'A hand runs up the harp’s strings, low to high. Touch a string, or press or drag across them, to play it.';
      } });
      // A bench: a slab on two carved feet, and a long cushion on it.
      var seats = [];
      function bench(x, z, ry, cloth, words) {
        var bm = at(x, 0, z, ry);
        box(1.5, 0.1, 0.46, M(bm, at(0, 0.44, 0)), '--rvd-stone', false);
        [-0.56, 0.56].forEach(function (lx) { box(0.14, 0.4, 0.4, M(bm, at(lx, 0.2, 0)), '--rvd-stone', false); band(0.1, 0.16, 0.03, 0.42, M(bm, at(lx, 0.08, -0.21)), '--rvd-ink-2'); });
        var cg = new T.SphereGeometry(0.5, 20, 10); cg.scale(1.42, 0.13, 0.42);
        var cm = kit.fabric(cg, M(bm, at(0, 0.53, 0)), cloth);
        var out = new T.Vector3(0, 0, 0.1).applyMatrix4(bm);
        var seat = kit.sit({ x: out.x, z: out.z, yaw: ry + Math.PI, say: words[0], up: 'Stand up from the bench', squash: cm, at: [kit.touch(1.5, 0.5, 0.5, M(bm, at(0, 0.6, 0)))], sat: words[1] });
        seats.push(seat);
        return seat;
      }
      var hb1 = hw(-1.75, 0.5), hb2 = hw(1.75, 0.5);
      var harpSeatA = bench(hb1[0], hb1[1], E + 0.5, velvet, ['Sit on the bench by the harp', 'You sit on the bench by the harp, the falls across the water behind you.']);
      var harpSeatB = bench(hb2[0], hb2[1], E - 0.5, weave2, ['Sit on the other bench by the harp', 'You sit on the bench by the harp, a birch in gold over you.']);
      var floorSeats = [];
      [[-0.75, 1.55, knit], [0.75, 1.55, weave]].forEach(function (c) {
        var cw = hw(c[0], c[1]), cg = new T.SphereGeometry(0.4, 20, 12); cg.scale(1, 0.3, 1);
        var cm = kit.fabric(cg, at(cw[0], 0.14, cw[1]), c[2]);
        floorSeats.push(kit.sit({ x: cw[0], z: cw[1], yaw: E, say: 'Sit on a cushion by the harp', up: 'Get up from the cushion', squash: cm,
          at: [kit.touch(0.8, 0.4, 0.8, at(cw[0], 0.25, cw[1]))], sat: 'You sit on a cushion on the rug, the harp in front of you.' }));
      });
      var stele = M(hm, at(0, 0, -0.75));
      box(0.2, 2.5, 0.14, M(stele, at(0, 1.25, 0)), '--rvd-stone', false);
      sign(M(stele, at(0, 2.3, 0.09)), ['The harp', 'touch a string, or run a hand up them'], 1.4);
      stops.push({ name: 'at the harp, on its rug on the left of the terrace, benches and cushions round it', x: -6.3, z: PZ, yaw: E, acts: [harpRun, harpSeatA, harpSeatB].concat(floorSeats) });
      // Benches along the balustrades, for looking out.
      var lookSeat = bench(-TX + 0.75, -13.2, E, knit, ['Sit on the bench at the balustrade', 'You sit at the balustrade, looking back across the terrace, the falls loud behind you.']);
      var frontSeatL = bench(-5.6, TZ0 - 0.75, Math.PI, weave, ['Sit on the bench by the bridge', 'You sit with your back to the river, the pavilion in front of you.']);
      var frontSeatR = bench(5.6, TZ0 - 0.75, Math.PI, velvet, ['Sit on the bench under the birch', 'You sit with your back to the river, leaves on the paving round your feet.']);

      // ── THE HALL, across the court ──────────────────────────────────────
      var HF = TZ1 - 0.1, HH = 7.6;
      box(21.8, HH, 0.9, at(0, HH / 2, TZ1 - 0.55), '--rvd-stone', false);
      function bay(x, a, r, spr, t, depth) {
        var m = at(x, 0, HF);
        kit.piece(new T.PlaneGeometry(a * 2, spr), M(m, at(0, spr / 2, 0.02)), '--rvd-slate', false, false);
        kit.piece(new T.ShapeGeometry(fillShape(a, r), 14), M(m, at(0, spr, 0.02)), '--rvd-slate', false, false);
        band(a, r, t, depth, M(m, at(0, spr, 0)), '--rvd-stone');
        band(a - 0.07, r - 0.07, 0.07, depth + 0.06, M(m, at(0, spr, 0)), '--rvd-ink-2');
        [-1, 1].forEach(function (sd) {
          box(t, spr, depth, M(m, at(sd * (a + t / 2), spr / 2, depth / 2)), '--rvd-stone', false);
          for (var k = 0; k < 3; k++) {
            var cx = sd * (a + 0.03 + k * 0.15), cz = depth + 0.02 + k * 0.1;
            cyl(0.055, 0.06, spr - 0.3, M(m, at(cx, spr / 2 + 0.05, cz)), k === 1 ? '--rvd-ink-2' : '--rvd-stone', false, 8);
            cyl(0.085, 0.1, 0.12, M(m, at(cx, 0.06, cz)), '--rvd-stone', false, 8);
            cyl(0.1, 0.06, 0.16, M(m, at(cx, spr - 0.08, cz)), '--rvd-stone', false, 8);
            for (var lf2 = 0; lf2 < 4; lf2++) leaf(M(m, at(cx + Math.sin(lf2 * E) * 0.09, spr - 0.05, cz + Math.cos(lf2 * E) * 0.09, lf2 * E, -0.5)), 0.05, '--rvd-stone');
          }
          for (var cr = 1; cr < 9; cr++) {
            var ca = Math.acos((r - a) / (r + t)) * cr / 9.2;
            leaf(M(m, at(sd * (-(r - a) + Math.cos(ca) * (r + t + 0.03)), spr + Math.sin(ca) * (r + t + 0.03), depth * 0.6, 0, 0, sd * (ca - E + 0.5))), 0.1, '--rvd-stone');
          }
        });
        glow('--rvd-star', starGeo(0.2, 8), M(m, at(0, spr + apex(a + t, r + t) + 0.12, depth + 0.02)));
        return spr + apex(a, r);
      }
      // The great doorway, with the page in it, a lit rose over the page, and
      // three shallow steps under it.
      var CA = 1.75, CS = 3.15, ctop = bay(0, CA, 2.6, CS, 0.3, 0.5);
      glow('--rvd-star', new T.CircleGeometry(0.62, 28), at(0, CS + 1.02, HF + 0.04), 0.9);
      kit.piece(new T.TorusGeometry(0.66, 0.06, 6, 28), at(0, CS + 1.02, HF + 0.08), '--rvd-stone', false);
      kit.piece(starGeo(0.6, 8, 0.42), at(0, CS + 1.02, HF + 0.06), '--rvd-slate', false, false);
      for (var rz = 0; rz < 8; rz++) kit.piece(new T.TorusGeometry(0.16, 0.022, 5, 12), at(Math.sin(rz * E / 2) * 0.98, CS + 1.02 + Math.cos(rz * E / 2) * 0.98, HF + 0.08), '--rvd-stone', false);
      [[4.4, 0.1, 1.0], [4.0, 0.3, 0.7], [3.6, 0.5, 0.4]].forEach(function (st) { box(st[0], 0.2, st[2], at(0, st[1], HF + st[2] / 2), '--rvd-stone', false); });
      sign(at(0, CS - 0.28, HF + 0.52), ['The Road to Rivendell', 'Helen Edgar’s room: its own page stands here'], 2.3);
      stops.push({ name: 'in the court before the hall, with the room’s own page standing in the great doorway', x: 0, z: -16.6, yaw: 0, page: kit.page, frame: frame });
      // The two bays either side: the films' trailers on the left, the
      // records on the right, each lifted off her page and played where it
      // stands, reaching YouTube only when its own button is pressed.
      bay(-6.1, 2.6, 3.4, 2.75, 0.24, 0.4);
      bay(6.1, 2.6, 3.4, 2.75, 0.24, 0.4);
      var theFilms = kit.lift(frame, '.rvd-films', { w: 980, ww: 4.3, m: at(-6.1, 1.2, HF + 0.12), zone: [-TX, -1.2, TZ1, -12.4] });
      sign(at(-6.1, 3.5, HF + 0.1), ['The films', 'their trailers, each on its own press'], 1.8);
      stops.push({ name: 'at the hall’s left bay, with the trailers for the films', x: -6.1, z: -16.8, yaw: 0, frame: theFilms.el });
      var recs = [0, 1, 2].map(function (n) {
        return kit.lift(frame, '.rvd-record', { n: n, w: 560, h: 660, ww: 1.62, m: at(4.42 + n * 1.68, 0.5, HF + 0.12), zone: [1.2, TX, TZ1, -12.4] });
      });
      sign(at(6.1, 3.5, HF + 0.1), ['The music', 'the films’ records, each on its own press'], 1.8);
      stops.push({ name: 'at the hall’s right bay, with the records of the films’ music', x: 6.1, z: -16.8, yaw: 0, frame: recs[0].el });
      // Piers between the bays, a pinnacle on each; a cornice; and under the
      // cornice a row of small lit windows, each a pointed arch.
      [-9.9, -3.1, 3.1, 9.9].forEach(function (x) {
        box(0.7, HH, 0.5, at(x, HH / 2, HF + 0.25), '--rvd-stone', false);
        box(0.9, 0.14, 0.7, at(x, 0.07, HF + 0.3), '--rvd-stone', false);
        kit.piece(new T.ConeGeometry(0.36, 1.8, 4), at(x, HH + 1.15, HF + 0.25, Math.PI / 4), '--rvd-stone', false);
        kit.piece(new T.SphereGeometry(0.1, 8, 6), at(x, HH + 2.1, HF + 0.25), '--rvd-ink-2', false);
      });
      box(22.2, 0.26, 1.2, at(0, HH + 0.13, TZ1 - 0.5), '--rvd-stone', false);
      for (var wn = 0; wn < 17; wn++) {
        var wx = -9.2 + wn * 1.15;
        if (Math.abs(Math.abs(wx) - 3.1) < 0.5 || Math.abs(wx) > 9.5) continue;
        glow('--rvd-star', new T.PlaneGeometry(0.44, 0.5), at(wx, 6.5, HF + 0.03), 0.9);
        glow('--rvd-star', new T.ShapeGeometry(fillShape(0.22, 0.36), 8), at(wx, 6.75, HF + 0.03), 0.9);
        band(0.22, 0.36, 0.07, 0.12, at(wx, 6.75, HF), '--rvd-stone');
        box(0.07, 0.5, 0.12, at(wx - 0.255, 6.5, HF + 0.06), '--rvd-stone', false);
        box(0.07, 0.5, 0.12, at(wx + 0.255, 6.5, HF + 0.06), '--rvd-stone', false);
        box(0.6, 0.06, 0.16, at(wx, 6.23, HF + 0.08), '--rvd-stone', false);
      }

      // ── THE HOUSE, above and behind the hall, climbing the cliff ────────
      function lancet(m, a, h, lit) {
        glow('--rvd-star', new T.PlaneGeometry(a * 2, h), M(m, at(0, h / 2, 0.02)), lit);
        glow('--rvd-star', new T.ShapeGeometry(fillShape(a, a * 1.7), 8), M(m, at(0, h, 0.02)), lit);
        band(a, a * 1.7, 0.08, 0.14, M(m, at(0, h, 0)), '--rvd-stone');
        box(0.05, h + a, 0.1, M(m, at(0, (h + a) / 2, 0.05)), '--rvd-stone', false);
        box(a * 2 + 0.3, 0.07, 0.2, M(m, at(0, -0.03, 0.08)), '--rvd-stone', false);
      }
      function roof(x0, y, z, half, rise, len, ink) {
        kit.piece(new T.ExtrudeGeometry(new T.Shape([new T.Vector2(-half, 0), new T.Vector2(half, 0), new T.Vector2(0, rise)]), { depth: len, bevelEnabled: false }), at(x0, y, z, E), ink || '--rvd-slate', false);
        glow('--rvd-star', starGeo(0.26, 8), at(x0 - 0.05, y + rise + 0.45, z, -E));
        glow('--rvd-star', starGeo(0.26, 8), at(x0 + len + 0.05, y + rise + 0.45, z, E));
        cyl(0.02, 0.05, 0.6, at(x0 + 0.05, y + rise + 0.2, z), '--rvd-stone', false, 5);
        cyl(0.02, 0.05, 0.6, at(x0 + len - 0.05, y + rise + 0.2, z), '--rvd-stone', false, 5);
      }
      // The upper storey: a long gallery of lancets, lit, under a steep roof.
      box(16, 5.2, 6.4, at(0, HH + 2.6, -27), '--rvd-stone', false);
      box(16.4, 0.2, 6.8, at(0, HH + 5.3, -27), '--rvd-ink-2', false);
      for (var ln = 0; ln < 10; ln++) lancet(at(-6.75 + ln * 1.5, HH + 1.3, -23.78), 0.32, 1.9, ln % 4 === 3 ? 0.45 : 0.9);
      box(16.4, 0.14, 0.6, at(0, HH + 0.9, -23.6), '--rvd-stone', false);
      for (ln = 0; ln < 22; ln++) { cyl(0.03, 0.04, 0.5, at(-7.9 + ln * 0.75, HH + 1.22, -23.4), '--rvd-stone', false, 5); }
      box(16.4, 0.08, 0.14, at(0, HH + 1.5, -23.4), '--rvd-stone', false);
      roof(-8.2, HH + 5.4, -27, 3.5, 4.4, 16.4);
      [-5, 0, 5].forEach(function (dx) {
        box(1.3, 1.6, 1.6, at(dx, HH + 6.6, -24.6), '--rvd-stone', false);
        lancet(at(dx, HH + 6.1, -23.78), 0.26, 0.9, 0.9);
        kit.piece(new T.ConeGeometry(1.15, 1.5, 4), at(dx, HH + 8.1, -24.6, Math.PI / 4), '--rvd-slate', false);
      });
      // The tall slim tower, on the right: eight-sided, banded, lit lancets
      // up it, a balcony, an open lantern with a silver light in it, a spire.
      var TWX = 9.6, TWZ = -27.5, TWH = 27;
      cyl(1.45, 1.7, TWH, at(TWX, TWH / 2, TWZ, Math.PI / 8), '--rvd-stone', false, 8);
      [9, 15, 21, 26.6].forEach(function (y) { cyl(1.72, 1.72, 0.22, at(TWX, y, TWZ, Math.PI / 8), '--rvd-ink-2', false, 8); });
      [10, 16, 22].forEach(function (y, yi) {
        [-1, 0, 1].forEach(function (f) {
          var fa = f * Math.PI / 4;
          lancet(at(TWX + Math.sin(fa) * 1.56, y, TWZ + Math.cos(fa) * 1.56, fa), 0.22, 1.5, (yi + f) % 2 ? 0.9 : 0.5);
        });
      });
      cyl(2.2, 1.6, 0.4, at(TWX, 21.0, TWZ, Math.PI / 8), '--rvd-stone', false, 8);
      for (var tb = 0; tb < 16; tb++) cyl(0.04, 0.05, 0.8, at(TWX + Math.sin(tb * Math.PI / 8) * 2.1, 21.6, TWZ + Math.cos(tb * Math.PI / 8) * 2.1), '--rvd-stone', false, 5);
      kit.piece(new T.TorusGeometry(2.1, 0.05, 5, 16), at(TWX, 22.02, TWZ, 0, E), '--rvd-stone', false);
      for (tb = 0; tb < 8; tb++) cyl(0.09, 0.1, 2.6, at(TWX + Math.sin(tb * Math.PI / 4 + Math.PI / 8) * 1.35, TWH + 1.3, TWZ + Math.cos(tb * Math.PI / 4 + Math.PI / 8) * 1.35), '--rvd-stone', false, 6);
      cyl(1.7, 1.7, 0.24, at(TWX, TWH + 2.7, TWZ, Math.PI / 8), '--rvd-stone', false, 8);
      kit.piece(new T.ConeGeometry(1.9, 8, 8), at(TWX, TWH + 6.8, TWZ, Math.PI / 8), '--rvd-slate', false);
      glow('--rvd-star', starGeo(0.5, 8), at(TWX, TWH + 11.4, TWZ));
      glow('--rvd-star', starGeo(0.5, 8), at(TWX, TWH + 11.4, TWZ, E));
      glow('--rvd-fall', new T.SphereGeometry(0.5, 12, 8), at(TWX, TWH + 1.3, TWZ), 0.9);
      glow('--rvd-fall', new T.SphereGeometry(1.5, 14, 10), at(TWX, TWH + 1.3, TWZ), 0.12);
      // A domed turret on the left, lit.
      var TUX = -9.4, TUZ = -26.6;
      cyl(1.9, 2.05, 14.5, at(TUX, 7.25, TUZ), '--rvd-stone', false, 12);
      [5, 10].forEach(function (y) { [-0.7, 0, 0.7].forEach(function (fa) { lancet(at(TUX + Math.sin(fa) * 1.96, y, TUZ + Math.cos(fa) * 1.96, fa), 0.22, 1.5, 0.9); }); });
      cyl(2.2, 2.2, 0.26, at(TUX, 14.6, TUZ), '--rvd-ink-2', false, 12);
      var tprof = [];
      for (dp = 0; dp <= 10; dp++) { du = dp / 10; tprof.push(new T.Vector2(2.1 * Math.pow(Math.cos(du * E), 0.75) + 0.02, 14.7 + 3 * Math.pow(du, 0.9) * (1 + 0.2 * Math.sin(du * Math.PI)))); }
      kit.piece(new T.LatheGeometry(tprof, 16), at(TUX, 0, TUZ), '--rvd-slate', false);
      cyl(0.02, 0.08, 1.0, at(TUX, 18.3, TUZ), '--rvd-stone', false, 5);
      glow('--rvd-star', starGeo(0.3, 8), at(TUX, 19, TUZ));
      // Wings higher up the cliff on the right, each on its own rock, with
      // lit windows and a steep roof; stairs and a little bridge join them.
      function wing(x, base, z, w, h, d, seed) {
        crag(x, base - 9, z, Math.max(w, d) * 0.62, 9.4, '--rvd-slate', seed + 900, 7);
        box(w, h, d, at(x, base + h / 2, z), '--rvd-stone', false);
        box(w + 0.3, 0.16, d + 0.3, at(x, base + h + 0.08, z), '--rvd-ink-2', false);
        var n = Math.max(2, Math.floor(w / 1.3));
        for (var i = 0; i < n; i++) lancet(at(x - w / 2 + (i + 0.5) * w / n, base + 1.0, z + d / 2 + 0.01), 0.24, 1.5, hash(seed, 40, i) > 0.3 ? 0.9 : 0.4);
        var n2 = Math.max(2, Math.floor(d / 1.4));
        for (i = 0; i < n2; i++) lancet(at(x - w / 2 - 0.01, base + 1.0, z - d / 2 + (i + 0.5) * d / n2, -E), 0.24, 1.5, hash(seed, 41, i) > 0.4 ? 0.9 : 0.4);
        roof(x - w / 2 - 0.2, base + h + 0.16, z, d / 2 + 0.2, 2.6 + h * 0.2, w + 0.4);
        // A terrace in front of it, on little arches, with a rail.
        box(w + 1.2, 0.2, 1.4, at(x, base - 0.1, z + d / 2 + 0.7), '--rvd-stone', false);
        for (i = 0; i < 4; i++) band(0.34, 0.5, 0.08, 0.2, at(x - w / 2 + (i + 0.5) * w / 4, base - 0.95, z + d / 2 + 1.2), '--rvd-stone');
        box(w + 1.2, 0.07, 0.1, at(x, base + 0.85, z + d / 2 + 1.35), '--rvd-stone', false);
        for (i = 0; i < 12; i++) cyl(0.03, 0.04, 0.84, at(x - w / 2 - 0.5 + i * (w + 1) / 11, base + 0.42, z + d / 2 + 1.35), '--rvd-stone', false, 5);
      }
      wing(15.6, 7.5, -23, 6, 4.4, 5, 1);
      wing(20.5, 15, -30, 7, 5, 5, 2);
      wing(14.6, 23, -37, 6, 5, 5, 3);
      wing(26, 27, -38, 5, 6, 5, 4);
      function stair(a, b, w) {
        var n = Math.max(3, Math.round(Math.abs(b.y - a.y) / 0.36)), ry2 = Math.atan2(-(b.z - a.z), b.x - a.x);
        for (var i = 0; i < n; i++) {
          var u = (i + 0.5) / n;
          box(Math.hypot(b.x - a.x, b.z - a.z) / n + 0.06, 0.38, w, at(a.x + (b.x - a.x) * u, a.y + (b.y - a.y) * u, a.z + (b.z - a.z) * u, ry2), i % 2 ? '--rvd-stone' : '--rvd-ink-2', false);
        }
      }
      stair(V3(11.2, 0.1, -20.2), V3(13.4, 7.3, -19.6), 1.2);
      stair(V3(18.6, 7.4, -19.6), V3(21.5, 14.8, -26.4), 1.2);
      stair(V3(18, 15, -26.4), V3(15, 22.8, -33.4), 1.1);
      stair(V3(18, 23, -33.6), V3(24, 26.8, -34.6), 1.1);
      // The little bridge from the second wing across to the tower, on one arch.
      box(6.4, 0.3, 1.1, at(13.9, 15.2, -28.4, 0.14), '--rvd-stone', false);
      band(2.6, 3.4, 0.24, 1.0, at(13.9, 11.9, -28.9, 0.14), '--rvd-stone');
      [-1, 1].forEach(function (sd) { box(6.4, 0.07, 0.08, at(13.9, 16.0, -28.4 + sd * 0.5, 0.14), '--rvd-stone', false); for (var i = 0; i < 9; i++) cyl(0.03, 0.03, 0.7, at(11 + i * 0.72, 15.7, -28 - i * 0.1 + sd * 0.5), '--rvd-stone', false, 5); });
      // A shrine on a rock out in the pool, on the left: four pillars, a
      // pointed roof, and a silver light in it.
      crag(-16, WATER - 0.5, -9.5, 2.6, 10.3, '--rvd-slate', 950, 7);
      cyl(1.5, 1.6, 0.3, at(-16, 0.75, -9.5), '--rvd-stone', false, 8);
      for (var sh2 = 0; sh2 < 6; sh2++) cyl(0.07, 0.09, 2.2, at(-16 + Math.sin(sh2 * Math.PI / 3) * 1.15, 2.0, -9.5 + Math.cos(sh2 * Math.PI / 3) * 1.15), '--rvd-stone', false, 6);
      cyl(1.5, 1.5, 0.16, at(-16, 3.18, -9.5), '--rvd-stone', false, 8);
      kit.piece(new T.ConeGeometry(1.6, 2.4, 8), at(-16, 4.45, -9.5), '--rvd-slate', false);
      glow('--rvd-star', starGeo(0.26, 8), at(-16, 5.95, -9.5, E));
      glow('--rvd-fall', new T.SphereGeometry(0.2, 10, 8), at(-16, 1.9, -9.5), 0.95);
      glow('--rvd-fall', new T.SphereGeometry(0.8, 12, 8), at(-16, 1.9, -9.5), 0.12);
      tree(-17.2, -8.2, 0.8, 41, 0.6);
      stops.push({ name: 'at the terrace’s left balustrade, looking out over the pool at the falls, the shrine on its rock and the great fall far up the gorge', x: -TX + 1.5, z: -11.4, yaw: E + 0.2, pitch: 0.12, acts: [lookSeat] });

      // ── WHAT MOVES, WHEN ASKED OR AT MAX; AND WHAT SOUNDS ───────────────
      var lamps = kit.lights({ label: 'The lamps', strings: [kit.bulbs(lampHeads, 0.1, ['--rvd-fall'])], washes: [washA, washB, washC, washD, tableLight],
        sets: [{ say: 'Silver', inks: ['--rvd-fall'] }, { say: 'Gold', inks: ['--rvd-star'] }] });
      var starsCtl = kit.lights({ label: 'The stars’ lights', max: true, twinkle: 'Let the stars twinkle',
        strings: [kit.bulbs(starsSmall, 0.5, ['--rvd-fall', '--rvd-ink-2', '--rvd-fall', '--rvd-star']), kit.bulbs(starsBig, 0.95, ['--rvd-fall', '--rvd-star'])],
        sets: [{ say: 'White, and a few of gold', inks: ['--rvd-fall', '--rvd-ink-2', '--rvd-fall', '--rvd-star'] }] });
      var shimmerCtl = kit.lights({ label: 'The light on the falls', max: true, twinkle: 'Let the falls shimmer',
        strings: [kit.bulbs(shimmer, 0.13, ['--rvd-fall'])], sets: [{ say: 'White', inks: ['--rvd-fall'] }] });
      var mistCtl = kit.rise(mists, { max: true, say: 'Let the mist rise',
        said: function (on) { return on ? 'The mist rises off the foot of each fall, slowly, and thins away.' : 'The mist hangs where it is.'; } });
      // Small lights over the water and the terrace, which drift only when asked.
      var drifters = [], driftTouch = [];
      for (var df = 0; df < 18; df++) {
        var dab = df < 10 ? V3((hash(df, 50, 1) - 0.5) * 9, 0.4 + hash(df, 50, 2) * 2.2, 2 + hash(df, 50, 3) * 9) : V3((hash(df, 50, 1) - 0.5) * 16, 1.2 + hash(df, 50, 2) * 2.4, -2 - hash(df, 50, 3) * 16);
        var dm = kit.flat(new T.SphereGeometry(0.035 + hash(df, 50, 4) * 0.02, 8, 6), at(dab.x + 0.5, dab.y, dab.z), df % 3 ? '--rvd-star' : '--rvd-fall');
        drifters.push({ meshes: [dm], about: dab, r: 0.5 + hash(df, 50, 5) * 0.9, h: 0.25 + hash(df, 50, 6) * 0.3, period: 9 + hash(df, 50, 7) * 7 });
      }
      driftTouch.push(kit.touch(9, 3, 10, at(-6, 1.4, 6.5)), kit.touch(9, 3, 10, at(6, 1.4, 6.5)));
      var driftCtl = kit.drift(drifters, { say: 'Let the lights drift', at: driftTouch,
        said: function (on) { return on ? 'The small lights drift over the water and the terrace, each on its own slow round.' : 'The small lights hang still where they are.'; } });
      var fallsSound = kit.sound({ kind: 'falls', caption: 'the falls coming down into the gorge', pos: [-17, -3, -4], say: 'Listen to the falls', stop: 'Let the falls fall quiet',
        at: [kit.touch(3, 34, 9, at(-22.4, 8, -3.5)), kit.touch(3, 20, 6, at(-22.6, 3, 7.5))],
        said: function (on) { return on ? 'The falls come down into the gorge: a steady rush, swelling and easing, and the pool under it.' : 'The falls fall quiet.'; } });
      stops[0].acts = [fallsSound, starsCtl];
      midBridge.acts = [fallsSound, shimmerCtl, mistCtl, driftCtl, starsCtl];
      bridgeLeft.acts = [fallsSound, shimmerCtl, mistCtl, driftCtl];
      stops[3].acts = [lamps, frontSeatL, frontSeatR, driftCtl];
      stops.push({ name: 'back at the arch in the cliff, the way back into the yurt, its candlelight in the stone', x: 0, z: 16.4, yaw: Math.PI, pitch: 0.06 });

      // The unlit paint, one mesh to an ink and an opacity.
      Object.keys(paints).forEach(function (k) {
        var ink = k.split('|')[0], op = +k.split('|')[1], mesh = kit.flat(mergedPos(paints[k]), ID, ink);
        mesh.material.side = T.DoubleSide;
        if (op < 1) { mesh.material.transparent = true; mesh.material.opacity = op; mesh.material.depthWrite = false; }
      });

      // Her page's own scripts, run against the desk lifted here: the writing
      // first, then the desk, as her page loads them.
      kit.wire(frame, 'tengwar.js');
      kit.wire(frame, 'rivendell.js');

      return {
        start: { x: 0, z: 15.6, yaw: 0 },
        // Three areas: the ledge, the bridge between its kerbs, the terrace
        // inside its balustrade; the eye never goes over an edge.
        bounds: { x: [-9.6, 9.6], z: [-19.4, 17.4],
                  areas: [{ x: [-3, 3], z: [12.1, 17.4] }, { x: [-0.85, 0.85], z: [0.9, 12.1] }, { x: [-9.6, 9.6], z: [-19.4, 0.9] }] },
        stops: stops,
        // Her standing call: every room of hers starts at MAX GLITTER, with
        // the dial to turn it down; love.js decides, and keeps nothing.
        glitter: 'max',
        // Offered in a VR headset, as the yurt it opens off is. What is lifted
        // off her page is not in the headset, which shows only the picture.
        vr: true
      };
    }
  };
})();
