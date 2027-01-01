#!/usr/bin/env python3
"""Hold Seasonal cheer, the chat page's button for a full screen of something for
the season, to what it promises.

Ryan's ask, 2027-01-01, with fireworks for New Year's first. CHEERS in cb.js says
which seasons there are and when; SHOWS in cheer.js draws each; cheer.css dresses
them.

What this refuses, because each is a promise somebody may be relying on:

  · A SEASON IN ONE FILE AND NOT THE OTHER, a date that is not one, or a season
    that does not say in words what it shows, moving and still.
  · IT PLAYING BY ITSELF. cheer.js is fetched and played only from the button's
    press, in cb.js, and nowhere else on the street.
  · A FLASH. Fireworks are the obvious strobe. Each comes up over BLOOM, at least
    a second, and goes over FADE, at least two; they open at least APART from each
    other, seven tenths of a second; and light() is the only thing that sets one's
    brightness. Measured 2027-01-01 over areas 60 pixels square, on a phone and a
    wide window: no area's relative luminance moved by more than .05 in the whole
    of it, and WCAG's flash begins at .10.
  · GENTLE MOVING. calm() asks the dial and the low-stimulation modes, and the
    still picture is drawn once, with no frame loop and no fade.
  · A SOUND, ANYTHING KEPT OR SENT, or markup from a string.
  · NO WAY OUT: a press, any key, a hidden tab and the dial must each end it.
  · A COLOUR OF ITS OWN: only the holiday themes' declared --cb-* inks.

IF THIS REFUSES: fix the cause. Do not loosen it.
"""
import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
problems = []


def strip(src):
    return re.sub(r"(?m)^\s*//.*$", "", re.sub(r"/\*.*?\*/", "", src, flags=re.S))


js = strip((ROOT / "cheer.js").read_text())
css = strip((ROOT / "cheer.css").read_text())
cb = strip((ROOT / "cb.js").read_text())
declared = set(re.findall(r"(--cb-[a-z0-9-]+)\s*:", (ROOT / "love.css").read_text()))

# The seasons, in both files.
m = re.search(r"var CHEERS = \[(.*?)\n  \];", cb, re.S)
entries = re.findall(r"\['([a-z]+)', '([^']+)', '(\d\d-\d\d)', '(\d\d-\d\d)',\s*'([^']+)',\s*'([^']+)'\]", m.group(1)) if m else []
if not entries or len(entries) != len(re.findall(r"\['[a-z]+', '", m.group(1))):
    problems.append("cb.js: CHEERS is gone or has an entry this cannot read: each is key, name, first day, last day, the words moving, the words still.")
shows = re.search(r"var SHOWS = \{([^}]*)\};", js)
drawn = re.findall(r"(\w+):", shows.group(1)) if shows else []
if sorted(e[0] for e in entries) != sorted(drawn):
    problems.append(f"cb.js offers {[e[0] for e in entries]} and cheer.js draws {drawn}: every season is in both.")
for key, name, first, last, moving, still in entries:
    for d in (first, last):
        try:
            datetime.date(2028, int(d[:2]), int(d[3:]))
        except ValueError:
            problems.append(f"cb.js: {name} has {d}, which is not a day.")
    if "still picture" not in still:
        problems.append(f"cb.js: {name}'s words at Gentle must say it is a still picture.")
    if "Any key" not in moving or "Any key" not in still:
        problems.append(f"cb.js: {name}'s words must say that any key goes back.")

# Only on a press.
if len(re.findall(r"loveCheer\.play\(", cb)) != 1 or "btn.addEventListener('click', function () { me.cheer(c); });" not in cb or len(re.findall(r"\.cheer\(", cb)) != 1:
    problems.append("cb.js: the cheer plays from its button's press and from nowhere else.")
if "if (chat) name.appendChild(this.cheerMake());" not in cb or "wrap.hidden = !c || callFramed();" not in cb:
    problems.append("cb.js: the button is on the chat page's bar, and hidden when no season is on.")
