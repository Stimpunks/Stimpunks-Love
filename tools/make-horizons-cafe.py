#!/usr/bin/env python3
"""Horizons Cafe, an annexe off David Gray-Hammond's mountain cabin.

Helen Edgar's ask, 2026-12-16: "create an annexe to david's mountain cabin with
a cafe space and coffee shop for him to share everything on here
https://horizons.neurohubcommunity.org/", with posters about everything on
offer, tables and armchairs, plants, real photographs of snowy mountains from
Wikimedia Commons, tables like an event, wall display boards, on Cel Street and
Paper Street, linked from her yurt too, and called Horizons Cafe. Its data is
data/horizons-cafe.json; the pictures' rules are tools/yurt_rooms.py's.

It writes horizons-cafe.html between its horizons-cafe markers.

WHAT IT HOLDS, each a refusal:

  * NO PRICE IS ON THE PAGE AND NOTHING IS SOLD ON IT. Horizons' own pages
    disagreed about its launch prices on the day they were read, and prices
    change; the room sends people to Horizons for them. A pound, dollar or
    euro sign beside a figure is refused, and so is a link to a checkout.
  * EVERY LINK OUT GOES TO HORIZONS OR TO A PLACE HORIZONS ITSELF GIVES
    (`HOSTS`), and every line on a display board links the Horizons page it was
    read on (`SOURCES`).
  * EVERY OFFER ON A POSTER IS ON A TABLE OR A BOARD TOO, so a poster is never
    the only thing said about it.
  * THE VIEW IS REAL. Every window is a photograph from Wikimedia Commons, on a
    free licence, credited under itself, with no camera data: never a picture
    made by AI. Horizons' own three pictures are hung as Horizons' own and say
    so under themselves.
  * THE ROOM SAYS WHAT IT WILL NOT PRETEND: that nothing is sold here, that
    Horizons is not medical advice, that the mountains are the Dolomites and
    the cabin is a drawing, that Stimpunks does not run Horizons, and that
    David has not seen it yet.
  * IT LINKS BACK TO THE CABIN AND DOWN TO THE YURT, AND BOTH LINK TO IT.
  * NOTHING MOVES, and the page has no script of its own.
  * IT IS WALKED INTO ON BOTH 3D STREETS, off the cabin, and the cabin's own
    3D files each keep a door into it.

Never hand-edit between the markers.
"""
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import imgsize  # noqa: E402
import yurt_rooms  # noqa: E402
from yurt_rooms import ROOT, esc, swap  # noqa: E402

DATA = yurt_rooms.load("horizons-cafe.json")
PAGE = ROOT / "horizons-cafe.html"
CSS = (ROOT / "love.css").read_text()
room = yurt_rooms.Room("Horizons Cafe", "hzc-", DATA)

HORIZONS = "horizons.neurohubcommunity.org"
# Horizons, and the places Horizons' own pages send people.
HOSTS = {HORIZONS, "wellbeing.neurohubcommunity.org", "phoenix.neurohubcommunity.org", "zine.neurohubcommunity.org",
         "connect.neurohubcommunity.org", "www.autistic-identity.online", "restoryingautism.co.uk",
         "www.thewiderexistence.co.uk", "insighttimer.com", "mybook.to", "doi.org", "morerealms.com",
         "autisticrealms.com", "ko-fi.com"}
MAIL = "mailto:enquiries@neurohubcommunity.org"
PRICE = re.compile(r"[£$€]\s*\d|\b\d+(\.\d\d)?\s*(pounds|dollars|euros|a month|a year)\b", re.I)
INKS = ("pine", "coffee", "board")
seen = set()


def out(url, where):
    """A link that leaves the street: to Horizons or a place Horizons gives."""
    if url == MAIL:
        return url
    u = urlparse(url)
    if u.scheme != "https" or u.netloc not in HOSTS:
        room.refuse(f"{where}: {url!r} is not Horizons or a place Horizons' own pages give.")
    if "stripe" in url or "checkout" in url:
        room.refuse(f"{where}: {url!r} is a checkout. Nothing is sold from this page.")
    seen.add(url)
    return url


