#!/usr/bin/env python3
"""Cloud Atlas, a room off Helen Edgar's Faery Yurt, on the way up to David
Gray-Hammond's mountain cabin.

Helen's ask, 2026-12-16: "create a room about David Mitchells Cloud Atlas linked
from helen's yurt to David's mountain cabin in the sky". Its data is
data/cloud-atlas.json; the pictures' and quotations' rules are
tools/yurt_rooms.py's.

It writes cloud-atlas.html between its cloud-atlas markers.

WHAT IT HOLDS, each a refusal:

  * NO LINE OF THE NOVEL IS ON THE PAGE. Cloud Atlas is David Mitchell's and in
    copyright, and nothing here could check a line of it, so the only
    quotations are the two in `quotes`, each found word for word in its Project
    Gutenberg text (--verify looks again). A blockquote that is not one of
    those is refused, and so is a quotation mark in the room's own words.
  * EVERY FACT ABOUT THE BOOK, THE FILM AND THE REAL ATLAS LINKS WHERE IT WAS
    READ, and the six stories are in the book's own order, by the titles
    Wikipedia gives them.
  * THE ROOM SAYS WHAT IT WILL NOT PRETEND: that no line of the novel is
    printed, the criticism of the film's make-up, that nobody is drawn, and
    that the two Davids are different people.
  * IT LINKS DOWN TO THE YURT AND UP TO THE CABIN, and the cabin links back.
  * IT SAYS THE NOVEL IS DAVID GRAY-HAMMOND'S FAVOURITE, Helen's word and her
    ask the same day ("add a note this is David favourite novel"), at the top
    and at the summit.
  * EVERY FILM AND PIECE OF MUSIC SAYS HOW LONG IT RUNS BEFORE THE PRESS, and
    every id is YouTube's shape.
  * EVERY STORY HAS ITS OWN SMALL DRAWING, WHAT IT HANDS ON, AND HOW IT CLOSES
    FOLDED AWAY (Helen's ask, 2026-12-16: "more real and magical and more
    inline with their original texts"): the closings give endings away, so
    each is a <details> that says so, and the one that ends in a suicide
    says that before it is opened. The sixth story has none, because the
    book tells it whole. The room says plainly, before the stories, what
    hard things the book holds.
  * THE DRAWING'S CLOUDS DRIFT ONLY AT MAX GLITTER, and the page has no script
    of its own: it keeps nothing and sends nothing.
  * ONLY ONE PLAYER PLAYS AT A TIME (data-embed-one on the body).
  * THE SIX STORIES' NAMES IN THE ROOM'S TWO 3D FILES ARE WRITTEN FROM THE
    DATA (cel-in-cloud-atlas.js and walk-cloud-atlas.js, between their
    cla:layers markers), and both files keep the way on to David's cabin.

Never hand-edit between the markers.
"""
import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yurt_rooms  # noqa: E402
from yurt_rooms import ROOT, esc, swap  # noqa: E402

DATA = yurt_rooms.load("cloud-atlas.json")
PAGE = ROOT / "cloud-atlas.html"
CSS = (ROOT / "love.css").read_text()
room = yurt_rooms.Room("Cloud Atlas", "cla-", DATA)
YT = re.compile(r"^[A-Za-z0-9_-]{11}$")
# The room as it is walked into on Cel Street and on Paper Street.
WALKED = (ROOT / "cel-in-cloud-atlas.js", ROOT / "walk-cloud-atlas.js")
BOARDS_JS = re.compile(r"(/\* cla:boards:begin \*/\n).*?(\n[ \t]*/\* cla:boards:end \*/)", re.S)
LAYERS_JS = re.compile(r"(/\* cla:layers:begin \*/\n).*?(\n[ \t]*/\* cla:layers:end \*/)", re.S)
RUNS = re.compile(r"^(\d{1,2}:)?\d{1,2}:\d{2}$")
# The book's own order, as Wikipedia's article on the novel titles its parts.
ORDER = ["The Pacific Journal of Adam Ewing", "Letters from Zedelghem", "Half-Lives: The First Luisa Rey Mystery",
         "The Ghastly Ordeal of Timothy Cavendish", "An Orison of Sonmi-451", "Sloosha’s Crossin’ an’ Evrythin’ After"]
