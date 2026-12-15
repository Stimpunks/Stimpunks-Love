/* =============================================================================
   Space Time, walked into on Cel Street, through the round window of old light
   in the Faery Yurt. Helen Edgar's asks, 2026-12-15: "Add a new room called
   space time", and then "Yes, build 3D".

   IT IS HELEN EDGAR'S ROOM (§160), and this is OURS: a drawing of a deck out
   in a deep field for Cel Street, in the colours her room declares and nothing
   else, which changes nothing on her page and is hers to keep or send back.

   A COLOUR IS AN AGE, as on her page. You stand on a round deck hanging in
   space. Everything near is blue-white: the strip of light round the deck's
   rim, the first stones of the path, a handful of great spiral galaxies. Further
   out the galaxies are topaz, and the farthest, hundreds of them, are small and
   ember red, a few of them drawn out into thin arcs round a cluster straight
   ahead, as they are in a deep field. Three dark pillars of dust stand far off
   to the left with a red glow at each tip. A path of round stones crosses the
   deck from the way in to her page, one stone for each step outward, the Moon
   to the deep field, each with a small sign saying how old its light is.

   ROUND THE RIM STAND HER PAGE AND FOUR PARTS OF IT, lifted off it by
   kit.lift(): the music (her own picks as films, and the sound bars), the
   films of deep space, the pictures with how old their light is, and the facts
   and research. A film or a playlist reaches YouTube only when its own button
   is pressed, and says how long it runs first, because it is the page's own
   markup. A headset shows only the picture, so each part has a lettered sign
   over it, and the path's signs carry the ages.

   WHAT MOVES IS WHAT MOVES ON HER PAGE, AND WHAT YOU ASK FOR. Her page says
   that at MAX the bright stars twinkle slowly and nothing else moves by
   itself; so here, at MAX, the stars twinkle (the kit's lights), and they have
   their switch. The near galaxy by the telescope turns only once somebody
   presses Let the near galaxy turn, slowly. Nothing flashes, and nothing here
   makes a sound: the music and the films are the room's sound.

   Every colour is one the room declares (--spt-*), by name, and the round
   window back is in the yurt's own. It keeps nothing, sends nothing and
   asks for nothing. tools/make-cel-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 11, 374761393) ^ Math.imul(j + 37, 668265263) ^ Math.imul(k + 41, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['space-time.html'] = {
    name: 'Space Time',
    from: 'faery-yurt.html',
    // Helen's call, 2026-11-11: her rooms open in the real look, smooth and
    // lit, no inked edges, the same colours; Look under the stage flips it.
    look: 'real',
    // Deep space: little of the engine's even light, so the rim's strip, the
    // lamps under the signs and the sky are what you see by.
    dusk: 0.5,
    // The signs are lettered in the room's own faces.
    faces: ['"Josefin Sans"', '"Figtree"'],
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box, cyl = kit.cyl;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
      var ID = new T.Matrix4(), UP = new T.Vector3(0, 1, 0), DEG = Math.PI / 180, E = Math.PI / 2;
      var V3 = function (x, y, z) { return new T.Vector3(x, y, z); };
      var RD = 8, RB = 7.0, stops = [];
      function round(theta, r, y) { return at(r * Math.sin(theta), y || 0, -r * Math.cos(theta), -theta); }

      // ── Helpers ────────────────────────────────────────────────────────
      // Unlit paint (the galaxies, the arcs, the glows): gathered by ink and
      // by how see-through, one mesh to each.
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
      // Where a far thing hangs: out along a direction, turned to face the
      // deck, and rolled about its own middle.
      function facing(az, el, r, roll) {
        var p = V3(Math.sin(az) * Math.cos(el) * r, Math.sin(el) * r, -Math.cos(az) * Math.cos(el) * r);
        var m = new T.Matrix4().lookAt(p, V3(0, 0, 0), UP);
        m.setPosition(p);
        return roll ? M(m, new T.Matrix4().makeRotationZ(roll)) : m;
      }
      function oval(r, squash, seg) { var g = new T.CircleGeometry(r, seg || 10); g.scale(1, squash, 1); return g; }
      function rod(a, b, r, ink, seg) {
        var d = new T.Vector3().subVectors(b, a), g = new T.CylinderGeometry(r, r, d.length(), seg || 6);
        g.applyQuaternion(new T.Quaternion().setFromUnitVectors(UP, d.clone().normalize()));
        kit.piece(g, at((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2), ink, false);
      }
      // A lettered sign: a name, and under it a smaller line.
      function sign(m, lines, w, ink) {
        var two = lines.length > 1, h = two ? w * 0.2 : w * 0.12, pw = 1024, ph = Math.round(pw * h / w);
        var map = kit.paper(pw, ph, function (c, cw, chh) {
          c.fillStyle = kit.ink('--spt-panel'); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink(ink || '--spt-ink');
          c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = Math.round(chh * (two ? 0.34 : 0.5));
          c.font = '600 ' + px + 'px "Josefin Sans"';
          if (two) { c.fillText(lines[0], cw / 2, chh * 0.34); c.fillStyle = kit.ink('--spt-ink-2'); c.font = Math.round(px * 0.62) + 'px "Figtree"'; c.fillText(lines[1], cw / 2, chh * 0.74); }
          else c.fillText(lines[0], cw / 2, chh / 2 + px * 0.08);
        });
        box(w + 0.06, h + 0.06, 0.03, M(m, at(0, 0, -0.018)), '--spt-line', false);
        kit.sheet(map, w, h, m);
      }

      // ── THE LIGHT ───────────────────────────────────────────────────────
      kit.scene.background = kit.col('--spt-deep');
      kit.scene.add(new T.HemisphereLight(kit.col('--spt-near'), kit.col('--spt-deep'), 0.9));
      var sun = new T.DirectionalLight(kit.col('--spt-ink'), 0.5);
      sun.position.set(5, 12, 7); kit.scene.add(sun);
      var nearLight = new T.PointLight(kit.col('--spt-near'), 16, 14, 1.5); nearLight.position.set(0, 3.2, 4.2); kit.scene.add(nearLight);
      var midLight = new T.PointLight(kit.col('--spt-mid'), 12, 13, 1.5); midLight.position.set(0, 3.4, 0); kit.scene.add(midLight);
      var farLight = new T.PointLight(kit.col('--spt-far'), 12, 13, 1.5); farLight.position.set(0, 3.2, -4.4); kit.scene.add(farLight);
      var backLight = new T.PointLight(kit.col('--candle'), 6, 7, 1.5); backLight.position.set(0, 1.6, RB - 0.8); kit.scene.add(backLight);

      // ── THE DEEP FIELD, all the way round, above and below ──────────────
      // The farthest: hundreds of small ember-red galaxies.
      var s, az, el;
      for (s = 0; s < 560; s++) {
        az = hash(s, 1, 1) * Math.PI * 2; el = Math.asin(hash(s, 1, 2) * 1.9 - 0.95);
        glow('--spt-far', oval(1.5 + hash(s, 1, 3) * 2.6, 0.3 + hash(s, 1, 4) * 0.5, 8), facing(az, el, 190 + hash(s, 1, 5) * 40, hash(s, 1, 6) * 3.1), 0.5 + (s % 3) * 0.2);
      }
      // Between: topaz ones.
      for (s = 0; s < 140; s++) {
        az = hash(s, 2, 1) * Math.PI * 2; el = Math.asin(hash(s, 2, 2) * 1.9 - 0.95);
        glow('--spt-mid', oval(1.5 + hash(s, 2, 3) * 2.2, 0.3 + hash(s, 2, 4) * 0.45, 10), facing(az, el, 120 + hash(s, 2, 5) * 30, hash(s, 2, 6) * 3.1), 0.85);
      }
      // Near: a handful of great blue-white spirals, each a halo, a disc and a
      // pale middle.
      [[-64, 26, 72, 9], [38, 40, 66, 7], [112, 14, 70, 8], [168, -18, 64, 6.5], [-128, 34, 74, 8.5], [-150, -30, 62, 6], [70, -34, 68, 7.5], [-22, -42, 66, 6.5], [8, 62, 76, 8]].forEach(function (g, n) {
        var m = facing(g[0] * DEG, g[1] * DEG, g[2], hash(n, 3, 1) * 3.1), sq = 0.3 + hash(n, 3, 2) * 0.35;
        glow('--spt-near', oval(g[3], sq, 28), m, 0.3);
        glow('--spt-near', oval(g[3] * 0.62, sq, 24), M(m, at(0, 0, 0.05)), 0.6);
        glow('--spt-ink', oval(g[3] * 0.2, Math.min(1, sq * 1.6), 16), M(m, at(0, 0, 0.1)), 0.95);
      });
      // Straight ahead and a little up: a cluster of pale galaxies, and the red
      // ones far behind it drawn out into arcs round it.
      var CL = [0, 20 * DEG, 150];
      for (s = 0; s < 16; s++) {
        glow('--spt-ink', oval(1.1 + hash(s, 4, 1) * 1.6, 0.5 + hash(s, 4, 2) * 0.4, 12), facing(CL[0] + (hash(s, 4, 3) - 0.5) * 0.16, CL[1] + (hash(s, 4, 4) - 0.5) * 0.12, CL[2], hash(s, 4, 5) * 3), 0.85);
      }
      var cm = facing(CL[0], CL[1], CL[2] + 2, 0);
      for (s = 0; s < 12; s++) {
        var ar = 13 + hash(s, 5, 1) * 20, span = 0.28 + hash(s, 5, 2) * 0.42;
        glow('--spt-far', new T.TorusGeometry(ar, 0.22, 4, 18, span), M(cm, new T.Matrix4().makeRotationZ(hash(s, 5, 3) * Math.PI * 2)), 0.95);
      }
      // The pillars: three columns of dust far off to the left, dark against
      // the field, a red glow at each tip and a topaz edge up one side.
      [[-58, 0, 0, 30], [-64, 0, 6, 23], [-52, 0, 9, 17]].forEach(function (p, n) {
        var pm = facing(-74 * DEG + n * 0.07, (-4 + n * 2) * DEG, 96 - n * 6, 0);
        var body = new T.Shape(), w = 3.6 - n * 0.5, h = p[3];
        body.moveTo(-w, -h * 0.9); body.lineTo(-w * 0.8, h * 0.2); body.lineTo(-w * 0.45, h * 0.62); body.lineTo(-w * 0.5, h * 0.86); body.lineTo(-w * 0.1, h);
        body.lineTo(w * 0.3, h * 0.9); body.lineTo(w * 0.2, h * 0.6); body.lineTo(w * 0.7, h * 0.3); body.lineTo(w, -h * 0.9); body.lineTo(-w, -h * 0.9);
        glow('--spt-line', new T.ShapeGeometry(body), pm, 1);
        var edge = new T.Shape();
        edge.moveTo(-w, -h * 0.9); edge.lineTo(-w * 0.8, h * 0.2); edge.lineTo(-w * 0.45, h * 0.62); edge.lineTo(-w * 0.5, h * 0.86); edge.lineTo(-w * 0.1, h);
        edge.lineTo(-w * 0.34, h * 0.86); edge.lineTo(-w * 0.3, h * 0.62); edge.lineTo(-w * 0.66, h * 0.2); edge.lineTo(-w * 0.84, -h * 0.9); edge.lineTo(-w, -h * 0.9);
        glow('--spt-mid', new T.ShapeGeometry(edge), M(pm, at(0, 0, 0.3)), 0.75);
        glow('--spt-far', new T.CircleGeometry(1.1, 14), M(pm, at(-w * 0.1, h + 0.6, 0.4)), 0.9);
        glow('--spt-far', new T.CircleGeometry(3.2, 18), M(pm, at(-w * 0.1, h + 0.6, 0.35)), 0.18);
      });
      // The stars: points all round, which twinkle at MAX, and a few bright
      // ones with spikes of light.
      var starPts = [], bigPts = [];
      for (s = 0; s < 150; s++) {
        az = hash(s, 6, 1) * Math.PI * 2; el = Math.asin(hash(s, 6, 2) * 1.9 - 0.95);
        var sp = [Math.sin(az) * Math.cos(el) * 170, Math.sin(el) * 170, -Math.cos(az) * Math.cos(el) * 170];
        (s % 9 ? starPts : bigPts).push(sp);
        if (s % 9 === 0) {
          var sm = facing(az, el, 171, hash(s, 6, 3));
          glow('--spt-ink', new T.PlaneGeometry(9, 0.16), sm, 0.8);
          glow('--spt-ink', new T.PlaneGeometry(0.16, 9), sm, 0.8);
          glow('--spt-near', new T.PlaneGeometry(5, 0.12), M(sm, new T.Matrix4().makeRotationZ(Math.PI / 4)), 0.6);
          glow('--spt-near', new T.PlaneGeometry(0.12, 5), M(sm, new T.Matrix4().makeRotationZ(Math.PI / 4)), 0.6);
        }
      }

      // ── THE NEAR GALAXY, by the telescope: it turns when asked ──────────
      var GAL = at(30, 20, -46, 0.5, 0.95), arms = [], dust = [];
      for (s = 0; s < 170; s++) {
        var t = (s % 85) / 85, arm = s < 85 ? 0 : Math.PI, ga = t * 4.6 + arm, gr = 1.6 + t * 15;
        var blob = new T.SphereGeometry(0.34 + (1 - t) * 0.7 + hash(s, 7, 1) * 0.3, 6, 4);
        (s % 6 === 5 ? dust : arms).push([blob, at(Math.cos(ga) * gr + (hash(s, 7, 2) - 0.5) * 1.6, (hash(s, 7, 3) - 0.5) * 0.7, Math.sin(ga) * gr + (hash(s, 7, 4) - 0.5) * 1.6)]);
      }
      var coreG = new T.SphereGeometry(2.4, 18, 12); coreG.scale(1, 0.55, 1);
      var galArms = kit.flat(mergedPos(arms), GAL, '--spt-near');
      var galDust = kit.flat(mergedPos(dust), GAL, '--spt-mid');
      var galCore = kit.flat(coreG, GAL, '--spt-ink');
      var haloG = new T.CircleGeometry(19, 40); haloG.rotateX(-E);
      var galHalo = kit.flat(haloG, GAL, '--spt-near');
      galHalo.material.transparent = true; galHalo.material.opacity = 0.14; galHalo.material.side = T.DoubleSide; galHalo.material.depthWrite = false;

      // ── THE DECK ────────────────────────────────────────────────────────
      cyl(RD, RD - 0.7, 0.5, at(0, -0.25, 0), '--spt-panel', false, 56);
      cyl(RD - 0.7, 1.2, 2.6, at(0, -1.8, 0), '--spt-deep', false, 40);
      kit.flat(new T.TorusGeometry(RD - 0.06, 0.045, 6, 80), at(0, 0.02, 0, 0, E), '--spt-near');
      // Rings let into the floor, one for each stretch outward.
      [[2.0, '--spt-near'], [4.2, '--spt-mid'], [6.3, '--spt-far']].forEach(function (r) {
        kit.flat(new T.RingGeometry(r[0] - 0.03, r[0] + 0.03, 72), at(0, 0.012, 0, 0, -E), r[1]);
      });
      // The rail round it: slim posts and one hand rail, the room's own line.
      for (s = 0; s < 48; s++) {
        var ra = s / 48 * Math.PI * 2;
        cyl(0.022, 0.028, 1.0, at(Math.sin(ra) * (RD - 0.18), 0.5, -Math.cos(ra) * (RD - 0.18)), '--spt-line', false, 6);
      }
      kit.piece(new T.TorusGeometry(RD - 0.18, 0.035, 6, 80), at(0, 1.02, 0, 0, E), '--spt-line', false);

      // THE PATH OF OLD LIGHT, from the way in to her page: a round stone for
      // each step outward, in the colour of its distance, and a small sign
      // beside it saying how old the light is.
      [['The Moon', 'its light is a second old', '--spt-near'],
       ['The Sun', 'eight minutes and twenty seconds', '--spt-near'],
       ['Proxima Centauri', '4.24 years', '--spt-near'],
       ['The Orion Nebula', 'about 1,500 years', '--spt-near'],
       ['The Andromeda Galaxy', '2.5 million years', '--spt-mid'],
       ['The Sombrero Galaxy', '30 million years', '--spt-mid'],
       ['The deep field', 'up to 13.1 billion years', '--spt-far']].forEach(function (st, n) {
        var z = 4.3 - n * 1.25, sx = n % 2 ? -1.15 : 1.15;
        kit.flat(new T.CircleGeometry(0.3, 28), at(0, 0.014, z, 0, -E), st[2]);
        kit.flat(new T.RingGeometry(0.36, 0.39, 28), at(0, 0.013, z, 0, -E), st[2]);
        cyl(0.02, 0.03, 0.62, at(sx, 0.31, z), '--spt-line', false, 6);
        sign(at(sx, 0.74, z, n % 2 ? 0.5 : -0.5, -0.32), [st[0], st[1]], 0.86, st[2]);
      });

      // ── HER ROOM'S OWN PAGE, AND FOUR PARTS OF IT, ROUND THE RIM ─────────
      var PGW = 2.9, PGH = PGW * 800 / 1180;
      box(3.2, 0.5, 0.34, round(0, RB + 0.1, 0.25), '--spt-panel', false);
      var frame = kit.screen(1180, 800, PGW, round(0, RB, 0.56 + PGH / 2), 'Space Time’s own page, standing at the far side of the deck');
      sign(round(0, RB - 0.02, 0.56 + PGH + 0.36), ['Space Time', 'Helen Edgar’s room: her own page stands here'], 2.5);
      stops.push({ name: 'at the far side of the deck, at Space Time’s own page', x: 0, z: -(RB - 3.0), yaw: 0, pitch: 0, page: kit.page, frame: frame });

      function board(theta, sel, lines, name, h) {
        box(3.3, 0.45, 0.34, round(theta, RB + 0.1, 0.225), '--spt-panel', false);
        var lf = kit.lift(frame, sel, { w: 900, ww: 3.0, h: h || 660, m: round(theta, RB, 0.47) });
        sign(round(theta, RB - 0.02, 0.47 + 3.0 * (h || 660) / 900 + 0.34), lines, 2.6);
        var st = { name: name, x: (RB - 2.5) * Math.sin(theta), z: -(RB - 2.5) * Math.cos(theta), yaw: -theta, pitch: 0, frame: lf.el };
        stops.push(st);
        return st;
      }
      var musicStop = board(-54 * DEG, '.spt-card.spt-music', ['Music that moves round you', 'Helen’s own picks to watch, and sound bars'], 'at the music that moves round you: Helen’s own picks as films, and playlists as sound bars');
      var filmStop = board(54 * DEG, '.spt-card.spt-films', ['Deep space to drift in', 'long, slow films and short flights'], 'at the films of deep space, the long slow ones and the short flights');
      board(-118 * DEG, '.spt-card.spt-light', ['Looking out is looking back', 'real pictures, and how old their light is'], 'at the pictures from the telescopes, each with how old its light is');
      board(118 * DEG, '.spt-card.spt-research', ['Facts and research', 'space-time, ADHD and time, and moving sound'], 'at the facts and research, each line with where it was read');

      // ── THE TELESCOPE, and somewhere to lie back ────────────────────────
      var TX = 3.1, TZ = 2.3;
      [0, 1, 2].forEach(function (k) { var la = k * Math.PI * 2 / 3 + 0.4; rod(V3(TX, 1.05, TZ), V3(TX + Math.sin(la) * 0.5, 0, TZ + Math.cos(la) * 0.5), 0.022, '--spt-line', 6); });
      cyl(0.05, 0.05, 0.1, at(TX, 1.08, TZ), '--spt-line', false, 8);
      var tubeDir = V3(30 - TX, 20 - 1.2, -46 - TZ).normalize();
      var tA = V3(TX, 1.2, TZ).addScaledVector(tubeDir, -0.55), tB = V3(TX, 1.2, TZ).addScaledVector(tubeDir, 0.85);
      rod(tA, tB, 0.085, '--spt-mid', 14);
      rod(tB, tB.clone().addScaledVector(tubeDir, 0.16), 0.1, '--spt-line', 14);
      rod(tA.clone().addScaledVector(tubeDir, -0.14), tA, 0.04, '--spt-line', 10);
      var scopeTouch = kit.touch(0.9, 1.5, 0.9, at(TX, 0.8, TZ));
      var galTurn = kit.turn([galArms, galDust, galCore, galHalo], GAL, { say: 'Let the near galaxy turn', period: 90, at: [scopeTouch],
        said: function (on) { return on ? 'The near galaxy turns, very slowly, its arms trailing.' : 'The near galaxy holds still.'; } });
      var velvet = kit.cloth('velvet', '--spt-panel', '--spt-line', 4), knit = kit.cloth('knit', '--spt-line', '--spt-far', 5), pile = kit.cloth('pile', '--spt-deep', '--spt-near', 5);
      var seats = [];
      [[-3.0, 2.3, velvet], [-1.9, 3.6, knit], [1.9, 3.9, pile]].forEach(function (c) {
        var bg = new T.SphereGeometry(0.6, 20, 12); bg.scale(1, 0.5, 1);
        var bm = kit.fabric(bg, at(c[0], 0.3, c[1]), c[2]);
        seats.push(kit.sit({ x: c[0], z: c[1], yaw: 0, say: 'Sink into a beanbag', up: 'Get up from the beanbag', squash: bm,
          at: [kit.touch(1.1, 0.7, 1.1, at(c[0], 0.4, c[1]))], sat: 'You sink into a beanbag on the deck, the deep field all round you.' }));
      });
      stops.push({ name: 'at the telescope, pointed at the near galaxy, with beanbags to lie back in', x: 2.2, z: 3.2, yaw: -0.55, pitch: 0.3, acts: [galTurn].concat(seats) });

      // ── WHAT MOVES, WHEN ASKED OR AT MAX ────────────────────────────────
      var starsCtl = kit.lights({ label: 'The stars', max: true, twinkle: 'Let the stars twinkle',
        strings: [kit.bulbs(starPts, 0.7, ['--spt-ink', '--spt-near', '--spt-ink', '--spt-mid']), kit.bulbs(bigPts, 1.3, ['--spt-ink', '--spt-near'])],
        sets: [{ say: 'White and blue, and a few of topaz', inks: ['--spt-ink', '--spt-near', '--spt-ink', '--spt-mid'] }] });
      musicStop.acts = [starsCtl];
      filmStop.acts = [starsCtl];

      // ── THE WAY BACK: the round window into the yurt, its candlelight in it ──
      var bk = round(Math.PI, RB, 1.3);
      kit.flat(new T.CircleGeometry(0.74, 36), bk, '--hearth');
      var glowIn = kit.flat(new T.CircleGeometry(0.42, 28), M(bk, at(0, -0.12, 0.01)), '--candle');
      glowIn.material.transparent = true; glowIn.material.opacity = 0.4;
      kit.piece(new T.TorusGeometry(0.8, 0.07, 10, 40), M(bk, at(0, 0, 0.03)), '--timber', false);
      kit.piece(new T.TorusGeometry(0.72, 0.02, 6, 40), M(bk, at(0, 0, 0.08)), '--spt-mid', false);
      box(1.3, 0.08, 0.5, round(Math.PI, RB - 0.2, 0.04), '--timber', false);
      sign(round(Math.PI, RB - 0.05, 2.42), ['The Faery Yurt', 'the way back, through the round window'], 1.7);
      stops.unshift({ name: 'on the deck, just inside the round window, the path of old light running ahead to her page', x: 0, z: 5.45, yaw: 0, pitch: 0.06, acts: [starsCtl] });
      stops.push({ name: 'back at the round window, the way back into the yurt, its candlelight in the glass', x: 0, z: 4.6, yaw: Math.PI, pitch: 0.04 });

      // The unlit paint, one mesh to an ink and an opacity.
      Object.keys(paints).forEach(function (k) {
        var ink = k.split('|')[0], op = +k.split('|')[1], mesh = kit.flat(mergedPos(paints[k]), ID, ink);
        mesh.material.side = T.DoubleSide;
        if (op < 1) { mesh.material.transparent = true; mesh.material.opacity = op; mesh.material.depthWrite = false; }
      });

      return {
        start: { x: 0, z: 5.45, yaw: 0 },
        // The deck is round: three areas inside its rail, clear of the boards.
        bounds: { x: [-5.6, 5.6], z: [-5.6, 5.6],
                  areas: [{ x: [-5.6, 5.6], z: [-3, 3] }, { x: [-3, 3], z: [-5.6, 5.6] }, { x: [-4.4, 4.4], z: [-4.4, 4.4] }] },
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
