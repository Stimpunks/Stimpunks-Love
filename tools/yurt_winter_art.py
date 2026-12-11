"""The Faery Yurt in the snow, drawn by code in Helen Edgar's own inks.

tools/make-yurt-midwinter.py puts scene() at the head of Midwinter in the yurt,
and the snow globe reuses yurt() and flakes(). Every colour is one of her
declared custom properties, by name, and the tool that calls this refuses any
other. It writes no word: the picture is aria-hidden and its tool says in words
what it shows. Everything comes out of a fixed seed, so the same picture is
drawn on every build.

What may move, and only by the page's own CSS: the stars and the bulbs (a slow
change of opacity) and the two layers of falling snow (a translate straight
down). Each layer of snow is drawn twice, once a whole picture higher, so the
loop has no seam.
"""
import math
import random

W, H = 720, 420


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def pts(ps):
    return " ".join(f"{n(x)},{n(y)}" for x, y in ps)


def ink(name):
    return f"var(--{name})"


def fir(x, base, h, rnd, snow=True):
    """A fir with snow lying on every tier."""
    out = [f'<rect x="{n(x - 2.5)}" y="{n(base - h * .12)}" width="5" height="{n(h * .14)}" fill="{ink("timber")}"/>']
    tiers = 4
    for i in range(tiers):
        top = base - h + i * h * .2
        bot = top + h * .36
        half = h * (.13 + i * .055)
        out.append(f'<polygon points="{pts([(x, top), (x + half, bot), (x - half, bot)])}" fill="{ink("ivy-2")}"/>')
        if snow:
            s = half * .72
            j = rnd.uniform(-1.5, 1.5)
            out.append(
                f'<path d="M{n(x)} {n(top - 1)} L{n(x + s * .62)} {n(top + (bot - top) * .62)} '
                f'Q{n(x + s * .2)} {n(top + (bot - top) * .5 + j)} {n(x)} {n(top + (bot - top) * .66)} '
                f'Q{n(x - s * .3)} {n(top + (bot - top) * .48 - j)} {n(x - s * .62)} {n(top + (bot - top) * .62)} Z" '
                f'fill="{ink("tallow")}" opacity=".92"/>')
    return "".join(out)


def stars(rnd, count, w=W, h=H * .5, cls="yurt-mw__star"):
    out = []
    for i in range(count):
        x, y = rnd.uniform(6, w - 6), rnd.uniform(6, h)
        r = rnd.choice((.7, .9, 1.1, 1.5))
        c = "candle" if i % 4 == 0 else "tallow"
        out.append(f'<circle class="{cls}" cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{ink(c)}" '
                   f'opacity="{rnd.choice((".55", ".7", ".9"))}" style="animation-delay:{n(rnd.uniform(0, 6))}s"/>')
    return "".join(out)


def flakes(rnd, count, w=W, h=H, big=False, cls="yurt-mw__fall"):
    """One layer of snow: the flakes, and the same flakes a whole picture higher."""
    one = []
    for _ in range(count):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.uniform(1.6, 2.8) if big else rnd.uniform(.8, 1.6)
        one.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/>')
    body = "".join(one)
    return (f'<g class="{cls}{" " + cls + "--near" if big else ""}" fill="{ink("tallow")}" '
            f'opacity="{".95" if big else ".7"}"><g>{body}</g><g transform="translate(0 {-h})">{body}</g></g>')


