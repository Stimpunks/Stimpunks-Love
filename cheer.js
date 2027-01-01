/* =============================================================================
   Seasonal cheer: a full screen of something for the season, over the chat,
   when somebody presses the cheer button on the chat page's bar.

   Ryan's ask, 2027-01-01: "a 'Seasonal Cheer Button' in the button bar at the
   top of /chat that invokes a full screen animation like we do for profiles.
   For new year's, let's do a fireworks animation." Which season it is, and the
   days it runs, are CHEERS in cb.js, because the button has to know before this
   file is fetched; what each one looks like is SHOWS here, by the same key. A
   new season is an entry in each, and tools/check-cheer.py holds them together.

   THE HOLIDAYS FROM HALLOWEEN TO KWANZAA came the same day ("All the holidays:
   grow each holiday profile effect to full screen"). Each is its profile
   effect's subject, in its theme's declared inks, drawn again for a window:
   things stand on one line, just above the sign, and nobody is drawn in any of
   them. Each keeps what its effect keeps: Día de Muertos is a remembering and
   not Halloween; Thanksgiving is the harvest and nobody; Halloween is friendly,
   with nothing jumping out. AND TWO KEEP THE CALENDAR: the hanukkiah has as many
   candles as the night, set in from the right and lit from the left, newest
   first, after the shamash; and the kinara has as many lit as the day, the black
   first, then the red at the far left, the green at the far right and so on in.

   NEW YEAR'S is the profile effect's (profile.js, effect:newyear) grown to the
   size of a window, in the same declared --cb-newyear-* inks: fireworks over
   the street's roofs at midnight, and Happy New Year on a sign.

   What it promises, each of which tools/check-cheer.py holds:

     · IT PLAYS ONLY WHEN SOMEBODY PRESSES THE BUTTON, on their own screen and
       nobody else's. Never on arriving, never at midnight by itself.
     · NOTHING FLASHES. Every flame, face and light comes up once, over LIGHTING,
       stays up, and breathes by a tenth at most. FIREWORKS ARE THE HARD CASE. Each one opens over BLOOM
       and goes over FADE, they start at least APART from each other, and there
       is no white burst, crackle or strobe at any setting: the profile
       effect's rule, and Club Chronic's.
     · NO SOUND. Nothing bangs, which many of us need from fireworks.
     · GENTLE IS A PICTURE. At Gentle and in a low-stimulation mode the same
       fireworks stand open and still, with the same words.
     · IT KEEPS NOTHING AND SENDS NOTHING but for its own stylesheet.
     · IT IS EASY TO LEAVE. A press anywhere, any key, a hidden tab or turning
       the dial ends it, and it ends by itself after LIFE. While it is up it
       takes the press, because the chat is behind it and out of sight, and a
       press nobody could aim must not land on a button there.
     · IT IS aria-hidden; the button's own status line says what is happening.

   It is drawn on one canvas, a picture worked out from the time alone, so a
   slow machine drops frames rather than slowing down.
   ============================================================================= */
