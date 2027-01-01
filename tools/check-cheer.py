#!/usr/bin/env python3
"""Hold Seasonal cheer, the chat page's button for a full screen of something for
the season, to what it promises.

Ryan's asks, 2027-01-01: fireworks for New Year's, then every holiday from
Halloween to Kwanzaa, Lunar New Year, and Valentine's Day to Disability Pride. CHEERS in cb.js says which seasons there are and when;
SHOWS in cheer.js draws each; cheer.css dresses them.

What this refuses, because each is a promise somebody may be relying on:

  · A SEASON IN ONE FILE AND NOT THE OTHER, or one that does not say in words what
    it shows, moving and still.
  · A SEASON ON THE WRONG DAY. cb.js's dates are run here, in Node, against days
    that are known: Hanukkah's nights and Kwanzaa's days among them, since the
    candles are drawn by them. Diwali's list is held to the new moon, and has to
    have the next Diwali in it.
  · NOTHING BETWEEN SEASONS: the button brings up Esmx then (Ryan, 2027-01-01),
    muchness.js's fanfare, which check-muchness.py holds, and only on its press.
  · NOBODY'S HOLIDAY PICKED FOR THEM: when more than one is on, the button opens
    a menu of them.
  · WHAT EACH PROFILE EFFECT ALREADY REFUSES (make-profile.py): Día de Muertos
    called Halloween, the school play at Thanksgiving, gore at Halloween.
  · IT PLAYING BY ITSELF. cheer.js is fetched and played only from the button's
    press, in cb.js, and nowhere else on the street.
  · A FLASH. Fireworks are the obvious strobe. Each comes up over BLOOM, at least
    a second, and goes over FADE, at least two; they open at least APART from each
    other, seven tenths of a second; and light() is the only thing that sets one's
    brightness. In every other show a flame, a face or a light comes up once, over
    LIGHTING, at least a second, and breathes by a tenth at most. Measured
    2027-01-01 over areas 64 pixels square: in the fireworks none moved by more
    than .05 in relative luminance (Independence Day's are the same fireworks), where WCAG's flash begins at .10; in the
    others, where things cross the picture, none went up and down more than one
    and a half times in any second (the dragon's head passing), and three is a hazard;
    spring's and summer's were counted the same way, over areas 50 pixels square
    at 800 by 520, and none passed one in any second.
  · GENTLE MOVING. calm() asks the dial and the low-stimulation modes, and the
    still picture is drawn once, with no frame loop and no fade.
  · A SOUND, ANYTHING KEPT OR SENT, or markup from a string.
  · NO WAY OUT: a press, any key, a hidden tab and the dial must each end it.
  · A COLOUR OF ITS OWN: only the holiday themes' declared --cb-* inks.

IF THIS REFUSES: fix the cause. Do not loosen it.
"""
import datetime
import json
import math
import re
import subprocess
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
block = (ROOT / "cb.js").read_text()
if "/* cheer:days:begin */" not in block or "/* cheer:days:end */" not in block:
    sys.exit("REFUSING Seasonal cheer: cb.js has lost its cheer:days markers.")