SOURCES = {"https://en.wikipedia.org/wiki/Cloud_Atlas_(novel)": "Wikipedia (the novel)",
           "https://en.wikipedia.org/wiki/Cloud_Atlas_(film)": "Wikipedia (the film)",
           "https://en.wikipedia.org/wiki/Cloud_Atlas_(soundtrack)": "Wikipedia (the soundtrack)",
           "https://en.wikipedia.org/wiki/International_Cloud_Atlas": "Wikipedia (the International Cloud Atlas)"}


def spoken(runtime):
    p = [int(x) for x in runtime.split(":")]
    s = sum(v * 60 ** i for i, v in enumerate(reversed(p)))
    h, m = s // 3600, round((s % 3600) / 60)
    if h:
        return f"{h} hr {m} min" if m else f"{h} hr"
    return f"{m} min" if m else "under a minute"


def src(url, where):
    if url not in SOURCES:
        room.refuse(f"{where}: {url!r} is not one of the pages this room's facts were read on.")
        return ""
    return f' <a class="cla-src" href="{esc(url)}">Read on {esc(SOURCES[url])}</a>'


def cloud(r, cx, cy, w):
    """One cloud seen from the side: a flat base, heaped highest in the middle,
    drawn twice, its shade a little lower so the shade shows along its foot."""
    n = max(4, int(w / 34))
    bumps = []
    for i in range(n):
        t = (i + .5) / n
        rad = (9 + 25 * math.sin(math.pi * t) ** .8) * r.uniform(.82, 1.12)
        bumps.append((cx - w / 2 + w * t + r.uniform(-5, 5), rad))

    def shape(cls, dy):
        s = f'<rect class="{cls}" x="{cx - w / 2 + 4:.0f}" y="{cy - 12 + dy:.0f}" width="{w - 8:.0f}" height="16" rx="8"/>'
        return s + "".join(f'<circle class="{cls}" cx="{x:.0f}" cy="{cy - 4 - rad * .55 + dy:.0f}" r="{rad:.0f}"/>' for x, rad in bumps)
    return shape("cla-art__shade", 6) + shape("cla-art__cloud", 0)


