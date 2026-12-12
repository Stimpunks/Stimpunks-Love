"""The drawings for the three rooms through new ways out of the Faery Yurt:
The Secret Garden, A Midsummer Night's Dream and Avalon (Helen Edgar's asks,
2026-12-11). tools/make-yurt-portals.py puts each room's drawing at the head of
its own page and a small copy of it in the way through on the yurt's page.

Each drawing is in ITS OWN ROOM'S declared inks, by name, and the tool refuses
any other; nothing here is a copy of anybody's illustration, and nobody is
drawn. Every drawing comes out of a fixed seed. No word is drawn: the tool
says in words what each shows.

What changes in a drawing changes by an attribute its room's script sets on a
press (a door open, a season, a boat's place), shown and hidden by that room's
own CSS; `uid` keeps the ids apart when a drawing is used twice on a page.
"""
import math
import random

W, H = 720, 440


def n(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def ink(name):
    return f"var(--{name})"


def pts(ps):
    return " ".join(f"{n(x)},{n(y)}" for x, y in ps)


def leaf(x, y, r, a, col, op=1):
    return (f'<ellipse transform="translate({n(x)} {n(y)}) rotate({n(a)})" rx="{n(r)}" ry="{n(r * .56)}" '
            f'fill="{ink(col)}"' + (f' opacity="{op}"' if op != 1 else "") + "/>")


def flower(x, y, r, col, eye, petals=5):
    o = []
    for k in range(petals):
        a = k * 2 * math.pi / petals - math.pi / 2
        o.append(f'<circle cx="{n(x + r * .62 * math.cos(a))}" cy="{n(y + r * .62 * math.sin(a))}" r="{n(r * .5)}" fill="{ink(col)}"/>')
    o.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r * .3)}" fill="{ink(eye)}"/>')
    return "".join(o)


# ------------------------------------------------------------ THE SECRET GARDEN

