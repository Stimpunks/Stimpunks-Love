/* Midwinter in the Yurt (Helen Edgar's asks, 2026-12-11 and 2026-12-12). The
   room and its drawing are written by tools/make-yurt-midwinter.py. This file
   is loaded by two pages. On the yurt's own page it does one thing: in season
   (the days are on the crown's snow, the northern hemisphere's) it shows the
   snow past the crown. In the room, midwinter-in-the-yurt.html, it reads the
   date on the visitor's own device, once, says how many nights it is to the
   longest one, and answers the buttons: Light the lantern lights the window in
   the drawing; Let it snow lets the drawing's snow fall at Regular, and holds
   it still at MAX; at Gentle the snow stays still and the words say so; Shake
   the snow globe throws its snow up. It keeps nothing and sends nothing, and a
   page left open past midnight changes when it is opened again. */
(function () {
  // The season, off whichever element carries its days.
  function season(el) {
    var now = new Date(), today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    function day(name) { var p = (el.getAttribute(name) || '').split('-'); return { m: +p[0] - 1, d: +p[1] }; }
    function after(a) { return today.getMonth() > a.m || (today.getMonth() === a.m && today.getDate() >= a.d); }
    function before(a) { return today.getMonth() < a.m || (today.getMonth() === a.m && today.getDate() <= a.d); }
    var from = day('data-from'), to = day('data-to');
    var wraps = from.m > to.m || (from.m === to.m && from.d > to.d);
    return wraps ? (after(from) || before(to)) : (after(from) && before(to));
  }
  var crown = document.querySelector('[data-crown-snow]');
  if (crown && season(crown)) crown.removeAttribute('hidden');
})();

(function () {
  var box = document.querySelector('[data-yurt-midwinter]');
  if (!box) return;
  var root = document.documentElement;
  var when = box.querySelector('[data-mdw-when]');
  var said = box.querySelector('[data-mdw-said]');
  var controls = box.querySelector('[data-mdw-controls]');
  var lantern = box.querySelector('[data-mdw-lantern]');
  var snow = box.querySelector('[data-mdw-snow]');
  var DAY = 86400000;
  var now = new Date();
  var today = new Date(now.getFullYear(), now.getMonth(), now.getDate());

  function day(name) {
    var p = (box.getAttribute(name) || '').split('-');
    return { m: +p[0] - 1, d: +p[1] };
  }
  function after(a) { return today.getMonth() > a.m || (today.getMonth() === a.m && today.getDate() >= a.d); }
  function before(a) { return today.getMonth() < a.m || (today.getMonth() === a.m && today.getDate() <= a.d); }
  var from = day('data-from'), to = day('data-to'), night = day('data-night');
  var wraps = from.m > to.m || (from.m === to.m && from.d > to.d);
  var inSeason = wraps ? (after(from) || before(to)) : (after(from) && before(to));

  function nights(n) { return n === 1 ? 'one night' : n + ' nights'; }
  if (inSeason) {
    // The longest night of this winter: this year's, or last year's once the
    // new year has come.
    var year = wraps && before(to) && !after(from) ? today.getFullYear() - 1 : today.getFullYear();
    var gap = Math.round((new Date(year, night.m, night.d) - today) / DAY);
    if (when) {
      when.textContent = gap > 1 ? 'Tonight is ' + nights(gap) + ' before the longest night of the year, and the yurt is dressed for it.'
        : gap === 1 ? 'Tomorrow night is the longest night of the year, and the yurt is dressed for it.'
        : gap === 0 ? 'Tonight is the longest night of the year. After this the light comes back.'
        : 'The longest night was ' + nights(-gap) + ' ago, and the light is coming back.';
    }
  } else {
    if (when) when.textContent = 'By the date on your device it is not midwinter now, and the yurt is not dressed for it. The room is here all the same. The days are the northern hemisphere’s.';
  }

  function say(words) { if (said) said.textContent = words; }
  function level() {
    if (root.hasAttribute('data-low')) return 'gentle';
    return root.getAttribute('data-intensity') || 'regular';
  }
  function falling() {
    var l = level(), s = box.getAttribute('data-snow');
    return (l === 'max' && s !== 'off') || (l === 'regular' && s === 'on');
  }
  function label() {
    if (!snow) return;
    var f = falling();
    snow.textContent = f ? 'Hold the snow still' : 'Let it snow';
    snow.setAttribute('aria-pressed', f ? 'true' : 'false');
  }
  if (controls) controls.removeAttribute('hidden');
  label();
  document.addEventListener('love-intensity', label);
  document.addEventListener('love-low', label);

  if (lantern) lantern.addEventListener('click', function () {
    var lit = box.getAttribute('data-lantern') === 'lit';
    if (lit) box.removeAttribute('data-lantern'); else box.setAttribute('data-lantern', 'lit');
    lantern.setAttribute('aria-pressed', lit ? 'false' : 'true');
    lantern.textContent = lit ? 'Light the lantern' : 'Put the lantern out';
    say(lit ? 'The lantern is out. The window is dark again.'
      : 'The lantern is lit. The round window glows gold and its light lies on the snow by the door.');
  });
  if (snow) snow.addEventListener('click', function () {
    if (level() === 'gentle') {
      say('The snow in the picture is held still, because the dial is at Gentle. Turn the dial up and it will fall.');
      return;
    }
    var f = falling();
    box.setAttribute('data-snow', f ? 'off' : 'on');
    label();
    say(f ? 'The snow is held still in the air.' : 'Snow is falling, slowly, straight down past the yurt.');
  });
})();

/* THE SNOW GLOBE on the sill: Shake the snow globe throws its
   snow up and lets it settle, at Regular and MAX, and says so in words at every
   setting; at Gentle only the words. Nothing shakes it by itself, nothing is
   kept or sent, and it makes no sound. The class comes off when the last flake
   has landed, so it can be shaken again. */
(function () {
  var box = document.querySelector('[data-mdw-globe]');
  if (!box) return;
  var btn = box.querySelector('[data-mdw-globe-shake]');
  var said = box.querySelector('[data-mdw-globe-said]');
  var art = box.querySelector('.mdw-globe__art');
  if (!btn || !said || !art) return;
  var root = document.documentElement, falling = 0;
  function gentle() { return root.hasAttribute('data-low') || root.getAttribute('data-intensity') === 'gentle'; }
  art.addEventListener('animationend', function () {
    falling -= 1;
    if (falling <= 0) art.classList.remove('is-shaken');
  });
  btn.hidden = false;
  btn.addEventListener('click', function () {
    if (gentle()) { said.textContent = box.getAttribute('data-gentle'); return; }
    art.classList.remove('is-shaken');
    void art.getBoundingClientRect();
    falling = art.querySelectorAll('.mdw-globe__flake').length;
    art.classList.add('is-shaken');
    said.textContent = box.getAttribute('data-shaken');
  });
})();
