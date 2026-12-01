#!/usr/bin/env python3
"""The Road to Rivendell: draws the map, writes the letters, the trailers and the records, and holds the room's promises.

Helen Edgar's ask, 2026-12-01: "a Lord of the Rings Portal with a map and
rivendell and an elvish translator to my yurt area ... so people can write
messages in Tengwar", then "lord of the rings trailers and youtube music links
for the sound track too" and a link to Tolkien Gateway. The room is
the-road-to-rivendell.html, behind her yurt through a stone arch; its data is
data/road-to-rivendell.json, its scripts are tengwar.js (the writing) and
rivendell.js (the desk), and love.css §153 dresses it.

MIDDLE-EARTH IS J. R. R. TOLKIEN'S, AND EVERY DRAWING HERE IS OURS. The map is
drawn by this tool from a fixed seed, in the room's own inks, from where the
books put things: it is not a copy of the books' maps, of the films' or of
anybody's painting. No line of the books is printed, because nothing here can
check one against its page; this tool refuses a <blockquote> on the page. What
each place is, is said in our own words in the data file.

THE DESK WRITES, IT DOES NOT TRANSLATE. tengwar.js writes English words in
Tengwar letters, one common way; the page must say so, must say it is not the
only way, and must say to ask somebody before anything is inked on skin. This
tool writes the letters into tengwar.js from the data, runs it under Node on the
data's own `checks`, and refuses the room if a word comes out differently. THE
FRIENDLY EDIT IS "TRANSLATE TO ELVISH": a box that turned English into Sindarin
or Quenya would be publishing guesses in somebody's language, in the format most
likely to be tattooed.

THE FONT IS ALCARIN TENGWAR, Toshi Omagari's, under the SIL Open Font License,
held to its sha256 like the vendored three.js: updating it is a decision. It is
kept in tengwar/ with its licence, declared by tengwar.css for the Tengwar
letters only, and deliberately not in fonts/ or the Foundry's record, because it
is a script and not a face for setting English.

THE DESK KEEPS AND SENDS NOTHING. rivendell.js and tengwar.js may not store,
fetch, time or write markup from a string. The one way out of the page is
window.loveRadioSay, which puts the words in the CB's message box and sends
nothing.

THE FILMS AND THE MUSIC ARE THEIR MAKERS'. Every trailer and every track is a
press-to-play button that says how long it runs first, from the studio's and
the composer's own channels, with ids read off YouTube and kept in the data;
tools/check-jukebox.py asks after them. An album's length is its tracks added
up, and this tool refuses one whose sum disagrees. Nothing of the films is
drawn or shown here before a press: this tool refuses an <img> on the page.
"""
import html
import json
import hashlib
import math
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "the-road-to-rivendell.html"
DATA = ROOT / "data" / "road-to-rivendell.json"
WRITER = ROOT / "tengwar.js"
DESK = ROOT / "rivendell.js"
SHEET = ROOT / "tengwar.css"
VID = re.compile(r"^[A-Za-z0-9_-]{11}$")
ALBUM = re.compile(r"^OLAK5uy_[A-Za-z0-9_-]{33}$")

problems = []


def refuse(msg):
    problems.append(msg)


def esc(s):
    return html.escape(str(s), quote=True)


def swap(src, marker, block):
    a, b = f"<!-- {marker}:begin -->", f"<!-- {marker}:end -->"
    if a not in src or b not in src:
        refuse(f"the page has lost its {marker} markers")
        return src
    i, j = src.index(a) + len(a), src.index(b)
    return src[:i] + "\n" + block.rstrip("\n") + "\n" + src[j:]


def seconds(runtime):
    parts = [int(x) for x in runtime.split(":")]
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))


def spoken(runtime):
    """1:10:43 as words for a label: 1 hr 10 min."""
    s = seconds(runtime)
    h, m = s // 3600, round((s % 3600) / 60)
    return (f"{h} hr {m} min" if h else f"{m} min")


# ── the chart ────────────────────────────────────────────────────────────────

W, H = 1000, 760