block = block[block.index("/* cheer:days:begin */"):block.index("/* cheer:days:end */")]
RUN = block + r"""
;const on = (y, m, d) => cheersOn(new Date(y, m - 1, d, 15)).map((c) => c.key + ':' + c.on(new Date(y, m - 1, d, 15))).join(' ');
const days = JSON.parse(process.argv[1]);
console.log(JSON.stringify({ seasons: CHEERS.map((c) => [c.key, c.name, c.moving, c.still]), diwali: CHEER_DIWALI, lunar: CHEER_LUNAR, holi: CHEER_HOLI, days: days.map((d) => on(...d)) }));
"""
KNOWN = {
    (2027, 1, 1): "kwanzaa:7 newyear:2", (2027, 1, 7): "newyear:8", (2027, 1, 8): "",
    (2027, 2, 4): "", (2027, 2, 5): "lunar:1", (2027, 2, 6): "lunar:2", (2027, 2, 20): "lunar:16", (2027, 2, 21): "", (2028, 1, 26): "lunar:2", (2030, 2, 3): "lunar:2 eid:1",
    (2027, 2, 9): "lunar:5", (2027, 2, 10): "lunar:6 valentine:1", (2027, 2, 14): "lunar:10 valentine:5", (2028, 2, 15): "",
    # Eid al-Fitr is 9 March 2027 by the Umm al-Qura calendar and Eid al-Adha 16 May, each a day out where the moon is looked for.
    (2027, 3, 7): "", (2027, 3, 8): "eid:1", (2027, 3, 12): "eid:5", (2027, 3, 13): "", (2027, 5, 15): "eid:1", (2027, 5, 20): "",
    (2027, 3, 14): "stpatrick:1", (2027, 3, 17): "stpatrick:4", (2027, 3, 18): "", (2027, 3, 21): "holi:1", (2027, 3, 22): "holi:2", (2029, 3, 1): "holi:2",
    # Easter and the Orthodox Easter, 28 March and 2 May 2027; the same day in 2028; 1 and 8 April 2029.
    (2027, 3, 25): "", (2027, 3, 26): "easter:1", (2027, 3, 28): "easter:3", (2027, 3, 29): "easter:4", (2027, 3, 30): "", (2027, 5, 2): "easter:3", (2028, 4, 16): "passover:7 easter:3", (2029, 4, 1): "passover:3 easter:3", (2029, 4, 8): "easter:3",
    # Passover begins at sundown on 21 April 2027 and 10 April 2028.
    (2027, 4, 20): "", (2027, 4, 21): "passover:1", (2027, 4, 29): "passover:9", (2027, 4, 30): "easter:1", (2028, 4, 10): "passover:1",
    (2027, 5, 31): "", (2027, 6, 1): "pride:1", (2027, 6, 19): "pride:19 juneteenth:3", (2027, 6, 30): "pride:30", (2027, 7, 1): "disability:1", (2027, 7, 4): "july:3 disability:4", (2027, 7, 31): "disability:31", (2027, 8, 1): "",
    (2027, 10, 8): "thanksgiving:1", (2027, 10, 11): "thanksgiving:4", (2027, 10, 12): "",
    (2027, 10, 23): "", (2027, 10, 29): "halloween:6 diwali:3", (2027, 10, 31): "halloween:8 diwali:5",
    (2027, 11, 1): "muertos:1", (2027, 11, 2): "muertos:2", (2027, 11, 3): "", (2027, 11, 25): "thanksgiving:4", (2027, 11, 26): "",
    (2028, 10, 17): "diwali:3", (2029, 11, 22): "thanksgiving:4",
    # Hanukkah begins at sundown on 4 December 2026, 24 December 2027 and 12 December 2028.
    (2026, 12, 3): "", (2026, 12, 4): "hanukkah:1", (2026, 12, 11): "hanukkah:8", (2026, 12, 12): "hanukkah:8", (2026, 12, 13): "",
    (2027, 12, 23): "christmas:6", (2027, 12, 24): "hanukkah:1 christmas:7", (2027, 12, 26): "hanukkah:3 christmas:9 kwanzaa:1",
    (2027, 12, 31): "hanukkah:8 kwanzaa:6 newyear:1", (2028, 1, 1): "hanukkah:8 kwanzaa:7 newyear:2", (2028, 1, 2): "newyear:3", (2028, 12, 12): "hanukkah:1",
}
ran = subprocess.run(["node", "-e", RUN, json.dumps([list(d) for d in KNOWN])], capture_output=True, text=True)
if ran.returncode:
    sys.exit("REFUSING Seasonal cheer: cb.js's seasons do not run.\n" + ran.stderr[-600:])
told = json.loads(ran.stdout)
for day, got in zip(KNOWN, told["days"]):
    if got != KNOWN[day]:
        problems.append(f"cb.js: on {day[0]}-{day[1]:02}-{day[2]:02} the button offers {got or 'nothing'}, and it should be {KNOWN[day] or 'nothing'}.")
entries = told["seasons"]
shows = re.search(r"var SHOWS = \{([^}]*)\};", js)
drawn = re.findall(r"(\w+):", shows.group(1)) if shows else []
if not entries or sorted(e[0] for e in entries) != sorted(drawn):
    problems.append(f"cb.js offers {[e[0] for e in entries]} and cheer.js draws {drawn}: every season is in both.")
for key, name, moving, still in entries:
    if "still picture" not in still:
        problems.append(f"cb.js: {name}'s words at Gentle must say it is a still picture.")
    if "Any key" not in moving or "Any key" not in still:
        problems.append(f"cb.js: {name}'s words must say that any key goes back.")
    if f".cheer--{key} {{" not in css:
        problems.append(f"cheer.css does not dress {name}'s sign.")


def new_moons(year):
    """The year's new moons, in UTC (Meeus, the largest terms: minutes out at most)."""
    out = []
    for k in range(round((year - 2000) * 12.3685) - 1, round((year - 2000) * 12.3685) + 13):
        r = math.pi / 180
        m, mp, f = (2.5534 + 29.1053567 * k) * r, (201.5643 + 385.81693528 * k) * r, (160.7108 + 390.67050284 * k) * r
        jde = (2451550.09766 + 29.530588861 * k - .4072 * math.sin(mp) + .17241 * math.sin(m) + .01608 * math.sin(2 * mp)
               + .01039 * math.sin(2 * f) + .00739 * math.sin(mp - m) - .00514 * math.sin(mp + m))
        out.append(datetime.datetime(1970, 1, 1) + datetime.timedelta(days=jde - 2440587.5))
    return out


