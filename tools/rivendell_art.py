"""The drawings of The Road to Rivendell, for tools/make-road-to-rivendell.py.

Helen Edgar, 2026-12-01, once the room was up: "i need it much more like lord of
the rings and more magical. - far more detail". So the room's pictures are drawn
here, by code, from fixed seeds: the valley at the top of the page, the stages of
the road, and the Company's emblems. (The map is drawn in the tool itself, from
the data's places.)

EVERY DRAWING IS OURS. Middle-earth is J. R. R. Tolkien's; these are our own
pictures of what the books plainly describe (a hidden valley with a river and a
house in it, a round door in a hill, a hill with a ruin on it, a ford), in the
room's own declared inks by name, and none is copied from the books' pictures,
from the films' designs or from anybody's painting. NOBODY IS DRAWN: no hobbit,
wizard, elf or rider. An emblem is a thing somebody carries, never their face.

Only shapes are made here: no word, no letter, no colour written out. A class on
a shape (rvd-vale__star, rvd-vale__run, rvd-vale__mist) is what love.css §153
moves at MAX GLITTER and nowhere else.
"""
import math
import random


def n(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def pts(points):
    return " ".join(f"{n(x)},{n(y)}" for x, y in points)


def poly(points, **kw):
    return f'<polygon points="{pts(points)}"{attrs(kw)}/>'


def attrs(kw):
    return "".join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in kw.items())


def ink(name):
    return f"var(--rvd-{name})"