def _sg_garden(rnd, uid):
    """What is behind the door, in all four seasons; the page shows one."""
    o = [f'<rect x="250" y="70" width="220" height="330" fill="{ink("sgd-sky")}"/>']
    # the far wall of the garden, and the old tree against it
    o.append(f'<rect x="250" y="196" width="220" height="74" fill="{ink("sgd-brick-2")}"/>')
    o.append(f'<path d="M250 196 H470" stroke="{ink("sgd-stem")}" stroke-width="3"/>')
    o.append(f'<path d="M250 270 H470 V400 H250 Z" fill="{ink("sgd-lawn")}"/>')
    o.append(f'<path d="M338 400 Q352 330 360 272 Q368 330 392 400 Z" fill="{ink("sgd-door")}" opacity=".85"/>')
    trunk = (f'<path d="M420 300 Q414 240 424 196 Q416 170 398 150 M424 196 Q440 168 456 152 M422 220 Q438 206 452 204" '
             f'fill="none" stroke="{ink("sgd-earth")}" stroke-width="7" stroke-linecap="round"/>')
    o.append(trunk)
    o.append(f'<path d="M286 300 V268 M280 268 H292" stroke="{ink("sgd-stem")}" stroke-width="5" stroke-linecap="round"/>'
             f'<ellipse cx="286" cy="266" rx="9" ry="3" fill="{ink("sgd-stem")}"/>')
    # WINTER: a grey mist of sleeping rose stems over everything, and snow on the wall
    w = []
    for _ in range(46):
        x, y = rnd.uniform(254, 466), rnd.uniform(150, 290)
        w.append(f'<path d="M{n(x)} {n(y)} q{n(rnd.uniform(-22, 22))} {n(rnd.uniform(-34, -8))} {n(rnd.uniform(-30, 30))} {n(rnd.uniform(-10, 26))}" '
                 f'fill="none" stroke="{ink("sgd-stem")}" stroke-width="{n(rnd.uniform(.9, 1.8))}" opacity=".85"/>')
    w.append(f'<path d="M250 192 Q300 184 360 190 T470 188 V198 H250 Z" fill="{ink("sgd-snow")}"/>')
    w.append(f'<path d="M250 276 Q320 266 390 274 T470 270 V400 H250 Z" fill="{ink("sgd-snow")}" opacity=".8"/>')
    o.append(f'<g class="sgd-season sgd-season--winter">{"".join(w)}</g>')
    # SPRING: green points, snowdrops, crocuses, daffodils
    s = []
    for _ in range(40):
        x, y = rnd.uniform(256, 464), rnd.uniform(286, 394)
        if 334 < x < 396:
            continue
        s.append(f'<path d="M{n(x)} {n(y)} l-2 -{n(rnd.uniform(7, 13))} l4 {n(rnd.uniform(2, 5))} Z" fill="{ink("sgd-leaf")}"/>')
    for _ in range(18):
        x, y = rnd.choice((rnd.uniform(258, 330), rnd.uniform(400, 462))), rnd.uniform(290, 390)
        kind = rnd.choice(("bloom", "crocus", "snow"))
        s.append(f'<path d="M{n(x)} {n(y)} v-12" stroke="{ink("sgd-leaf")}" stroke-width="1.6"/>')
        if kind == "bloom":
            s.append(flower(x, y - 14, 5.5, "sgd-bloom", "sgd-key", 6))
        elif kind == "crocus":
            s.append(f'<path d="M{n(x - 3.4)} {n(y - 11)} q3.4 -11 6.8 0 q-3.4 4 -6.8 0 Z" fill="{ink("sgd-crocus")}"/>')
        else:
            s.append(f'<path d="M{n(x)} {n(y - 12)} q5 0 5 5 q-3 2 -5 -1 Z" fill="{ink("sgd-snow")}"/>')
    for _ in range(26):
        s.append(leaf(rnd.uniform(392, 466), rnd.uniform(140, 214), 4.5, rnd.uniform(0, 180), "sgd-leaf", .9))
    o.append(f'<g class="sgd-season sgd-season--spring">{"".join(s)}</g>')
    # SUMMER: the roses, everywhere
    su = []
    for _ in range(70):
        su.append(leaf(rnd.uniform(380, 470), rnd.uniform(126, 226), 7, rnd.uniform(0, 180), rnd.choice(("sgd-leaf", "sgd-ivy"))))
    for _ in range(60):
        x, y = rnd.uniform(252, 468), rnd.uniform(170, 284)
        su.append(leaf(x, y, 6, rnd.uniform(0, 180), "sgd-ivy", .9))
    for _ in range(64):
        x, y = rnd.uniform(254, 466), rnd.uniform(150, 292)
        su.append(flower(x, y, rnd.uniform(4, 7), rnd.choice(("sgd-rose", "sgd-rose", "sgd-snow", "sgd-bloom")), "sgd-key"))
    for _ in range(16):
        x, y = rnd.choice((rnd.uniform(258, 330), rnd.uniform(400, 462))), rnd.uniform(300, 392)
        su.append(f'<path d="M{n(x)} {n(y)} v-20" stroke="{ink("sgd-ivy")}" stroke-width="1.8"/>' + flower(x, y - 22, 6, rnd.choice(("sgd-rose", "sgd-crocus", "sgd-snow")), "sgd-bloom"))
    o.append(f'<g class="sgd-season sgd-season--summer">{"".join(su)}</g>')
    # AUTUMN: gold leaves, hips on the stems, leaves on the grass
    a = []
    for _ in range(60):
        a.append(leaf(rnd.uniform(380, 470), rnd.uniform(126, 226), 6.5, rnd.uniform(0, 180), rnd.choice(("sgd-bloom", "sgd-robin", "sgd-key"))))
    for _ in range(30):
        x, y = rnd.uniform(254, 466), rnd.uniform(160, 286)
        a.append(f'<path d="M{n(x)} {n(y)} q{n(rnd.uniform(-18, 18))} {n(rnd.uniform(-26, -6))} {n(rnd.uniform(-24, 24))} {n(rnd.uniform(-8, 20))}" fill="none" stroke="{ink("sgd-stem")}" stroke-width="1.3"/>')
        a.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="2.6" fill="{ink("sgd-robin")}"/>')
    for _ in range(40):
        a.append(leaf(rnd.uniform(254, 466), rnd.uniform(290, 396), 5, rnd.uniform(0, 180), rnd.choice(("sgd-bloom", "sgd-robin", "sgd-key")), .9))
    o.append(f'<g class="sgd-season sgd-season--autumn">{"".join(a)}</g>')
    return "".join(o)


