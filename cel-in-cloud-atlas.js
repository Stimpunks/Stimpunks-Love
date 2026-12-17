/* =============================================================================
   Cloud Atlas, walked into on Cel Street, up the rope ladder from the Faery
   Yurt. Helen Edgar's asks, 2026-12-16: "create a room about David Mitchells
   Cloud Atlas linked from helen's yurt to David's mountain cabin in the sky",
   and then "Build it in 3D".

   IT IS HELEN EDGAR'S ROOM (§161), and this is OURS: a drawing of a climb
   through cloud for Cel Street, in the colours her room declares and nothing
   else, which changes nothing on her page and is hers to keep or send back.

   YOU ARE ABOVE THE WEATHER. You come up through a hatch onto the first of six
   layers of cloud, and they lead on, stepped left and right, to a snowy
   shoulder of the mountain where a cabin stands with one lit window. Every
   cloud is white on top and carries its own shade along its foot, as every
   card does on her page; there is no floor under any of it, only more cloud
   at six heights all the way round, the low sun far off to one side, and the
   yurt's light very small below. A dotted gold way runs up the middle.

   EACH LAYER IS ONE OF THE BOOK'S SIX STORIES, in the book's own order, named
   on a small sign: its title and what kind of writing it is. Beside each sign
   stands a small model of a thing out of that story, the same six the page
   draws (a ship, six music stands, a power station, a gate standing open, the
   orison, an observatory), each with one gold light. The names are
   written here by tools/make-cloud-atlas.py out of the room's own data, never
   by hand. NO LINE OF THE NOVEL IS ANYWHERE IN THIS ROOM, and nobody from it
   is drawn: it is David Mitchell's and in copyright.

   BESIDE THE LAYERS STAND FOUR PARTS OF HER PAGE, lifted off it by
   kit.lift(): the six stories, why it belongs on this street, the atlas of
   real skies, and the film's trailers and music. A film reaches YouTube only
   when its own button is pressed, and says how long it runs first, because it
   is the page's own markup. Her page stands on the summit, and THE CABIN'S
   DOOR IS THE WAY ON: David Gray-Hammond's cabin, whose favourite novel this
   is. The cabin drawn here is ours, in this room's colours; his own room is
   behind the door.

   WHAT MOVES IS WHAT YOU ASK FOR. Her page's clouds drift a little at MAX;
   here the far clouds go round only once somebody presses Let the far clouds
   drift, very slowly, because a sky that turns unasked can make somebody in a
   headset feel ill. Nothing flashes, and the one sound of the room's own is
   the wind, off until Listen to the wind is pressed; the trailers and the
   music are the page's. IN A HEADSET, which shows no lifted page, each board's
   words stand as a plaque in the board's own place, written by the tool.

   Every colour is one the room declares (--cla-*), by name, and the hatch
   back is in the yurt's own. It keeps nothing, sends nothing and asks for
   nothing. tools/make-cel-street.py holds each of those.
   ========================================================================== */
