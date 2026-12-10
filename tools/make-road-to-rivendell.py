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

EVERY PICTURE IS DRAWN BY CODE, AND NOBODY IS DRAWN. Helen, the same day, once
the room was up: "i need it much more like lord of the rings and more magical.
- far more detail". So the valley at the top, the road in its stages and the
Company's emblems are drawn by tools/rivendell_art.py from fixed seeds, the map
is drawn here as an old map is (sepia and red ink on vellum, every peak and
tree a small drawing, a little picture at each place), and every heading and
name is written again under itself in Tengwar by tengwar.js, run at build time.
This tool refuses a stage with no drawing and a drawing with no stage, an
emblem list that differs from the Company, a place whose little picture the map
cannot draw, a drawing with a colour written out in it, and the page without
data-start="max", which is Helen's standing call for her rooms. An emblem is a
thing somebody carries, never their face.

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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rivendell_art as art  # noqa: E402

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
# Drawn the way an old map is: sepia ink on vellum, red ink for the road and
# the great names, every mountain and tree a small drawing of itself, a compass
# in the sea and a little picture where each place stands (Helen, 2026-12-01:
# "much more like lord of the rings and more magical. - far more detail"). Those
# are the habits of hand-drawn maps, older than any one book; where things are
# is from what the books say, and no printed map was traced.

W, H = 1000, 760

COAST = [(250, -10), (236, 40), (262, 70), (300, 62), (318, 86), (284, 108), (238, 104), (196, 122), (170, 160),
         (150, 205), (128, 232), (150, 244), (186, 240), (150, 262), (120, 276), (112, 318), (128, 352), (160, 372),
         (196, 392), (222, 410), (238, 438), (254, 462), (262, 492), (270, 520), (250, 548), (218, 580), (204, 604),
         (232, 618), (276, 610), (318, 622), (360, 640), (404, 652), (446, 646), (474, 662), (506, 668), (548, 684),
         (584, 700), (596, 726), (570, 752), (540, 775)]
# Each range: its line, and how tall its peaks are drawn.
RANGES = [
    ([(160, 120), (150, 160), (146, 205)], 9, 14),
    ([(140, 285), (146, 325), (160, 362)], 9, 14),
    ([(532, 112), (526, 150), (540, 195), (552, 232), (544, 278), (534, 322), (530, 368), (520, 412), (506, 450)], 13, 21),
    ([(546, 130), (554, 180), (566, 226), (558, 270), (548, 316), (544, 360)], 10, 15),
    ([(566, 108), (620, 100), (680, 108), (735, 102), (770, 112)], 10, 15),
    ([(826, 148), (862, 142), (896, 152)], 8, 12),
    ([(396, 590), (440, 572), (486, 560), (530, 556), (576, 562), (622, 566), (650, 562)], 11, 17),
    ([(752, 482), (800, 474), (850, 478), (900, 484), (940, 478)], 10, 15),
    ([(738, 504), (732, 540), (738, 598), (734, 626), (752, 650), (800, 658), (850, 652), (896, 658)], 10, 15),
    ([(452, 110), (506, 106)], 9, 13),
]
# Each wood: its edge, what kind of tree stands in it, and the ink of its wash.
FORESTS = [
    ([(648, 140), (700, 128), (756, 138), (776, 190), (770, 250), (762, 320), (740, 380), (690, 404), (646, 388), (630, 330), (640, 260), (632, 190)], "fir", "pine"),
    ([(528, 408), (562, 400), (580, 428), (566, 458), (534, 456), (520, 432)], "oak", "pine"),
    ([(560, 350), (592, 346), (602, 370), (584, 386), (558, 378)], "oak", "leaf"),
    ([(326, 276), (352, 272), (360, 296), (338, 306), (322, 294)], "oak", "pine"),
    ([(486, 262), (512, 258), (522, 278), (502, 290), (484, 280)], "fir", "pine"),
    ([(378, 240), (398, 238), (402, 254), (384, 258)], "oak", "pine"),
    ([(694, 520), (712, 514), (718, 560), (714, 604), (700, 626), (692, 590)], "oak", "pine"),
    ([(222, 300), (246, 294), (254, 316), (236, 326), (220, 318)], "oak", "pine"),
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
    [(548, 350), (576, 366), (604, 366)],
    [(552, 392), (580, 404), (612, 410)],
    [(560, 566), (540, 600), (500, 630), (462, 648)],
    [(726, 578), (706, 574), (684, 566)],
    [(740, 640), (700, 656), (648, 660), (612, 674)],
]
LAKES = [(300, 186, 15, 10), (742, 190, 5, 11), (900, 300, 34, 26), (850, 606, 30, 15)]
# Downs and moors: a middle, how many bumps, how far they scatter.
HILLS = [(262, 250, 6, 20), (306, 290, 4, 14), (236, 262, 3, 10), (296, 166, 4, 14), (372, 186, 6, 18), (436, 240, 5, 14),
         (500, 196, 6, 20), (404, 302, 4, 16), (468, 424, 6, 22), (668, 474, 8, 16), (700, 430, 5, 22), (620, 452, 4, 14),
         (860, 220, 5, 22), (820, 400, 5, 26), (470, 610, 4, 16), (350, 346, 3, 14)]
