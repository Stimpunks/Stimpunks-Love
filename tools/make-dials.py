#!/usr/bin/env python3
"""Every room has the Glitter dial, folded into its nav line beside the way back.

WHAT THE DIAL IS. "How loud do you want it?" -- Gentle, Regular and MAX
GLITTER -- in its own clothes on every page (love.css §3's .dial), with love.js
filling in the low-stimulation modes, I need a bodymind break and Walk this
room under it. It is the street's argument made into a control: loudness is a
thing the visitor holds, not a property of the page.

WHERE IT IS, AND WHY. Ryan, 2026-12-31: the dial's box "ruins the symmetry of
many pages" and, since it keeps its own clothes in every room, "awkwardly
sticks out as different". It had floated beside each room's words since
2026-11-04, where a tool measured the least bad place for it. Now it is a word
on the line every room already has at the top, "Glitter dial: Regular", in the
room's own link clothes, and the box opens over the page when it is pressed, so
it takes no room and moves nothing. The front page keeps its dial open in the
masthead, because that is where people learn there is one.

WHY THE TOP AND NOT THE FOOT. The person who most needs the dial has just
walked into somewhere too loud, and should not have to go through all of it to
turn it down. So this refuses a page whose way back is not before its <h1>.

HOW. The first .backlink on the page goes into a .navline between dial:begin
and dial:end, with the switch, the box (a popover, so nothing in the room can
clip or cover it) and Bodymind break after it. The switch and the break are
links with role="button" ON PURPOSE: every room dresses its way back its own
way, through a, .backlink or its top line, and a <button> would meet none of
those rules, so each room would need a rule per button. love.js gives them a
button's keys, and love.css hides them where there is no script. The words must
say the setting: a bare icon is a control you have to hunt for.

  · A room's own words on its dial are kept: they are in the block, and a room
    a tool writes says them in a comment, <!-- dial:says ... -->, which wins.
  · No break on a page whose <body> says data-cb="off", love.js's own rule.
  · It refuses a dial anywhere else on a page, and a page with no way back.

WHAT HAS NONE, ON PURPOSE:
  · the call's window, the radio's window and the chat app (tools/windows.py),
    which are windows and the whole screen, not rooms;
  · and the CB's other apps have the box and no nav line: their switch is in
    the bar apps.js draws, so only the box is written here, between the same
    markers;
  · NO_DIAL, each with its reason: a room whose own published words give one.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BEGIN, END = "<!-- dial:begin -->", "<!-- dial:end -->"
OPEN_DIAL = "index.html"
# A page goes in this list only with a reason its own published words give.
NO_DIAL = {}
FINE = "Starts wherever your device says. Nothing moves, flashes, or plays until you say so."
BACK = re.compile(r'<a\b[^>]*\bclass="[^"]*\bbacklink\b[^"]*"[^>]*>.*?</a>', re.S)
BLOCK = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END), re.S)
SAYS = re.compile(r"<!-- dial:says (.*?) -->", re.S)


def box(fine):
    """The dial's box, folded: a popover, the same everywhere."""
    return [
        '<div class="dial" id="dial" popover role="group" aria-label="Glitter dial">',
        '  <p class="dial__label" id="dial-label">HOW LOUD DO YOU WANT IT?</p>',
        '  <div class="dial__row" role="group" aria-labelledby="dial-label">',
        '    <button type="button" class="dial__btn" data-level="gentle"  aria-pressed="false">Gentle</button>',
        '    <button type="button" class="dial__btn" data-level="regular" aria-pressed="false">Regular</button>',
        '    <button type="button" class="dial__btn" data-level="max"     aria-pressed="false">MAX GLITTER</button>',
        "  </div>",
        '  <p class="dial__note" aria-live="polite"></p>',
        f'  <p class="dial__fine">{fine}</p>',
        "</div>",
    ]


# What a CB app has between the markers: the box alone.
BOX = "\n  ".join([BEGIN, *box(FINE), END])


def nav(back, fine, quiet, pad):
    """The nav line: the room's way back, the switch, the box, and the break."""
    rows = [
        BEGIN,
        '<div class="navline">',
        f"  {back}",
        '  <a class="dial-tog backlink" href="#dial" role="button" aria-expanded="false" aria-controls="dial">Glitter dial</a>',
        *("  " + row for row in box(fine)),
    ]
    if not quiet:
        rows.append('  <a class="dial-break backlink" href="#dial" role="button" aria-haspopup="dialog">Bodymind break</a>')
    rows += ["</div>", END]
    return ("\n" + pad).join(rows)


def place(src):
    """The page with its dial in its nav line, or a string saying why not."""
    old = BLOCK.search(src)
    fine = None
    if old:
        m = re.search(r'<p class="dial__fine">(.*?)</p>', old.group(0), re.S)
        fine = m and m.group(1)
        back = BACK.search(old.group(0))
        if not back:
            return None, "has dial markers with no way back between them"
        src = src[:old.start()] + back.group(0) + src[old.end():]
    says = SAYS.search(src)
    if says:
        fine = says.group(1)
    if 'class="dial"' in src:
        return None, ("has a dial outside its nav line. Take it out; a room's own words for its dial go in "
                      "<!-- dial:says ... -->")
    back, h1 = BACK.search(src), src.find("<h1")
    if not back or (0 <= h1 < back.start()):
        return None, "has no way back (class=\"backlink\") before its <h1> to stand the dial beside"
    line = src.rfind("\n", 0, back.start()) + 1
    lead = src[line:back.start()]
    pad = lead if not lead.strip() else "  "
    quiet = bool(re.search(r'<body[^>]*\bdata-cb="off"', src))
    return src[:back.start()] + nav(back.group(0), fine or FINE, quiet, pad) + src[back.end():], None


def main():
    problems, written = [], 0
    for p in sorted(ROOT.glob("*.html")):
        src = p.read_text()
        if p.name in windows.APPS and p.name != windows.RADIO_APP:
            new, n = BLOCK.subn(lambda m: BOX, src)
            if n != 1:
                problems.append(f"{p.name} is one of the CB's apps and has no dial markers for the box its bar opens.")
            elif new != src:
                p.write_text(new)
                written += 1
            continue
        if windows.no_signoff(p.name) or p.name in NO_DIAL:
            continue
        if p.name == OPEN_DIAL:
            if 'class="dial"' not in src or BEGIN in src:
                problems.append(f"{p.name} keeps its dial open in the masthead, and it is not there.")
            continue
        new, why = place(src)
        if why:
            problems.append(f"{p.name} {why}.")
        elif new != src:
            p.write_text(new)
            written += 1
    for name in NO_DIAL:
        if 'class="dial"' in (ROOT / name).read_text():
            problems.append(f"{name} is in NO_DIAL and has a dial. Take it out of NO_DIAL, on purpose.")
    if problems:
        print("REFUSING:\n  " + "\n  ".join(problems))
        return 1
    print(f"dials: every room has one in its nav line, beside the way back ({written} rewritten); the front page "
          "keeps its own open, the CB's apps have theirs in their bar, and there is none in the windows or the chat"
          + (f", or {', '.join(sorted(NO_DIAL))}" if NO_DIAL else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