for y, (mo, da) in told["diwali"].items():
    # Sunset in the middle of India, near enough, with the new moon in the day after it.
    dusk = datetime.datetime(int(y), mo, da, 12, 15)
    if not any(datetime.timedelta(0) <= n - dusk < datetime.timedelta(days=1) for n in new_moons(int(y))) or not (10, 15) <= (mo, da) <= (11, 16):
        problems.append(f"cb.js: Diwali on {y}-{mo:02}-{da:02} is not the evening of a new moon.")
for y, (mo, da) in told["lunar"].items():
    # The day in China that has the new moon in it, from 21 January to 20 February; ten minutes' grace either end.
    day = datetime.datetime(int(y), mo, da) - datetime.timedelta(hours=8)
    grace = datetime.timedelta(minutes=10)
    if not any(-grace <= n - day < datetime.timedelta(days=1) + grace for n in new_moons(int(y))) or not (1, 21) <= (mo, da) <= (2, 20):
        problems.append(f"cb.js: Lunar New Year on {y}-{mo:02}-{da:02} is not the day of a new moon in China.")


def full_moons(year):
    """The year's full moons, in UTC (Meeus, as above)."""
    out = []
    for i in range(round((year - 2000) * 12.3685) - 1, round((year - 2000) * 12.3685) + 13):
        k, r = i + .5, math.pi / 180
        m, mp, f = (2.5534 + 29.1053567 * k) * r, (201.5643 + 385.81693528 * k) * r, (160.7108 + 390.67050284 * k) * r
        jde = (2451550.09766 + 29.530588861 * k - .40614 * math.sin(mp) + .17302 * math.sin(m) + .01614 * math.sin(2 * mp)
               + .01043 * math.sin(2 * f) + .00734 * math.sin(mp - m) - .00515 * math.sin(mp + m))
        out.append(datetime.datetime(1970, 1, 1) + datetime.timedelta(days=jde - 2440587.5))
    return out


for y, (mo, da) in told["holi"].items():
    # The colours are the morning after the evening that had the full moon's day in it, in the middle of India.
    dusk = datetime.datetime(int(y), mo, da, 12, 45)
    if not any(datetime.timedelta(0) <= dusk - n < datetime.timedelta(days=1) for n in full_moons(int(y))) or not (2, 27) <= (mo, da) <= (3, 29):
        problems.append(f"cb.js: Holi on {y}-{mo:02}-{da:02} is not the morning after a full moon's evening.")
today = datetime.date.today()
if str(today.year + (1 if today.month > 3 else 0)) not in told["holi"]:
    problems.append("cb.js: CHEER_HOLI has run out. Add the years to come.")
if str(today.year + (1 if (today.month, today.day) > (2, 20) else 0)) not in told["lunar"]:
    problems.append("cb.js: CHEER_LUNAR has run out. Add the years to come.")
if str(today.year + (1 if today.month == 12 else 0)) not in told["diwali"]:
    problems.append("cb.js: CHEER_DIWALI has run out. Add the years to come.")

# What is not anybody's holiday: make-profile.py's refusals, for these drawings.
words = {e[0]: " ".join(e[1:]) for e in entries}


def show_of(name):
    m = re.search(r"var " + name + r" = \{.*?\n  \};", js, re.S)
    return (m.group(0) if m else "") + " " + words.get(name, "")


for name, pat, why in (
        ("muertos", r"halloween|spooky|scary", "D\u00eda de Muertos is a remembering and a welcome home, and not Halloween"),
        ("thanksgiving", r"pilgrim|\bindian|headdress|teepee|tipi|war ?paint", "Thanksgiving draws the harvest and nobody"),
        # Secular theming for the religious holidays (Ryan, 2027-01-01): the table and the outdoors, and nothing of worship.
        *((n, r"\bcross\b|church|mosque|minaret|crescent|\bmoon|\bsaint|temple|\bgod\b|\bpray|bless|mubarak|bonfire|holika|seder|crucif|risen", "the religious holidays are drawn without anything of worship")
          for n in ("stpatrick", "eid", "passover", "holi", "easter")),
        ("stpatrick", r"leprechaun|\bbeer|\bpint|drunk|pot of gold", "St. Patrick\u2019s Day is clover and a rainbow, and no joke about Irish people"),
        ("juneteenth", r"watermelon|chains?\b|shackle|slave", "Juneteenth is the star, the dawn and the flowers"),
        ("disability", r"inspir|brave|overcom|despite|suffer", "nobody is praised for being disabled"),
        ("halloween", r"blood|\bgore|corpse|zombie|skull|skeleton|scream|asylum", "Halloween on the CB is friendly")):
    m = re.search(pat, show_of(name), re.I)
    if m:
        problems.append(f"{name} says {m.group(0)!r}. {why}.")