def inside(x, y, shape):
    c = False
    for i in range(len(shape)):
        (x1, y1), (x2, y2) = shape[i], shape[(i + 1) % len(shape)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def smooth(points, close=False):
    d = f"M{n(points[0][0])} {n(points[0][1])}"
    for i in range(1, len(points) - 1):
        mx, my = (points[i][0] + points[i + 1][0]) / 2, (points[i][1] + points[i + 1][1]) / 2
        d += f" Q{n(points[i][0])} {n(points[i][1])} {n(mx)} {n(my)}"
    d += f" L{n(points[-1][0])} {n(points[-1][1])}"
    return d + (" Z" if close else "")


# ── pieces the pictures share ────────────────────────────────────────────────

def sparkle(x, y, s):
    """A four-pointed star."""
    t = s * 0.26
    return (f"M{n(x)} {n(y - s)} L{n(x + t)} {n(y - t)} L{n(x + s)} {n(y)} L{n(x + t)} {n(y + t)} "
            f"L{n(x)} {n(y + s)} L{n(x - t)} {n(y + t)} L{n(x - s)} {n(y)} L{n(x - t)} {n(y - t)} Z")


def pine(x, y, h):
    """A fir, as three tiers on a foot at (x, y)."""
    w = h * 0.36
    d = ""
    for i, (top, bot, k) in enumerate(((1.0, 0.56, 0.55), (0.74, 0.28, 0.8), (0.48, 0.0, 1.0))):
        d += f"M{n(x)} {n(y - h * top)} L{n(x + w * k)} {n(y - h * bot)} L{n(x - w * k)} {n(y - h * bot)} Z "
    return d


def canopy(r, x, y, s, inks=("leaf", "ember")):
    """A broadleaf tree in autumn: a pale trunk and a cloud of leaves."""
    out = [f'<path d="M{n(x)} {n(y)} C{n(x - s * .1)} {n(y - s * .5)} {n(x + s * .12)} {n(y - s * .8)} {n(x)} {n(y - s * 1.1)} '
           f'M{n(x)} {n(y - s * .62)} L{n(x - s * .34)} {n(y - s * 1.0)} M{n(x + .5)} {n(y - s * .76)} L{n(x + s * .3)} {n(y - s * 1.08)}" '
           f'fill="none" stroke="{ink("stone")}" stroke-width="{n(max(.8, s * .09))}" stroke-linecap="round" opacity=".7"/>']
    for i in range(9):
        a, d = r.uniform(0, math.tau), r.uniform(0, s * .55)
        cx, cy = x + math.cos(a) * d, y - s * 1.15 + math.sin(a) * d * .7
        out.append(f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="{n(s * r.uniform(.24, .4))}" ry="{n(s * r.uniform(.18, .3))}" '
                   f'fill="{ink(inks[i % len(inks)])}" opacity="{n(r.uniform(.72, .95))}"/>')
    return "".join(out)


def arch(x, y, w, h):
    """A pointed arch standing on (x, y), w wide and h tall."""
    return (f"M{n(x)} {n(y)} V{n(y - h * .52)} Q{n(x + w * .06)} {n(y - h * .86)} {n(x + w / 2)} {n(y - h)} "
            f"Q{n(x + w * .94)} {n(y - h * .86)} {n(x + w)} {n(y - h * .52)} V{n(y)} Z ")


def tent(x1, x2, y, h, lift=0):
    """A roof with hollow sides and a point."""
    cx, w = (x1 + x2) / 2, x2 - x1
    return (f"M{n(x1 - 2)} {n(y)} Q{n(x1 + w * .34)} {n(y - h * .2)} {n(cx)} {n(y - h)} "
            f"Q{n(x2 - w * .34)} {n(y - h * .2)} {n(x2 + 2)} {n(y)} Z ")


def hut(x, y, s=1.0):
    """A small far house among the trees: a hollow roof, a lit arch, a lamp's glow."""
    return (f'<circle cx="{n(x)}" cy="{n(y - 5 * s)}" r="{n(8 * s)}" fill="{ink("star")}" opacity=".2" filter="url(#rvd-glow)"/>'
            f'<path d="M{n(x - 6 * s)} {n(y)} V{n(y - 9 * s)} H{n(x + 6 * s)} V{n(y)} Z" fill="{ink("rock")}" stroke="{ink("stone")}" stroke-width=".7"/>'
            f'<path d="{tent(x - 7 * s, x + 7 * s, y - 9 * s, 10 * s, 1)}" fill="{ink("deep")}" stroke="{ink("stone")}" stroke-width=".7" stroke-linejoin="round"/>'
            f'<path d="{arch(x - 2 * s, y, 4 * s, 7 * s)}" fill="{ink("star")}"/>')


def fall(x1, y1, x2, y2, w, bend=4, mist=True):
    """A waterfall: a glow, a white core, strands either side, the streaks that
    run at MAX, and the mist it makes at its foot."""
    mx, my = (x1 + x2) / 2 + bend, (y1 + y2) / 2
    d = f"M{n(x1)} {n(y1)} Q{n(mx)} {n(my)} {n(x2)} {n(y2)}"
    o = [f'<path d="{d}" fill="none" stroke="{ink("fall")}" stroke-width="{n(w * 3)}" stroke-linecap="round" opacity=".14" filter="url(#rvd-glow)"/>',
         f'<path d="{d}" fill="none" stroke="{ink("fall")}" stroke-width="{n(w)}" stroke-linecap="round"/>']
    if w >= 3:
        for dx in (-w * .95, w * .95):
            o.append(f'<path d="M{n(x1 + dx * .7)} {n(y1 + 5)} Q{n(mx + dx)} {n(my)} {n(x2 + dx)} {n(y2 - 3)}" fill="none" '
                     f'stroke="{ink("fall")}" stroke-width="{n(max(.8, w * .22))}" stroke-linecap="round" opacity=".6"/>')
    o.append(f'<path class="rvd-vale__run" d="{d}" fill="none" stroke="{ink("water")}" stroke-width="{n(max(.8, w * .34))}" '
             f'stroke-linecap="round" pathLength="100" stroke-dasharray="5 7" opacity=".75"/>')
    if mist:
        o.append(f'<ellipse class="rvd-vale__mist" cx="{n(x2)}" cy="{n(y2 + 2)}" rx="{n(w * 5.2)}" ry="{n(w * 1.9)}" fill="{ink("fall")}" opacity=".3" filter="url(#rvd-soft)"/>')
        o.append(f'<ellipse cx="{n(x2)}" cy="{n(y2 + 1)}" rx="{n(w * 2.2)}" ry="{n(w * .7)}" fill="{ink("fall")}" opacity=".55"/>')
    return "".join(o)


def lamp(x, y, s=1.0):
    """A small lit lamp: a soft halo and a point."""
    return (f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(5 * s)}" fill="{ink("star")}" opacity=".3" filter="url(#rvd-glow)"/>'
            f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(1.3 * s)}" fill="{ink("star")}"/>')


DEFS = ('<defs>'
        '<linearGradient id="rvd-sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="var(--rvd-deep)"/><stop offset=".5" stop-color="var(--rvd-dusk)"/><stop offset="1" stop-color="var(--rvd-slate)"/>'
        '</linearGradient>'
        '<filter id="rvd-soft" x="-60%" y="-120%" width="220%" height="340%"><feGaussianBlur stdDeviation="5"/></filter>'
        '<filter id="rvd-glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="2.4"/></filter>'
        '</defs>')


# ── the valley ───────────────────────────────────────────────────────────────

VALE_SAYS = ("A deep valley at dusk, seen from the road as it comes down to a bridge. Far behind, two ranges of mountains stand one "
             "behind the other with snow on the highest peaks, under a sky full of stars and one great star with long rays. Dark wooded "
             "cliffs close in on both sides, and white waterfalls come down them everywhere, the brightest things in the picture: a tall "
             "one on the left that falls in two leaps, a thin one far off in the middle, two more high on the far slopes, a long one down "
             "the right-hand cliff, and one under the house, each with mist at its foot. A river runs between the cliffs towards you, with "
             "the great star reflected in it. On a shelf of the right-hand cliff stands a house of pale stone: a long hall with a row of "
             "pointed arches all lit gold, tall lit windows above them under a steep roof, a slim tower with a pointed cap, a small round "
             "pavilion with a dome on slender pillars, a second house higher up among trees, and a stair coming down the rock. Trees in "
             "autumn gold and russet stand round the house, and firs stand dark on every ledge. A narrow bridge of three arches, with no "
             "walls and a lamp at each end, crosses the river, and a dotted road comes up to it from the corner. On a ledge to the left a "
             "small domed shelter stands beside the fall. In the corners nearest you, a birch leans in with gold leaves, and a branch of "
             "russet leaves hangs over from the right.")

FAR = [(0, 150), (40, 132), (95, 94), (150, 142), (205, 68), (262, 130), (318, 50), (372, 120), (430, 82), (486, 134),
       (548, 58), (606, 118), (662, 86), (720, 122)]
MID = [(0, 214), (58, 172), (118, 204), (180, 150), (232, 192), (296, 160), (352, 150), (410, 172), (470, 146), (532, 188),
       (598, 152), (660, 182), (720, 160)]
LEFT = [(0, 138), (34, 132), (58, 150), (92, 168), (104, 196), (132, 206), (150, 238), (196, 244), (204, 266), (196, 300),
        (226, 318), (246, 356), (268, 388), (262, 440), (0, 440)]
RIGHT = [(720, 112), (690, 120), (668, 134), (640, 170), (606, 182), (584, 214), (552, 236), (528, 262), (506, 318), (470, 322),
         (458, 360), (448, 398), (470, 440), (720, 440)]
RIVER_L = [(342, 256), (326, 290), (300, 318), (292, 350), (300, 386), (280, 415), (262, 440)]
RIVER_R = [(362, 256), (372, 286), (396, 312), (420, 344), (410, 380), (436, 412), (470, 440)]


def jag(r, ridge, wobble=7):
    """A ridge line with small teeth between its peaks."""
    out = []
    for (x1, y1), (x2, y2) in zip(ridge, ridge[1:]):
        out.append((x1, y1))
        for t in (0.33, 0.66):
            out.append((x1 + (x2 - x1) * t + r.uniform(-4, 4), y1 + (y2 - y1) * t + r.uniform(-wobble, wobble)))
    out.append(ridge[-1])
    return out


def snow(r, ridge, i, depth):
    """Snow on the i-th point of a ridge, lying a little way down both slopes."""
    (xl, yl), (x, y), (xr, yr) = ridge[i - 1], ridge[i], ridge[i + 1]
    kl, kr = min(1, depth / max(depth, yl - y)), min(1, depth / max(depth, yr - y))
    a, b = (x + (xl - x) * kl, y + (yl - y) * kl), (x + (xr - x) * kr, y + (yr - y) * kr)
    depth = min(a[1], b[1]) - y
    zig, steps = [], 5
    for s in range(1, steps):
        zx = b[0] + (a[0] - b[0]) * s / steps
        zig.append((zx, y + depth * (0.55 if s % 2 else 1.05) + r.uniform(-2, 2)))
    return [(x, y), b] + zig + [a]


def vale():
    r = random.Random(3018)
    o = [DEFS, f'<rect width="720" height="440" fill="url(#rvd-sky)"/>']
    A = o.append

    # The sky: a dust of small stars, a few that sparkle, and the great star.
    dust = "".join(f'<circle cx="{n(r.uniform(4, 716))}" cy="{n(r.uniform(4, 150))}" r="{n(r.uniform(.4, 1.1))}"/>' for _ in range(120))
    A(f'<g fill="{ink("fall")}" opacity=".75">{dust}</g>')
    for i in range(16):
        x, y, s = r.uniform(14, 706), r.uniform(10, 118), r.uniform(2.2, 4.4)
        if abs(x - 392) < 40 and y < 90:
            continue
        A(f'<path class="rvd-vale__star" d="{sparkle(x, y, s)}" fill="{ink("star" if i % 3 else "fall")}"/>')
    A(f'<circle cx="392" cy="54" r="26" fill="{ink("fall")}" opacity=".16" filter="url(#rvd-soft)"/>')
    A(f'<path d="M392 14 V94 M352 54 H432 M370 32 L414 76 M414 32 L370 76" fill="none" stroke="{ink("fall")}" stroke-width=".8" stroke-linecap="round" opacity=".55"/>')
    A(f'<path class="rvd-vale__star" d="{sparkle(392, 54, 13)}" fill="{ink("fall")}"/>')
    A(f'<circle cx="392" cy="54" r="2.6" fill="{ink("star")}"/>')

    # Two ranges of mountains, the far one snowed.
    far = jag(r, FAR)
    A(poly(far + [(720, 440), (0, 440)], fill=ink("rock"), opacity=".5"))
    idx = {p: i for i, p in enumerate(far)}
    caps = []
    for k, p in enumerate(FAR[1:-1], 1):
        if p[1] < FAR[k - 1][1] and p[1] < FAR[k + 1][1]:
            caps.append(poly(snow(r, far, idx[p], 26 if p[1] < 80 else 16), fill=ink("fall"), opacity=".85"))
    A("".join(caps))
    shade = "".join(f"M{n(x)} {n(y + 4)} L{n(x + r.uniform(10, 22))} {n(y + r.uniform(34, 60))} " for x, y in FAR[1:-1])
    A(f'<path d="{shade}" fill="none" stroke="{ink("deep")}" stroke-width="1.4" stroke-linecap="round" opacity=".35"/>')
    A(f'<ellipse class="rvd-vale__mist" cx="360" cy="176" rx="430" ry="20" fill="{ink("fall")}" opacity=".16" filter="url(#rvd-soft)"/>')
    mid = jag(r, MID, 5)
    A(poly(mid + [(720, 440), (0, 440)], fill=ink("slate")))
    A(f'<polyline points="{pts(mid)}" fill="none" stroke="{ink("rock")}" stroke-width="1" opacity=".5"/>')
    far_pines = "".join(pine(r.uniform(0, 720), r.uniform(206, 246), r.uniform(7, 12)) for _ in range(70))
    A(f'<path d="{far_pines}" fill="{ink("deep")}" opacity=".55"/>')
    A(fall(232, 194, 230, 236, 1.6, 1))
    A(fall(470, 150, 472, 214, 1.8, -2))
    A(fall(352, 152, 351, 256, 3.4, 3))
    A(f'<ellipse class="rvd-vale__mist" cx="360" cy="246" rx="300" ry="16" fill="{ink("fall")}" opacity=".2" filter="url(#rvd-soft)"/>')

    # The river, with the great star lying in it.
    bed = RIVER_L + RIVER_R[::-1]
    A(f'<path d="{smooth(RIVER_L)} L{pts(RIVER_R[::-1][:1])} {smooth(RIVER_R[::-1])[1:]} Z" fill="{ink("water")}" opacity=".5"/>')
    rip = ""
    for _ in range(46):
        y = r.uniform(262, 436)
        x = r.uniform(250, 470)
        if inside(x, y, bed):
            w = (y - 240) / 9 + r.uniform(2, 8)
            rip += f"M{n(x - w / 2)} {n(y)} h{n(w)} "
    A(f'<path d="{rip}" fill="none" stroke="{ink("fall")}" stroke-width="1.2" stroke-linecap="round" opacity=".55"/>')
    glint = "".join(f"M{n(366 + r.uniform(-9, 9) - w / 2)} {n(y)} h{n(w)} " for y, w in ((300, 6), (318, 9), (334, 7), (352, 12), (372, 9), (396, 14), (420, 10)))
    A(f'<path class="rvd-vale__star" d="{glint}" fill="none" stroke="{ink("star")}" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>')

    # The cliffs, their rock, and the firs standing on every ledge.
    for cliff in (LEFT, RIGHT):
        A(poly(cliff, fill=ink("pine")))
        xs = [p[0] for p in cliff]
        rock, ledge = "", ""
        for _ in range(70):
            x, y = r.uniform(min(xs), max(xs)), r.uniform(130, 436)
            if inside(x, y, cliff) and inside(x, y - 14, cliff):
                rock += f"M{n(x)} {n(y)} l{n(r.uniform(-3, 3))} {n(r.uniform(12, 30))} "
                if r.random() < .4:
                    ledge += f"M{n(x - 8)} {n(y)} q8 -3 {n(r.uniform(14, 26))} 1 "
        A(f'<path d="{rock}" fill="none" stroke="{ink("deep")}" stroke-width="1.6" stroke-linecap="round" opacity=".5"/>')
        A(f'<path d="{ledge}" fill="none" stroke="{ink("rock")}" stroke-width="1" stroke-linecap="round" opacity=".45"/>')
    A(f'<polyline points="{pts(LEFT[:-2])}" fill="none" stroke="{ink("rock")}" stroke-width="1.2" opacity=".45"/>')
    A(f'<polyline points="{pts(RIGHT[:-2])}" fill="none" stroke="{ink("rock")}" stroke-width="1.2" opacity=".45"/>')
    firs = []
    keep = lambda x, y: not (486 < x < 704 and 150 < y < 345) and not (104 < x < 150 and 190 < y < 400) and not (150 < x < 210 and 210 < y < 270) and not (686 < x < 716)
    for cliff in (LEFT, RIGHT):
        xs = [p[0] for p in cliff]
        tries = 0
        while len(firs) < (46 if cliff is LEFT else 92) and tries < 4000:
            tries += 1
            x, y = r.uniform(min(xs), max(xs)), r.uniform(134, 436)
            if inside(x, y, cliff) and keep(x, y):
                firs.append((y, x))
    firs.sort()
    A(f'<path d="{"".join(pine(x, y, 12 + (y - 130) / 9 + r.uniform(-3, 5)) for y, x in firs)}" fill="{ink("deep")}"/>')

    # The falls on the cliffs.
    A(fall(118, 198, 121, 296, 6.5, -3))
    A(f'<ellipse cx="124" cy="301" rx="20" ry="5" fill="{ink("water")}" opacity=".7"/>')
    A(fall(134, 304, 142, 384, 5, 4))
    A(f'<path d="M142 388 C176 396 214 404 270 414" fill="none" stroke="{ink("water")}" stroke-width="3" stroke-linecap="round" opacity=".6"/>')
    A(fall(702, 122, 700, 330, 5.5, 4))
    A(fall(660, 140, 664, 196, 2, -1, mist=False))

    # Small houses far up among the firs, each with a light in it.
    for x, y, k in ((30, 196, 1), (70, 286, 1.2), (24, 330, 1.3), (214, 344, 1.2), (612, 206, .0), (716, 250, 0), (540, 404, 1.2), (640, 380, 1.3)):
        if k:
            A(hut(x, y, k))

    # The shelter on the left ledge.
    A(f'<g stroke="{ink("stone")}" stroke-linecap="round" stroke-linejoin="round">'
      f'<path d="M160 244 H200 V248 H160 Z" fill="{ink("rock")}" stroke-width=".8"/>'
      f'<path d="M165 244 V224 M173 244 V224 M187 244 V224 M195 244 V224" fill="none" stroke-width="1.5"/>'
      f'<path d="M161 224 Q180 198 199 224 Z" fill="{ink("rock")}" stroke-width=".9"/>'
      f'<path d="M180 211 V203" fill="none" stroke-width="1"/></g>')
    A(lamp(180, 236, 1.2))
    A(canopy(r, 206, 246, 15))

    # The house on the right-hand shelf.
    wall = f'fill="{ink("rock")}" stroke="{ink("stone")}" stroke-width=".9" stroke-linejoin="round"'
    roof = f'fill="{ink("deep")}" stroke="{ink("stone")}" stroke-width=".9" stroke-linejoin="round"'
    A(canopy(r, 566, 232, 20))
    A(canopy(r, 628, 208, 22, ("ember", "leaf")))
    A(f'<path d="M598 214 H646 V244 H598 Z" {wall}/><path d="{tent(596, 648, 214, 30)}" {roof}/><circle cx="622" cy="182" r="1.6" fill="{ink("star")}"/>')
    A(f'<path d="{arch(604, 240, 6, 16)}{arch(614, 240, 6, 16)}{arch(624, 240, 6, 16)}{arch(634, 240, 6, 16)}" fill="{ink("star")}"/>')
    A(canopy(r, 588, 248, 17, ("leaf", "leaf", "ember")))
    A(f'<path d="M478 318 H704 V338 H486 Z" {wall}/>')
    A(f'<path d="{"".join(f"M{x} 320 V337 " for x in range(494, 704, 14))}" fill="none" stroke="{ink("deep")}" stroke-width="1" opacity=".5"/>')
    A(f'<path d="M536 222 H548 V250 H536 Z" {wall}/><path d="{tent(534, 550, 222, 26, 1)}" {roof}/><circle cx="542" cy="194" r="1.4" fill="{ink("star")}"/>')
    A(f'<path d="M524 246 H640 V280 H524 Z" {wall}/><path d="M512 280 H652 V318 H512 Z" {wall}/>')
    A(f'<path d="{tent(520, 566, 246, 18)}{tent(598, 644, 246, 18)}" {roof}/>')
    A(f'<path d="M560 246 V236 H604 V246 Z" {wall}/><path d="M556 236 Q560 204 582 200 Q604 204 608 236 Z" {roof}/>'
      f'<path d="M582 200 V186" fill="none" stroke="{ink("stone")}" stroke-width="1.1"/><circle cx="582" cy="184" r="1.8" fill="{ink("star")}"/>'
      f'<path d="M566 232 Q570 212 582 208 M598 232 Q594 212 582 208 M582 208 V234" fill="none" stroke="{ink("stone")}" stroke-width=".6" opacity=".7"/>')
    A(f'<path d="M654 184 H672 V318 H654 Z" {wall}/><path d="{tent(652, 674, 184, 50, 1)}" {roof}/><circle cx="663" cy="131" r="1.6" fill="{ink("star")}"/>')
    A(f'<path d="M650 236 H676 M652 236 V230 M658 236 V230 M664 236 V230 M670 236 V230 M675 236 V230 M650 230 H676" fill="none" stroke="{ink("stone")}" stroke-width=".8"/>')
    A(f'<ellipse cx="582" cy="304" rx="78" ry="14" fill="{ink("star")}" opacity=".22" filter="url(#rvd-soft)"/>')
    lit = "".join(arch(x, 318, 12, 30) for x in range(520, 640, 17))
    lit += "".join(arch(x, 274, 6, 20) for x in range(532, 636, 14))
    lit += arch(660, 226, 6, 16) + arch(660, 268, 6, 16) + arch(660, 306, 6, 16) + arch(659.5, 176, 7, 14)
    lit += arch(569, 245, 4, 8) + arch(580, 245, 4, 8) + arch(591, 245, 4, 8) + arch(540, 246, 4, 12)
    A(f'<path d="{lit}" fill="{ink("star")}"/>')
    A(f'<path d="{"".join(f"M{x} 318 V286 " for x in range(518, 648, 17))}" fill="none" stroke="{ink("stone")}" stroke-width="1.6" stroke-linecap="round"/>')
    A(f'<path d="M512 280 H652 M524 244 H640" fill="none" stroke="{ink("stone")}" stroke-width="1.4"/>')
    A(f'<g stroke="{ink("stone")}" stroke-linecap="round" stroke-linejoin="round">'
      f'<path d="M474 318 H510 V323 H474 Z" fill="{ink("rock")}" stroke-width=".8"/>'
      f'<path d="M478 318 V290 M485 318 V290 M492 318 V290 M499 318 V290 M506 318 V290" fill="none" stroke-width="1.5"/>'
      f'<path d="M474 290 Q492 256 510 290 Z" fill="{ink("rock")}" stroke-width=".9"/><path d="M492 273 V262" fill="none" stroke-width="1"/></g>')
    A(lamp(492, 306, 1.5))
    A(f'<path d="M700 338 L686 338 L680 346 L666 346 L660 354 L560 354 L554 362 L500 362 L494 370 L470 370" fill="none" stroke="{ink("stone")}" stroke-width="1.6" stroke-linejoin="round" opacity=".85"/>')
    for x, y in ((686, 334), (560, 350), (500, 358)):
        A(lamp(x, y, .9))
    A(canopy(r, 690, 318, 16, ("ember", "leaf")))
    A(canopy(r, 536, 356, 13))
    A(fall(482, 338, 478, 408, 4.5, -3))

    # The bridge: three arches, no walls, and a lamp at each end.
    A(f'<path d="M236 374 Q353 322 470 368 L470 373 Q353 329 236 380 Z" fill="{ink("stone")}"/>')
    A(f'<path d="M300 352 V398 M306 350 V400 M398 345 V386 M404 346 V388" fill="none" stroke="{ink("stone")}" stroke-width="1.6" opacity=".9"/>')
    A(f'<path d="M240 378 Q268 352 300 356 M306 354 Q352 324 398 348 M404 350 Q440 346 468 372" fill="none" stroke="{ink("stone")}" stroke-width="1.2" opacity=".7"/>')
    A(lamp(240, 366, 1.3) + lamp(466, 360, 1.3))
    A(f'<path d="M240 374 V366 M466 368 V360" fill="none" stroke="{ink("stone")}" stroke-width="1"/>')
    A(f'<path d="M-4 430 C60 424 120 408 172 396 S224 380 236 376" fill="none" stroke="{ink("star")}" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 8"/>')

    # Lights over the water, and the near corners.
    for _ in range(9):
        x, y = r.uniform(270, 450), r.uniform(330, 420)
        A(f'<circle class="rvd-vale__star" cx="{n(x)}" cy="{n(y)}" r="1.2" fill="{ink("star")}"/>')
    A(poly([(0, 440), (0, 372), (26, 378), (54, 392), (92, 410), (128, 428), (150, 440)], fill=ink("deep")))
    A(poly([(720, 440), (720, 378), (694, 388), (660, 408), (636, 426), (616, 440)], fill=ink("deep")))
    A(f'<path d="M34 440 C40 380 30 320 52 262 C60 240 78 222 100 208" fill="none" stroke="{ink("stone")}" stroke-width="5" stroke-linecap="round"/>'
      f'<path d="M52 262 C40 240 24 228 6 222 M66 236 C70 216 66 198 58 184" fill="none" stroke="{ink("stone")}" stroke-width="2.4" stroke-linecap="round"/>'
      f'<path d="M36 420 h5 M38 396 h5 M37 366 h5 M40 336 h4 M44 306 h4 M50 280 h4" fill="none" stroke="{ink("deep")}" stroke-width="1.6" stroke-linecap="round"/>')
    leaves = []
    for cx, cy, k in ((100, 206, 16), (58, 184, 14), (8, 222, 12), (70, 150, 12), (30, 176, 10), (120, 178, 9)):
        for _ in range(k):
            x, y = cx + r.gauss(0, 15), cy + r.gauss(0, 11)
            leaves.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r.uniform(3, 5.5))}" ry="{n(r.uniform(2, 3.4))}" fill="{ink("leaf" if r.random() < .68 else "ember")}" opacity="{n(r.uniform(.8, 1))}"/>')
    A("".join(leaves))
    A(f'<path d="M724 30 C690 40 660 52 628 76 M676 46 C668 64 654 74 640 90" fill="none" stroke="{ink("stone")}" stroke-width="2.6" stroke-linecap="round" opacity=".8"/>')
    leaves = []
    for cx, cy, k in ((634, 76, 14), (664, 56, 12), (700, 40, 12), (644, 92, 9)):
        for _ in range(k):
            x, y = cx + r.gauss(0, 13), cy + r.gauss(0, 9)
            leaves.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(r.uniform(3, 5.5))}" ry="{n(r.uniform(2, 3.4))}" fill="{ink("ember" if r.random() < .62 else "leaf")}" opacity="{n(r.uniform(.8, 1))}"/>')
    A("".join(leaves))
    fallen = "".join(f'<ellipse cx="{n(r.uniform(4, 140))}" cy="{n(r.uniform(398, 436))}" rx="3" ry="1.6" fill="{ink("leaf" if i % 2 else "ember")}" opacity=".85"/>' for i in range(9))
    fallen += "".join(f'<ellipse cx="{n(r.uniform(630, 716))}" cy="{n(r.uniform(404, 436))}" rx="3" ry="1.6" fill="{ink("ember" if i % 2 else "leaf")}" opacity=".85"/>' for i in range(7))
    A(fallen)
    fern = "".join(f"M{n(x)} 440 q{n(r.uniform(-8, 8))} -14 {n(r.uniform(-14, 14))} {n(r.uniform(-30, -16))} " for x in [r.uniform(626, 716) for _ in range(12)] + [r.uniform(60, 150) for _ in range(8)])
    A(f'<path d="{fern}" fill="none" stroke="{ink("pine")}" stroke-width="2" stroke-linecap="round"/>')
    return "\n      ".join(o)