def _robin(x, y, s=1.0, flip=1):
    def X(v):
        return n(x + v * s * flip)

    def Y(v):
        return n(y + v * s)

    return (f'<ellipse cx="{X(0)}" cy="{Y(-9)}" rx="{n(8 * s)}" ry="{n(7 * s)}" fill="{ink("sgd-stem")}"/>'
            f'<path d="M{X(6)} {Y(-8)} L{X(16)} {Y(-4)} L{X(6)} {Y(-3)} Z" fill="{ink("sgd-earth")}"/>'
            f'<circle cx="{X(-4)}" cy="{Y(-14)}" r="{n(5 * s)}" fill="{ink("sgd-stem")}"/>'
            f'<ellipse cx="{X(-3)}" cy="{Y(-9.6)}" rx="{n(5.2 * s)}" ry="{n(5 * s)}" fill="{ink("sgd-robin")}"/>'
            f'<circle cx="{X(-5.6)}" cy="{Y(-15)}" r="{n(.9 * s)}" fill="{ink("sgd-earth")}"/>'
            f'<path d="M{X(-8.8)} {Y(-14)} L{X(-12.6)} {Y(-13)} L{X(-8.8)} {Y(-12.2)} Z" fill="{ink("sgd-key")}"/>'
            f'<path d="M{X(-2)} {Y(-2)} V{Y(2)} M{X(2)} {Y(-2)} V{Y(2)}" stroke="{ink("sgd-earth")}" stroke-width="{n(1.1 * s)}"/>')


def _key(x, y, s=1.0):
    return (f'<g fill="none" stroke="{ink("sgd-key")}" stroke-width="{n(3 * s)}" stroke-linecap="round">'
            f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(7 * s)}"/><path d="M{n(x + 7 * s)} {n(y)} H{n(x + 30 * s)} M{n(x + 24 * s)} {n(y)} v{n(7 * s)} M{n(x + 30 * s)} {n(y)} v{n(9 * s)}"/></g>')


