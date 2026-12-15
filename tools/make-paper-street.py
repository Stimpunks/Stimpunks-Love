#!/usr/bin/env python3
"""Paper Street: draw the toy theatre's front, and hold the page to what it says.

Ryan's ask, 2026-10-30: a sandbox game on the web, walking down the street and
into the rooms with your avatars, chimeras and pets, built a little at a time,
the street first. paper-street.js stands the street up; this tool draws the
picture over the page's name and refuses the page anything it says it does not
do.

THE STREET IS READ, NOT COPIED. paper-street.js asks for index.html when the
page opens and takes the parts below out of it, so Paper Street can never be a
second street that drifts from the first. That only holds while the front page
has those parts, and nothing at runtime would say so out loud: a page with no
row of doors would stand nothing up and look like a broken game. So this tool
reads index.html for every part the script reads, and refuses if one has gone.

WHAT IT REFUSES IN paper-street.js:
  · storage of any kind written, and love-familiar written: familiar.js is the
    one file that keeps a familiar, and this page keeps nothing.
  · any request but index.html and a GET of /cb/avatars, and /cb/avatars asked
    anywhere but the Bring my avatar press.
  · a timer: nothing moves by itself, so nothing waits on a clock. Movement is
    requestAnimationFrame, and only while a key or button is held or a glide is
    on its way to a door; a game controller is read each frame only while one
    is connected, because a browser has no event for a stick.
  · a skew or a raw matrix. Rotation is allowed since 2026-10-31 (Ryan's
    call): the street is real 3D and the browser does the seeing. Nothing moves
    by itself, which is the rule the old refusal stood for.
  · markup written from a string.
AND IN love.css's section for the room: a keyframe, an animation or a
transition, because the street stands still until you walk.
AND THE PAGE must keep data-familiar="walks", which love.js and familiar.js
read so the familiar is not put on the page twice.
"""
import random
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "paper-street.html"
JS = ROOT / "paper-street.js"
CSS = ROOT / "love.css"
INDEX = ROOT / "index.html"

problems = []


def html_text(s):
    import html as _h
    return _h.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def refuse(msg):
    problems.append(msg)


# ── The front page has every part the script reads ─────────────────────────
index = INDEX.read_text()
row = re.search(r'<ul class="doors">(.*?)</ul>', index, re.S)
if not row or not re.search(r'<li><a class="door door--[^"]+" href="[^"]+"', row.group(1)):
    refuse("index.html has no <ul class=\"doors\"> of <li><a class=\"door\"> links, and Paper Street stands up exactly that.")
for cls in ("noticeboard", "brasstacks", "postercol", "gardengate", "signpost", "roadout", "liftdown"):
    if not re.search(rf'<a class="{cls}" href=', index):
        refuse(f"index.html has lost its a.{cls}, which paper-street.js stands up as a flat.")
if '<div class="openground">' not in index:
    refuse("index.html has lost its div.openground, the fence Paper Street stands up after the last door.")

js = JS.read_text()
code = re.sub(r"/\*.*?\*/", "", js, flags=re.S)
code = re.sub(r"(?m)^\s*//.*$", "", code)
for selector in ("ul.doors", ":scope > li > a.door", "a.signpost", "a.liftdown", "a.noticeboard",
                 "a.brasstacks", "a.postercol", "a.gardengate", "div.openground", "a.roadout"):
    if selector not in code:
        refuse(f"paper-street.js no longer reads {selector!r}; change this tool's list with it, on purpose.")

# ── What paper-street.js promises ───────────────────────────────────────────
if re.search(r"localStorage\.(setItem|removeItem|clear)|sessionStorage|indexedDB|document\.cookie", code):
    refuse("paper-street.js writes to storage. The page keeps nothing; familiar.js alone keeps a familiar.")
for m in re.finditer(r"fetch\(\s*([^,)]+)", code):
    if m.group(1).strip() not in ("'index.html'", "'/cb/avatars'"):
        refuse(f"paper-street.js fetches {m.group(1).strip()}; it reads the front page and, on a press, your avatars, and nothing else.")