MARSH = [(708, 464, 7, 14), (396, 256, 4, 9), (622, 322, 5, 10), (642, 514, 5, 11), (232, 420, 4, 10)]
# Roads other than the one the room is named for: the way north and south, the
# way on over the mountains and through the forest, and the road into the south.
ROADS = [
    [(366, 204), (370, 236), (372, 266), (388, 330), (408, 396), (450, 446), (500, 500), (540, 524), (568, 534), (620, 552), (664, 568)],
    [(538, 252), (566, 244), (604, 240), (640, 236), (700, 240), (770, 244)],
    [(686, 558), (704, 610), (712, 660), (718, 722)],
]
MORDOR = [(748, 498), (800, 488), (860, 492), (930, 492), (960, 560), (940, 640), (880, 646), (800, 648), (752, 636), (744, 580)]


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


SEA = COAST + [(-10, 775), (-10, -10)]


def offshore(d):
    """The coast again, d out to sea: the lines a map-maker rules along a shore."""
    out = []
    for i, (x, y) in enumerate(COAST):
        (xa, ya), (xb, yb) = COAST[max(0, i - 1)], COAST[min(len(COAST) - 1, i + 1)]
        dx, dy = xb - xa, yb - ya
        k = math.hypot(dx, dy) or 1
        nx, ny = dy / k, -dx / k
        if not inside(x + nx * 4, y + ny * 4, SEA):
            nx, ny = -nx, -ny
        out.append((x + nx * d, y + ny * d))
    return out


PEN, RED, VELLUM = "var(--rvd-pen)", "var(--rvd-red)", "var(--rvd-page)"