# ── the road, in stages ──────────────────────────────────────────────────────
# Each is 320 by 200 and stands on the valley drawing's own <defs>.

def night(r, stars=40, top=120):
    o = ['<rect width="320" height="200" fill="url(#rvd-sky)"/>']
    o.append(f'<g fill="{ink("fall")}" opacity=".8">' + "".join(
        f'<circle cx="{n(r.uniform(3, 317))}" cy="{n(r.uniform(3, top))}" r="{n(r.uniform(.4, 1))}"/>' for _ in range(stars)) + "</g>")
    for i in range(5):
        o.append(f'<path class="rvd-vale__star" d="{sparkle(r.uniform(10, 310), r.uniform(8, top * .7), r.uniform(2, 3.4))}" fill="{ink("star" if i % 2 else "fall")}"/>')
    return o


def road_dots(d):
    return f'<path d="{d}" fill="none" stroke="{ink("star")}" stroke-width="2.2" stroke-linecap="round" stroke-dasharray="1 7"/>'


def stage_hobbiton():
    r = random.Random(1)
    o = night(r, 36, 90)
    A = o.append
    A(f'<path d="M0 118 Q60 84 130 108 T260 96 T320 104 V200 H0 Z" fill="{ink("slate")}"/>')
    A(f'<path d="M0 150 Q40 122 96 138 Q150 60 214 138 Q268 120 320 142 V200 H0 Z" fill="{ink("pine")}"/>')
    A(f'<path d="M96 138 Q150 60 214 138" fill="none" stroke="{ink("rock")}" stroke-width="1" opacity=".6"/>')
    A(canopy(r, 152, 96, 26, ("leaf", "leaf", "ember")))
    A(f'<circle cx="152" cy="146" r="26" fill="{ink("star")}" opacity=".2" filter="url(#rvd-soft)"/>')
    A(f'<circle cx="152" cy="146" r="19" fill="{ink("stone")}"/><circle cx="152" cy="146" r="16" fill="{ink("leaf")}"/>'
      f'<path d="M152 130 V162 M140 135 V157 M164 135 V157" fill="none" stroke="{ink("ember")}" stroke-width="1.2" opacity=".8"/>'
      f'<circle cx="152" cy="146" r="2.2" fill="{ink("fall")}" stroke="{ink("pen")}" stroke-width=".6"/>')
    for x in (112, 192):
        A(f'<circle cx="{x}" cy="142" r="9" fill="{ink("stone")}"/><circle cx="{x}" cy="142" r="7" fill="{ink("star")}"/>'
          f'<path d="M{x} 135 V149 M{x - 7} 142 H{x + 7}" fill="none" stroke="{ink("stone")}" stroke-width="1.4"/>')
    A(f'<path d="M184 104 V90 H192 V110" fill="{ink("rock")}" stroke="{ink("stone")}" stroke-width=".8"/>'
      f'<path d="M188 86 Q180 76 190 68 Q200 60 192 50 Q186 42 194 34" fill="none" stroke="{ink("ink-2")}" stroke-width="2" stroke-linecap="round" opacity=".5"/>')
    A(f'<path d="M0 174 Q80 158 152 166 Q240 176 320 160 V200 H0 Z" fill="{ink("deep")}" opacity=".55"/>')
    A(road_dots("M152 168 C150 178 120 184 60 200"))
    fence = "".join(f"M{x} 176 v-12 " for x in range(196, 318, 13))
    A(f'<path d="{fence}M192 168 H320 M192 173 H320" fill="none" stroke="{ink("stone")}" stroke-width="1.3" stroke-linecap="round" opacity=".8"/>')
    A("".join(f'<circle cx="{n(r.uniform(4, 136))}" cy="{n(r.uniform(160, 174))}" r="1.8" fill="{ink("ember" if i % 2 else "leaf")}"/>' for i in range(16)))
    A(lamp(126, 152, 1.1) + f'<path d="M126 166 V153" fill="none" stroke="{ink("stone")}" stroke-width="1"/>')
    return "".join(o)