for f in sorted(ROOT.glob("*.js")) + sorted(ROOT.glob("*.html")):
    if f.name not in ("cb.js", "cheer.js") and re.search(r"loveCheer|cheer\.js", f.read_text()) and f.name not in ("changelog.html",):
        problems.append(f"{f.name} names the cheer: it is fetched by cb.js when its button is pressed, and by nothing else.")

# Nothing flashes.
num = {k: float(v) for k, v in re.findall(r"var (BLOOM|FADE|HOLD|APART) = ([\d.]+);", js)}
for k, least in (("BLOOM", 1), ("FADE", 2), ("APART", .7)):
    if num.get(k, 0) < least:
        problems.append(f"cheer.js: {k} is {num.get(k)}, and must be at least {least} seconds, or a firework is a flash.")
sky = re.search(r"var SKY = \[(.*?)\n  \];", js, re.S)
times = [float(t) for t in re.findall(r"\[([\d.]+), \.", sky.group(1))] if sky else []
if not times or any(b - a < num.get("APART", .7) - 1e-6 for a, b in zip(times, times[1:])):
    problems.append("cheer.js: two fireworks open closer together than APART, or SKY cannot be read.")
if "return 1 - ease((t - BLOOM - HOLD) / FADE);" not in js or "if (t < BLOOM) return ease(t / BLOOM);" not in js or "var on = light(t);" not in js:
    problems.append("cheer.js: a firework's brightness must come from light(), up over BLOOM and down over FADE.")
if re.search(r"Math\.random|globalCompositeOperation|'lighter'|strobe", js):
    problems.append("cheer.js: nothing flickers at random and no lights add up to a brighter one.")

# Gentle is a picture.
if "d.hasAttribute('data-low') || d.getAttribute('data-intensity') === 'gentle'" not in js or "var still = calm();" not in js:
    problems.append("cheer.js: calm() must ask the low-stimulation modes and Gentle.")
if "if (still) draw(0);\n    else frame = requestAnimationFrame(tick);" not in js or not re.search(r"\.cheer--still[^{]*\{ transition: none; \}", css):
    problems.append("The still picture must be drawn once and come and go with no fade.")
if re.search(r"animation|@keyframes|rotate|skew", css):
    problems.append("cheer.css moves something: the only motion is the canvas's, which the dial stills.")

for pat, why in [
    (r"localStorage|sessionStorage|indexedDB|document\.cookie", "keeps something"),
    (r"\bfetch\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource|BroadcastChannel", "sends something"),
    (r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", "writes markup from a string"),
    (r"AudioContext|new Audio\b|speechSynthesis|vibrate\(", "makes a sound or a buzz"),
]:
    if re.search(pat, js):
        problems.append(f"cheer.js {why}.")
if "host.setAttribute('aria-hidden', 'true');" not in js:
    problems.append("cheer.js: it is aria-hidden; the button's status line carries the words.")
for need in ("stage.addEventListener('click', leave)", "addEventListener('keydown', onKey, true)", "addEventListener('visibilitychange', onHidden)",
             "addEventListener('love-intensity', leave)", "addEventListener('love-low', leave)", "setTimeout(leave, LIFE)"):
    if need not in js:
        problems.append(f"cheer.js has lost a way out: {need}.")

if re.search(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|hsl)a?\(", js + css):
    problems.append("The cheer names a colour of its own; only declared --cb-* inks.")
inks = set(re.findall(r"var\((--cb-[a-z0-9-]+)\)", css))
lst = re.search(r"var INKS = \[([^\]]*)\]", js)
pre = re.search(r"getPropertyValue\('(--cb-[a-z]+-)' \+ n\)", js)
if not lst or not pre:
    problems.append("cheer.js: INKS, read off the page by name, cannot be found.")
else:
    inks |= {pre.group(1) + n for n in re.findall(r"'([a-z0-9-]+)'", lst.group(1))}
for n in sorted(inks - declared):
    problems.append(f"The cheer draws in {n}, which love.css does not declare.")

if problems:
    print("REFUSING Seasonal cheer:")
    for p in problems:
        print("  · " + p)
    sys.exit(1)
print("Seasonal cheer: plays only on its press, nothing flashes, still at Gentle, nothing kept or sent, and every season is in both files.")