def symbol(kind, x, y):
    """The little picture that stands where a place is. (x, y) is the place."""
    def at(d):
        """A path written round (0, 0), moved to the place."""
        out, nums, i = [], 0, 0
        for tok in re.findall(r"[A-Za-z]|-?\d*\.?\d+", d):
            if tok.isalpha():
                out.append(tok)
                cmd, i = tok, 0
            else:
                v = float(tok)
                if cmd in "ML":
                    v += x if i % 2 == 0 else y
                elif cmd == "H":
                    v += x
                elif cmd == "V":
                    v += y
                elif cmd == "Q":
                    v += x if i % 2 == 0 else y
                out.append(f"{v:.1f}".rstrip("0").rstrip("."))
                i += 1
        return " ".join(out)
    line = f'fill="{VELLUM}" stroke="{PEN}" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round"'
    dark = f'fill="{PEN}" stroke="{PEN}" stroke-width="1.1" stroke-linejoin="round"'
    dot = f'<circle cx="{x}" cy="{y}" r="2.6" fill="{RED}" stroke="{PEN}" stroke-width=".8"/>'
    if kind == "dot":
        return dot
    if kind == "star":
        s, t = 10, 3
        d = f"M{x} {y - s} L{x + t} {y - t} L{x + s} {y} L{x + t} {y + t} L{x} {y + s} L{x - t} {y + t} L{x - s} {y} L{x - t} {y - t} Z"
        return f'<circle cx="{x}" cy="{y}" r="13" fill="none" stroke="{RED}" stroke-width=".8"/><path d="{d}" fill="{RED}" stroke="{PEN}" stroke-width=".7"/>'
    if kind == "tower":
        return f'<path d="{at("M-3.5 4 V-7 L0 -13 L3.5 -7 V4 Z")}" {line}/><path d="{at("M0 -4 V-1")}" stroke="{PEN}" stroke-width="1.2"/>'
    if kind == "keep":
        return f'<path d="{at("M-4 4 V-8 L-2 -6 L0 -14 L2 -6 L4 -8 V4 Z")}" {dark}/>'
    if kind == "ruin":
        return f'<path d="{at("M-6 4 Q0 -4 6 4 Z")}" {line}/><path d="{at("M-3 -1 V-6 L-1.5 -4 L0 -7 L1.5 -4 L3 -6 V-1")}" fill="none" stroke="{PEN}" stroke-width="1.1" stroke-linejoin="round"/>'
    if kind == "city":
        return f'<path d="{at("M-8 4 H8 V-1 H5 V-5 H2 V-11 L0 -14 L-2 -11 V-5 H-5 V-1 H-8 Z")}" {line}/><path d="{at("M-5 -1 H5 M-2 -5 H2")}" stroke="{PEN}" stroke-width=".8"/>'
    if kind == "town":
        return f'<path d="{at("M-7 4 V-1 L-4 -5 L-1 -1 V4 Z M0 4 V-2 L3.5 -7 L7 -2 V4 Z")}" {line}/>'
    if kind == "smial":
        return (f'<path d="{at("M-10 4 Q0 -12 10 4 Z")}" {line}/><circle cx="{x}" cy="{y + .5}" r="2.6" fill="{RED}" stroke="{PEN}" stroke-width=".8"/>'
                f'<path d="{at("M4 -4 V-8 H6 V-3")}" fill="none" stroke="{PEN}" stroke-width="1"/>')
    if kind == "hall":
        return f'<path d="{at("M-7 4 Q0 -2 7 4 Z")}" {line}/><path d="{at("M-5 1 V-3 L0 -9 L5 -3 V1 Z")}" fill="var(--rvd-leaf)" stroke="{PEN}" stroke-width="1.1" stroke-linejoin="round"/>'
    if kind == "lake":
        return (f'<path d="{at("M-7 1 V-3 L-4 -6 L-1 -3 V1 Z M0 1 V-3 L3 -6 L6 -3 V1 Z")}" {line}/>'
                f'<path d="{at("M-8 1 H8 M-6 1 V5 M-2 1 V5 M2 1 V5 M6 1 V5")}" fill="none" stroke="{PEN}" stroke-width="1"/>')
    if kind == "haven":
        return (f'<path d="{at("M-8 2 Q0 8 8 2 Q9 -1 7 -4")}" fill="none" stroke="{PEN}" stroke-width="1.2" stroke-linecap="round"/>'
                f'<path d="{at("M0 3 V-11 M0 -11 Q7 -6 0 -1")}" fill="{VELLUM}" stroke="{PEN}" stroke-width="1.1" stroke-linejoin="round"/>')
    if kind == "gate":
        return f'<path d="{at("M-6 4 V-3 Q0 -12 6 -3 V4 Z")}" {line}/><path d="{at("M-2.6 4 V-2 Q0 -7 2.6 -2 V4 Z")}" {dark}/>'
    if kind == "cave":
        return f'<path d="{at("M-9 4 Q-4 -9 0 -9 Q5 -9 9 4 Z")}" {line}/><path d="{at("M-2.4 4 V0 Q0 -4 2.4 0 V4 Z")}" {dark}/>'
    if kind == "mount":
        return (f'<path d="{at("M-13 5 L-2 -17 L2 -12 L5 -15 L14 5 Z")}" {line}/>'
                f'<path d="{at("M5 -15 L6 -8 M7 -11 L9 -3 M9 -6 L11 1")}" fill="none" stroke="{PEN}" stroke-width=".8"/>')
    if kind == "fire":
        return (f'<path d="{at("M-13 5 L-4 -13 L-1 -10 L2 -12 L5 -13 L14 5 Z")}" {line}/>'
                f'<path d="{at("M-3 -12 Q-1 -9 1 -11 Q3 -9 4 -12")}" fill="none" stroke="{RED}" stroke-width="1.4" stroke-linecap="round"/>'
                f'<path d="{at("M0 -15 Q-6 -20 0 -24 Q6 -28 0 -33 M3 -16 Q9 -20 5 -25")}" fill="none" stroke="{PEN}" stroke-width="1" stroke-linecap="round" opacity=".55"/>')
    return None