def said(where, texts):
    room.words(where, texts)
    for t in texts:
        m = PRICE.search(t or "")
        if m:
            room.refuse(f"{where}: {m.group(0)!r} is a price. Horizons has the prices; this room prints none.")


def src(url, where):
    if urlparse(url).netloc != HORIZONS:
        room.refuse(f"{where}: {url!r} is not a page on Horizons, where this room's facts were read.")
    return f' <a class="hzc-src" href="{esc(url)}">Read on Horizons</a>'


def facts(lines, where):
    got = []
    for f in lines:
        if not f.get("says"):
            room.refuse(f"{where}: a line with no words.")
            continue
        said(where, [f["says"]])
        got.append(f'<li>{esc(f["says"])}{src(f.get("source", ""), where)}</li>')
    return "\n      ".join(got)


def own(key):
    """One of Horizons' own pictures, hung as Horizons' own."""
    ph = DATA["own"].get(key)
    if not ph or not (ROOT / ph["file"]).is_file():
        room.refuse(f"Horizons' own picture {key!r} is asked for and is not there.")
        return ""
    if room.jpeg_exif(ROOT / ph["file"]):
        room.refuse(f"{ph['file']} still carries camera data.")
    if not ph.get("shows") or not ph.get("of"):
        room.refuse(f"Horizons' own picture {key!r} does not say what it shows or what it is for.")
    return (f'<figure class="hzc-own"><img class="hzc-ownimg" src="{esc(ph["file"])}" {imgsize.attrs(ROOT / ph["file"])} '
            f'alt="{esc(ph["shows"])}" loading="lazy" decoding="async">'
            f'<figcaption class="hzc-credit">NeuroHub Horizons&rsquo; own picture for {esc(ph["of"])}, hung here at Helen Edgar&rsquo;s ask; resized.</figcaption></figure>')


# ── The drawing ──────────────────────────────────────────────────────────────
def window(x, w, n):
    """One window: sky, a range with snow on its tops, a snowfield with a few
    pines, and a timber frame. Drawn; the real mountains are the photographs."""
    y0, y1 = 42, 232
    h = y1 - y0
    tops = [(.2, .34), (.5, .16), (.82, .3)] if n % 2 == 0 else [(.16, .22), (.46, .36), (.76, .14)]
    pts = [(0, .58)]
    for i, (tx, ty) in enumerate(tops):
        pts += [(tx, ty), ((tx + (tops[i + 1][0] if i < 2 else 1.0)) / 2, .54)]
    pts.append((1, .5))
    rock = f"M{x} {y1} " + " ".join(f"L{x + a * w:.0f} {y0 + b * h:.0f}" for a, b in pts) + f" L{x + w} {y1} Z"
    o = [f'<rect class="hzc-art__sky" x="{x}" y="{y0}" width="{w}" height="{h}"/>', f'<path class="hzc-art__rock" d="{rock}"/>']
    for tx, ty in tops:
        sx, sy = x + tx * w, y0 + ty * h
        o.append(f'<path class="hzc-art__snow" d="M{sx:.0f} {sy:.0f} L{sx + .075 * w:.0f} {sy + .17 * h:.0f} L{sx + .035 * w:.0f} {sy + .13 * h:.0f} '
                 f'L{sx:.0f} {sy + .2 * h:.0f} L{sx - .035 * w:.0f} {sy + .13 * h:.0f} L{sx - .075 * w:.0f} {sy + .17 * h:.0f} Z"/>')
    o.append(f'<path class="hzc-art__snow" d="M{x} {y1} V{y0 + .76 * h:.0f} Q{x + .3 * w:.0f} {y0 + .64 * h:.0f} {x + .56 * w:.0f} {y0 + .76 * h:.0f} '
             f'T{x + w} {y0 + .72 * h:.0f} V{y1} Z"/>')
    for k in range(4):
        px, py = x + (.1 + k * .23 + (n % 2) * .06) * w, y0 + (.8 + (k % 2) * .06) * h
        o.append(f'<path class="hzc-art__pine" d="M{px:.0f} {py - 22:.0f} L{px + 9:.0f} {py:.0f} H{px - 9:.0f} Z"/>')
    o.append(f'<rect class="hzc-art__frame" x="{x}" y="{y0}" width="{w}" height="{h}"/>')
    o.append(f'<path class="hzc-art__frame" d="M{x + w / 2} {y0} V{y1} M{x} {y0 + h * .36:.0f} H{x + w}"/>')
    o.append(f'<rect class="hzc-art__sill" x="{x - 10}" y="{y1}" width="{w + 20}" height="9"/>')
    return "".join(o)