(function () {
  'use strict';

  var LIFE = 13000;     // ms, the whole of it
  var BLOOM = 1.1;      // seconds a firework takes to come up
  var FADE = 2.2;       // seconds it takes to go
  var HOLD = 0.5;       // seconds it stands open between the two
  var APART = 0.7;      // seconds at least between one opening and the next
  var LIGHTING = 1.2;   // seconds a flame, a carved face or a light takes to come up
  var RISE = 1.5;       // seconds a rocket climbs before its firework opens

  var host = null, stage = null, timer = 0, gone = 0, frame = 0, tidy = null;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  // A fixed seed, so everybody's fireworks are the same and none needs luck.
  function rnd(n) { var v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); }
  // An ink with nothing of it left, so a glow fades to itself and never through grey.
  function none(ink) { return ink.length === 7 ? ink + '00' : 'transparent'; }
  function ease(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }

  /* ── NEW YEAR'S ──────────────────────────────────────────────────────── */
  // [opens at, across, down, size, kind, ink, second ink]
  var SKY = [
    [1.6, .30, .30, 1.00, 'ball', 'gold', 'pink'],
    [2.5, .72, .24, .90, 'ball', 'cyan', 'violet'],
    [3.3, .50, .42, .70, 'ring', 'pink', 'gold'],
    [4.1, .16, .40, .78, 'ball', 'green', 'cyan'],
    [4.9, .85, .42, .80, 'willow', 'gold', 'orange'],
    [5.8, .40, .20, .95, 'ball', 'violet', 'cyan'],
    [6.6, .63, .36, .72, 'ring', 'orange', 'green'],
    [7.4, .24, .22, .84, 'willow', 'gold', 'pink'],
    [8.1, .78, .28, .95, 'ball', 'pink', 'gold'],
    [8.8, .50, .24, 1.12, 'ball', 'gold', 'cyan']
  ];
  // The ones that stand open together in the still picture.
  var STILL = [0, 1, 3, 4, 6];
  var INKS = ['bar', 'case', 'lcd', 'sky', 'steel', 'gold', 'cyan', 'pink', 'violet', 'green', 'orange'];

  function sparks(kind, seed) {
    var out = [], i, a, z, r, n;
    if (kind === 'ring') {
      n = 34;
      for (i = 0; i < n; i++) { a = i * 2 * Math.PI / n; out.push([Math.cos(a), Math.sin(a) * .46, 0]); }
      for (i = 0; i < 16; i++) { a = i * 2 * Math.PI / 16; out.push([Math.cos(a) * .42, Math.sin(a) * .42, 1]); }
      return out;
    }
    // Points spread evenly over a ball, seen from the side, and a smaller ball in it.
    n = kind === 'willow' ? 46 : 74;
    for (i = 0; i < n; i++) {
      z = 1 - 2 * (i + .5) / n;
      a = i * 2.39996 + seed;
      r = Math.sqrt(1 - z * z) * (.9 + rnd(i + seed * 50) * .14);
      out.push([r * Math.cos(a), r * Math.sin(a), 0]);
    }
    if (kind === 'ball') for (i = 0; i < 26; i++) {
      z = 1 - 2 * (i + .5) / 26;
      a = i * 2.39996 + seed + 1;
      r = Math.sqrt(1 - z * z) * .46;
      out.push([r * Math.cos(a), r * Math.sin(a), 1]);
    }
    return out;
  }

  // Up over BLOOM, open for HOLD, down over FADE. Nothing else sets a light.
  function light(t) {
    if (t <= 0) return 0;
    if (t < BLOOM) return ease(t / BLOOM);
    return 1 - ease((t - BLOOM - HOLD) / FADE);
  }

  // A phone held upright has more sky, so they spread down it.
  function high(b, w, h) { return h * (h > w * 1.3 ? .06 + b[2] * 1.3 : b[2]); }

  function burst(c, b, i, t, w, h, ink) {
    var on = light(t);
    if (on <= 0) return;
    var kind = b[4], R = b[3] * Math.min(w * .3, h * .27), x = b[1] * w, y = high(b, w, h);
    var fall = kind === 'willow' ? .085 : .03, tail = Math.max(.4, t * (kind === 'willow' ? .8 : .62));
    function at(s, u) {
      var e = 1 - Math.exp(-1.7 * u);
      return [x + s[0] * R * e, y + s[1] * R * e + fall * R * u * u];
    }
    // the air lit round it, low and slow
    var glow = c.createRadialGradient(x, y, 0, x, y, R * 1.25);
    glow.addColorStop(0, ink[b[5]]);
    glow.addColorStop(1, none(ink[b[5]]));
    c.globalAlpha = .13 * on;
    c.fillStyle = glow;
    c.fillRect(x - R * 1.3, y - R * 1.3, R * 2.6, R * 2.6);
    c.lineCap = 'round';
    var fine = Math.max(1, R * .011);
    (b.sparks || (b.sparks = sparks(kind, i))).forEach(function (s) {
      var k, p, q = at(s, t), steps = 7;
      c.strokeStyle = c.fillStyle = ink[s[2] ? b[6] : b[5]];
      for (k = 1; k <= steps; k++) {
        p = at(s, Math.max(0, t - tail * k / steps));
        c.globalAlpha = on * .62 * (1 - (k - 1) / steps);
        c.lineWidth = fine * (1.5 - k * .13);
        c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(p[0], p[1]); c.stroke();
        q = p;
      }
      q = at(s, t);
      c.globalAlpha = on;
      c.beginPath(); c.arc(q[0], q[1], fine * (s[2] ? 1.1 : 1.4), 0, 7); c.fill();
    });
    c.globalAlpha = 1;
  }

  function rocket(c, b, t, w, h, ink) {
    // t runs from -RISE, leaving the roofs, to 0, where it opens.
    if (t < -RISE || t > .4) return;
    function at(u) {
      var k = Math.max(0, Math.min(1, 1 + u / RISE)), e = 1 - (1 - k) * (1 - k);
      return [b[1] * w + Math.sin(k * 3) * w * .006, h * .9 + (high(b, w, h) - h * .9) * e];
    }
    var on = ease((t + RISE) / .4) * (1 - ease(t / .4)), q = at(t), k, p;
    c.lineCap = 'round';
    c.strokeStyle = c.fillStyle = ink.gold;
    for (k = 1; k <= 7; k++) {
      p = at(t - k * .05);
      c.globalAlpha = on * .7 * (1 - k / 8);
      c.lineWidth = Math.max(1, h * .003);
      c.beginPath(); c.moveTo(q[0], q[1]); c.lineTo(p[0], p[1]); c.stroke();
      q = p;
    }
    c.globalAlpha = 1;
  }

  // The night, its stars, and the street's roofs along the foot, with a few
  // windows lit by people still up. Drawn once for each size of window.
  function roofs(c, w, h, ink) {
    var i, x, y, bw, bh, u = Math.max(26, Math.min(w, h) * .07), j, n;
    var g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, ink.bar); g.addColorStop(.55, ink.case); g.addColorStop(1, ink.sky);
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
    c.fillStyle = ink.steel;
    for (i = 0; i < 110; i++) {
      c.globalAlpha = .2 + rnd(i + 900) * .5;
      c.beginPath(); c.arc(rnd(i + 300) * w, rnd(i + 500) * h * .8, .5 + rnd(i + 700) * .8, 0, 7); c.fill();
    }
    c.globalAlpha = 1;
    for (i = 0, x = -u * .3; x < w; i++) {
      bw = u * (1.3 + rnd(i + 20) * 1.3);
      bh = u * (1.1 + rnd(i + 40) * 1.9);
      y = h - bh;
      c.fillStyle = ink.lcd;
      c.fillRect(x, y, bw + 1, bh);
      if (i % 3 === 0) { c.beginPath(); c.moveTo(x - u * .1, y + 1); c.lineTo(x + bw / 2, y - u * .6); c.lineTo(x + bw + u * .1, y + 1); c.fill(); }
      else if (i % 3 === 1) { c.fillRect(x + bw * .62, y - u * .42, u * .24, u * .45); }
      else { c.fillRect(x - u * .06, y - u * .1, bw + u * .12, u * .14); }
      n = Math.floor(bw / (u * .46));
      for (j = 0; j < n * 4; j++) {
        if (rnd(i * 31 + j + 60) > .3) continue;
        var wy = y + u * (.3 + Math.floor(j / n) * .62);
        if (wy > h - u * .3) continue;
        c.globalAlpha = .55 + rnd(i * 7 + j) * .35;
        c.fillStyle = rnd(i + j * 3 + 5) > .25 ? ink.gold : ink.cyan;
        c.fillRect(x + (bw - n * u * .46) / 2 + (j % n) * u * .46 + u * .13, wy, u * .2, u * .28);
      }
      c.globalAlpha = 1;
      x += bw;
    }
  }

  function yearInks() {
    var ink = {};
    INKS.forEach(function (n) { ink[n] = read('--cb-newyear-' + n); });
    return ink;
  }
  var newyear = {
    words: 'Happy New Year',
    // On the last day of the old year it is the next one that is wished.
    kicker: function () { var d = new Date(); return String(d.getFullYear() + (d.getMonth() === 11 ? 1 : 0)); },
    back: function (c, v) { roofs(c, v.w, v.h, yearInks()); },
    draw: function (c, t, v) {
      var ink = v.year || (v.year = yearInks());
      if (v.still) STILL.forEach(function (i) { burst(c, SKY[i], i, BLOOM + .2, v.w, v.h, ink); });
      else SKY.forEach(function (b, i) { rocket(c, b, t - b[0], v.w, v.h, ink); burst(c, b, i, t - b[0], v.w, v.h, ink); });
    }
  };

  /* ── WHAT THE OTHER HOLIDAYS ARE DRAWN WITH ──────────────────────────── */
  var inks = {}, paths = {};
  function read(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }
  // A declared ink, by its theme and its name there: I('kwanzaa-gold').
  function I(n) { return inks[n] || (inks[n] = toned(n) || read('--cb-' + n)); }
  /* In a low-stimulation mode every drawing ink is the mode's one line colour,
     and a face drawn on a pumpkin in the pumpkin's colour is no face. So there
     a picture is in four of the mode's own six instead: what is dark in it the
     ground, the sky behind it the plate, what is lit the ink, the rest of its
     parts the quiet ink, and everything else the line, as it was. */
  function toned(n) {
    if (!document.documentElement.hasAttribute('data-low')) return '';
    if (/-(line|eye|crater|bat|soil|black|clay-2|wall)$/.test(n)) return read('--low-g');
    if (/-(sky|dusk|evening|lcd)$/.test(n)) return read('--low-plate');
    if (/-(glow|flame|bone|blossom|sheet|moon|candle|candle-2|yellow|gold|gelt|steel|silver|white|matzo|fur|brass|bright|bloom)$/.test(n)) return read('--low-ink');
    if (/-(pink|magenta|teal|blue|red|green|shade|branch|leaf|rib|stem|flame-2|fruit|pie|apple|cranberry|dreidel-2|twine|husk|marigold-2|wood-2)$/.test(n)) return read('--low-quiet');
    return '';
  }
  function P(d) { return paths[d] || (paths[d] = new Path2D(d)); }
  function at(c, x, y, k, turn, fn) { c.save(); c.translate(x, y); if (turn) c.rotate(turn); c.scale(k, k); fn(c); c.restore(); }
  function fill(c, d, ink) { c.fillStyle = ink; c.fill(typeof d === 'string' ? P(d) : d, 'evenodd'); }
  function line(c, d, ink, w) { c.strokeStyle = ink; c.lineWidth = w; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(P(d)); }
  function oval(c, x, y, rx, ry, ink, turn) { c.fillStyle = ink; c.beginPath(); c.ellipse(x, y, rx, ry, turn || 0, 0, 7); c.fill(); }
  function box(c, x, y, w, h, ink) { c.fillStyle = ink; c.fillRect(x, y, w, h); }
  function glow(c, x, y, r, ink, a) {
    if (a <= 0) return;
    var g = c.createRadialGradient(x, y, 0, x, y, r), was = c.globalAlpha;
    g.addColorStop(0, ink); g.addColorStop(1, none(ink));
    c.globalAlpha = was * a;
    c.fillStyle = g;
    c.fillRect(x - r, y - r, 2 * r, 2 * r);
    c.globalAlpha = was;
  }
  function sky(c, v, stops, stars) {
    var g = c.createLinearGradient(0, 0, 0, v.h), i;
    stops.forEach(function (s) { g.addColorStop(s[0], s[1]); });
    c.fillStyle = g;
    c.fillRect(0, 0, v.w, v.h);
    if (!stars) return;
    for (i = 0; i < 90; i++) {
      c.globalAlpha = .2 + rnd(i + 900) * .45;
      oval(c, rnd(i + 300) * v.w, rnd(i + 500) * v.fl * .85, .5 + rnd(i + 700) * .8, .5 + rnd(i + 700) * .8, stars);
    }
    c.globalAlpha = 1;
  }
  function lit(t, when) { return ease((t - when) / LIGHTING); }
  /* A FLAME, its foot at x y and s high: on is how far it has come up. It sways
     slowly, and its light breathes by a tenth and no more. */
  function flame(c, x, y, s, on, t, seed, three) {
    if (on <= 0) return;
    var breathe = .95 + .05 * Math.sin(t * 1.9 + seed * 2.1), sway = Math.sin(t * 1.3 + seed * 1.7) * .07;
    glow(c, x, y - s * .5, s * 2.5, three[2], .34 * on * breathe);
    c.globalAlpha = on;
    at(c, x, y, s * (.55 + .45 * on), sway, function () {
      fill(c, 'M0-1C.34-.55.31 0 0 0-.31 0-.34-.55 0-1Z', three[0]);
      fill(c, 'M0-.56C.17-.34.15-.05 0-.05-.15-.05-.17-.34 0-.56Z', three[1]);
    });
    c.globalAlpha = 1;
  }
  // Something that falls or floats: where it is on its way, 0 to 1, or null.
  function trip(t, when, takes) { var p = (t - when) / takes; return p <= 0 || p >= 1 ? null : p; }
  function inOut(p) { return ease(p / .14) * (1 - ease((p - .8) / .2)); }
  function drift(c, t, v, n, seed, takes, fn) {
    for (var i = 0; i < n; i++) {
      var p = (t / takes + rnd(i + seed)) % 1, x = rnd(i + seed + 90) * v.w + Math.sin(p * 7 + i) * v.u * 3;
      // None is there to begin with: each comes in at the top.
      if (t / takes + rnd(i + seed) < 1 && !v.still && rnd(i + seed) > t / 2) continue;
      fn(x, -v.u * 4 + p * (v.h + v.u * 8), i, p);
    }
  }

  /* ── HALLOWEEN, in the Pumpkin Patch and Friendly Ghosts themes' inks ── */
  function gourd(c, x, base, R) {
    at(c, x, base, R, 0, function () {
      [[-.62, .4, .66], [.62, .4, .66], [-.34, .44, .76], [.34, .44, .76], [0, .42, .8]].forEach(function (o) {
        var g = c.createRadialGradient(o[0] - .08, -.95, .05, o[0], -.72, .85);
        g.addColorStop(0, I('pumpkin-orange')); g.addColorStop(1, I('pumpkin-rib'));
        oval(c, o[0], -.74, o[1], o[2], g);
        c.strokeStyle = I('pumpkin-line'); c.lineWidth = .035; c.stroke();
      });
      line(c, 'M0-1.46Q-.04-1.74.2-1.84', I('pumpkin-stem'), .15);
      line(c, 'M.06-1.5Q.5-1.9.7-1.6T.95-1.72', I('pumpkin-vine'), .04);
    });
  }
  var FACES = [
    ['M-.5-.86L-.32-1.16-.14-.86ZM.14-.86L.32-1.16.5-.86ZM-.07-.68L0-.82.07-.68Z', 'M-.58-.58Q0 .16.58-.58L.4-.47.28-.56.12-.3-.02-.44-.16-.3-.3-.54-.42-.47Z'],
    ['M-.32-1.12A.15.17 0 1 0-.32-.78.15.17 0 1 0-.32-1.12ZM.32-1.12A.15.17 0 1 0 .32-.78.15.17 0 1 0 .32-1.12Z', 'M0-.62A.17.2 0 1 0 0-.22.17.2 0 1 0 0-.62Z'],
    ['M-.5-.98Q-.32-1.2-.14-.98L-.18-.92Q-.32-1.06-.46-.92ZM.14-.98Q.32-1.2.5-.98L.46-.92Q.32-1.06.18-.92ZM-.07-.7L0-.82.07-.7Z', 'M-.5-.6Q0-.36.5-.6 .42-.16 0-.14-.42-.16-.5-.6ZM.1-.47V-.34H.22V-.5Z']
  ];
  function face(c, x, base, R, on, which, t) {
    if (on <= 0) return;
    var a = on * (.95 + .05 * Math.sin(t * 1.4 + x));
    glow(c, x, base - R * .7, R * 1.9, I('pumpkin-glow'), .3 * a);
    c.globalAlpha = a;
    at(c, x, base, R, 0, function () { fill(c, FACES[which][0], I('pumpkin-glow')); fill(c, FACES[which][1], I('pumpkin-glow')); });
    c.globalAlpha = 1;
  }
  function bat(c, x, y, k, flap) {
    at(c, x, y, k, 0, function () {
      c.scale(1, flap);
      var d = 'M0 3.2Q-1.2 2.8-1.6 1.6-3 .2-4.6 2-5.6.2-7.6 1.6-8.4-.4-11.4 1-10.6-3.4-7.4-5.6-4.6-4.6-3-2.4L-1.6-2.2-1.7-4.2-.6-3H.6L1.7-4.2 1.6-2.2 3-2.4Q4.6-4.6 7.4-5.6 10.6-3.4 11.4 1 8.4-.4 7.6 1.6 5.6.2 4.6 2 3 .2 1.6 1.6 1.2 2.8 0 3.2Z';
      fill(c, d, I('pumpkin-bat'));
      line(c, d, I('pumpkin-steel-2'), .35);
      oval(c, -.65, -1.6, .36, .42, I('pumpkin-glow')); oval(c, .65, -1.6, .36, .42, I('pumpkin-glow'));
    });
  }
  function ghost(c, x, y, k, wave) {
    at(c, x, y, k, 0, function () {
      if (wave != null) at(c, -7, -1, 1, wave, function () { fill(c, 'M1-1.6Q-5-3-5-7-2.6-7.6-1.6-4.4L1 2Z', I('ghosts-sheet')); });
      fill(c, 'M-8-4C-8-14 8-14 8-4L8 9Q6 12 4 9 2 6 0 9-2 12-4 9-6 6-8 9Z', I('ghosts-sheet'));
      c.globalAlpha *= .55;
      fill(c, 'M4-10C8-7 8-3 8 2L8 9Q6 12 4 9C6 4 6-4 4-10Z', I('ghosts-shade'));
      c.globalAlpha /= .55;
      oval(c, -2.8, -4.6, 1.2, 1.8, I('ghosts-eye')); oval(c, 2.8, -4.6, 1.2, 1.8, I('ghosts-eye'));
      oval(c, -2.4, -5.3, .4, .4, I('ghosts-sheet')); oval(c, 3.2, -5.3, .4, .4, I('ghosts-sheet'));
      oval(c, -5, -1.6, 1.3, 1.1, I('ghosts-cheek')); oval(c, 5, -1.6, 1.3, 1.1, I('ghosts-cheek'));
      line(c, 'M-1.6-1.4Q0 .4 1.6-1.4', I('ghosts-eye'), .7);
    });
  }
  function patch(v) {
    if (v.patch) return v.patch;
    var out = [], x, i = 0, R, room = v.sx0 - v.u * 3;
    for (x = v.u * 3; x < v.w + v.u * 4; i++) {
      R = v.u * (4.2 + rnd(i + 3) * 3.8);
      out.push([x + R * .5, v.fl + v.u * (.6 + rnd(i + 8) * .8), R, i % 3]);
      x += R * 2.15;
    }
    // Big ones either side of the sign, where a window has the room.
    if (room > v.u * 13) {
      R = Math.min(room * .4, (v.h - v.fl) * .46);
      out.push([room * .5, v.h - R * .25, R, 0], [v.w - room * .5, v.h - R * .25, R * .94, 2]);
    }
    return (v.patch = out);
  }
  var halloween = {
    words: 'Happy Halloween', kicker: function () { return 'From the pumpkin patch'; },
    back: function (c, v) { sky(c, v, [[0, I('pumpkin-bar')], [.45, I('pumpkin-sky')], [.8, I('pumpkin-dusk')], [1, I('pumpkin-dusk')]], I('pumpkin-steel')); },
    front: function (c, v) {
      var x, y = v.fl, u = v.u, i;
      for (x = -u; x < v.w + u * 6; x += u * 6) { box(c, x, y - u * 9, u * 1.1, u * 12, I('pumpkin-fence')); oval(c, x + u * .55, y - u * 9, u * .55, u * .5, I('pumpkin-fence')); }
      box(c, 0, y - u * 7.2, v.w, u * .8, I('pumpkin-fence')); box(c, 0, y - u * 3.6, v.w, u * .8, I('pumpkin-fence'));
      c.fillStyle = I('pumpkin-soil');
      c.beginPath(); c.moveTo(0, v.h); c.lineTo(0, y - u * .4);
      c.bezierCurveTo(v.w * .3, y - u * 2.6, v.w * .6, y + u * 1.6, v.w, y - u); c.lineTo(v.w, v.h); c.fill();
      for (i = 0, x = u; x < v.w; i++, x += u * 5.2) at(c, x, y + u * (.4 + rnd(i) * 1.2), u * (.34 + rnd(i + 5) * .16), 0, function () {
        line(c, 'M-9 2Q-3-3 2 1T12 0', I('pumpkin-vine'), .9);
        oval(c, -3, -3, 3, 2.7, I('pumpkin-leaf')); oval(c, 3, -3, 3, 2.7, I('pumpkin-leaf')); oval(c, 0, -5.6, 3.1, 2.9, I('pumpkin-leaf'));
        line(c, 'M0 0V-6M0-2L-3-3.4M0-2L3-3.4', I('pumpkin-vine'), .5);
      });
      patch(v).forEach(function (p) { gourd(c, p[0], p[1], p[2]); });
    },
    draw: function (c, t, v, front) {
      // The harvest moon comes up over four seconds, behind everything.
      var R = Math.min(v.w * .15, v.fl * .2), mx = v.w * .74, my = v.fl * .34 + (1 - ease(t / 4)) * v.fl * .62, i, p, x, y;
      glow(c, mx, my, R * 2.6, I('pumpkin-moon'), .3);
      oval(c, mx, my, R, R, I('pumpkin-moon'));
      c.globalAlpha = .35;
      [[.3, -.25, .2], [-.38, .22, .14], [.1, .46, .1], [-.2, -.5, .09], [.55, .25, .08]].forEach(function (o) { oval(c, mx + o[0] * R, my + o[1] * R, o[2] * R, o[2] * R, I('pumpkin-crater')); });
      c.globalAlpha = 1;
      // The bats go up out of the patch, behind the ghosts and the pumpkins.
      for (i = 0; i < 9; i++) {
        p = trip(t, 2.4 + i * .8, 5.4);
        if (p === null) continue;
        x = v.w * (.12 + .7 * rnd(i + 31)) + p * v.w * .24 * (i % 2 ? -1 : 1) + Math.sin(p * 5 + i) * v.u * 4;
        y = v.fl * (1 - p * 1.06);
        c.globalAlpha = inOut(p);
        bat(c, x, y, v.u * (.5 - p * .2) * (.8 + rnd(i) * .5), .72 + .28 * Math.sin(t * 6 + i));
        c.globalAlpha = 1;
      }
      [[.2, .5, 2, 1.1], [.45, .34, 2.8, 1.45], [.88, .68, 3.6, .9]].forEach(function (g, j) {
        c.globalAlpha = .96 * lit(t, g[2]);
        if (c.globalAlpha > 0) ghost(c, g[0] * v.w + Math.sin(t * .35 + j) * v.u * 1.6, g[1] * v.fl + Math.sin(t * .8 + j * 2) * v.u, v.u * g[3] * .62, j === 2 ? null : .12 + .16 * Math.sin(t * 1.6 + j));
        c.globalAlpha = 1;
      });
      front();
      patch(v).forEach(function (q, j) { face(c, q[0], q[1], q[2], lit(t, 2.2 + j * .5), q[3], t); });
    }
  };

  /* ── DÍA DE MUERTOS: an ofrenda under papel picado ───────────────────── */
  var MUERTOS = ['muertos-pink', 'muertos-orange', 'muertos-yellow', 'muertos-green', 'muertos-blue', 'muertos-purple'];
  var muFlame, picado;
  function banner() {
    // One sheet of cut paper, 10 by 12: a fringe, a flower, and the holes round it.
    if (picado) return picado;
    var d = 'M0 0H10V11L9 12 8 11 7 12 6 11 5 12 4 11 3 12 2 11 1 12 0 11Z', i, a;
    function hole(x, y, r) { return 'M' + (x - r).toFixed(2) + ' ' + y.toFixed(2) + 'a' + r + ' ' + r + ' 0 1 0 ' + 2 * r + ' 0a' + r + ' ' + r + ' 0 1 0 ' + -2 * r + ' 0Z'; }
    for (i = 0; i < 6; i++) { a = i * Math.PI / 3; d += hole(5 + 1.75 * Math.cos(a), 5.3 + 1.75 * Math.sin(a), .72); }
    d += hole(5, 5.3, .5);
    for (i = 0; i < 5; i++) d += hole(1.4 + i * 1.8, 1.3, .32) + hole(1.4 + i * 1.8, 9.7, .36);
    [[1.3, 3.2], [8.7, 3.2], [1.3, 7.6], [8.7, 7.6]].forEach(function (q) { d += 'M' + q[0] + ' ' + (q[1] - .8) + 'l.55.8-.55.8-.55-.8Z'; });
    return (picado = d);
  }
  function marigold(c, x, y, R) {
    var i, a;
    for (i = 0; i < 11; i++) { a = i * Math.PI * 2 / 11; oval(c, x + R * .66 * Math.cos(a), y + R * .66 * Math.sin(a), R * .34, R * .34, I('muertos-marigold-2')); }
    for (i = 0; i < 9; i++) { a = i * Math.PI * 2 / 9 + .3; oval(c, x + R * .42 * Math.cos(a), y + R * .42 * Math.sin(a), R * .32, R * .32, I('muertos-marigold')); }
    for (i = 0; i < 5; i++) { a = i * Math.PI * 2 / 5; oval(c, x + R * .17 * Math.cos(a), y + R * .17 * Math.sin(a), R * .2, R * .2, I('muertos-orange')); }
  }
  function calavera(c, x, y, R) {
    at(c, x, y, R, 0, function () {
      fill(c, 'M-1 0A1 1 0 1 1 1 0Q1 .5.6.62L.5 1.1H-.5L-.6.62Q-1 .5-1 0Z', I('muertos-bone'));
      [-1, 1].forEach(function (s) {
        oval(c, s * .42, -.05, .3, .31, I('muertos-line'));
        for (var p = 0; p < 6; p++) { var a = p * Math.PI / 3; oval(c, s * .42 + .16 * Math.cos(a), -.05 + .16 * Math.sin(a), .085, .085, I(s < 0 ? 'muertos-pink' : 'muertos-blue')); }
        oval(c, s * .42, -.05, .07, .07, I('muertos-yellow'));
        line(c, s < 0 ? 'M-.84.3q-.1.14.04.24' : 'M.84.3q.1.14-.04.24', I('muertos-green'), .06);
      });
      fill(c, 'M0 .2L-.1.42H.1Z', I('muertos-line'));
      line(c, 'M-.44.62Q0 .92.44.62', I('muertos-line'), .06);
      line(c, 'M-.26.64V.8M0 .7V.9M.26.64V.8', I('muertos-line'), .04);
      line(c, 'M0-.86V-.62M-.3-.78Q-.16-.56 0-.6.16-.56.3-.78', I('muertos-pink'), .06);
      oval(c, 0, -.48, .09, .09, I('muertos-orange')); oval(c, -.42, -.56, .05, .05, I('muertos-purple')); oval(c, .42, -.56, .05, .05, I('muertos-purple'));
    });
  }
  function altar(v) {
    if (v.altar) return v.altar;
    var m = Math.min(v.w * .86, v.fl * .98), th = Math.min(v.fl * .115, m * .15), out = { m: m, th: th, candles: [], tiers: [] }, j, i, W, y, n;
    for (j = 0; j < 3; j++) {
      W = m * [1, .7, .38][j]; y = v.fl - th * j;
      out.tiers.push([v.w / 2 - W / 2, y - th, W]);
      n = [6, 4, 2][j];
      for (i = 0; i < n; i++) out.candles.push([v.w / 2 - W * .43 + W * .86 * i / (n - 1), y - th, m * .028]);
    }
    return (v.altar = out);
  }
  var muertos = {
    words: 'Feliz D\u00eda de Muertos', kicker: function () { return 'Welcome home'; },
    back: function (c, v) {
      sky(c, v, [[0, I('muertos-bar')], [1, I('muertos-sky')]], I('muertos-steel'));
      var A = altar(v), m = A.m, i, a, cx = v.w / 2, R = m * .47, base = v.fl, x;
      glow(c, cx, v.fl * .62, m * .8, I('muertos-glow'), .2);
      // the arch of marigolds
      for (i = 0; i <= 26; i++) {
        a = Math.PI * i / 26;
        marigold(c, cx - R * 1.06 * Math.cos(a), base - A.th * .8 - Math.sin(a) * Math.min(m * .74, v.fl * .6), m * (.03 + rnd(i) * .008));
      }
      A.tiers.forEach(function (q, j) {
        var w = m * .05, n = Math.round(q[2] / w);
        box(c, q[0], q[1], q[2], A.th + 1, I(['muertos-purple', 'muertos-pink', 'muertos-blue'][j]));
        // its cloth's lace edge, hanging
        for (i = 0; i < n; i++) oval(c, q[0] + (i + .5) * q[2] / n, q[1] + A.th * .08, q[2] / n * .5, A.th * .24, I('muertos-bone'));
        for (i = 0; i < n; i++) oval(c, q[0] + (i + .5) * q[2] / n, q[1] + A.th * .18, q[2] / n * .13, A.th * .05, I(['muertos-purple', 'muertos-pink', 'muertos-blue'][j]));
        box(c, q[0] - m * .008, q[1] - A.th * .07, q[2] + m * .016, A.th * .1, I('muertos-bone'));
      });
      calavera(c, cx, A.tiers[2][1] - m * .1, m * .078);
      [[-.215, 1], [.215, 1], [-.36, 0], [.36, 0]].forEach(function (q) { calavera(c, cx + q[0] * m, A.tiers[q[1]][1] - m * .052, m * .04); });
      [[-.13, 2], [.13, 2], [-.27, 1], [.27, 1], [-.43, 0], [.43, 0], [-.3, 0], [.3, 0]].forEach(function (q) { marigold(c, cx + q[0] * m, A.tiers[q[1]][1] - m * .022, m * .026); });
      A.candles.forEach(function (q) { box(c, q[0] - q[2] * .36, q[1] - q[2] * 1.5, q[2] * .72, q[2] * 1.5, I('muertos-candle')); });
      // the ground, and a path of petals
      box(c, 0, v.fl, v.w, v.h - v.fl, I('muertos-line'));
      for (i = 0; i < 260; i++) {
        x = rnd(i + 40) * v.w; c.globalAlpha = .9;
        oval(c, x, v.fl + Math.pow(rnd(i + 340), 1.6) * (v.h - v.fl), v.u * .7, v.u * .36, I(i % 3 ? 'muertos-marigold' : 'muertos-marigold-2'), rnd(i) * 3);
      }
      c.globalAlpha = 1;
    },
    draw: function (c, t, v) {
      var A = altar(v), d = banner();
      muFlame = [I('muertos-flame'), I('muertos-orange'), I('muertos-glow')];
      A.candles.forEach(function (q, j) { flame(c, q[0], q[1] - q[2] * 1.5, q[2] * 1.7, lit(t, 2 + (A.candles.length - 1 - j) * .42), t, j, muFlame); });
      // two lines of papel picado come down from the top and hang, swaying
      [[.135, .105], [0, .13]].forEach(function (r, row) {
        var fh = v.fl * r[1], fw = fh * .83, y0 = v.fl * r[0] - (1 - ease((t - (1 - row) * .4) / 2)) * v.fl * .5, n = Math.ceil(v.w / (fw * 1.1)) + 1;
        c.strokeStyle = I('muertos-string'); c.lineWidth = Math.max(1, v.u * .14);
        function sag(x) { var s = v.w / 2, q = (x % s) / s; return y0 + 4 * q * (1 - q) * v.fl * .045; }
        c.beginPath(); for (var x = 0; x < v.w + 8; x += 8) c.lineTo(x, sag(x)); c.stroke();
        for (var i = 0; i < n; i++) {
          x = (i - (row % 2) * .5) * fw * 1.1;
          c.save();
          c.translate(x, sag(Math.max(0, x + fw / 2)));
          c.transform(1, 0, Math.sin(t * .9 + i * .8 + row) * .07, 1, 0, 0);
          c.scale(fw / 10, fh / 12);
          fill(c, d, I(MUERTOS[(i + row * 2) % 6]));
          c.restore();
        }
      });
      drift(c, t, v, 26, 1400, 13, function (x, y, i, p) { oval(c, x, y, v.u * .75, v.u * (.2 + .25 * Math.abs(Math.sin(p * 20 + i))), I(i % 2 ? 'muertos-marigold' : 'muertos-orange'), i + p * 6); });
    }
  };

  /* ── DIWALI: a rangoli that opens ring by ring, and rows of diyas ────── */
  function diyas(v) {
    if (v.diyas) return v.diyas;
    var out = [], k = Math.max(v.u * .62, 3.2), n = Math.max(5, Math.floor(v.w / (k * 17))), i;
    if (!(n % 2)) n--;
    for (i = 0; i < n; i++) out.push([v.w * (i + .5) / n - k * .8, v.fl, k, Math.abs(i - (n - 1) / 2)]);
    var room = v.sx0, y = v.fl + (v.h - v.fl) * .6;
    if (room > k * 34) [.27, .72].forEach(function (q, j) { out.push([room * q, y, k * 1.15, n / 2 + 2 - j], [v.w - room * (1 - q), y, k * 1.15, n / 2 + 1 + j]); });
    else if (room > k * 19) out.push([room * .5, y, k * 1.15, n / 2 + 1], [v.w - room * .5, y, k * 1.15, n / 2 + 1]);
    return (v.diyas = out);
  }
  function diya(c, x, base, k) {
    at(c, x, base, k, 0, function () {
      fill(c, 'M-6.6-4.6Q-5.4.6 0 .6T6.2-3.6L8.2-5.4 4.6-4.8Z', I('diwali-clay'));
      oval(c, 0, -4.5, 6.4, 1.3, I('diwali-clay-2'));
      line(c, 'M-4.6-2.4Q0-.4 4.4-2.4', I('diwali-yellow'), .35);
      [-2.8, 0, 2.8].forEach(function (d) { oval(c, d, -1.3 + Math.abs(d) * .12, .42, .42, I(d ? 'diwali-magenta' : 'diwali-teal')); });
    });
  }
  // [how many, how far out, half its length, half its width, ink, second ink]
  var RINGS = [
    [1, 0, .07, .07, 'diwali-yellow'], [8, .14, .09, .045, 'diwali-magenta'], [8, .24, .035, .035, 'diwali-yellow'],
    [12, .36, .1, .05, 'diwali-teal', 'diwali-purple'], [12, .47, .032, .032, 'diwali-orange'], [16, .6, .115, .055, 'diwali-magenta', 'diwali-orange'],
    [16, .73, .03, .03, 'diwali-yellow'], [16, .84, .09, .07, 'diwali-purple', 'diwali-teal'], [32, .975, .024, .024, 'diwali-yellow', 'diwali-orange']
  ];
  var diwali = {
    words: 'Happy Diwali', kicker: function () { return 'Festival of lights'; },
    back: function (c, v) {
      sky(c, v, [[0, I('diwali-bar')], [1, I('diwali-sky')]], I('diwali-steel'));
      var s = v.w < 560 ? 2 : 4, W = v.w / s, k = Math.max(3.4, v.u * .8), i, j, x, y, n = Math.ceil(W / (k * 1.5));
      for (i = 0; i < s; i++) {
        for (j = 0; j <= n; j++) {
          x = (i + j / n) * W; y = k + Math.sin(Math.PI * j / n) * v.fl * .085;
          if (j % 3 === 1) at(c, x, y, k * .3, 0, function () { fill(c, 'M0 0Q4.4 6 0 15-4.4 6 0 0Z', I('diwali-leaf')); });
          oval(c, x, y, k, k, I(j % 2 ? 'diwali-orange' : 'diwali-yellow'));
          oval(c, x, y, k * .5, k * .5, I(j % 2 ? 'diwali-yellow' : 'diwali-orange'));
        }
        for (j = 0; j < 5; j++) oval(c, i * W, k * (1 + j * 1.9), k * 1.05, k * 1.05, I(j % 2 ? 'diwali-orange' : 'diwali-yellow'));
      }
      box(c, 0, v.fl, v.w, v.h - v.fl, I('diwali-lcd'));
      diyas(v).forEach(function (d) { diya(c, d[0], d[1], d[2]); });
    },
    draw: function (c, t, v) {
      var R = Math.min(v.w * .4, v.fl * .34), x = v.w / 2, y = v.fl * .5, three = [I('diwali-flame'), I('diwali-flame-2'), I('diwali-glow')];
      glow(c, x, y, R * 1.7, I('diwali-glow'), .16 * ease(t / 4));
      RINGS.forEach(function (r, j) {
        var on = ease((t - 1 - j * .55) / 1.5), i, a;
        if (on <= 0) return;
        c.globalAlpha = on;
        for (i = 0; i < r[0]; i++) {
          a = (i + (j % 2 ? 0 : .5)) * 2 * Math.PI / r[0] - Math.PI / 2;
          oval(c, x + R * r[1] * (.7 + .3 * on) * Math.cos(a), y + R * r[1] * (.7 + .3 * on) * Math.sin(a), R * r[2], R * r[3], I(i % 2 && r[5] ? r[5] : r[4]), a);
          if (r[2] > .08) oval(c, x + R * r[1] * (.7 + .3 * on) * Math.cos(a), y + R * r[1] * (.7 + .3 * on) * Math.sin(a), R * r[2] * .45, R * r[3] * .4, I('diwali-glow'), a);
        }
        c.globalAlpha = 1;
      });
      // lanterns either side, turning a little on their cords
      (v.w < 560 ? [[.13, .17, .7], [.87, .17, .7]] : [[.1, .3, 1.15], [.9, .3, 1.15], [.23, .2, .8], [.77, .2, .8]]).forEach(function (l, j) {
        var k = v.u * l[2], on = .35 + .65 * lit(t, 1.4 + j * .5);
        at(c, l[0] * v.w, 0, 1, Math.sin(t * .8 + j) * .025, function () {
          line(c, 'M0 0V' + Math.round(l[1] * v.fl), I('diwali-yellow'), Math.max(1, k * .12));
          glow(c, 0, l[1] * v.fl + 6 * k, 15 * k, I('diwali-glow'), .34 * on);
          at(c, 0, l[1] * v.fl, k, 0, function () {
            fill(c, 'M0 0L5 3.6V8.4L0 12-5 8.4V3.6Z', I('diwali-lantern'));
            c.globalAlpha = .75 * on; fill(c, 'M0 1.6L3.4 4.4V7.6L0 10.4-3.4 7.6V4.4Z', I('diwali-flame')); c.globalAlpha = 1;
            line(c, 'M0 0L5 3.6V8.4L0 12-5 8.4V3.6ZM0 0V12M-5 3.6L5 8.4M5 3.6L-5 8.4', I('diwali-yellow'), .25);
            line(c, 'M-3 10L-3.6 16M-1 11.6L-1.3 17.6M1 11.6L1.3 17.6M3 10L3.6 16', I('diwali-magenta'), .5);
          });
        });
      });
      diyas(v).forEach(function (d, j) { flame(c, d[0] + d[2] * 6.9, d[1] - d[2] * 5, d[2] * 7.5, lit(t, 2 + d[3] * .55), t, j, three); });
    }
  };

  /* ── THANKSGIVING: the harvest, at the end of the afternoon. NOBODY IS
     DRAWN: for many Indigenous people the day in the United States is a
     National Day of Mourning. ────────────────────────────────────────── */
  var LEAVES = ['thanks-leaf', 'thanks-squash', 'thanks-corn', 'thanks-cranberry', 'thanks-gourd'];
  function leaf(c, x, y, k, turn, i) {
    at(c, x, y, k, turn, function () {
      fill(c, 'M0 1L.9.2 4 .9 3.2-.9 6-2.4 4.3-3 4.8-4.8 2.6-4.2 1.7-4.9 1.9-7.4.9-6.6 0-9-.9-6.6-1.9-7.4-1.7-4.9-2.6-4.2-4.8-4.8-4.3-3-6-2.4-3.2-.9-4 .9-.9.2Z', I(LEAVES[i % 5]));
      line(c, 'M0 3.4V-6.6M0-.6L3.6-2.8M0-.6L-3.6-2.8', I('thanks-twine'), .4);
    });
  }
  function wheat(c, x, base, k, lean) {
    at(c, x, base, k, lean, function () {
      line(c, 'M0 0V-20', I('thanks-twine'), .7);
      for (var j = 0; j < 6; j++) { oval(c, -1.3, -12 - j * 2, .95, 1.9, I('thanks-wheat'), -.45); oval(c, 1.3, -12 - j * 2, .95, 1.9, I('thanks-wheat'), .45); }
      oval(c, 0, -24.6, .9, 2, I('thanks-wheat'));
    });
  }
  function sheaf(c, x, base, k) {
    for (var i = 0; i < 9; i++) line(c, 'M' + (x + (i - 4) * k * .35).toFixed(1) + ' ' + (base - 7 * k).toFixed(1) + 'L' + (x + (i - 4) * k * 1.1).toFixed(1) + ' ' + base.toFixed(1), I('thanks-wheat'), k * .6);
    for (i = 0; i < 9; i++) wheat(c, x + (i - 4) * k * .35, base - 6.5 * k, k * (.86 - Math.abs(i - 4) * .02), (i - 4) * .1);
    at(c, x, base - 7 * k, k, 0, function () { box(c, -2.6, -.9, 5.2, 1.8, I('thanks-apple')); fill(c, 'M0 0Q-3.6-2.6-3.4.2T0 .4Q3.6 3 3.4.2T0 0Z', I('thanks-cranberry')); });
  }
  function squash(c, x, base, k, ink, tall) {
    at(c, x, base, k, 0, function () {
      [-3.4, 3.4, -1.8, 1.8, 0].forEach(function (d) { oval(c, d, -4 * tall, 3, 4 * tall, ink); c.strokeStyle = I('thanks-steel-2'); c.lineWidth = .25; c.stroke(); });
      line(c, 'M0' + -8 * tall + 'q-.3-2 1.4-2.8', I('thanks-twine'), 1);
    });
  }
  function corncob(c, x, base, k, turn, cob, husk) {
    at(c, x, base, k, turn, function () {
      oval(c, 0, -8, 2.5, 7, I(cob));
      c.globalAlpha = .45;
      line(c, 'M-2-11H2M-2.4-9H2.4M-2.4-7H2.4M-2.2-5H2.2M-1.6-13H1.6M-1-15V-3M1-15V-3', I(husk), .3);
      c.globalAlpha = 1;
      fill(c, 'M0 0Q-5.4-3-4.2-10-2.4-5 0 0 2.4-5 4.2-10 5.4-3 0 0Z', I(husk));
    });
  }
  function apple(c, x, base, k) {
    at(c, x, base, k, 0, function () {
      oval(c, -1.2, -3.5, 2.8, 3.5, I('thanks-apple')); oval(c, 1.2, -3.5, 2.8, 3.5, I('thanks-apple'));
      line(c, 'M0-6.4L.6-8.4', I('thanks-twine'), .6); oval(c, 2, -8.2, 1.7, .8, I('thanks-gourd'), -.3);
    });
  }
  function pie(c, x, base, k) {
    at(c, x, base, k, 0, function () {
      fill(c, 'M-12-4L-9.6 0H9.6L12-4Z', I('thanks-twine'));
      oval(c, 0, -4, 12.6, 3.4, I('thanks-crust')); oval(c, 0, -4.2, 10.6, 2.5, I('thanks-pie'));
      for (var i = 0; i < 18; i++) { var a = i * Math.PI / 9; oval(c, 11.6 * Math.cos(a), -4 + 3 * Math.sin(a), 1.1, .7, I('thanks-crust')); }
      oval(c, 0, -4.8, 2.2, .9, I('thanks-lcd')); oval(c, .3, -5.4, 1.2, .6, I('thanks-lcd'));
    });
  }
  var thanksgiving = {
    words: 'Happy Thanksgiving', kicker: function () { return 'Grateful for you'; },
    back: function (c, v) {
      var u = v.u, i, x, y = v.fl, sunx = v.w * .7, suny = v.fl * .5, k;
      sky(c, v, [[0, I('thanks-lcd')], [.62, I('thanks-evening')], [1, I('thanks-evening')]]);
      glow(c, sunx, suny, v.fl * .85, I('thanks-corn'), .5);
      oval(c, sunx, suny, v.fl * .1, v.fl * .1, I('thanks-lcd'));
      // far hills, then the wheat standing in its rows
      [[.66, 'thanks-husk', .5, 1], [.72, 'thanks-gourd', .45, 2.3], [.79, 'thanks-wheat', .75, 3.7]].forEach(function (q) {
        c.globalAlpha = q[2]; c.fillStyle = I(q[1]);
        c.beginPath(); c.moveTo(0, y);
        for (x = 0; x < v.w + 10; x += 10) c.lineTo(x, v.fl * (q[0] + .035 * Math.sin(x / v.w * 5 + q[3] * 2)));
        c.lineTo(v.w, y); c.fill();
      });
      c.globalAlpha = .8;
      for (i = 0; i < v.w / (u * 1.5); i++) wheat(c, i * u * 1.5, y, u * (.5 + rnd(i) * .14), (rnd(i + 9) - .5) * .2);
      c.globalAlpha = 1;
      // the table and what is on it
      box(c, 0, y, v.w, v.h - y, I('thanks-crust'));
      box(c, 0, y, v.w, u * .9, I('thanks-twine'));
      for (i = 1; i < 5; i++) { c.globalAlpha = .4; box(c, 0, y + (v.h - y) * i / 4.4, v.w, 1.5, I('thanks-twine')); c.globalAlpha = 1; }
      k = v.w < 560 ? v.w / 104 : Math.min(v.w / 150, v.fl / 62);
      y += u * .5;
      x = v.w / 2;
      i = v.w < 560 ? 42 : 58;
      sheaf(c, x - i * k, y, k * 1.15); sheaf(c, x + i * k, y, k * 1.15);
      squash(c, x - 38 * k, y, k * 2, I('thanks-squash'), .95); squash(c, x + 39 * k, y, k * 1.7, I('thanks-gourd'), 1.15);
      corncob(c, x - 22 * k, y, k * 1.5, -.24, 'thanks-corn', 'thanks-husk'); corncob(c, x - 17 * k, y, k * 1.5, .2, 'thanks-wheat', 'thanks-husk');
      pie(c, x + 3 * k, y, k * 1.1);
      apple(c, x + 21 * k, y, k * 1.1); apple(c, x + 27 * k, y, k); apple(c, x + 24 * k, y - 6 * k, k * .95);
      for (i = 0; i < 9; i++) oval(c, x - 14 * k + (i % 5) * 2 * k, y - k - Math.floor(i / 5) * 1.8 * k, 1.1 * k, 1.1 * k, I('thanks-cranberry'));
      if (v.w / k > 170) { squash(c, x - 78 * k, y, k * 1.5, I('thanks-gourd'), 1.1); squash(c, x + 79 * k, y, k * 1.9, I('thanks-squash'), .9); corncob(c, x + 92 * k, y, k * 1.4, .15, 'thanks-corn', 'thanks-husk'); corncob(c, x - 92 * k, y, k * 1.4, -.15, 'thanks-corn', 'thanks-husk'); }
      // a garland of leaves along the top
      for (i = 0, x = 0; x < v.w + u * 3; i++, x += u * 2.7) leaf(c, x, u * (1.6 + rnd(i + 2) * 1.8) + Math.sin(x / v.w * Math.PI * 3) * u * .8, u * (.42 + rnd(i) * .16), Math.PI + (rnd(i + 4) - .5) * 1.4, i);
    },
    draw: function (c, t, v) {
      drift(c, t, v, 20, 1500, 12, function (x, y, i, p) { leaf(c, x, y, v.u * (.36 + rnd(i) * .2), i + Math.sin(p * 9 + i) * .9, i); });
    }
  };

  /* ── HANUKKAH: the hanukkiah, with the candles of the night ──────────── */
  var NIGHTS = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth'];
  function magen(c, ink, w) {
    line(c, 'M0-1L.866.5H-.866ZM0 1L.866-.5H-.866Z', ink, w);
  }
  function branches(v) {
    var k = Math.min(v.fl * .66 / 27, v.w * .9 / 27), x = v.w / 2, base = v.fl - v.u * .4, out = { k: k, x: x, base: base, at: [] }, j;
    for (j = -4; j <= 4; j++) if (j) out.at.push([x + j * 2.9 * k, base - 20 * k]);
    return out;
  }
  function dreidel(c, x, base, k, turn, letter) {
    at(c, x, base, k, turn, function () {
      box(c, -.7, -14.4, 1.4, 4, I('hanukkah-silver'));
      fill(c, 'M-4.4-11H2V-4.4L-.6 0-4.4-4.4Z', I('hanukkah-dreidel'));
      fill(c, 'M2-11L4.6-12V-5.4L-.6 0 2-4.4Z', I('hanukkah-dreidel-2'));
      fill(c, 'M-4.4-11L-1.8-12H4.6L2-11Z', I('hanukkah-candle'));
      c.fillStyle = I('hanukkah-gelt'); c.font = '700 5.4px serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
      c.fillText(letter, -1.2, -7.4);
    });
  }
  function gelt(c, x, y, k) { oval(c, x, y + k * .5, 4 * k, 1.8 * k, I('hanukkah-gelt-2')); oval(c, x, y, 4 * k, 1.8 * k, I('hanukkah-gelt')); c.strokeStyle = I('hanukkah-gelt-2'); c.lineWidth = .3 * k; c.beginPath(); c.ellipse(x, y, 2.9 * k, 1.2 * k, 0, 0, 7); c.stroke(); }
  var hanukkah = {
    words: 'Happy Hanukkah', kicker: function (n) { return 'The ' + NIGHTS[Math.min(n, 8) - 1] + ' night'; },
    back: function (c, v) {
      sky(c, v, [[0, I('hanukkah-bar')], [1, I('hanukkah-sky')]], I('hanukkah-steel'));
      var b = branches(v), k = b.k, x = b.x, base = b.base, j, r, n = Math.min(v.n, 8), side, i;
      glow(c, x, base - 20 * k, 22 * k, I('hanukkah-glow'), .14);
      box(c, 0, v.fl, v.w, v.h - v.fl, I('hanukkah-lcd')); box(c, 0, v.fl, v.w, v.u * .5, I('hanukkah-silver-2'));
      // foot, stem and arms, each arm with its line of light
      at(c, x, base, k, 0, function () {
        fill(c, 'M-7 0Q-6-2.4-2.4-3L-1-5H1L2.4-3Q6-2.4 7 0Z', I('hanukkah-silver-2')); line(c, 'M-5.6-1.2Q-3-2.4-1.4-3.4', I('hanukkah-silver'), .3);
        for (j = 4; j >= 1; j--) { r = j * 2.9; c.lineCap = 'round'; [['hanukkah-silver-2', 1], ['hanukkah-silver', .55]].forEach(function (q) { c.strokeStyle = I(q[0]); c.lineWidth = q[1]; c.beginPath(); c.moveTo(-r, -19); c.lineTo(-r, -17.4); c.ellipse(0, -17.4, r, r * .95, 0, Math.PI, 0, true); c.lineTo(r, -19); c.stroke(); }); }
        box(c, -.75, -23, 1.5, 19, I('hanukkah-silver-2')); box(c, -.45, -23, .7, 19, I('hanukkah-silver'));
        [-17.4 + 2.75, -17.4 + 5.5, -17.4 + 8.27, -17.4 + 11.02].forEach(function (y) { oval(c, 0, y, 1.25, .85, I('hanukkah-silver')); });
        at(c, 0, -19, 1.2, 0, function () { oval(c, 0, 0, 1.3, 1.3, I('hanukkah-bar')); magen(c, I('hanukkah-silver'), .16); });
        fill(c, 'M-1.5-24H1.5L1-22.6H-1Z', I('hanukkah-silver'));
        box(c, -.6, -28.4, 1.2, 4.6, I('hanukkah-candle-2'));
      });
      b.at.forEach(function (q, i) {
        at(c, q[0], q[1], k, 0, function () {
          fill(c, 'M-1.3-.2H1.3L.8 1.2H-.8Z', I('hanukkah-silver'));
          // Set in from the right, so night n is the n on the right.
          if (i >= 8 - n) box(c, -.55, -4.6, 1.1, 4.5, I(i % 2 ? 'hanukkah-candle' : 'hanukkah-candle-2'));
        });
      });
      side = Math.min(v.w / 2 - 15 * k, v.w * .3);
      if (side > 6 * k) {
        dreidel(c, x - 17.5 * k, v.fl, k * .62, -.16, '\u05E0'); gelt(c, x + 17 * k, v.fl - .6 * k, k * .7); gelt(c, x + 19.4 * k, v.fl - .2 * k, k * .7); gelt(c, x + 18 * k, v.fl - 1.7 * k, k * .7);
        if (side > 13 * k) { dreidel(c, x + 25 * k, v.fl, k * .5, .2, '\u05D2'); dreidel(c, x - 25 * k, v.fl, k * .5, .1, '\u05E9'); gelt(c, x - 21.5 * k, v.fl - .3 * k, k * .6); }
      } else {
        dreidel(c, x - 10.5 * k, v.fl, k * .5, -.16, '\u05E0'); gelt(c, x + 10 * k, v.fl - .4 * k, k * .55); gelt(c, x + 11.6 * k, v.fl - .9 * k, k * .55);
      }
    },
    draw: function (c, t, v) {
      var b = branches(v), k = b.k, n = Math.min(v.n, 8), three = [I('hanukkah-flame'), I('hanukkah-flame-2'), I('hanukkah-glow')], i, p;
      for (i = 0; i < 11; i++) {
        p = v.still ? .15 + rnd(i) * .6 : trip(t, .6 + i * .85, 8);
        if (p === null) continue;
        c.globalAlpha = .55 * inOut(p);
        at(c, v.w * (i % 2 ? .7 : .03) + v.w * .27 * ((i * .618) % 1), v.fl * (1 - p * .95), v.u * (1.4 + rnd(i + 7) * 1.6), 0, function () { magen(c, I('hanukkah-steel-2'), .13); });
        c.globalAlpha = 1;
      }
      flame(c, b.x, b.base - 28.4 * k, 2.9 * k, lit(t, 1.2), t, 9, three);
      b.at.forEach(function (q, j) { var m = j - (8 - n); if (m >= 0) flame(c, q[0], q[1] - 4.6 * k, 2.7 * k, lit(t, 2.5 + m * .6), t, j, three); });
    }
  };

  /* ── CHRISTMAS: a tree in the snow, its lights coming on from the foot ─ */
  var LAMPS = ['christmas-red', 'christmas-gold', 'christmas-blue', 'christmas-green', 'christmas-pink'];
  function fir(c, x, base, k, rows) {
    at(c, x, base, k, 0, function () {
      box(c, -1.1, -3, 2.2, 3.2, I('christmas-trunk'));
      for (var j = 0; j < rows; j++) {
        var y = -2.4 - j * 17 / rows, half = 8.6 * (1 - j / (rows + .6)), rise = 17 / rows * 1.75, n = 7, d = 'M0 ' + (y - rise).toFixed(2), i;
        d += 'Q' + (half * .45).toFixed(2) + ' ' + (y - rise * .35).toFixed(2) + ' ' + half.toFixed(2) + ' ' + y.toFixed(2);
        for (i = 1; i <= n; i++) d += 'q' + (-half / n).toFixed(2) + ' ' + (.9).toFixed(2) + ' ' + (-2 * half / n).toFixed(2) + ' 0';
        d += 'Q' + (-half * .45).toFixed(2) + ' ' + (y - rise * .35).toFixed(2) + ' 0 ' + (y - rise).toFixed(2) + 'Z';
        fill(c, d, I(j % 2 ? 'christmas-tree-2' : 'christmas-tree'));
      }
    });
  }
  function gift(c, x, base, k, ink, ribbon) {
    at(c, x, base, k, 0, function () {
      box(c, -4, -6.4, 8, 6.4, I(ink)); box(c, -4.5, -7.8, 9, 2, I(ink));
      box(c, -.6, -7.8, 1.2, 7.8, I(ribbon));
      c.globalAlpha = .25; box(c, -4, -5.8, 8, .5, I('christmas-lcd')); c.globalAlpha = 1;
      fill(c, 'M0-7.8C-1.4-11.4-4.6-10.6-3.4-8.6-2.8-7.7-1.2-7.6 0-7.8 1.4-11.4 4.6-10.6 3.4-8.6 2.8-7.7 1.2-7.6 0-7.8Z', I(ribbon));
    });
  }
  function treeOf(v) {
    if (v.tree) return v.tree;
    var k = Math.min(v.fl * .74 / 23, v.w * .92 / 18), out = { k: k, x: v.w / 2, base: v.fl + v.u * .6, lamps: [] }, r, i, n, y, half;
    for (r = 0; r < 8; r++) {
      y = -3.2 - r * 2.05; half = 7.2 * (1 - r / 8.6); n = Math.max(1, 7 - r);
      for (i = 0; i < n; i++) out.lamps.push([(n === 1 ? 0 : -half + 2 * half * i / (n - 1)) * .92, y + (n === 1 ? 0 : 1.1 * (1 - Math.pow(2 * i / (n - 1) - 1, 2))) * .9, (r * 2 + i) % 5]);
    }
    return (v.tree = out);
  }
  function snowfall(c, v, t, n, seed, takes, size) {
    drift(c, t, v, n, seed, takes, function (x, y, i) { c.globalAlpha = .8; oval(c, x, y, size * (.6 + rnd(i) * .7), size * (.6 + rnd(i) * .7), I('christmas-snow')); c.globalAlpha = 1; });
  }
  var christmas = {
    words: 'Merry Christmas', kicker: function () { return 'With love from the street'; },
    back: function (c, v) {
      var u = v.u, x, i, T = treeOf(v);
      sky(c, v, [[0, I('christmas-bar')], [1, I('christmas-sky')]], I('christmas-snow'));
      function bank(y, a, f, ink, al) { c.globalAlpha = al; c.fillStyle = ink; c.beginPath(); c.moveTo(0, v.h); for (x = 0; x < v.w + 8; x += 8) c.lineTo(x, y + Math.sin(x / v.w * f + a) * u * 1.6); c.lineTo(v.w, v.h); c.fill(); c.globalAlpha = 1; }
      bank(v.fl - u * 7, 1, 7, I('christmas-steel-2'), .35);
      for (i = 0; i < 12; i++) { x = v.w * (i + .5) / 12 + (rnd(i) - .5) * u * 6; c.globalAlpha = .7; fir(c, x, v.fl - u * (4 + rnd(i + 3) * 2), u * (.5 + rnd(i + 6) * .35), 4); c.globalAlpha = 1; }
      bank(v.fl, 3, 5, I('christmas-snow'), 1);
      fir(c, T.x, T.base, T.k, 7);
      // the wire along the top
      c.strokeStyle = I('christmas-wire'); c.lineWidth = Math.max(1.5, u * .18); c.beginPath();
      for (x = 0; x < v.w + 6; x += 6) c.lineTo(x, wire(v, x)); c.stroke();
    },
    // The gifts, in front of the tree's lowest lights.
    front: function (c, v) {
      var T = treeOf(v), u = v.u, s = T.k * .62;
      gift(c, T.x - 7.4 * T.k, T.base + u * .6, s, 'christmas-red', 'christmas-gold'); gift(c, T.x - 3.4 * T.k, T.base + u * 1.2, s * .7, 'christmas-blue', 'christmas-snow');
      gift(c, T.x + 6.6 * T.k, T.base + u * .6, s * .95, 'christmas-pink', 'christmas-snow'); gift(c, T.x + 2.8 * T.k, T.base + u * 1.2, s * .62, 'christmas-gold', 'christmas-red');
    },
    draw: function (c, t, v, front) {
      var T = treeOf(v), n = Math.round(v.w / (v.u * 5)), i, x, on, last = 1 + T.lamps.length * .15;
      function lamp(x, y, r, ink, on, j) {
        var b = .95 + .05 * Math.sin(t * 1.5 + j);
        glow(c, x, y, r * 4.4, I(ink), .5 * on * b);
        c.globalAlpha = .3 + .7 * on * b; oval(c, x, y, r, r * 1.15, I(ink)); c.globalAlpha = 1;
      }
      snowfall(c, v, t, 60, 1700, 15, v.u * .2);
      for (i = 0; i < n; i++) { x = v.w * (i + .5) / n; lamp(x, wire(v, x) + v.u * .8, v.u * .62, LAMPS[i % 5], lit(t, .6 + i * .09), i); }
      T.lamps.forEach(function (q, j) { lamp(T.x + q[0] * T.k, T.base + q[1] * T.k, T.k * .36, LAMPS[q[2]], lit(t, 1.4 + j * .15), j); });
      front();
      on = lit(t, last + .8);
      glow(c, T.x, T.base - 22 * T.k, T.k * 8, I('christmas-gold'), .55 * on);
      c.globalAlpha = .35 + .65 * on;
      at(c, T.x, T.base - 22 * T.k, T.k * 1.7, 0, function () { fill(c, 'M0-1L.24-.32.95-.31.38.12.59.81 0 .4-.59.81-.38.12-.95-.31-.24-.32Z', I('christmas-gold')); });
      c.globalAlpha = 1;
      snowfall(c, v, t, 46, 1900, 9, v.u * .36);
    }
  };
  function wire(v, x) { var s = v.w / (v.w < 560 ? 2 : 4), q = (x % s) / s; return v.u * .6 + 4 * q * (1 - q) * v.fl * .06; }

  /* ── KWANZAA: the kinara on its mkeka, with the candles of the day ───── */
  var SEVEN = [['Umoja', 'Unity'], ['Kujichagulia', 'Self-determination'], ['Ujima', 'Collective work and responsibility'], ['Ujamaa', 'Cooperative economics'], ['Nia', 'Purpose'], ['Kuumba', 'Creativity'], ['Imani', 'Faith']];
  // The day each candle is first lit, by its place from the left.
  var DAY = [1, 3, 5, 0, 6, 4, 2];
  function kinaraOf(v) { var k = Math.min(v.fl * .66 / 21, v.w * .92 / 30); return { k: k, x: v.w / 2, base: v.fl + k * .4 }; }
  function candle(j) { return 9 + (3 - Math.abs(j - 3)) * 1.1; }
  function cupOf(c, x, base, k) {
    at(c, x, base, k, 0, function () {
      fill(c, 'M-4-12Q-4.4-5.4-.8-4.8V-1.6Q-3-1.4-3.2 0H3.2Q3-1.4.8-1.6V-4.8Q4.4-5.4 4-12Z', I('kwanzaa-gold')); oval(c, 0, -12, 4, 1, I('kwanzaa-wood-2'));
      line(c, 'M-3.4-9.4H3.4M-3.2-8.2L-1.6-9.4 0-8.2 1.6-9.4 3.2-8.2', I('kwanzaa-wood-2'), .4);
    });
  }
  function ear(c, x, base, k, turn) {
    at(c, x, base, k, turn, function () {
      oval(c, 0, -8, 2.4, 6.6, I('kwanzaa-corn')); c.globalAlpha = .5; line(c, 'M-2-11H2M-2.3-9H2.3M-2.3-7H2.3M-2-5H2M-1.5-13H1.5M0-14V-3', I('kwanzaa-husk'), .3); c.globalAlpha = 1;
      fill(c, 'M0 0Q-5.4-3-4.2-9-2.4-5 0 0 2.4-5 4.2-9 5.4-3 0 0Z', I('kwanzaa-husk'));
    });
  }
  function fruit(c, x, base, r, ink) { oval(c, x, base - r, r, r, I(ink)); c.globalAlpha = .3; oval(c, x - r * .3, base - r * 1.35, r * .28, r * .2, I('kwanzaa-steel')); c.globalAlpha = 1; line(c, 'M' + x.toFixed(1) + ' ' + (base - 2 * r).toFixed(1) + 'l' + (r * .15).toFixed(1) + ' ' + (-r * .35).toFixed(1), I('kwanzaa-wood'), Math.max(1, r * .16)); }
  var kwanzaa = {
    words: 'Happy Kwanzaa', kicker: function (n) { var p = SEVEN[Math.min(n, 7) - 1]; return p[0] + ' \u00b7 ' + p[1]; },
    back: function (c, v) {
      var K = kinaraOf(v), k = K.k, x = K.x, base = K.base, y, i, j, bh, bw = Math.max(9, v.u * 1.5), q, far;
      sky(c, v, [[0, I('kwanzaa-bar')], [.75, I('kwanzaa-sky')], [1, I('kwanzaa-sky')]], I('kwanzaa-steel'));
      glow(c, x, base - 12 * k, 26 * k, I('kwanzaa-glow'), .17);
      // the mkeka, woven: red, black and green, over and under its gold
      box(c, 0, v.fl, v.w, v.h - v.fl, I('kwanzaa-black'));
      bh = bw * .8;
      // Faint in a low-stimulation mode, where its squares would be the loudest thing on the screen.
      if (document.documentElement.hasAttribute('data-low')) c.globalAlpha = .18;
      for (y = v.fl, j = 0; y < v.h; y += bh, j++) for (i = 0; i * bw < v.w + bw; i++) {
        q = Math.floor(j / 2) % 3;
        box(c, i * bw, y, bw, bh - 1, I((i + j) % 2 ? ['kwanzaa-red', 'kwanzaa-black', 'kwanzaa-green'][q] : q === 1 ? 'kwanzaa-wood-2' : 'kwanzaa-black'));
      }
      c.globalAlpha = 1;
      box(c, 0, v.fl, v.w, Math.max(2, v.u * .4), I('kwanzaa-gold'));
      at(c, x, base, k, 0, function () {
        fill(c, 'M-14 0L-12.6-3.6H12.6L14 0Z', I('kwanzaa-wood')); box(c, -12.6, -3.6, 25.2, .7, I('kwanzaa-wood-2'));
        line(c, 'M-11-1.2L-9-2.4-7-1.2-5-2.4-3-1.2-1-2.4 1-1.2 3-2.4 5-1.2 7-2.4 9-1.2 11-2.4', I('kwanzaa-gold'), .3);
        for (j = 0; j < 7; j++) {
          var cx = (j - 3) * 3.7, h = candle(j);
          box(c, cx - .95, -4.4 - h, 1.9, h, I(j < 3 ? 'kwanzaa-red' : j > 3 ? 'kwanzaa-green' : 'kwanzaa-black'));
          if (j === 3) { c.strokeStyle = I('kwanzaa-steel'); c.lineWidth = .14; c.strokeRect(cx - .95, -4.4 - h, 1.9, h); }
          line(c, 'M' + cx.toFixed(2) + ' ' + (-4.4 - h).toFixed(2) + 'v-.5', I('kwanzaa-husk'), .2);
          fill(c, 'M' + (cx - 1.6).toFixed(2) + '-5.4h3.2l-.6 1.9h-2Z', I('kwanzaa-wood-2'));
        }
      });
      far = v.w / 2 - 15 * k;
      q = Math.min(k * .78, far / 22);
      if (far > 12 * k) {
        cupOf(c, x - 15 * k - q * 6, v.fl + q, q * 1.1); ear(c, x - 15 * k - q * 15, v.fl + q, q, -.3); ear(c, x - 15 * k - q * 18, v.fl + q, q, .1);
        fruit(c, x + 15 * k + q * 5, v.fl + q, q * 3.1, 'kwanzaa-fruit'); fruit(c, x + 15 * k + q * 11, v.fl + q, q * 2.7, 'kwanzaa-red'); fruit(c, x + 15 * k + q * 8, v.fl - q * 4, q * 2.5, 'kwanzaa-green');
        ear(c, x + 15 * k + q * 17, v.fl + q, q, .25); ear(c, x + 15 * k + q * 20, v.fl + q, q, -.1);
      }
    },
    draw: function (c, t, v) {
      var K = kinaraOf(v), k = K.k, n = Math.min(v.n, 7), three = [I('kwanzaa-flame'), I('kwanzaa-fruit'), I('kwanzaa-glow')], i, p;
      DAY.forEach(function (d, j) { if (d < n) flame(c, K.x + (j - 3) * 3.7 * k, K.base - (4.8 + candle(j)) * k, 3.2 * k, lit(t, 1.6 + d * .8), t, j, three); });
      for (i = 0; i < 22; i++) {
        p = v.still ? .1 + rnd(i + 4) * .7 : trip(t, 1.5 + i * .5, 7);
        if (p === null) continue;
        c.globalAlpha = .8 * inOut(p);
        at(c, K.x + (rnd(i + 12) - .5) * Math.min(v.w, k * 46) + Math.sin(p * 6 + i) * v.u * 2, K.base - 8 * k - p * v.fl * .7, v.u * (.45 + rnd(i) * .5), 0, function () { fill(c, 'M0-1Q.16-.16 1 0 .16.16 0 1-.16.16-1 0-.16-.16 0-1Z', I('kwanzaa-gold')); });
        c.globalAlpha = 1;
      }
    }
  };

  /* ── LUNAR NEW YEAR (Ryan, 2027-01-01): a long dragon under red lanterns.
     It begins at a new moon, so there is no moon in this sky. No firecrackers
     either: nothing here bangs. Nobody is drawn carrying the dragon. ───── */
  var ANIMALS = ['Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig'];
  function plum(c, x, y, r, turn) {
    at(c, x, y, r, turn, function () {
      for (var i = 0; i < 5; i++) { var a = i * Math.PI * 2 / 5; oval(c, .56 * Math.cos(a), .56 * Math.sin(a), .5, .46, I('lunar-blossom'), a); }
      oval(c, 0, 0, .3, .3, I('lunar-pink'));
      for (i = 0; i < 7; i++) { a = i * Math.PI * 2 / 7 + .2; oval(c, .5 * Math.cos(a), .5 * Math.sin(a), .07, .07, I('lunar-gold')); }
    });
  }
  function bough(c, x, y, k, way) {
    // A plum branch in from the edge, way 1 from the left and -1 from the right.
    c.save(); c.translate(x, y); c.scale(k * way, k);
    line(c, 'M-6 4Q10 2 20-6T44-10', I('lunar-branch'), 2.2);
    line(c, 'M16-3Q24 6 36 8M28-8.5Q32-18 42-22M6 2Q12-10 20-16', I('lunar-branch'), 1.2);
    line(c, 'M44-10L52-8M36 8L42 13M42-22L50-22', I('lunar-branch'), .7);
    [[20, -16, 3.4], [13, -8, 2.6], [30, -8, 3], [42, -22, 3.6], [50, -22.5, 2.2], [36, -17, 2.4], [44, -10, 3.5], [52, -8, 2.3], [36, 8, 3.3], [26, 5, 2.6], [42, 13, 2.1], [3, 2, 3]].forEach(function (b, i) { plum(c, b[0], b[1], b[2], i); });
    [[24, -19, 1], [47, -14, 1.1], [39, 3, 1], [32, -22, .9]].forEach(function (b) { oval(c, b[0], b[1], b[2], b[2], I('lunar-pink')); });
    c.restore();
  }
  function tangerine(c, x, base, r, leafy) {
    oval(c, x, base - r * .92, r, r * .92, I('lunar-orange'));
    c.globalAlpha = .35; oval(c, x - r * .35, base - r * 1.3, r * .26, r * .17, I('lunar-glow')); c.globalAlpha = 1;
    if (leafy) { oval(c, x + r * .42, base - r * 1.95, r * .5, r * .2, I('lunar-leaf'), -.35); oval(c, x - r * .2, base - r * 2, r * .36, r * .15, I('lunar-leaf'), .4); }
    oval(c, x, base - r * 1.78, r * .09, r * .07, I('lunar-leaf'));
  }
  function envelope(c, x, base, k, turn) {
    at(c, x, base, k, turn, function () {
      box(c, -4, -12, 8, 12, I('lunar-red'));
      fill(c, 'M-4-12H4V-9.6Q0-6.6-4-9.6Z', I('lunar-shade'));
      oval(c, 0, -5.4, 2.1, 2.1, I('lunar-gold')); oval(c, 0, -5.4, 1.6, 1.6, I('lunar-shade'));
      for (var i = 0; i < 5; i++) { var a = i * Math.PI * 2 / 5 - Math.PI / 2; oval(c, .62 * Math.cos(a), -5.4 + .62 * Math.sin(a), .52, .52, I('lunar-gold')); }
      line(c, 'M-3.4-.7H3.4M-3.4-1.4H3.4', I('lunar-gold'), .22);
    });
  }
  function lantern(c, x, y, k, on, swing) {
    at(c, x, y, k, swing, function () {
      line(c, 'M0-9V-5', I('lunar-gold'), .35);
      glow(c, 0, 1, 15, I('lunar-glow'), .36 * on);
      oval(c, 0, 1, 6.6, 5.2, I('lunar-shade'));
      c.globalAlpha = .25 + .75 * on; oval(c, 0, 1, 6.6, 5.2, I('lunar-red'));
      c.globalAlpha = .6 * on; oval(c, 0, 1, 3, 4.2, I('lunar-glow')); c.globalAlpha = .55 * on; oval(c, 0, 1, 1.7, 3.9, I('lunar-gold')); c.globalAlpha = 1;
      [6.6, 4.3, 1.7].forEach(function (w) { c.strokeStyle = I('lunar-gold'); c.lineWidth = .28; c.beginPath(); c.ellipse(0, 1, w, 5.2, 0, 0, 7); c.stroke(); });
      box(c, -2.8, -5, 5.6, 1.3, I('lunar-gold')); box(c, -2.8, 5.7, 5.6, 1.3, I('lunar-gold'));
      line(c, 'M0 7V8.6', I('lunar-gold'), .4);
      fill(c, 'M-.9 8.6H.9L1.5 14H-1.5Z', I('lunar-red')); line(c, 'M-.5 9V13.8M.5 9V13.8', I('lunar-gold'), .18);
    });
  }
  function dragonHead(c, x, y, k, turn) {
    at(c, x, y, k, turn, function () {
      // mane, horns, jaw, brow, eye, whiskers and teeth, facing right
      fill(c, 'M-2-7Q-8-9-13-5-9-5-8-3-13-2-14 2-9 0-7.5 2-11 4-11 8-7 4.6-4 6L1 4V-6Z', I('lunar-jade'));
      fill(c, 'M-1-6.4Q-4-12-10-13.4-5-14.6-.4-11.4L-1.6-15Q2.4-11.6 2.6-6.6Z', I('lunar-gold'));
      fill(c, 'M-4 3.4Q2 9 9.4 7.2 12.4 6.2 12 4.4L3 2.6Z', I('lunar-shade'));
      fill(c, 'M-5-3Q-3-8 3-7.2 6.4-6.6 7.8-4 11-5.2 13.6-3.6 15.4-1.4 13.8 1 10 3.8 3 3.4L-4 4Q-7 1-5-3Z', I('lunar-red'));
      fill(c, 'M4.6 3.3L5.4 5.1 6.2 3.3ZM8 3L8.8 4.9 9.7 2.6ZM11.4 1.9L12 3.8 13 .9Z', I('lunar-steel'));
      fill(c, 'M-.4-6.6Q3-9.6 7-6.6 4.6-6.4 3.6-5Z', I('lunar-gold'));
      oval(c, 3.2, -3.6, 2, 1.9, I('lunar-steel')); oval(c, 3.8, -3.5, 1, 1.15, I('lunar-line')); oval(c, 4.15, -3.95, .34, .34, I('lunar-steel'));
      oval(c, 12.4, -2.1, .6, .45, I('lunar-line'));
      oval(c, -1, .4, 1.5, 1, I('lunar-pink'));
      line(c, 'M12.6 .4Q17 3 16 8M11 1.2Q14 5 11.6 10', I('lunar-gold'), .45);
      line(c, 'M3 2.7Q8 3.6 13 1.1', I('lunar-line'), .4);
      fill(c, 'M1 7.2Q3 11 1.4 13.4 5 11.6 5.4 7.8ZM-3 6Q-2.4 9.8-4.6 11.6-.6 10.6.6 7Z', I('lunar-jade'));
    });
  }
  /* The dragon winds along one wave, its head first. Each part of it is the
     head's way a little later, so it follows itself as a real one does. */
  function dragon(c, t, v) {
    var k = v.w < 560 ? v.u * .84 : v.u * .62, n = v.w < 560 ? 38 : 74, step = 2.5 * k, head = v.w * (v.w < 560 ? .74 : .82), i, p, q, r, a, pts = [];
    // It comes in over nine seconds and slows as it arrives, still winding.
    var gone = head + 14 * k - (head + 14 * k + n * step * .25) * (1 - Math.pow(1 - Math.max(0, Math.min(1, (t - .8) / 8)), 2));
    gone = Math.max(0, gone);
    function way(x) { return v.fl * .53 + Math.sin(x / (k * 17) - t * .55) * v.fl * .085 + Math.sin(x / (k * 41) + 1) * v.fl * .05; }
    var x = head - gone;
    for (i = 0; i <= n; i++) {
      pts.push([x, way(x)]);
      a = (way(x - 1) - way(x));
      x -= step / Math.sqrt(1 + a * a);
    }
    for (i = n; i > 0; i--) {
      p = pts[i]; q = pts[i - 1]; a = Math.atan2(q[1] - p[1], q[0] - p[0]);
      r = k * 4.3 * (i > n * .55 ? 1 - Math.pow((i - n * .55) / (n * .45), 1.5) * .8 : 1);
      at(c, p[0], p[1], r, a, function () {
        fill(c, 'M-.55-.8L-.3-1.62.05-1 .35-1.5.55-.8Z', I(i % 2 ? 'lunar-gold' : 'lunar-jade'));
        oval(c, 0, 0, .95, 1, I('lunar-shade')); oval(c, 0, -.08, .9, .9, I('lunar-red'));
        c.strokeStyle = I('lunar-gold'); c.lineWidth = .1; c.beginPath(); c.arc(-.12, -.05, .62, -1.35, 1.1); c.stroke();
        oval(c, .05, .74, .62, .24, I('lunar-gold'));
      });
      if (i === n) at(c, p[0], p[1], k * 2.2, a, function () { fill(c, 'M.4-.3Q-1.6-2.4-4-1.6-2.6-.9-2.8 0-4.2.6-4.4 2-2 1.8.4.4Z', I('lunar-jade')); fill(c, 'M.4-.2Q-1.4-1.2-2.6-.8-1.6-.2-2.6.8-1 .9.4.3Z', I('lunar-gold')); });
    }
    // legs, two by two
    [[.2, 1], [.24, -1], [.56, 1], [.6, -1]].forEach(function (g, j) {
      p = pts[Math.round(n * g[0])];
      at(c, p[0], p[1] + k * 3, k, Math.sin(t * .9 + j * 1.5) * .16, function () {
        line(c, 'M0-1Q-3 3 .6 5.6', I(g[1] > 0 ? 'lunar-red' : 'lunar-shade'), 2.4);
        line(c, 'M.6 5.6L4 5.4M.6 5.6L3.4 7.8M.6 5.6L.4 8.8', I('lunar-gold'), .8);
      });
    });
    p = pts[0]; q = pts[1]; a = Math.atan2(p[1] - q[1], p[0] - q[0]);
    dragonHead(c, p[0] + k * 2, p[1], k * .98, a * .7);
    // The pearl it follows, always just ahead.
    x = p[0] + k * 24; r = k * 2.5;
    glow(c, x, way(x) - k * 2, r * 5, I('lunar-glow'), .5);
    oval(c, x, way(x) - k * 2, r, r, I('lunar-glow')); oval(c, x - r * .3, way(x) - k * 2 - r * .3, r * .35, r * .3, I('lunar-steel'));
  }
  var lunar = {
    words: 'Happy Lunar New Year',
    kicker: function () { return 'Year of the ' + ANIMALS[(new Date().getFullYear() - 4) % 12]; },
    more: [['zh-Hans', '\u65b0\u5e74\u5feb\u4e50'], ['vi', 'Ch\u00fac m\u1eebng n\u0103m m\u1edbi'], ['ko', '\uc0c8\ud574 \ubcf5 \ub9ce\uc774 \ubc1b\uc73c\uc138\uc694']],
    back: function (c, v) {
      var u = v.u, k, x = v.w / 2, y = v.fl, i, r;
      sky(c, v, [[0, I('lunar-lcd')], [.72, I('lunar-sky')], [1, I('lunar-sky')]], I('lunar-steel'));
      k = v.w < 560 ? v.u * .78 : v.u * .58;
      bough(c, 0, v.fl * .74, k, 1); bough(c, v.w, v.fl * .8, k, -1);
      // the table: a red cloth with a gold edge, tangerines and red envelopes
      box(c, 0, y, v.w, v.h - y, I('lunar-shade'));
      box(c, 0, y, v.w, u * .7, I('lunar-gold')); box(c, 0, y + u * 1.3, v.w, u * .25, I('lunar-gold'));
      for (i = 0, r = u * 1.5; i * r * 2 < v.w + r; i++) { c.strokeStyle = I('lunar-rim'); c.lineWidth = Math.max(1, u * .16); [1, .6].forEach(function (q) { c.beginPath(); c.arc(i * r * 2 + r, y + u * 1.6, r * q, 0, Math.PI); c.stroke(); }); }
      r = v.w < 560 ? u * 5 : u * 3.3;
      oval(c, x, y + r * .1, r * 4.2, r * .42, I('lunar-gold')); oval(c, x, y, r * 3.9, r * .3, I('lunar-rim'));
      [-2, 0, 2].forEach(function (d) { tangerine(c, x + d * r, y, r); });
      [-1, 1].forEach(function (d) { tangerine(c, x + d * r, y - r * 1.62, r); });
      tangerine(c, x, y - r * 3.24, r, true);
      k = r * .37;
      envelope(c, x - r * 5.6, y + r * .15, k, -.16); envelope(c, x - r * 4.7, y + r * .15, k, .12);
      envelope(c, x + r * 5.5, y + r * .15, k, .15); envelope(c, x + r * 4.6, y + r * .15, k, -.1);
    },
    draw: function (c, t, v) {
      var n = v.w < 560 ? 5 : 9, s = v.w / n, i, x, y, k = v.w < 560 ? v.u * .95 : v.u * .72;
      function rope(x) { return v.u * 1 + Math.sin(x / v.w * Math.PI) * v.fl * .05; }
      c.strokeStyle = I('lunar-gold'); c.lineWidth = Math.max(1, v.u * .14); c.beginPath(); for (x = 0; x < v.w + 8; x += 8) c.lineTo(x, rope(x)); c.stroke();
      for (i = 0; i < n; i++) {
        x = s * (i + .5); y = rope(x) + k * (i % 2 ? 15 : 9);
        line(c, 'M' + x.toFixed(1) + ' ' + rope(x).toFixed(1) + 'V' + (y - k * 8).toFixed(1), I('lunar-gold'), Math.max(1, v.u * .12));
        lantern(c, x, y, k, lit(t, .8 + Math.abs(i - (n - 1) / 2) * .5), Math.sin(t * .8 + i) * .035);
      }
      dragon(c, t, v);
      drift(c, t, v, 24, 2100, 13, function (x, y, i, p) { oval(c, x, y, v.u * .75, v.u * (.25 + .25 * Math.abs(Math.sin(p * 16 + i))), I(i % 3 ? 'lunar-blossom' : 'lunar-pink'), i + p * 5); });
    }
  };

  /* ── SPRING AND SUMMER (Ryan, 2027-01-01: "Do Valentine's Day and other major
     upcoming holidays. Use secular theming for religious holidays"). These have
     no radio theme to take their inks from, so each has its own in love.css.
     THE RELIGIOUS ONES ARE DRAWN AS WHAT IS ON THE TABLE OR OUT OF DOORS, and
     nothing of worship is in any of them: clover and a rainbow and no saint;
     lanterns and sweets and no moon or mosque; flowers, matzo and grape juice;
     coloured powder and no bonfire; eggs, rabbits and tulips and no cross. */
  function small(v) { return v.w < 560 ? 1.5 : 1; }
  function hill(c, v, y, a, b, ink) {
    c.fillStyle = ink; c.beginPath(); c.moveTo(0, v.h); c.lineTo(0, y + a * v.u);
    c.bezierCurveTo(v.w * .3, y - b * v.u, v.w * .62, y + b * v.u, v.w, y - a * v.u); c.lineTo(v.w, v.h); c.fill();
  }
  function swag(c, v, y, sag, n, ink, fn) {
    // A cord hung in n loops across the top, and something at every step along it.
    var s = v.w / n, i, x;
    function dip(x) { var p = (x % s) / s; return y + sag * 4 * p * (1 - p); }
    c.strokeStyle = ink; c.lineWidth = Math.max(1, v.u * .18); c.beginPath();
    for (x = 0; x <= v.w + 6; x += 6) c.lineTo(x, dip(x));
    c.stroke();
    var step = v.u * 5 * small(v);
    for (i = 0, x = step * .5; x < v.w; i++, x += step) fn(x, dip(x), i, Math.ceil(v.w / step));
  }
  function cloth(c, v, ink, edge, trim) {
    var u = v.u, r = u * 2.2, i;
    box(c, 0, v.fl, v.w, v.h - v.fl, ink);
    box(c, 0, v.fl, v.w, u * .5, edge);
    for (i = 0; i * r * 2 < v.w + r; i++) { c.strokeStyle = trim; c.lineWidth = Math.max(1, u * .2); [1, .62].forEach(function (q) { c.beginPath(); c.arc(i * r * 2 + r, v.fl + u * 1, r * q, 0, Math.PI); c.stroke(); }); }
  }
  function bloom(c, x, y, r, ink, heart, turn) {
    for (var i = 0; i < 6; i++) { var a = i * Math.PI / 3 + (turn || 0); oval(c, x + Math.cos(a) * r * .56, y + Math.sin(a) * r * .56, r * .46, r * .34, ink, a); }
    oval(c, x, y, r * .3, r * .3, heart);
  }
  function jar(c, x, base, k, stem, glass, petals, heart) {
    at(c, x, base, k, 0, function () {
      [[-7, -19], [-3.4, -24], [1, -21], [5, -25], [8, -18], [-1, -16], [4, -15.4]].forEach(function (f, i) {
        line(c, 'M0-4Q' + f[0] * .3 + ' ' + f[1] * .6 + ' ' + f[0] + ' ' + f[1], stem, .7);
        oval(c, f[0] * .55 + 1, f[1] * .62, 2.3, .9, stem, i);
      });
      [[-7, -19], [-3.4, -24], [1, -21], [5, -25], [8, -18], [-1, -16], [4, -15.4]].forEach(function (f, i) { bloom(c, f[0], f[1], 3.4, petals[i % petals.length], heart, i); });
      fill(c, 'M-4-11H4L3.4-9Q5.6-6 4.4 0H-4.4Q-5.6-6-3.4-9Z', glass);
    });
  }

  /* ── VALENTINE'S DAY, for every kind of love ─────────────────────────── */
  var HEART = 'M0 9C-12 0-10.4-9-5.2-9-2-9 0-6.6 0-5 0-6.6 2-9 5.2-9 10.4-9 12 0 0 9Z';
  var LOVES = ['valentine-red', 'valentine-pink', 'valentine-blossom', 'valentine-coral', 'valentine-violet'];
  // n points spread evenly round a heart, from its notch down one side and up the other.
  var hearts = {};
  function hearted(n) {
    if (hearts[n]) return hearts[n];
    var all = [], far = [0], i, a, out = [], j = 0;
    for (i = 0; i <= 720; i++) {
      a = i * Math.PI / 360;
      all.push([16 * Math.pow(Math.sin(a), 3), -(13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a))]);
      if (i) far.push(far[i - 1] + Math.hypot(all[i][0] - all[i - 1][0], all[i][1] - all[i - 1][1]));
    }
    for (i = 0; i < n; i++) { while (far[j] < (i + .5) / n * far[720]) j++; out.push(all[j]); }
    return (hearts[n] = out);
  }
  var valentine = {
    words: 'Happy Valentine\u2019s Day', kicker: function () { return 'For every kind of love'; },
    back: function (c, v) {
      var u = v.u, k = u * .5 * small(v), i, x, step = u * 13 * small(v);
      sky(c, v, [[0, I('valentine-lcd')], [.75, I('valentine-sky')], [1, I('valentine-sky')]]);
      cloth(c, v, I('valentine-shade'), I('valentine-blossom'), I('valentine-pink'));
      for (i = 0, x = step * .5; x < v.w; i++, x += step) {
        if (i % 2) { jar(c, x, v.fl + u, k, I('valentine-leaf'), I('valentine-violet'), [I('valentine-red'), I('valentine-pink'), I('valentine-blossom')], I('valentine-gold')); continue; }
        [[-5, -.14, 'valentine-blossom'], [4, .1, 'valentine-pink']].forEach(function (e) {
          at(c, x + e[0] * k, v.fl + u, k, e[1], function () {
            box(c, -8, -11, 16, 11, I(e[2]));
            line(c, 'M-8-11L0-4 8-11', I('valentine-shade'), .6);
            at(c, 0, -4.4, .26, 0, function () { fill(c, HEART, I('valentine-red')); });
          });
        });
      }
    },
    draw: function (c, t, v) {
      var u = v.u, R = Math.min(v.w * .36, v.fl * .34) / 17, cx = v.w / 2, cy = v.fl * .47, i, n, p, x, y, k = small(v);
      swag(c, v, u * 1.5, v.fl * .07, v.w < 560 ? 2 : 4, I('valentine-gold'), function (x, y, j, all) {
        var on = lit(t, .4 + Math.abs(j - all / 2) * .12);
        c.globalAlpha = on;
        at(c, x, y + u * 1.4 * k, u * .16 * k, Math.sin(t * .9 + j) * .07, function () { fill(c, HEART, I(LOVES[j % 5])); });
        c.globalAlpha = 1;
      });
      // Hearts float up, slowly.
      for (i = 0; i < 16; i++) {
        p = trip(t, rnd(i + 11) * 8 - (v.still ? 3 : 0), 8);
        if (p === null) continue;
        c.globalAlpha = inOut(p) * .8;
        at(c, rnd(i + 41) * v.w + Math.sin(p * 6 + i) * u * 2, v.fl * (1.02 - p), u * (.16 + rnd(i) * .2) * k, Math.sin(t * .7 + i) * .14, function () { fill(c, HEART, I(LOVES[i % 5])); });
      }
      c.globalAlpha = 1;
      // And one big heart comes together out of small ones, from its foot up both sides.
      glow(c, cx, cy, R * 24, I('valentine-pink'), .22 * lit(t, 2));
      [[1, 30, 1.6], [.66, 19, 3], [.32, 8, 4.2]].forEach(function (ring, j) {
        hearted(ring[1]).forEach(function (h, i) {
          x = h[0]; y = h[1];
          n = Math.abs(i + .5 - ring[1] / 2) / ring[1] * 2;      // 0 at the foot, 1 at the notch
          p = lit(t, ring[2] + n * 2.2);
          if (p <= 0) return;
          c.globalAlpha = p;
          at(c, cx + x * R * ring[0], cy + (y * ring[0] - 2 * (1 - ring[0])) * R, R * .155 * (.5 + .5 * p) * (1 + .03 * Math.sin(t * 1.6)), 0, function () { fill(c, HEART, I(LOVES[(i + j) % 4])); });
        });
      });
      c.globalAlpha = 1;
    }
  };

  /* ── ST. PATRICK'S DAY: clover after rain ────────────────────────────── */
  var BOW = ['red', 'orange', 'yellow', 'green', 'blue', 'violet'];
  function clover(c, x, y, k, leaves, ink, vein, turn) {
    at(c, x, y, k, turn || 0, function () {
      line(c, 'M0 0Q2 8-1 16', vein, 1.3);
      for (var i = 0; i < leaves; i++) at(c, 0, 0, .72, i * 2 * Math.PI / leaves + (leaves === 4 ? Math.PI / 4 : 0), function () {
        at(c, 0, -9, 1, 0, function () { fill(c, HEART, ink); line(c, 'M0 7V-2', vein, .8); });
      });
    });
  }
  var stpatrick = {
    words: 'Happy St. Patrick\u2019s Day', kicker: function () { return 'Out in the clover'; },
    back: function (c, v) { sky(c, v, [[0, I('clover-dusk')], [.8, I('clover-sky')], [1, I('clover-sky')]]); },
    front: function (c, v) {
      var i, x, y, k = v.u * small(v), rows = [[-7, .2, 'clover-hill'], [-2, .3, 'clover-leaf'], [5, .44, 'clover-bright']];
      hill(c, v, v.fl - v.u * 17, 3, 9, I('clover-far'));
      hill(c, v, v.fl - v.u * 8, -2, 6, I('clover-hill'));
      hill(c, v, v.fl - v.u * 1, 1, 3, I('clover-soil'));
      rows.slice(1).forEach(function (r, j) {
        for (i = 0, x = 0; x < v.w + k * 4; i++, x += k * (5.4 + j * 3)) {
          y = v.fl + r[0] * v.u * .8 + rnd(i + j * 40) * v.u * 2.4;
          clover(c, x + rnd(i + 9) * k * 2, y, k * r[1] * (.8 + rnd(i + 70 + j) * .4), 3, I(r[2]), I('clover-soil'), (rnd(i + j * 9 + 4) - .5) * .5);
        }
      });
      for (i = 0; i < 60; i++) clover(c, rnd(i + 210) * v.w, v.fl + k * 9 + rnd(i + 310) * (v.h - v.fl), k * .4, 3, I(i % 2 ? 'clover-leaf' : 'clover-hill'), I('clover-soil'), rnd(i) - .5);
    },
    draw: function (c, t, v, front) {
      // The rainbow comes over from the left while the cloud drifts off.
      var R = Math.min(v.w * .5, v.fl * .9), w = R * .05, go = Math.PI * (1 + ease((t - .6) / 5)), i, x;
      c.globalAlpha = .85;
      BOW.forEach(function (ink, j) { c.strokeStyle = I('clover-' + ink); c.lineWidth = w + 1; c.lineCap = 'butt'; c.beginPath(); if (go > Math.PI) c.arc(v.w / 2, v.fl, R * .96 - j * w, Math.PI, go); c.stroke(); });
      c.globalAlpha = .9;
      [[.2, .22, 1], [.82, .16, 1.3], [.55, .5, .7]].forEach(function (q, j) {
        x = q[0] * v.w + t * v.u * (.5 + j * .2);
        [[0, 0, 7, 3], [-5, 1, 5, 2.2], [5, 1, 5.4, 2.3], [1, -2, 4, 2.6]].forEach(function (o) { oval(c, x + o[0] * q[2] * v.u, q[1] * v.fl + o[1] * q[2] * v.u, o[2] * q[2] * v.u, o[3] * q[2] * v.u, I('clover-white')); });
      });
      c.globalAlpha = 1;
      front();
      drift(c, t, v, 12, 1310, 12, function (x, y, i, p) { clover(c, x, y, v.u * .13 * small(v), 3, I('clover-bright'), I('clover-hill'), Math.sin(p * 9 + i)); });
      // One with four leaves, for whoever pressed.
      i = lit(t, 5);
      glow(c, v.w / 2, v.fl - v.u * 9, v.u * 17, I('clover-yellow'), .5 * i);
      c.globalAlpha = i;
      if (i) clover(c, v.w / 2, v.fl - v.u * 9 * (.6 + .4 * i), v.u * .62 * small(v), 4, I('clover-bright'), I('clover-soil'), Math.sin(t * .8) * .05);
      c.globalAlpha = 1;
    }
  };

  /* ── EID: lanterns over a table of sweets ────────────────────────────── */
  var GLASS = ['eid-rose', 'eid-gold', 'eid-teal', 'eid-violet'];
  function fanous(c, x, y, k, on, turn, ink) {
    at(c, x, y, k, turn, function () {
      var was = c.globalAlpha;
      if (on) glow(c, 0, 0, 22, I('eid-glow'), .34 * on);
      c.globalAlpha = was;
      line(c, 'M0-13A2 2 0 1 0 .1-13', I('eid-brass'), .7);
      fill(c, 'M-5.4-7Q-4-11 0-13 4-11 5.4-7ZM-6.6-7H6.6V-5.4H-6.6ZM-4.6 8H4.6L6 11H-6Z', I('eid-brass'));
      fill(c, 'M-6-5.4H6L4.4 8H-4.4Z', I('eid-line'));
      c.globalAlpha = was * (.35 + .65 * on);
      fill(c, 'M-5.2-4.6H-2.3L-1.7 7.2H-3.8ZM2.3-4.6H5.2L3.8 7.2H1.7Z', I(ink));
      fill(c, 'M-1.7-4.6H1.7L1.2 7.2H-1.2Z', I(on > .5 ? 'eid-glow' : ink));
      c.globalAlpha = was;
      line(c, 'M-5.4.6H5.4', I('eid-brass'), .6);
    });
  }
  var eid = {
    words: 'Happy Eid', kicker: function () { return 'Sweets for everybody'; },
    back: function (c, v) {
      var u = v.u, k = u * .56 * small(v), y = v.fl + u * .8, x = v.w / 2;
      sky(c, v, [[0, I('eid-lcd')], [.8, I('eid-sky')], [1, I('eid-dusk')]], I('eid-steel'));
      cloth(c, v, I('eid-shade'), I('eid-gold'), I('eid-teal'));
      // three tiers of sweets
      at(c, x, y, k, 0, function () {
        line(c, 'M0 0V-36', I('eid-brass'), 1.2);
        [[0, 17, 6], [-12, 12.5, 4], [-23, 8, 3]].forEach(function (s, j) {
          for (var i = 0; i < s[2]; i++) {
            var q = (i - (s[2] - 1) / 2) * 5.2;
            oval(c, q, s[0] - 4, 2.7, 2.5, I((i + j) % 2 ? 'eid-biscuit' : 'eid-white'));
            oval(c, q, s[0] - 5, 1.2, .8, I((i + j) % 2 ? 'eid-white' : 'eid-rose'));
          }
          oval(c, 0, s[0] - 1, s[1], 1.5, I('eid-brass'));
        });
      });
      [-1, 1].forEach(function (d) {
        if (v.w < 560 && d > 0) return;
        at(c, x + d * k * 38, y, k, 0, function () {
          c.scale(-d, 1);
          // a coffee pot, and little cups
          fill(c, 'M-5 0Q-8-6-3.6-12L-3-16H3L3.6-12Q8-6 5 0ZM-3.6-17Q0-22 3.6-17Z', I('eid-brass'));
          line(c, 'M4-11Q9-13 12-18', I('eid-brass'), 1.8); line(c, 'M-4-13Q-11-12-6-4', I('eid-brass'), 1.3);
          [13, 20].forEach(function (q) { fill(c, 'M' + (q - 2.6) + '-5H' + (q + 2.6) + 'L' + (q + 1.6) + ' 0H' + (q - 1.6) + 'Z', I('eid-white')); });
        });
        at(c, x + d * k * 66, y, k, 0, function () {
          // dates in a bowl
          [[-5, -6], [0, -6.6], [5, -6], [-2.6, -9], [2.8, -9]].forEach(function (q, i) { oval(c, q[0], q[1], 3, 1.7, I(i % 2 ? 'eid-date' : 'eid-biscuit'), .3 * (i - 2)); });
          fill(c, 'M-10-5H10Q8 0 0 0-8 0-10-5Z', I('eid-teal'));
        });
      });
    },
    draw: function (c, t, v) {
      var n = v.w < 560 ? 4 : 9, i, x, y, k = v.u * (v.w < 560 ? .95 : .62), long;
      swag(c, v, v.u * 1, v.fl * .06, v.w < 560 ? 2 : 5, I('eid-brass'), function (x, y, j, all) {
        var on = lit(t, .3 + (j / all) * 3);
        glow(c, x, y + v.u * .5, v.u * 2.4, I('eid-glow'), .4 * on);
        c.globalAlpha = .3 + .7 * on; oval(c, x, y + v.u * .5, v.u * .42, v.u * .52, I('eid-glow')); c.globalAlpha = 1;
      });
      for (i = 0; i < n; i++) {
        x = v.w * (i + .5) / n; long = [.3, .5, .22, .44, .2, .42, .24, .52, .3][v.w < 560 ? i : i % 9]; y = v.fl * long;
        line(c, 'M' + x.toFixed(1) + ' 0V' + (y - k * 14).toFixed(1), I('eid-brass'), Math.max(1, v.u * .1));
        fanous(c, x, y, k * (1 + long * .5), lit(t, 1.6 + Math.abs(i - (n - 1) / 2) * .6), Math.sin(t * .7 + i * 1.3) * .03, GLASS[i % 4]);
      }
      drift(c, t, v, 14, 3310, 14, function (x, y, i, p) { c.globalAlpha = .7; oval(c, x, y, v.u * .24, v.u * .24, I('eid-gold')); c.globalAlpha = 1; });
    }
  };

  /* ── PASSOVER: a spring table, and a glass poured four times ─────────── */
  var passover = {
    words: 'Happy Passover', kicker: function () { return 'Come and eat with us'; },
    back: function (c, v) {
      var u = v.u, k = u * .55 * small(v), y = v.fl + u * .8, x = v.w / 2, wide = v.w >= 560;
      sky(c, v, [[0, I('passover-lcd')], [.6, I('passover-sky')], [1, I('passover-dusk')]], I('passover-steel'));
      cloth(c, v, I('passover-cloth'), I('passover-gold'), I('passover-blue'));
      // matzo, in a stack, with one leaning up
      at(c, x, y, k, 0, function () {
        at(c, -1, -5, 1, -.06, function () {
          box(c, -11, -22, 22, 22, I('passover-matzo'));
          for (var i = 0; i < 49; i++) oval(c, -9.3 + (i % 7) * 3.1, -20.3 + Math.floor(i / 7) * 3.1, .42, .42, I('passover-toast'));
          [[-6, -15, 2.4], [5, -6, 2], [3, -18, 1.6], [-4, -4, 1.5]].forEach(function (s) { c.globalAlpha = .35; oval(c, s[0], s[1], s[2], s[2] * .7, I('passover-toast')); c.globalAlpha = 1; });
        });
        [0, 1, 2].forEach(function (i) { box(c, -14, -2 - i * 1.9, 28, 1.3, I(i % 2 ? 'passover-toast' : 'passover-matzo')); });
        oval(c, 0, 0, 18, 1.5, I('passover-blue'));
      });
      [-1, 1].forEach(function (d) { jar(c, x + d * k * (wide ? 70 : 29), y, k * (wide ? 1.1 : .7), I('passover-leaf'), I('passover-blue'), [I('passover-white'), I('passover-pink'), I('passover-gold')], I('passover-orange')); });
    },
    draw: function (c, t, v) {
      var k = v.u * .55 * small(v), y = v.fl + v.u * .8, wide = v.w >= 560, s = wide ? 15 : 9, i, on;
      // boughs of almond blossom either side, opening
      [[0, 1], [v.w, -1]].forEach(function (b, j) {
        at(c, b[0], v.fl * .1, v.u * .7 * small(v), 0, function () {
          c.scale(b[1], 1);
          line(c, 'M-2 6Q14 2 24 10T44 12M14 4.6Q20-2 30-1M26 11Q30 20 38 22', I('passover-branch'), 1.1);
          [[8, 3.6], [15, 5], [20, .4], [29, -1], [24, 10], [32, 12.6], [38, 11.4], [44, 12], [30, 17], [37, 21.6]].forEach(function (f, n) { var q = lit(t, .6 + n * .3 + j * .2); if (q) bloom(c, f[0], f[1], 3 * (.4 + .6 * q), I(n % 3 ? 'passover-white' : 'passover-pink'), I('passover-orange'), n); });
        });
      });
      // Four glasses, filled one after another.
      for (i = 0; i < 4; i++) {
        on = ease((t - 2 - i * 1.5) / 1.5);
        at(c, v.w / 2 + (i < 2 ? -1 : 1) * k * (wide ? 26 + (i === 1 || i === 2 ? 0 : s) : (i === 1 || i === 2 ? 17 : 17 + s)), y + (wide ? 0 : v.u * (i === 1 || i === 2 ? 0 : 1.4)), k, 0, function () {
          line(c, 'M0-7V-1M-3.4-.5H3.4', I('passover-glow'), .9);
          c.globalAlpha = .28; fill(c, 'M-4.4-18H4.4Q4.4-7 0-7-4.4-7-4.4-18Z', I('passover-glow')); c.globalAlpha = 1;
          if (on > 0) { c.save(); c.beginPath(); c.rect(-5, -7.2 - 8.6 * on, 10, 8.8 * on); c.clip(); fill(c, 'M-4-17H4Q3.8-7.5 0-7.5-3.8-7.5-4-17Z', I('passover-red')); c.restore(); }
          line(c, 'M-4.4-18Q-4.4-7 0-7 4.4-7 4.4-18', I('passover-glow'), .45);
        });
      }
      drift(c, t, v, 22, 4110, 13, function (x, y, i, p) { oval(c, x, y, v.u * .7, v.u * (.2 + .25 * Math.abs(Math.sin(p * 14 + i))), I(i % 3 ? 'passover-white' : 'passover-pink'), i + p * 5); });
    }
  };

  /* ── HOLI: colours in the air ────────────────────────────────────────── */
  var HUES = ['holi-pink', 'holi-yellow', 'holi-teal', 'holi-violet', 'holi-orange', 'holi-green', 'holi-blue'];
  var holi = {
    words: 'Happy Holi', kicker: function () { return 'Every colour there is'; },
    back: function (c, v) { sky(c, v, [[0, I('holi-dusk')], [.8, I('holi-sky')], [1, I('holi-sky')]]); box(c, 0, v.fl, v.w, v.h - v.fl, I('holi-soil')); },
    plates: function (v) { var n = v.w < 560 ? 4 : 7, out = [], i; for (i = 0; i < n; i++) out.push([v.w * (i + .5) / n, i]); return out; },
    draw: function (c, t, v) {
      // A cloud goes up from every plate, slowly, opens, and hangs there.
      var n = 15, i, j, p, x, y, R, k = Math.min(v.w / (v.w < 560 ? 4 : 7) * .0385, v.u * .62), ink, plates = holi.plates(v);
      for (i = 0; i < n; i++) {
        p = ease((t - .5 - i * .62) / 3.4);
        if (p <= 0) continue;
        ink = HUES[i % 7];
        x = v.w * (((i * .382) % 1) * .96 + .02) + Math.sin(t * .25 + i) * v.u * 1.6;
        y = v.fl * (1 - p * (.22 + .66 * rnd(i + 5)));
        R = Math.min(v.w * .2, v.fl * .27) * (.3 + .7 * p) * (.8 + rnd(i + 12) * .5);
        for (j = 0; j < 7; j++) glow(c, x + Math.cos(j * 2.4 + i) * R * .5, y + Math.sin(j * 2.4 + i) * R * .36, R * (.55 + rnd(i * 7 + j) * .4), I(ink), .5 * p);
        for (j = 0; j < 16; j++) { c.globalAlpha = .7 * p; oval(c, x + (rnd(i * 20 + j) - .5) * R * 2.3, y + (rnd(i * 31 + j) - .5) * R * 1.7, v.u * .26, v.u * .26, I(ink)); }
        c.globalAlpha = 1;
      }
      // the plates of powder, along the front
      plates.forEach(function (q) {
        at(c, q[0], v.fl + v.u * 1.2, k, 0, function () {
          fill(c, 'M-10-2Q-7-9-2-13 0-15 2-13 7-9 10-2Z', I(HUES[q[1]]));
          c.globalAlpha = .3; fill(c, 'M0-14Q5-10 10-2H3Q3-9 0-14Z', I('holi-soil')); c.globalAlpha = 1;
          oval(c, 0, -1, 12, 2, I('holi-gold')); oval(c, 0, .1, 9, 1.3, I('holi-rim'));
        });
      });
    }
  };

  /* ── EASTER: eggs in the grass ───────────────────────────────────────── */
  var SHELLS = [['easter-pink', 'easter-white', 'easter-violet'], ['easter-blue', 'easter-yellow', 'easter-white'], ['easter-yellow', 'easter-pink', 'easter-blue'], ['easter-violet', 'easter-white', 'easter-yellow'], ['easter-white', 'easter-blue', 'easter-pink']];
  var EGG = 'M0-22C7-22 11-11 11-6 11 1 6 4 0 4-6 4-11 1-11-6-11-11-7-22 0-22Z';
  function egg(c, x, y, k, which, turn) {
    at(c, x, y, k, turn, function () {
      var s = SHELLS[which % 5], i;
      fill(c, EGG, I(s[0]));
      c.save(); c.clip(P(EGG));
      if (which % 3 === 0) { for (i = 0; i < 3; i++) line(c, 'M-12 ' + (-15 + i * 6) + 'l3-3 3 3 3-3 3 3 3-3 3 3 3-3 3 3', I(s[1 + i % 2]), 1.5); }
      else if (which % 3 === 1) { [[-5, -14], [4, -15], [0, -9], [-7, -6], [7, -7], [-2, -2], [5, 0]].forEach(function (d, j) { oval(c, d[0], d[1], 1.9, 1.9, I(s[1 + j % 2])); }); }
      else { box(c, -12, -12, 24, 2.6, I(s[1])); box(c, -12, -4, 24, 2.6, I(s[1])); for (i = -8; i < 9; i += 4) oval(c, i, -6.8, 1.2, 1.5, I(s[2])); }
      c.globalAlpha *= .4; oval(c, -4, -15, 2, 4, I('easter-white'), .3);
      c.restore();
    });
  }
  function rabbit(c, x, y, k, d, t) {
    at(c, x, y, k, 0, function () {
      c.scale(d, 1);
      var tip = Math.sin(t * .9 + x) * .05;
      [-.16 + tip, .2 - tip].forEach(function (a) { at(c, 0, -18, 1, a, function () { oval(c, 0, -11, 3.2, 11, I('easter-fur')); oval(c, 0, -10.4, 1.5, 8, I('easter-pink')); }); });
      oval(c, 0, 4, 11, 14, I('easter-fur')); oval(c, 0, -13, 8.4, 8, I('easter-fur')); oval(c, 0, 6, 6.4, 9, I('easter-white'));
      oval(c, 3.6, -14.4, 1.2, 1.6, I('easter-line')); oval(c, -3.6, -14.4, 1.2, 1.6, I('easter-line'));
      oval(c, 0, -10.8, 1.3, .9, I('easter-pink')); line(c, 'M0-10V-9Q-1.6-7.4-3-8.4M0-9Q1.6-7.4 3-8.4', I('easter-line'), .5);
    });
  }
  var easter = {
    words: 'Happy Easter', kicker: function () { return 'Eggs in the grass'; },
    back: function (c, v) { sky(c, v, [[0, I('easter-dusk')], [.75, I('easter-sky')], [1, I('easter-sky')]]); hill(c, v, v.fl - v.u * 16, 3, 8, I('easter-far')); },
    front: function (c, v) {
      var i, x, k = v.u * .5 * small(v);
      hill(c, v, v.fl - v.u * 6, -1, 4, I('easter-grass'));
      for (i = 0, x = 0; x < v.w + k * 8; i++, x += k * 8.6) {
        at(c, x + rnd(i) * k * 4, v.fl + v.u * (1 + rnd(i + 30) * 2), k * (.9 + rnd(i + 60) * .5), (rnd(i + 3) - .5) * .2, function () {
          line(c, 'M0 4V-15', I('easter-leaf'), 1); fill(c, 'M0 4Q-7-3-5-11-1-5 0 4ZM0 4Q6-2 5-9 1-4 0 4Z', I('easter-leaf'));
          if (i % 3 === 2) { bloom(c, 0, -17, 5, I('easter-yellow'), I('easter-orange'), i); return; }
          fill(c, 'M-4-22L-2-19 0-23 2-19 4-22Q5.4-13 0-13-5.4-13-4-22Z', I(['easter-red', 'easter-violet', 'easter-orange', 'easter-pink'][i % 4]));
        });
      }
      hill(c, v, v.fl + v.u * 3, 1, 1.5, I('easter-soil'));
    },
    draw: function (c, t, v, front) {
      var k = v.u * .62 * small(v), wide = v.w >= 560, i, p, x, n;
      c.globalAlpha = .9;
      [[.14, .2, 1.1], [.6, .12, .8], [.86, .3, 1]].forEach(function (q, j) { x = q[0] * v.w + t * v.u * (.3 + j * .15); [[0, 0, 7, 3], [-5, 1, 5, 2.2], [5, 1, 5.4, 2.3], [1, -2, 4, 2.6]].forEach(function (o) { oval(c, x + o[0] * q[2] * v.u, q[1] * v.fl + o[1] * q[2] * v.u, o[2] * q[2] * v.u, o[3] * q[2] * v.u, I('easter-white')); }); });
      c.globalAlpha = 1;
      // Two rabbits sit up out of the grass, and stay.
      [[wide ? 2 / 7 : .25, 1, 1.4], [wide ? 5 / 7 : .75, -1, 3]].forEach(function (r) { p = ease((t - r[2]) / 2.2); rabbit(c, r[0] * v.w, v.fl - k * 12 + (1 - p) * k * 52, k * 1.2, r[1], t); });
      front();
      // The eggs come up out of the grass one by one.
      n = wide ? 7 : 4;
      for (i = 0; i < n; i++) {
        p = lit(t, 1 + ((i * 3) % n) * .7);
        if (p) { c.globalAlpha = p; egg(c, v.w * (i + .5) / n, v.fl + v.u * (1.6 - (i % 2) * 1.2), k * (.85 + (i % 3) * .14) * (.7 + .3 * p), i, (i % 2 ? .1 : -.12) + Math.sin(t * .9 + i) * .03); c.globalAlpha = 1; }
      }
      for (i = 0; i < 6; i++) {
        p = trip(t, 2 + i * 1.1, 7); if (p === null) continue;
        c.globalAlpha = inOut(p);
        at(c, v.w * (i % 2 ? 1 - p : p), v.fl * (.3 + rnd(i) * .35) + Math.sin(p * 11 + i) * v.u * 4, v.u * .3 * small(v), .2, function () {
          c.scale(.45 + .55 * Math.abs(Math.sin(t * 2.4 + i)), 1);
          fill(c, 'M0 0C-3-9-12-9-10-2-9 2-4 2 0 0-4 3-7 8-3 8.6-1 8 0 4 0 0 0 4 1 8 3 8.6 7 8 4 3 0 0 4 2 9 2 10-2 12-9 3-9 0 0Z', I(i % 2 ? 'easter-orange' : 'easter-violet'));
          line(c, 'M0-2V5', I('easter-line'), .8);
        });
      }
      c.globalAlpha = 1;
    }
  };

  /* ── PRIDE: the flags our community flies ────────────────────────────── */
  var RAINBOW = ['red', 'orange', 'yellow', 'green', 'blue', 'violet'];
  // Each from top to bottom; a number after a colour is how deep its stripe is.
  var FLAGS = [
    RAINBOW,
    ['sky', 'pink', 'white', 'pink', 'sky'],                          // trans
    ['magenta', 'magenta', 'purple', 'blue', 'blue'],                // bisexual
    ['yellow', 'white', 'purple', 'black'],                          // nonbinary
    ['black', 'grey', 'white', 'purple'],                            // asexual
    ['red', 'orange', 'white', 'pink', 'magenta'],                   // lesbian
    ['magenta', 'yellow', 'sky'],                                    // pansexual
    ['yellow', 'yellow']                                             // intersex, and its ring
  ];
  function flag(c, x, y, w, h, stripes, t, swell, ring) {
    // Cut down its length, so it can wave.
    var n = Math.max(6, Math.ceil(w / 5)), i, j, s = w / n, hh = h / stripes.length, dy;
    for (i = 0; i < n; i++) {
      dy = Math.sin(i / n * 5 - t * 1.3) * swell * (i / n);
      for (j = 0; j < stripes.length; j++) box(c, x + i * s, y + j * hh + dy, s + .7, hh + .7, I('pride-' + stripes[j]));
    }
    if (ring) { c.strokeStyle = I('pride-purple'); c.lineWidth = h * .1; c.beginPath(); c.arc(x + w / 2, y + h / 2 + Math.sin(2.5 - t * 1.3) * swell * .5, h * .25, 0, 7); c.stroke(); }
  }
  var pride = {
    words: 'Happy Pride', kicker: function () { return 'Come as you are'; },
    back: function (c, v) {
      var u = v.u, i, n = v.w < 560 ? 10 : 18, w = v.w / n, x = 0, j = 0, bw, bh;
      sky(c, v, [[0, I('pride-lcd')], [.8, I('pride-dusk')], [1, I('pride-dusk')]], I('pride-white'));
      for (; x < v.w; j++, x += bw) {
        bw = u * (9 + rnd(j + 20) * 8) * small(v); bh = u * (9 + rnd(j + 44) * 13);
        box(c, x, v.fl - bh, bw + 1, bh, I('pride-wall'));
        for (i = 0; i < 12; i++) { var a = x + bw * (.14 + (i % 3) * .27), b = v.fl - bh + u * (1.8 + Math.floor(i / 3) * 4.4); if (b < v.fl - u * 3 && rnd(j * 12 + i) > .35) box(c, a, b, bw * .18, u * 2.4, I('pride-yellow')); }
      }
      // the road, with a crossing painted in every colour
      box(c, 0, v.fl, v.w, v.h - v.fl, I('pride-black'));
      for (i = 0; i < n; i++) { c.fillStyle = I('pride-' + RAINBOW[i % 6]); c.beginPath(); c.moveTo(i * w + w * .1, v.fl + u); c.lineTo(i * w + w * .9, v.fl + u); c.lineTo(v.w / 2 + (i * w + w * .9 - v.w / 2) * 1.5, v.h); c.lineTo(v.w / 2 + (i * w + w * .1 - v.w / 2) * 1.5, v.h); c.fill(); }
    },
    draw: function (c, t, v) {
      var u = v.u, W = Math.min(v.w * .62, v.fl * .9), H = W * .56, x = (v.w - W) / 2, y = v.fl * .3, on = ease((t - 1) / 3.2), i, k = small(v);
      // The big one is run up its pole, and opens out.
      box(c, x - u * .9, y - u * 2, u * .9, v.fl - y + u * 2, I('pride-steel')); oval(c, x - u * .45, y - u * 2.4, u * .95, u * .95, I('pride-yellow'));
      c.save(); c.beginPath(); c.rect(x, 0, W * on, v.fl); c.clip(); flag(c, x, y, W, H, RAINBOW, t, W * .035); c.restore();
      swag(c, v, u * 1.2, v.fl * .09, v.w < 560 ? 2 : 4, I('pride-steel'), function (fx, fy, j) {
        var w = u * 3.4 * k, h = u * 3 * k, q = lit(t, .2 + (j % 8) * .25), f = FLAGS[j % 8];
        c.globalAlpha = q;
        if (q) flag(c, fx - w / 2, fy, w, h, f, t + j, h * .06, j % 8 === 7);
        c.globalAlpha = 1;
      });
      drift(c, t, v, 46, 5110, 11, function (fx, fy, j, p) { at(c, fx, fy, u * .5, p * 9 + j, function () { box(c, -1, -.5, 2, 1, I('pride-' + ['red', 'orange', 'yellow', 'green', 'sky', 'pink', 'white'][j % 7])); }); });
    }
  };

  /* ── JUNETEENTH: a star comes up ─────────────────────────────────────── */
  function pointed(n, inner, turn) {
    var d = '', i, a, r;
    for (i = 0; i < n * 2; i++) { a = (i / n - .5) * Math.PI + (turn || 0); r = i % 2 ? inner : 1; d += (i ? 'L' : 'M') + (Math.cos(a) * r).toFixed(3) + ' ' + (Math.sin(a) * r).toFixed(3); }
    return d + 'Z';
  }
  var juneteenth = {
    words: 'Happy Juneteenth', kicker: function () { return 'June 19, 1865'; },
    back: function (c, v) { sky(c, v, [[0, I('june-lcd')], [.45, I('june-sky')], [.72, I('june-violet')], [.86, I('june-orange')], [1, I('june-glow')]], I('june-steel')); },
    front: function (c, v) {
      var i, x, k = v.u * .42 * small(v), r;
      // The new horizon, and a field of red flowers on it.
      c.fillStyle = I('june-red'); c.beginPath(); r = v.w * 1.1; c.arc(v.w / 2, v.fl - v.u * 9 + r, r, 0, 7); c.fill();
      for (r = 0; r < 4; r++) for (i = 0, x = r % 2 ? -k * 4 : 0; x < v.w + k * 6; i++, x += k * (9 + r * 2)) {
        at(c, x + rnd(i + r * 50) * k * 4, v.fl + v.u * (-1.5 + r * 4.2) + rnd(i + r * 20) * v.u * 1.6, k * (.7 + r * .24), 0, function () {
          line(c, 'M0 12V0', I('june-leaf'), 1); fill(c, 'M0 10Q-6 7-6 3-1 4 0 10ZM0 10Q6 7 6 3 1 4 0 10Z', I('june-leaf'));
          bloom(c, 0, -2, 5.4, I((i + r) % 4 === 1 ? 'june-white' : 'june-bloom'), I('june-gold'), i);
        });
      }
    },
    draw: function (c, t, v, front) {
      var R = Math.min(v.w * .16, v.fl * .17), up = ease((t - .6) / 4.2), x = v.w / 2, y = v.fl * 1.02 + (v.fl * .47 - v.fl * 1.02) * up, on = lit(t, 3.4), i;
      glow(c, x, y, R * 3.4, I('june-glow'), .5 * up);
      // The burst round the star opens after it is up.
      c.globalAlpha = on;
      c.save(); c.translate(x, y); c.scale(R * (1.3 + .55 * on), R * (1.3 + .55 * on)); c.strokeStyle = I('june-white'); c.lineWidth = .035; c.lineJoin = 'round'; c.stroke(P(pointed(12, .8))); c.restore();
      for (i = 0; i < 12; i++) at(c, x, y, R, i * Math.PI / 6 + Math.PI / 12, function () { box(c, -.015, -2.5 - .12 * Math.sin(t * .9 + i), .03, .45, I('june-gold')); });
      c.globalAlpha = 1;
      at(c, x, y, R, 0, function () { fill(c, pointed(5, .382), I('june-white')); });
      front();
      swag(c, v, v.u * 1, v.fl * .06, v.w < 560 ? 2 : 5, I('june-steel'), function (fx, fy, j, all) {
        var q = lit(t, .3 + j / all * 2.5), w = v.u * 1.5 * small(v);
        c.globalAlpha = q; c.fillStyle = I(['june-red', 'june-white', 'june-blue'][j % 3]); c.beginPath(); c.moveTo(fx - w, fy); c.lineTo(fx + w, fy); c.lineTo(fx, fy + w * 2.1); c.fill(); c.globalAlpha = 1;
      });
    }
  };

  /* ── INDEPENDENCE DAY: New Year's fireworks' rules, over a lake ──────── */
  function julyInks() { var r = I('july-red'), w = I('july-white'), b = I('july-blue'); return { gold: w, pink: r, cyan: b, violet: w, green: r, orange: b }; }
  var july = {
    words: 'Happy Fourth of July', kicker: function () { return 'Fireworks with no bang'; },
    back: function (c, v) { sky(c, v, [[0, I('july-lcd')], [.7, I('july-sky')], [1, I('july-dusk')]], I('july-steel')); },
    front: function (c, v) {
      var y = v.fl * .84, i, x, u = v.u;
      // the far shore and its trees, over the water
      for (i = 0, x = -u * 2; x < v.w + u * 3; i++, x += u * 2.1) { c.fillStyle = I('july-line'); c.beginPath(); c.moveTo(x - u * 1.7, y + 1); c.lineTo(x, y - u * (3 + rnd(i) * 5)); c.lineTo(x + u * 1.7, y + 1); c.fill(); }
      box(c, 0, y - u * .8, v.w, u * 1.4, I('july-line'));
      // the near bank, a jetty and a little boat
      c.globalAlpha = .5; for (i = 0; i < 40; i++) box(c, rnd(i + 8) * v.w, y + u * 2 + rnd(i + 88) * (v.fl - y), u * (3 + rnd(i) * 6), Math.max(1, u * .12), I('july-blue')); c.globalAlpha = 1;
      hill(c, v, v.fl + u * 1.5, -1, 1, I('july-line'));
      at(c, v.w * .8, v.fl - u * 2, u * .5 * small(v), 0, function () { fill(c, 'M-14-3H14L10 3H-9Z', I('july-red')); line(c, 'M0-3V-22', I('july-steel'), 1); fill(c, 'M1-22V-6H12Z', I('july-white')); fill(c, 'M-1-18V-6H-8Z', I('july-steel-2')); });
    },
    draw: function (c, t, v, front) {
      var ink = julyInks(), y = v.fl * .84;
      function all(low) {
        if (v.still) STILL.forEach(function (i) { burst(c, SKY[i], i, BLOOM + .2, v.w, v.fl * 1.08, ink); });
        else SKY.forEach(function (b, i) { if (!low) rocket(c, b, t - b[0], v.w, v.fl * .95, ink); burst(c, b, i, t - b[0], v.w, v.fl * 1.08, ink); });
      }
      all();
      // And again, upside down, in the water.
      c.save(); c.beginPath(); c.rect(0, y, v.w, v.h - y); c.clip();
      box(c, 0, y, v.w, v.h - y, I('july-sky'));
      c.save(); c.translate(0, y * 1.36); c.scale(1, -.36); all(true); c.restore();
      c.globalAlpha = .55; box(c, 0, y, v.w, v.h - y, I('july-lcd')); c.globalAlpha = 1;
      c.restore();
      front();
    }
  };

  /* ── DISABILITY PRIDE: Ann Magill's flag, and what we go about with ──── */
  // From the lower left: red, gold, white, blue, green, as she drew them.
  var BANDS = ['disability-red', 'disability-gold', 'disability-white', 'disability-blue', 'disability-green'];
  var disability = {
    words: 'Disability Pride', kicker: function () { return 'All of us, as we are'; },
    back: function (c, v) { sky(c, v, [[0, I('disability-lcd')], [1, I('disability-sky')]]); box(c, 0, v.fl, v.w, v.h - v.fl, I('disability-soil')); },
    draw: function (c, t, v) {
      var k = v.u * .62 * small(v), y = v.fl + v.u * .6, L = Math.sqrt(v.w * v.w + v.fl * v.fl), a = Math.atan2(v.fl * .58, v.w), w = Math.min(v.w, v.fl) * .085, wide = v.w >= 560, i, g;
      // The five bands come down across the dark, one after another.
      c.save(); c.beginPath(); c.rect(0, 0, v.w, v.fl); c.clip(); c.rotate(a);
      BANDS.forEach(function (ink, j) { var p = ease((t - .6 - j * .55) / 3); box(c, -w * 4, (2.5 - j) * w, (L + w * 8) * p, w + .7, I(ink)); });
      c.restore();
      box(c, 0, v.fl, v.w, v.u * .5, I('disability-steel'));
      function stand(x, when, fn) {
        g = lit(t, when); if (!g) return;
        c.globalAlpha = g; at(c, x, y, k, 0, fn); c.globalAlpha = 1;
      }
      var steel = I('disability-steel'), dark = I('disability-line');
      // a wheelchair, with ribbons in its wheel
      stand(v.w * (wide ? .5 : .5), 2.6, function () {
        line(c, 'M-9-30V-15H8L11-3M-9-26H-13M-9-20H6', steel, 1.6);
        fill(c, 'M-10-30H-7V-15H-10ZM-9-16.6H9V-13.4H-9Z', I('disability-red'));
        line(c, 'M11-3H16', steel, 1.6);
        c.strokeStyle = steel; c.lineWidth = 1.7; c.beginPath(); c.arc(-3, -10, 10, 0, 7); c.stroke();
        c.beginPath(); c.arc(10, -2.6, 2.6, 0, 7); c.stroke();
        for (i = 0; i < 10; i++) at(c, -3, -10, 1, i * Math.PI / 5 + t * .12, function () { line(c, 'M0-1V-9', I(BANDS[i % 5]), 1.1); });
        oval(c, -3, -10, 1.6, 1.6, steel);
      });
      // a white cane, leaning with a folding stick beside it
      stand(v.w * (wide ? .3 : .2), 3.6, function () { line(c, 'M-4-1L4-36', I('disability-white'), 1.8); line(c, 'M-4-1L-2.4-8', I('disability-red'), 1.9); line(c, 'M4-36L5.2-41', dark, 2.4); line(c, 'M12-1V-27Q12-33 7-33', I('disability-gold'), 2); oval(c, 12, -1, 1.5, 1, steel); });
      // forearm crutches
      stand(v.w * (wide ? .7 : .81), 4.4, function () { [-6, 5].forEach(function (x, j) { at(c, x, 0, 1, j ? .1 : -.06, function () { line(c, 'M0-1V-37', I('disability-blue'), 1.9); line(c, 'M0-26H6', steel, 2.4); line(c, 'M-3.6-43Q-4.4-37.4 0-37 4.4-37.4 3.6-43', I('disability-blue'), 2); oval(c, 0, -1, 1.7, 1.2, dark); }); }); });
      if (wide) {
        // ear defenders on a stand, and a talker that says something
        stand(v.w * .13, 5.2, function () { line(c, 'M0 0V-20M-5-.4H5', steel, 1.5); line(c, 'M-10-18A10 11 0 0 1 10-18', I('disability-green'), 2.2); oval(c, -10, -16, 3.6, 5.4, I('disability-green')); oval(c, 10, -16, 3.6, 5.4, I('disability-green')); });
        stand(v.w * .87, 6, function () {
          fill(c, 'M-15-24H15V-2H-15Z', dark); line(c, 'M-15-24H15V-2H-15Z', steel, 1.2);
          for (i = 0; i < 12; i++) box(c, -13 + (i % 4) * 6.7, -22 + Math.floor(i / 4) * 6.4, 5.6, 5.2, I(BANDS[(i * 2 + 1) % 5]));
          line(c, 'M-9-2L-11 0M9-2L11 0', steel, 1.4);
        });
      }
      drift(c, t, v, 30, 6110, 13, function (x, fy, j, p) { at(c, x, fy, v.u * .45, p * 7 + j, function () { box(c, -1, -.5, 2, 1, I(BANDS[j % 5])); }); });
    }
  };

  var SHOWS = { halloween: halloween, muertos: muertos, diwali: diwali, thanksgiving: thanksgiving, hanukkah: hanukkah, christmas: christmas, kwanzaa: kwanzaa, newyear: newyear, lunar: lunar,
    valentine: valentine, stpatrick: stpatrick, eid: eid, passover: passover, holi: holi, easter: easter, pride: pride, juneteenth: juneteenth, july: july, disability: disability };
  var STOOD = 9;   // the moment of each show its still picture is

  /* One canvas and the sign under it. What stands still is drawn once for each
     size of window, in two layers, and only what moves is drawn again. */
  function run(into, still, show, n) {
    var cv = el('canvas', 'cheer-sky'), c = cv.getContext('2d'), v, k, back, front, began = 0;
    into.appendChild(cv);
    var sign = el('div', 'cheer-sign');
    sign.appendChild(el('span', 'cheer-kicker', show.kicker(n)));
    sign.appendChild(el('span', 'cheer-words', show.words));
    // The greeting in the languages of some who keep it, each in its own letters.
    if (show.more) {
      var more = el('span', 'cheer-more');
      show.more.forEach(function (m) { var w = el('span', '', m[1]); w.lang = m[0]; more.appendChild(w); });
      sign.appendChild(more);
    }
    sign.appendChild(el('span', 'cheer-way', 'Press anywhere to go back to the chat'));
    into.appendChild(sign);

    function layer(fn) {
      var l = document.createElement('canvas'), lc = l.getContext('2d');
      l.width = cv.width; l.height = cv.height;
      lc.scale(k, k);
      fn(lc, v);
      return l;
    }
    function size() {
      var w = window.innerWidth, h = window.innerHeight, fl = sign.offsetTop - Math.max(10, h * .02);
      inks = {};
      k = Math.min(2, window.devicePixelRatio || 1);
      cv.width = Math.round(w * k); cv.height = Math.round(h * k);
      // fl is the line everything stands on, just over the sign; u is a hundredth of the picture.
      v = { w: w, h: h, fl: fl, u: Math.min(w, fl * 1.5) / 100, sx0: (w - sign.offsetWidth) / 2, still: still, n: n };
      back = layer(show.back);
      front = show.front ? layer(show.front) : null;
    }
    function put(l) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(l, 0, 0); c.restore(); }
    function draw(t) {
      c.setTransform(k, 0, 0, k, 0, 0);
      c.globalAlpha = 1;
      put(back);
      show.draw(c, t, v, function () { put(front); });
    }
    function tick(now) {
      if (!host) return;
      if (!began) began = now;
      draw((now - began) / 1000);
      frame = requestAnimationFrame(tick);
    }
    function resized() { if (!host) return; size(); if (still) draw(STOOD); }
    size();
    if (still) draw(STOOD);
    else frame = requestAnimationFrame(tick);
    window.addEventListener('resize', resized);
    // The sign's own typeface may make it taller, and everything stands over it.
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(resized);
    return function () { cancelAnimationFrame(frame); window.removeEventListener('resize', resized); };
  }

  /* ── ANY SEASON ──────────────────────────────────────────────────────── */
  function calm() {
    var d = document.documentElement;
    return d.hasAttribute('data-low') || d.getAttribute('data-intensity') === 'gentle';
  }

  // Answers whether it is a still picture, or null when nothing was put up.
  // n is which day of the season it is, from cb.js.
  function play(key, n) {
    if (host || document.hidden || !Object.prototype.hasOwnProperty.call(SHOWS, key)) return null;
    var still = calm();
    host = el('div');
    host.setAttribute('data-love-cheer', key);
    host.setAttribute('aria-hidden', 'true');
    var root = host.attachShadow({ mode: 'open' });
    var sheet = el('link');
    sheet.rel = 'stylesheet';
    sheet.href = '/cheer.css?v=62d7ceed46';
    root.appendChild(sheet);
    stage = el('div', 'cheer cheer--' + key + (still ? ' cheer--still' : ''));
    stage.style.visibility = 'hidden';   // until the stylesheet is here
    root.appendChild(stage);
    document.body.appendChild(host);
    sheet.addEventListener('error', remove);
    sheet.addEventListener('load', function () {
      if (!host) return;
      stage.style.visibility = '';
      tidy = run(stage, still, SHOWS[key], n || 1);
      void stage.offsetWidth;
      stage.classList.add('is-on');
      timer = setTimeout(leave, LIFE);
    });
    document.addEventListener('keydown', onKey, true);
    stage.addEventListener('click', leave);
    document.addEventListener('visibilitychange', onHidden);
    document.addEventListener('love-intensity', leave);
    document.addEventListener('love-low', leave);
    return still;
  }

  function onKey(e) {
    if (e.repeat || /^(Shift|Control|Alt|Meta|CapsLock)$/.test(e.key)) return;
    // These three would press or shut something behind it, unseen.
    if (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') { e.preventDefault(); e.stopPropagation(); }
    leave();
  }
  function onHidden() { if (document.hidden) remove(); }

  function leave() {
    if (!host || gone) return;
    clearTimeout(timer);
    stage.classList.add('is-leaving');
    gone = setTimeout(remove, stage.classList.contains('cheer--still') ? 0 : 700);
  }
  function remove() {
    clearTimeout(timer);
    clearTimeout(gone);
    gone = 0;
    if (tidy) tidy();
    tidy = null;
    document.removeEventListener('keydown', onKey, true);
    document.removeEventListener('visibilitychange', onHidden);
    document.removeEventListener('love-intensity', leave);
    document.removeEventListener('love-low', leave);
    if (host && host.parentNode) host.parentNode.removeChild(host);
    host = null;
    stage = null;
  }

  window.loveCheer = { play: play, leave: leave };
})();
