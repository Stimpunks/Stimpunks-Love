/* The writing desk in The Road to Rivendell (Helen Edgar's ask, 2026-12-01: "an
   elvish translator ... so people can write messages in Tengwar").

   tengwar.js does the writing; this file is only the desk: the box you type in,
   the leaf the Tengwar is shown on, and three things to do with it. Copy puts
   the letters on your clipboard. Save draws them on a canvas and hands you a
   PNG, which is your own save to your own device. Put it in the radio's message
   box hands the letters, with the English after them, to the CB through
   window.loveRadioSay, which sends nothing: Transmit is still your own press.

   THE DESK KEEPS NOTHING AND SENDS NOTHING. No storage, no request, no timer.
   What you type is gone when you leave the page. tools/make-road-to-rivendell.py
   reads this file for exactly that. The desk ships hidden, so a page with no
   script shows no box that does nothing. The words to try under the box are
   the data's, ours, and each only fills the box. */
(function () {
  var desk = document.querySelector('[data-tw-desk]');
  if (!desk || !window.loveTengwar) return;
  var box = desk.querySelector('[data-tw-box]');
  var leaf = desk.querySelector('[data-tw-leaf]');
  var acts = desk.querySelector('[data-tw-acts]');
  var says = desk.querySelector('[data-tw-says]');
  if (!box || !leaf || !acts || !says) return;
  var shipped = leaf.textContent;

  function say(words) { says.textContent = ''; says.textContent = words; }
  function plain() { return box.value.replace(/\s+/g, ' ').trim(); }
  function written() { return window.loveTengwar.write(box.value).replace(/[ \t]+\n/g, '\n').trim(); }

  function draw() {
    var has = !!plain();
    leaf.textContent = has ? written() : shipped;
    acts.hidden = !has;
    if (!has) says.textContent = '';
  }
  box.addEventListener('input', draw);

  desk.addEventListener('click', function (e) {
    var b = e.target && e.target.closest ? e.target.closest('button') : null;
    if (!b) return;
    if (b.hasAttribute('data-tw-try')) { box.value = b.getAttribute('data-tw-try'); draw(); say('Written. Change the words in the box to write your own.'); return; }
    if (!plain()) return;
    if (b.hasAttribute('data-tw-copy')) {
      if (!navigator.clipboard || !navigator.clipboard.writeText) { say('This browser will not let a page copy. Save it as a picture instead.'); return; }
      navigator.clipboard.writeText(written()).then(
        function () { say('Copied. It will show as Tengwar on the CB here, and anywhere else that has a Tengwar font laid out the same way. Anywhere else it shows as empty boxes, so save the picture for those.'); },
        function () { say('The browser would not copy it. Save it as a picture instead.'); });
      return;
    }
    if (b.hasAttribute('data-tw-radio')) {
      var words = written().replace(/\s*\n+\s*/g, ' ') + '\n(' + plain() + ')';
      if (window.loveRadioSay && window.loveRadioSay(words)) say('It is in the radio’s message box, with the English after it. Nothing is sent until you press Transmit there.');
      else say('The CB is for people signed on. Sign on with the bar at the foot of the page, then press this again.');
      return;
    }
    if (b.hasAttribute('data-tw-save')) picture();
  });

  /* The picture: the leaf's own paper and ink, the Tengwar, the English small
     under it, and whose font it is, because a typeface travels with its credit. */
  function picture() {
    var look = getComputedStyle(leaf), paper = look.backgroundColor, ink = look.color;
    var face = '"Alcarin Tengwar"', W = 1200, pad = 70, size = 58, lead = 112;
    var ready = document.fonts && document.fonts.load ? document.fonts.load(size + 'px ' + face, '') : Promise.resolve();
    ready.then(function () {
      var c = document.createElement('canvas'), g = c.getContext('2d');
      g.font = size + 'px ' + face;
      var lines = [];
      written().split('\n').forEach(function (row) {
        var line = '';
        row.split(' ').forEach(function (w) {
          var next = line ? line + ' ' + w : w;
          if (line && g.measureText(next).width > W - pad * 2) { lines.push(line); line = w; } else line = next;
        });
        lines.push(line);
      });
      g.font = '24px Georgia, serif';
      var small = [], row = '';
      plain().split(' ').forEach(function (w) {
        var next = row ? row + ' ' + w : w;
        if (row && g.measureText(next).width > W - pad * 2) { small.push(row); row = w; } else row = next;
      });
      small.push(row);
      var H = pad + lines.length * lead + 30 + small.length * 34 + 60 + pad;
      c.width = W; c.height = H;
      g.fillStyle = paper; g.fillRect(0, 0, W, H);
      g.fillStyle = ink; g.textBaseline = 'alphabetic';
      g.font = size + 'px ' + face;
      var y = pad + 62;
      lines.forEach(function (l) { g.fillText(l, pad, y); y += lead; });
      y += 4;
      g.font = '24px Georgia, serif';
      small.forEach(function (l) { g.fillText(l, pad, y); y += 34; });
      g.font = '17px Georgia, serif';
      g.fillText('Written at the desk in The Road to Rivendell, stimpunks.world. The letters are Alcarin Tengwar, by Toshi Omagari.', pad, H - pad + 18);
      c.toBlob(function (blob) {
        if (!blob) { say('The browser would not make the picture.'); return; }
        var url = URL.createObjectURL(blob), a = document.createElement('a');
        a.href = url;
        a.download = 'tengwar.png';
        document.body.appendChild(a);
        a.click();
        a.remove();
        URL.revokeObjectURL(url);
        say('Saved as tengwar.png, wherever your browser puts downloads. It went nowhere else.');
      }, 'image/png');
    }, function () { say('The Tengwar letters have not loaded, so there is nothing to draw yet. Try again in a moment.'); });
  }

  desk.hidden = false;
  draw();
})();