def poster(x, y, ink):
    return (f'<rect class="hzc-art__poster hzc-art__poster--{ink}" x="{x}" y="{y}" width="34" height="48" rx="2"/>'
            f'<path class="hzc-art__type" d="M{x + 6} {y + 12} H{x + 28} M{x + 6} {y + 21} H{x + 23} M{x + 6} {y + 34} H{x + 28} M{x + 6} {y + 40} H{x + 19}"/>')


def pot(x, y, s=1.0):
    return f'<path class="hzc-art__pot" d="M{x - 15 * s:.0f} {y - 24 * s:.0f} H{x + 15 * s:.0f} L{x + 11 * s:.0f} {y:.0f} H{x - 11 * s:.0f} Z"/>'


def leafy(x, y, s=1.0):
    """A plant with round leaves on long stalks, in a terracotta pot."""
    o = [pot(x, y, s)]
    for dx, dy, r in ((-26, -54, 11), (-10, -74, 12), (12, -70, 12), (28, -50, 11), (0, -48, 10), (-34, -32, 9), (34, -30, 9)):
        o.append(f'<path class="hzc-art__stalk" d="M{x:.0f} {y - 24 * s:.0f} L{x + dx * s:.0f} {y + dy * s:.0f}"/>'
                 f'<circle class="hzc-art__leaf" cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" r="{r * s:.0f}"/>')
    return "".join(o)


def tall(x, y, s=1.0):
    """A plant of tall pointed leaves, in a terracotta pot."""
    o = [pot(x, y, s)]
    for dx, hh in ((-12, 78), (-4, 104), (5, 92), (13, 70), (0, 60)):
        o.append(f'<path class="hzc-art__leaf" d="M{x + dx * .4 * s:.0f} {y - 24 * s:.0f} Q{x + dx * s - 9 * s:.0f} {y - (24 + hh * .5) * s:.0f} {x + dx * 1.5 * s:.0f} {y - (24 + hh) * s:.0f} '
                 f'Q{x + dx * s + 9 * s:.0f} {y - (24 + hh * .5) * s:.0f} {x + dx * .4 * s + 4:.0f} {y - 24 * s:.0f} Z"/>')
    return "".join(o)


def hanging(x, s=1.0):
    """A plant hung from the ceiling, trailing."""
    o = [f'<path class="hzc-art__stalk" d="M{x} 0 V{20 * s:.0f}"/>', f'<path class="hzc-art__pot" d="M{x - 14 * s:.0f} {18 * s:.0f} H{x + 14 * s:.0f} L{x + 9 * s:.0f} {36 * s:.0f} H{x - 9 * s:.0f} Z"/>']
    for dx, ln in ((-16, 50), (-6, 74), (6, 60), (16, 44)):
        ex, ey = x + dx * 1.5 * s, (22 + ln) * s
        o.append(f'<path class="hzc-art__stalk" d="M{x + dx * .5 * s:.0f} {20 * s:.0f} Q{x + dx * 2 * s:.0f} {(20 + ln * .5) * s:.0f} {ex:.0f} {ey:.0f}"/>')
        for t in (.45, .72, 1.0):
            o.append(f'<circle class="hzc-art__leaf" cx="{x + dx * (.5 + t) * s:.0f}" cy="{(20 + ln * t) * s:.0f}" r="{5 * s:.0f}"/>')
    return "".join(o)