def yurt(cx, base, s=1.0, lamp=True):
    """The yurt itself, its foot on `base`, `s` times life size (about 260 wide)."""
    def X(v):
        return n(cx + v * s)

    def Y(v):
        return n(base - v * s)

    o = []
    # the wall, with its lattice showing faintly through the canvas
    o.append(f'<path d="M{X(-128)} {Y(0)} L{X(-128)} {Y(78)} Q{X(0)} {Y(96)} {X(128)} {Y(78)} L{X(128)} {Y(0)} '
             f'Q{X(0)} {Y(-14)} {X(-128)} {Y(0)} Z" fill="{ink("canvas-2")}" stroke="{ink("timber")}" stroke-width="{n(2 * s)}"/>')
    for i in range(-5, 6):
        o.append(f'<path d="M{X(i * 23 - 10)} {Y(2)} L{X(i * 23 + 10)} {Y(80)} M{X(i * 23 + 10)} {Y(2)} L{X(i * 23 - 10)} {Y(80)}" '
                 f'stroke="{ink("tallow-3")}" stroke-width="{n(.7 * s)}" opacity=".22" fill="none"/>')
    o.append(f'<path d="M{X(-128)} {Y(58)} Q{X(0)} {Y(76)} {X(128)} {Y(58)}" stroke="{ink("ember")}" stroke-width="{n(2.2 * s)}" fill="none" opacity=".7"/>')
    # the roof, and the snow lying on it
    o.append(f'<path d="M{X(-140)} {Y(76)} Q{X(-70)} {Y(150)} {X(-16)} {Y(176)} L{X(16)} {Y(176)} Q{X(70)} {Y(150)} {X(140)} {Y(76)} '
             f'Q{X(0)} {Y(100)} {X(-140)} {Y(76)} Z" fill="{ink("timber")}"/>')
    o.append(f'<path d="M{X(-118)} {Y(96)} Q{X(-64)} {Y(152)} {X(-18)} {Y(178)} L{X(18)} {Y(178)} Q{X(64)} {Y(152)} {X(118)} {Y(96)} '
             f'Q{X(100)} {Y(88)} {X(84)} {Y(100)} Q{X(66)} {Y(88)} {X(46)} {Y(104)} Q{X(24)} {Y(92)} {X(2)} {Y(106)} '
             f'Q{X(-22)} {Y(92)} {X(-44)} {Y(104)} Q{X(-66)} {Y(88)} {X(-86)} {Y(100)} Q{X(-102)} {Y(88)} {X(-118)} {Y(96)} Z" '
             f'fill="{ink("tallow")}"/>')
    o.append(f'<path d="M{X(-84)} {Y(118)} Q{X(-40)} {Y(158)} {X(-10)} {Y(172)}" stroke="{ink("yurt-fog-sky")}" stroke-width="{n(5 * s)}" '
             f'stroke-linecap="round" fill="none" opacity=".28"/>')
    # the crown, and the stove's smoke going straight up on a still night
    o.append(f'<ellipse cx="{X(0)}" cy="{Y(178)}" rx="{n(19 * s)}" ry="{n(5 * s)}" fill="{ink("canvas")}" stroke="{ink("timber")}" stroke-width="{n(2 * s)}"/>')
    o.append(f'<ellipse cx="{X(0)}" cy="{Y(178)}" rx="{n(10 * s)}" ry="{n(2.4 * s)}" fill="{ink("candle")}" opacity=".85"/>')
    for i, dx in enumerate((-5, 2, 8)):
        o.append(f'<path class="yurt-mw__smoke" d="M{X(dx)} {Y(184)} q{n(7 * s)} {n(-12 * s)} 0 {n(-24 * s)} t0 {n(-24 * s)} t{n(3 * s)} {n(-20 * s)}" '
                 f'stroke="{ink("tallow-3")}" stroke-width="{n((3 - i * .6) * s)}" stroke-linecap="round" fill="none" opacity="{n(.42 - i * .08)}"/>')
    # the door, its flap tied back, and the holly wreath on it
    o.append(f'<path d="M{X(-22)} {Y(-3)} L{X(-22)} {Y(52)} Q{X(0)} {Y(74)} {X(22)} {Y(52)} L{X(22)} {Y(-3)} Z" fill="{ink("hearth")}" stroke="{ink("candle")}" stroke-width="{n(1.4 * s)}"/>')
    o.append(f'<path d="M{X(-20)} {Y(-2)} L{X(-20)} {Y(50)} Q{X(-6)} {Y(40)} {X(-9)} {Y(-3)} Z" fill="{ink("ember")}" opacity=".5"/>')
    o.append(f'<circle cx="{X(0)}" cy="{Y(42)}" r="{n(9 * s)}" fill="none" stroke="{ink("ivy")}" stroke-width="{n(4.2 * s)}"/>')
    for a in range(0, 360, 60):
        o.append(f'<circle cx="{n(cx + (0 + 9 * math.cos(math.radians(a))) * s)}" cy="{n(base - (42 + 9 * math.sin(math.radians(a))) * s)}" r="{n(1.7 * s)}" fill="{ink("toadstool")}"/>')
    # the round window, and the lantern standing in it
    if lamp:
        o.append(f'<ellipse class="yurt-mw__spill" cx="{X(-72)}" cy="{Y(-12)}" rx="{n(58 * s)}" ry="{n(11 * s)}" fill="{ink("candle")}" opacity="0"/>')
        o.append(f'<circle class="yurt-mw__halo" cx="{X(-72)}" cy="{Y(40)}" r="{n(40 * s)}" fill="{ink("candle")}" opacity="0"/>')
    o.append(f'<circle cx="{X(-72)}" cy="{Y(40)}" r="{n(17 * s)}" fill="{ink("hearth")}" stroke="{ink("tallow-3")}" stroke-width="{n(2.4 * s)}"/>')
    o.append(f'<circle class="yurt-mw__pane" cx="{X(-72)}" cy="{Y(40)}" r="{n(15 * s)}" fill="{ink("candle")}" opacity=".16"/>')
    o.append(f'<path d="M{X(-78)} {Y(27)} L{X(-66)} {Y(27)} L{X(-64)} {Y(46)} L{X(-80)} {Y(46)} Z" fill="{ink("timber")}" stroke="{ink("tallow-3")}" stroke-width="{n(1 * s)}"/>')
    o.append(f'<path d="M{X(-78)} {Y(46)} Q{X(-72)} {Y(56)} {X(-66)} {Y(46)}" fill="none" stroke="{ink("tallow-3")}" stroke-width="{n(1.2 * s)}"/>')
    o.append(f'<path class="yurt-mw__flame" d="M{X(-72)} {Y(30)} Q{X(-67)} {Y(36)} {X(-72)} {Y(44)} Q{X(-77)} {Y(36)} {X(-72)} {Y(30)} Z" fill="{ink("ember-2")}" opacity=".35"/>')
    o.append(f'<path d="M{X(-89)} {Y(40)} L{X(-55)} {Y(40)} M{X(-72)} {Y(57)} L{X(-72)} {Y(23)}" stroke="{ink("tallow-3")}" stroke-width="{n(1.1 * s)}" opacity=".7"/>')
    return "".join(o)


