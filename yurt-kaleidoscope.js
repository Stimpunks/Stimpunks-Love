/* The Kaleidoscope in the Faery Yurt (Helen Edgar's ask, 2026-12-11: "kaleidoscope
   mandala painter"). Two things in one round glass:

   PAINT A MANDALA. Every stroke is drawn again in every part of the circle and
   mirrored, so whatever you draw comes out even all the way round. A pointer
   draws by dragging; a keyboard draws with the arrow keys once the glass has
   the keyboard, with Space or Enter to put the brush down and lift it; and
   Paint one for me makes a whole one at a press.

   LOOK THROUGH THE KALEIDOSCOPE. One of the yurt's own real photographs is cut
   into a wedge and mirrored round the circle, the way the mirrors in a real
   one do it. Turn it shows a different part. Let it turn slowly turns it by
   itself, never quicker than once round in TURN seconds, only after that
   press, only at Regular and MAX, and it stops when the tab is hidden.

   The colours are the yurt's own, read off the page, because a canvas cannot
   take a custom property. It keeps nothing and sends nothing: Save it as a
   picture is a download to your own device. Nothing here flashes, and nothing
   moves unless you are drawing or have asked it to turn. */
(function () {
  'use strict';
  var box = document.querySelector('[data-yurt-kal]');
  if (!box) return;
  var canvas = box.querySelector('[data-kal-glass]');
  var controls = box.querySelector('[data-kal-controls]');
  var said = box.querySelector('[data-kal-said]');
  if (!canvas || !canvas.getContext || !controls) return;
  var ctx = canvas.getContext('2d');
  var W = canvas.width, C = W / 2, RIM = C - 6;
  var TURN = 90;                               // seconds for once round, at its quickest
  var root = document.documentElement;
  var css = getComputedStyle(root);
  function ink(name) { return css.getPropertyValue(name).trim() || 'black'; }
  var GROUND = ink('--hearth');
  var INKS = Array.prototype.map.call(box.querySelectorAll('[data-kal-ink]'), function (b) {
    return { btn: b, name: b.getAttribute('data-kal-ink'), says: b.textContent.trim(), value: ink(b.getAttribute('data-kal-ink')) };
  });
  var parts = 8, colour = INKS[0], width = 6, mode = 'paint';
  var undo = [], pen = { x: C, y: C - 120, down: false }, turning = 0, angle = 0, shift = 0, picture = null, last = 0;

  function say(w) { if (said) said.textContent = w; }
  function level() { return root.hasAttribute('data-low') ? 'gentle' : (root.getAttribute('data-intensity') || 'regular'); }
  function clear() {
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, W, W);
    ctx.beginPath(); ctx.arc(C, C, RIM, 0, Math.PI * 2); ctx.fillStyle = GROUND; ctx.fill();
    ctx.restore();
  }
  function clip() { ctx.beginPath(); ctx.arc(C, C, RIM, 0, Math.PI * 2); ctx.clip(); }
  function keep() {
    try { undo.push(ctx.getImageData(0, 0, W, W)); if (undo.length > 12) undo.shift(); } catch (e) { /* no room: no undo */ }
  }
  // One stroke from a to b, drawn in every part of the circle and its mirror.
  function stroke(ax, ay, bx, by, col, wd) {
    ctx.save(); clip();
    ctx.strokeStyle = col; ctx.lineWidth = wd; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (var i = 0; i < parts; i++) {
      for (var m = 0; m < 2; m++) {
        ctx.save();
        ctx.translate(C, C); ctx.rotate(i * Math.PI * 2 / parts); if (m) ctx.scale(1, -1);
        ctx.beginPath(); ctx.moveTo(ax - C, ay - C); ctx.lineTo(bx - C, by - C); ctx.stroke();
        ctx.restore();
      }
    }
    ctx.restore();
  }
  function dot(x, y, col, wd) { stroke(x, y, x + 0.01, y + 0.01, col, wd); }
  function at(e) {
    var r = canvas.getBoundingClientRect();
    return { x: (e.clientX - r.left) * W / r.width, y: (e.clientY - r.top) * W / r.height };
  }

  /* PAINTING, by pointer */
  var dragging = false, from = null;
  canvas.addEventListener('pointerdown', function (e) {
    if (mode !== 'paint') return;
    e.preventDefault(); keep(); dragging = true; from = at(e);
    try { canvas.setPointerCapture(e.pointerId); } catch (x) { /* fine */ }
    dot(from.x, from.y, colour.value, width);
  });
  canvas.addEventListener('pointermove', function (e) {
    if (!dragging) return;
    var p = at(e); stroke(from.x, from.y, p.x, p.y, colour.value, width); from = p;
  });
  function lift() { if (dragging) { dragging = false; say('Painted, in ' + colour.says.toLowerCase() + ', ' + parts + ' times round and mirrored.'); } }
  canvas.addEventListener('pointerup', lift);
  canvas.addEventListener('pointercancel', lift);
  /* PAINTING, by keyboard */
  canvas.addEventListener('keydown', function (e) {
    if (mode !== 'paint') return;
    var step = e.shiftKey ? 30 : 10, dx = 0, dy = 0;
    if (e.key === 'ArrowLeft') dx = -step; else if (e.key === 'ArrowRight') dx = step;
    else if (e.key === 'ArrowUp') dy = -step; else if (e.key === 'ArrowDown') dy = step;
    else if (e.key === ' ' || e.key === 'Enter') {
      e.preventDefault(); pen.down = !pen.down;
      if (pen.down) { keep(); dot(pen.x, pen.y, colour.value, width); }
      say(pen.down ? 'The brush is down. The arrow keys paint now; Space lifts it.' : 'The brush is lifted. The arrow keys move it without painting.');
      return;
    } else return;
    e.preventDefault();
    var nx = Math.max(C - RIM, Math.min(C + RIM, pen.x + dx)), ny = Math.max(C - RIM, Math.min(C + RIM, pen.y + dy));
    if (pen.down) stroke(pen.x, pen.y, nx, ny, colour.value, width);
    pen.x = nx; pen.y = ny;
  });

  /* A whole mandala at a press, out of the same strokes a hand would make. */
  function paintOne() {
    keep(); clear();
    var rings = 5 + Math.floor(Math.random() * 3), used = [];
    for (var r = 0; r < rings; r++) {
      var c = INKS[Math.floor(Math.random() * INKS.length)], rad = 30 + (RIM - 50) * (r + 0.5) / rings;
      var kind = Math.floor(Math.random() * 4), a0 = Math.random() * 0.5, wd = 3 + Math.random() * 7;
      if (used.indexOf(c.says.toLowerCase()) < 0) used.push(c.says.toLowerCase());
      var span = Math.PI / parts, steps = 14, px = null, py = null;
      for (var s = 0; s <= steps; s++) {
        var t = s / steps, a = a0 * span + t * span * 0.96, rr = rad;
        if (kind === 0) rr = rad + Math.sin(t * Math.PI) * 30;            // a petal
        else if (kind === 1) rr = rad + (s % 2 ? 16 : -16);               // a zigzag
        else if (kind === 2) rr = rad - Math.sin(t * Math.PI) * 26;       // a scallop
        var x = C + rr * Math.cos(a), y = C + rr * Math.sin(a);
        if (kind === 3) { if (s % 3 === 0) dot(x, y, c.value, wd + 5); }   // beads
        else if (px !== null) stroke(px, py, x, y, c.value, wd);
        px = x; py = y;
      }
    }
    dot(C, C, INKS[0].value, 16);
    say('Painted one for you: ' + parts + ' parts, in ' + used.join(', ') + '. Paint over it, or press again for another.');
  }

  /* LOOKING THROUGH: a wedge of a real photograph, mirrored round. */
  function look() {
    if (!picture || !picture.complete || !picture.naturalWidth) return;
    clear();
    var n = parts, wedge = Math.PI / n, iw = picture.naturalWidth, ih = picture.naturalHeight;
    var reach = Math.min(iw, ih) * 0.5, sc = RIM / (reach * 0.72);
    var ox = iw / 2 + Math.cos(shift) * reach * 0.22, oy = ih / 2 + Math.sin(shift * 1.3) * reach * 0.22;
    ctx.save(); clip();
    for (var i = 0; i < n * 2; i++) {
      ctx.save();
      ctx.translate(C, C);
      // Every other wedge is the one before it in a mirror, so it is turned
      // one wedge further on and flipped back over its own edge.
      if (i % 2) { ctx.rotate((i + 1) * wedge); ctx.scale(1, -1); } else ctx.rotate(i * wedge);
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.arc(0, 0, RIM + 2, -0.004, wedge + 0.004); ctx.closePath(); ctx.clip();
      ctx.rotate(angle); ctx.scale(sc, sc);
      ctx.drawImage(picture, -ox, -oy);
      ctx.restore();
    }
    ctx.restore();
  }
  function turnOnce() { angle = Math.random() * Math.PI * 2; shift = Math.random() * Math.PI * 2; look(); }
  function stopTurning(words) {
    if (!turning) return;
    cancelAnimationFrame(turning); turning = 0; last = 0;
    var b = box.querySelector('[data-kal-drift]');
    if (b) { b.setAttribute('aria-pressed', 'false'); b.textContent = 'Let it turn slowly'; }
    if (words) say(words);
  }
  function frame(t) {
    if (!turning) return;
    if (document.hidden || level() === 'gentle' || mode !== 'look') { stopTurning('The kaleidoscope has stopped turning.'); return; }
    if (last) { var dt = Math.min(0.1, (t - last) / 1000); angle += dt * Math.PI * 2 / TURN; shift += dt * Math.PI * 2 / (TURN * 2.3); }
    last = t; look();
    turning = requestAnimationFrame(frame);
  }

  function setMode(m) {
    mode = m; stopTurning();
    box.setAttribute('data-kal-mode', m);
    Array.prototype.forEach.call(box.querySelectorAll('[data-kal-mode-btn]'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-kal-mode-btn') === m ? 'true' : 'false');
    });
    Array.prototype.forEach.call(box.querySelectorAll('[data-kal-for]'), function (g) { g.hidden = g.getAttribute('data-kal-for') !== m; });
    canvas.setAttribute('aria-label', m === 'paint'
      ? 'The glass, for painting. Drag to paint, or use the arrow keys, with Space to put the brush down and lift it.'
      : 'The glass, showing a photograph through the kaleidoscope.');
  }
  box.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null;
    if (!b || !box.contains(b)) return;
    if (b.hasAttribute('data-kal-mode-btn')) {
      setMode(b.getAttribute('data-kal-mode-btn'));
      if (mode === 'paint') { clear(); say('A clean glass. Everything you paint is drawn ' + parts + ' times round and mirrored.'); }
      else {
        var first = box.querySelector('[data-kal-pic][aria-pressed="true"]') || box.querySelector('[data-kal-pic]');
        if (first) first.click();
      }
    } else if (b.hasAttribute('data-kal-parts')) {
      parts = +b.getAttribute('data-kal-parts');
      Array.prototype.forEach.call(box.querySelectorAll('[data-kal-parts]'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      if (mode === 'look') look();
      say('In ' + parts + ' parts now' + (mode === 'paint' ? ', for what you paint next.' : '.'));
    } else if (b.hasAttribute('data-kal-ink')) {
      INKS.forEach(function (i) { if (i.btn === b) colour = i; i.btn.setAttribute('aria-pressed', i.btn === b ? 'true' : 'false'); });
      say('Painting in ' + colour.says.toLowerCase() + '.');
    } else if (b.hasAttribute('data-kal-width')) {
      width = +b.getAttribute('data-kal-width');
      Array.prototype.forEach.call(box.querySelectorAll('[data-kal-width]'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      say('A ' + b.textContent.trim().toLowerCase() + ' brush.');
    } else if (b.hasAttribute('data-kal-one')) paintOne();
    else if (b.hasAttribute('data-kal-undo')) {
      var img = undo.pop();
      if (img) { ctx.putImageData(img, 0, 0); say('Taken back.'); } else say('Nothing to take back.');
    } else if (b.hasAttribute('data-kal-clear')) { keep(); clear(); say('A clean glass.'); }
    else if (b.hasAttribute('data-kal-pic')) {
      if (mode !== 'look') setMode('look');
      Array.prototype.forEach.call(box.querySelectorAll('[data-kal-pic]'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var img2 = new Image();
      img2.onload = function () { picture = img2; turnOnce(); say('Looking at ' + b.getAttribute('data-kal-says') + ' through the kaleidoscope, in ' + parts + ' parts. ' + b.getAttribute('data-kal-credit')); };
      img2.onerror = function () { say('That picture would not come just now.'); };
      img2.src = b.getAttribute('data-kal-pic');
    } else if (b.hasAttribute('data-kal-turn')) { turnOnce(); say('Turned. A different part of the picture is in the glass.'); }
    else if (b.hasAttribute('data-kal-drift')) {
      if (turning) { stopTurning('The kaleidoscope is still again.'); return; }
      if (level() === 'gentle') { say('At Gentle the kaleidoscope does not turn by itself. Turn it is still there, a press at a time.'); return; }
      if (!picture) return;
      b.setAttribute('aria-pressed', 'true'); b.textContent = 'Hold it still';
      say('Turning, very slowly: once round takes a minute and a half.');
      turning = requestAnimationFrame(frame);
    } else if (b.hasAttribute('data-kal-save')) {
      try {
        var a = document.createElement('a');
        a.download = mode === 'paint' ? 'my-mandala.png' : 'through-the-kaleidoscope.png';
        a.href = canvas.toDataURL('image/png');
        document.body.appendChild(a); a.click(); document.body.removeChild(a);
        say('Saved to your own device as a picture. Nothing was sent anywhere.');
      } catch (x) { say('This browser would not save it.'); }
    }
  });
  document.addEventListener('love-intensity', function () { if (turning && level() === 'gentle') stopTurning('The kaleidoscope has stopped turning.'); });
  document.addEventListener('love-low', function () { if (turning && level() === 'gentle') stopTurning('The kaleidoscope has stopped turning.'); });
  controls.hidden = false;
  Array.prototype.forEach.call(box.querySelectorAll('[data-kal-pic]'), function (b) { b.hidden = false; });
  canvas.tabIndex = 0;
  setMode('paint'); clear();
})();