def armchair(x, y, kind):
    """A deep armchair seen from the front, with a cushion."""
    c = f"hzc-art__chair hzc-art__chair--{kind}"
    return (f'<rect class="hzc-art__leg" x="{x + 6}" y="{y - 8}" width="7" height="10"/><rect class="hzc-art__leg" x="{x + 83}" y="{y - 8}" width="7" height="10"/>'
            f'<rect class="{c}" x="{x + 8}" y="{y - 86}" width="80" height="70" rx="22"/>'
            f'<rect class="{c}" x="{x - 6}" y="{y - 52}" width="26" height="46" rx="11"/><rect class="{c}" x="{x + 76}" y="{y - 52}" width="26" height="46" rx="11"/>'
            f'<rect class="hzc-art__seat" x="{x + 16}" y="{y - 36}" width="64" height="24" rx="9"/>'
            f'<rect class="hzc-art__cushion" x="{x + 30}" y="{y - 64}" width="36" height="30" rx="8"/>')


def cup(x, y):
    return (f'<path class="hzc-art__cup" d="M{x - 8} {y - 12} H{x + 8} L{x + 6} {y} H{x - 6} Z"/><path class="hzc-art__handle" d="M{x + 8} {y - 10} q7 4 -1 8"/>'
            f'<path class="hzc-art__steam" d="M{x - 3} {y - 16} q-4 -6 0 -11 M{x + 3} {y - 16} q4 -6 0 -11"/>')


def art():
    """The annexe, drawn from the side in the room's declared inks, by class:
    three windows full of snowy peaks, posters between them, the counter and
    its coffee machine, armchairs round a low table, an event table under its
    cloth with leaflets and books standing on it, and plants everywhere. No
    word in it, and nobody."""
    W, H = 1200, 400
    o = [f'<svg class="hzc-art" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of a bright cafe built onto a log cabin: three big windows, each full of snowy mountain peaks and pine trees; small posters on the wall between them; a counter with a coffee machine and cups at the left; two deep armchairs with cushions either side of a low table with two steaming cups; a long table under a brown cloth with leaflets and books standing on it; and plants everywhere, in terracotta pots on the floor and hanging from the ceiling.">',
         f'<rect class="hzc-art__wall" width="{W}" height="300"/>', f'<rect class="hzc-art__floor" y="300" width="{W}" height="100"/>',
         f'<path class="hzc-art__board" d="M0 300 H{W}"/>']
    for i in range(1, 8):
        o.append(f'<path class="hzc-art__plank" d="M{i * 150} 300 L{i * 150 + (i - 4) * 26} 400"/>')
    for n, x in enumerate((70, 455, 840)):
        o.append(window(x, 290, n))
    for x, ink in ((382, "pine"), (420, "coffee"), (767, "board"), (805, "pine"), (1148, "coffee")):
        o.append(poster(x, 70, ink))
    for x, ink in ((382, "board"), (420, "pine"), (767, "coffee"), (805, "board")):
        o.append(poster(x, 132, ink))
    for x, s in ((215, 1.0), (600, 1.15), (985, 1.0)):
        o.append(hanging(x, s))
    # the counter, its machine and its cups
    o.append('<rect class="hzc-art__counter" x="18" y="262" width="190" height="96"/><rect class="hzc-art__top" x="10" y="254" width="206" height="10" rx="3"/>')
    o.append('<rect class="hzc-art__machine" x="40" y="204" width="70" height="50" rx="6"/><rect class="hzc-art__top" x="52" y="214" width="46" height="8" rx="2"/>'
             '<path class="hzc-art__handle" d="M62 232 v10 M88 232 v10"/>')
    o.append(cup(140, 254) + cup(168, 254) + cup(75, 254))
    o.append(leafy(196, 254, .55))
    # two armchairs and the low table between them
    o.append(tall(262, 362, 1.0))
    o.append(armchair(300, 368, "a"))
    o.append('<rect class="hzc-art__leg" x="452" y="336" width="6" height="32"/><ellipse class="hzc-art__leg" cx="455" cy="334" rx="40" ry="8"/>')
    o.append(cup(442, 328) + cup(470, 328))
    o.append(armchair(506, 368, "b"))
    o.append(leafy(640, 368, 1.0))
    # the event table: a cloth to the floor, leaflets and books standing on it
    o.append('<rect class="hzc-art__top" x="690" y="288" width="290" height="10" rx="3"/><path class="hzc-art__cloth" d="M696 298 H974 L984 372 H686 Z"/>')
    for x, ink in ((712, "pine"), (752, "coffee"), (792, "board")):
        o.append(f'<rect class="hzc-art__poster hzc-art__poster--{ink}" x="{x}" y="250" width="28" height="38" rx="2"/><path class="hzc-art__type" d="M{x + 5} 260 H{x + 23} M{x + 5} 268 H{x + 18}"/>')
    o.append('<rect class="hzc-art__book" x="838" y="278" width="50" height="10"/><rect class="hzc-art__book hzc-art__book--2" x="842" y="268" width="44" height="10"/><rect class="hzc-art__book" x="846" y="258" width="38" height="10"/>')
    o.append(leafy(934, 288, .5) + cup(906, 288))
    # an armchair by the last window, and the biggest plants
    o.append(armchair(1020, 368, "a"))
    o.append(tall(1150, 366, 1.25) + leafy(1005, 372, .7))
    o.append("</svg>")
    return "".join(o)