COAST = [(250, -10), (236, 40), (262, 70), (300, 62), (318, 86), (284, 108), (238, 104), (196, 122), (170, 160),
         (150, 205), (128, 232), (150, 244), (186, 240), (150, 262), (120, 276), (112, 318), (128, 352), (160, 372),
         (196, 392), (222, 410), (238, 438), (254, 462), (262, 492), (270, 520), (250, 548), (218, 580), (204, 604),
         (232, 618), (276, 610), (318, 622), (360, 640), (404, 652), (446, 646), (474, 662), (506, 668), (548, 684),
         (584, 700), (596, 726), (570, 752), (540, 775)]
RANGES = [
    [(160, 120), (150, 160), (146, 205)],
    [(140, 285), (146, 325), (160, 362)],
    [(532, 112), (526, 150), (540, 195), (552, 232), (544, 278), (534, 322), (530, 368), (520, 412), (506, 450)],
    [(566, 108), (620, 100), (680, 108), (735, 102), (770, 112)],
    [(826, 148), (862, 142), (896, 152)],
    [(396, 590), (440, 572), (486, 560), (530, 556), (576, 562), (622, 566), (650, 562)],
    [(752, 482), (800, 474), (850, 478), (900, 484), (940, 478)],
    [(738, 504), (732, 540), (738, 598), (734, 626), (752, 650), (800, 658), (850, 652), (896, 658)],
    [(452, 110), (506, 106)],
]
FORESTS = [
    [(648, 140), (700, 128), (756, 138), (776, 190), (770, 250), (762, 320), (740, 380), (690, 404), (646, 388), (630, 330), (640, 260), (632, 190)],
    [(528, 408), (562, 400), (580, 428), (566, 458), (534, 456), (520, 432)],
    [(560, 350), (592, 346), (602, 370), (584, 386), (558, 378)],
    [(326, 276), (352, 272), (360, 296), (338, 306), (322, 294)],
]
RIVERS = [
    [(588, 118), (600, 170), (596, 235), (606, 300), (604, 360), (616, 420), (640, 468), (646, 505), (668, 540),
     (684, 562), (672, 600), (646, 640), (616, 672), (590, 698)],
    [(304, 196), (326, 230), (336, 268), (318, 310), (280, 350), (240, 384), (220, 406)],
    [(538, 256), (500, 290), (452, 340), (408, 396), (350, 430), (296, 450), (256, 462)],
    [(506, 176), (486, 230), (468, 290), (452, 340)],
    [(504, 472), (470, 500), (410, 512), (340, 512), (272, 520)],
    [(196, 150), (200, 200), (188, 238)],
    [(740, 172), (780, 215), (830, 250), (872, 286)],
    [(552, 450), (590, 480), (630, 500), (646, 508)],
    [(650, 150), (700, 172), (738, 184)],
]
LAKES = [(300, 186, 15, 10), (742, 190, 5, 11), (900, 300, 34, 26), (850, 606, 30, 15)]


def smooth(pts):
    d = f"M{pts[0][0]:.0f} {pts[0][1]:.0f}"
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        d += f" Q{pts[i][0]:.0f} {pts[i][1]:.0f} {mx:.0f} {my:.0f}"
    return d + f" L{pts[-1][0]:.0f} {pts[-1][1]:.0f}"


def along(pts, step):
    out, carry = [], 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        t = carry
        while t < seg:
            out.append((x1 + (x2 - x1) * t / seg, y1 + (y2 - y1) * t / seg))
            t += step
        carry = t - seg
    return out


def inside(x, y, poly):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def shore_x(y):
    """Where the coast is at a height, for the sea's ruled lines."""
    xs = []
    for (x1, y1), (x2, y2) in zip(COAST, COAST[1:]):
        if (y1 - y) * (y2 - y) <= 0 and y1 != y2:
            xs.append(x1 + (x2 - x1) * (y - y1) / (y2 - y1))
    return min(xs) if xs else None