def art():
    """The climb, drawn from a fixed seed in the room's declared inks, by class:
    the yurt on the ground at the left, six layers of cloud stepped up the sky,
    a dotted way up between them, and a cabin with one lit window on the summit.
    No word in it, and nobody."""
    r = random.Random(1612)
    W, H = 1200, 400
    out = [f'<svg class="cla-art" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of a climb through cloud: a small round yurt with a lit doorway on the ground at the bottom left, the sun low behind far hills, six layers of white cloud stepped up a deep blue sky, each with grey-blue shade along its foot, a dotted gold path winding up between them, and at the top right a snowy mountain peak with a small cabin and one lit window.">',
           f'<rect class="cla-art__sky" width="{W}" height="{H}"/>']
    for _ in range(90):
        out.append(f'<circle class="cla-art__star" cx="{r.uniform(0, W):.0f}" cy="{r.uniform(6, 250):.0f}" r="{r.uniform(.7, 2):.1f}" opacity="{r.uniform(.35, .9):.2f}"/>')
    for i in range(9):
        x, y, sz = r.uniform(40, W - 40), r.uniform(14, 200), r.uniform(5, 9)
        out.append(f'<path class="cla-art__twinkle cla-art__twinkle--{i % 3}" d="M{x:.0f} {y - sz:.0f} L{x + sz * .22:.1f} {y - sz * .22:.1f} L{x + sz:.0f} {y:.0f} L{x + sz * .22:.1f} {y + sz * .22:.1f} L{x:.0f} {y + sz:.0f} L{x - sz * .22:.1f} {y + sz * .22:.1f} L{x - sz:.0f} {y:.0f} L{x - sz * .22:.1f} {y - sz * .22:.1f} Z"/>')
    # the low sun, behind the far hills
    out.append('<circle class="cla-art__glow" cx="250" cy="372" r="120" opacity=".07"/><circle class="cla-art__glow" cx="250" cy="372" r="74" opacity=".12"/><circle class="cla-art__glow" cx="250" cy="372" r="38"/>')
    out.append('<path class="cla-art__far" d="M0 372 V338 Q70 316 150 342 T330 336 T520 350 T700 334 T860 348 V372 Z"/>')
    # the mountain, its snow, and the cabin on its summit
    out.append('<path class="cla-art__far" d="M700 400 L850 250 L905 300 L960 228 L1010 400 Z"/>')
    out.append('<path class="cla-art__rock" d="M800 400 L915 232 L952 262 L1024 96 L1070 96 L1128 204 L1156 184 L1200 250 V400 Z"/>')
    out.append('<path class="cla-art__snow" d="M1024 96 H1070 L1098 148 L1078 138 L1060 162 L1044 136 L1022 160 L1004 142 Z"/>')
    out.append('<path class="cla-art__snow" d="M915 232 L934 247 L922 250 L908 264 L902 252 Z"/>')
    out.append('<path class="cla-art__cabin" d="M1026 96 V72 L1047 54 L1068 72 V96 Z"/><path class="cla-art__cabin" d="M1058 62 V50 H1064 V68"/><rect class="cla-art__window" x="1041" y="74" width="12" height="12"/>')
    # the ground and the yurt
    out.append(f'<rect class="cla-art__rock" y="372" width="{W}" height="28"/>')
    out.append('<path class="cla-art__yurt" d="M52 372 V344 Q98 300 144 344 V372 Z"/><path class="cla-art__yurt" d="M52 344 H144"/><path class="cla-art__window" d="M88 372 V350 Q98 338 108 350 V372 Z"/>')
    # six layers, stepped left and right going up
    layers = [(430, 312, 440), (650, 272, 380), (400, 232, 420), (640, 190, 360), (430, 150, 380), (690, 108, 320)]
    for i, (cx, cy, w) in enumerate(layers):
        parts = "".join(cloud(r, cx + dx, cy + r.uniform(-5, 5), ww) for dx, ww in ((-w * .27, w * .46), (w * .22, w * .56)))
        out.append(f'<g class="cla-art__drift cla-art__drift--{i % 2}">{parts}</g>')
    # the way up, round the end of each layer
    out.append('<path class="cla-art__path" d="M124 346 C150 318 170 300 196 292 S700 304 880 292 S470 262 440 252 S160 250 170 212 S760 226 850 208 S500 176 430 170 S200 168 210 130 S760 146 880 126 S960 96 1022 92"/>')
    out.append("</svg>")
    return "".join(out)


# Each story's small drawing: a thing from its world, never a person. Lines in
# the pale ink, one gold light in each. Keyed by the name the data gives.
EMBLEMS = {
    "ship": ("a sailing ship on the sea",
             '<path class="cla-emb__line" d="M14 50 H82 L74 62 H22 Z"/><path class="cla-emb__line" d="M36 50 V12 M60 50 V18"/>'
             '<path class="cla-emb__fill" d="M38 14 Q54 22 38 34 Z M38 36 Q52 40 38 48 Z M62 20 Q76 28 62 38 Z"/>'
             '<path class="cla-emb__line" d="M6 68 Q16 62 26 68 T46 68 T66 68 T90 68"/><circle class="cla-emb__sun" cx="80" cy="14" r="4"/>'),
    "sextet": ("six lines of music crossing over each other",
               '<path class="cla-emb__line" d="M8 20 Q30 6 48 22 T88 18 M8 30 Q28 44 48 30 T88 34 M8 40 Q30 26 48 42 T88 38 M8 50 Q28 64 48 50 T88 54 M8 58 Q30 46 48 60 T88 58 M8 14 Q28 28 48 14 T88 26"/>'
               '<circle class="cla-emb__sun" cx="48" cy="22" r="4"/><circle class="cla-emb__fill" cx="26" cy="38" r="3"/><circle class="cla-emb__fill" cx="68" cy="46" r="3"/>'),
    "plant": ("a power station with two domes on a shore",
              '<path class="cla-emb__line" d="M6 56 H90"/><path class="cla-emb__line" d="M22 56 V40 A12 12 0 0 1 46 40 V56 M50 56 V40 A12 12 0 0 1 74 40 V56"/>'
              '<path class="cla-emb__line" d="M82 56 V24 M76 30 H88 M78 38 H86"/><path class="cla-emb__line" d="M6 66 Q16 60 26 66 T46 66 T66 66 T90 66"/><circle class="cla-emb__sun" cx="34" cy="24" r="4"/>'),
    "gate": ("a gate standing open and the road going out through it",
             '<path class="cla-emb__line" d="M14 64 V20 M70 64 V20"/><path class="cla-emb__line" d="M14 26 L44 18 V58 L14 64 M24 23 V62 M34 21 V60"/>'
             '<path class="cla-emb__line" d="M52 66 Q60 50 86 44 M40 66 Q52 44 86 34"/><circle class="cla-emb__sun" cx="84" cy="16" r="4"/>'),
    "orison": ("a small egg-shaped device with rings of light round it",
               '<ellipse class="cla-emb__fill" cx="48" cy="42" rx="12" ry="17"/><ellipse class="cla-emb__line" cx="48" cy="42" rx="26" ry="9"/>'
               '<ellipse class="cla-emb__line" cx="48" cy="42" rx="38" ry="14"/><path class="cla-emb__line" d="M30 66 H66"/><circle class="cla-emb__sun" cx="48" cy="14" r="4"/>'),
    "observatory": ("an observatory dome on a mountain top",
                    '<path class="cla-emb__line" d="M4 68 L34 44 H62 L92 68"/><path class="cla-emb__line" d="M36 44 V34 A12 12 0 0 1 60 34 V44"/>'
                    '<path class="cla-emb__fill" d="M46 23 H51 V36 H46 Z"/><circle class="cla-emb__sun" cx="74" cy="14" r="4"/><circle class="cla-emb__fill" cx="20" cy="20" r="2"/><circle class="cla-emb__fill" cx="56" cy="10" r="1.6"/>'),
}


