/* The Star Window in the Faery Yurt (Helen Edgar's ask, 2026-12-11): the sky
   over the yurt for a date, a time and a place, looking straight up through
   the crown. North is at the top and east is on the left, as it is when you
   lie on your back with your head to the north.

   Nothing is fetched until Open the star window is pressed; then one file of
   our own, yurt-stars.json, the stars the eye can see and the lines of the
   constellations (written by tools/make-yurt-stars.py). The place is the Moon
   Calendar's (yurt-moon.js keeps it; this only reads it, through
   window.loveYurtMoon), and this keeps nothing and sends nothing itself. Where
   each star stands is arithmetic: sidereal time from the date, then each
   star's height and bearing from its place in the catalogue. It is right to
   about a degree, which is a chart to find things by and not an almanac.

   Nothing in it moves by itself below MAX GLITTER, where the brightest stars
   twinkle (love.css §14). The chart is a picture; everything it shows is also
   said in words under it, and every constellation is a button in a list. */
(function () {
  'use strict';
  var box = document.querySelector('[data-yurt-stars]');
  if (!box) return;
  var open = box.querySelector('[data-stars-open]');
  var panel = box.querySelector('[data-stars-panel]');
  var sky = box.querySelector('[data-stars-sky]');
  var said = box.querySelector('[data-stars-said]');
  var whenP = box.querySelector('[data-stars-when]');
  var list = box.querySelector('[data-stars-list]');
  var story = box.querySelector('[data-stars-story]');
  if (!open || !panel || !sky) return;
  var NS = 'http://www.w3.org/2000/svg', RAD = Math.PI / 180, DAY = 86400000, HOUR = 3600000;
  var R = 300, C = 320;                       // the chart's radius and centre, in its own units
  var data = null, when = 0, picked = '';
  var stories = {};
  Array.prototype.forEach.call(box.querySelectorAll('[data-stars-tale]'), function (li) {
    stories[li.getAttribute('data-stars-tale')] = li.textContent;
  });

  function place() {
    var m = window.loveYurtMoon;
    var w = m && m.where ? m.where() : null;
    return w || { name: 'Birmingham', lat: 52.48, lon: -1.9, tz: 'Europe/London' };
  }
  function clock(ms) {
    var m = window.loveYurtMoon;
    if (m && m.clock) return m.clock(ms);
    var d = new Date(ms);
    return (d.getHours() < 10 ? '0' : '') + d.getHours() + ':' + (d.getMinutes() < 10 ? '0' : '') + d.getMinutes();
  }
  function tonight(hour) {
    var m = window.loveYurtMoon;
    if (m && m.today) return m.today() + hour * HOUR;
    var d = new Date();
    return new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime() + hour * HOUR;
  }
  function el(name, attrs, text) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) if (Object.prototype.hasOwnProperty.call(attrs, k)) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }
  function norm(a) { a = a % 360; return a < 0 ? a + 360 : a; }
  // Local sidereal time, in degrees, for a moment and an east longitude.
  function lst(ms, lon) { return norm(280.46061837 + 360.98564736629 * (ms / DAY + 2440587.5 - 2451545) + lon); }
  // Where a star stands: its height above the horizon and its bearing from north, both in degrees.
  function stand(ra, dec, T, lat) {
    var H = (T - ra) * RAD, d = dec * RAD, l = lat * RAD;
    var alt = Math.asin(Math.sin(d) * Math.sin(l) + Math.cos(d) * Math.cos(l) * Math.cos(H));
    var az = Math.atan2(-Math.cos(d) * Math.sin(H), Math.sin(d) * Math.cos(l) - Math.cos(d) * Math.sin(l) * Math.cos(H));
    return { alt: alt / RAD, az: norm(az / RAD) };
  }
  // Onto the chart: the point overhead in the middle, the horizon round the rim, east on the left.
  function spot(s) {
    var r = (90 - s.alt) / 90 * R;
    return { x: C - r * Math.sin(s.az * RAD), y: C - r * Math.cos(s.az * RAD) };
  }
  function compass(az) { return ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][Math.round(az / 45) % 8]; }
  function height(alt) { return alt > 65 ? 'almost overhead' : alt > 35 ? 'high' : alt > 15 ? 'part way up' : 'low'; }

  function draw() {
    var w = place(), T = lst(when, w.lon);
    while (sky.firstChild) sky.removeChild(sky.firstChild);
    sky.appendChild(el('circle', { cx: C, cy: C, r: R + 12, 'class': 'yurt-stars__ring' }));
    sky.appendChild(el('circle', { cx: C, cy: C, r: R, 'class': 'yurt-stars__night' }));
    [['N', 0], ['E', 90], ['S', 180], ['W', 270]].forEach(function (c) {
      var p = spot({ alt: -5.5, az: c[1] });
      sky.appendChild(el('text', { x: p.x, y: p.y + 5, 'class': 'yurt-stars__point', 'text-anchor': 'middle' }, c[0]));
    });
    var up = [];
    Object.keys(data.lines).forEach(function (id) {
      var g = el('g', { 'class': 'yurt-stars__lines' + (id === picked ? ' is-picked' : ''), 'data-con': id });
      var seen = 0, all = 0;
      data.lines[id].forEach(function (seg) {
        var d = '', pen = false;
        seg.forEach(function (pt) {
          var s = stand(pt[0], pt[1], T, w.lat);
          all++;
          if (s.alt > 0) { var p = spot(s); d += (pen ? 'L' : 'M') + p.x.toFixed(1) + ' ' + p.y.toFixed(1); pen = true; seen++; }
          else pen = false;
        });
        if (d.indexOf('L') > 0) g.appendChild(el('path', { d: d }));
      });
      sky.appendChild(g);
      var c = data.constellations[id];
      if (c && seen * 2 > all) {
        var at = stand(c.at[0], c.at[1], T, w.lat);
        up.push({ id: id, name: c.name, en: c.en, alt: at.alt, az: at.az });
      }
    });
    data.stars.forEach(function (st) {
      var s = stand(st[0], st[1], T, w.lat);
      if (s.alt <= 0) return;
      var p = spot(s), m = st[2];
      var r = m < 0 ? 4.4 : m < 1 ? 3.6 : m < 2 ? 2.8 : m < 3 ? 2.1 : m < 4 ? 1.5 : 1.05;
      sky.appendChild(el('circle', { cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: r,
        'class': 'yurt-stars__star' + (m < 1.6 ? ' yurt-stars__star--bright' : ''), style: 'animation-delay:' + ((st[0] * 7) % 5).toFixed(1) + 's' }));
      if (st[3] && s.alt > 6) sky.appendChild(el('text', { x: (p.x + r + 4).toFixed(1), y: (p.y + 4).toFixed(1), 'class': 'yurt-stars__name' }, st[3]));
    });
    up.forEach(function (u) {
      if (u.id !== picked || u.alt < 4) return;
      var p = spot(u);
      sky.appendChild(el('text', { x: p.x.toFixed(1), y: p.y.toFixed(1), 'class': 'yurt-stars__con', 'text-anchor': 'middle' }, u.name));
    });
    // The same sky in words, and a button for every constellation that is up.
    up.sort(function (a, b) { return b.alt - a.alt; });
    if (whenP) whenP.textContent = 'The sky from ' + w.name + ' at ' + clock(when) + ' on ' + new Date(when).toLocaleDateString('en-GB', { timeZone: w.tz, day: 'numeric', month: 'long', year: 'numeric' }) + '.';
    while (list.firstChild) list.removeChild(list.firstChild);
    up.forEach(function (u) {
      var li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button'; b.className = 'yurt-stars__pick'; b.setAttribute('aria-pressed', u.id === picked ? 'true' : 'false');
      b.textContent = u.name + (u.en && u.en !== u.name ? ', ' + u.en : '');
      b.addEventListener('click', function () { pick(u); });
      li.appendChild(b);
      li.appendChild(document.createTextNode(' ' + height(u.alt) + ' in the ' + compass(u.az)));
      list.appendChild(li);
    });
    return up;
  }
  function pick(u) {
    picked = picked === u.id ? '' : u.id;
    draw();
    var b = list.querySelector('button[aria-pressed="true"]');
    if (b) b.focus();
    if (!picked) { story.textContent = ''; return; }
    story.textContent = u.name + (u.en && u.en !== u.name ? ' (' + u.en + ')' : '') + ' is ' + height(u.alt) + ' in the ' + compass(u.az) + ', drawn brighter on the chart. ' + (stories[u.id] || '');
  }
  function show(words) {
    var up = draw();
    var top = up.slice(0, 3).map(function (u) { return u.name; });
    if (said) said.textContent = (words ? words + ' ' : '') + (top.length ? 'Highest in the sky: ' + top.join(', ') + '.' : '');
  }
  // Whether the sun is far enough under the horizon for stars, by the usual
  // short formula for where the sun is.
  function dark(ms) {
    var w = place(), n = ms / DAY + 2440587.5 - 2451545;
    var g = (357.528 + 0.9856003 * n) * RAD, lam = (280.46 + 0.9856474 * n) * RAD + (1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * RAD;
    var eps = 23.439 * RAD;
    var ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam)) / RAD, dec = Math.asin(Math.sin(eps) * Math.sin(lam)) / RAD;
    return stand(norm(ra), dec, lst(ms, w.lon), w.lat).alt < -6;
  }
  function start() {
    // The sky now, if it is dark where the Moon Calendar is set to; otherwise tonight at nine.
    var now = Date.now(), night = dark(now);
    when = night ? now : tonight(21);
    panel.hidden = false;
    open.hidden = true;
    show(night ? 'This is the sky now.' : 'It is daylight there now, so this is the sky tonight at nine.');
  }
  open.hidden = false;
  open.addEventListener('click', function () {
    if (data) { start(); return; }
    open.disabled = true;
    if (said) said.textContent = 'Fetching the stars.';
    fetch('/yurt-stars.json').then(function (r) { if (!r.ok) throw new Error('no stars'); return r.json(); }).then(function (j) {
      data = j; open.disabled = false; start();
    }).catch(function () {
      open.disabled = false;
      if (said) said.textContent = 'The stars would not come just now. Press again in a moment.';
    });
  });
  Array.prototype.forEach.call(box.querySelectorAll('[data-stars-step]'), function (b) {
    b.addEventListener('click', function () {
      var k = b.getAttribute('data-stars-step');
      if (k === 'now') { when = Date.now(); show('This is the sky now.'); }
      else if (k === 'nine') { when = tonight(21); show('This is the sky tonight at nine.'); }
      else if (k === 'midnight') { when = tonight(24); show('This is the sky at midnight tonight.'); }
      else { when += (+k) * HOUR; show('The sky has turned to ' + clock(when) + '.'); }
    });
  });
  document.addEventListener('love-yurt-place', function () { if (data && !panel.hidden) show('The sky is from ' + place().name + ' now.'); });
})();
