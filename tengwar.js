/* tengwar.js: English words written in Tengwar letters, for the writing desk in
   The Road to Rivendell (Helen Edgar's ask, 2026-12-01: "so people can write
   messages in Tengwar").

   IT WRITES, IT DOES NOT TRANSLATE. The words stay English; only the letters
   change. Nothing here turns English into Sindarin or Quenya, because a
   translation nobody can check is a guess wearing a language.

   THE MODE is one common way of writing English in Tengwar, after the general
   use J. R. R. Tolkien describes in Appendix E of The Lord of the Rings: every
   consonant is a letter (a tengwa), every vowel is a mark (a tehta) over the
   consonant that FOLLOWS it, a vowel with no consonant after it sits on a
   carrier, a silent final e is a dot under the consonant before it, a doubled
   consonant is one letter with a bar under it, n or m before t, d, k, p, b is a
   bar over that letter, and "the", "of" and "and" are his short forms. It
   follows spelling, not sound, so it is not the only way and not the best one
   for every word. The page says so, and says to ask somebody who knows before
   anything is inked on skin.

   THE LETTERS are code points in the private use area as the Alcarin Tengwar
   font maps them (Toshi Omagari's, after the Free Tengwar project's mapping),
   written into this file between the markers below by
   tools/make-road-to-rivendell.py out of data/road-to-rivendell.json. Never
   hand-edit between them.

   It keeps nothing, sends nothing, reads no clock and builds no markup. */
(function (root) {
  /* tengwar:letters:begin */
  var L = {"tinco":"\ue000","parma":"\ue001","calma":"\ue002","quesse":"\ue003","ando":"\ue004","umbar":"\ue005","anga":"\ue006","ungwe":"\ue007","thule":"\ue008","formen":"\ue009","harma":"\ue00a","ampa":"\ue00d","unque":"\ue00f","numen":"\ue010","malta":"\ue011","nwalme":"\ue013","ore":"\ue014","vala":"\ue015","anna":"\ue016","the":"\ue01c","of":"\ue01d","romen":"\ue020","lambe":"\ue022","silme":"\ue024","silmeN":"\ue025","esse":"\ue026","esseN":"\ue027","hyarmen":"\ue028","hwestaS":"\ue029","ure":"\ue02b","long":"\ue02c","short":"\ue02e","a":"\ue040","y":"\ue042","i":"\ue044","under":"\ue045","e":"\ue046","ee":"\ue048","o":"\ue04a","u":"\ue04c","bar":"\ue050","double":"\ue051","hook":"\ue059","comma":"\ue060","stop":"\ue061","bang":"\ue065","ask":"\ue066"};
  /* tengwar:letters:end */

  var VOWELS = 'aeiou';
  var PAIRS = { ch: 'calma', sh: 'harma', th: 'thule', ph: 'formen', wh: 'hwestaS', gh: 'unque', ng: 'nwalme', ck: 'quesse' };
  var ONE = { b: 'umbar', d: 'ando', f: 'formen', g: 'ungwe', h: 'hyarmen', j: 'anga', k: 'quesse', l: 'lambe',
              m: 'malta', n: 'numen', p: 'parma', q: 'quesse', t: 'tinco', v: 'ampa', z: 'esse' };
  var WORDS = { the: L.the, of: L.of, and: L.ando + L.bar };
  var NASAL = { n: 'tdk', m: 'pb' };
  var MARKS = { ',': L.comma, ';': L.comma, '.': L.stop, ':': L.stop, '!': L.bang, '?': L.ask };

  function isVowel(c) { return !!c && VOWELS.indexOf(c) >= 0; }

  /* One word, lower case, letters a to z only. */
  function word(w) {
    if (WORDS[w]) return WORDS[w];
    var out = '', held = '', heldTwice = false, vowelsSeen = 0, lastWasConsonant = false;
    var mark = function () { return heldTwice ? (held === 'e' ? L.ee : L[held] + L[held]) : L[held]; };
    var onCarrier = function () {
      if (!held) return;
      out += heldTwice ? L.long + L[held] : L.short + L[held];
      held = ''; heldTwice = false; lastWasConsonant = false;
    };
    var letter = function (name, extra) {
      if (held && name === 'silme') name = 'silmeN';
      if (held && name === 'esse') name = 'esseN';
      out += L[name] + (extra || '') + (held ? mark() : '');
      held = ''; heldTwice = false; lastWasConsonant = true;
    };
    var vowel = function (v) {
      vowelsSeen++;
      if (!held) { held = v; return; }
      if (v === held && !heldTwice && (v === 'e' || v === 'o')) { heldTwice = true; return; }
      if (v === 'i' && !heldTwice) { letter('anna'); lastWasConsonant = false; return; }
      if (v === 'u' && !heldTwice) { letter('ure'); lastWasConsonant = false; return; }
      onCarrier(); held = v;
    };
    for (var i = 0; i < w.length; i++) {
      var c = w[i], next = w[i + 1], two = c + (next || '');
      if (isVowel(c)) { vowel(c); continue; }
      if (c === 'y') {
        if (isVowel(next)) { letter('anna'); continue; }            // yes, beyond
        if (held) { letter('anna'); lastWasConsonant = false; continue; } // day, boy, they
        if (i === w.length - 1) { letter('anna'); lastWasConsonant = false; continue; } // story, by
        vowel('y'); continue;                                         // myth
      }
      if (c === 'w') {
        if (held && !isVowel(next)) { letter('ure'); lastWasConsonant = false; continue; } // how, new, saw
        if (two === 'wh') { letter('hwestaS'); i++; continue; }
        letter('vala'); continue;
      }
      if (c === 'q' && next === 'u') { letter('quesse'); letter('vala'); i++; continue; }
      if (c === 'x') { letter('quesse', L.hook); continue; }
      if (PAIRS[two]) { letter(PAIRS[two]); i++; continue; }
      if ((c === 'n' || c === 'm') && next && NASAL[c].indexOf(next) >= 0 && !PAIRS[next + (w[i + 2] || '')]) {
        letter(ONE[next], L.bar); i++; continue;                      // nt, nd, nk, mp, mb
      }
      var twice = next === c && c !== 'c';
      if (c === 'c') { letter(next === 'e' || next === 'i' || next === 'y' ? 'silmeN' : 'quesse'); continue; }
      if (c === 'r') {
        var after = w[i + (twice ? 2 : 1)];
        letter(isVowel(after) || after === 'y' ? 'romen' : 'ore', twice ? L.double : '');
        if (twice) i++;
        continue;
      }
      if (c === 's') { letter('silme', twice ? L.double : ''); if (twice) i++; continue; }
      if (ONE[c]) { letter(ONE[c], twice ? L.double : ''); if (twice) i++; continue; }
    }
    if (held) {
      if (held === 'e' && !heldTwice && lastWasConsonant && vowelsSeen > 1) out += L.under; // a silent final e
      else onCarrier();
    }
    return out;
  }

  /* Any text. Words become Tengwar; spaces, line ends, numerals and anything
     with no Tengwar here stay as they are. Capitals are written small, because
     this way of writing has no capitals. */
  function write(text) {
    var s = String(text == null ? '' : text).normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase();
    return s.replace(/[a-z]+(?:['’][a-z]+)*|[,;.:!?]/g, function (m) {
      if (MARKS[m]) return MARKS[m];
      return word(m.replace(/['’]/g, ''));
    });
  }

  /* True when a string has a Tengwar letter in it. */
  function has(text) { return /[-]/.test(String(text || '')); }

  root.loveTengwar = { write: write, has: has, letters: L };
})(typeof window !== 'undefined' ? window : globalThis);