(function () {
  'use strict';
  function hash(i, j, k) {
    var n = Math.imul(i + 11, 374761393) ^ Math.imul(j + 37, 668265263) ^ Math.imul(k + 41, 2147483647);
    n = Math.imul(n ^ (n >>> 13), 1274126177);
    return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
  }

  // The six stories, in the book's own order: each one's title, and what kind
  // of writing it is and when it is set. Written by tools/make-cloud-atlas.py
  // out of data/cloud-atlas.json; never hand-edit between the markers.
  /* cla:layers:begin */
  var LAYERS = [["The Pacific Journal of Adam Ewing", "a journal · the middle of the nineteenth century"], ["Letters from Zedelghem", "letters · 1931"], ["Half-Lives: The First Luisa Rey Mystery", "a thriller · 1975"], ["The Ghastly Ordeal of Timothy Cavendish", "a comic memoir · the early twenty-first century"], ["An Orison of Sonmi-451", "a recorded testimony · the twenty-second century"], ["Sloosha’s Crossin’ an’ Evrythin’ After", "a story told aloud · a far future"]];
  /* cla:layers:end */
  // Each board's words for a headset, which shows no lifted page: stood as a
  // plaque where the board stands, so on a screen the board covers it.
  // Written by tools/make-cloud-atlas.py; never hand-edit between the markers.
  /* cla:boards:begin */
  var BOARDS = {".cla-card.cla-stories": {"title": "Six layers, going up", "lines": ["Going up, you pass them in this order. Each has a small drawing of its world, a photograph of the real place it is set in, and what it hands on to the story above it.", "• The Pacific Journal of Adam Ewing: a journal, the middle of the nineteenth century · the Chatham Islands and a ship on the Pacific. An American lawyer keeps a journal while his ship is mended and then crosses the ocean. He sees an enslaved Moriori man flogged, and later finds the same man hidden in his cabin, asking for help.", "• Letters from Zedelghem: letters, 1931 · near Bruges, in Belgium. A young English musician with no money writes to the man he loves, from the house of an old composer he is working for. He begins a piece of his own, for six instruments that overlap, and he finds the first half of an old journal from the Pacific.", "• Half-Lives: The First Luisa Rey Mystery: a thriller, 1975 · California. A journalist meets an old scientist in a stuck lift and learns that a nuclear power station is not safe, and that people will kill to keep that quiet. The scientist is the man the letters were written to, and she reads them.", "• The Ghastly Ordeal of Timothy Cavendish: a comic memoir, the early twenty-first century · London, and a nursing home. A publisher on the run is tricked by his own brother into a nursing home that will not let him leave, and plots an escape with the other residents. He has with him a manuscript about a journalist called Luisa Rey."], "size": 22}, ".cla-card.cla-reading": {"title": "Why it belongs on this street", "lines": ["This part is ours: a reading from where we stand, as a Disabled people’s organisation, and nobody else’s claim about the book.", "• It keeps asking who gets counted as a person. An enslaved man on an island, a clone grown to wait on tables, an old man shut in a home against his will: each time somebody has decided that another person is there to be used, and each time somebody refuses to go along with it.", "• The fourth and fifth layers are close to home for us. Being put away for your own good, and being told you were made to serve, are not far-fetched to Disabled people. They are Tuesday.", "• Nothing in it survives alone. Every story reaches the next because somebody kept it: half a journal, a bundle of letters, a manuscript, a film, a recording. That is how knowledge has always travelled between us, hand to hand, and it is why we keep a garden of it.", "• And no story is finished without the others. You have to go all the way up, and all the way back, to know how any of them ends."], "size": 27}, ".cla-card.cla-atlas": {"title": "An atlas of clouds", "lines": ["There is a real cloud atlas too. Here are a painter’s study and photographs of real skies, each credited under itself.", "• The International Cloud Atlas was first published in 1896 and has been in print ever since. It was made so that people watching the sky in different countries would use the same words for the same clouds.", "• Its first edition was prompted in part by the observation that clouds are of the same general kinds everywhere in the world."], "size": 38}, ".cla-card.cla-film": {"title": "The film and its music", "lines": ["The novel was made into a film in 2012, written and directed by the Wachowskis and Tom Tykwer, with the same actors playing different people in each of its six times. These are its makers’ own trailers, and each button says how long it runs before you press it.", "• They play on the page itself, on the summit, which a headset reads to you.", "• Cloud Atlas - Official Trailer [HD] (2:33)", "• Cloud Atlas - Extended First Look [HD] (5:42)", "• The Cloud Atlas Sextet for Orchestra (4:57)", "• Cloud Atlas End Title (7:56)", "• Cloud Atlas Finale (4:18)"], "size": 34}};
  /* cla:boards:end */

  window.loveCelRooms = window.loveCelRooms || {};
  window.loveCelRooms['cloud-atlas.html'] = {
    name: 'Cloud Atlas',
    from: 'faery-yurt.html',
    // Helen's call, 2026-11-11: her rooms open in the real look, smooth and
    // lit, no inked edges, the same colours; Look under the stage flips it.
    look: 'real',
    // Above the weather at the end of the day: some of the engine's even
    // light, and the low sun and the cabin's window for the rest.
    dusk: 0.7,
    // The signs are lettered in the room's own faces.
    faces: ['"Gilda Display"', '"Albert Sans"'],
    build: function (kit) {
      var T = kit.THREE, at = kit.at, box = kit.box, cyl = kit.cyl;
      var M = function (a, b) { return new T.Matrix4().multiplyMatrices(a, b); };
      var ID = new T.Matrix4(), UP = new T.Vector3(0, 1, 0), DEG = Math.PI / 180, E = Math.PI / 2;
      var V3 = function (x, y, z) { return new T.Vector3(x, y, z); };
      var stops = [];

      // ── Helpers ────────────────────────────────────────────────────────
      // Unlit paint (the far clouds, the sun, the stars): gathered by ink and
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
      // walk, and rolled about its own middle.
      function facing(az, el, r, roll) {
        var p = V3(Math.sin(az) * Math.cos(el) * r, Math.sin(el) * r, -Math.cos(az) * Math.cos(el) * r);
        var m = new T.Matrix4().lookAt(p, V3(0, 0, 0), UP);
        m.setPosition(p);
        return roll ? M(m, new T.Matrix4().makeRotationZ(roll)) : m;
      }
      function ball(r, sx, sy, sz, seg) { var g = new T.SphereGeometry(r, seg || 14, 10); g.scale(sx, sy, sz); return g; }
      function rod(a, b, r, ink, seg) {
        var d = new T.Vector3().subVectors(b, a), g = new T.CylinderGeometry(r, r, d.length(), seg || 6);
        g.applyQuaternion(new T.Quaternion().setFromUnitVectors(UP, d.clone().normalize()));
        kit.piece(g, at((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2), ink, false);
      }
      // A lettered sign: a name, and under it a smaller line.
      function sign(m, lines, w, ink) {
        var two = lines.length > 1, h = two ? w * 0.22 : w * 0.13, pw = 1024, ph = Math.round(pw * h / w);
        var map = kit.paper(pw, ph, function (c, cw, chh) {
          c.fillStyle = kit.ink('--cla-sky'); c.fillRect(0, 0, cw, chh);
          c.fillStyle = kit.ink(ink || '--cla-pale');
          c.textAlign = 'center'; c.textBaseline = 'middle';
          var px = Math.round(chh * (two ? 0.36 : 0.52));
          c.font = '400 ' + px + 'px "Gilda Display"';
          while (px > 12 && c.measureText(lines[0]).width > cw * 0.94) { px -= 2; c.font = '400 ' + px + 'px "Gilda Display"'; }
          if (two) {
            c.fillText(lines[0], cw / 2, chh * 0.34);
            c.fillStyle = kit.ink('--cla-pale-2');
            var p2 = Math.round(chh * 0.2);
            c.font = p2 + 'px "Albert Sans"';
            while (p2 > 10 && c.measureText(lines[1]).width > cw * 0.94) { p2 -= 2; c.font = p2 + 'px "Albert Sans"'; }
            c.fillText(lines[1], cw / 2, chh * 0.75);
          } else c.fillText(lines[0], cw / 2, chh / 2 + px * 0.06);
        });
        box(w + 0.06, h + 0.06, 0.03, M(m, at(0, 0, -0.018)), '--cla-rule', false);
        kit.sheet(map, w, h, m);
      }
      // A cloud you could stand on or beside: heaped white on top, and its own
      // shade along its foot.
      function puffs(x, y, z, r, n, seed, spread) {
        for (var i = 0; i < n; i++) {
          var a = i / n * Math.PI * 2 + hash(i, seed, 1) * 0.6, d = (spread || r) * (0.75 + hash(i, seed, 2) * 0.3);
          var pr = r * (0.42 + hash(i, seed, 3) * 0.24);
          // (y is the top of the heap, so a cloud you walk on never rises over its own floor.)
          kit.piece(ball(pr, 1.25, 0.62, 1.25), at(x + Math.sin(a) * d, y - pr * 0.62, z + Math.cos(a) * d), '--cla-cloud', false);
          kit.piece(ball(pr * 0.92, 1.3, 0.5, 1.3), at(x + Math.sin(a) * d * 0.94, y - pr * 1.08, z + Math.cos(a) * d * 0.94), '--cla-under', false);
        }
      }

      // ── THE LIGHT ───────────────────────────────────────────────────────
      kit.scene.background = kit.col('--cla-sky-2');
      kit.scene.add(new T.HemisphereLight(kit.col('--cla-pale'), kit.col('--cla-under'), 1.9));
      var SUN_AZ = -112 * DEG, SUN_EL = -3 * DEG;
      var sun = new T.DirectionalLight(kit.col('--cla-sun'), 0.9);
      sun.position.set(Math.sin(SUN_AZ) * 40, 9, -Math.cos(SUN_AZ) * 40); kit.scene.add(sun);
      var fill = new T.DirectionalLight(kit.col('--cla-pale'), 0.9);
      fill.position.set(8, 14, 6); kit.scene.add(fill);

      // ── ALL ROUND: the sky, the low sun, and cloud at six heights ────────
      var s, az, el;
      for (s = 0; s < 230; s++) {
        az = hash(s, 1, 1) * Math.PI * 2; el = Math.asin(0.06 + hash(s, 1, 2) * 0.93);
        glow('--cla-pale-2', new T.CircleGeometry(0.28 + hash(s, 1, 3) * 0.5, 6), facing(az, el, 190), 0.45 + (s % 3) * 0.2);
      }
      glow('--cla-sun', new T.CircleGeometry(9, 40), facing(SUN_AZ, SUN_EL, 186));
      glow('--cla-sun', new T.CircleGeometry(20, 40), facing(SUN_AZ, SUN_EL, 187), 0.14);
      glow('--cla-sun', new T.CircleGeometry(38, 40), facing(SUN_AZ, SUN_EL, 188), 0.07);
      // Six layers, each a ring of clouds at its own height: three below you
      // and three above. A far cloud is a heap of pale discs facing the walk,
      // with its shade a little lower and a little further off.
      var farWhite = [], farShade = [];
      [-34, -21, -9, 7, 19, 31].forEach(function (deg, layer) {
        var count = 13 + layer % 3;
        for (var c = 0; c < count; c++) {
          var caz = (c + hash(c, layer, 9) * 0.7) / count * Math.PI * 2 + layer * 0.5, cel = (deg + (hash(c, layer, 10) - 0.5) * 5) * DEG;
          var cr = 108 + hash(c, layer, 11) * 56, size = 7 + hash(c, layer, 12) * 8, lumps = 5 + (c + layer) % 3;
          for (var b = 0; b < lumps; b++) {
            var t = (b + 0.5) / lumps, lr = size * (0.34 + 0.5 * Math.sin(Math.PI * t)), lx = (t - 0.5) * size * 3.1, ly = lr * 0.55;
            var base = facing(caz, cel, cr);
            farWhite.push([new T.CircleGeometry(lr, 16), M(base, at(lx, ly, 0))]);
            farShade.push([new T.CircleGeometry(lr, 16), M(facing(caz, cel, cr + 0.6), at(lx, ly - size * 0.17, 0))]);
          }
          var flatG = new T.PlaneGeometry(size * 3.0, size * 0.5);
          farWhite.push([flatG, M(facing(caz, cel, cr), at(0, size * 0.2, 0))]);
          farShade.push([new T.PlaneGeometry(size * 2.9, size * 0.3), M(facing(caz, cel, cr + 0.6), at(0, -size * 0.04, 0))]);
        }
      });
      var cloudsShade = kit.flat(mergedPos(farShade), ID, '--cla-under'); cloudsShade.material.side = T.DoubleSide;
      var cloudsWhite = kit.flat(mergedPos(farWhite), ID, '--cla-cloud'); cloudsWhite.material.side = T.DoubleSide;

      // EACH LAYER'S OWN WORLD, as a small model beside its sign: a thing out
      // of its story and never a person, in the room's own inks, standing on
      // a puff of cloud. The same six things the page draws beside each story:
      // a ship, six music stands, a power station on a shore, a gate standing
      // open, the orison, and an observatory on a mountain top. Each has one
      // gold light, as the page's drawings have.
      function model(n, x, z, yaw) {
        var Y = 0.22, mm = at(x, Y, z, yaw), k;
        puffs(x, Y, z, 0.85, 5, 90 + n, 0.5);
        cyl(0.62, 0.55, 0.06, at(x, Y - 0.03, z), '--cla-cloud', false, 24);
        function dot(dx, dy, dz, r) { kit.flat(new T.SphereGeometry(r || 0.03, 10, 8), M(mm, at(dx, dy, dz)), '--cla-sun'); }
        if (n === 0) {
          box(0.84, 0.13, 0.24, M(mm, at(0, 0.12, 0)), '--cla-rock', false);
          box(0.2, 0.09, 0.2, M(mm, at(0.48, 0.14, 0, 0, 0, 0.5)), '--cla-rock', false);
          [[-0.2, 0.78], [0.14, 0.9]].forEach(function (m2) {
            cyl(0.012, 0.014, m2[1], M(mm, at(m2[0], 0.18 + m2[1] / 2, 0)), '--cla-rule', false, 6);
            box(0.02, m2[1] * 0.36, 0.34, M(mm, at(m2[0] + 0.03, 0.18 + m2[1] * 0.72, 0)), '--cla-cloud', false);
            box(0.02, m2[1] * 0.3, 0.4, M(mm, at(m2[0] + 0.03, 0.18 + m2[1] * 0.34, 0)), '--cla-cloud', false);
          });
          dot(0.14, 1.12, 0);
        } else if (n === 1) {
          for (k = 0; k < 6; k++) {
            var sa = -0.75 + k * 0.3, sx = Math.sin(sa) * 0.5, sz = -Math.cos(sa) * 0.26 + 0.1;
            cyl(0.01, 0.012, 0.62, M(mm, at(sx, 0.31, sz)), '--cla-rule', false, 5);
            box(0.2, 0.15, 0.012, M(mm, at(sx, 0.68, sz, -sa, -0.45)), '--cla-cloud', false);
            box(0.16, 0.008, 0.014, M(mm, at(sx, 0.69, sz + 0.004, -sa, -0.45)), '--cla-rule', false);
          }
          dot(0, 0.92, -0.1, 0.035);
        } else if (n === 2) {
          box(0.95, 0.08, 0.5, M(mm, at(0, 0.04, 0)), '--cla-under', false);
          [-0.24, 0.1].forEach(function (dx) {
            cyl(0.15, 0.15, 0.16, M(mm, at(dx, 0.16, 0)), '--cla-cloud', false, 18);
            kit.piece(ball(0.15, 1, 1, 1, 16), M(mm, at(dx, 0.24, 0)), '--cla-cloud', false);
          });
          cyl(0.012, 0.02, 0.62, M(mm, at(0.38, 0.39, 0.06)), '--cla-rule', false, 5);
          box(0.2, 0.012, 0.012, M(mm, at(0.38, 0.6, 0.06)), '--cla-rule', false);
          box(0.14, 0.012, 0.012, M(mm, at(0.38, 0.5, 0.06)), '--cla-rule', false);
          dot(0.38, 0.72, 0.06);
        } else if (n === 3) {
          [-0.42, 0.42].forEach(function (dx) { box(0.07, 0.86, 0.07, M(mm, at(dx, 0.43, 0)), '--cla-rule', false); });
          var gm = M(mm, at(-0.42, 0, 0, 1.05));
          [0.14, 0.4, 0.66].forEach(function (gy) { box(0.74, 0.03, 0.02, M(gm, at(0.4, gy, 0)), '--cla-pale-2', false); });
          for (k = 0; k < 5; k++) box(0.02, 0.56, 0.02, M(gm, at(0.1 + k * 0.16, 0.4, 0)), '--cla-pale-2', false);
          box(0.34, 0.1, 0.17, M(mm, at(0.1, 0.1, 0.42, 0.5)), '--cla-under', false);
          box(0.17, 0.09, 0.15, M(mm, at(0.08, 0.19, 0.41, 0.5)), '--cla-cloud', false);
          dot(0.27, 0.11, 0.5, 0.022);
        } else if (n === 4) {
          cyl(0.15, 0.2, 0.5, M(mm, at(0, 0.25, 0)), '--cla-rock', false, 16);
          kit.piece(ball(0.12, 1, 1.42, 1, 18), M(mm, at(0, 0.7, 0)), '--cla-pale', false);
          kit.flat(new T.TorusGeometry(0.28, 0.008, 6, 44), M(mm, at(0, 0.7, 0, 0, E * 0.86)), '--cla-sun');
          kit.flat(new T.TorusGeometry(0.4, 0.006, 6, 52), M(mm, at(0, 0.7, 0, 0.4, E * 1.12)), '--cla-sun');
          var halo = kit.flat(new T.SphereGeometry(0.34, 16, 12), M(mm, at(0, 0.7, 0)), '--cla-sun');
          halo.material.transparent = true; halo.material.opacity = 0.1; halo.material.depthWrite = false;
          var egg = new T.PointLight(kit.col('--cla-sun'), 3, 4.5, 1.5);
          egg.position.set(x, Y + 0.9, z); kit.scene.add(egg);
        } else {
          cyl(0.34, 0.62, 0.3, M(mm, at(0, 0.15, 0)), '--cla-rock', false, 9);
          cyl(0.22, 0.24, 0.22, M(mm, at(0, 0.41, 0)), '--cla-cloud', false, 20);
          kit.piece(ball(0.22, 1, 1, 1, 18), M(mm, at(0, 0.52, 0)), '--cla-cloud', false);
          box(0.07, 0.2, 0.3, M(mm, at(0, 0.64, 0.06, 0, -0.5)), '--cla-sky-2', false);
          dot(0.34, 1.05, -0.1, 0.03);
        }
      }

      // ── THE SIX LAYERS YOU WALK, AND THE GOLD WAY UP THE MIDDLE ─────────
      var DECKS = [];
      for (s = 0; s < 6; s++) DECKS.push({ x: s % 2 ? 0.9 : -0.9, z: 9 - s * 4 });
      DECKS.forEach(function (d, n) {
        cyl(3.0, 2.7, 0.36, at(d.x, -0.18, d.z), '--cla-cloud', false, 40);
        cyl(2.7, 1.6, 0.5, at(d.x, -0.6, d.z), '--cla-under', false, 32);
        puffs(d.x, -0.03, d.z, 2.5, 9, n * 7 + 3, 2.9);
        // Its story's sign, on the side away from the boards: a post, the
        // small gold mark the page puts beside each story, and its name.
        var side = n % 2 ? -1 : 1, px = d.x + side * 2.2, pz = d.z - 1.3, yaw = -side * 0.5;
        cyl(0.03, 0.04, 0.95, at(px, 0.47, pz), '--cla-rule', false, 6);
        kit.flat(new T.CircleGeometry(0.07, 18), M(at(px, 1.52, pz, yaw), at(0, 0, 0.03)), '--cla-sun');
        var L = LAYERS[n] || ['', ''];
        sign(at(px, 1.14, pz, yaw, -0.12), [L[0], L[1]], 1.45);
        model(n, d.x + side * 2.25, d.z + 0.95, -side * 0.6);
      });
      // The summit: a snowy shoulder of the mountain, the rock under it going
      // down into the cloud, and the peak rising behind.
      var SZ = -16.4;
      cyl(4.6, 4.2, 0.5, at(0, -0.25, SZ), '--cla-cloud', false, 44);
      cyl(4.3, 9.5, 16, at(0.4, -8.5, SZ - 0.6), '--cla-rock', false, 9);
      cyl(0.1, 13, 30, at(5.5, 3.5, -33), '--cla-rock', false, 7);
      cyl(0.1, 5.0, 10.6, at(5.5, 13.4, -33), '--cla-cloud', false, 7);
      cyl(0.1, 10, 22, at(-9, -3, -36), '--cla-rock', false, 6);
      cyl(0.1, 3.5, 7, at(-9, 4.7, -36), '--cla-cloud', false, 6);
      cyl(0.1, 16, 26, at(16, -12, -24), '--cla-rock', false, 7);
      puffs(-3.6, -0.4, SZ + 2.6, 2.4, 6, 71, 1.4);
      puffs(4.2, -0.6, SZ + 1.4, 2.6, 6, 72, 1.6);
      // The gold way: dots through the middle of every layer and on to the door.
      var way = DECKS.map(function (d) { return [d.x * 0.45, d.z]; });
      way.unshift([0, 11.2]); way.push([0, -13.4]); way.push([0.8, -15.2]);
      for (s = 0; s < way.length - 1; s++) {
        var a0 = way[s], a1 = way[s + 1], len = Math.hypot(a1[0] - a0[0], a1[1] - a0[1]), dots = Math.round(len / 0.55);
        for (var q = 0; q < dots; q++) {
          var u = q / dots;
          kit.flat(new T.CircleGeometry(0.07, 10), at(a0[0] + (a1[0] - a0[0]) * u, 0.012, a0[1] + (a1[1] - a0[1]) * u, 0, -E), '--cla-sun');
        }
      }

      // ── HER ROOM'S OWN PAGE, ON THE SUMMIT ──────────────────────────────
      var PGW = 2.9, PGH = PGW * 800 / 1180, PY = 1.0;
      var pm = at(-3.3, 0, SZ - 0.2, PY);
      box(3.2, 0.5, 0.34, M(pm, at(0, 0.25, -0.1)), '--cla-cloud', false);
      var frame = kit.screen(1180, 800, PGW, M(pm, at(0, 0.56 + PGH / 2, 0)), 'Cloud Atlas’s own page, standing on the summit');
      sign(M(pm, at(0, 0.56 + PGH + 0.36, 0.02)), ['Cloud Atlas', 'Helen Edgar’s room: her own page stands here'], 2.5);

      // ── FOUR PARTS OF HER PAGE, BESIDE THE LAYERS ───────────────────────
      function board(n, sel, lines, name, h) {
        var d = DECKS[n], side = n % 2 ? 1 : -1, yaw = -side * 1.13;
        var bm = at(d.x + side * 4.1, 0, d.z - 0.2, yaw);
        box(3.3, 0.45, 0.34, M(bm, at(0, 0.225, -0.1)), '--cla-cloud', false);
        puffs(d.x + side * 4.3, 0.2, d.z - 0.3, 1.7, 6, 40 + n, 1.5);
        var lf = kit.lift(frame, sel, { w: 900, ww: 3.0, h: h || 660, m: M(bm, at(0, 0.47, 0)) });
        var bw = BOARDS[sel];
        if (bw && bw.lines.length) kit.plaque({ title: bw.title, lines: bw.lines, size: bw.size, face: '"Albert Sans"', ink: '--cla-ink', ground: '--cla-cloud', edge: '--cla-rule',
          w: 3.0, m: M(bm, at(0, 0.47 + 3.0 * (h || 660) / 900 / 2, -0.03)) });
        sign(M(bm, at(0, 0.47 + 3.0 * (h || 660) / 900 + 0.36, 0.02)), lines, 2.6);
        var st = { name: name, x: d.x + side * 4.1 + Math.sin(yaw) * 2.7, z: d.z - 0.2 + Math.cos(yaw) * 2.7, yaw: yaw, pitch: 0, frame: lf.el };
        stops.push(st);
        return st;
      }
      var L0 = LAYERS[0] || [''], L5 = LAYERS[5] || [''];
      board(1, '.cla-card.cla-stories', ['Six layers, going up', 'the book’s six stories, in its own order'],
        'on the second layer, at the six stories in the book’s own order, each with what kind of writing it is');
      board(2, '.cla-card.cla-reading', ['Why it belongs on this street', 'our own reading of it'],
        'on the third layer, at why the book belongs on this street: who gets counted as a person, and what gets handed on');
      board(3, '.cla-card.cla-atlas', ['An atlas of clouds', 'a painter’s study, and real skies'],
        'on the fourth layer, at the atlas of clouds: a cloud study in oils and photographs of real skies, each credited');
      var filmStop = board(4, '.cla-card.cla-film', ['The film and its music', 'trailers, and the Cloud Atlas Sextet'],
        'on the fifth layer, at the film’s trailers and its music, each saying how long it runs before you press it');

      // ── CLOUDS TO SINK INTO, on the last layer before the summit ────────
      var pile = kit.cloth('pile', '--cla-cloud', '--cla-under', 5), knit = kit.cloth('knit', '--cla-cloud', '--cla-pale-2', 5);
      var seats = [];
      [[DECKS[5].x + 1.5, DECKS[5].z + 0.9, pile], [DECKS[5].x + 1.7, DECKS[5].z - 0.8, knit], [DECKS[0].x - 1.6, DECKS[0].z + 0.2, pile]].forEach(function (c) {
        var bm2 = kit.fabric(ball(0.62, 1, 0.5, 1, 20), at(c[0], 0.3, c[1]), c[2]);
        seats.push(kit.sit({ x: c[0], z: c[1], yaw: 0, say: 'Sink into a small cloud', up: 'Get up out of the cloud', squash: bm2,
          at: [kit.touch(1.1, 0.7, 1.1, at(c[0], 0.4, c[1]))], sat: 'You sink into a small cloud, the layers stepping up ahead of you to the cabin.' }));
      });

      // ── THE CABIN ON THE SUMMIT: the way on to David's ──────────────────
      var CY = -0.5, cm = at(2.5, 0, SZ - 1.3, CY);
      box(2.7, 1.7, 2.2, M(cm, at(0, 0.85, 0)), '--cla-sky', false);
      for (s = 0; s < 6; s++) box(2.74, 0.03, 2.24, M(cm, at(0, 0.28 * (s + 1) - 0.02, 0)), '--cla-rule', false);
      [-1, 1].forEach(function (sd) { box(1.75, 0.12, 2.6, M(cm, at(sd * 0.72, 2.16, 0, 0, 0, -sd * 0.62)), '--cla-cloud', false); });
      box(2.7, 0.5, 0.1, M(cm, at(0, 1.92, 1.06)), '--cla-sky', false);
      box(0.3, 0.8, 0.3, M(cm, at(0.8, 2.6, -0.5)), '--cla-rule', false);
      box(0.4, 0.1, 0.4, M(cm, at(0.8, 3.03, -0.5)), '--cla-cloud', false);
      box(0.8, 1.45, 0.06, M(cm, at(-0.55, 0.73, 1.12)), '--cla-sky-2', false);
      box(0.92, 0.07, 0.1, M(cm, at(-0.55, 1.5, 1.13)), '--cla-rule', false);
      cyl(0.03, 0.03, 0.04, M(cm, at(-0.27, 0.75, 1.17, 0, E)), '--cla-sun', false, 8);
      kit.flat(new T.PlaneGeometry(0.72, 0.62), M(cm, at(0.62, 1.02, 1.115)), '--cla-sun');
      box(0.8, 0.05, 0.05, M(cm, at(0.62, 1.02, 1.13)), '--cla-rule', false);
      box(0.05, 0.7, 0.05, M(cm, at(0.62, 1.02, 1.13)), '--cla-rule', false);
      box(1.3, 0.12, 0.7, M(cm, at(-0.55, 0.06, 1.45)), '--cla-rule', false);
      var winLight = new T.PointLight(kit.col('--cla-sun'), 9, 8, 1.5);
      winLight.position.setFromMatrixPosition(M(cm, at(0.5, 1.1, 2.0))); kit.scene.add(winLight);
      sign(M(cm, at(0, 2.02, 1.14)), ['David’s cabin', 'the summit, and the way on'], 1.9, '--cla-sun');

      // ── THE WAY BACK: the hatch, and the top of the rope ladder ─────────
      var HZ = 11.9;
      kit.flat(new T.CircleGeometry(0.62, 32), at(0, 0.014, HZ, 0, -E), '--hearth');
      var glowIn = kit.flat(new T.CircleGeometry(0.4, 28), at(0, 0.016, HZ, 0, -E), '--candle');
      glowIn.material.transparent = true; glowIn.material.opacity = 0.45;
      kit.piece(new T.TorusGeometry(0.66, 0.06, 8, 36), at(0, 0.03, HZ, 0, E), '--timber', false);
      [-0.22, 0.22].forEach(function (lx) { rod(V3(lx, -0.6, HZ + 0.25), V3(lx, 1.15, HZ + 0.25), 0.022, '--tallow-2', 6); });
      for (s = 0; s < 5; s++) rod(V3(-0.24, -0.4 + s * 0.34, HZ + 0.25), V3(0.24, -0.4 + s * 0.34, HZ + 0.25), 0.02, '--timber', 6);
      var hatchLight = new T.PointLight(kit.col('--candle'), 4, 5, 1.5); hatchLight.position.set(0, 0.6, HZ); kit.scene.add(hatchLight);
      sign(at(0, 1.62, HZ + 0.3, Math.PI), ['The Faery Yurt', 'the way back, down the rope ladder'], 1.7);
      // Far below, behind you: the yurt's own light, very small.
      cyl(0.1, 26, 20, at(-6, -74, 58), '--cla-rock', false, 8);
      kit.piece(ball(3.2, 1, 0.7, 1, 16), at(-6, -63.4, 58), '--canvas-2', false);
      glow('--candle', new T.CircleGeometry(1.1, 14), M(new T.Matrix4().lookAt(V3(-6, -62.6, 54.6), V3(0, 1.6, 10), UP).setPosition(V3(-6, -62.6, 54.6)), ID));
      glow('--candle', new T.CircleGeometry(7, 20), M(new T.Matrix4().lookAt(V3(-6, -62.4, 54.2), V3(0, 1.6, 10), UP).setPosition(V3(-6, -62.4, 54.2)), ID), 0.12);

      // ── WHAT MOVES, WHEN ASKED ──────────────────────────────────────────
      var driftCtl = kit.turn([cloudsShade, cloudsWhite], ID, { say: 'Let the far clouds drift', period: 1200,
        said: function (on) { return on ? 'The far clouds drift round, very slowly, every layer of them.' : 'The far clouds hold still.'; } });
      // The wind up among the layers (cel-sounds.js's 'wind'), off until it
      // is pressed, heard from high over the middle of the climb.
      var windCtl = kit.sound({ kind: 'wind', caption: 'the wind up among the layers of cloud', pos: [0, 6, -3], say: 'Listen to the wind', stop: 'Let the wind drop',
        at: [kit.touch(2.6, 1.6, 2.6, at(-2.2, 0.6, 10.2))],
        said: function (on) { return on ? 'The wind moves up among the layers of cloud, soft and steady, with nothing in it to howl.' : 'The wind drops, and it is quiet up here.'; } });

      // ── WHERE TO STAND, in the order you would walk it ──────────────────
      stops.unshift({ name: 'at the top of the rope ladder, on the first layer of cloud, ' + L0[0] + ', with the layers stepping up ahead to the cabin', x: 0, z: 10.6, yaw: 0, pitch: 0.05, acts: [windCtl, driftCtl, seats[2]] });
      filmStop.acts = [driftCtl];
      stops.push({ name: 'on the sixth layer, ' + L5[0] + ', the last before the summit, with small clouds to sink into', x: DECKS[5].x - 0.2, z: DECKS[5].z + 0.6, yaw: -0.9, pitch: -0.12, acts: [seats[0], seats[1], driftCtl] });
      stops.push({ name: 'on the summit, at Cloud Atlas’s own page', x: -3.3 + Math.sin(PY) * 3.0, z: SZ - 0.2 + Math.cos(PY) * 3.0, yaw: PY, pitch: 0, page: kit.page, frame: frame });
      stops.push({ name: 'on the summit, at the door of David Gray-Hammond’s cabin, one window lit: the way on', room: 'David’s cabin at the summit', page: 'the-mountain-cabin.html',
        x: 2.5 + Math.sin(CY) * 4.2 - 0.4, z: SZ - 1.3 + Math.cos(CY) * 4.2, yaw: CY, pitch: 0.04 });
      stops.push({ name: 'back at the hatch, the top of the rope ladder down into the yurt, its candlelight in the hole', x: 0, z: 10.4, yaw: Math.PI, pitch: -0.3 });

      // The unlit paint, one mesh to an ink and an opacity.
      Object.keys(paints).forEach(function (k) {
        var ink = k.split('|')[0], op = +k.split('|')[1], mesh = kit.flat(mergedPos(paints[k]), ID, ink);
        mesh.material.side = T.DoubleSide;
        if (op < 1) { mesh.material.transparent = true; mesh.material.opacity = op; mesh.material.depthWrite = false; }
      });

      // You keep to the cloud: the way up the middle, each layer round its
      // own middle, and the summit.
      var areas = [{ x: [-1.3, 1.3], z: [-13.6, 11.0] }, { x: [-3.0, 3.0], z: [SZ - 1.4, SZ + 3.0] }];
      DECKS.forEach(function (d) { areas.push({ x: [d.x - 2.1, d.x + 2.1], z: [d.z - 1.9, d.z + 1.9] }); });
      return {
        start: { x: 0, z: 10.6, yaw: 0 },
        bounds: { x: [-3.2, 3.2], z: [SZ - 1.4, 11.0], areas: areas },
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