def stage_bree():
    r = random.Random(2)
    o = night(r, 14, 60)
    A = o.append
    A(f'<path d="M0 120 Q150 30 320 110 V200 H0 Z" fill="{ink("slate")}"/>')
    wall = f'fill="{ink("rock")}" stroke="{ink("stone")}" stroke-width=".9" stroke-linejoin="round"'
    roof = f'fill="{ink("deep")}" stroke="{ink("stone")}" stroke-width=".9" stroke-linejoin="round"'
    for x, y, w, h in ((18, 150, 46, 36), (238, 148, 50, 38), (70, 136, 40, 30), (204, 128, 36, 30)):
        A(f'<path d="M{x} {y} H{x + w} V{y - h} H{x} Z" {wall}/><path d="M{x - 4} {y - h} L{x + w / 2} {y - h - w * .46} L{x + w + 4} {y - h} Z" {roof}/>')
        A(f'<path d="M{x + 8} {y - 8} v-10 h7 v10 Z M{x + w - 15} {y - 8} v-10 h7 v10 Z" fill="{ink("star")}"/>')
    A(f'<path d="M104 164 H216 V96 H104 Z" {wall}/><path d="M96 96 L160 52 L224 96 Z" {roof}/>'
      f'<path d="M150 96 V78 h20 V96" {wall}/><path d="M146 78 L160 66 L174 78 Z" {roof}/>')
    A(f'<ellipse cx="160" cy="150" rx="46" ry="16" fill="{ink("star")}" opacity=".22" filter="url(#rvd-soft)"/>')
    A(f'<path d="{arch(146, 164, 28, 40)}" fill="{ink("star")}"/><path d="M160 126 V164" fill="none" stroke="{ink("rock")}" stroke-width="1.2"/>')
    lit = "".join(f"M{x} {y} v-12 h9 v12 Z " for x, y in ((114, 150), (128, 150), (184, 150), (198, 150), (114, 120), (128, 120), (146, 120), (166, 120), (184, 120), (198, 120), (156, 92)))
    A(f'<path d="{lit}" fill="{ink("star")}"/>')
    A(f'<path d="M216 112 H244 M240 112 V118" fill="none" stroke="{ink("stone")}" stroke-width="1.6" stroke-linecap="round"/>'
      f'<path d="M232 118 H248 V136 H232 Z" fill="{ink("leaf")}" stroke="{ink("stone")}" stroke-width="1"/>')
    A(lamp(226, 124, 1.3))
    A(f'<path d="M0 164 H320 V200 H0 Z" fill="{ink("deep")}"/>')
    A(f'<path d="M0 158 Q20 150 40 158 T80 158 M250 158 Q270 150 290 158 T330 158" fill="none" stroke="{ink("pine")}" stroke-width="7" stroke-linecap="round"/>')
    A(road_dots("M160 166 C160 178 150 190 120 200"))
    puddle = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="2.4" fill="{ink("star")}" opacity=".3"/>' for x, y, w in ((150, 178, 16), (196, 186, 12), (96, 190, 10)))
    A(puddle)
    rain = "".join(f"M{n(x)} {n(y)} l-3 9 " for x, y in ((r.uniform(0, 330), r.uniform(0, 190)) for _ in range(90)))
    A(f'<path d="{rain}" fill="none" stroke="{ink("fall")}" stroke-width=".8" stroke-linecap="round" opacity=".35"/>')
    return "".join(o)