def dial(words):
    return f"""
  <section class="hzc-dialbox">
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
    r, A, V, P, B, T, S, Wy = (DATA[k] for k in ("room", "about", "windows", "posters", "boards", "tables", "sit", "ways"))
    nl = "\n      "
    said("the room", [DATA["intro"], r["eyebrow"], r["note"], r["back"], r["dial"], r["credits"], A["intro"], V["intro"], P["intro"],
                      B["intro"], T["intro"], S["name"], S["intro"], Wy["name"]] + S["points"])
    plates = []
    for p in V["plates"]:
        said(p["name"], [p["name"], p["says"]])
        wide = " hzc-plate--wide" if DATA["pictures"].get(p["picture"], {}).get("big") else ""
        plates.append(f'<li class="hzc-plate{wide}"><h3 class="hzc-plate__name">{esc(p["name"])}</h3>{room.picture(p["picture"])}<p class="hzc-plate__says">{esc(p["says"])}</p></li>')
    posters, poster_links = [], set()
    for p in P["list"]:
        for k in ("id", "kind", "name", "says", "href", "ink"):
            if not p.get(k):
                room.refuse(f"poster {p.get('name')!r}: no {k}.")
        if p.get("ink") not in INKS:
            room.refuse(f"poster {p.get('name')!r}: its ink {p.get('ink')!r} is not one of {INKS}.")
        said(p["name"], [p["name"], p["says"], p["kind"]])
        poster_links.add(p["href"])
        posters.append(f'<li class="hzc-poster hzc-poster--{esc(p["ink"])}"><a class="hzc-poster__go" href="{esc(out(p["href"], p["name"]))}">'
                       f'<span class="hzc-poster__kind">{esc(p["kind"])}</span><span class="hzc-poster__name">{esc(p["name"])}</span>'
                       f'<span class="hzc-poster__says">{esc(p["says"])}</span></a></li>')
    boards, elsewhere = [], set()
    for b in B["list"]:
        said(b["name"], [b["name"], b["go"]["label"]])
        elsewhere.add(b["go"]["href"])
        boards.append(f'<li class="hzc-board" id="board-{esc(b["id"])}"><h3 class="hzc-board__name">{esc(b["name"])}</h3>'
                      f'<ul class="hzc-board__lines">\n      {facts(b["lines"], b["name"])}\n      </ul>'
                      f'<p class="hzc-board__go"><a href="{esc(out(b["go"]["href"], b["name"]))}">{esc(b["go"]["label"])} &rarr;</a></p></li>')
    tables = []
    for t in T["list"]:
        said(t["name"], [t["name"], t["says"]])
        pics = "".join(own(k) for k in t.get("own", [])) + "".join(room.picture(k) for k in t.get("pictures", []))
        if not pics:
            room.refuse(f"{t['name']}: a table with no picture on it. Every table has something to look at.")
        leaves = []
        for x in t["leaflets"]:
            said(t["name"], [x["name"], x["says"]])
            elsewhere.add(x["href"])
            leaves.append(f'<li class="hzc-leaflet"><a href="{esc(out(x["href"], t["name"]))}">{esc(x["name"])}</a> <span class="hzc-leaflet__says">{esc(x["says"])}</span></li>')
        tables.append(f'<li class="hzc-table" id="{esc(t["id"])}"><h3 class="hzc-table__name">{esc(t["name"])}</h3><div class="hzc-table__top">'
                      f'<p class="hzc-table__says">{esc(t["says"])}</p><div class="hzc-table__pics">{pics}</div>'
                      f'<ul class="hzc-leaflets">\n      {nl.join(leaves)}\n      </ul></div></li>')
    for p in P["list"]:
        base = p["href"].split("#")[0]
        if not any(e.split("#")[0] == base for e in elsewhere) and urlparse(base).netloc != HORIZONS:
            room.refuse(f"poster {p['name']!r} is the only thing in the room about {p['href']}. Put it on a table or a board too.")
    pretend = []
    for p in DATA["pretend"]:
        said("what the room will not pretend", [p["says"]])
        pretend.append(f'<li>{esc(p["says"])}{src(p["source"], "what the room will not pretend") if p.get("source") else ""}</li>')
    told = " ".join(p["says"] for p in DATA["pretend"])
    for need, why in (("Nothing is sold", "that nothing is sold on the page"), ("not medical advice", "that Horizons is not medical advice"),
                      ("Dolomites", "that the mountains are the Dolomites and the cabin a drawing"), ("does not run Horizons", "that Stimpunks does not run Horizons"),
                      ("David has not seen", "that David has not seen the room yet")):
        if need not in told:
            room.refuse(f"the room no longer says {why}.")
    ways = []
    for w in Wy["list"]:
        said("the ways out", [w["label"], w["says"]])
        href = w["href"] if not w["href"].startswith("http") else out(w["href"], "the ways out")
        if not w["href"].startswith("http") and not (ROOT / w["href"].split("#")[0]).is_file():
            room.refuse(f"the ways out: {w['href']} is not a page on the street.")
        ways.append(f'<li><a href="{esc(href)}">{esc(w["label"])} &rarr;</a> <span class="hzc-way__says">{esc(w["says"])}</span></li>')
    if [w["href"].split("#")[0] for w in Wy["list"]][1:] != ["the-mountain-cabin.html", "faery-yurt.html"]:
        room.refuse("the ways out no longer go back to the cabin and down to the yurt.")
    return f"""
  <div class="hzc-top">
    <a class="backlink" href="the-mountain-cabin.html">&larr; {esc(r['back'])}</a>
    <p class="hzc-top__note">{esc(r['note'])}</p>
  </div>
  <header class="hzc-head">
    <p class="hzc-eyebrow">{esc(r['eyebrow'])}</p>
    <h1>Horizons Cafe</h1>
    <p class="hzc-lede">{esc(DATA['intro'])}</p>
    {art()}
  </header>

  <section class="hzc-card hzc-wall" aria-labelledby="the-poster-wall">
    <h2 id="the-poster-wall">The poster wall</h2>
    <p>{esc(P['intro'])}</p>
    <ul class="hzc-posters">
      {nl.join(posters)}
    </ul>
  </section>

  <section class="hzc-card hzc-about" aria-labelledby="what-horizons-is">
    <h2 id="what-horizons-is">What Horizons is</h2>
    <p>{esc(A['intro'])}</p>
    <ul class="hzc-facts">
      {facts(A['facts'], "what Horizons is")}
    </ul>
  </section>

  <section class="hzc-card hzc-views" aria-labelledby="through-the-windows">
    <h2 id="through-the-windows">Through the windows</h2>
    <p>{esc(V['intro'])}</p>
    <ul class="hzc-plates">
      {nl.join(plates)}
    </ul>
  </section>

  <section class="hzc-card hzc-display" aria-labelledby="the-display-boards">
    <h2 id="the-display-boards">The display boards</h2>
    <p>{esc(B['intro'])}</p>
    <ul class="hzc-boards">
      {nl.join(boards)}
    </ul>
  </section>

  <section class="hzc-card hzc-stall" aria-labelledby="the-tables">
    <h2 id="the-tables">The tables</h2>
    <p>{esc(T['intro'])}</p>
    <ul class="hzc-tables">
      {nl.join(tables)}
    </ul>
  </section>

  <section class="hzc-card hzc-sit" aria-labelledby="sit-down-a-while">
    <h2 id="sit-down-a-while">{esc(S['name'])}</h2>
    <p>{esc(S['intro'])}</p>
    <ul class="hzc-points">
      {nl.join(f"<li>{esc(t)}</li>" for t in S['points'])}
    </ul>
    {room.pictures(S['pictures'])}
  </section>

  <section class="hzc-card hzc-pretend" aria-labelledby="will-not-pretend">
    <h2 id="will-not-pretend">What this room will not pretend</h2>
    <ul>
      {nl.join(pretend)}
    </ul>
  </section>

  <section class="hzc-card hzc-ways" aria-labelledby="the-ways-out">
    <h2 id="the-ways-out">{esc(Wy['name'])}</h2>
    <ul class="hzc-waylist">
      {nl.join(ways)}
    </ul>
  </section>
{dial(r['dial'])}
  <section class="hzc-card hzc-credits" aria-labelledby="hzc-credits">
    <h2 id="hzc-credits">Whose all this is</h2>
    <p>{esc(r['credits'])} Every photograph&rsquo;s maker and licence is under it, and all of them are in <a href="liner-notes.html#horizons-cafe">the liner notes</a>.</p>
  </section>
  """


def main():
    src_ = PAGE.read_text()
    new = swap(room, src_, "horizons-cafe", body(), "horizons-cafe.html")
    if re.search(r'<script src="(?!love\.js|quest\.js)', new):
        room.refuse("horizons-cafe.html loads a script of its own. The room keeps nothing and sends nothing.")
    if "<blockquote" in new:
        room.refuse("horizons-cafe.html has a quotation, and this room has none that was checked.")
    if 'class="backlink" href="the-mountain-cabin.html"' not in new:
        room.refuse("horizons-cafe.html has no way back into the cabin.")
    for page, why in (("the-mountain-cabin.html", "one line near its cable car does that"), ("faery-yurt.html", "its map does that")):
        if 'href="horizons-cafe.html"' not in (ROOT / page).read_text():
            room.refuse(f"{page} does not link to horizons-cafe.html; {why}.")
    for f in ("cel-in-horizons-cafe.js", "walk-horizons-cafe.js"):
        if not (ROOT / f).is_file():
            room.refuse(f"{f} is missing: the room is walked into on both 3D streets.")
        elif "the-mountain-cabin.html" not in (ROOT / f).read_text():
            room.refuse(f"{f} no longer opens off David's cabin.")
    for f in ("cel-in-the-mountain-cabin.js", "walk-the-mountain-cabin.js"):
        if "horizons-cafe.html" not in (ROOT / f).read_text():
            room.refuse(f"{f} has lost its door into Horizons Cafe.")
    room.unused()
    room.check_css(CSS)
    for sel, body_ in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if "hzc-" in sel and re.search(r"\b(animation|transition)(-name)?\s*:", body_):
            room.refuse(f"love.css moves something in Horizons Cafe ({sel.strip()!r}). Nothing in this room moves.")
    ok = not room.fail
    room.done("Horizons Cafe: its room written, every poster, board and leaflet linked to Horizons or a place Horizons gives, every photograph credited, and no price on the page.")
    if ok and new != src_:
        PAGE.write_text(new)


if __name__ == "__main__":
    main()
