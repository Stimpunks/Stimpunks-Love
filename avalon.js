/* Avalon, down to the boat behind the Faery Yurt (Helen Edgar's ask,
   2026-12-11). The page and its drawing are written by
   tools/make-yurt-portals.py; this answers the buttons under the drawing.

   Cast off, and then Row on, takes the boat across the lake a stretch at a
   time, each stretch one press and shown at once: the reeds, open water, the
   mist, the shore of the isle. From the isle the same button rows back. Give
   the sword back to the lake shows the arm that takes it, and puts the water
   flat again. Nothing moves. It keeps nothing and sends nothing; the words it
   says are on the page's own markup. */
(function () {
  'use strict';
  var stage = document.querySelector('[data-avl-stage]');
  var press = document.querySelector('[data-avl-press]');
  var said = document.querySelector('[data-avl-said]');
  if (!stage || !press || !said) return;
  var row = press.querySelector('[data-avl-row]');
  var sword = press.querySelector('[data-avl-sword]');
  var at = 0;
  function line(name) { return press.getAttribute('data-say-' + name) || ''; }
  function say(words) { said.textContent = words; }
  function show() {
    stage.setAttribute('data-row', String(at));
    row.textContent = at === 0 ? 'Cast off' : at === 3 ? 'Row back to the reeds' : 'Row on';
  }
  row.addEventListener('click', function () {
    if (at === 3) { at = 0; show(); say(line('back')); return; }
    at += 1; show(); say(line('row' + at));
  });
  sword.addEventListener('click', function () {
    var given = stage.getAttribute('data-sword') === 'given';
    if (given) stage.removeAttribute('data-sword'); else stage.setAttribute('data-sword', 'given');
    sword.setAttribute('aria-pressed', given ? 'false' : 'true');
    sword.textContent = given ? 'Give the sword back to the lake' : 'Look at the lake again';
    say(line(given ? 'sword-off' : 'sword-on'));
  });
  press.hidden = false;
  show();
})();
