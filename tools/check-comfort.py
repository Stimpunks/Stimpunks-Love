#!/usr/bin/env python3
"""Hold Comfort's settings on the radio to reaching the whole of the CB.

Text size (2026-12-29, a request from our community) is one custom property,
--ease-text, that every font size on the CB is multiplied by. A size written
without it looks right to whoever wrote it, at 100%, and stays small for the
person who asked for larger. Refused here:

  · A FONT SIZE WITHOUT --ease-text in cb.css or in the stylesheet of any page
    drawn in the CB's clothes, but for what is named in FULL: a small call's bar,
    which is the size of a postage stamp, and drawings. The bars and the phone's
    tabs were there until 2027-01-01 and grow now.
  · AN ICON (ICONS) ON A BAR, THE RAIL OR A MESSAGE WITH A FIXED SIZE.
  · A WEIGHT, A FACE OR A LINE HEIGHT THAT BOLDER TEXT AND MORE SPACE CANNOT REACH
    (2027-01-01) in the same sheets: 700 is var(--ease-bold, 700), 400 or none is
    var(--ease-weight, 400), Atkinson Hyperlegible is var(--ease-face, …), and a line
    height of 1.3 or more is multiplied by --ease-lines. A theme's display face is
    left as drawn, and the bars, which are full, are put back to their own in cb.css.
  · A BOX SOMEBODY TYPES IN THAT CAN GO UNDER 16px, which makes an iPhone zoom.
  · comfortNow() IN cb.js AND love.js SAYING DIFFERENT THINGS.
  · A STEP THE RADIO OFFERS THAT comfortNow() WOULD NOT TAKE, or no way up to 200%.
  · LESS COLOUR LAID OVER A CALL, whose box holds people's faces, or MISSING A PAGE of
    the CB's (the Desk was, until 2027-01-01) or the bodymind break.
  · SETTINGS (setsMake) WITHOUT ONE OF ITS PAGES, or with what is reached for in
    the moment moved into it: the bodymind break, the Glitter dial and Text size
    stay on the radio, for somebody who cannot go looking for a window.
  · A SETTING THAT ANOTHER TAB WOULD WRITE BACK (EASE), and the privacy page or
    the guide not naming them.

  · A BOX FOR A DAY OR A TIME LEFT TO THE BROWSER'S PICKER (2027-01-02), which Safari and
    Firefox draw at a fixed size: every one in a script goes through datebox.js, which
    must go on writing the month in letters, never dropping words that are no day, and
    keeping and sending nothing.

Which themes keep their colour is check-contrast.py's, which does the arithmetic.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ["cb", "forum", "tasks", "office", "desk", "home", "directory", "profile-page", "social", "join", "notice", "bodymind-break", "help"]
FULL = re.compile(r"\.cb-call--(small|stamp)|\.pf-fx|\.cb-swatch")
# The pictures on the bars, the tabs, the rail and a message, which grow with the words beside them.
ICONS = re.compile(r"\.cb-(home__art|icon-btn__art|sets-btn__art|ico__art|head-call__art|chan-call svg|online-face|rail__btn > svg)$")
# The bars have no room for Bolder text, and their own words are bold already.
BARS = re.compile(r"\.cb-app-tab|\.cb-bar |\.cb-call-bar")
TYPED = re.compile(r"\.cb-say|\.fm-text|\.hm-pick|\.jn-in|\.of-text|\.tk-text")


def main():
    bad = []
    for name in SHEETS:
        css = re.sub(r"/\*.*?\*/", "", (ROOT / f"{name}.css").read_text(), flags=re.S)
        for sel, body in re.findall(r"([^{};]*)\{([^{}]*)\}", css):
            sel = " ".join(sel.split())
            for v in re.findall(r"(?<![\w-])font(?:-size)?\s*:\s*([^;}]*)", body):
                size = v.split("/")[0]
                if not re.search(r"[\d.](px|rem)\b", size):
                    continue
                if FULL.search(sel):
                    continue
                if "var(--ease-text, 1)" not in size:
                    bad.append(f"{name}.css: {sel[:70]} has a font size that Text size does not change: {v.strip()[:60]}")
                elif TYPED.search(sel) and "16px" in size and "max(16px," not in size:
                    bad.append(f"{name}.css: {sel[:70]} can go under 16px, and an iPhone zooms into a box that does.")

            if FULL.search(sel):
                continue
            if any(ICONS.search(x.strip()) for x in sel.split(",")) and re.search(r"(?<![\w-])(width|height):\s*\d+px", body):
                bad.append(f"cb.css: {sel[:70]} is an icon that Text size does not change." if name == "cb" else f"{name}.css: {sel[:70]} is an icon that Text size does not change.")
            if BARS.search(sel):
                continue
            for prop, v in re.findall(r"(?<![\w-])(font|font-weight|font-family|line-height)\s*:\s*([^;}]*)", body):
                v = v.strip()
                if "--cb-display" in body and prop != "line-height":
                    continue
                legible = "'Atkinson Hyperlegible'" in v
                tall = re.search(r"\)/([\d.]+)(?=\s)", v) if prop == "font" else re.fullmatch(r"([\d.]+)", v) if prop == "line-height" else None
                if (prop == "font-weight" and v in ("400", "700", "normal", "bold")) or \
                   (prop == "font" and legible and not re.match(r"var\(--ease-(bold|weight), ", v)):
                    bad.append(f"{name}.css: {sel[:70]} has a weight that Bolder text does not change: {v[:60]}")
                if legible and "var(--ease-face, 'Atkinson Hyperlegible')" not in v:
                    bad.append(f"{name}.css: {sel[:70]} names Atkinson Hyperlegible without --ease-face.")
                if tall and float(tall.group(1)) >= 1.3:
                    bad.append(f"{name}.css: {sel[:70]} has a line height that More space does not change: {v[:60]}")

    cb, love = (ROOT / "cb.js").read_text(), (ROOT / "love.js").read_text()
    parts = [re.search(r"/\* comfort:begin.*?comfort:end \*/", s, re.S) for s in (cb, love)]
    if not all(parts) or parts[0].group(0) != parts[1].group(0):
        bad.append("comfortNow() is not the same in cb.js and love.js.")
    else:
        lo, hi = map(int, re.search(r"v\.text >= (\d+) && v\.text <= (\d+)", parts[0].group(0)).groups())
        steps = [int(x) for x in re.search(r"SIZES_TEXT = \[([^\]]*)\]", cb).group(1).split(",")]
        if min(steps) < lo or max(steps) > hi or max(steps) < 200 or 100 not in steps:
            bad.append(f"the text sizes {steps} are not within {lo} to {hi}, or do not reach 200%, or have no 100%.")
        sheets = "".join((ROOT / f"{n}.css").read_text() for n in SHEETS)
        for p in sorted(set(re.findall(r"var\((--ease-[\w]+)", sheets)) - {"--ease-text", "--ease-colour"}):
            if f"'{p}'" not in parts[0].group(0):
                bad.append(f"the stylesheets use {p} and comfortNow() never sets it.")
        dims = set(re.findall(r"'(\w+)'", re.search(r"v && \[([^\]]*)\]\.indexOf\(v\.dim\)", parts[0].group(0)).group(1)))
        shown = set(re.findall(r"\['(\w+)',", re.search(r"DIMS = \[(.*?)\];", cb).group(1))) - {"dim"}
        drawn = set(re.findall(r'html\[data-cb-dim="(\w+)"\]', (ROOT / "love.css").read_text()))
        if not dims == shown == drawn:
            bad.append(f"High contrast light's steps: the radio offers {sorted(shown)}, comfortNow() knows {sorted(dims)} and love.css has {sorted(drawn)}.")
        kinds = set(re.findall(r"(\w+): 'saturate", parts[0].group(0)))
        offered = set(re.findall(r"\['(\w+)',", re.search(r"COLOURS = \[(.*?)\];", cb).group(1))) - {"full"}
        if kinds != offered:
            bad.append(f"Colour offers {sorted(offered)} and comfortNow() knows {sorted(kinds)}.")
    ease = re.search(r"var EASE = \[([^\]]*)\]", cb)
    if not ease or {"text", "bold", "space", "dim", "colour", "rate", "plain"} - set(re.findall(r"'(\w+)'", ease.group(1))):
        bad.append("EASE in cb.js does not name every comfort setting, so another tab writes an old one back.")

    sets = cb[cb.find("Radio.prototype.setsMake = "):cb.find("Radio.prototype.setsShow = ")]
    for page in ("profile", "account", "comfort", "sound", "themes", "notify"):
        if f"['{page}'," not in sets:
            bad.append(f"Settings has no page called {page}.")
    for stays, how in (("I need a bodymind break", "comfortRow.appendChild(brk)"), ("the Glitter dial", "comfortRow.appendChild(dialBtn)"),
                       ("Text size", "this.textRow(box, 'cb-text-size', true)"), ("Sign off", "youTools.appendChild(off)")):
        if how not in cb:
            bad.append(f"{stays} is no longer on the radio itself ({how}).")

    css = re.sub(r"/\*.*?\*/", "", (ROOT / "cb.css").read_text(), flags=re.S)
    rule = re.search(r"([^{}]*)\{ filter: var\(--ease-colour, none\); \}", css)
    if not rule:
        bad.append("cb.css lays less colour over nothing.")
    elif missed := [x for x in (".cb-radio", ".fm", ".tk", ".of", ".dk", ".hm", ".dr", ".pp", ".sp", ".jn") if x not in [y.strip() for y in rule.group(1).split(",")]]:
        bad.append(f"less colour does not reach {', '.join(missed)}, a page of the CB's.")
    if "filter: var(--ease-colour, none)" not in (ROOT / "bodymind-break.css").read_text():
        bad.append("less colour does not reach the bodymind break.")
    if rule and ".cb-call" in rule.group(1):
        bad.append("cb.css lays less colour over a call, which is people's faces.")

    # AN EXPLANATION, FOLDED (2026-12-31): what somebody is agreeing to, who sees it and what is kept stay in the
    # short line of aboutFold, never behind its button.
    for hint, words in (("'cb-dm-about'", ("Nobody else can read them, moderators included, unless", "not end-to-end encrypted")),
                        ("'cb-auto-hint'", ("Off unless you switch it on", "keeps the minute it last heard from you")),
                        ("'cb-chat-hint'", ("a sign, not a lock",)),
                        ("'cb-emoji-hint-' + where", ("It is public",)),
                        ("'pf-reach-hint'", ("Anybody with the link shows your card",)),
                        ("'pf-listed-hint'", ("shows anybody signed on to the CB your username",)),
                        ("'cb-props-hint'", ("until you confirm it", "it is deleted"))):
        m = re.search(r"aboutFold\(" + re.escape(hint) + r", '((?:[^'\\]|\\.)*)'", cb)
        for w in words:
            if not m or w not in m.group(1):
                bad.append(f"cb.js: “{w}” must be in the line of {hint} that stays in sight, never folded away.")

    for page, words in (("privacy.html", "how large you made its text"), ("privacy.html", "whether its text is bolder"), ("cb-guide.html", 'id="text-size"'), ("cb-guide.html", "<strong>More space</strong>")):
        if words not in (ROOT / page).read_text():
            bad.append(f"{page} no longer says: {words}")

    for js in sorted(ROOT.glob("*.js")):
        src = re.sub(r"/\*.*?\*/", "", js.read_text(), flags=re.S)
        made = len(re.findall(r"""type\s*=\s*['"](?:date|time)['"]""", src))
        # cb.js makes its three search days with one function, so what is counted there is that there is a dressing for each.
        dressed = len(re.findall(r"window\.love(?:Date|Time)\((?!input)|(?<!function )dayBox\(", src))
        if made and dressed < made:
            bad.append(f"{js.name}: {made} boxes for a day or a time and {dressed} through loveDate or loveTime. The browser's own calendar is a fixed, tiny size.")
    for page, app in (("tasks.html", "tasks.js"), ("office.html", "office.js"), ("forum.html", "forum.js")):
        html = (ROOT / page).read_text()
        if not -1 < html.find('src="datebox.js"') < html.find(f'src="{app}"'):
            bad.append(f"{page}: it must load datebox.js before {app}.")
    day = re.sub(r"^\s*//.*$", "", re.sub(r"/\*.*?\*/", "", (ROOT / "datebox.js").read_text(), flags=re.S), flags=re.M)
    for want, why in (("month: 'short'", "the month is not in letters, so 01/02 is anybody's guess"), ("stopImmediatePropagation", "a form can send words that are no day as no day"),
                      ("e.target.type === 'radio'", "Enter on the clock sends the form it stands in"), ("understood()", "a box can misread what it wrote itself, in a language read() does not know"), ("showModal", "the calendar is not a dialog"), ("role', 'grid'", "the days are not a grid a keyboard can walk")):
        if want not in day:
            bad.append(f"datebox.js: {why}.")
    if re.search(r"localStorage|sessionStorage|fetch\(|innerHTML|setInterval|XMLHttp", day):
        bad.append("datebox.js: it keeps something, asks a server, writes markup from a string or runs a timer.")

    if bad:
        print("REFUSED\n  · " + "\n  · ".join(bad))
        return 1
    print("Text size, Bolder text and More space reach every word on the CB and its pages, and Comfort's settings agree everywhere.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