def toadstool(x, y, s=1.0):
    return (f'<path d="M{n(x - 1.6 * s)} {n(y)} L{n(x - 1.2 * s)} {n(y - 8 * s)} L{n(x + 1.2 * s)} {n(y - 8 * s)} L{n(x + 1.6 * s)} {n(y)} Z" fill="{ink("tallow")}"/>'
            f'<path d="M{n(x - 7 * s)} {n(y - 7 * s)} Q{n(x)} {n(y - 18 * s)} {n(x + 7 * s)} {n(y - 7 * s)} Z" fill="{ink("toadstool")}"/>'
            f'<circle cx="{n(x - 2.6 * s)}" cy="{n(y - 10 * s)}" r="{n(1 * s)}" fill="{ink("tallow")}"/>'
            f'<circle cx="{n(x + 2.2 * s)}" cy="{n(y - 11.4 * s)}" r="{n(.9 * s)}" fill="{ink("tallow")}"/>'
            f'<path d="M{n(x - 6 * s)} {n(y - 8.6 * s)} Q{n(x)} {n(y - 20 * s)} {n(x + 6 * s)} {n(y - 8.6 * s)} Q{n(x)} {n(y - 15 * s)} {n(x - 6 * s)} {n(y - 8.6 * s)} Z" fill="{ink("tallow")}" opacity=".85"/>')


def robin(x, y, s=1.0):
    return (f'<rect x="{n(x - 2.5 * s)}" y="{n(y)}" width="{n(5 * s)}" height="{n(40 * s)}" fill="{ink("timber")}"/>'
            f'<path d="M{n(x - 5 * s)} {n(y)} Q{n(x)} {n(y - 5 * s)} {n(x + 5 * s)} {n(y)} Z" fill="{ink("tallow")}"/>'
            f'<ellipse cx="{n(x)}" cy="{n(y - 9 * s)}" rx="{n(7 * s)}" ry="{n(6.4 * s)}" fill="{ink("tallow-3")}"/>'
            f'<path d="M{n(x + 5 * s)} {n(y - 7 * s)} L{n(x + 13 * s)} {n(y - 4 * s)} L{n(x + 5 * s)} {n(y - 4 * s)} Z" fill="{ink("timber")}"/>'
            f'<circle cx="{n(x - 3.4 * s)}" cy="{n(y - 13 * s)}" r="{n(4.4 * s)}" fill="{ink("tallow-3")}"/>'
            f'<ellipse cx="{n(x - 2.6 * s)}" cy="{n(y - 9.4 * s)}" rx="{n(4.6 * s)}" ry="{n(4.4 * s)}" fill="{ink("ember")}"/>'
            f'<circle cx="{n(x - 4.6 * s)}" cy="{n(y - 14 * s)}" r="{n(.8 * s)}" fill="{ink("hearth")}"/>'
            f'<path d="M{n(x - 7.6 * s)} {n(y - 13 * s)} L{n(x - 11 * s)} {n(y - 12.2 * s)} L{n(x - 7.6 * s)} {n(y - 11.6 * s)} Z" fill="{ink("candle")}"/>')