SYMBOLS = {"dot", "star", "tower", "keep", "ruin", "city", "town", "smial", "hall", "lake", "haven", "gate", "cave", "mount", "fire", "none"}


def chart_svg(data):
    r = random.Random(1954)
    o = []
    A = o.append
    A(f'<rect width="{W}" height="{H}" fill="{VELLUM}"/>')
    # The vellum's age: a few faint stains, and a darker edge.
    A('<g fill="var(--rvd-ember)" opacity=".06">' + "".join(
        f'<ellipse cx="{r.randint(0, W)}" cy="{r.randint(0, H)}" rx="{r.randint(24, 90)}" ry="{r.randint(16, 60)}"/>' for _ in range(22)) + "</g>")
    sea = smooth(COAST) + " L-10 775 L-10 -10 Z"
    A(f'<path fill="var(--rvd-water)" opacity=".4" d="{sea}"/>')
    for d, op in ((5, .5), (11, .34), (19, .2)):
        A(f'<path fill="none" stroke="{PEN}" stroke-width=".8" opacity="{op}" d="{smooth(offshore(d))}"/>')
    waves, tries = [], 0
    while len(waves) < 70 and tries < 3000:
        tries += 1
        x, y = r.uniform(14, 560), r.uniform(14, 746)
        if inside(x, y, SEA) and inside(x + 34, y, SEA) and inside(x + 34, y - 26, SEA) and inside(x + 34, y + 26, SEA) \
                and not (10 < x < 280 and 640 < y < 750) and not (30 < x < 150 and 480 < y < 620):
            waves.append(f"M{x:.0f} {y:.0f} q3 -4 6 0 q3 4 6 0 q3 -4 6 0")
    A(f'<path fill="none" stroke="{PEN}" stroke-width=".8" stroke-linecap="round" opacity=".45" d="{" ".join(waves)}"/>')
    A(f'<path fill="none" stroke="{PEN}" stroke-width="1.5" stroke-linejoin="round" d="{smooth(COAST)}"/>')
    # Two ships off the Havens.
    for sx, sy in ((76, 262), (44, 312)):
        A(f'<path d="M{sx - 10} {sy} Q{sx} {sy + 7} {sx + 10} {sy} Q{sx + 12} {sy - 4} {sx + 9} {sy - 7}" fill="none" stroke="{PEN}" stroke-width="1.2" stroke-linecap="round"/>'
          f'<path d="M{sx} {sy + 2} V{sy - 15} M{sx} {sy - 15} Q{sx + 9} {sy - 9} {sx} {sy - 3}" fill="{VELLUM}" stroke="{PEN}" stroke-width="1" stroke-linejoin="round"/>'
          f'<path d="M{sx - 16} {sy + 7} q4 -3 8 0 M{sx + 6} {sy + 8} q4 -3 8 0" fill="none" stroke="{PEN}" stroke-width=".8" opacity=".5"/>')
    # The compass, its north point in red.
    cx, cy = 92, 548
    rose = ""
    for i in range(8):
        a = i * math.pi / 4
        ln, wd = (40 if i % 2 == 0 else 22), (7 if i % 2 == 0 else 5)
        tip = (cx + math.sin(a) * ln, cy - math.cos(a) * ln)
        l = (cx + math.sin(a - math.pi / 2) * wd, cy - math.cos(a - math.pi / 2) * wd)
        rt = (cx + math.sin(a + math.pi / 2) * wd, cy - math.cos(a + math.pi / 2) * wd)
        fill = RED if i == 0 else PEN
        rose += (f'<path d="M{cx} {cy} L{l[0]:.1f} {l[1]:.1f} L{tip[0]:.1f} {tip[1]:.1f} Z" fill="{fill}" stroke="{PEN}" stroke-width=".7"/>'
                 f'<path d="M{cx} {cy} L{rt[0]:.1f} {rt[1]:.1f} L{tip[0]:.1f} {tip[1]:.1f} Z" fill="{VELLUM}" stroke="{PEN}" stroke-width=".7"/>')
    A(f'<circle cx="{cx}" cy="{cy}" r="28" fill="none" stroke="{PEN}" stroke-width=".8"/><circle cx="{cx}" cy="{cy}" r="31" fill="none" stroke="{PEN}" stroke-width=".5"/>'
      + rose + f'<circle cx="{cx}" cy="{cy}" r="3" fill="{VELLUM}" stroke="{PEN}" stroke-width=".8"/>')
    for cx_, cy_, rx, ry in LAKES:
        A(f'<ellipse cx="{cx_}" cy="{cy_}" rx="{rx}" ry="{ry}" fill="var(--rvd-water)" opacity=".5"/>'
          f'<ellipse cx="{cx_}" cy="{cy_}" rx="{rx}" ry="{ry}" fill="none" stroke="{PEN}" stroke-width="1.1"/>'
          + (f'<ellipse cx="{cx_}" cy="{cy_}" rx="{rx - 5}" ry="{ry - 4}" fill="none" stroke="{PEN}" stroke-width=".6" opacity=".45"/>' if rx > 12 else ""))
    A('<g fill="none" stroke="var(--rvd-water)" stroke-width="3.4" stroke-linecap="round" opacity=".6">'
      + "".join(f'<path d="{smooth(p)}"/>' for p in RIVERS) + "</g>")
    A(f'<g fill="none" stroke="{PEN}" stroke-width="1" stroke-linecap="round">'
      + "".join(f'<path d="{smooth(p)}"/>' for p in RIVERS) + "</g>")
    # The Black Land, in its walls: a shadow, ruled.
    A(f'<path d="{smooth(MORDOR + [MORDOR[0], MORDOR[1]])} Z" fill="{PEN}" opacity=".1"/>')
    rule = "".join(f"M{x:.0f} {y:.0f} l12 -5 " for x, y in ((r.uniform(752, 950), r.uniform(496, 644)) for _ in range(150)) if inside(x, y, MORDOR))
    A(f'<path d="{rule}" fill="none" stroke="{PEN}" stroke-width=".7" opacity=".4"/>')
    # Downs and marshes.
    bumps = ""
    for hx, hy, k, sp in HILLS:
        for _ in range(k):
            x, y, s = hx + r.uniform(-sp, sp), hy + r.uniform(-sp * .6, sp * .6), r.uniform(5, 8)
            bumps += f"M{x - s:.0f} {y:.0f} q{s:.0f} {-s * 1.3:.0f} {2 * s:.0f} 0 M{x + s * .3:.0f} {y - s * .5:.0f} l{s * .4:.0f} {s * .4:.0f} "
    A(f'<path d="{bumps}" fill="none" stroke="{PEN}" stroke-width=".9" stroke-linecap="round" opacity=".75"/>')
    reeds = ""
    for mx, my, k, sp in MARSH:
        for _ in range(k):
            x, y = mx + r.uniform(-sp, sp), my + r.uniform(-sp * .6, sp * .6)
            reeds += f"M{x - 5:.0f} {y:.0f} h10 M{x - 3:.0f} {y:.0f} v-4 M{x:.0f} {y:.0f} v-6 M{x + 3:.0f} {y:.0f} v-4 "
    A(f'<path d="{reeds}" fill="none" stroke="{PEN}" stroke-width=".8" stroke-linecap="round" opacity=".7"/>')
    # Roads: thin and dashed, under everything that stands up.
    A(f'<g fill="none" stroke="{PEN}" stroke-width=".9" stroke-dasharray="5 4" opacity=".6">' + "".join(f'<path d="{smooth(p)}"/>' for p in ROADS) + "</g>")
    # The woods, tree by tree, nearest last.
    for edge, kind, wash in FORESTS:
        A(f'<path d="{smooth(edge + [edge[0], edge[1]])} Z" fill="var(--rvd-{wash})" opacity="{".5" if wash == "leaf" else ".2"}"/>')
        xs, ys = [p[0] for p in edge], [p[1] for p in edge]
        want = max(6, int((max(xs) - min(xs)) * (max(ys) - min(ys)) / 105))
        trees, tries = [], 0
        while len(trees) < want and tries < want * 12:
            tries += 1
            x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
            if inside(x, y, edge):
                trees.append((y, x))
        trees.sort()
        d = ""
        for y, x in trees:
            if kind == "fir":
                d += f"M{x:.0f} {y:.0f} v-3 M{x - 3.4:.1f} {y - 3:.0f} L{x:.0f} {y - 12:.0f} L{x + 3.4:.1f} {y - 3:.0f} Z "
            else:
                d += f"M{x:.0f} {y:.0f} v-3 M{x - 3.6:.1f} {y - 3:.0f} a3.6 4.6 0 1 1 7.2 0 Z "
        fill = "var(--rvd-leaf)" if wash == "leaf" else VELLUM
        A(f'<path d="{d}" fill="{fill}" stroke="{PEN}" stroke-width=".8" stroke-linejoin="round"/>')
    # The mountains, each peak drawn and shaded on its east side, nearest last.
    peaks = []
    for line, lo, hi in RANGES:
        for x, y in along(line, 12):
            peaks.append((y + r.uniform(-4, 4), x + r.uniform(-4, 4), r.uniform(lo, hi)))
    peaks.sort()
    d_fill, d_shade = "", ""
    for y, x, h in peaks:
        ax = x + r.uniform(-1.5, 1.5)
        d_fill += f"M{x - h * .78:.1f} {y + h * .5:.1f} L{ax:.1f} {y - h * .75:.1f} L{x + h * .82:.1f} {y + h * .5:.1f} "
        for t in (.3, .55, .8):
            sx, sy = ax + (x + h * .82 - ax) * t, (y - h * .75) + h * 1.25 * t
            d_shade += f"M{sx:.1f} {sy:.1f} l{-h * .2:.1f} {h * .34 * (1 - t * .4):.1f} "
    A(f'<path d="{d_fill}" fill="{VELLUM}" stroke="{PEN}" stroke-width="1.1" stroke-linejoin="round" stroke-linecap="round"/>')
    A(f'<path d="{d_shade}" fill="none" stroke="{PEN}" stroke-width=".8" stroke-linecap="round" opacity=".8"/>')
    # The road the room is named for, in red.
    by = {p["name"]: p for p in data["places"]}
    road = [(by[n]["x"], by[n]["y"]) for n in data["road"]]
    A(f'<path fill="none" stroke="{RED}" stroke-width="2.8" stroke-dasharray="1.5 6.5" stroke-linecap="round" d="{smooth(road) if len(road) > 2 else ""}"/>')
    for p in data["places"]:
        got = symbol(p.get("sym", "dot"), p["x"], p["y"])
        if got:
            A(got)
    # The sheet's edge: a ruled double border with a red lozenge in each corner.
    A(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="none" stroke="var(--rvd-ember)" stroke-width="22" opacity=".1"/>')
    A(f'<rect x="8" y="8" width="{W - 16}" height="{H - 16}" fill="none" stroke="{PEN}" stroke-width="2.2"/>'
      f'<rect x="14" y="14" width="{W - 28}" height="{H - 28}" fill="none" stroke="{PEN}" stroke-width=".8"/>')
    ticks = "".join(f"M{x} 8 v6 M{x} {H - 8} v-6 " for x in range(40, W - 20, 32)) + "".join(f"M8 {y} h6 M{W - 8} {y} h-6 " for y in range(40, H - 20, 32))
    A(f'<path d="{ticks}" fill="none" stroke="{PEN}" stroke-width=".8"/>')
    for qx, qy in ((11, 11), (W - 11, 11), (11, H - 11), (W - 11, H - 11)):
        A(f'<path d="M{qx} {qy - 7} L{qx + 7} {qy} L{qx} {qy + 7} L{qx - 7} {qy} Z" fill="{RED}" stroke="{PEN}" stroke-width=".8"/>')
    # The title's scroll, in the corner of the sea.
    A(f'<path d="M30 664 H250 Q260 664 260 674 V728 Q260 738 250 738 H30 Q20 738 20 728 V674 Q20 664 30 664 Z" fill="{VELLUM}" stroke="{PEN}" stroke-width="1.4"/>'
      f'<path d="M26 670 H254 V732 H26 Z" fill="none" stroke="{PEN}" stroke-width=".6"/>'
      f'<path d="M20 690 Q11 690 11 701 Q11 712 20 712 M260 690 Q269 690 269 701 Q269 712 260 712" fill="none" stroke="{PEN}" stroke-width="1.2"/>')
    return "\n        ".join(o)


AT = {"n", "s", "e", "w", "ne", "nw", "se", "sw"}


def chart(data, title_tw):
    names = []
    for p in data["places"]:
        cls = "rvd-chart__name rvd-chart__name--" + p["at"] + (" rvd-chart__name--end" if p.get("star") else "")
        names.append(f'<span class="{cls}" style="left:{p["x"] / W * 100:.2f}%;top:{p["y"] / H * 100:.2f}%"><span>{esc(p["name"])}</span></span>')
    for l in data["lands"]:
        kind = {"water": "water", "range": "range"}.get(l.get("kind"), "land")
        names.append(f'<span class="rvd-chart__name rvd-chart__name--{kind}" style="left:{l["x"] / W * 100:.2f}%;top:{l["y"] / H * 100:.2f}%"><span>{esc(l["name"])}</span></span>')
    names.append(f'<span class="rvd-chart__name rvd-chart__name--title" style="left:14.00%;top:{688 / H * 100:.2f}%"><span>{esc(data["chart_title"])}</span></span>')
    names.append(f'<span class="rvd-chart__name rvd-chart__name--tw" style="left:14.00%;top:{716 / H * 100:.2f}%"><span>{title_tw}</span></span>')
    names.append(f'<span class="rvd-chart__name rvd-chart__name--north" style="left:9.20%;top:{500 / H * 100:.2f}%"><span>N</span></span>')
    return f'''    <div class="rvd-chart" role="group" tabindex="0" aria-label="The map, as a drawing: sepia ink on old vellum, with the road in red. On a small screen it scrolls sideways. Every place on it is in words underneath.">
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


# ── the valley, the road in stages, the Company ─────────────────────────────

def vale():
    return f'''    <svg class="rvd-vale" viewBox="0 0 720 440" role="img" aria-label="{esc(art.VALE_SAYS)}">
      {art.vale()}
    </svg>
    <svg class="rvd-defs" width="0" height="0" aria-hidden="true" focusable="false"><symbol id="rvd-vine" viewBox="0 0 400 24">{art.rule()}</symbol></svg>'''


def road(data, tw):
    items = []
    for st in data["stages"]:
        items.append(f'''      <li class="rvd-stage">
        <svg class="rvd-stage__pic" viewBox="0 0 320 200" role="img" aria-label="{esc(st["says"])}">{art.stage(st["key"])}</svg>
        <h3 class="rvd-stage__name">{esc(st["name"])}</h3>
        <p class="rvd-tw" aria-hidden="true">{tw[st["name"]]}</p>
        <p>{esc(st["about"])}</p>
      </li>''')
    return '    <ol class="rvd-road">\n' + "\n".join(items) + "\n    </ol>"


def company(data, tw):
    items = []
    for c in data["company"]:
        items.append(f'''      <li class="rvd-walker">
        <svg class="rvd-walker__mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">{art.emblem(c["key"])}</svg>
        <h3 class="rvd-walker__name">{esc(c["name"])}</h3>
        <p class="rvd-tw" aria-hidden="true">{tw[c["name"]]}</p>
        <p class="rvd-walker__kind">{esc(c["kind"])}</p>
        <p>{esc(c["about"])}</p>
      </li>''')
    return '    <ul class="rvd-company">\n' + "\n".join(items) + "\n    </ul>"


def tries(data):
    return ('      <p class="rvd-desk__try" data-tw-tries><span class="rvd-desk__label">Or try one of these</span> '
            + " ".join(f'<button type="button" class="rvd-try" data-tw-try="{esc(w)}">{esc(w)}</button>' for w in data["try"]) + "</p>")


HEAD = re.compile(r'(<h2 id="[^"]+">)([^<]+)(</h2>)(\n[ \t]*<p class="rvd-tw rvd-tw--head" aria-hidden="true">[^<]*</p>)?')


def headings(src, write):
    """Every heading of the room, written again under itself in Tengwar: an
    ornament, hidden from a screen reader, which has just read the heading."""
    a, b = src.index("<main"), src.index("</main>")

    def one(m):
        words = html.unescape(m.group(2)).strip()
        return f'{m.group(1)}{m.group(2)}{m.group(3)}\n    <p class="rvd-tw rvd-tw--head" aria-hidden="true">{write(words)}</p>'
    return src[:a] + HEAD.sub(one, src[a:b]) + src[b:]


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
        if p.get("sym", "dot") not in SYMBOLS:
            refuse(f"{p['name']}: the map has no little picture called {p.get('sym')!r}")
        if p.get("at") not in AT:
            refuse(f"{p['name']}: its name has to stand on one side of it (n, s, e, w, ne, nw, se, sw)")
    keys = [st["key"] for st in data["stages"]]
    for k in keys:
        if k not in art.STAGES:
            refuse(f"the road's stage {k!r} has no drawing in tools/rivendell_art.py")
    for k in art.STAGES:
        if k not in keys:
            refuse(f"tools/rivendell_art.py draws a stage, {k!r}, the road does not have")
    for st in data["stages"]:
        if not st.get("says", "").strip() or not st.get("about", "").strip():
            refuse(f"the stage {st['name']}: a drawing says what it shows in words, and a stage says what happens there")
    marks = [c["key"] for c in data["company"]]
    if sorted(marks) != sorted(art.EMBLEMS):
        refuse("the Company and the emblems drawn in tools/rivendell_art.py are not the same list")
    for x in data["stages"] + data["company"]:
        if "“" in x["about"] or '"' in x["about"]:
            refuse(f"{x['name']}: said in our own words, with no quotation")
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


def check_art():
    code = (Path(__file__).resolve().parent / "rivendell_art.py").read_text() + Path(__file__).read_text().split("# ── the chart")[1].split("def places(")[0]
    if re.search(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|\brgba?\(|\bhsla?\(", code):
        refuse("a drawing has a colour written out in it. Every picture in this room is drawn in the room's own declared inks, by name.")
    if "<text" in code or "<image" in code:
        refuse("a drawing carries a word or a picture file. Words are real text laid over a drawing, and every picture is drawn.")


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
    if 'data-start="max"' not in src[:400]:
        refuse('the page no longer says data-start="max" on <html>. Helen\'s rooms start at MAX GLITTER, her standing call, with the dial to turn it down.')
    if src.count('class="rvd-vale"') != 1:
        refuse("the valley drawing at the top of the page has gone, or is there twice")
    if "#rvd-vine" not in src:
        refuse("the vine between the sections has lost its drawing")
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
    check_art()
    if problems:
        return stop()
    write_letters(data)
    words = list(data["checks"])
    extra = (["hello friend", data["chart_title"], "The Road to Rivendell"] + [st["name"] for st in data["stages"]]
             + [c["name"] for c in data["company"]])
    src = PAGE.read_text()
    heads = [html.unescape(m.group(2)).strip() for m in HEAD.finditer(src[src.index("<main"):src.index("</main>")])]
    got, raw = run_writer(data, words + extra + heads)
    if got is None:
        return stop()
    for w, g in zip(words, got):
        if g != data["checks"][w]:
            refuse(f"tengwar.js writes “{w}” as [{g}] and the data expects [{data['checks'][w]}]. If the way of writing was changed on purpose, change the data's checks with it.")
    tw = dict(zip(words + extra + heads, raw))
    src = swap(src, "rvd:vale", vale())
    src = swap(src, "rvd:title", f'      <p class="rvd-tw rvd-tw--title" aria-hidden="true">{tw["The Road to Rivendell"]}</p>')
    src = swap(src, "rvd:road", road(data, tw))
    src = swap(src, "rvd:company", company(data, tw))
    src = swap(src, "rvd:try", tries(data))
    src = headings(src, lambda w: tw[w])
    src = swap(src, "rvd:chart", chart(data, tw[data["chart_title"]]))
    src = swap(src, "rvd:places", places(data))
    src = swap(src, "rvd:leaf", f'      <p class="rvd-leaf" data-tw-leaf aria-hidden="true">{tw["hello friend"]}</p>')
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
    print(f"the road to rivendell: the valley, the road's stages and the Company's emblems drawn, every heading written in Tengwar, "
          f"the map drawn with every place on it in words, the letters written into tengwar.js and "
          f"checked on {len(words)} words, the trailers and the records written, each saying how long it runs; "
          f"the desk keeps and sends nothing, and no line of the books is printed")
    return 0


def stop():
    print("REFUSING:\n  " + "\n  ".join(problems), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
