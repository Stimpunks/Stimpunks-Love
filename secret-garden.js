/* The Secret Garden, through the door in the ivy in the Faery Yurt (Helen
   Edgar's ask, 2026-12-11). The page and its drawing are written by
   tools/make-yurt-portals.py; this answers the buttons under the drawing.

   Follow the robin: he hops down to the bare earth, and the key is there.
   Lift the ivy and turn the key: the door opens, once there is a key. The
   garden behind it is in the season the date on the visitor's own device says
   (the northern hemisphere's seasons), read once, and the four season buttons
   show the others. Ask for a bit of earth plants one more thing along the foot
   of the wall, a press at a time, and says so when the bed is full; it never
   says how many. Every change is shown at once and nothing moves. It keeps
   nothing and sends nothing; the words it says are on the page's own markup. */
(function () {
  'use strict';
  var stage = document.querySelector('[data-sgd-stage]');
  var press = document.querySelector('[data-sgd-press]');
  var said = document.querySelector('[data-sgd-said]');
  if (!stage || !press || !said) return;
  var scene = stage.querySelector('svg');
  var NAMES = ['winter', 'winter', 'spring', 'spring', 'spring', 'summer', 'summer', 'summer', 'autumn', 'autumn', 'autumn', 'winter'];
  var season = NAMES[new Date().getMonth()];
  var step = 0;
  function line(name) { return press.getAttribute('data-say-' + name) || ''; }
  function say(words) { said.textContent = words; }
  function show() {
    stage.setAttribute('data-step', String(step));
    scene.setAttribute('data-season', season);
    Array.prototype.forEach.call(press.querySelectorAll('[data-sgd-season]'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-sgd-season') === season ? 'true' : 'false');
    });
  }
  press.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null;
    if (!b) return;
    if (b.hasAttribute('data-sgd-robin')) {
      if (step === 0) step = 1;
      show(); say(line(step === 1 ? 'robin' : 'robin-open'));
    } else if (b.hasAttribute('data-sgd-key')) {
      if (step === 0) { say(line('nokey')); return; }
      if (step === 2) { say(line('already') + ' ' + line(season)); return; }
      step = 2; show(); say(line('open') + ' ' + line(season));
    } else if (b.hasAttribute('data-sgd-shut')) {
      step = 0; show(); say(line('shut'));
    } else if (b.hasAttribute('data-sgd-season')) {
      season = b.getAttribute('data-sgd-season');
      show(); say(step === 2 ? line(season) : line('set'));
    } else if (b.hasAttribute('data-sgd-earth')) {
      var next = scene.querySelector('.sgd-sown:not(.is-up)');
      if (!next) { say(line('full')); return; }
      next.classList.add('is-up'); say(line('earth'));
    }
  });
  press.hidden = false;
  show();
})();