def secret_garden(uid="", season="spring"):
    rnd = random.Random(1911)
    o = [f'<defs><clipPath id="sgd-way{uid}"><path d="M250 400 V150 Q250 70 360 70 Q470 70 470 150 V400 Z"/></clipPath>'
         f'<pattern id="sgd-bricks{uid}" width="44" height="28" patternUnits="userSpaceOnUse">'
         f'<path d="M0 0 H44 M0 14 H44 M0 0 V14 M22 14 V28" fill="none" stroke="{ink("sgd-brick-2")}" stroke-width="2"/></pattern></defs>']
    o.append(f'<rect width="{W}" height="{H}" fill="{ink("sgd-brick")}"/><rect width="{W}" height="{H}" fill="url(#sgd-bricks{uid})"/>')
    o.append(f'<rect y="400" width="{W}" height="40" fill="{ink("sgd-earth")}"/>')
    o.append(f'<rect width="{W}" height="16" fill="{ink("sgd-stem")}"/>')
    # the way through, and the garden behind it
    o.append(f'<g clip-path="url(#sgd-way{uid})">{_sg_garden(rnd, uid)}</g>')
    o.append(f'<path d="M250 400 V150 Q250 70 360 70 Q470 70 470 150 V400" fill="none" stroke="{ink("sgd-stem")}" stroke-width="10"/>')
    # THE DOOR, SHUT: old planks, long iron hinges, a keyhole with light behind it
    shut = [f'<path d="M256 400 V152 Q256 76 360 76 Q464 76 464 152 V400 Z" fill="{ink("sgd-door")}"/>']
    for x in (294, 332, 370, 408, 440):
        shut.append(f'<path d="M{x} 84 V400" stroke="{ink("sgd-door-ink-2")}" stroke-width="1.4" opacity=".55"/>')
    for y in (170, 330):
        shut.append(f'<path d="M256 {y} H410 l10 6 l-10 6 H256 Z" fill="{ink("sgd-earth")}"/>')
    shut.append(f'<circle cx="432" cy="252" r="12" fill="{ink("sgd-earth")}"/>'
                f'<path d="M432 246 a4.4 4.4 0 1 1 .01 0 M429.4 252 L428 262 H436 L434.6 252 Z" fill="{ink("sgd-key")}"/>')
    o.append(f'<g class="sgd-door sgd-door--shut">{"".join(shut)}</g>')
    # THE DOOR, OPEN: swung back against the wall on the left
    o.append(f'<g class="sgd-door sgd-door--open"><path d="M250 400 V150 Q250 120 240 108 L206 140 V410 Z" fill="{ink("sgd-door")}"/>'
             f'<path d="M222 126 V406 M236 114 V402" stroke="{ink("sgd-door-ink-2")}" stroke-width="1.4" opacity=".55"/>'
             f'<path d="M250 172 L210 180 v10 L250 184 Z M250 332 L210 344 v10 L250 344 Z" fill="{ink("sgd-earth")}"/></g>')
    # ivy over the wall, thick at the top and hanging in trails; one curtain of
    # it hangs over the shut door and is lifted away when the door is open
    for tx in (30, 84, 150, 206, 514, 566, 628, 690):
        length = rnd.uniform(90, 250)
        o.append(f'<path d="M{tx} 12 q{n(rnd.uniform(-16, 16))} {n(length / 2)} {n(rnd.uniform(-10, 10))} {n(length)}" fill="none" stroke="{ink("sgd-ivy")}" stroke-width="2.4"/>')
        for k in range(int(length / 13)):
            o.append(leaf(tx + rnd.uniform(-13, 13), 22 + k * 13 + rnd.uniform(-3, 3), rnd.uniform(6, 9), rnd.uniform(0, 180), rnd.choice(("sgd-ivy", "sgd-ivy", "sgd-leaf"))))
    for _ in range(120):
        o.append(leaf(rnd.uniform(0, W), rnd.uniform(4, 44), rnd.uniform(6, 10), rnd.uniform(0, 180), rnd.choice(("sgd-ivy", "sgd-ivy", "sgd-leaf"))))
    curtain = []
    for tx in (268, 300, 338, 372, 404):
        length = rnd.uniform(200, 300)
        curtain.append(f'<path d="M{tx} 70 q{n(rnd.uniform(-14, 14))} {n(length / 2)} {n(rnd.uniform(-10, 10))} {n(length)}" fill="none" stroke="{ink("sgd-ivy")}" stroke-width="2.4"/>')
        for k in range(int(length / 12)):
            curtain.append(leaf(tx + rnd.uniform(-14, 14), 80 + k * 12 + rnd.uniform(-3, 3), rnd.uniform(6, 9.5), rnd.uniform(0, 180), rnd.choice(("sgd-ivy", "sgd-ivy", "sgd-leaf"))))
    o.append(f'<g class="sgd-curtain">{"".join(curtain)}</g>')
    # the robin, in the three places the story puts him, and the key in the earth
    o.append(f'<g class="sgd-robin sgd-robin--wall">{_robin(640, 300, 1.4)}</g>')
    o.append(f'<g class="sgd-robin sgd-robin--earth">{_robin(150, 404, 1.5, -1)}</g>')
    o.append(f'<g class="sgd-robin sgd-robin--door">{_robin(500, 404, 1.5)}</g>')
    o.append(f'<g class="sgd-keylying"><ellipse cx="112" cy="418" rx="42" ry="9" fill="{ink("sgd-brick-2")}"/>{_key(96, 416, 1.0)}</g>')
    # what comes up when somebody asks for a bit of earth: one planting a press, along the foot of the wall
    for i, x in enumerate((196, 536, 44, 596, 148, 690, 92, 500)):
        col = ("sgd-bloom", "sgd-rose", "sgd-crocus", "sgd-snow")[i % 4]
        o.append(f'<g class="sgd-sown"><path d="M{x} 404 V{384 - (i % 3) * 5}" stroke="{ink("sgd-leaf")}" stroke-width="2.2"/>'
                 + leaf(x - 6, 396, 6, -30, "sgd-leaf") + leaf(x + 6, 394, 6, 30, "sgd-leaf")
                 + flower(x, 378 - (i % 3) * 5, 7, col, "sgd-key", 6 if i % 2 else 5) + "</g>")
    # a spade left standing in the bed, and the first green points along the foot of the wall
    o.append(f'<path d="M640 404 V300 M630 300 H650" stroke="{ink("sgd-stem")}" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M631 404 H649 V430 Q640 440 631 430 Z" fill="{ink("sgd-stem")}"/>')
    for _ in range(26):
        x = rnd.choice((rnd.uniform(10, 236), rnd.uniform(484, 620), rnd.uniform(660, 712)))
        o.append(f'<path d="M{n(x)} 404 l-2 -{n(rnd.uniform(6, 12))} l4 {n(rnd.uniform(2, 5))} Z" fill="{ink("sgd-leaf")}"/>')
    return (f'<svg class="sgd-scene" viewBox="0 0 {W} {H}" data-season="{season}" aria-hidden="true" focusable="false">' + "".join(o) + "</svg>")