def emblem(key, n):
    words, art_ = EMBLEMS[key]
    return (f'<span class="cla-emb cla-emb--{n + 1}"><svg viewBox="0 0 96 76" role="img" aria-label="A small drawing: {words}.">{art_}</svg></span>')


def shape_art():
    """The book's shape: eleven small clouds going up to a peak and down again,
    numbered by which story each is, so the same story is at the same height on
    both sides."""
    out = ['<svg class="cla-shape" viewBox="0 0 660 230" role="img" aria-label="A drawing of the book’s shape: eleven small clouds in an arch, numbered one to six going up on the left and five back to one coming down on the right, each story at the same height on both sides.">',
           '<rect class="cla-shape__sky" width="660" height="230" rx="18"/>']
    for i in range(11):
        n = i + 1 if i < 6 else 11 - i
        x, y = 40 + i * 58, 200 - (n - 1) * 32
        cls = "cla-shape__top" if n == 6 else "cla-shape__c"
        out.append(f'<ellipse class="cla-shape__u" cx="{x}" cy="{y + 6}" rx="27" ry="13"/><ellipse class="{cls}" cx="{x}" cy="{y}" rx="26" ry="13"/>'
                   f'<text class="cla-shape__n" x="{x}" y="{y + 6}" text-anchor="middle">{n}</text>')
    out.append("</svg>")
    return "".join(out)


def summit_art():
    return ('<svg class="cla-summit__art" viewBox="0 0 220 160" aria-hidden="true" focusable="false">'
            '<rect class="cla-art__sky" width="220" height="160"/>'
            '<path class="cla-art__rock" d="M20 160 L110 44 L200 160 Z"/>'
            '<path class="cla-art__snow" d="M110 44 L136 78 L122 72 L110 86 L98 72 L84 78 Z"/>'
            '<path class="cla-art__cabin" d="M92 46 V26 L110 12 L128 26 V46 Z"/><rect class="cla-art__window" x="105" y="28" width="10" height="10"/>'
            '<rect class="cla-art__shade" x="18" y="128" width="184" height="22" rx="11"/><circle class="cla-art__shade" cx="62" cy="130" r="20"/><circle class="cla-art__shade" cx="112" cy="126" r="26"/><circle class="cla-art__shade" cx="160" cy="130" r="19"/>'
            '<rect class="cla-art__cloud" x="18" y="121" width="184" height="22" rx="11"/><circle class="cla-art__cloud" cx="62" cy="123" r="20"/><circle class="cla-art__cloud" cx="112" cy="119" r="26"/><circle class="cla-art__cloud" cx="160" cy="123" r="19"/>'
            '</svg>')