def stage_weathertop():
    r = random.Random(3)
    o = night(r, 70, 130)
    A = o.append
    A(f'<circle cx="250" cy="36" r="14" fill="{ink("fall")}" opacity=".16" filter="url(#rvd-soft)"/><path class="rvd-vale__star" d="{sparkle(250, 36, 8)}" fill="{ink("fall")}"/>')
    A(f'<path d="M0 138 Q50 118 96 132 T200 126 T320 136 V200 H0 Z" fill="{ink("slate")}"/>')
    A(f'<path d="M70 160 Q110 150 132 96 Q150 64 160 62 Q172 64 190 98 Q214 150 256 160 Z" fill="{ink("pine")}"/>')
    A(f'<path d="M132 96 Q150 64 160 62 Q172 64 190 98" fill="none" stroke="{ink("rock")}" stroke-width="1" opacity=".7"/>')
    scree = "".join(f"M{n(x)} {n(y)} l{n(r.uniform(-4, 4))} {n(r.uniform(8, 16))} " for x, y in ((r.uniform(120, 204), r.uniform(84, 150)) for _ in range(26)))
    A(f'<path d="{scree}" fill="none" stroke="{ink("deep")}" stroke-width="1.4" stroke-linecap="round" opacity=".5"/>')
    A(f'<path d="M138 70 V56 L142 60 L144 52 V70 Z M150 66 V46 L153 50 L156 44 V66 Z M164 66 V50 L168 54 V66 Z M176 70 V58 L180 54 L182 62 V70 Z M144 62 H150 M168 60 H176" '
      f'fill="{ink("stone")}" stroke="{ink("stone")}" stroke-width="1" stroke-linejoin="round"/>')
    A(f'<path d="M0 166 Q80 150 160 160 T320 154 V200 H0 Z" fill="{ink("deep")}"/>')
    A(road_dots("M0 186 C80 176 150 180 210 172 S290 168 320 172"))
    scrub = "".join(f"M{n(x)} {n(y)} q-3 -7 -6 -9 M{n(x)} {n(y)} q0 -8 1 -11 M{n(x)} {n(y)} q3 -6 6 -8 " for x, y in ((r.uniform(6, 314), r.uniform(184, 198)) for _ in range(20)))
    A(f'<path d="{scrub}" fill="none" stroke="{ink("pine")}" stroke-width="1.4" stroke-linecap="round"/>')
    return "".join(o)