# -------------------------------------------------- A MIDSUMMER NIGHT'S DREAM

def midsummer(uid=""):
    rnd = random.Random(1595)
    o = [f'<defs><linearGradient id="mnd-sky{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ink("mnd-deep")}"/>'
         f'<stop offset=".62" stop-color="{ink("mnd-night")}"/><stop offset=".86" stop-color="{ink("mnd-bower")}"/>'
         f'<stop offset="1" stop-color="{ink("mnd-afterglow")}"/></linearGradient></defs>']
    o.append(f'<rect width="{W}" height="{H}" fill="url(#mnd-sky{uid})"/>')
    for i in range(80):
        x, y = rnd.uniform(4, W - 4), rnd.uniform(4, 230)
        o.append(f'<circle class="mnd-star" cx="{n(x)}" cy="{n(y)}" r="{rnd.choice((.7, .9, 1.2, 1.6))}" fill="{ink("mnd-moon")}" '
                 f'opacity="{rnd.choice((".5", ".7", ".95"))}" style="animation-delay:{n(rnd.uniform(0, 6))}s"/>')
    # a thin new moon: the play begins four days before one
    o.append(f'<circle cx="548" cy="86" r="26" fill="{ink("mnd-moon")}"/><circle cx="560" cy="78" r="25" fill="{ink("mnd-deep")}"/>')
    # the wood on both sides, and the far glow of the shortest night
    o.append(f'<path d="M0 330 Q90 300 180 318 T360 306 T540 316 T720 300 V440 H0 Z" fill="{ink("mnd-deep")}" opacity=".7"/>')
    for x, hh, wd in ((-10, 400, 150), (70, 300, 110), (640, 360, 150), (720, 420, 170), (585, 250, 90)):
        o.append(f'<path d="M{x - 10} 440 Q{x - 6} {440 - hh * .5} {x} {440 - hh * .72} Q{x + 8} {440 - hh * .5} {x + 12} 440 Z" fill="{ink("mnd-deep")}"/>')
        for k in range(7):
            a = k / 7 * math.pi * 2
            o.append(f'<ellipse cx="{n(x + wd * .34 * math.cos(a))}" cy="{n(440 - hh * .78 + wd * .24 * math.sin(a))}" rx="{n(wd * .32)}" ry="{n(wd * .24)}" fill="{ink("mnd-deep")}"/>')
    # THE BANK: a mound of thyme, with the woodbine arched over it
    o.append(f'<path d="M110 440 Q170 322 360 300 Q550 322 610 440 Z" fill="{ink("mnd-leaf")}"/>')
    o.append(f'<path d="M150 440 Q200 350 360 330 Q520 350 570 440 Z" fill="{ink("mnd-bower")}" opacity=".45"/>')
    o.append(f'<path d="M150 420 Q130 240 250 170 Q360 110 470 170 Q590 240 570 420" fill="none" stroke="{ink("mnd-leaf")}" stroke-width="7" stroke-linecap="round"/>')
    o.append(f'<path d="M190 400 Q180 260 280 196 Q360 150 440 196 Q540 260 530 400" fill="none" stroke="{ink("mnd-leaf")}" stroke-width="4" stroke-linecap="round" opacity=".8"/>')
    for i in range(90):
        t = rnd.uniform(0, 1)
        a = math.pi * (1 - t)
        rx = rnd.choice(((212, 250), (172, 210)))
        x = 360 + rx[0] * math.cos(a)
        y = 410 - rx[1] * math.sin(a) * rnd.uniform(.96, 1.04)
        o.append(leaf(x + rnd.uniform(-10, 10), y + rnd.uniform(-8, 8), rnd.uniform(6, 9), rnd.uniform(0, 180), "mnd-leaf"))
    for i in range(26):
        a = math.pi * (1 - rnd.uniform(.04, .96))
        x, y = 360 + 212 * math.cos(a) + rnd.uniform(-12, 12), 410 - 250 * math.sin(a) + rnd.uniform(-10, 10)
        # woodbine: a cream trumpet with pink at its throat
        o.append(f'<path d="M{n(x)} {n(y)} q-7 -9 -12 -3 q5 -1 6 6 q3 -6 9 -2 q-1 -5 -3 -1 Z" fill="{ink("mnd-woodbine")}"/><circle cx="{n(x)}" cy="{n(y)}" r="2" fill="{ink("mnd-eglantine")}"/>')
    for i in range(14):
        a = math.pi * (1 - rnd.uniform(.06, .94))
        x, y = 360 + 172 * math.cos(a) + rnd.uniform(-10, 10), 410 - 210 * math.sin(a) + rnd.uniform(-8, 8)
        o.append(flower(x, y, rnd.uniform(6, 8), rnd.choice(("mnd-musk", "mnd-eglantine")), "mnd-oxlip"))
    # thyme in drifts of small purple, oxlips standing above it, violets nodding at the foot
    for i in range(170):
        x = rnd.uniform(140, 580)
        top = 300 + ((x - 360) / 250) ** 2 * 130
        y = rnd.uniform(top + 8, 438)
        o.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(rnd.uniform(1.4, 2.6))}" fill="{ink("mnd-thyme")}" opacity="{rnd.choice((".7", ".9", "1"))}"/>')
    for i in range(16):
        x = rnd.uniform(170, 550)
        top = 300 + ((x - 360) / 250) ** 2 * 130
        y = rnd.uniform(top + 26, 430)
        o.append(f'<path d="M{n(x)} {n(y)} V{n(y - 22)}" stroke="{ink("mnd-leaf")}" stroke-width="1.6"/>')
        for k in (-1, 0, 1):
            o.append(f'<circle cx="{n(x + k * 4.4)}" cy="{n(y - 24 - abs(k) * -1.5)}" r="3" fill="{ink("mnd-oxlip")}"/>')
    for i in range(18):
        x, y = rnd.uniform(120, 600), rnd.uniform(404, 436)
        o.append(f'<path d="M{n(x)} {n(y)} q2 -12 9 -12" fill="none" stroke="{ink("mnd-leaf")}" stroke-width="1.4"/>'
                 f'<path d="M{n(x + 9)} {n(y - 12)} q5 -1 5 5 q-4 3 -7 -1 Z" fill="{ink("mnd-violet")}"/>')
    # the bed in the middle of the bank, a petal for a pillow, and nobody in it
    o.append(f'<ellipse cx="360" cy="392" rx="84" ry="20" fill="{ink("mnd-deep")}" opacity=".55"/>')
    o.append(f'<path d="M286 388 Q360 362 434 388 Q360 404 286 388 Z" fill="{ink("mnd-woodbine")}" opacity=".9"/>'
             f'<path d="M286 388 Q312 372 330 386 Q308 396 286 388 Z" fill="{ink("mnd-eglantine")}"/>')
    # one flower apart, at the front: love-in-idleness
    o.append(f'<g class="mnd-idleness"><path d="M96 436 q4 -26 -2 -44" fill="none" stroke="{ink("mnd-leaf")}" stroke-width="2"/>'
             f'<circle cx="88" cy="386" r="7" fill="{ink("mnd-violet")}"/><circle cx="100" cy="386" r="7" fill="{ink("mnd-violet")}"/>'
             f'<circle cx="86" cy="397" r="6.4" fill="{ink("mnd-musk")}"/><circle cx="102" cy="397" r="6.4" fill="{ink("mnd-musk")}"/>'
             f'<circle cx="94" cy="403" r="7" fill="{ink("mnd-oxlip")}"/><circle cx="94" cy="394" r="2.4" fill="{ink("mnd-deep")}"/></g>')
    # the glow-worms, unlit until asked: each a small lamp in the thyme
    for i in range(22):
        x = rnd.uniform(130, 590)
        top = 300 + ((x - 360) / 250) ** 2 * 130
        y = rnd.uniform(top + 12, 434)
        o.append(f'<circle class="mnd-worm__halo" cx="{n(x)}" cy="{n(y)}" r="9" fill="{ink("mnd-glow")}" opacity="0"/>'
                 f'<circle class="mnd-worm" cx="{n(x)}" cy="{n(y)}" r="2.2" fill="{ink("mnd-glow")}" opacity=".25" style="animation-delay:{n(rnd.uniform(0, 5))}s"/>')
    return (f'<svg class="mnd-scene" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">' + "".join(o) + "</svg>")


