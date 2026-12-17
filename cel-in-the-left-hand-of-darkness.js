/* =============================================================================
   The Left Hand of Darkness, walked into on Cel Street, through the window of
   ice in the Faery Yurt. Helen Edgar's asks, 2026-12-16: "Create a new room
   ABOUT URSULA LE GUIN AND LEFT HAND DARKNESS", "CONNECT FROM RYANS ROOM TO MY
   FAERY YURT", and then "build it in 3D on Cel Street and Paper Street".

   IT IS HELEN EDGAR'S ROOM (§162), and this is OURS: a drawing of a crossing
   over ice for Cel Street, in the colours her room declares and nothing else,
   which changes nothing on her page and is hers to keep or send back.

   THE WORLD IS THE TWO HANDS. You come out of her yurt into the night, onto a
   sheet of ice, and walk towards the day: overhead the sky is night behind
   you and daylight ahead, and the line between them crosses the ice at a
   small dark tent with a sledge beside it. Sun dogs ring the dark spot in the
   day, the northern lights hang still over the night, and a pale moon hangs in the dark half
   and a dark disc in the light half, each half holding a spot of the other,
   as her page does. Two sets of tracks run side by side the whole way, and
   nobody is drawn: whoever made them is yours to imagine. At the far end, in
   full daylight, stands a cabin on wheels with panels on its roof, and its
   door is the way on to Ryan Boren's Solarpunk Hermitage, whose favourite
   book this is. The cabin drawn here is ours, in this room's colours; his own
   room is behind the door.

   NO LINE OF THE NOVEL IS ANYWHERE IN THIS ROOM, the line its title comes
   from included, and nobody from it is drawn: it is Ursula K. Le Guin's and
   in copyright. The signs say only what her page's headings say.

   BESIDE THE TRACKS STAND SEVEN PARTS OF HER PAGE, lifted off it by
   kit.lift(), in the order you meet them walking from the dark to the light:
   Le Guin in her own voice, why the book belongs on this street, why
   everybody in it is called he, the crossing, the real ice, the book, and
   who Le Guin was. A film reaches YouTube only when its own button is
   pressed, and says how long it runs first, because it is the page's own
   markup. Her page stands at the light end, beside the cabin.

   NOTHING MOVES, at any setting, and nothing here makes a sound: the films
   are the room's sound. Her page's stars come and go at MAX; here they are
   still, because a sky that changes unasked can make somebody in a headset
   feel ill.

   Every colour is one the room declares (--lhd-*), by name, and the way back
   is in the yurt's own. It keeps nothing, sends nothing and asks for nothing.
   tools/make-cel-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 11, 374761393) ^ Math.imul(j + 37, 668265263) ^ Math.imul(k + 41, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['the-left-hand-of-darkness.html'] = {
    name: 'The Left Hand of Darkness',
    from: 'faery-yurt.html',
    // Helen's call, 2026-11-11: her rooms open in the real look, smooth and
    // lit, no inked edges, the same colours; Look under the stage flips it.
    look: 'real',
    // Half of it is night: some of the engine's even light, and the day
    // ahead for the rest.
    dusk: 0.75,
    // The signs are lettered in the room's own faces.
    faces: ['"Forum"', '"Golos Text"'],
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box, cyl = kit.cyl;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
      var ID = new T.Matrix4(), UP = new T.Vector3(0, 1, 0), DEG = Math.PI / 180, E = Math.PI / 2;
      var V3 = function (x, y, z) { return new T.Vector3(x, y, z); };
      var stops = [];
      // You walk from the dark (the yurt, behind you at the start) to the
      // light (the cabin, ahead). The line between them crosses at MID.
      var Z0 = 11.6, MID = -1.6, ZL = -15.6;

      // ── Helpers ────────────────────────────────────────────────────────
      // Unlit paint (the sky, the moon, the stars, the tracks): gathered by
      // ink and by how see-through, one mesh to each.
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
      // Where a far thing hangs: out along a direction (0 is straight ahead,
      // towards the light), turned to face the walk.
      function facing(az, el, r) {
        var p = V3(Math.sin(az) * Math.cos(el) * r, Math.sin(el) * r, MID - Math.cos(az) * Math.cos(el) * r);
        var m = new T.Matrix4().lookAt(p, V3(0, 0, MID), UP);
        m.setPosition(p);
        return m;
      }
      // A lettered sign: a name, and under it a smaller line, on the night's
      // own ground so it reads the same in both halves.
      function sign(m, lines, w, ink) {
        var two = lines.length > 1, h = two ? w * 0.22 : w * 0.13, pw = 1024, ph = Math.round(pw * h / w);
        var map = kit.paper(pw, ph, function (c, cw, chh) {
          c.fillStyle = kit.ink('--lhd-night'); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink(ink || '--lhd-snow');
          c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = Math.round(chh * (two ? 0.36 : 0.52));
          c.font = '400 ' + px + 'px "Forum"';
          while (px > 12 && c.measureText(lines[0]).width > cw * 0.94) { px -= 2; c.font = '400 ' + px + 'px "Forum"'; }
          if (two) {
            c.fillText(lines[0], cw / 2, chh * 0.34);
            c.fillStyle = kit.ink('--lhd-frost');
            var p2 = Math.round(chh * 0.2);
            c.font = p2 + 'px "Golos Text"';
            while (p2 > 10 && c.measureText(lines[1]).width > cw * 0.94) { p2 -= 2; c.font = p2 + 'px "Golos Text"'; }
            c.fillText(lines[1], cw / 2, chh * 0.75);
          } else c.fillText(lines[0], cw / 2, chh / 2 + px * 0.06);
        });
        box(w + 0.06, h + 0.06, 0.03, M(m, at(0, 0, -0.018)), '--lhd-frost', false);
        kit.sheet(map, w, h, m);
      }

      // ── THE LIGHT: night behind you, the day ahead ──────────────────────
      kit.scene.background = kit.col('--lhd-night');
      kit.scene.add(new T.HemisphereLight(kit.col('--lhd-snow'), kit.col('--lhd-shade'), 1.5));
      var day = new T.DirectionalLight(kit.col('--lhd-snow'), 1.3);
      day.position.set(-6, 16, ZL - 30); kit.scene.add(day);
      var moonLight = new T.DirectionalLight(kit.col('--lhd-frost'), 0.5);
      moonLight.position.set(8, 14, Z0 + 20); kit.scene.add(moonLight);

      // ── THE SKY, IN TWO HALVES ──────────────────────────────────────────
      // The day is half a great bowl over everything ahead of the line; the
      // night is what is left. Each half holds one spot of the other.
      var bowl = new T.SphereGeometry(176, 40, 20, Math.PI, Math.PI);
      var dayHalf = kit.flat(bowl, at(0, 0, MID), '--lhd-sky'); dayHalf.material.side = T.DoubleSide;
      var s, az, el;
      for (s = 0; s < 210; s++) {
        az = (90 + hash(s, 1, 1) * 180) * DEG; el = Math.asin(0.04 + hash(s, 1, 2) * 0.95);
        glow('--lhd-frost', new T.CircleGeometry(0.26 + hash(s, 1, 3) * 0.5, 6), facing(az, el, 170), 0.5 + (s % 3) * 0.2);
      }
      glow('--lhd-snow', new T.CircleGeometry(9, 44), facing(205 * DEG, 30 * DEG, 168));
      glow('--lhd-night', new T.CircleGeometry(9, 44), facing(-25 * DEG, 30 * DEG, 168));
      // Sun dogs round the dark spot in the day: a ring of ice-light and a
      // bright point either side, as tiny crystals hanging in still air make.
      glow('--lhd-drift', new T.RingGeometry(19, 20.4, 72), facing(-25 * DEG, 30 * DEG, 167.4), 0.7);
      [-1, 1].forEach(function (sd) {
        var dm = facing(-25 * DEG, 30 * DEG, 167.2);
        glow('--lhd-drift', new T.CircleGeometry(2.1, 18), M(dm, at(sd * 19.7, 0, 0)), 0.95);
      });
      // The northern lights over the night half: soft curtains hung high, in
      // the night's own pale inks, still, as everything in this room is.
      for (s = 0; s < 7; s++) {
        var aa = (150 + s * 11 + hash(s, 6, 1) * 6) * DEG, ae = (24 + hash(s, 6, 2) * 12) * DEG;
        var cur = new T.PlaneGeometry(16 + hash(s, 6, 3) * 10, 30 + hash(s, 6, 4) * 16, 8, 1);
        var cp = cur.attributes.position;
        for (var ci = 0; ci < cp.count; ci++) cp.setZ(ci, Math.sin(cp.getX(ci) * 0.35 + s) * 3);
        glow(s % 2 ? '--lhd-sky' : '--lhd-frost', cur, facing(aa, ae, 160), 0.13 + (s % 3) * 0.03);
      }
      // Far hills, each in its own half's ink.
      for (s = 0; s < 9; s++) {
        var ha = (-78 + s * 19.5 + hash(s, 2, 1) * 6) * DEG, hr = 96 + hash(s, 2, 2) * 30, hh = 7 + hash(s, 2, 3) * 8;
        cyl(0.2, 22 + hash(s, 2, 4) * 14, hh, at(Math.sin(ha) * hr, hh / 2 - 0.6, MID - Math.cos(ha) * hr), '--lhd-shade', false, 7);
      }
      for (s = 0; s < 9; s++) {
        var na = (102 + s * 19.5 + hash(s, 3, 1) * 6) * DEG, nr = 96 + hash(s, 3, 2) * 30, nh = 7 + hash(s, 3, 3) * 8;
        cyl(0.2, 22 + hash(s, 3, 4) * 14, nh, at(Math.sin(na) * nr, nh / 2 - 0.6, MID - Math.cos(na) * nr), '--lhd-night-2', false, 7);
      }

      // ── THE ICE ─────────────────────────────────────────────────────────
      cyl(150, 150, 0.3, at(0, -0.15, MID), '--lhd-drift', false, 56);
      // Low ridges the wind has carved, off to both sides of the way, and
      // long cracks lying across the sheet.
      for (s = 0; s < 46; s++) {
        var rx = (hash(s, 4, 1) < 0.5 ? -1 : 1) * (5.5 + hash(s, 4, 2) * 16), rz = Z0 - hash(s, 4, 3) * (Z0 - ZL + 6);
        var rg = new T.SphereGeometry(0.5 + hash(s, 4, 4) * 0.6, 10, 6); rg.scale(2.4 + hash(s, 4, 5) * 2, 0.32, 0.7);
        kit.piece(rg, at(rx, 0, rz, 0.4 + hash(s, 4, 6) * 0.5), '--lhd-drift', false);
      }
      for (s = 0; s < 14; s++) {
        var cx = (hash(s, 5, 1) - 0.5) * 30, cz = Z0 - 1 - hash(s, 5, 2) * (Z0 - ZL);
        if (Math.abs(cx) < 2.2) cx += cx < 0 ? -2.4 : 2.4;
        glow('--lhd-shade', new T.PlaneGeometry(1.6 + hash(s, 5, 3) * 2.4, 0.05), at(cx, 0.012, cz, hash(s, 5, 4) * 3.1, -E));
      }
      // The two sets of tracks, side by side from one end to the other.
      [-0.42, 0.42].forEach(function (tx) {
        [-0.09, 0.09].forEach(function (off) {
          for (var q = 0; q < 74; q++) {
            var tz = Z0 - 0.4 - q * 0.38;
            if (tz < ZL + 1.2) break;
            glow('--lhd-ink-2', new T.PlaneGeometry(0.05, 0.24), at(tx + off + Math.sin(tz * 0.35) * 0.12, 0.014, tz, 0, -E));
          }
        });
      });
      // The line between the halves, lying across the ice at the tent.
      glow('--lhd-shade', new T.PlaneGeometry(60, 0.06), at(0, 0.013, MID, 0, -E), 0.7);

      // ── THE TENT AND THE SLEDGE, where the dark meets the light ─────────
      var TX = 4.6, TZ = MID;
      kit.piece(new T.ConeGeometry(1.25, 1.7, 4), at(TX, 0.85, TZ, Math.PI / 4), '--lhd-night', false);
      kit.flat(new T.CircleGeometry(0.2, 3), M(at(TX - 0.62, 0.34, TZ + 0.62, -Math.PI / 4), at(0, 0, 0.02)), '--lhd-stove');
      var stove = new T.PointLight(kit.col('--lhd-stove'), 5, 5, 1.6); stove.position.set(TX - 1.1, 0.5, TZ + 1.1); kit.scene.add(stove);
      // The sledge: two runners turned up at the front, a bed, a lashed load.
      var sm = at(0.2, 0, MID - 1.9, 0.12);
      [-0.3, 0.3].forEach(function (rx2) {
        box(0.05, 0.05, 1.9, M(sm, at(rx2, 0.05, 0)), '--lhd-ink', false);
        box(0.05, 0.05, 0.34, M(sm, at(rx2, 0.14, -1.06, 0, 0.6)), '--lhd-ink', false);
        [-0.6, 0, 0.6].forEach(function (pz) { box(0.04, 0.2, 0.04, M(sm, at(rx2, 0.16, pz)), '--lhd-ink', false); });
      });
      box(0.66, 0.04, 1.7, M(sm, at(0, 0.27, 0)), '--lhd-ink-2', false);
      box(0.56, 0.3, 1.1, M(sm, at(0, 0.44, 0.1)), '--lhd-shade', false);
      [-0.3, 0.1, 0.5].forEach(function (pz) { box(0.6, 0.32, 0.03, M(sm, at(0, 0.44, pz)), '--lhd-ink', false); });
      sign(at(TX, 2.0, TZ, -0.5), ['The crossing', 'a tent and a sledge, where the dark meets the light'], 2.0);

      // ── HER ROOM'S OWN PAGE, AT THE LIGHT END ───────────────────────────
      var PGW = 2.9, PGH = PGW * 800 / 1180, PY = 0.55;
      var pm = at(-3.2, 0, ZL - 0.4, PY);
      box(3.2, 0.5, 0.34, M(pm, at(0, 0.25, -0.1)), '--lhd-shade', false);
      var frame = kit.screen(1180, 800, PGW, M(pm, at(0, 0.56 + PGH / 2, 0)), 'The Left Hand of Darkness’s own page, standing on the ice at the light end');
      sign(M(pm, at(0, 0.56 + PGH + 0.36, 0.02)), ['The Left Hand of Darkness', 'Helen Edgar’s room: its own page stands here'], 2.6);

      // ── SEVEN PARTS OF HER PAGE, BESIDE THE TRACKS ──────────────────────
      function board(z, side, sel, lines, name, h) {
        var yaw = -side * 1.13, bm = at(side * 4.3, 0, z, yaw), hh = h || 660;
        box(3.3, 0.45, 0.34, M(bm, at(0, 0.225, -0.1)), '--lhd-shade', false);
        var lf = kit.lift(frame, sel, { w: 900, ww: 3.0, h: hh, m: M(bm, at(0, 0.47, 0)) });
        sign(M(bm, at(0, 0.47 + 3.0 * hh / 900 + 0.36, 0.02)), lines, 2.6);
        var st = { name: name, x: side * 4.3 + Math.sin(yaw) * 2.7, z: z + Math.cos(yaw) * 2.7, yaw: yaw, pitch: 0, frame: lf.el };
        stops.push(st);
        return st;
      }
      board(8.2, -1, '.lhd-card.lhd-voice', ['In her own voice', 'Le Guin on film, each saying how long it runs'],
        'in the dark half, at Le Guin in her own voice: short pieces about the book, a speech and a film, each saying how long it runs before you press it');
      board(5.0, 1, '.lhd-card.lhd-reading', ['Why it belongs on this street', 'our own reading of it'],
        'in the dark half, at why the book belongs on this street: unwritten rules, a misunderstanding that runs both ways, and nobody crossing the ice alone');
      board(1.8, -1, '.lhd-card.lhd-he', ['Everybody was called he', 'and how Le Guin thought again'],
        'in the dark half, at why everybody in the book is called he, and how its author changed her mind in print');
      board(-2.4, -1, '.lhd-card.lhd-spot--dark', ['The crossing', 'eighty days over the ice'],
        'on the line between the dark and the light, at the crossing: two people, one sledge, eighty days over the ice');
      board(-5.6, 1, '.lhd-card.lhd-ice', ['The ice', 'real ice, in photographs'],
        'in the light half, at photographs of real ice, each credited under itself');
      board(-8.8, -1, '.lhd-card.lhd-book', ['The book', 'what it is, and where each thing was read'],
        'in the light half, at what the book is: a planet called Winter, its people with no fixed sex, and an envoy sent alone');
      board(-12.0, 1, '.lhd-card.lhd-author', ['Ursula K. Le Guin', 'who she was'],
        'in the light half, at who Ursula K. Le Guin was');
      board(-12.0, -1, '.lhd-card.lhd-world', ['Gethen and the worlds round it', 'the Ekumen, the ansible, the Foretellers'],
        'in the light half, at the worlds round Gethen: the Ekumen, the ship waiting in orbit, the ansible, mindspeech and Gethen’s two religions');

      // ── THE CABIN ON WHEELS: the way on to Ryan's ───────────────────────
      var CY = -0.45, cm = at(2.9, 0, ZL - 1.6, CY);
      [-0.8, 0.8].forEach(function (wx) { cyl(0.3, 0.3, 0.16, M(cm, at(wx, 0.3, 1.02, 0, E)), '--lhd-ink', false, 16); });
      box(2.7, 1.7, 2.0, M(cm, at(0, 1.25, 0)), '--lhd-ice', false);
      box(2.74, 0.06, 2.04, M(cm, at(0, 0.42, 0)), '--lhd-ink', false);
      box(2.9, 0.1, 2.3, M(cm, at(0, 2.2, 0, 0, 0.14)), '--lhd-ink-2', false);
      box(2.3, 0.04, 1.3, M(cm, at(0, 2.3, 0.3, 0, 0.14)), '--lhd-ink', false);
      box(0.8, 1.4, 0.06, M(cm, at(-0.6, 1.14, 1.02)), '--lhd-deep', false);
      cyl(0.03, 0.03, 0.04, M(cm, at(-0.32, 1.15, 1.07, 0, E)), '--lhd-stove', false, 8);
      kit.flat(new T.PlaneGeometry(0.7, 0.6), M(cm, at(0.66, 1.42, 1.012)), '--lhd-stove');
      box(1.2, 0.1, 0.6, M(cm, at(-0.6, 0.38, 1.36)), '--lhd-ink-2', false);
      box(1.2, 0.1, 0.5, M(cm, at(-0.6, 0.18, 1.8)), '--lhd-ink-2', false);
      // Three sunflowers by the door, the only flowers on the ice.
      [0, 1, 2].forEach(function (f) {
        var fm = M(cm, at(1.75 + f * 0.26, 0, 1.3 + (f % 2) * 0.2));
        cyl(0.018, 0.018, 1.0 + f * 0.12, M(fm, at(0, 0.5 + f * 0.06, 0)), '--lhd-ink', false, 5);
        kit.flat(new T.CircleGeometry(0.13, 14), M(fm, at(0, 1.05 + f * 0.12, 0.03)), '--lhd-stove');
        kit.flat(new T.CircleGeometry(0.05, 10), M(fm, at(0, 1.05 + f * 0.12, 0.04)), '--lhd-ink');
      });
      sign(M(cm, at(0, 2.75, 1.05)), ['Ryan’s Solarpunk Hermitage', 'the light end, and the way on'], 2.3, '--lhd-stove');

      // ── THE WAY BACK: the yurt's doorway, behind you in the dark ────────
      var YZ = Z0 + 1.6;
      cyl(1.9, 1.9, 1.5, at(0, 0.75, YZ + 1.6), '--canvas-2', false, 24);
      kit.piece(new T.ConeGeometry(2.05, 1.0, 24), at(0, 2.0, YZ + 1.6), '--canvas-2', false);
      kit.flat(new T.PlaneGeometry(0.8, 1.2), at(0, 0.6, YZ - 0.32, Math.PI), '--candle');
      box(0.1, 1.3, 0.1, at(-0.46, 0.65, YZ - 0.34), '--timber', false);
      box(0.1, 1.3, 0.1, at(0.46, 0.65, YZ - 0.34), '--timber', false);
      box(1.04, 0.1, 0.1, at(0, 1.32, YZ - 0.34), '--timber', false);
      var doorLight = new T.PointLight(kit.col('--candle'), 4, 5, 1.5); doorLight.position.set(0, 0.8, YZ - 0.9); kit.scene.add(doorLight);
      sign(at(0, 1.72, YZ - 0.36, Math.PI), ['The Faery Yurt', 'the dark end, and the way back'], 1.9);

      // ── WHERE TO STAND, in the order you would walk it ──────────────────
      stops.unshift({ name: 'outside the yurt in the dark, on the ice, with two sets of tracks leading away towards the day', x: 0, z: Z0 - 1.0, yaw: 0, pitch: 0.04 });
      stops.splice(4, 0, { name: 'at the tent and the sledge, where the dark meets the light: night behind you and day ahead', x: 0.4, z: MID + 1.6, yaw: -0.5, pitch: -0.05 });
      stops.push({ name: 'at the light end, at The Left Hand of Darkness’s own page', x: -3.2 + Math.sin(PY) * 3.0, z: ZL - 0.4 + Math.cos(PY) * 3.0, yaw: PY, pitch: 0, page: kit.page, frame: frame });
      stops.push({ name: 'at the door of a cabin on wheels in full daylight, sunflowers beside it: the way on to Ryan’s Solarpunk Hermitage', room: 'Ryan’s Solarpunk Hermitage', page: 'solarpunk-hermitage.html',
        x: 2.9 + Math.sin(CY) * 4.0 - 0.3, z: ZL - 1.6 + Math.cos(CY) * 4.0, yaw: CY, pitch: 0.03 });
      stops.push({ name: 'back at the yurt’s doorway, its candlelight in the dark', x: 0, z: Z0 - 0.8, yaw: Math.PI, pitch: 0 });

      // The unlit paint, one mesh to an ink and an opacity.
      Object.keys(paints).forEach(function (k) {
        var ink = k.split('|')[0], op = +k.split('|')[1], mesh = kit.flat(mergedPos(paints[k]), ID, ink);
        mesh.material.side = T.DoubleSide;
        if (op < 1) { mesh.material.transparent = true; mesh.material.opacity = op; mesh.material.depthWrite = false; }
      });

      return {
        start: { x: 0, z: Z0 - 1.0, yaw: 0 },
        // You keep to the ice between the boards, from the yurt to the cabin.
        bounds: { x: [-2.4, 2.4], z: [ZL + 0.6, Z0] },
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