def stage_ford():
    r = random.Random(4)
    o = night(r, 30, 70)
    A = o.append
    ridge = [(0, 92), (30, 70), (62, 88), (100, 52), (140, 84), (180, 44), (224, 80), (262, 58), (300, 82), (320, 72)]
    A(poly(ridge + [(320, 200), (0, 200)], fill=ink("rock"), opacity=".5"))
    for i in (3, 5, 7):
        A(poly(snow(r, ridge, i, 14), fill=ink("fall"), opacity=".85"))
    A(f'<path d="M0 112 Q90 92 170 104 T320 98 V150 H0 Z" fill="{ink("pine")}"/>')
    firs = sorted((r.uniform(100, 118), r.uniform(0, 320)) for _ in range(34))
    A(f'<path d="{"".join(pine(x, y, r.uniform(12, 20)) for y, x in firs if not 196 < x < 236)}" fill="{ink("deep")}"/>')
    A(road_dots("M216 122 C214 108 222 100 236 92"))
    A(f'<path d="M0 124 H320 V178 H0 Z" fill="{ink("water")}" opacity=".6"/>')
    rip = "".join(f"M{n(x)} {n(y)} h{n(r.uniform(8, 22))} " for x, y in ((r.uniform(120, 310), r.uniform(130, 174)) for _ in range(30)))
    A(f'<path d="{rip}" fill="none" stroke="{ink("fall")}" stroke-width="1.1" stroke-linecap="round" opacity=".6"/>')
    # The flood, coming down from the left with crests on it.
    A(f'<path d="M0 100 Q36 92 62 112 Q84 96 108 118 Q124 108 140 130 Q120 150 96 160 L0 176 Z" fill="{ink("fall")}" opacity=".9"/>')
    crest = ("M20 104 q14 -18 30 -8 q-10 0 -12 8 M60 110 q14 -20 32 -8 q-10 0 -12 9 M98 120 q14 -18 30 -6 q-10 0 -11 8 "
             "M10 130 q16 -14 30 -4 M44 142 q16 -14 32 -4 M82 148 q14 -12 28 -4")
    A(f'<path d="{crest}" fill="none" stroke="{ink("water")}" stroke-width="2" stroke-linecap="round"/>')
    A(f'<ellipse class="rvd-vale__mist" cx="80" cy="150" rx="90" ry="14" fill="{ink("fall")}" opacity=".3" filter="url(#rvd-soft)"/>')
    A(f'<path d="M0 172 Q90 162 180 174 T320 168 V200 H0 Z" fill="{ink("deep")}"/>')
    A(road_dots("M150 200 C170 190 196 182 212 172"))
    stones = "".join(f'<ellipse cx="{x}" cy="{y}" rx="5" ry="2.2" fill="{ink("stone")}" opacity=".8"/>' for x, y in ((214, 164), (217, 152), (214, 141), (217, 131)))
    A(stones)
    return "".join(o)