# --------------------------------------------------------------------- AVALON

def _isle(rnd):
    o = [f'<path d="M250 250 Q300 236 340 196 Q372 150 396 150 Q424 150 452 200 Q486 238 540 250 Z" fill="{ink("avl-deep")}"/>']
    # the tower on the tor
    o.append(f'<path d="M389 150 V122 H403 V150 Z M389 122 l2 -5 h3 v5 M398 122 v-5 h3 l2 5" fill="{ink("avl-deep")}"/>')
    # terraces round the hill
    for k, y in enumerate((212, 228, 242)):
        o.append(f'<path d="M{304 - k * 18} {y} Q396 {y - 12} {492 + k * 16} {y}" fill="none" stroke="{ink("avl-water")}" stroke-width="1" opacity=".5"/>')
    # the apple trees along the shore, in blossom
    for x in (266, 296, 330, 468, 498, 526):
        o.append(f'<path d="M{x} 252 V236" stroke="{ink("avl-barge")}" stroke-width="2.4"/>')
        for _ in range(9):
            o.append(f'<circle cx="{n(x + rnd.uniform(-11, 11))}" cy="{n(232 + rnd.uniform(-9, 7))}" r="{n(rnd.uniform(4, 6.4))}" fill="{ink(rnd.choice(("avl-blossom", "avl-blossom", "avl-isle", "avl-leaf")))}"/>')
    return "".join(o)