if re.search(r"XMLHttpRequest|sendBeacon|EventSource|WebSocket", code):
    refuse("paper-street.js sends something some other way than fetch.")
if re.search(r"method:\s*'(POST|PUT|DELETE|PATCH)'", code):
    refuse("paper-street.js writes to the server. It only reads.")
avatars = code.find("'/cb/avatars'")
press = code.rfind("addEventListener('click'", 0, avatars)
if avatars != -1 and (press == -1 or code.find("data-ps-bring") > press):
    refuse("paper-street.js asks /cb/avatars outside the Bring my avatar press.")
if re.search(r"\bsetInterval\b", code):
    refuse("paper-street.js keeps a timer running. Nothing on the street moves by itself.")
# ROTATION IS ALLOWED SINCE 2026-10-31 (Ryan's call): the street is real 3D,
# and the browser does the seeing. What the old refusal stood for is the rule
# below it, which still holds: nothing moves by itself.
if re.search(r"skew|matrix", code):
    refuse("paper-street.js skews something or writes a raw matrix. A world is placed and turned, never sheared.")
if re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", code):
    refuse("paper-street.js writes markup from a string. It copies the front page's own elements and builds the rest.")

if "screen(" not in code or "iframe" not in code:
    refuse("paper-street.js has lost screen(), the one way a room's page goes up inside its scene.")

# ── The rooms you can walk into, each its own file ───────────────────────────
# A ROOM'S FILE IS walk-<the room's page>.js AND IS THAT ROOM'S WORLD. It is held
# to Paper Street's promises (nothing kept, sent, fetched or timed, nothing
# rotated, no markup from a string), it may not build a frame of its own (its
# page goes up through Paper Street's screen(), so every room's page arrives the
# same honest way), it draws only in colours love.css declares, by name, and its
# classes are styled in its own room's section and nowhere else.
# ONE PLAYER AT A TIME, KEPT IN THE LIFT (Helen, 2026-12-15: "Yes, one at a time"). A page that
# says data-embed-one on its <body> plays one thing at a time; a copy lifted off it stands in
# this street's page, whose <body> says nothing, so the lift writes the attribute on the copy
# with its page's address, and love-embed.js reads it there (oneScope).
if "dress.setAttribute('data-embed-one', d.location.pathname)" not in js:
    refuse("paper-street.js's lift no longer writes data-embed-one on a copy lifted off a page that asks for it, so two films of "
           "one room could play over each other here while the room's own page plays one at a time.")
_embed = (ROOT / "love-embed.js").read_text()
if "function oneScope(" not in _embed or "closest('[data-embed-one]')" not in _embed:
    refuse("love-embed.js no longer reads data-embed-one off the copy a player stands in (oneScope), so a room's "
           "lifted parts would play over each other on the 3D streets.")

CSS_SRC = CSS.read_text()
SECTIONS = [(m.start(), m.group(0)) for m in re.finditer(r"/\* §\d+ ── [^\n]*", CSS_SRC)]
ROOT_DECL = set(re.findall(r"(--[\w-]+)\s*:", re.sub(r"/\*.*?\*/", " ",
                CSS_SRC[CSS_SRC.index(":root {"):CSS_SRC.index("\n}", CSS_SRC.index(":root {"))], flags=re.S)))


def section_with(selector):
    for i, (at, head) in enumerate(SECTIONS):
        end = SECTIONS[i + 1][0] if i + 1 < len(SECTIONS) else len(CSS_SRC)
        body = CSS_SRC[at:end]
        if re.search(rf"(^|[\s,}}]){re.escape(selector)}[\s{{:.,\[]", re.sub(r"/\*.*?\*/", "", body, flags=re.S)):
            return head, body
    return None, None


