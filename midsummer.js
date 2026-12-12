/* A Midsummer Night's Dream, through the honeysuckle in the Faery Yurt (Helen
   Edgar's ask, 2026-12-11). The page and its drawing are written by
   tools/make-yurt-portals.py; this answers the buttons under the drawing.

   Light the glow-worms lights them, and puts them out again. Squeeze the
   little flower is the play's love-in-idleness, turned round so that it is
   harmless: it lands on whoever pressed it and nobody else, and what they are
   then devoted to is a thing off the page's own list, never a person. Use the
   other herb takes it off. Send Puck round the earth says he has been. Every
   change is shown at once; the only motion in the room is the page's CSS, at
   MAX GLITTER. It keeps nothing and sends nothing. */
(function () {
  'use strict';
  var stage = document.querySelector('[data-mnd-stage]');
  var press = document.querySelector('[data-mnd-press]');
  var said = document.querySelector('[data-mnd-said]');
  if (!stage || !press || !said) return;
  var things = Array.prototype.map.call(press.querySelectorAll('[data-mnd-things] li'), function (li) { return li.textContent; });
  var charmed = '', last = -1;
  function line(name) { return press.getAttribute('data-say-' + name) || ''; }
  function say(words) { said.textContent = words; }
  press.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button') : null;
    if (!b) return;
    if (b.hasAttribute('data-mnd-worms')) {
      var lit = stage.getAttribute('data-worms') === 'lit';
      if (lit) stage.removeAttribute('data-worms'); else stage.setAttribute('data-worms', 'lit');
      b.setAttribute('aria-pressed', lit ? 'false' : 'true');
      b.textContent = lit ? 'Light the glow-worms' : 'Let the glow-worms go dark';
      say(line(lit ? 'worms-off' : 'worms-on'));
    } else if (b.hasAttribute('data-mnd-flower')) {
      if (!things.length) return;
      var i = Math.floor(Math.random() * things.length);
      if (i === last) i = (i + 1) % things.length;
      last = i; charmed = things[i];
      say(line('flower').replace('{thing}', charmed));
    } else if (b.hasAttribute('data-mnd-herb')) {
      say(line(charmed ? 'herb' : 'herb-none'));
      charmed = '';
    } else if (b.hasAttribute('data-mnd-puck')) {
      say(line('puck'));
    }
  });
  press.hidden = false;
})();