def avalon(uid=""):
    rnd = random.Random(1136)
    o = [f'<defs><linearGradient id="avl-sky{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ink("avl-water")}"/>'
         f'<stop offset=".5" stop-color="{ink("avl-mist")}"/><stop offset=".58" stop-color="{ink("avl-isle")}"/>'
         f'<stop offset="1" stop-color="{ink("avl-water")}"/></linearGradient></defs>']
    o.append(f'<rect width="{W}" height="{H}" fill="url(#avl-sky{uid})"/>')
    # the sun, just up behind the mist, and its road across the water
    o.append(f'<circle cx="396" cy="214" r="66" fill="{ink("avl-gold")}" opacity=".22"/><circle cx="396" cy="214" r="38" fill="{ink("avl-gold")}" opacity=".5"/>'
             f'<circle cx="396" cy="214" r="22" fill="{ink("avl-isle")}"/>')
    o.append(f'<path d="M372 256 L420 256 L470 440 L322 440 Z" fill="{ink("avl-gold")}" opacity=".16"/>')
    # far shores, pale
    o.append(f'<path d="M0 248 Q60 232 130 244 Q170 250 200 252 H0 Z M560 252 Q620 238 680 242 Q704 244 720 240 V252 Z" fill="{ink("avl-water")}"/>')
    # THE ISLE, and the same isle upside down in the still water
    o.append(f'<g>{_isle(rnd)}</g>')
    o.append(f'<g transform="translate(0 504) scale(1 -1)" opacity=".3">{_isle(random.Random(7))}</g>')
    # the mist lying in bands on the water
    for y, wd, op in ((246, 560, .85), (262, 700, .6), (286, 620, .45), (318, 720, .3), (360, 660, .22)):
        x = rnd.uniform(-60, 60)
        o.append(f'<path d="M{n(360 - wd / 2 + x)} {y} q{n(wd / 4)} -9 {n(wd / 2)} 0 t{n(wd / 2)} 0 q-{n(wd / 4)} 12 -{n(wd / 2)} 4 t-{n(wd / 2)} -4 Z" fill="{ink("avl-isle")}" opacity="{op}"/>')
    # THE BARGE, in the four places a crossing has; the page shows one
    def barge(x, y, s):
        return (f'<path d="M{n(x - 52 * s)} {n(y)} Q{n(x)} {n(y + 20 * s)} {n(x + 56 * s)} {n(y - 4 * s)} L{n(x + 66 * s)} {n(y - 16 * s)} Q{n(x)} {n(y + 6 * s)} {n(x - 62 * s)} {n(y - 10 * s)} Z" fill="{ink("avl-barge")}"/>'
                f'<path d="M{n(x + 10 * s)} {n(y)} V{n(y - 46 * s)}" stroke="{ink("avl-barge")}" stroke-width="{n(2.4 * s)}"/>'
                f'<circle cx="{n(x + 10 * s)}" cy="{n(y - 50 * s)}" r="{n(9 * s)}" fill="{ink("avl-gold")}" opacity=".35"/>'
                f'<circle cx="{n(x + 10 * s)}" cy="{n(y - 50 * s)}" r="{n(4.4 * s)}" fill="{ink("avl-gold")}"/>'
                f'<path d="M{n(x - 60 * s)} {n(y + 14 * s)} Q{n(x)} {n(y + 30 * s)} {n(x + 64 * s)} {n(y + 12 * s)}" fill="none" stroke="{ink("avl-deep")}" stroke-width="{n(1.2 * s)}" opacity=".6"/>')
    for k, (x, y, s) in enumerate(((150, 404, 1.25), (270, 352, .9), (350, 306, .6), (402, 270, .36))):
        o.append(f'<g class="avl-barge avl-barge--{k}">{barge(x, y, s)}</g>')
    # THE ARM out of the lake with the sword, there only when the sword is given back
    o.append(f'<g class="avl-arm"><path d="M586 372 q6 -40 2 -74" fill="none" stroke="{ink("avl-isle")}" stroke-width="13" stroke-linecap="round"/>'
             f'<path d="M586 372 q6 -40 2 -74" fill="none" stroke="{ink("avl-deep")}" stroke-width="1.4" opacity=".5"/>'
             f'<path d="M588 300 V206" stroke="{ink("avl-deep")}" stroke-width="5" stroke-linecap="round"/>'
             f'<path d="M588 300 V214" stroke="{ink("avl-isle")}" stroke-width="2"/>'
             f'<path d="M572 292 H604" stroke="{ink("avl-gold")}" stroke-width="5" stroke-linecap="round"/><circle cx="588" cy="306" r="4" fill="{ink("avl-gold")}"/>'
             f'<ellipse cx="586" cy="374" rx="30" ry="6" fill="none" stroke="{ink("avl-deep")}" stroke-width="1.4" opacity=".7"/>'
             f'<ellipse cx="586" cy="374" rx="52" ry="10" fill="none" stroke="{ink("avl-deep")}" stroke-width="1" opacity=".45"/></g>')
    # reeds at the near shore
    for side in (0, 1):
        for _ in range(22):
            x = rnd.uniform(0, 120) if side == 0 else rnd.uniform(600, 720)
            h = rnd.uniform(40, 120)
            o.append(f'<path d="M{n(x)} 440 q{n(rnd.uniform(-8, 8))} -{n(h * .6)} {n(rnd.uniform(-12, 12))} -{n(h)}" fill="none" stroke="{ink("avl-leaf")}" stroke-width="{n(rnd.uniform(1.4, 2.6))}" stroke-linecap="round"/>')
            if rnd.random() < .4:
                o.append(f'<ellipse cx="{n(x + rnd.uniform(-6, 6))}" cy="{n(440 - h + 8)}" rx="3" ry="10" fill="{ink("avl-barge")}"/>')
    return (f'<svg class="avl-scene" viewBox="0 0 {W} {H}" aria-hidden="true" focusable="false">' + "".join(o) + "</svg>")


SCENES = {"sgd": secret_garden, "mnd": midsummer, "avl": avalon}