def stage_valley():
    r = random.Random(5)
    o = night(r, 50, 90)
    A = o.append
    A(f'<circle cx="170" cy="30" r="14" fill="{ink("fall")}" opacity=".16" filter="url(#rvd-soft)"/><path class="rvd-vale__star" d="{sparkle(170, 30, 8)}" fill="{ink("fall")}"/>')
    ridge = [(0, 96), (40, 66), (80, 92), (124, 50), (168, 86), (214, 56), (258, 90), (296, 62), (320, 80)]
    A(poly(ridge + [(320, 200), (0, 200)], fill=ink("rock"), opacity=".5"))
    for i in (1, 3, 5, 7):
        A(poly(snow(r, ridge, i, 13), fill=ink("fall"), opacity=".85"))
    A(f'<path d="M0 110 Q70 98 120 120 L150 200 H0 Z M320 104 Q250 96 204 120 L176 200 H320 Z" fill="{ink("slate")}"/>')
    A(f'<path d="M120 120 L150 200 H176 L204 120 Q162 132 120 120 Z" fill="{ink("deep")}"/>')
    A(f'<ellipse class="rvd-vale__mist" cx="162" cy="150" rx="46" ry="12" fill="{ink("fall")}" opacity=".3" filter="url(#rvd-soft)"/>')
    A(fall(134, 124, 140, 162, 2.2, 1) + fall(190, 124, 184, 170, 2.6, -1) + fall(162, 130, 162, 150, 1.6, 0, mist=False))
    A(f'<path d="M160 152 Q156 170 166 200 H158 Q150 172 160 152 Z" fill="{ink("water")}" opacity=".8"/>')
    for x, y in ((150, 172), (172, 164), (168, 182), (146, 188), (178, 190), (156, 160)):
        A(lamp(x, y, .8))
    A(f'<path d="M0 132 Q60 118 112 134 L138 200 H0 Z" fill="{ink("pine")}"/><path d="M320 126 Q262 116 214 134 L188 200 H320 Z" fill="{ink("pine")}"/>')
    firs = sorted([(r.uniform(140, 196), r.uniform(0, 100)) for _ in range(16)] + [(r.uniform(140, 196), r.uniform(226, 320)) for _ in range(16)])
    A(f'<path d="{"".join(pine(x, y, r.uniform(16, 30)) for y, x in firs)}" fill="{ink("deep")}"/>')
    A(road_dots("M0 190 C40 176 60 168 84 170 S104 186 122 180"))
    heath = "".join(f'<circle cx="{n(r.uniform(2, 100))}" cy="{n(r.uniform(180, 198))}" r="1.6" fill="{ink("ember" if i % 3 else "leaf")}" opacity=".9"/>' for i in range(18))
    A(heath)
    return "".join(o)