def screen(v, where):
    """One film or piece of music: a 16:9 plate that says how long before the press."""
    if not YT.match(v.get("id", "")):
        room.refuse(f"{where}: {v.get('id')!r} is not a YouTube id, and the button would never become a player.")
    if not RUNS.match(v.get("runtime", "")):
        room.refuse(f"{where}: {v.get('title', '')[:50]!r} has no runtime. Every button says how long before the press.")
        return ""
    for k in ("title", "channel", "says"):
        if not v.get(k):
            room.refuse(f"{where}: a film with no {k}.")
    room.words(where, [v.get("says", "")])
    return (f'<li class="cla-screen"><h3 class="cla-screen__name">{esc(v["title"])}</h3>'
            f'<button type="button" class="facade" data-embed-id="{esc(v["id"])}" data-embed-title="{esc(v["title"])}, from {esc(v["channel"])}">Play &mdash; {esc(v["runtime"])} <span class="cla-screen__long">(about {spoken(v["runtime"])})</span></button>'
            f'<p class="cla-screen__by">From {esc(v["channel"])}.</p><p class="cla-screen__says">{esc(v["says"])}</p></li>')


def facts(lines, where):
    out = []
    for f in lines:
        if not f.get("says"):
            room.refuse(f"{where}: a fact with no words.")
            continue
        room.words(where, [f["says"]])
        out.append(f'<li>{esc(f["says"])}{src(f.get("source", ""), where)}</li>')
    return "\n      ".join(out)


def dial(words):
    return f"""
  <section class="cla-dialbox">
    <div class="dial">
      <p class="dial__label" id="dial-label">HOW LOUD DO YOU WANT IT?</p>
      <div class="dial__row" role="group" aria-labelledby="dial-label">
        <button type="button" class="dial__btn" data-level="gentle"  aria-pressed="false">Gentle</button>
        <button type="button" class="dial__btn" data-level="regular" aria-pressed="false">Regular</button>
        <button type="button" class="dial__btn" data-level="max"     aria-pressed="false">MAX GLITTER</button>
      </div>
      <p class="dial__note" aria-live="polite"></p>
      <p class="dial__fine">{esc(words)}</p>
    </div>
  </section>"""