rooms = {}
froms = {}
for f in sorted(ROOT.glob("walk-*.js")):
    page = f.name[len("walk-"):-3] + ".html"
    src = f.read_text()
    mod = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    mod = re.sub(r"(?m)^\s*//.*$", "", mod)
    who = f.name
    if not (ROOT / page).exists():
        refuse(f"{who} walks into {page}, which is not a page on the street.")
        continue
    if f"window.lovePaperRooms['{page}']" not in mod:
        refuse(f"{who} does not register itself as window.lovePaperRooms['{page}'].")
    if re.search(r"localStorage|sessionStorage|indexedDB|document\.cookie", mod):
        refuse(f"{who} touches storage. A room on Paper Street keeps nothing.")
    if re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|EventSource|WebSocket|\bimport\(", mod):
        refuse(f"{who} asks the network for something. Its page arrives through screen(), and that is all.")
    if re.search(r"\bsetInterval\b|\bsetTimeout\b|requestAnimationFrame", mod):
        refuse(f"{who} keeps a clock. Nothing in a room moves by itself; Paper Street moves you.")
    if re.search(r"skew|matrix|perspective|transform|rotate", mod):
        refuse(f"{who} transforms something itself. A thing is placed and turned by Paper Street's kit (its turn), never by a room's own transform.")
    if re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write", mod):
        refuse(f"{who} writes markup from a string.")
    if re.search(r"createElement\(\s*['\"]iframe", mod) or "<iframe" in mod:
        refuse(f"{who} builds a frame of its own. The room's page goes up through kit.screen().")
    if "kit.screen(kit.page" not in mod:
        refuse(f"{who} never hangs its own page. Every room on Paper Street has its page inside it.")
    if re.search(r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(", mod):
        refuse(f"{who} has a literal colour. A room draws in the inks its section declares, by name.")
    for v in sorted(set(re.findall(r"var\((--[\w-]+)\)", mod)) | set(re.findall(r"'(--[\w-]+)'", mod))):
        if v not in ROOT_DECL:
            refuse(f"{who} draws in {v}, which love.css's :root does not declare.")
    body_cls = re.search(r'<body[^>]*class="([^"]+)"', (ROOT / page).read_text())
    prefix = re.search(r"prefix:\s*'([a-z0-9-]+)'", mod)
    if not prefix:
        refuse(f"{who} names no prefix for its classes.")
    elif body_cls:
        head, body = section_with("." + body_cls.group(1).split()[0])
        if not head:
            refuse(f"{who}: no section of love.css styles {page}'s body class.")
        else:
            for c in sorted(set(re.findall(r"'(" + re.escape(prefix.group(1)) + r"[a-z0-9-]*)'", mod))):
                if not re.search(rf"\.{re.escape(c)}\b", re.sub(r"/\*.*?\*/", "", body, flags=re.S)):
                    refuse(f"{who} dresses things in .{c}, which {head.split('──')[0].strip(' /*')} (the room's own section) does not style.")
    # A room that names another page names it as that page names itself, and
    # links to a page that is there: the sentence-in-another-room problem.
    for other, name in re.findall(r"\{\s*page:\s*'([a-z0-9-]+\.html)',\s*name:\s*'([^']+)'\s*\}", mod):
        if not (ROOT / other).exists():
            refuse(f"{who} has a way into {other}, which is not a page on the street.")
            continue
        t = re.search(r"<title>(.*?)</title>", (ROOT / other).read_text(), re.S)
        if not t or not html_text(t.group(1)).startswith(name):
            refuse(f"{who} calls {other} {name!r}, which is not what that page calls itself.")
    # A thing a room lifts off its page has to be on its page, or it stands in
    # the room as an empty frame and nothing anywhere says why.
    page_src = (ROOT / page).read_text()
    for sel in re.findall(r"kit\.lift\(\s*\w+\s*,\s*'([^']+)'", mod):
        want = re.findall(r"\.([\w-]+)", sel)
        if not want or not re.fullmatch(r"(\.[\w-]+)+", sel):
            refuse(f"{who} lifts {sel!r}; a room lifts by classes only (.a.b), so this tool can find them.")
            continue
        found = any(set(want) <= set(c.split()) for c in re.findall(r'class="([^"]*)"', page_src))
        if not found:
            refuse(f"{who} lifts {sel} off {page}, which has nothing wearing those classes.")
    # A room's own script, run against what it lifted, is only ever one the
    # room's own page loads: never somebody else's script let into Paper Street.
    for src in re.findall(r"kit\.wire\(\s*\w+\s*,\s*'([^']+)'", mod):
        if f'<script src="{src}"' not in page_src:
            refuse(f"{who} runs {src} against its lifts, and {page} does not load {src} itself.")
    rooms[page] = f.name
    up = re.search(r"\bfrom:\s*'([a-z0-9-]+\.html)'", mod)
    if up:
        froms[page] = up.group(1)

# ── The areas' signs, read off their own pages ──────────────────────────────
# The campgrounds' pitches, the Outskirts' turnings, the caverns' levels and
# Nature's Contribution's arms are written into their rooms here between ps:
# markers, never by hand, so a pitch on the board is a post in the field on
# the next run, with its own name on it, and walks you in.
def board_of(page, li, no_cls, raising_cls, what):
    src = (ROOT / page).read_text()
    out = []
    for m in re.finditer(r'<li class="' + li + r'( [^"]*)?">(.*?)</li>\s*(?=<li class=|</ul>|</ol>)', src, re.S):
        mods, body = m.group(1) or "", m.group(2)
        no = re.search(r'<span class="' + no_cls + r'"[^>]*>([^<]+)</span>', body)
        h3 = re.search(r"<h3>(.*?)</h3>", body, re.S)
        if not no or not h3:
            refuse(f"a {what} on {page} has no number or no name, and Paper Street letters both.")
            continue
        a = re.search(r'<a href="([^"]+)">(.*?)</a>', h3.group(1), re.S)
        name = html.unescape(re.sub(r"<[^>]+>", "", a.group(2) if a else h3.group(1)).strip())
        out.append({"no": html.unescape(no.group(1)).strip(), "name": name, "page": a.group(1) if a else None,
                    "state": "summit" if "--summit" in mods else "raising" if (raising_cls in mods or not a) else ""})
    if not out:
        refuse(f"{page} has no {what}s Paper Street can read.")
    return out

def write_list(room_file, marker, var, items):
    f = ROOT / room_file
    src = f.read_text()
    if f"// ps:{marker}:begin" not in src:
        refuse(f"{room_file} has lost its ps:{marker} markers.")
        return
    new = re.sub(r"(// ps:" + marker + r":begin\n)(\s*).*?(\n\s*// ps:" + marker + r":end)",
                 lambda m: m.group(1) + m.group(2) + "var " + var + " = " + json.dumps(items, ensure_ascii=False) + ";" + m.group(3), src, flags=re.S)
    if new != src:
        f.write_text(new)

AREAS = [
    ("walk-campgrounds.js", "pitches", "PITCHES", ("campgrounds.html", "pitch", "pitch__no", "pitch--raising", "pitch")),
    ("walk-the-outskirts.js", "turnings", "TURNINGS", ("the-outskirts.html", "turning", "turning__no", "turning--raising", "turning")),
    ("walk-arlesglad-caverns.js", "levels", "LEVELS", ("arlesglad-caverns.html", "cav-stop", "cav-stop__key", "cav-stop--raising", "level")),
    ("walk-natures-contribution.js", "arms", "ARMS", ("natures-contribution.html", "ncx-arm", "ncx-arm__no", "ncx-arm--raising", "fingerpost arm")),
]
for room_file, marker, var, args in AREAS:
    if (ROOT / room_file).exists():
        write_list(room_file, marker, var, board_of(*args))

# ── Rooms behind rooms ──────────────────────────────────────────────────────
# A room that opens off another names it (from:), and the room it names has a
# way into it, or the way out goes back into a room with no way back in. It is
# the same room Cel Street says it opens off, so the two streets agree about
# where every room is.
for page, up in froms.items():
    if up not in rooms:
        refuse(f"walk-{page[:-5]}.js opens off {up}, which Paper Street cannot walk into.")
        continue
    if not re.search(r"['\"]" + re.escape(page) + r"['\"]", (ROOT / rooms[up]).read_text()):
        refuse(f"walk-{page[:-5]}.js opens off {up}, and {rooms[up]} has no way into it (a kit.door, or the page in a list its tool writes).")
for page in rooms:
    cel = ROOT / ("cel-in-" + page[:-5] + ".js")
    if not cel.exists():
        continue
    c_up = re.search(r"\bfrom:\s*'([a-z0-9-]+\.html)'", cel.read_text())
    if c_up and froms.get(page) != c_up.group(1):
        refuse(f"walk-{page[:-5]}.js should open off {c_up.group(1)}, as Cel Street's room does (from: '{c_up.group(1)}').")
    if not c_up and page in froms:
        refuse(f"walk-{page[:-5]}.js opens off {froms[page]}, and Cel Street's room opens off the street; make them agree.")

# ── The page ────────────────────────────────────────────────────────────────
page = PAGE.read_text()
if not re.search(r'<body[^>]*\bdata-familiar="walks"', page):
    refuse("paper-street.html's <body> has lost data-familiar=\"walks\", and the familiar would be put on the page twice.")
for f, why in (("love.js", "love.js's familiar()"), ("familiar.js", "familiar.js's allowed()")):
    if 'data-familiar' not in (ROOT / f).read_text():
        refuse(f"{why} no longer reads data-familiar, so a familiar would rest on the page as well as walk on it.")

sec = re.search(r"/\* §(\d+) ── ROOM: Paper Street.*?(?=/\* §\d+ )", CSS.read_text(), re.S)
if not sec:
    refuse("love.css has no section for Paper Street.")
elif re.search(r"@keyframes|animation\s*:|animation-name|transition\s*:", re.sub(r"/\*.*?\*/", "", sec.group(0), flags=re.S)):
    refuse(f"love.css §{sec.group(1)} animates something. The street stands still until you walk.")


# ── The toy theatre's front ─────────────────────────────────────────────────
# A toy theatre's front, which is how Paper Street is shown on its page and its
# card: flats down both sides of a road, further back the further down it.
# Fixed seed, so it is the same picture every build.
def arch():
    hor, cx, f, eye, road = 176, 600, 520, 150, 230

    def at(x, y, z):
        s = f / z
        return cx + x * s, hor + (eye - y) * s, s

    def quad(pts, fill):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts) + " Z"
        return f'<path d="{d}" fill="var({fill})"/>'

    out = ['<svg class="ps-arch" viewBox="0 0 1200 420" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false">',
           f'<rect width="1200" height="{hor}" fill="var(--ps-sky)"/>',
           f'<rect y="{hor}" width="1200" height="{420 - hor}" fill="var(--ps-pave)"/>']
    rnd = random.Random(7)
    for _ in range(38):
        out.append(f'<circle cx="{rnd.uniform(90, 1110):.0f}" cy="{rnd.uniform(50, hor - 20):.0f}" '
                   f'r="{rnd.choice([1.4, 1.8, 2.4])}" fill="var(--ps-bill)"/>')
    out.append(quad([at(-road, 0, 180), at(road, 0, 180), at(road, 0, 40000), at(-road, 0, 40000)], "--ps-road"))
    for z in range(300, 8000, 260):
        out.append(quad([at(-5, 0, z), at(5, 0, z), at(5, 0, z + 110), at(-5, 0, z + 110)], "--ps-line"))
    # The flats in the street's own inks, the ones its doors are painted in.
    inks = ["--hot", "--cyan", "--yellow", "--green", "--violet", "--orange", "--pink", "--cyan"]
    flats = []
    for i in range(9):
        side = -1 if i % 2 == 0 else 1
        flats.append((520 + i * 330, side * (road + 34 + 135), inks[i % len(inks)]))
    for z, x, ink in sorted(flats, reverse=True):
        tx, ty, s = at(x - 135, 290, z)
        bx, by, _ = at(x + 135, 0, z)
        w, h, t, sw = bx - tx, by - ty, (by - ty) * 0.06, max(1.0, 3 * s)
        out.append(f'<path d="M{tx + w * .06:.1f} {by:.1f} L{tx + w * .94:.1f} {by:.1f} L{tx + w * .86:.1f} {by + t:.1f} '
                   f'L{tx + w * .14:.1f} {by + t:.1f} Z" fill="var(--ps-tab)"/>')
        out.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{6 * s:.1f}" '
                   f'fill="var({ink})" stroke="#fff" stroke-width="{sw:.1f}"/>')
        out.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{w:.1f}" height="{h * .12:.1f}" fill="var(--ps-bill)" '
                   f'stroke="#fff" stroke-width="{sw:.1f}"/>')
        out.append(f'<rect x="{tx + w * .1:.1f}" y="{ty + h * .22:.1f}" width="{w * .62:.1f}" height="{h * .08:.1f}" '
                   f'fill="var(--ps-print)" opacity=".55"/>')
    out.append('<path fill-rule="evenodd" d="M0 0 H1200 V420 H0 Z M64 420 V120 Q64 46 150 46 H1050 Q1136 46 1136 120 V420 Z" '
               'fill="var(--ps-bill)"/>')
    out.append('<path d="M64 420 V120 Q64 46 150 46 H1050 Q1136 46 1136 120 V420" fill="none" stroke="var(--ps-print)" stroke-width="3"/>')
    scallops, x = "M150 46", 150
    while x < 1050:
        scallops += f" Q{x + 25} 86 {x + 50} 46"
        x += 50
    out.append(f'<path d="{scallops} Z" fill="var(--ps-bill)" stroke="var(--ps-print)" stroke-width="2"/>')
    out.append('<path d="M22 20 H1178" stroke="var(--ps-print)" stroke-width="2"/>')
    out.append("</svg>")
    return "".join(out)