def chart_svg(data):
    r = random.Random(1954)
    o = []
    sea = smooth(COAST) + f" L-10 775 L-10 -10 Z"
    o.append(f'<path fill="var(--rvd-dusk)" d="{sea}"/>')
    waves = []
    for y in range(34, H, 30):
        edge = shore_x(y)
        if edge and edge > 80:
            x0 = r.randint(8, 30)
            waves.append(f"M{x0} {y} H{max(x0 + 20, edge - r.randint(26, 46)):.0f}")
    o.append(f'<path fill="none" stroke="var(--rvd-rock)" stroke-width="1" opacity=".45" d="{" ".join(waves)}"/>')
    o.append(f'<path fill="none" stroke="var(--rvd-fall)" stroke-width="2.4" stroke-linejoin="round" d="{smooth(COAST)}"/>')
    for cx, cy, rx, ry in LAKES:
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="var(--rvd-dusk)" stroke="var(--rvd-water)" stroke-width="1.5"/>')
    o.append('<g fill="none" stroke="var(--rvd-water)" stroke-width="1.7" stroke-linecap="round">'
             + "".join(f'<path d="{smooth(p)}"/>' for p in RIVERS) + "</g>")
    for pts in FORESTS:
        o.append(f'<path fill="var(--rvd-pine)" d="{smooth(pts + [pts[0], pts[1]])} Z"/>')
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        n = max(5, int((max(xs) - min(xs)) * (max(ys) - min(ys)) / 950))
        marks = []
        for _ in range(n * 6):
            x, y = r.uniform(min(xs) + 6, max(xs) - 6), r.uniform(min(ys) + 8, max(ys) - 4)
            if inside(x, y, pts) and len(marks) < n:
                marks.append(f"M{x - 5:.0f} {y:.0f} q5 -9 10 0")
        o.append(f'<path fill="none" stroke="var(--rvd-water)" stroke-width="1.3" stroke-linecap="round" opacity=".7" d="{" ".join(marks)}"/>')
    peaks = []
    for pts in RANGES:
        for x, y in along(pts, 17):
            h = r.uniform(9, 15)
            x += r.uniform(-4, 4)
            y += r.uniform(-4, 4)
            peaks.append(f"M{x - h * .8:.0f} {y + h * .5:.0f} L{x:.0f} {y - h * .6:.0f} L{x + h * .8:.0f} {y + h * .5:.0f}")
    o.append(f'<path fill="none" stroke="var(--rvd-rock)" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round" d="{" ".join(peaks)}"/>')
    # Mount Doom stands by itself, drawn as one peak with its top open.
    doom = next(p for p in data["places"] if p["name"] == "Mount Doom")
    o.append(f'<path fill="none" stroke="var(--rvd-rock)" stroke-width="1.9" stroke-linejoin="round" d="M{doom["x"] - 13} {doom["y"] - 4} L{doom["x"] - 4} {doom["y"] - 22} M{doom["x"] + 4} {doom["y"] - 22} L{doom["x"] + 13} {doom["y"] - 4}"/>')
    by = {p["name"]: p for p in data["places"]}
    road = [(by[n]["x"], by[n]["y"]) for n in data["road"]]
    o.append(f'<path fill="none" stroke="var(--rvd-star)" stroke-width="2.6" stroke-dasharray="1.5 7" stroke-linecap="round" d="{smooth(road) if len(road) > 2 else ""}"/>')
    for p in data["places"]:
        if p.get("wood"):
            continue
        if p.get("star"):
            x, y = p["x"], p["y"]
            o.append(f'<path fill="var(--rvd-star)" d="M{x} {y - 9} L{x + 2.6} {y - 2.6} L{x + 9} {y} L{x + 2.6} {y + 2.6} L{x} {y + 9} L{x - 2.6} {y + 2.6} L{x - 9} {y} L{x - 2.6} {y - 2.6} Z"/>')
        else:
            o.append(f'<circle cx="{p["x"]}" cy="{p["y"]}" r="3.6" fill="var(--rvd-dusk)" stroke="var(--rvd-star)" stroke-width="1.8"/>')
    return "\n        ".join(o)


AT = {"n", "s", "e", "w", "ne", "nw", "se", "sw"}


def chart(data):
    names = []
    for p in data["places"]:
        cls = "rvd-chart__name rvd-chart__name--" + p["at"] + (" rvd-chart__name--end" if p.get("star") else "")
        names.append(f'<span class="{cls}" style="left:{p["x"] / W * 100:.2f}%;top:{p["y"] / H * 100:.2f}%"><span>{esc(p["name"])}</span></span>')
    for l in data["lands"]:
        names.append(f'<span class="rvd-chart__name rvd-chart__name--land" style="left:{l["x"] / W * 100:.2f}%;top:{l["y"] / H * 100:.2f}%"><span>{esc(l["name"])}</span></span>')
    return f'''    <div class="rvd-chart" role="group" tabindex="0" aria-label="The map, as a drawing. On a small screen it scrolls sideways. Every place on it is in words underneath.">
      <div class="rvd-chart__sheet" aria-hidden="true">
        <svg viewBox="0 0 {W} {H}" focusable="false">
        {chart_svg(data)}
        </svg>
        {chr(10).join("        " + n for n in names).strip()}
      </div>
    </div>'''