def body():
    r, B, L, O, A, F, S = DATA["room"], DATA["book"], DATA["layers"], DATA["ours"], DATA["atlas"], DATA["film"], DATA["summit"]
    if "favourite novel" not in r.get("favourite", "") or "favourite novel" not in S["says"]:
        room.refuse("the room no longer says Cloud Atlas is David Gray-Hammond's favourite novel (Helen's word, 2026-12-16).")
    room.words("the room", [DATA["intro"], r["favourite"], r["note"], r["eyebrow"], r["back"], r["dial"], r["credits"], B["intro"], L["intro"], L["fine"],
                            O["intro"], A["intro"], F["intro"], F["music_intro"], S["says"], S["link"], S["down"]] + O["points"] + F["before"])
    if [x.get("title") for x in L["list"]] != ORDER:
        room.refuse("the six stories are not in the book's own order, by the titles Wikipedia gives them.")
    layers = []
    if not {"intro", "facts", "caption"} <= set(DATA.get("shape", {})):
        room.refuse("the room has lost how the book is built (shape).")
    if not all(w in DATA.get("holds", "") for w in ("enslaved", "suicide")):
        room.refuse("the room no longer says plainly, before the stories, what hard things the book holds.")
    room.words("the room", [DATA["holds"], L["down_intro"], DATA["shape"]["intro"], DATA["shape"]["caption"]])
    used = set()
    for n, x in enumerate(L["list"]):
        for k in ("title", "when", "form", "says", "emblem", "hands"):
            if not x.get(k):
                room.refuse(f"{x.get('title')}: a layer with no {k}.")
        if x.get("emblem") not in EMBLEMS or x["emblem"] in used:
            room.refuse(f"{x.get('title')}: its small drawing {x.get('emblem')!r} is not one this tool draws, or another story has it.")
            continue
        used.add(x["emblem"])
        room.words(x["title"], [x["says"], x["when"], x["form"], x["hands"], x.get("closes", ""), x.get("place_says", ""), x.get("place2_says", ""), x.get("closes_place_says", "")])
        if n < 5 and not x.get("closes"):
            room.refuse(f"{x['title']}: it does not say how it closes. Only the sixth story is told without a break.")
        if n == 5 and x.get("closes"):
            room.refuse("the sixth story is told whole in the book; it has no second half to fold away.")
        place = ""
        if x.get("place"):
            place += f'<div class="cla-layer__place">{room.picture(x["place"])}<p class="cla-layer__real">{esc(x["place_says"])}</p></div>'
        if x.get("place2"):
            place += f'<div class="cla-layer__place">{room.picture(x["place2"])}<p class="cla-layer__real">{esc(x["place2_says"])}</p></div>'
        closes = ""
        if x.get("closes"):
            warn = f', and {esc(x["closes_warn"])}' if x.get("closes_warn") else ""
            more = ""
            if x.get("closes_place"):
                more = f'<div class="cla-layer__place">{room.picture(x["closes_place"])}<p class="cla-layer__real">{esc(x["closes_place_says"])}</p></div>'
            closes = (f'<details class="cla-closes"><summary>How it closes, on the way back down <span class="cla-closes__warn">(this gives the ending away{warn})</span></summary>'
                      f'<p>{esc(x["closes"])}</p>{more}</details>')
        layers.append(f'<li class="cla-layer">{emblem(x["emblem"], n)}<h3 class="cla-layer__title">{esc(x["title"])}</h3>'
                      f'<p class="cla-layer__when">{esc(x["form"])} · {esc(x["when"])}</p><p class="cla-layer__says">{esc(x["says"])}</p>'
                      f'<p class="cla-layer__hands"><b>{esc(L["handed"])}:</b> {esc(x["hands"])}</p>{place}{closes}</li>')
    plates = []
    for p in A["plates"]:
        room.words(p["name"], [p["says"]])
        wide = " cla-plate--wide" if DATA["pictures"].get(p["picture"], {}).get("big") else ""
        plates.append(f'<li class="cla-plate{wide}"><h3 class="cla-plate__name">{esc(p["name"])}</h3>{room.picture(p["picture"])}<p class="cla-plate__says">{esc(p["says"])}</p></li>')
    pretend = []
    for p in DATA["pretend"]:
        room.words("what the room will not pretend", [p["says"]])
        pretend.append(f'<li>{esc(p["says"])}{src(p["source"], "what the room will not pretend") if p.get("source") else ""}</li>')
    said = " ".join(p["says"] for p in DATA["pretend"])
    for need, why in (("No line of the novel", "that no line of the novel is printed"), ("criticised", "the criticism of the film's make-up"),
                      ("Nobody is drawn", "that nobody is drawn"), ("two Davids", "that the two Davids are different people")):
        if need not in said:
            room.refuse(f"the room no longer says {why}.")
    if S["href"] != "the-mountain-cabin.html" or not (ROOT / S["href"]).is_file():
        room.refuse("the way up no longer goes to the-mountain-cabin.html.")
    nl = "\n      "
    return f"""
  <div class="cla-top">
    <a class="backlink" href="faery-yurt.html#yurt-map-h">&larr; {esc(r['back'])}</a>
    <p class="cla-top__note">{esc(r['note'])}</p>
  </div>
  <header class="cla-head">
    <p class="cla-eyebrow">{esc(r['eyebrow'])}</p>
    <h1>Cloud Atlas</h1>
    <p class="cla-lede">{esc(DATA['intro'])}</p>
    <p class="cla-fav">{esc(r['favourite'])}</p>
    {art()}
  </header>
  {room.quote('shelley')}

  <section class="cla-card cla-book" aria-labelledby="the-book">
    <h2 id="the-book">The book</h2>
    <p>{esc(B['intro'])}</p>
    <ul class="cla-facts">
      {facts(B['facts'], "the book")}
    </ul>
  </section>

  <section class="cla-card cla-stories" aria-labelledby="six-layers">
    <h2 id="six-layers">Six layers, going up</h2>
    <p>{esc(L['intro'])}</p>
    <p class="cla-holds">{esc(DATA['holds'])}</p>
    <ol class="cla-layers">
      {nl.join(layers)}
    </ol>
    <p class="cla-down">{esc(L['down_intro'])}</p>
    <p class="cla-fine">{esc(L['fine'])}{src(L['source'], "the six layers")}</p>
  </section>

  <section class="cla-card cla-built" aria-labelledby="how-it-is-built">
    <h2 id="how-it-is-built">How the book is built</h2>
    <p>{esc(DATA['shape']['intro'])}</p>
    <figure class="cla-shapefig">{shape_art()}<figcaption class="cla-fine">{esc(DATA['shape']['caption'])}</figcaption></figure>
    <ul class="cla-facts">
      {facts(DATA['shape']['facts'], "how the book is built")}
    </ul>
  </section>

  <section class="cla-card cla-reading" aria-labelledby="why-we-love-it">
    <h2 id="why-we-love-it">Why it belongs on this street</h2>
    <p>{esc(O['intro'])}</p>
    <ul class="cla-ours">
      {nl.join(f"<li>{esc(t)}</li>" for t in O['points'])}
    </ul>
  </section>
  {room.quote('donne')}

  <section class="cla-card cla-atlas" aria-labelledby="an-atlas-of-clouds">
    <h2 id="an-atlas-of-clouds">An atlas of clouds</h2>
    <p>{esc(A['intro'])}</p>
    <ul class="cla-facts">
      {facts(A['facts'], "the real atlas")}
    </ul>
    <ul class="cla-plates">
      {nl.join(plates)}
    </ul>
  </section>

  <section class="cla-card cla-film" aria-labelledby="the-film-and-its-music">
    <h2 id="the-film-and-its-music">The film and its music</h2>
    <p>{esc(F['intro'])}{src("https://en.wikipedia.org/wiki/Cloud_Atlas_(film)", "the film")}</p>
    <ul class="cla-before">
      {nl.join(f"<li>{esc(t)}</li>" for t in F['before'])}
    </ul>
    <ul class="cla-screens">
      {nl.join(screen(v, "the trailers") for v in F['trailers'])}
    </ul>
    <h3 class="cla-sub" id="the-sextet">The Sextet, and the rest of the music</h3>
    <p>{esc(F['music_intro'])}{src(F['music_source'], "the music")}</p>
    <ul class="cla-screens">
      {nl.join(screen(v, "the music") for v in F['music'])}
    </ul>
  </section>

  <section class="cla-card cla-pretend" aria-labelledby="will-not-pretend">
    <h2 id="will-not-pretend">What this room will not pretend</h2>
    <ul>
      {nl.join(pretend)}
    </ul>
  </section>

  <section class="cla-card cla-summit" aria-labelledby="the-way-up">
    <h2 id="the-way-up">The way up</h2>
    {summit_art()}
    <div>
      <p>{esc(S['says'])}</p>
      <p class="cla-summit__go"><a href="{esc(S['href'])}">{esc(S['link'])} &rarr;</a></p>
      <p class="cla-summit__down"><a href="faery-yurt.html#yurt-map-h">&larr; {esc(S['down'])}</a></p>
    </div>
  </section>
{dial(r['dial'])}
  <section class="cla-card cla-credits" aria-labelledby="cla-credits">
    <h2 id="cla-credits">Whose all this is</h2>
    <p>{esc(r['credits'])} Every picture&rsquo;s maker and licence is under it, and all of them are in <a href="liner-notes.html#cloud-atlas">the liner notes</a>.</p>
  </section>
  """


