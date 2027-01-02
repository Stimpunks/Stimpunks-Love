/* =============================================================================
   A room's call: the window, and the moving code the radio shares.

   ITS OWN FILE, SO A GUEST CAN HAVE A CALL WITHOUT THE RADIO. Nobody who has
   not signed on to the CB ever downloads cb.js, and Cavendish Coworking's
   rooms open their calls from the page (callroom.js). So the call window
   lives here: the radio loads this file and opens its room's call with it,
   and a room's own call panel loads it and opens the same call.
   The Mover is here too, because the radio and the call move the same way
   and must not become two copies.

   It asks this site's /cb/call for the address to frame, with the CB pass
   (read from love-cb, never written: signing on is the radio's job): since
   2026-11-01 there are no guests, so no pass, no call. The frame is built by love-embed.js, the only thing here
   that builds one, loaded if the page has not already got it. Nothing about a
   call is kept, in this browser or anywhere of ours. Nothing moves.

   A CALL CAN GO INTO A WINDOW OF ITS OWN, AND THAT IS HOW ONE FOLLOWS YOU.
   Ryan, 2026-10-13, after the World call: every room is a page, and a page
   that goes takes its call with it. Pop out on a signed-on call's window opens
   call-window.html in a browser window of its own, which asks for the call
   afresh and holds it while you go from room to room in the window you came
   from. The two talk only inside this browser, over a BroadcastChannel: the
   call's window says which call it holds, the radio on any page asks and
   shows its button pressed, and pressing it again asks the window to hang up
   and close. Nothing about it is sent anywhere or kept.
   ============================================================================= */