def scene():
    rnd = random.Random(1221)
    o = [f'<rect width="{W}" height="{H}" fill="{ink("hearth")}"/>']
    # two ribbons of northern lights, very faint, low in the sky
    o.append(f'<path d="M-20 150 C120 60 240 170 380 90 S640 60 760 130 L760 170 C640 110 520 180 380 130 S140 190 -20 190 Z" fill="{ink("yurt-fog-mint")}" opacity=".1"/>')
    o.append(f'<path d="M-20 110 C140 40 300 120 430 60 S660 30 760 80 L760 100 C660 60 540 110 430 86 S160 130 -20 140 Z" fill="{ink("yurt-fog-lilac")}" opacity=".1"/>')
    o.append(stars(rnd, 70))
    # the moon, with a ring round it as on a frosty night
    o.append(f'<circle cx="602" cy="74" r="34" fill="none" stroke="{ink("tallow")}" stroke-width="1" opacity=".25"/>')
    o.append(f'<circle cx="602" cy="74" r="20" fill="{ink("tallow")}"/>')
    o.append(f'<circle cx="596" cy="68" r="4" fill="{ink("tallow-2")}" opacity=".5"/><circle cx="608" cy="80" r="2.6" fill="{ink("tallow-2")}" opacity=".5"/>')
    # the far hill and the edge of the wood
    o.append(f'<path d="M0 300 Q160 236 330 270 T720 250 L720 420 L0 420 Z" fill="{ink("tent")}"/>')
    for x, h in ((34, 150), (86, 190), (140, 130), (176, 170), (598, 176), (648, 140), (690, 196)):
        o.append(fir(x, 322 + rnd.uniform(-4, 6), h, rnd))
    # the snow on the ground: a pale field, its drifts, and blue in the hollows
    o.append(f'<path d="M0 318 Q180 296 360 312 T720 306 L720 420 L0 420 Z" fill="{ink("tallow")}"/>')
    o.append(f'<path d="M0 352 Q120 336 260 356 T520 350 T720 362 L720 420 L0 420 Z" fill="{ink("yurt-fog-sky")}" opacity=".22"/>')
    o.append(f'<path d="M0 388 Q200 368 400 392 T720 384 L720 420 L0 420 Z" fill="{ink("yurt-fog-sky")}" opacity=".2"/>')
    # the fairy lights, from the roof to the nearest fir
    o.append(f'<path d="M478 250 Q540 262 598 196" fill="none" stroke="{ink("tallow-3")}" stroke-width="1"/>')
    for i, (x, y) in enumerate(((492, 254), (510, 255), (528, 252), (546, 245), (562, 235), (577, 222), (590, 207))):
        c = ("ember-2", "candle", "yurt-fog-rose", "yurt-fog-mint", "candle", "yurt-fog-sky", "ember-2")[i]
        o.append(f'<circle class="yurt-mw__bulb" cx="{x}" cy="{y}" r="2.6" fill="{ink(c)}" style="animation-delay:{n(i * .6)}s"/>')
    o.append(yurt(352, 338))
    # footprints up to the door, and what stands in the snow
    for i in range(7):
        o.append(f'<ellipse cx="{n(346 + (i % 2) * 12 + i * 3)}" cy="{n(352 + i * 9)}" rx="{n(3.4 + i * .3)}" ry="{n(1.8 + i * .16)}" fill="{ink("yurt-fog-sky")}" opacity=".5"/>')
    o.append(toadstool(236, 352, 1.1) + toadstool(252, 358, .8) + toadstool(470, 356, 1.0))
    o.append(robin(540, 318, 1.0))
    o.append(f'<path d="M190 344 q14 -8 30 0 q-14 4 -30 0 Z" fill="{ink("tallow")}" stroke="{ink("yurt-fog-sky")}" stroke-width=".6" opacity=".9"/>')
    # the snow coming down, far and near
    o.append(flakes(rnd, 70))
    o.append(flakes(rnd, 34, big=True))
    return (f'<svg class="yurt-mw__scene" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">'
            + "".join(o) + "</svg>")