def walked():
    """The six stories' names, written into the room's two 3D files between
    their cla:layers markers, so a name there is never typed by hand: each
    one's title, and what kind of writing it is and when it is set."""
    rows = [[x["title"], f'{x["form"]} · {x["when"].split(" · ")[0]}'] for x in DATA["layers"]["list"]]
    line = "  var LAYERS = " + json.dumps(rows, ensure_ascii=False) + ";"
    out = []
    for f in WALKED:
        if not f.is_file():
            room.refuse(f"{f.name} is missing: the room is walked into on both 3D streets.")
            continue
        js = f.read_text()
        m = LAYERS_JS.search(js)
        if not m:
            room.refuse(f"{f.name} has lost its cla:layers markers.")
            continue
        if "the-mountain-cabin.html" not in js:
            room.refuse(f"{f.name} no longer has the way on to David's cabin.")
        new = js[:m.start()] + m.group(1) + line + m.group(2) + js[m.end():]
        if f.name.startswith("cel-in-"):
            b = BOARDS_JS.search(new)
            if not b:
                room.refuse(f"{f.name} has lost its cla:boards markers, which carry the boards' words for a headset.")
            else:
                new = new[:b.start()] + b.group(1) + "  var BOARDS = " + json.dumps(boards(), ensure_ascii=False) + ";" + b.group(2) + new[b.end():]
        out.append((f, js, new))
    return out