if "if (i >= 8 - n)" not in js or "lit(t, 2.5 + m * .6)" not in js or "lit(t, 1.2), t, 9" not in js:
    problems.append("cheer.js: the hanukkiah holds the candles of the night, set in from the right, the shamash lit first and then from the left.")
if "var DAY = [1, 3, 5, 0, 6, 4, 2];" not in js or "if (d < n) flame(" not in js:
    problems.append("cheer.js: the kinara's candles are lit as the days go: the black, then red from the far left and green from the far right, inward.")

# Only on a press.
if len(re.findall(r"loveCheer\.play\(", cb)) != 1 or "if (on.length === 1) me.cheer(on[0]);" not in cb or "me.chanMenuShut(true); me.cheer(c);" not in cb or len(re.findall(r"\.cheer\(", cb)) != 2:
    problems.append("cb.js: the cheer plays from its button's press, or from the menu the button opens when more than one season is on, and from nowhere else.")
if "if (chat) name.appendChild(this.cheerMake());" not in cb or "wrap.hidden = callFramed();" not in cb:
    problems.append("cb.js: the button is on the chat page's bar, and not in the chat beside a popped-out call.")
for f in sorted(ROOT.glob("*.js")) + sorted(ROOT.glob("*.html")):
    if f.name not in ("cb.js", "cheer.js") and re.search(r"loveCheer|cheer\.js", f.read_text()) and f.name not in ("changelog.html",):
        problems.append(f"{f.name} names the cheer: it is fetched by cb.js when its button is pressed, and by nothing else.")

if cb.count("if (!on.length) me.muchness();") != 1 or len(re.findall(r"\.muchness\(", cb)) != 1 or len(re.findall(r"loveMuchness\.play\(", cb)) != 1:
    problems.append("cb.js: when no season is on, a press of the button, and nothing else here, brings up Esmx.")

# Nothing flashes.
num = {k: float(v) for k, v in re.findall(r"var (BLOOM|FADE|HOLD|APART|LIGHTING) = ([\d.]+);", js)}
for k, least in (("BLOOM", 1), ("FADE", 2), ("APART", .7), ("LIGHTING", 1)):
    if num.get(k, 0) < least:
        problems.append(f"cheer.js: {k} is {num.get(k)}, and must be at least {least} seconds, or something flashes.")
sky = re.search(r"var SKY = \[(.*?)\n  \];", js, re.S)
times = [float(t) for t in re.findall(r"\[([\d.]+), \.", sky.group(1))] if sky else []
if not times or any(b - a < num.get("APART", .7) - 1e-6 for a, b in zip(times, times[1:])):
    problems.append("cheer.js: two fireworks open closer together than APART, or SKY cannot be read.")
if "return 1 - ease((t - BLOOM - HOLD) / FADE);" not in js or "if (t < BLOOM) return ease(t / BLOOM);" not in js or "var on = light(t);" not in js:
    problems.append("cheer.js: a firework's brightness must come from light(), up over BLOOM and down over FADE.")
if re.search(r"Math\.random|globalCompositeOperation|'lighter'|strobe", js):
    problems.append("cheer.js: nothing flickers at random and no lights add up to a brighter one.")

if "return ease((t - when) / LIGHTING);" not in js or "breathe = .95 + .05 *" not in js or js.count(".95 + .05 * Math.sin(") != 3:
    problems.append("cheer.js: a flame or a light comes up by lit() and breathes by a tenth at most (.95 + .05 of a slow sine).")

# Gentle is a picture.
if "d.hasAttribute('data-low') || d.getAttribute('data-intensity') === 'gentle'" not in js or "var still = calm();" not in js:
    problems.append("cheer.js: calm() must ask the low-stimulation modes and Gentle.")
if "if (still) draw(STOOD);\n    else frame = requestAnimationFrame(tick);" not in js or not re.search(r"\.cheer--still[^{]*\{ transition: none; \}", css):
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
inks = set(re.findall(r"var\((--cb-[a-z0-9-]+)\)", css)) | {"--cb-" + n for n in re.findall(r"'((?:pumpkin|ghosts|muertos|diwali|thanks|hanukkah|christmas|kwanzaa|lunar|valentine|clover|eid|passover|holi|easter|pride|june|july|disability)-[a-z0-9-]+)'", js)}
lst = re.search(r"var INKS = \[([^\]]*)\]", js)
pre = re.search(r"read\('(--cb-[a-z]+-)' \+ n\)", js)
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