(function () {
  'use strict';
  if (window.loveCall) return;

  var WINDOW = '/call-window.html';   // the page a popped-out call is held in
  var WINDOW_NAME = 'stimpunks-call'; // one such window at a time, found again by this name
  var STEP = 24;          // px per arrow press when moving by keyboard
  var HOME = 16;          // px from its corner that a radio or a call starts at
  var EDGE = 8;           // px a radio or a call keeps from the edge of the window

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* THE BAR'S ICONS: a grip of six dots for Move, minus and plus for the
     size, a portal for Teleport and a tray for the Inbox, in currentColor, aria-hidden, because each button carries its name.
     Here rather than in cb.js because a call's window has them too and a
     guest in a call never loads cb.js; the radio draws its own from here, as
     loveCall.barIcon, so the two bars cannot drift apart. */
  var SVGNS = 'http://www.w3.org/2000/svg';
  // A phone's width, where a call at Regular puts its name on a row of its own
  // and its buttons on the row under it, Leave saying only Leave (cb.css).
  var CALL_NARROW = window.matchMedia ? window.matchMedia('(max-width: 599.98px)') : null;

  function barIcon(kind) {
    var svg = document.createElementNS(SVGNS, 'svg');
    svg.setAttribute('viewBox', '0 0 20 20');
    svg.setAttribute('aria-hidden', 'true');
    svg.setAttribute('focusable', 'false');
    svg.setAttribute('class', 'cb-icon-btn__art');
    function add(tag, at) {
      var e = document.createElementNS(SVGNS, tag);
      for (var k in at) e.setAttribute(k, at[k]);
      svg.appendChild(e);
    }
    if (kind === 'grip') {
      [6, 10, 14].forEach(function (y) { [7, 13].forEach(function (x) { add('circle', { cx: String(x), cy: String(y), r: '1.7', fill: 'currentColor' }); }); });
    } else if (kind === 'teleport') {
      // A portal with a spark in it (2026-10-29: the word made room for the Inbox).
      add('ellipse', { cx: '10', cy: '10', rx: '5.6', ry: '7.6', fill: 'none', stroke: 'currentColor', 'stroke-width': '2' });
      add('path', { d: 'M10 6.4l1 2.6 2.6 1-2.6 1-1 2.6-1-2.6-2.6-1 2.6-1z', fill: 'currentColor' });
    } else if (kind === 'inbox') {
      // A tray with a dip in its front, Discord's Inbox (2026-10-29).
      add('path', { d: 'M3.5 11V5.5a1.5 1.5 0 0 1 1.5-1.5h10a1.5 1.5 0 0 1 1.5 1.5V11m-13 0v3.5A1.5 1.5 0 0 0 5 16h10a1.5 1.5 0 0 0 1.5-1.5V11m-13 0h3.6l1.4 2h3l1.4-2h3.6', fill: 'none', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linejoin': 'round' });
    } else if (kind === 'chat') {
      // A speech bubble, the chat page's own (2026-10-30), as on its Chat tab.
      add('path', { d: 'M3.5 4.5h13v9H9.5l-4 3.2v-3.2h-2z', fill: 'none', stroke: 'currentColor', 'stroke-width': '2', 'stroke-linejoin': 'round' });
    } else if (kind === 'forums') {
      // Two bubbles, one answering the other: the forums, on the chat page's bar (2026-12-30).
      add('path', { d: 'M13 6.5V3H2.5v8.5H4v2.8l2.6-2.8', fill: 'none', stroke: 'currentColor', 'stroke-width': '1.8', 'stroke-linejoin': 'round', 'stroke-linecap': 'round' });
      add('path', { d: 'M8 8h9.5v6.5H16v2.8l-3-2.8H8z', fill: 'none', stroke: 'currentColor', 'stroke-width': '1.8', 'stroke-linejoin': 'round' });
    } else if (kind === 'fold') {
      // Fold away (2026-10-30, the word made room for Chat): folding down onto a line.
      add('path', { d: 'M5 6.5l5 5 5-5M4 15.5h12', fill: 'none', stroke: 'currentColor', 'stroke-width': '2.4', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
    } else if (kind === 'back' || kind === 'forward') {
      add('path', { d: kind === 'back' ? 'M16 10H4.5M9.5 5 4.5 10l5 5' : 'M4 10h11.5M10.5 5l5 5-5 5', fill: 'none', stroke: 'currentColor', 'stroke-width': '2.4', 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
    } else {
      add('path', { d: kind === 'plus' ? 'M4 10H16M10 4V16' : 'M4 10H16', fill: 'none', stroke: 'currentColor', 'stroke-width': '2.6', 'stroke-linecap': 'round' });
    }
    return svg;
  }

  /* MOVING, for the radio and a room's call alike: drag the bar, or put the
     keyboard on Move and use the arrows, and Home puts it back in its corner.
     One copy, so the two cannot drift apart. The radio is anchored by its
     bottom right corner and the call by its bottom left, so `side` says which;
     pos holds the distance from that corner (x across, y up), null meaning the
     corner itself, and save is called when a move ends. A button on the bar
     other than Move does not start a drag.

     MOVE PRESSED WITHOUT A DRAG SAYS HOW IT WORKS. It used to do nothing at
     all, which reads as broken: the arrow keys were only described to a screen
     reader, and the drag's preventDefault kept a click from even focusing it.
     A tap on Move (or Enter or Space on it) now puts the keyboard on Move, so
     the arrows work at once, and calls `pressed`, which each window answers in
     its own words and its own place. A click after a real drag does not count.

     A BUTTON MARKED data-drag DRAGS TOO, and a tap on it is its own press: the
     radio's icon (cb.js), which is the whole radio while it is one. The bar
     holds the pointer while it is down, so the button's own click never
     arrives, and drop presses it instead when the pointer did not move.

     A WINDOW THAT IS STILL DOES NOT MOVE: `still`, when the window gives one,
     says so (the radio at Full, which fills the screen), and then place()
     leaves it to its stylesheet and nothing drags it. */
  function Mover(box, bar, moveBtn, pos, side, held, save, pressed) {
    var me = this;
    this.box = box; this.pos = pos; this.side = side; this.save = save || function () {};
    var how = pressed || function () {};
    moveBtn.addEventListener('keydown', function (e) { me.key(e); });
    // Enter or Space: a click with no pointer behind it. A pointer's is handled in drop.
    moveBtn.addEventListener('click', function (e) { if (e.detail === 0) how(); });
    var start = null;
    bar.addEventListener('pointerdown', function (e) {
      var b = e.target.closest('button');
      // A link on the bar (the radio's Home) is pressed, never dragged by.
      if (e.target.closest('a[href]')) return;
      if (e.button !== 0 || (b && b !== moveBtn && !b.hasAttribute('data-drag'))) return;
      if (me.still && me.still()) return;
      var p = me.place();
      start = { px: e.clientX, py: e.clientY, x: p.x, y: p.y, id: e.pointerId,
                onMove: b === moveBtn, handle: b && b !== moveBtn ? b : null, moved: false };
      bar.setPointerCapture(e.pointerId);
      box.classList.add(held);
      e.preventDefault();
    });
    bar.addEventListener('pointermove', function (e) {
      if (!start || e.pointerId !== start.id) return;
      var dx = e.clientX - start.px, dy = e.clientY - start.py;
      if (Math.abs(dx) + Math.abs(dy) > 3) start.moved = true;
      me.pos.x = me.side === 'right' ? start.x - dx : start.x + dx;
      me.pos.y = start.y - dy;
      me.place();
    });
    function drop(e) {
      if (!start || e.pointerId !== start.id) return;
      var tapped = start.onMove && !start.moved, handle = !start.moved && start.handle;
      start = null;
      box.classList.remove(held);
      var q = me.place();
      me.pos.x = q.x; me.pos.y = q.y;
      me.save();
      if (tapped) { moveBtn.focus(); how(); }
      if (handle) handle.click();
    }
    bar.addEventListener('pointerup', drop);
    bar.addEventListener('pointercancel', drop);
  }

  Mover.prototype.place = function () {
    var s = this.pos, b = this.box;
    if (this.still && this.still()) { b.style[this.side] = ''; b.style.bottom = ''; return { x: EDGE, y: EDGE }; }
    // A margin is room kept beside the box for what hangs off its sides: a
    // radio theme's side drawings, which the radio says it has.
    var side = EDGE + (this.margin ? this.margin() : 0);
    var maxX = Math.max(side, window.innerWidth - b.offsetWidth - side);
    var maxY = Math.max(EDGE, window.innerHeight - b.offsetHeight - EDGE);
    var x = Math.min(Math.max(side, s.x == null ? HOME : s.x), maxX);
    var y = Math.min(Math.max(EDGE, s.y == null ? HOME : s.y), maxY);
    b.style[this.side] = x + 'px';
    b.style.bottom = y + 'px';
    return { x: x, y: y };
  };

  Mover.prototype.key = function (e) {
    if (this.still && this.still()) return;
    var s = this.pos, p = this.place(), k = e.key, out = this.side === 'right' ? 1 : -1;
    if (k === 'ArrowLeft') s.x = p.x + STEP * out;
    else if (k === 'ArrowRight') s.x = p.x - STEP * out;
    else if (k === 'ArrowUp') s.y = p.y + STEP;
    else if (k === 'ArrowDown') s.y = p.y - STEP;
    else if (k === 'Home') { s.x = null; s.y = null; }
    else return;
    e.preventDefault();
    var q = this.place();
    if (s.x != null) s.x = q.x;
    if (s.y != null) s.y = q.y;
    this.save();
  };


  function withEmbed(then) {
    if (window.loveEmbed) { then(); return; }
    var s = document.createElement('script');
    s.src = '/love-embed.js';
    s.addEventListener('load', then);
    s.addEventListener('error', then);
    document.head.appendChild(s);
  }

  function cbPass() {
    try { var v = JSON.parse(localStorage.getItem('love-cb') || 'null'); return v && v.pass ? v.pass : null; }
    catch (e) { return null; }
  }

  /* COLOUR SCHEMES (Ryan, 2026-10-17, from a request). The radio, the call
     window and the guest bar wear one, on their shadow root's host as
     data-scheme, which cb.css lays over the radio's seven colours. This is the
     one place that decides which: what somebody chose under Themes in Settings, kept
     in love-cb as scheme, or, for Match my device (auto, and what nobody has
     chosen means), High contrast where the device asks for more contrast
     (the light one where it is set light as well), Daylight where it is set light, and Amber otherwise, followed as the
     device changes. guest.js keeps a copy of schemeFor('auto') for the guest
     bar, which never loads this file, and notice.js one for the notice: change
     all three. */
  /* Each is [key, name, group, what it is after, its drawing: 'moves' for one
     that moves at MAX GLITTER or when let, 'still' for one that never does].
     The worlds are Ryan's list of 2026-10-17, for "a really personal and fun
     experience": each says what it is after, so the credit is on the radio's
     own line when it is chosen, and cb-themes.js draws the ones with a
     drawing into the radio's trim. */
  var SCHEMES = [
    ['auto', 'Match my device', 'every'], ['amber', 'Amber', 'every'], ['day', 'Daylight', 'every'],
    ['high', 'High contrast', 'every'],
    // Ryan's ask, 2027-01-01: for anybody pale letters on black glow or smear for, as they do with astigmatism, cataracts or a blurry day.
    ['highlight', 'High contrast light', 'every'],
    ['soldark', 'Solarized dark', 'every', 'Ethan Schoonover\u2019s Solarized palette, with a darker bar so every word clears 4.5 to 1', 'still'],
    ['sollight', 'Solarized light', 'every', 'Ethan Schoonover\u2019s Solarized palette, its accents darkened for words so they clear 4.5 to 1', 'still'],
    /* THE LOW-STIMULATION MODES (2026-10-24, by request): the dial's four on
       the radio alone, each its mode's colours by name in love.css §2, with no
       drawing, which tools/make-low-stimulation.py holds. */
    ['warmlight', 'Warm Light', 'low', 'the dial’s low-stimulation mode of the same name, on the radio alone'],
    ['cooldark', 'Cool Dark', 'low', 'the dial’s low-stimulation mode of the same name, on the radio alone'],
    ['plantgreen', 'Plant Green', 'low', 'the dial’s low-stimulation mode of the same name, on the radio alone'],
    ['redlight', 'Red Light', 'low', 'the dial’s low-stimulation mode of the same name, on the radio alone'],
    ['green', 'Green screen', 'radio'], ['red', 'Red readout', 'radio'], ['teal', 'Teal glow', 'radio'],
    ['biophilic', 'Biophilic', 'world', 'queering.earth\u2019s paper, moss and rust, with ivy and mushrooms growing after Helen Edgar\u2019s garden in the Faery Yurt', 'moves'],
    ['starstuff', 'Star Stuff', 'world', 'starstuff.earth, our sister site, and its night', 'moves'],
    ['lcars', 'LCARS', 'world', 'the computer screens of Star Trek: The Next Generation, designed by Michael Okuda. Star Trek is a trade mark of CBS Studios', 'moves'],
    ['glitter', 'Max Glitter', 'world', 'the street\u2019s own colours, every one at once, with sparkles', 'moves'],
    ['solarpunk', 'Solarpunk', 'world', 'art nouveau\u2019s vines grown round sunflowers and a solar panel', 'moves'],
    ['biomech', 'Biomechanical', 'world', 'H. R. Giger\u2019s biomechanics: bone and tube grown together, drawn here and copied from nothing of his', 'moves'],
    ['greeble', 'Greeble', 'world', 'the greebles, small parts glued onto models, that made the spaceships of Star Wars look built. Star Wars is a trade mark of Lucasfilm', 'moves'],
    ['cyborg', 'Crip Cyborg', 'world', 'disabled people who live with their tech: a CPAP hose, an oxygen line, oxygen on a rack, a PEG tube and its port, and a prosthetic leg', 'moves'],
    ['unicorn', 'Unicorn Poop', 'world', 'as much rainbow as will fit, and gradients for no reason', 'moves'],
    ['wabi', 'Wabi-sabi', 'world', 'what is stained, weathered and mended: a tea ring, a brush stroke, and a crack mended in gold. Nothing in it moves', 'still'],
    ['lagoon', 'Black Leather Lagoon', 'world', 'the street\u2019s Black Leather Lagoon and The Cramps, the band of Lux Interior and Poison Ivy: a drive-in screen glowing over black water, reeds and bats, in the Lagoon\u2019s own colours, with nobody real drawn and nothing of the band\u2019s used. It pairs with the profile effect of the same name', 'moves'],
    ['kelp', 'Kelp Forest', 'world', 'a kelp forest with sea otters floating in it, after the Arcade\u2019s Otterly Adorbs, which is built on Helen Edgar\u2019s Stimpunks Solidarity and Otters and Star Stuff\u2019s zine No. 58, The Stone You Keep. Floating fills nothing. It pairs with the profile effect Otters in the kelp', 'moves'],
    ['fairy', 'Fairy Lights', 'world', 'the Fairy lights frame for profiles: strings of bulbs swagged across a plum night in gold, rose, mint, sky, lilac and peach, with stars between them, twinkling and never flashing. It pairs with the profile effect Flying Fairy, after Helen Edgar’s Faery Yurt', 'moves'],
    ['cloud', 'Cloud City', 'world', 'Cloud City, the city in the clouds of Bespin in The Empire Strikes Back (1980): a striped sun going down behind a sea of cloud, the city standing out of it on its stalk with its windows lit, and cloud cars holding station. Star Wars is a trade mark of Lucasfilm, and the drawing is ours, with nobody from the films and no emblem of theirs. It pairs with the profile effect of the same name', 'moves'],
    /* HALLOWEEN AND AUTUMN (Ryan, 2026-10-30, for the Halloween party the
       next day). Every drawing is ours, after nobody's picture. */
    ['pumpkin', 'Pumpkin Patch', 'season', 'a pumpkin patch at night: a vine running along the foot with pumpkins on it, some carved and glowing from inside, and a harvest moon with bats going over it. It pairs with the profile effect of the same name', 'moves'],
    ['ghosts', 'Friendly Ghosts', 'season', 'little sheet ghosts with pink cheeks, hovering over a misty field with a few plain stones in it, under a crescent moon. Nobody is frightened and nothing jumps out. It pairs with the profile effect of the same name', 'moves'],
    ['maple', 'Maple Grove', 'season', 'a maple branch turning red, orange and gold, its leaves falling slowly and lying in drifts with acorns among them', 'moves'],
    ['sweater', 'Sweater Weather', 'season', 'a sweater knitted for the cold: its stitches row on row, a cable, a band of diamonds and hearts in cranberry and pine, and a mug of cocoa steaming', 'moves'],
    /* THE FALL AND WINTER HOLIDAYS celebrated in our community (Ryan,
       2026-10-30), in the order they come. Every drawing is ours. */
    ['muertos', 'D\u00eda de Muertos', 'holiday', 'D\u00eda de Muertos, the Days of the Dead of 1 and 2 November, kept in Mexico and by Mexican and Mexican American families and many others: papel picado strung across, cempasúchil marigolds, candles for an ofrenda, and calaveras smiling. A remembering and a welcome home, and not Halloween. It pairs with the profile effect of the same name', 'moves'],
    ['diwali', 'Diwali', 'holiday', 'Diwali, the festival of lights kept by Hindus, Jains and Sikhs and many others: rows of clay diyas lit, a rangoli at the door, lanterns hung and a toran of marigolds and mango leaves. It pairs with the profile effect of the same name', 'moves'],
    ['thanks', 'Thanksgiving', 'holiday', 'Thanksgiving, the harvest holiday of the United States and Canada: a garland of autumn leaves and a harvest of wheat, corn, squash, gourds, apples and pie, for gratitude. Nobody is drawn, pilgrims included: for many Indigenous people the day in the United States is a National Day of Mourning, kept since 1970. It pairs with the profile effect of the same name', 'moves'],
    ['hanukkah', 'Hanukkah', 'holiday', 'Hanukkah, the Jewish festival of lights: a hanukkiah with its eight candles and the shamash lit, dreidels, gelt and stars of David. It pairs with the profile effect of the same name', 'moves'],
    ['christmas', 'Christmas', 'holiday', 'Christmas: a string of lights, holly and its berries, trees with their baubles and a star, gifts, gingerbread and snow. It pairs with the profile effect of the same name', 'moves'],
    ['kwanzaa', 'Kwanzaa', 'holiday', 'Kwanzaa, the African American celebration of family, community and culture from 26 December to 1 January: a kinara of seven candles, three red, one black and three green, on a mkeka mat, with ears of corn, the unity cup and the harvest. It pairs with the profile effect of the same name', 'moves'],
    ['newyear', 'New Year\u2019s', 'holiday', 'New Year\u2019s Eve: a clock at midnight, fireworks that bloom slowly and fade with no bang and no flash, confetti and streamers. It pairs with the profile effect of the same name', 'moves'],
    ['lunar', 'Lunar New Year', 'holiday', 'Lunar New Year, kept in China, Vietnam, Korea and many communities from there, at the new moon of late January or February: red lanterns, a long dragon after its pearl, plum blossom, tangerines and red envelopes. No firecrackers, because they bang. It pairs with the profile effect of the same name', 'moves'],
    ['valentine', 'Valentine\u2019s Day', 'holiday', 'For every kind of love, 14 February: paper hearts on a cord, roses climbing the sides, and letters sealed with a heart along the foot. It pairs with the profile effect of the same name', 'moves'],
    /* THE WINAMP SKINS (Ryan, 2026-10-17): after skins in the Winamp
       Skin Museum, each credited to whoever its readme says made it, or saying
       that it names nobody. Every drawing is ours and copies no bitmap of a
       skin's, and nothing from the games and machines the skins were after. */
    ['zelda', 'Zelda Amp', 'skin', 'Zelda Amp III, LuigiHann\u2019s Winamp skin. The Legend of Zelda is a trade mark of Nintendo, and the drawing is ours: hearts, hedges and stone, and nobody from the game', 'moves'],
    ['microchip', 'Microchip', 'skin', 'Microchip 2, Vad3K\u2019s Winamp skin, something between a computer\u2019s circuit board and a calculator\u2019s', 'moves'],
    ['ascii', 'ASCII-Amp', 'skin', 'ASCII-Amp 2.0, Pabo Wakataeo\u2019s Winamp skin made of typed characters', 'moves'],
    ['sml', 'Super Mario Land Amp', 'skin', 'Super Mario Land Amp, ronz\u2019s Winamp skin of 2000. Super Mario Land is a trade mark of Nintendo, and the drawing is ours: bricks, pipes and pyramids, and nobody from the game', 'moves'],
    ['digdug', 'Dig Dug Amp', 'skin', 'Dig Dug Amp, a Winamp skin of 2001 whose readme names its maker only by an email address, so we name the skin. Dig Dug is a trade mark of Bandai Namco Entertainment, and the drawing is ours: the layers of earth and the tunnels, and nobody from the game', 'moves'],
    ['deviant', 'deviantAMP', 'skin', 'deviantAMP, sasso\u2019s first Winamp skin, of 2001, after deviantART\u2019s pages of the time. deviantART is a trade mark of DeviantArt', 'still'],
    ['hp49g', 'HP 49G', 'skin', 'hpcalc_hp49g, Arne Olav Storflor\u2019s Winamp skin of his own HP 49G calculator. HP is a trade mark of HP Inc.', 'moves'],
    ['mario', 'Winamp Mario', 'skin', 'winamp_mario, a Winamp skin with no readme and no maker named in it. Super Mario Bros. is a trade mark of Nintendo, and the drawing is ours: sky, bricks, coins and clouds, and nobody from the game', 'moves'],
    ['cube', 'The Cube', 'skin', 'the Cube v2, Kuki\u2019s Winamp skin of green cubes. Kuki asked that nothing of it be republished, and nothing is: these cubes are drawn for the radio', 'moves'],
    ['pipboy', 'Pip-Boy 3000', 'skin', 'Fallout Pip-Boy 3000 Green, the Winamp skin by shadesmaclean (Neko-Sen\u2019nin) of Spooky Door Productions. Fallout and Pip-Boy are trade marks of Bethesda Softworks, and the drawing is ours', 'moves'],
    ['gameboy', 'Game Boy', 'skin', 'gameboy, a Winamp skin with no readme and no maker named in it, and the handheld\u2019s four greens. Game Boy is a trade mark of Nintendo', 'moves'],
    ['ti82', 'TI-82', 'skin', 'TI-82 v1.1, the Winamp skin by bLy (Erik Waldner) of 2000. TI-82 is a trade mark of Texas Instruments', 'moves'],
    /* THE GEOCITIES PAGES (Ryan, 2026-10-17): after pages in
       Restorativland's GeoCities archive. Each is credited as the page names
       its maker, and by its own title and address where it names nobody; no
       email address, surname a page did not give, or detail about anybody's
       life is repeated. Nothing on them is used: every drawing is ours. */
    ['louise', 'Divine Louise Brooks', 'geo', 'Divine Louise Brooks, a fan page made in Microsoft Publisher 97 at GeoCities\u2019 PicketFence/Gazebo/3270, which names nobody. Its photographs are not here: the drawing is its blocks and swooshes', 'still'],
    ['paula', 'Paula\u2019s Page', 'geo', 'Paula\u2019s Page at GeoCities\u2019 RainForest/Jungle/2703: its jungle, bamboo, ferns and lizard, drawn for the radio, and none of its clip art', 'moves'],
    ['shop', 'Shop Til U Drop!', 'geo', 'Shop Til U Drop!, Fran and Charlotte\u2019s window-shopping page at GeoCities\u2019 RodeoDrive/Boutique/5707: its neon, its checks and its zebra stripes', 'moves'],
    ['mansn', 'mansnhomepage', 'geo', 'mansnhomepage at GeoCities\u2019 Area51/Atlantis/7331: its pastel checks and sunflowers. The child\u2019s drawings on it are not copied', 'moves'],
    ['w', 'Double U for W', 'geo', 'Dat\u2019s double U for W!!! at GeoCities\u2019 Area51/Atlantis/7472: chalk scribbles on navy, drawn for the radio', 'moves'],
    ['termites', 'Beatnik Termites', 'geo', 'the Beatnik Termites\u2019 Unofficial Home Page at GeoCities\u2019 Area51/Orion/8820, designed by Benjamin T. Marotta: red on yellow, and chain links. The band is not drawn', 'moves'],
    ['greenroom', 'The Green Room', 'geo', 'The Green Room, Aaron Ortiz\u2019s page at GeoCities\u2019 Athens/Aegean/1213, made in 1995 and kept as it was: its greens and its olive columns', 'still'],
    ['sarah', 'Sarah\u2019s Room', 'geo', 'Sarah\u2019s Room, Sarah\u2019s home page at GeoCities\u2019 EnchantedForest/6203: a starry blue sky and a column of rainbow stars', 'moves'],
    /* RYAN'S FAVOURITE GAMES (2026-10-17): each says whose game it is and whose
       trade mark, and every drawing is ours, with no character, logo, emblem or
       symbol of any game's in it. */
    ['crashers', 'Castle Crashers', 'game', 'Castle Crashers, The Behemoth\u2019s game of 2008. Castle Crashers is a trade mark of The Behemoth, and the drawing is ours: cartoon castles and pennants in thick black outlines, and nobody from the game', 'moves'],
    ['inquisition', 'Dragon Age: Inquisition', 'game', 'Dragon Age: Inquisition, BioWare\u2019s game of 2014. Dragon Age is a trade mark of Electronic Arts, and the drawing is ours: green rifts torn in the air and gold filigree, and no emblem of the game\u2019s', 'moves'],
    ['metroid', 'Metroid', 'game', 'Metroid, Nintendo\u2019s game of 1987. Metroid is a trade mark of Nintendo, and the drawing is ours: blue cavern rock, round doors and energy squares, and nobody from the game', 'moves'],
    ['megaman', 'Mega Man', 'game', 'Mega Man, Capcom\u2019s game of 1987. Mega Man is a trade mark of Capcom, and the drawing is ours: an energy meter, ladders, pipes and riveted panels, and nobody from the game', 'moves'],
    ['fable', 'Fable III', 'game', 'Fable III, Lionhead Studios\u2019 game of 2010. Fable is a trade mark of Microsoft, and the drawing is ours: a glowing golden trail over cobbles and ironwork', 'moves'],
    ['skyrim', 'Skyrim', 'game', 'The Elder Scrolls V: Skyrim, Bethesda Game Studios\u2019 game of 2011. The Elder Scrolls and Skyrim are trade marks of Bethesda Softworks, and the drawing is ours: snowy peaks, falling snow, knotwork and an aurora, and no emblem of the game\u2019s', 'moves'],
    ['doom', 'Doom', 'game', 'Doom, id Software\u2019s game. Doom is a trade mark of id Software, and the drawing is ours: riveted metal, slime, and fire that glows and never flickers, and nobody and no symbol from the game', 'moves'],
    ['portal', 'Portal', 'game', 'Portal, Valve\u2019s game of 2007. Portal is a trade mark of Valve, and the drawing is ours: white test-chamber panels, a blue portal and an orange one, and no logo of the game\u2019s', 'moves'],
    ['witcher', 'The Witcher 3', 'game', 'The Witcher 3: Wild Hunt, CD Projekt Red\u2019s game of 2015. The Witcher is a trade mark of CD PROJEKT, and the drawing is ours: dark pines, a moon and drifting mist, and no sign or medallion of the game\u2019s', 'moves'],
    ['gta', 'Grand Theft Auto V', 'game', 'Grand Theft Auto V, Rockstar North\u2019s game of 2013. Grand Theft Auto is a trade mark of Take-Two Interactive, and the drawing is ours: a sunset, palm trees and a city skyline', 'moves'],
    ['loz', 'The Legend of Zelda', 'game', 'The Legend of Zelda, Nintendo\u2019s game. The Legend of Zelda is a trade mark of Nintendo, and the drawing is ours: the overworld\u2019s trees, rocks and water, and nobody and no symbol from the game', 'moves'],
    ['mordor', 'Shadow of Mordor', 'game', 'Middle-earth: Shadow of Mordor, Monolith Productions\u2019 game of 2014 for Warner Bros. Middle-earth is J. R. R. Tolkien\u2019s, and the drawing is ours: rune medallions after the game\u2019s runes, gold rings with marks glowing in them, made up here and copying no rune of the game\u2019s and no letter of Tolkien\u2019s, and black mountains over lava with ash drifting', 'moves']
  ];
  // The themes that keep their colour whatever Colour under Comfort says, because
  // in greys their words cannot be read: cb.css has the same list, and
  // tools/check-contrast.py works it out and holds both to it.
  var KEEPS_COLOUR = ['redlight', 'soldark', 'lagoon', 'shop'];
  function known(k) { return SCHEMES.some(function (x) { return x[0] === k && k !== 'auto'; }); }
  /* A THEME'S DRAWING MOVES at MAX GLITTER by itself, and at any other setting
     once somebody has pressed Let my theme move, the candles' rule behind the
     door marked E: the dial decides what moves unasked, and a press is an
     ask. It is data-motion on the host, which cb.css reads, and it follows the
     dial as it turns. Nothing on the radio moves when a message lands. */
  function dial() { return document.documentElement.getAttribute('data-intensity') || 'regular'; }
  function letMove() {
    try { var v = JSON.parse(localStorage.getItem('love-cb') || 'null'); return !!(v && v.motion); }
    catch (e) { return false; }
  }
  function media(q) { try { return window.matchMedia(q).matches; } catch (e) { return false; } }
  function schemeFor(choice) {
    if (known(choice)) return choice;
    var light = media('(prefers-color-scheme: light)');
    return media('(prefers-contrast: more)') ? (light ? 'highlight' : 'high') : light ? 'day' : 'amber';
  }
  function chosen() {
    try { var v = JSON.parse(localStorage.getItem('love-cb') || 'null'); return (v && v.scheme) || 'auto'; }
    catch (e) { return 'auto'; }
  }
  var dressed = [];
  function dress(host, choice) {
    host.cbScheme = choice || 'auto';
    if (dressed.indexOf(host) < 0) dressed.push(host);
    host.setAttribute('data-scheme', schemeFor(host.cbScheme));
    /* A LOW-STIMULATION MODE (love.css §3) recolours every theme without a
       script, through the custom properties; data-low here only tells cb.css
       to put the theme's drawing away, and nothing moves while one is on. */
    var low = document.documentElement.getAttribute('data-low');
    if (low) host.setAttribute('data-low', low); else host.removeAttribute('data-low');
    host.setAttribute('data-motion', !low && (dial() === 'max' || letMove()) ? 'on' : 'off');
  }
  function redress(choice) {
    dressed = dressed.filter(function (h) { return h.isConnected; });
    dressed.forEach(function (h) { dress(h, choice == null ? h.cbScheme : choice); });
  }
  ['(prefers-contrast: more)', '(prefers-color-scheme: light)'].forEach(function (q) {
    try { window.matchMedia(q).addEventListener('change', function () { redress(); }); } catch (e) { /* an old browser keeps the scheme it opened with */ }
  });
  try {
    new MutationObserver(function () { redress(); })
      .observe(document.documentElement, { attributes: true, attributeFilter: ['data-intensity', 'data-low'] });
  } catch (e) { /* the drawing keeps the motion it opened with */ }

  // A call's sizes, smallest first, and what minus and plus call each one.
  var CALL_SIZES = ['stamp', 'small', 'regular', 'beside', 'large'];
  var CALL_SAYS = { stamp: 'Stamp, the picture and the bar', small: 'Small, a tile in the corner', regular: 'Regular', beside: 'Beside the radio, the rest of the window', large: 'Large, the whole window' };

  /* BESIDE THE RADIO (Ryan's ask, 2026-11-01: Large went under the radio, and
     the next size down was a window in the corner): the window's whole height,
     from its edge to the radio's, on whichever side of the radio has more room,
     so the call and the radio share the window and neither covers the other.
     Where the radio is is read off its box and its side drawings each time
     the call is placed, and followed as the radio moves or changes size. With
     no radio on the page (a guest), it is the window less its edges. */
  function radioBox() {
    var hosts = document.querySelectorAll('.cb-host');
    for (var i = 0; i < hosts.length; i++) {
      var r = hosts[i].shadowRoot && hosts[i].shadowRoot.querySelector('.cb-radio');
      if (r) return r;
    }
    return null;
  }
  function besideOf() {
    var W = window.innerWidth, r = radioBox();
    var full = { left: EDGE, width: W - 2 * EDGE };
    if (!r) return full;
    var b = r.getBoundingClientRect();
    if (!b.width) return full;
    var lo = b.left, hi = b.right;
    // A theme's drawings down the radio's sides are the radio too.
    Array.prototype.forEach.call(r.getRootNode().querySelectorAll('.cb-side'), function (s) {
      var q = s.getBoundingClientRect();
      if (q.width) { lo = Math.min(lo, q.left); hi = Math.max(hi, q.right); }
    });
    var left = lo - 2 * EDGE, right = W - hi - 2 * EDGE;
    return right > left ? { left: hi + EDGE, width: Math.max(0, right) } : { left: EDGE, width: Math.max(0, left) };
  }

  /* how.whole: this is the call's own window, so the call fills it, and
     there is nothing to move or size (the window itself is moved and sized).
     how.pop: Pop out, offered to somebody signed on, which answers false if
     the browser stopped the window opening. */
  function callWindow(here, frame, leaveIt, how) {
    how = how || {};
    var whole = !!how.whole;
    var host = el('div', 'cb-call-host');
    dress(host, chosen());
    var root = host.attachShadow({ mode: 'open' });
    var sheet = document.createElement('link');
    sheet.rel = 'stylesheet';
    sheet.href = '/cb.css?v=c6c21c4741';
    root.appendChild(sheet);
    var box = el('section', 'cb-call' + (whole ? ' cb-call--whole' : ''));
    box.setAttribute('aria-label', here.title || 'Call in ' + here.name);
    var bar = el('div', 'cb-call-bar');
    var name = el('p', 'cb-call-name');
    name.appendChild(el('span', 'cb-brand', 'CALL'));
    name.appendChild(document.createTextNode(' ' + here.name));
    // Cut short on one row where the buttons need the room; the whole name on hover.
    name.title = here.name;
    bar.appendChild(name);
    /* FOUR SIZES, and the frame is only ever resized, never rebuilt, so the
       call carries on through every change. Stamp is a postage stamp in the
       corner, the picture and the bar and nothing else (Ryan, 2026-10-25);
       Small is a tile, so a film on the page can be watched beside the people
       in the call (Ryan, 2026-09-28); Regular is where a call opens; Large is
       the whole window. MOVE IS A GRIP AND THE SIZE IS MINUS AND PLUS, the
       radio's own buttons (Ryan, 2026-10-25, after the radio's of 2026-10-17):
       each of minus and plus is named for the size it goes to, and at either
       end the one with nowhere to go stays where it is, focusable, and says
       so, so the keyboard is never dropped off the bar. Not remembered:
       nothing about a call is kept, in the browser either. */
    // Moves like the radio, with the radio's own Mover. Not remembered either.
    var move = el('button', 'cb-btn cb-icon-btn cb-move');
    move.type = 'button';
    move.setAttribute('aria-label', 'Move');
    move.appendChild(barIcon('grip'));
    move.setAttribute('aria-describedby', 'cb-call-move-how');
    var moveHow = el('span', 'sr', 'Drag to move the call, or press and use the arrow keys. Home puts it back in the corner.');
    moveHow.id = 'cb-call-move-how';
    var sizer = el('span', 'cb-sizer');
    sizer.setAttribute('role', 'group');
    sizer.setAttribute('aria-label', 'Call size');
    var smaller = el('button', 'cb-btn cb-icon-btn cb-smaller');
    smaller.appendChild(barIcon('minus'));
    var larger = el('button', 'cb-btn cb-icon-btn cb-larger');
    larger.appendChild(barIcon('plus'));
    sizer.appendChild(smaller);
    sizer.appendChild(larger);
    var leave = el('button', 'cb-btn cb-call-leave', 'Leave the call');
    var mover = null, now = 'regular';
    function size(to) {
      var top = CALL_SIZES.length - 1, i = CALL_SIZES.indexOf(to);
      now = to;
      CALL_SIZES.forEach(function (s) { box.classList.toggle('cb-call--' + s, s === to && s !== 'regular'); });
      smaller.setAttribute('aria-label', i > 0 ? 'Smaller: ' + CALL_SAYS[CALL_SIZES[i - 1]] : 'Smaller: already a stamp');
      larger.setAttribute('aria-label', i < top ? 'Larger: ' + CALL_SAYS[CALL_SIZES[i + 1]] : 'Larger: already the whole window');
      smaller.setAttribute('aria-disabled', String(i === 0));
      larger.setAttribute('aria-disabled', String(i === top));
      // Leave alone where the bar is narrow, so it stays on the buttons' row (Ryan, 2026-10-30).
      leave.textContent = to === 'stamp' || to === 'small' || (to === 'regular' && CALL_NARROW && CALL_NARROW.matches) ? 'Leave' : 'Leave the call';
      // Placed again at once, not only when the ResizeObserver gets round to
      // it: a call moved to a corner and made Large hung off the screen until
      // then, and a hidden tab never gets round to it at all.
      if (mover) put();
    }
    // One size down or up; at either end, the button with nowhere to go says so.
    function step(by) {
      // Under a hosted film in the chat page's middle, minus and plus give it more or less of the column (dockTo).
      if (docked && docked.step && box.classList.contains('cb-call--app')) {
        if (docked.step(by)) unsay();
        else note(by < 0 ? 'The call is as short as it goes under the film.' : 'The call is as tall as it goes under the film.');
        return;
      }
      // Lined up under a room's screen, minus and plus make it shorter and taller there (lineTo).
      if (lined && lined.seen && lined.step) {
        if (lined.step(by)) unsay();
        else note(by < 0 ? 'The call is as short as it goes under the screen.' : 'The call is as tall as it goes under the screen.');
        return;
      }
      var i = CALL_SIZES.indexOf(now), j = Math.max(0, Math.min(CALL_SIZES.length - 1, i + by));
      if (j === i) { note(by < 0 ? 'The call is as small as it goes.' : 'The call is as large as it goes.'); return; }
      unsay();
      size(CALL_SIZES[j]);
    }
    // Under a room's screen the two buttons change its height, and say so.
    function heightWords(on, under) {
      if (!on) { size(now); return; }
      smaller.setAttribute('aria-label', 'Shorter, under ' + (under || 'the screen'));
      larger.setAttribute('aria-label', 'Taller, under ' + (under || 'the screen'));
      smaller.setAttribute('aria-disabled', 'false');
      larger.setAttribute('aria-disabled', 'false');
    }
    if (CALL_NARROW && CALL_NARROW.addEventListener) CALL_NARROW.addEventListener('change', function () { size(now); });
    smaller.type = larger.type = leave.type = 'button';
    leave.setAttribute('aria-label', 'Leave the call');
    smaller.addEventListener('click', function () { step(-1); });
    larger.addEventListener('click', function () { step(1); });
    leave.addEventListener('click', function () { leaveIt(); });
    // What Move or Pop out says when pressed; it goes again after a while.
    var moveSaid = el('p', 'cb-call-note cb-call-said');
    moveSaid.setAttribute('role', 'status');
    moveSaid.hidden = true;
    var moveSaidFor = null;
    function note(s) {
      moveSaid.textContent = s;
      moveSaid.hidden = false;
      clearTimeout(moveSaidFor);
      moveSaidFor = setTimeout(function () { moveSaid.hidden = true; }, 8000);
    }
    function unsay() { clearTimeout(moveSaidFor); moveSaid.hidden = true; }
    /* POP OUT moves the call into a window of its own, which stays open while
       you go from room to room in this one. The call here hangs up and the
       new window asks for it afresh, on 8x8's first screen again, because a
       frame cannot be carried from one window to another without starting
       over. Not at Small or Stamp, where the bar has no room for it.
       IT SAYS SO BEFORE IT DOES IT (Ryan's ask, 2026-11-06): the first press
       opens a line under the bar saying that popping out drops you from the
       call and you join again in the new window, with Pop out and rejoin and
       Stay in the call; only the second opens the window, so nobody is
       dropped from a call by a button that looked like it only moved it. */
    var pop = null, popAsk = null;
    if (how.pop) {
      pop = el('button', 'cb-btn cb-call-pop', 'Pop out');
      pop.type = 'button';
      pop.title = 'Popping out drops you from the call: you join again in its own window.';
      var popHow = el('span', 'sr', 'Popping out drops you from the call here, and you join again in a window of its own, which stays open while you go from room to room. It asks first.');
      popHow.id = 'cb-call-pop-how';
      pop.setAttribute('aria-describedby', 'cb-call-pop-how');
      pop.setAttribute('aria-expanded', 'false');
      popAsk = el('div', 'cb-call-note cb-call-popask');
      popAsk.id = 'cb-call-popask';
      popAsk.hidden = true;
      pop.setAttribute('aria-controls', popAsk.id);
      popAsk.appendChild(el('p', null, 'Popping out drops you from this call. You join it again in its own window, on the call\u2019s first screen.'));
      var popGo = el('button', 'cb-btn', 'Pop out and rejoin'), popStay = el('button', 'cb-btn', 'Stay in the call');
      popGo.type = popStay.type = 'button';
      var popRow = el('p', 'cb-call-popask__row');
      popRow.appendChild(popGo);
      popRow.appendChild(popStay);
      popAsk.appendChild(popRow);
      var asking = function (on) {
        popAsk.hidden = !on;
        pop.setAttribute('aria-expanded', String(on));
        if (mover) mover.place();
      };
      pop.addEventListener('click', function () {
        var on = popAsk.hidden;
        asking(on);
        if (on) popGo.focus();
      });
      popGo.addEventListener('click', function () {
        asking(false);
        if (!how.pop()) { note('Your browser stopped the window opening. Allow pop-ups for stimpunks.world to pop the call out, or stay in it here.'); pop.focus(); }
      });
      popStay.addEventListener('click', function () { asking(false); pop.focus(); });
      popAsk.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); asking(false); pop.focus(); } });
    }
    if (!whole) { bar.appendChild(move); bar.appendChild(moveHow); }
    if (pop) { bar.appendChild(pop); bar.appendChild(popHow); }
    if (!whole) bar.appendChild(sizer);
    // The call's own window brings buttons of its own (call-window.js): Show the chat, Show the page.
    (how.tools || []).forEach(function (t) { bar.appendChild(t); });
    bar.appendChild(leave);
    size('regular');
    box.appendChild(bar);
    if (popAsk) box.appendChild(popAsk);
    box.appendChild(moveSaid);
    if (how.said) box.appendChild(how.said);
    /* ONE LINE, AND WHAT IS KEPT IS A LINK (Ryan, 2026-11-01: the note took
       two lines in every call). The privacy page says what stimpunks.world
       keeps while you are in a call; the link opens it in a new tab, because
       following it here would leave the page, and leaving the page hangs up. */
    var standing = el('p', 'cb-call-note', whole
      ? 'Closing this window hangs up. You can go from room to room in the one you came from. '
      : 'Leaving this page hangs up. ');
    var kept = el('a', null, 'What we keep while you are in a call');
    kept.href = '/privacy.html#calls';
    kept.target = '_blank';
    kept.rel = 'noopener';
    standing.appendChild(kept);
    standing.appendChild(document.createTextNode(' (opens in a new tab).'));
    box.appendChild(standing);
    /* WHO IS IN THE CALL, just above 8x8's own Join button, which is where
       somebody is looking when they decide (Ryan, 2026-09-29). call.js never
       asks for it: cb.js fills it from the answer the radio already gets, under
       the radio's rule, so a guest with no radio never sees it and it stays
       hidden. Not a live region: it is redrawn every few seconds. */
    var who = el('p', 'cb-call-note cb-call-who');
    who.hidden = true;
    box.appendChild(who);
    var screen = el('div', 'cb-call-screen');
    screen.appendChild(frame);
    box.appendChild(screen);
    root.appendChild(box);
    document.body.appendChild(host);
    if (whole) {
      leave.focus();
      return { host: host, room: here.tag, who: who, off: function () {} };
    }
    mover = new Mover(box, bar, move, { x: null, y: null }, 'left', 'cb-call--held', null, function () {
      note('Drag the bar to move the call, or use the arrow keys while Move has the keyboard. Home puts it back in the corner.');
    });
    function put() {
      if (now === 'beside') {
        var at = besideOf();
        box.style.setProperty('--cb-beside-left', Math.round(at.left) + 'px');
        box.style.setProperty('--cb-beside-w', Math.round(at.width) + 'px');
      }
      mover.place();
    }
    window.addEventListener('resize', put);
    // The radio moving or changing size moves where Beside the radio is.
    var radio = radioBox(), follow = null;
    if (radio) {
      follow = { ro: window.ResizeObserver ? new ResizeObserver(function () { if (now === 'beside') put(); }) : null,
                 mo: new MutationObserver(function () { if (now === 'beside') put(); }) };
      if (follow.ro) follow.ro.observe(radio);
      follow.mo.observe(radio, { attributes: true, attributeFilter: ['style', 'class'] });
    }
    // Minus and plus change its size, so it is placed again to keep it on the screen.
    var watch = window.ResizeObserver ? new ResizeObserver(put) : null;
    if (watch) watch.observe(box);
    // Docked into the chat app on a phone (dockTo), it fills its place and does not move.
    mover.still = function () { return box.classList.contains('cb-call--app') || box.classList.contains('cb-call--lined') || now === 'beside'; };
    put();
    leave.focus();
    return { host: host, box: box, mover: mover, room: here.tag, who: who, words: heightWords, off: function () {
      window.removeEventListener('resize', put);
      if (watch) watch.disconnect();
      if (follow) { if (follow.ro) follow.ro.disconnect(); follow.mo.disconnect(); }
    } };
  }

  var current = null;

  /* LEAVE SITE? WHILE A CALL IS UP (Ryan's ask, 2026-10-24): every room is a
     page, and a page that goes takes its call with it, so while a call is open
     in this page the browser asks before any way off it, a link in the room,
     Back or closing the tab. Its words are the browser's own. Links in the
     radio never ask, because while a call is up they open in a new tab
     instead (cb.js, callUp). Not in the call's own window, where closing is
     the way out and a second Pop out replaces what is in it; and listened for
     only while a call is up, because a page that listens for leaving is kept
     out of the browser's back-forward cache. */
  function guard(e) { e.preventDefault(); e.returnValue = ''; return ''; }
  function guarding(on) {
    if (on) window.addEventListener('beforeunload', guard);
    else window.removeEventListener('beforeunload', guard);
  }

  /* why: nothing when somebody pressed Leave, 'switch' when another call is
     taking this one's place, 'away' when it has popped out into its own
     window. Whatever opened it is told which. */
  function leave(why) {
    if (!current) return;
    var c = current;
    current = null;
    guarding(false);
    unline();
    c.off();
    c.host.remove();
    mic = null;
    if (isWindow) say();
    if (c.left) c.left(why);
    changed();
    micShown();
  }

  /* A CALL OPENED OR LEFT ANYWHERE ON THE PAGE IS TOLD TO THE PAGE, as
     love-call on window, with nothing in it: the radio asks loveCall which
     call is open. A room's own call panel (callroom.js) opens calls too, and
     until 2026-11-01 the radio heard of those only when it next looked, so it
     went on saying Join this room's call to somebody in the call. */
  function changed() {
    try { window.dispatchEvent(new CustomEvent('love-call')); } catch (e) {}
  }

  /* ── YOUR MICROPHONE, AS THE CALL ITSELF SAYS IT IS ───────────────────────
     Ryan's ask, 2026-12-30, for the chat page's strip (cb.js, meMake), after
     trying it in a real call the same day. The call is 8x8's frame, so nothing
     here touches a microphone: the page asks the frame whether you are muted
     and to mute or unmute you, in the messages Jitsi's external API uses,
     spoken from our side, so no script of 8x8's is loaded (love-embed.js does
     the same with YouTube). MIC_ID on the end of the call's address is what
     makes the frame speak; it says __ready__ until the page says it back.
       · mic is true (on), false (muted), or null: NOT KNOWN, and then nothing
         is shown or offered, because a wrong one is worse than none. It is
         null until you have joined, and the first answer is asked for, since
         the frame's first message says not muted before it has looked.
       · the frame can only flip it, so setMic asks first, flips only if it
         must, and answers with what the frame says after, never with what
         was asked for.
       · the frame says a good deal more (names, who came in). Everything but
         joining, leaving and your own mute is dropped here, unread. */
  var MIC_ID = 1, MIC_SCOPE = 'jitsi_meet_external_api_' + MIC_ID, MIC_FROM = 'https://8x8.vc', MIC_WAIT = 4000;
  var mic = null, micAsks = {}, micSeq = 0, micWaits = [];
  function micPost(method, params) {
    var w = current && current.frame && current.frame.contentWindow;
    if (w) w.postMessage(JSON.stringify({ postis: true, scope: MIC_SCOPE, method: method, params: params }), MIC_FROM);
  }
  function micShown() {
    try { window.dispatchEvent(new CustomEvent('love-mic')); } catch (e) {}
    var now = micNow();
    micWaits = micWaits.filter(function (w) { return now === w.want ? w.done() : true; });
  }
  function micIs(on) {
    if (mic === on) return;
    mic = on;
    if (isWindow) say();
    micShown();
  }
  // Whether the frame says you are muted: true, false, or null if it does not answer.
  function micAsk() {
    return new Promise(function (done) {
      var id = ++micSeq;
      var over = setTimeout(function () { delete micAsks[id]; done(null); }, MIC_WAIT);
      micAsks[id] = function (muted) { clearTimeout(over); delete micAsks[id]; done(typeof muted === 'boolean' ? muted : null); };
      micPost('message', { type: 'request', id: id, data: { name: 'is-audio-muted' } });
    });
  }
  function micLook() {
    var c = current;
    return micAsk().then(function (muted) {
      if (current === c && c && c.joined) micIs(muted === null ? null : !muted);
      return mic;
    });
  }
  window.addEventListener('message', function (e) {
    if (!current || !current.frame || e.source !== current.frame.contentWindow || e.origin !== MIC_FROM || typeof e.data !== 'string') return;
    var m;
    try { m = JSON.parse(e.data); } catch (x) { return; }
    if (!m || m.scope !== MIC_SCOPE) return;
    if (m.method === '__ready__') { micPost('__ready__', m.params); return; }
    var p = m.params || {}, d = p.data || {};
    if (p.type === 'response') { if (micAsks[p.id]) micAsks[p.id](p.result); return; }
    if (d.name === 'video-conference-joined') { current.joined = true; micLook(); }
    else if (d.name === 'video-conference-left') { current.joined = false; micIs(null); }
    else if (d.name === 'audio-mute-status-changed' && current.joined && typeof d.muted === 'boolean') micIs(!d.muted);
  });
  // This page's call, or the one its own window holds, as that window last said.
  function micNow() { return current ? mic : away && typeof away.mic === 'boolean' ? away.mic : null; }
  // Resolves with micNow() once it is what was asked for, or after a wait whatever it is.
  function micWait(want, ms) {
    return new Promise(function (done) {
      if (micNow() === want) { done(want); return; }
      var w = { want: want, done: function () { clearTimeout(over); done(micNow()); return false; } };
      var over = setTimeout(function () { micWaits = micWaits.filter(function (x) { return x !== w; }); done(micNow()); }, ms);
      micWaits.push(w);
    });
  }
  var micBusy = null;
  function setMic(on) {
    if (micBusy) return micBusy;
    var go;
    if (!current) {
      if (!line || !away) return Promise.resolve(null);
      line.postMessage({ mic: on, tag: away.tag });
      go = micWait(on, MIC_WAIT * 2 + 1000);
    } else {
      var c = current;
      go = micLook().then(function (now) {
        if (now === null || now === on || current !== c) return now;
        micPost('message', { type: 'event', data: { name: 'toggle-audio', data: [] } });
        return micWait(on, MIC_WAIT);
      });
    }
    micBusy = go.then(function (r) { micBusy = null; return r; });
    return micBusy;
  }

  /* ── The call's own window, and the line to it ─────────────────────────
     isWindow: this page is call-window.html. away: on any other page, the
     call a window of its own holds, as that window last said ({tag, name,
     title}), or null. Only inside this browser, and only while both are open. */
  var line = typeof BroadcastChannel === 'function' ? new BroadcastChannel('love-call') : null;
  var isWindow = false, holding = null, away = null, listeners = [];
  function say() {
    if (!line || !isWindow) return;
    var r = current ? holding : null;
    line.postMessage({ window: r ? { tag: r.tag, name: r.name, title: r.title || '', mic: mic } : null });
  }
  function heard(r) {
    away = r && typeof r.tag === 'string' ? r : null;
    listeners.forEach(function (fn) { fn(away); });
    micShown();
  }
  if (line) line.onmessage = function (e) {
    var d = e.data || {};
    if (isWindow) {
      if (d.ask) say();
      if (d.leave && current && current.room === d.leave) leave();
      if (typeof d.mic === 'boolean' && current && current.room === d.tag) setMic(d.mic);
      return;
    }
    if ('window' in d) heard(d.window);
  };
  // The window's call goes when the window does.
  window.addEventListener('pagehide', function () { if (isWindow && line) line.postMessage({ window: null }); });

  function popOut(room) {
    var q = 'tag=' + encodeURIComponent(room.tag) + '&name=' + encodeURIComponent(room.name) +
      (room.title ? '&title=' + encodeURIComponent(room.title) : '');
    var w = null;
    try { w = window.open(WINDOW + '#' + q, WINDOW_NAME, 'popup,width=760,height=680'); } catch (e) { w = null; }
    if (!w) return false;
    // Said at once, so the radio shows where the call went; the window says it
    // again once it is up, and says null if it could not open the call.
    heard({ tag: room.tag, name: room.name, title: room.title || '' });
    if (current && current.room === room.tag) leave('away');
    return true;
  }

  /* Bring the window to the front. window.open with no address finds a window
     by its name without loading anything into it; if there is none, the
     browser makes a blank one, which is closed again at once. */
  function showAway() {
    var w = null;
    try { w = window.open('', WINDOW_NAME); } catch (e) { w = null; }
    if (!w) return false;
    var ours = false;
    try { ours = w.location.pathname === WINDOW; } catch (e) { ours = false; }
    if (!ours) { try { w.close(); } catch (e) { /* gone */ } heard(null); return false; }
    try { w.focus(); } catch (e) { /* the browser decides */ }
    return true;
  }

  // Ask the window to hang up and close.
  function leaveAway() {
    if (line && away) line.postMessage({ leave: away.tag });
    heard(null);
  }

  // The radio's way to hear about the window, asked once when it starts.
  function onAway(fn) {
    listeners.push(fn);
    if (line) line.postMessage({ ask: true });
  }

  /* Open a room's call. room is {tag, name}, and a call that is no one room's,
     the World call, brings its own title as well; opts.left runs after the call
     is left, so whatever opened it can take the keyboard back. It answers
     with {ok, said, status}: said is a sentence for the opener to show. */
  function open(room, opts) {
    opts = opts || {};
    if (opts.whole) isWindow = true;
    // One call at a time, here or in a window of its own: joining one in this
    // page hangs up the one in the window, once this one has opened.
    var hungUp = false;
    var pass = cbPass(), headers = { 'accept': 'application/json', 'content-type': 'application/json' };
    if (pass) headers.authorization = 'Bearer ' + pass;
    // A conversation's call asks by who it is with; the server names it (dmCallFor).
    var b = room.with ? { with: room.with, ring: room.ring === true } : { room: room.tag };
    return fetch('/cb/call', { method: 'POST', headers: headers, body: JSON.stringify(b), credentials: 'omit', cache: 'no-store' })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (body) { return { status: r.status, body: body }; }); })
      .then(function (r) {
        if (r.status !== 200 || !r.body.src) {
          // The call's own window says it holds nothing, so no radio shows it held.
          if (opts.whole) say();
          var said = r.body && typeof r.body.error === 'string' && r.body.error ? r.body.error
            : r.status === 404 ? 'Calls only answer on stimpunks.world itself.'
            : 'The call could not be opened. Try again in a moment.';
          return { ok: false, status: r.status, said: said };
        }
        // A conversation's call is held under the name the server gave it.
        if (room.with && typeof r.body.room === 'string') room = Object.assign({}, room, { tag: r.body.room });
        return new Promise(function (done) {
          withEmbed(function () {
            var frame = window.loveEmbed && window.loveEmbed.frameUrl(r.body.src + '&jitsi_meet_external_api_id=' + MIC_ID, room.title || 'The call in ' + room.name);
            if (!frame) { if (opts.whole) say(); done({ ok: false, said: 'The call could not be opened on this page.' }); return; }
            if (!opts.whole && away) { leaveAway(); hungUp = true; }
            leave('switch');
            current = callWindow(room, frame, leave, {
              whole: !!opts.whole,
              tools: opts.tools, said: opts.said,
              // The window asks with the pass.
              // A conversation's call has no name a window could ask for again.
              pop: pass && !opts.whole && line && !room.with ? function () { return popOut(room); } : null
            });
            current.left = opts.left;
            current.frame = frame;
            if (!opts.whole) guarding(true);
            holding = room;
            say();
            changed();
            done({ ok: true, said: (hungUp ? 'The call in its own window has been hung up. ' : '') + 'The call is open at the foot of the page. Your browser may ask about your camera and microphone so its first screen can show a preview; both start off, and nothing goes to the call until you join there.' });
          });
        });
      })
      .catch(function () { if (opts.whole) say(); return { ok: false, said: 'No signal. The call could not be opened.' }; });
  }

  /* THE CHAT APP'S CALL (cb.js, appCall; Ryan's ask, 2026-10-30, after
     Discord's mobile app): on a phone the call open in the chat page is not a
     window over the chat but the screen between the radio's bar and its tabs,
     shown while the Call tab is and kept going, out of sight, while another
     tab is. On a wide window it is the chat's middle column, with the chat
     beside it (2026-11-01). at is { top, bottom, left, right, shown } in
     pixels from the window's edges (left and right 0 when not given), or
     null to put it back as a window. It does not move there, so its grip is
     not shown (cb.css), and neither are minus and plus, unless at.step is
     given: under a hosted film in the middle (Ryan's ask, 2026-11-08), they
     give the call more or less of the column, and step(by) answers whether
     it could. */
  var docked = null;
  function dockTo(at) {
    if (!current || !current.box) return;
    var b = current.box, had = !!(docked && docked.step), step = at && at.step || null;
    docked = at ? { step: step } : null;
    b.classList.toggle('cb-call--sized', !!step);
    if (had !== !!step && current.words) current.words(!!step, 'the film');
    b.classList.toggle('cb-call--app', !!at);
    b.classList.toggle('cb-call--behind', !!at && !at.shown);
    if (at) {
      b.style.setProperty('--cb-app-top', Math.round(at.top) + 'px');
      b.style.setProperty('--cb-app-bottom', Math.round(at.bottom) + 'px');
      b.style.setProperty('--cb-app-left', Math.round(at.left || 0) + 'px');
      b.style.setProperty('--cb-app-right', Math.round(at.right || 0) + 'px');
    }
    if (current.mover) current.mover.place();
  }

  /* LINED UP WITH THE ROOM'S SCREEN (cb.js, lineCall; Ryan's ask, 2026-11-01):
     on a wide window, a call open in a room's page stands in a place cb.js
     keeps for it under the room's first screen, rather than over the page.
     It is placed in the page, not the window, so it scrolls with the screen
     and nothing has to chase the scroll; and once that place has scrolled
     right out of sight it is the window in the corner again, so the call is
     never out of reach. slot is the element it stands over, or null to put
     it back as a window. It does not move or change size there. */
  var lined = null;
  // The call's own class, and minus and plus saying what they do, only when it changes.
  function lineWords(b, on) {
    if (b.classList.contains('cb-call--lined') === on) return;
    b.classList.toggle('cb-call--lined', on);
    if (current && current.words) current.words(on);
  }
  function unline() {
    if (!lined) return;
    lined.io.disconnect();
    if (lined.ro) lined.ro.disconnect();
    window.removeEventListener('resize', lined.place);
    lined = null;
  }
  function lineTo(slot, step) {
    if (lined && slot && lined.slot === slot) { lined.step = step || null; lined.place(); return; }
    unline();
    if (!current || !current.box) return;
    var b = current.box;
    if (!slot || !window.IntersectionObserver) {
      lineWords(b, false);
      if (current.mover) current.mover.place();
      return;
    }
    var l = lined = { slot: slot, seen: true, step: step || null };
    l.place = function () {
      if (lined !== l || !current) return;
      if (!l.seen) {
        lineWords(b, false);
        if (current.mover) current.mover.place();
        return;
      }
      lineWords(b, true);
      if (current.mover) current.mover.place();
      // Where the call's own containing block starts, whichever element that
      // is in a room's page: measured, not assumed.
      b.style.setProperty('--cb-line-top', '0px');
      b.style.setProperty('--cb-line-left', '0px');
      var o = b.getBoundingClientRect(), r = slot.getBoundingClientRect();
      b.style.setProperty('--cb-line-top', Math.round(r.top - o.top) + 'px');
      b.style.setProperty('--cb-line-left', Math.round(r.left - o.left) + 'px');
      b.style.setProperty('--cb-line-w', Math.round(r.width) + 'px');
      b.style.setProperty('--cb-line-h', Math.round(r.height) + 'px');
    };
    l.io = new IntersectionObserver(function (seen) {
      var was = l.seen;
      l.seen = seen[seen.length - 1].isIntersecting;
      if (l.seen !== was) l.place();
    });
    l.io.observe(slot);
    // Anything above it growing moves it down: the place follows.
    l.ro = window.ResizeObserver ? new ResizeObserver(function () { l.place(); }) : null;
    if (l.ro) { l.ro.observe(slot); l.ro.observe(document.body); }
    window.addEventListener('resize', l.place);
    l.place();
  }

  // The who-is-in-the-call line of the window open for this room, if one is.
  function whoLine(tag) { return current && current.room === tag ? current.who : null; }

  // Which call is open, by its room's tag, so a button can tell its own call
  // from another: the radio has this room's and the World's.
  function openRoom() { return current ? current.room : null; }

  // The call open in this page, as { tag, name, title }, or null.
  function inPage() { return current && holding ? holding : null; }

  // The keyboard on the call's window, ringed however it got there (the chat page's Show).
  function focusCall() {
    if (!current || !current.box) return false;
    current.box.tabIndex = -1;
    current.box.focus();
    return true;
  }

  window.loveCall = { Mover: Mover, open: open, leave: leave, isOpen: function () { return !!current; }, openRoom: openRoom, current: inPage, focus: focusCall, mic: micNow, setMic: setMic, whoLine: whoLine, dockTo: dockTo, lineTo: lineTo,
    // popOut: the radio's own window, where the radio is the whole window,
    // sends a call straight into a window of its own (cb.js, setCall).
    away: function () { return away; }, onAway: onAway, showAway: showAway, leaveAway: leaveAway, popOut: popOut,
    schemes: SCHEMES, schemeFor: schemeFor, keepsColour: KEEPS_COLOUR, dress: dress, redress: redress,
    // The grip, minus and plus, for the radio's bar as well as a call's.
    barIcon: barIcon,
    // love-embed.js, loaded once on the first press that needs it (the CB's link cards too).
    withEmbed: withEmbed };
})();