STAGES = {"hobbiton": stage_hobbiton, "bree": stage_bree, "weathertop": stage_weathertop, "ford": stage_ford, "valley": stage_valley}


def stage(key):
    return STAGES[key]()


# ── the Company's emblems ────────────────────────────────────────────────────
# Each is 64 by 64: a thing somebody carries, in line, and never their face.

def emblem(key):
    line = f'fill="none" stroke="{ink("fall")}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'
    thin = f'fill="none" stroke="{ink("ink-2")}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"'
    gold = f'fill="none" stroke="{ink("star")}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"'
    return {
        "ring": f'<path d="M14 12 Q32 2 50 12 Q44 24 37 30 M14 12 Q20 24 27 30" {thin} stroke-dasharray="2 3"/><ellipse cx="32" cy="42" rx="13" ry="12" {gold}/><ellipse cx="32" cy="42" rx="8.5" ry="7.6" {thin}/>',
        "pot": f'<path d="M14 30 H50 V40 Q50 54 32 54 Q14 54 14 40 Z" {line}/><path d="M10 30 H54 M14 34 H6 M50 34 H58" {line}/><path d="M24 22 Q20 16 26 12 M34 22 Q30 15 36 9 M43 22 Q40 17 45 13" {thin}/>',
        "pipe": f'<path d="M10 22 Q26 26 36 40 L44 40" {line}/><path d="M40 30 H56 V40 Q56 48 48 48 Q40 48 40 40 Z" {line}/><path d="M48 24 Q42 18 49 13 Q56 8 50 3" {thin}/>',
        "leaf": f'<path d="M32 8 C50 16 52 38 32 54 C12 38 14 16 32 8 Z" fill="{ink("pine")}" stroke="{ink("fall")}" stroke-width="2.2" stroke-linejoin="round"/><path d="M32 12 V58 M32 24 L42 18 M32 34 L44 28 M32 44 L41 39 M32 24 L22 18 M32 34 L20 28 M32 44 L23 39" {thin}/>',
        "hat": f'<path d="M6 46 Q32 36 58 46 Q32 54 6 46 Z" {line}/><path d="M18 43 Q26 20 40 6 Q40 26 46 43" {line}/><path d="M52 10 V58 M48 12 Q52 6 56 12" {thin}/>',
        "sword": f'<path d="M32 5 L36 12 V40 H28 V12 Z" {line}/><path d="M32 14 V36" {thin}/><path d="M20 42 H44" {gold}/><path d="M32 44 V54" {line}/><circle cx="32" cy="58" r="2.6" fill="{ink("star")}"/><path d="{sparkle(52, 12, 6)}" fill="{ink("star")}"/>',
        "bow": f'<path d="M20 6 Q52 32 20 58" {line}/><path d="M20 6 V58" {thin}/><path d="M8 32 H52 M52 32 L45 27 M52 32 L45 37 M8 32 L12 28 M8 32 L12 36" {line}/>',
        "axe": f'<path d="M32 6 V58" {line}/><path d="M32 14 Q46 8 55 15 Q50 26 55 37 Q46 43 32 36 M32 14 Q18 8 9 15 Q14 26 9 37 Q18 43 32 36" {line}/><path d="M28 50 H36 M28 54 H36" {thin}/>',
        "horn": f'<path d="M8 20 Q14 44 40 50 L56 44 Q52 36 50 34 Q28 34 16 16 Z" {line}/><path d="M22 27 L16 34 M32 36 L28 44 M44 38 L42 48" {gold}/><path d="M10 18 Q20 4 44 10 Q54 14 52 30" {thin}/>',
    }[key]


EMBLEMS = ("ring", "pot", "pipe", "leaf", "hat", "sword", "bow", "axe", "horn")


def rule():
    """The ornament between sections: a vine of leaves either side of a star. 400 by 24."""
    half = "M190 12 H150 Q138 12 132 6 M150 12 Q138 12 132 18 M132 12 H96 Q84 12 78 6 M96 12 Q84 12 78 18 M78 12 H40 Q30 12 24 8"
    leaves = "".join(f'<path d="M{x} 12 q7 -9 14 0 q-7 9 -14 0 Z"/>' for x in (112, 58, 8))
    mirror = "".join(f'<path d="M{400 - x} 12 q-7 -9 -14 0 q7 9 14 0 Z"/>' for x in (112, 58, 8))
    other = half.replace("M190", "M210").replace("H150", "H250").replace("Q138 12 132", "Q262 12 268").replace("M150", "M250").replace("M132 12 H96", "M268 12 H304") \
        .replace("Q84 12 78", "Q316 12 322").replace("M96", "M304").replace("M78 12 H40", "M322 12 H360").replace("Q30 12 24 8", "Q370 12 376 8")
    return (f'<path d="{half} {other}" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round" opacity=".7"/>'
            f'<g fill="currentColor" opacity=".7">{leaves}{mirror}</g>'
            f'<path d="{sparkle(200, 12, 9)}" fill="{ink("star")}"/>')