def boards():
    """The words of each board lifted off the page, for a headset, which shows
    no lifted page: cel-in-cloud-atlas.js stands them as a plaque where each
    board stands, so on a screen the page's own board covers it. Out of the
    same data the page is built from, never typed into the 3D file."""
    L, O, A, F = DATA["layers"], DATA["ours"], DATA["atlas"], DATA["film"]
    stories = [f'{x["title"]}: {x["form"]}, {x["when"]}. {x["says"]}' for x in L["list"]]
    films = [f'{t["title"]} ({t["runtime"]})' for t in F["trailers"] + F["music"]]
    return {
        ".cla-card.cla-stories": yurt_rooms.headset_board("Six layers, going up", [L["intro"]] + stories),
        ".cla-card.cla-reading": yurt_rooms.headset_board("Why it belongs on this street", [O["intro"]] + O["points"]),
        ".cla-card.cla-atlas": yurt_rooms.headset_board("An atlas of clouds", [A["intro"]] + [f["says"] for f in A["facts"]]),
        ".cla-card.cla-film": yurt_rooms.headset_board("The film and its music", [F["intro"], "They play on the page itself, on the summit, which a headset reads to you."] + films),
    }


def main():
    if "--verify" in sys.argv:
        sys.exit(0 if room.verify() else 1)
    rooms_3d = walked()
    src_ = PAGE.read_text()
    out = swap(room, src_, "cloud-atlas", body(), "cloud-atlas.html")
    F = DATA["film"]
    want = len(F["trailers"]) + len(F["music"])
    got = len(re.findall(r'<button type="button" class="facade"', out))
    if got != want:
        room.refuse(f"cloud-atlas.html has {got} play buttons and the data has {want} films and pieces of music.")
    if len(re.findall(r"<blockquote", out)) != len(DATA["quotes"]):
        room.refuse("cloud-atlas.html has a quotation that is not one of the checked ones in `quotes`. No line of the novel goes on the page.")
    head = out[:out.index("<main")]
    if "data-embed-one" not in head:
        room.refuse("the page's <body> does not say data-embed-one, so a trailer and the music could play over each other.")
    if 'data-start="max"' not in head:
        room.refuse("cloud-atlas.html does not start at MAX GLITTER, Helen's standing call for her rooms.")
    if '<script src="love-embed.js" defer></script>' not in out:
        room.refuse("cloud-atlas.html does not load love-embed.js, so no button would ever play.")
    if re.search(r'<script src="(?!love\.js|love-embed\.js|quest\.js)', out):
        room.refuse("cloud-atlas.html loads a script of its own. The room keeps nothing and sends nothing.")
    if 'class="backlink" href="faery-yurt.html' not in out:
        room.refuse("cloud-atlas.html has no way back down to the yurt.")
    if 'href="cloud-atlas.html"' not in (ROOT / "faery-yurt.html").read_text():
        room.refuse("faery-yurt.html does not link to cloud-atlas.html; its map does that.")
    if 'href="cloud-atlas.html"' not in (ROOT / "the-mountain-cabin.html").read_text():
        room.refuse("the-mountain-cabin.html does not link back down to cloud-atlas.html (Helen's call, 2026-12-16).")
    room.unused()
    room.check_css(CSS, moving=("cla-art__drift", "cla-art__twinkle"))
    for sel, body_ in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if "cla-art__drift" in sel and re.search(r"\banimation(-name)?\s*:", body_) and 'data-intensity="max"' not in sel:
            room.refuse(f"love.css drifts the drawing's clouds outside MAX GLITTER ({sel.strip()!r}).")
    ok = not room.fail
    room.done("Cloud Atlas: its room written, every fact linked to where it was read, every picture credited, both quotations sourced, and no line of the novel on the page.")
    if ok and out != src_:
        PAGE.write_text(out)
    if ok:
        for f, was, now in rooms_3d:
            if now != was:
                f.write_text(now)


if __name__ == "__main__":
    main()