def places(data):
    by = {p["name"]: p for p in data["places"]}
    road = [by[n] for n in data["road"]]
    rest = [p for p in data["places"] if p["name"] not in data["road"]]

    def rows(ps):
        return "\n".join(f'        <div><dt>{esc(p.get("says", p["name"]))}</dt><dd>{esc(p["about"])}</dd></div>' for p in ps)
    return f'''    <div class="rvd-places">
      <h4 class="rvd-places__h">Along the road, west to east</h4>
      <dl class="rvd-places__list">
{rows(road)}
      </dl>
      <h4 class="rvd-places__h">Other places on the map</h4>
      <dl class="rvd-places__list">
{rows(rest)}
      </dl>
      <h4 class="rvd-places__h">The lands and waters</h4>
      <dl class="rvd-places__list">
{rows(data["lands"])}
      </dl>
    </div>'''


# ── the letters ──────────────────────────────────────────────────────────────

def glyph(data, key):
    return "".join(chr(int(data["letters"][k], 16)) for k in key.split("+"))


def letters(data):
    out = []
    for g in data["chart"]:
        items = []
        for key, sound, name in g["rows"]:
            nm = f'<span class="rvd-abc__name">{esc(name)}</span>' if name else ""
            items.append(f'        <li><span class="rvd-abc__tw" aria-hidden="true">{glyph(data, key)}</span><span class="rvd-abc__says">{esc(sound)}</span>{nm}</li>')
        out.append(f'''    <div class="rvd-abc">
      <h4 class="rvd-abc__h">{esc(g["group"])}</h4>
      <p class="rvd-abc__about">{esc(g["about"])}</p>
      <ul class="rvd-abc__list">
{chr(10).join(items)}
      </ul>
    </div>''')
    return "\n".join(out)


def write_letters(data):
    src = WRITER.read_text()
    a, b = "/* tengwar:letters:begin */", "/* tengwar:letters:end */"
    if a not in src or b not in src:
        refuse("tengwar.js has lost its tengwar:letters markers")
        return
    table = "{" + ",".join(f'"{k}":"\\u{v.lower()}"' for k, v in data["letters"].items()) + "}"
    new = src[:src.index(a) + len(a)] + "\n  var L = " + table + ";\n  " + src[src.index(b):]
    if new != src:
        WRITER.write_text(new)