def crown_snow():
    """Snow for the crown at the head of the page: a cap of it on the ring and a
    few flakes coming down past the lantern. In the overlay beside the crown,
    never inside it, because the share card lifts the crown's own markup."""
    rnd = random.Random(2112)
    body = "".join(f'<circle cx="{n(rnd.uniform(4, 196))}" cy="{n(rnd.uniform(0, 110))}" r="{n(rnd.uniform(.7, 1.5))}"/>' for _ in range(26))
    return ('<g class="crown-snow" data-crown-snow hidden>'
            f'<path d="M83 6 Q100 -6 117 6 Q112 2 106 5 Q100 0 94 5 Q88 2 83 6 Z" fill="{ink("tallow")}"/>'
            f'<path d="M10 90 Q30 84 52 88 Q40 92 26 92 Q16 94 10 90 Z M148 88 Q170 84 190 90 Q182 94 172 92 Q158 92 148 88 Z" fill="{ink("tallow")}" opacity=".9"/>'
            f'<g class="crown-snow__fall" fill="{ink("tallow")}" opacity=".85"><g>{body}</g><g transform="translate(0 -110)">{body}</g></g>'
            '</g>')


def globe():
    """The snow globe on the windowsill: the yurt and two firs under glass on a
    wooden foot. Its snow lies where it fell; Shake the snow globe (the page's
    CSS, on a press) throws every flake up to a place of its own and lets it
    come down again, each in its own time. No word is drawn; the brass plate on
    the foot is blank."""
    rnd = random.Random(1900)
    cx, cy, r = 130, 124, 104
    o = ['<defs><clipPath id="yurt-globe-glass"><circle cx="130" cy="124" r="101"/></clipPath></defs>']
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ink("hearth")}" stroke="{ink("tallow-3")}" stroke-width="3"/>')
    o.append('<g clip-path="url(#yurt-globe-glass)">')
    o.append(stars(rnd, 16, w=260, h=110, cls="yurt-globe__star"))
    o.append(f'<path d="M20 196 Q80 170 130 184 T240 178 L240 240 L20 240 Z" fill="{ink("tent")}"/>')
    o.append(fir(62, 196, 74, rnd) + fir(204, 194, 88, rnd))
    o.append(f'<path d="M20 190 Q76 180 130 190 T240 186 L240 240 L20 240 Z" fill="{ink("tallow")}"/>')
    o.append(f'<path d="M20 208 Q90 198 150 210 T240 204 L240 240 L20 240 Z" fill="{ink("yurt-fog-sky")}" opacity=".24"/>')
    o.append(yurt(134, 198, .42, lamp=False))
    flakes_ = []
    for i in range(46):
        # where it lies, on the snow or on the roof, and where a shake throws it
        if i % 5 == 0:
            a = rnd.uniform(-1, 1)
            x, y = 134 + a * 40, 198 - 74 + abs(a) * 26 + rnd.uniform(-2, 2)
        else:
            x, y = rnd.uniform(44, 216), rnd.uniform(196, 214)
        ux, uy = rnd.uniform(40, 220) - x, rnd.uniform(38, 150) - y
        flakes_.append(f'<circle class="yurt-globe__flake" cx="{n(x)}" cy="{n(y)}" r="{n(rnd.uniform(1.3, 2.4))}" '
                       f'style="--ux:{n(ux)}px;--uy:{n(uy)}px;--sx:{n(rnd.uniform(-14, 14))}px;animation-duration:{n(rnd.uniform(9, 16))}s"/>')
    o.append(f'<g fill="{ink("tallow")}">' + "".join(flakes_) + "</g>")
    o.append("</g>")
    # the shine on the glass, and the foot
    o.append(f'<path d="M58 74 Q74 44 108 32" fill="none" stroke="{ink("tallow")}" stroke-width="5" stroke-linecap="round" opacity=".35"/>')
    o.append(f'<path d="M50 96 Q52 88 56 82" fill="none" stroke="{ink("tallow")}" stroke-width="4" stroke-linecap="round" opacity=".28"/>')
    o.append(f'<path d="M52 212 Q130 236 208 212 L222 250 Q130 268 38 250 Z" fill="{ink("timber")}" stroke="{ink("tallow-3")}" stroke-width="1.5"/>')
    o.append(f'<path d="M46 232 Q130 252 214 232" fill="none" stroke="{ink("ember")}" stroke-width="2" opacity=".7"/>')
    o.append(f'<rect x="104" y="238" width="52" height="12" rx="2" fill="{ink("candle")}" opacity=".85"/>')
    return ('<svg class="yurt-globe__art" viewBox="0 0 260 272" aria-hidden="true" focusable="false">' + "".join(o) + "</svg>")