if problems:
    for p in problems:
        print("REFUSING  " + p)
    sys.exit(1)

# The list of rooms you can walk into, into paper-street.js.
listed = "  var ROOMS = {" + ", ".join(f"'{p}': '{f}'" for p, f in rooms.items()) + "};"
# Each room's name, for the teleporter: its page's title, so jumping to a room
# needs no request.
def room_name(rpage):
    t = re.search(r"<title>(.*?)</title>", (ROOT / rpage).read_text(), re.S)
    return html.unescape(t.group(1)).split(" \u2014 ")[0].strip() if t else rpage
listed += "\n  var NAMES = " + json.dumps({p: room_name(p) for p in rooms}, ensure_ascii=False) + ";"
listed += "\n  var FROM = " + json.dumps(dict(sorted(froms.items())), ensure_ascii=False) + ";"
if problems:
    for p in problems:
        print("REFUSING  " + p)
    sys.exit(1)
js_new = re.sub(r"(  // walk:rooms:begin\n).*?(\n  // walk:rooms:end)", lambda m: m.group(1) + listed + m.group(2), js, flags=re.S)
if "// walk:rooms:begin" not in js:
    print("REFUSING  paper-street.js has no walk:rooms markers for the rooms you can walk into.")
    sys.exit(1)
if js_new != js:
    JS.write_text(js_new)
    print("paper-street.js: rooms you can walk into: " + (", ".join(rooms) or "none"))

new = re.sub(r"(<!-- ps:arch:begin -->).*?(<!-- ps:arch:end -->)",
             lambda m: m.group(1) + "\n    " + arch() + "\n    " + m.group(2), page, flags=re.S)
if new == page and "<!-- ps:arch:begin -->" not in page:
    print("REFUSING  paper-street.html has no ps:arch markers for the theatre's front.")
    sys.exit(1)
if new != page:
    PAGE.write_text(new)
    print("paper-street.html: the theatre's front drawn again.")
print("Paper Street reads the front page's doors, keeps nothing, sends nothing but a GET of your "
      "avatars on a press, and moves only when you walk.")