def run_writer(data, words):
    """What tengwar.js writes for each of some words, as letter names, under Node."""
    js = ("require(process.argv[1]);const T=globalThis.loveTengwar,n={};"
          "for(const k in T.letters)n[T.letters[k]]=k;"
          "const w=JSON.parse(process.argv[2]);"
          "console.log(JSON.stringify(w.map(x=>[...T.write(x)].map(c=>n[c]||(c===' '?'/':c)).join(' '))))")
    try:
        got = subprocess.run(["node", "-e", js, str(WRITER), json.dumps(words)], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        refuse(f"tengwar.js could not be run under Node ({type(e).__name__})")
        return None, None
    if got.returncode != 0:
        refuse("tengwar.js threw under Node: " + got.stderr.strip().splitlines()[-1][:200])
        return None, None
    raw = subprocess.run(["node", "-e", "require(process.argv[1]);console.log(JSON.stringify(JSON.parse(process.argv[2]).map(x=>globalThis.loveTengwar.write(x))))",
                          str(WRITER), json.dumps(words)], capture_output=True, text=True, timeout=60)
    return json.loads(got.stdout), json.loads(raw.stdout)


# ── the films and the music ──────────────────────────────────────────────────

def trailers(data):
    items = []
    for t in data["trailers"]:
        items.append(f'''      <li class="rvd-film">
        <h3 class="rvd-film__name">{esc(t["film"])} <span class="rvd-film__year">{t["year"]}</span></h3>
        <button type="button" class="facade" data-embed-id="{esc(t["id"])}" data-embed-title="The trailer for {esc(t["film"])}, from {esc(t["channel"])}">Play the trailer &mdash; {esc(t["runtime"])}</button>
        <p class="rvd-film__by">From {esc(t["channel"])}&rsquo;s own channel.</p>
      </li>''')
    return '    <ul class="rvd-films">\n' + "\n".join(items) + "\n    </ul>"


def music(data):
    out = []
    for n, a in enumerate(data["albums"]):
        slug = re.sub(r"[^a-z0-9]+", "-", a["film"].lower()).strip("-")
        tracks = []
        for t in a["tracks"]:
            who = "" if t["artist"] == a["artist"] else f' <span class="rvd-track__by">{esc(t["artist"])}</span>'
            tracks.append(f'          <li class="rvd-track"><span class="rvd-track__name">{esc(t["title"])}{who}</span> <button type="button" class="facade" data-embed-id="{esc(t["id"])}" data-embed-title="{esc(t["title"])}, from the soundtrack of {esc(a["film"])}">Play this track &mdash; {esc(t["runtime"])}</button></li>')
        src = f'https://www.youtube-nocookie.com/embed/videoseries?list={a["list"]}&amp;autoplay=1&amp;rel=0'
        out.append(f'''    <div class="rvd-record" id="music-{slug}">
      <h3 class="rvd-record__name">{esc(a["film"])} <span class="rvd-film__year">{a["year"]}</span></h3>
      <p class="rvd-record__by">{esc(a["artist"])}. {len(a["tracks"])} tracks, about {spoken(a["runtime"])} in all.</p>
      <div class="rvd-record__play">
        <button type="button" class="facade" data-embed-src="{src}" data-embed-title="The soundtrack of {esc(a["film"])}, by {esc(a["artist"])}, the whole record">Put the whole record on &mdash; {esc(a["runtime"])}</button>
      </div>
      <p class="rvd-record__out"><a href="https://music.youtube.com/playlist?list={a["list"]}">Open it in YouTube Music</a> &middot; <a href="https://www.youtube.com/playlist?list={a["list"]}">or on YouTube</a></p>
      <details class="rvd-record__more"{" open" if n == 0 else ""}>
        <summary>The tracks on this record</summary>
        <ol class="rvd-tracks">
{chr(10).join(tracks)}
        </ol>
      </details>
    </div>''')
    return "\n".join(out)


def credits(data):
    f = data["font"]
    return f'''    <p><b>Middle-earth, its places, peoples and languages, and the Tengwar, are J. R. R. Tolkien&rsquo;s</b> (1892 to 1973), from <i>The Hobbit</i> and <i>The Lord of the Rings</i>. This room is an appreciation made by readers. Stimpunks is not connected with the Tolkien Estate or with Middle-earth Enterprises, which holds trade marks in the names of his books and of many things in them, and neither has seen or approved this page.</p>
    <p><b>The room was asked for by Helen Edgar</b>, off <a href="faery-yurt.html">her Faery Yurt</a>, and its name is hers. The valley and the map were drawn for it in code, with Claude, the way <a href="design.html">this street&rsquo;s pictures are made</a>; the map is drawn by a small program from where the books put things, and is no copy of the maps printed in them.</p>
    <p><b>The Tengwar letters are {esc(f["family"])}</b>, a typeface by <a href="https://tosche.net/fonts/alcarin-tengwar">{esc(f["by"])}</a>, used unchanged under the <a href="tengwar/OFL.txt">{esc(f["licence"])}</a>, from <a href="{esc(f["from"])}">its own repository</a>. It is the one typeface here that <a href="foundry.html">the Foundry</a> does not shelve, because it is a script for one alphabet and not a face you can set English in. The way the desk writes follows what Tolkien says in Appendix E of <i>The Lord of the Rings</i>, and the rest is ours and may be wrong in places.</p>
    <p><b>The films</b> are Peter Jackson&rsquo;s <i>The Lord of the Rings</i> (New Line Cinema, 2001 to 2003), and their trailers play from Warner Bros. Entertainment&rsquo;s own channel. <b>The music</b> is Howard Shore&rsquo;s, with songs by Enya, Emil&iacute;ana Torrini and Annie Lennox closing the three records, and plays from his and their own channels on YouTube. Every one was checked there on {esc(data["read"])}. <a href="{esc(data["gateway"]["url"])}">{esc(data["gateway"]["name"])}</a> is {esc(data["gateway"]["about"])}, and is its makers&rsquo; own.</p>'''


# ── the promises ─────────────────────────────────────────────────────────────

def check_data(data):
    f = data["font"]
    font = ROOT / f["file"]
    if not font.exists():
        refuse(f"{f['file']} is missing")
    elif hashlib.sha256(font.read_bytes()).hexdigest() != f["sha256"]:
        refuse(f"{f['file']} is not the file the data names. Updating the font is a decision: new file, new sha256 and version in data/road-to-rivendell.json, same commit.")
    if not (font.parent / "OFL.txt").exists():
        refuse("tengwar/OFL.txt, the font's licence, has to travel with it")
    sheet = SHEET.read_text() if SHEET.exists() else ""
    if "unicode-range: U+E000-E0FF" not in sheet or f["file"] not in sheet:
        refuse("tengwar.css must declare the font for the Tengwar letters only (unicode-range: U+E000-E0FF)")
    sources = json.loads((ROOT / "fonts" / "_sources.json").read_text())
    if any("tengwar" in k for k in sources):
        refuse("the Tengwar font is a script, not a face for setting English: keep it out of fonts/_sources.json (see the data's why_not_in_fonts)")
    for k, v in data["letters"].items():
        if not re.fullmatch(r"E0[0-7][0-9A-F]", v):
            refuse(f"letter {k}: {v} is not in the Tengwar block the font maps")
    for g in data["chart"]:
        for key, sound, name in g["rows"]:
            for part in key.split("+"):
                if part not in data["letters"]:
                    refuse(f"the chart shows {part}, which the data's letters do not have")
            if not sound:
                refuse(f"the chart's {key} does not say what it is for")
    seen = set()
    for p in data["places"] + data["lands"]:
        if p["name"] in seen:
            refuse(f"{p['name']} is on the map twice")
        seen.add(p["name"])
        if not (0 < p["x"] < W and 0 < p["y"] < H):
            refuse(f"{p['name']} is off the edge of the map")
        if not p.get("about", "").strip():
            refuse(f"{p['name']} is on the map and not in words")
        if "“" in p["about"] or '"' in p["about"]:
            refuse(f"{p['name']}: a place is said in our own words, with no quotation")
    for p in data["places"]:
        if p.get("at") not in AT:
            refuse(f"{p['name']}: its name has to stand on one side of it (n, s, e, w, ne, nw, se, sw)")
    for n in data["road"]:
        if n not in seen:
            refuse(f"the road goes through {n}, which is not on the map")
    for t in data["trailers"]:
        if not VID.match(t["id"]):
            refuse(f"the trailer for {t['film']}: {t['id']!r} is not a YouTube id")
        if not re.fullmatch(r"\d{1,2}:\d{2}", t.get("runtime", "")):
            refuse(f"the trailer for {t['film']} does not say how long it runs")
    for a in data["albums"]:
        if not ALBUM.match(a["list"]):
            refuse(f"{a['film']}: {a['list']!r} is not an album's list on YouTube")
        total = 0
        for t in a["tracks"]:
            if not VID.match(t["id"]):
                refuse(f"{a['film']}, {t['title']}: {t['id']!r} is not a YouTube id")
            if not re.fullmatch(r"\d{1,2}:\d{2}", t.get("runtime", "")):
                refuse(f"{a['film']}, {t['title']} does not say how long it runs")
            else:
                total += seconds(t["runtime"])
        if a["tracks"] and a["opens"] != a["tracks"][0]["id"]:
            refuse(f"{a['film']}: the record opens on its first track, and `opens` names another")
        if total != seconds(a["runtime"]):
            refuse(f"{a['film']}: the record says {a['runtime']} and its tracks add up to {total} seconds")


def check_scripts():
    for path, what in ((WRITER, "tengwar.js"), (DESK, "rivendell.js")):
        code = re.sub(r"/\*.*?\*/", "", path.read_text(), flags=re.S)
        code = re.sub(r"(?m)^\s*//.*$", "", code)
        for pat, why in ((r"\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource", "sends or asks for something"),
                         (r"localStorage|sessionStorage|indexedDB|document\.cookie", "keeps something"),
                         (r"setInterval|setTimeout|requestAnimationFrame|Date\b", "keeps a clock"),
                         (r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", "writes markup from a string")):
            if re.search(pat, code):
                refuse(f"{what} {why}. The desk keeps and sends nothing; the one way out of the page is window.loveRadioSay, which sends nothing either.")
    desk = DESK.read_text()
    if "loveRadioSay" not in desk:
        refuse("rivendell.js no longer hands the words to the radio through window.loveRadioSay")


def check_page(src, data):
    main = src[src.index("<main"):src.index("</main>")]
    if re.search(r"<img\b|<blockquote\b|<iframe\b|<video\b|<audio\b", main):
        refuse("the page has a picture, a quotation or a player written into it. Every drawing here is ours and in code, no line of the books is printed, and nothing plays until it is pressed.")
    plain = html.unescape(re.sub(r"<[^>]+>", " ", main))
    plain = re.sub(r"\s+", " ", plain)
    for must, why in (("It writes, it does not translate", "that the desk writes and does not translate"),
                      ("It is not the only way", "that this is not the only way of writing English in Tengwar"),
                      ("a tattoo", "to ask somebody who reads Tengwar before a tattoo"),
                      ("The desk keeps nothing and sends nothing", "that the desk keeps and sends nothing"),
                      ("No line of the books is printed here", "that no line of the books is printed"),
                      ("Every drawing in this room is ours", "that every drawing is ours"),
                      ("not connected with the Tolkien Estate", "that Stimpunks is not connected with the Tolkien Estate"),
                      ("Toshi Omagari", "whose typeface the letters are"),
                      ("SIL Open Font License", "the typeface's licence"),
                      ("nothing is fetched from YouTube until you do", "that nothing is fetched from YouTube until a press")):
        if must not in plain:
            refuse(f"the page no longer says {why} (“{must}”)")
    for bad in data["refused"]["translation"]:
        if bad.lower() in plain.lower():
            refuse(f"the page says “{bad}”. The desk writes English in Elvish letters; it translates nothing.")
    if data["gateway"]["url"] not in src:
        refuse("the link to Tolkien Gateway, which Helen asked for, has gone")
    if "data-embed-one" not in src[:src.index("<main")]:
        refuse("the page's <body> no longer says data-embed-one, so a trailer and a record can play over each other")
    for need in ("tengwar.css", "tengwar.js", "rivendell.js", "love-embed.js"):
        if need not in src:
            refuse(f"the page no longer loads {need}")
    buttons = len(re.findall(r'<button type="button" class="facade"', main))
    want = len(data["trailers"]) + sum(1 + len(a["tracks"]) for a in data["albums"])
    if buttons != want:
        refuse(f"the page has {buttons} things to press and the data has {want}")


def main():
    data = json.loads(DATA.read_text())
    check_data(data)
    check_scripts()
    if problems:
        return stop()
    write_letters(data)
    words = list(data["checks"])
    got, raw = run_writer(data, words + ["hello friend"])
    if got is None:
        return stop()
    for w, g in zip(words, got):
        if g != data["checks"][w]:
            refuse(f"tengwar.js writes “{w}” as [{g}] and the data expects [{data['checks'][w]}]. If the way of writing was changed on purpose, change the data's checks with it.")
    src = PAGE.read_text()
    src = swap(src, "rvd:chart", chart(data))
    src = swap(src, "rvd:places", places(data))
    src = swap(src, "rvd:leaf", f'      <p class="rvd-leaf" data-tw-leaf aria-hidden="true">{raw[-1]}</p>')
    src = swap(src, "rvd:letters", letters(data))
    src = swap(src, "rvd:trailers", trailers(data))
    src = swap(src, "rvd:music", music(data))
    src = swap(src, "rvd:credits", credits(data))
    check_page(src, data)
    if problems:
        return stop()
    if src != PAGE.read_text():
        PAGE.write_text(src)
    n = len(data["places"]) + len(data["lands"])
    print(f"the road to rivendell: the map drawn with every place on it in words, the letters written into tengwar.js and "
          f"checked on {len(words)} words, the trailers and the records written, each saying how long it runs; "
          f"the desk keeps and sends nothing, and no line of the books is printed")
    return 0


def stop():
    print("REFUSING:\n  " + "\n  ".join(problems), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
