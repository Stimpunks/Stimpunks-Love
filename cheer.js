/* =============================================================================
   Seasonal cheer: a full screen of something for the season, over the chat,
   when somebody presses the cheer button on the chat page's bar.

   Ryan's ask, 2027-01-01: "a 'Seasonal Cheer Button' in the button bar at the
   top of /chat that invokes a full screen animation like we do for profiles.
   For new year's, let's do a fireworks animation." Which season it is, and the
   days it runs, are CHEERS in cb.js, because the button has to know before this
   file is fetched; what each one looks like is SHOWS here, by the same key. A
   new season is an entry in each, and tools/check-cheer.py holds them together.

   NEW YEAR'S is the profile effect's (profile.js, effect:newyear) grown to the
   size of a window, in the same declared --cb-newyear-* inks: fireworks over
   the street's roofs at midnight, and Happy New Year on a sign.

   What it promises, each of which tools/check-cheer.py holds:

     · IT PLAYS ONLY WHEN SOMEBODY PRESSES THE BUTTON, on their own screen and
       nobody else's. Never on arriving, never at midnight by itself.
     · NOTHING FLASHES, WHICH IS WHAT FIREWORKS DO. Each one opens over BLOOM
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
  var INKS = ['bar', 'case', 'lcd', 'sky', 'steel', 'gold', 'silver', 'pink', 'cyan', 'violet', 'green', 'orange'];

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
    glow.addColorStop(1, 'transparent');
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
  function night(w, h, k, ink) {
    var back = document.createElement('canvas'), c, i, x, y, bw, bh, u = Math.max(26, Math.min(w, h) * .07), j, n;
    back.width = Math.round(w * k); back.height = Math.round(h * k);
    c = back.getContext('2d');
    c.scale(k, k);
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
    return back;
  }

  function newyear(box, still) {
    var cv = el('canvas', 'cheer-sky'), c = cv.getContext('2d'), ink = {}, back, w, h, k, began = 0;
    box.appendChild(cv);
    var sign = el('div', 'cheer-sign');
    // On the last day of the old year it is the next one that is wished.
    var now = new Date();
    sign.appendChild(el('span', 'cheer-kicker', String(now.getFullYear() + (now.getMonth() === 11 ? 1 : 0))));
    sign.appendChild(el('span', 'cheer-words', 'Happy New Year'));
    sign.appendChild(el('span', 'cheer-way', 'Press anywhere to go back to the chat'));
    box.appendChild(sign);

    function size() {
      var css = getComputedStyle(document.documentElement);
      INKS.forEach(function (n) { ink[n] = css.getPropertyValue('--cb-newyear-' + n).trim(); });
      w = window.innerWidth; h = window.innerHeight; k = Math.min(2, window.devicePixelRatio || 1);
      cv.width = Math.round(w * k); cv.height = Math.round(h * k);
      back = night(w, h, k, ink);
    }
    function draw(t) {
      c.setTransform(1, 0, 0, 1, 0, 0);
      c.globalAlpha = 1;
      c.drawImage(back, 0, 0);
      c.setTransform(k, 0, 0, k, 0, 0);
      if (still) STILL.forEach(function (i) { burst(c, SKY[i], i, BLOOM + .2, w, h, ink); });
      else SKY.forEach(function (b, i) { rocket(c, b, t - b[0], w, h, ink); burst(c, b, i, t - b[0], w, h, ink); });
    }
    function tick(now) {
      if (!host) return;
      if (!began) began = now;
      draw((now - began) / 1000);
      frame = requestAnimationFrame(tick);
    }
    function resized() { size(); if (still) draw(0); }
    size();
    if (still) draw(0);
    else frame = requestAnimationFrame(tick);
    window.addEventListener('resize', resized);
    return function () { cancelAnimationFrame(frame); window.removeEventListener('resize', resized); };
  }

  var SHOWS = { newyear: newyear };

  /* ── ANY SEASON ──────────────────────────────────────────────────────── */
  function calm() {
    var d = document.documentElement;
    return d.hasAttribute('data-low') || d.getAttribute('data-intensity') === 'gentle';
  }

  // Answers whether it is a still picture, or null when nothing was put up.
  function play(key) {
    if (host || document.hidden || !Object.prototype.hasOwnProperty.call(SHOWS, key)) return null;
    var still = calm();
    host = el('div');
    host.setAttribute('data-love-cheer', key);
    host.setAttribute('aria-hidden', 'true');
    var root = host.attachShadow({ mode: 'open' });
    var sheet = el('link');
    sheet.rel = 'stylesheet';
    sheet.href = '/cheer.css?v=19b71fbe91';
    root.appendChild(sheet);
    stage = el('div', 'cheer' + (still ? ' cheer--still' : ''));
    stage.style.visibility = 'hidden';   // until the stylesheet is here
    root.appendChild(stage);
    document.body.appendChild(host);
    sheet.addEventListener('error', remove);
    sheet.addEventListener('load', function () {
      if (!host) return;
      stage.style.visibility = '';
      tidy = SHOWS[key](stage, still);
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
