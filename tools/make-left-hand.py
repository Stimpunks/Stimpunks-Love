#!/usr/bin/env python3
"""The Left Hand of Darkness, a room about Ursula K. Le Guin and her novel,
between Ryan Boren's Solarpunk Hermitage and Helen Edgar's Faery Yurt.

Helen's asks, 2026-12-16: "Create a new room ABOUT URSULA LE GUIN AND LEFT HAND
DARKNESS" and "CONNECT FROM RYANS ROOM TO MY FAERY YURT". Its data is
data/the-left-hand-of-darkness.json; the quotations' rules are
tools/yurt_rooms.py's.

It writes the-left-hand-of-darkness.html between its left-hand markers.

WHAT IT HOLDS, each a refusal:

  * NO LINE OF THE NOVEL IS ON THE PAGE, the line its title comes from
    included. The novel is Ursula K. Le Guin's and in copyright, so the only
    quotations are the two in `quotes`, each found word for word in its Project
    Gutenberg text (--verify looks again). A blockquote that is not one of
    those is refused, and so is a quotation mark in the room's own words.
  * EVERY FACT LINKS THE WIKIPEDIA ARTICLE IT WAS READ IN, the novel's or
    Le Guin's, and no other page is a source.
  * THE PAGE IS TWO HALVES, LIGHT THEN DARK, AND EACH HOLDS ONE SPOT OF THE
    OTHER: one dark card in the light half and one light card in the dark.
  * THE ROOM SAYS WHAT IT WILL NOT PRETEND: that no line of the novel is
    printed, that nobody is drawn, that it does not say how the book ends, and
    that nobody in the book is diagnosed. Its own words never give the envoy,
    Estraven or the people of Gethen a diagnosis or one of our identities.
  * IT LINKS BOTH ENDS, the Solarpunk Hermitage and the Faery Yurt, and both
    link back.
  * IT SAYS THE NOVEL IS RYAN BOREN'S FAVOURITE BOOK, Helen's word and her ask
    the same day ("make a note to say this is ryans favourite book"), at the
    top and at his end of the crossing.
  * EVERY PHOTOGRAPH IS A REAL ONE FROM WIKIMEDIA COMMONS, credited under
    itself, with nobody in it (tools/yurt_rooms.py's rules), and none is a
    picture of the book.
  * EVERY FILM SAYS HOW LONG IT RUNS BEFORE THE PRESS, and every id is
    YouTube's shape.
  * THE DRAWING'S STARS COME AND GO ONLY AT MAX GLITTER, and the page has no
    script of its own: it keeps nothing and sends nothing.
  * ONLY ONE PLAYER PLAYS AT A TIME (data-embed-one on the body).
  * IT IS WALKED INTO ON BOTH 3D STREETS (cel-in- and walk-the-left-hand-of-
    darkness.js): both keep the way on to Ryan's hermitage, neither carries a
    line of the novel, and the yurt's and the hermitage's own 3D files each
    keep a way into it.

Never hand-edit between the markers.
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yurt_rooms  # noqa: E402
from yurt_rooms import ROOT, esc, swap  # noqa: E402

DATA = yurt_rooms.load("the-left-hand-of-darkness.json")
PAGE = ROOT / "the-left-hand-of-darkness.html"
CSS = (ROOT / "love.css").read_text()
room = yurt_rooms.Room("The Left Hand of Darkness", "lhd-", DATA)
YT = re.compile(r"^[A-Za-z0-9_-]{11}$")
RUNS = re.compile(r"^(\d{1,2}:)?\d{1,2}:\d{2}$")
SOURCES = {"https://en.wikipedia.org/wiki/The_Left_Hand_of_Darkness": "Wikipedia (the novel)",
           "https://en.wikipedia.org/wiki/Ursula_K._Le_Guin": "Wikipedia (Ursula K. Le Guin)"}
# Lines of the novel that circulate, the first of them the one its title comes
# from. None goes on the page, in a quotation or out of one.
HERS = re.compile(r"light is the left hand|right hand of light|truth is a matter of the imagination|"
                  r"the king was pregnant|it is good to have an end to journey", re.I)
# Nobody in the book is handed a diagnosis or one of our identities.
LABEL = re.compile(r"\b(Ai|Genly|envoy|Estraven|Gethenians?|people of Gethen)\b[^.]{0,40}\b(is|are|was|were|must be|reads? as)\b"
                   r"[^.]{0,20}\b(autistic|neurodivergent|ADHD|non-binary|nonbinary|trans|transgender|intersex|agender)\b", re.I)


BOARDS_JS = re.compile(r"(/\* lhd:boards:begin \*/\n).*?(\n[ \t]*/\* lhd:boards:end \*/)", re.S)


def boards():
    """The words of each board lifted off the page, for a headset, which shows
    no lifted page: cel-in-the-left-hand-of-darkness.js stands them as a
    plaque where each board stands, so on a screen the page's own board covers
    it. Out of the same data the page is built from, never typed into the 3D
    file; `night` says which half's ground and ink the plaque wears."""
    V, O = DATA["voice"], DATA["ours"]
    def part(key, title, night):
        P = DATA[key]
        b = yurt_rooms.headset_board(title, [P["intro"]] + P["facts"])
        b["night"] = night
        return b
    voice = yurt_rooms.headset_board("In her own voice", [V["intro"], "Every film plays on the page itself, at the light end, which a headset reads to you."]
                                     + [f'{v["title"]} ({v["runtime"]})' for v in V["interviews"] + V["films"]])
    voice["night"] = True
    reading = yurt_rooms.headset_board("Why it belongs on this street", [O["intro"]] + O["points"])
    reading["night"] = True
    ice = yurt_rooms.headset_board("The ice", [DATA["ice"]["intro"]] + [f'{p["name"]}: {p["says"]}' for p in DATA["ice"]["plates"]] + [DATA["ice"]["fine"]])
    ice["night"] = False
    return {
        ".lhd-card.lhd-voice": voice,
        ".lhd-card.lhd-reading": reading,
        ".lhd-card.lhd-he": part("he", "Everybody was called he", True),
        ".lhd-card.lhd-spot--dark": part("crossing", "The crossing", True),
        ".lhd-card.lhd-ice": ice,
        ".lhd-card.lhd-book": part("book", "The book", False),
        ".lhd-card.lhd-author": part("author", "Ursula K. Le Guin", False),
        ".lhd-card.lhd-world": part("world", "Gethen and the worlds round it", False),
    }


def spoken(runtime):
    p = [int(x) for x in runtime.split(":")]
    s = sum(v * 60 ** i for i, v in enumerate(reversed(p)))
    h, m = s // 3600, round((s % 3600) / 60)
    if h:
        return f"{h} hr {m} min" if m else f"{h} hr"
    return f"{m} min" if m else "under a minute"


def own(where, texts):
    """The room's own sentences: the shared sweep, and this room's two."""
    room.words(where, texts)
    for s in texts:
        m = HERS.search(s or "")
        if m:
            room.refuse(f"{where}: {m.group(0)!r} is a line of the novel. No line of it goes on the page.")
        m = LABEL.search(s or "")
        if m:
            room.refuse(f"{where}: {m.group(0)!r} gives somebody in the book a diagnosis or an identity of ours.")


def src(url, where):
    if url not in SOURCES:
        room.refuse(f"{where}: {url!r} is not one of the pages this room's facts were read on.")
        return ""
    return f' <a class="lhd-src" href="{esc(url)}">Read on {esc(SOURCES[url])}</a>'


def art():
    """The crossing, drawn from a fixed seed in the room's declared inks, by
    class: day on the left and night on the right, parted by one curved line;
    Ryan's cabin on wheels at the light end and Helen's yurt at the dark end;
    the ice between them, a tent and a sledge at the middle of it, and two sets
    of tracks side by side the whole way; sun dogs round the sun on the light
    side and the northern lights hanging over the dark. No word in it, and
    nobody."""
    r = random.Random(1969)
    W, H = 1200, 400
    out = [f'<svg class="lhd-art" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of a crossing over ice. The left half of the sky is pale daylight and the right half is night with stars and a round moon, and one curved line parts them like the line through a yin and yang. At the far left a small cabin on wheels with panels on its roof and three sunflowers; at the far right a round tent with a lit doorway. Between them a wide sheet of white ice with long cracks in it, a small dark tent and a sledge at the middle, and two sets of tracks running side by side from one end to the other. Nobody is in it. A ring of pale light with a bright point on either side circles the sun, and soft curtains of the northern lights hang over the night.">',
           f'<rect class="lhd-art__day" width="{W}" height="{H}"/>',
           # the night half: everything right of an S-curve down the middle
           f'<path class="lhd-art__night" d="M600 0 C700 60 720 130 600 170 C480 210 500 280 600 310 V{H} H{W} V0 Z"/>']
    for _ in range(70):
        x, y = r.uniform(640, W - 10), r.uniform(8, 250)
        if x < 720 and 40 < y < 160:
            continue
        out.append(f'<circle class="lhd-art__star lhd-art__star--{r.randrange(3)}" cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(.8, 2.1):.1f}"/>')
    # the light spot in the dark, and the dark spot in the light
    out.append('<circle class="lhd-art__moon" cx="930" cy="92" r="30"/>')
    out.append('<circle class="lhd-art__spot" cx="300" cy="92" r="30"/>')
    # sun dogs: a ring of ice-light round the spot, and a bright point either side
    out.append('<circle class="lhd-art__halo" cx="300" cy="92" r="64"/>')
    for x in (236, 364):
        out.append(f'<ellipse class="lhd-art__dog" cx="{x}" cy="92" rx="7" ry="11"/>')
    # aurora: soft curtains hanging over the night half, behind the moon
    for i, (x0, y0, w, h) in enumerate(((680, 40, 210, 120), (800, 20, 260, 150), (960, 46, 220, 110))):
        out.append(f'<path class="lhd-art__aurora lhd-art__aurora--{i}" d="M{x0} {y0 + h} C{x0 + w * .25:.0f} {y0 + h * .2:.0f} {x0 + w * .55:.0f} {y0 + h * .9:.0f} {x0 + w} {y0} L{x0 + w} {y0 + 26} C{x0 + w * .6:.0f} {y0 + h + 10:.0f} {x0 + w * .3:.0f} {y0 + h * .45:.0f} {x0} {y0 + h + 30} Z"/>')
    # far hills, each in its own half's ink
    out.append('<path class="lhd-art__far" d="M0 300 Q90 262 180 288 T360 276 T520 292 L600 300 V330 H0 Z"/>')
    out.append(f'<path class="lhd-art__farn" d="M600 300 L690 286 Q780 262 880 284 T1060 272 T{W} 290 V330 H600 Z"/>')
    # the ice, and the shade under its near edge
    out.append(f'<path class="lhd-art__ice" d="M0 310 Q300 296 600 306 T{W} 304 V{H} H0 Z"/>')
    for x0, y0, dx, dy in ((150, 352, 70, 18), (410, 372, -50, 14), (700, 350, 60, 22), (890, 378, -64, 12), (1040, 346, 48, 20), (520, 338, 36, 10)):
        out.append(f'<path class="lhd-art__crack" d="M{x0} {y0} l{dx * .4:.0f} {dy * .7:.0f} l{dx * .3:.0f} {-dy * .3:.0f} l{dx * .3:.0f} {dy * .6:.0f}"/>')
    # the two sets of tracks, side by side from one end to the other
    out.append('<path class="lhd-art__track" d="M118 326 C300 316 470 334 590 322 S900 312 1076 324"/>')
    out.append('<path class="lhd-art__track" d="M118 334 C300 324 470 342 590 330 S900 320 1076 332"/>')
    # Ryan's cabin on wheels, at the light end
    out.append('<g class="lhd-art__cabin"><path d="M40 318 V280 H112 V318 Z"/><path d="M34 280 L60 262 H118 L112 280 Z"/><circle cx="56" cy="322" r="7"/><circle cx="96" cy="322" r="7"/></g>')
    out.append('<path class="lhd-art__panel" d="M64 264 H112 L108 276 H52 Z"/><rect class="lhd-art__pane" x="52" y="290" width="16" height="14"/>')
    for x in (128, 140, 152):
        out.append(f'<path class="lhd-art__stem" d="M{x} 322 V{300 - (x % 3) * 4}"/><circle class="lhd-art__flower" cx="{x}" cy="{296 - (x % 3) * 4}" r="5.5"/>')
    # Helen's yurt, at the dark end
    out.append('<g class="lhd-art__yurt"><path d="M1082 322 V290 Q1128 250 1174 290 V322 Z"/><path d="M1082 290 H1174"/></g>')
    out.append('<path class="lhd-art__glow" d="M1118 322 V300 Q1128 288 1138 300 V322 Z"/>')
    # the tent and the sledge, at the middle of the ice
    out.append('<path class="lhd-art__tent" d="M560 322 L590 284 L620 322 Z"/><path class="lhd-art__glow" d="M585 322 L590 308 L595 322 Z"/>')
    out.append('<path class="lhd-art__sledge" d="M632 320 H676 M636 320 Q630 320 628 314 M640 320 V312 H670 V320"/>')
    out.append("</svg>")
    return "".join(out)


def end_art(which):
    """A small picture for each end: a sun-disc over a cabin, a moon over a tent."""
    if which == "light":
        return ('<svg class="lhd-end__art lhd-end__art--light" viewBox="0 0 120 90" aria-hidden="true" focusable="false">'
                '<rect class="lhd-art__day" width="120" height="90"/><circle class="lhd-art__spot" cx="92" cy="24" r="10"/>'
                '<rect class="lhd-art__ice" y="70" width="120" height="20"/>'
                '<g class="lhd-art__cabin"><path d="M26 68 V42 H82 V68 Z"/><path d="M20 42 L40 28 H88 L82 42 Z"/><circle cx="40" cy="71" r="6"/><circle cx="70" cy="71" r="6"/></g>'
                '<path class="lhd-art__panel" d="M44 30 H84 L80 40 H34 Z"/></svg>')
    return ('<svg class="lhd-end__art lhd-end__art--dark" viewBox="0 0 120 90" aria-hidden="true" focusable="false">'
            '<rect class="lhd-art__night" width="120" height="90"/><circle class="lhd-art__moon" cx="28" cy="24" r="10"/>'
            '<rect class="lhd-art__ice" y="70" width="120" height="20"/>'
            '<g class="lhd-art__yurt"><path d="M30 70 V46 Q62 16 94 46 V70 Z"/><path d="M30 46 H94"/></g>'
            '<path class="lhd-art__glow" d="M55 70 V54 Q62 46 69 54 V70 Z"/></svg>')


def screen(v, where):
    """One film: a 16:9 plate that says how long before the press."""
    if not YT.match(v.get("id", "")):
        room.refuse(f"{where}: {v.get('id')!r} is not a YouTube id, and the button would never become a player.")
    if not RUNS.match(v.get("runtime", "")):
        room.refuse(f"{where}: {v.get('title', '')[:50]!r} has no runtime. Every button says how long before the press.")
        return ""
    for k in ("title", "channel", "says"):
        if not v.get(k):
            room.refuse(f"{where}: a film with no {k}.")
    own(where, [v.get("says", "")])
    return (f'<li class="lhd-screen"><h3 class="lhd-screen__name">{esc(v["title"])}</h3>'
            f'<button type="button" class="facade" data-embed-id="{esc(v["id"])}" data-embed-title="{esc(v["title"])}, from {esc(v["channel"])}">Play &mdash; {esc(v["runtime"])} <span class="lhd-screen__long">(about {spoken(v["runtime"])})</span></button>'
            f'<p class="lhd-screen__by">From {esc(v["channel"])}.</p><p class="lhd-screen__says">{esc(v["says"])}</p></li>')


def facts(part, where):
    out = []
    for f in part["facts"]:
        own(where, [f])
        out.append(f"<li>{esc(f)}</li>")
    return "\n      ".join(out), src(part.get("source", ""), where)


def card(cls, hid, title, part, where, extra=""):
    own(where, [part["intro"], part.get("fine", "")])
    lis, link = facts(part, where)
    fine = f'\n    <p class="lhd-fine">{esc(part["fine"])}</p>' if part.get("fine") else ""
    return f"""
  <section class="lhd-card {cls}" aria-labelledby="{hid}">
    <h2 id="{hid}">{esc(title)}</h2>
    <p>{esc(part['intro'])}</p>
    <ul class="lhd-facts">
      {lis}
    </ul>
    <p class="lhd-read">{link.strip()}</p>{fine}{extra}
  </section>"""


def ice():
    """The real ice, in the light half: photographs, each credited under itself."""
    I = DATA["ice"]
    own("the ice", [I["intro"], I["fine"]])
    plates = []
    for p in I["plates"]:
        own(p["name"], [p["name"], p["says"]])
        wide = " lhd-plate--wide" if DATA["pictures"].get(p["picture"], {}).get("big") else ""
        plates.append(f'<li class="lhd-plate{wide}"><h3 class="lhd-plate__name">{esc(p["name"])}</h3>{room.picture(p["picture"])}<p class="lhd-plate__says">{esc(p["says"])}</p></li>')
    nl = "\n      "
    return f"""
  <section class="lhd-card lhd-card--day lhd-ice" aria-labelledby="the-ice">
    <h2 id="the-ice">The ice</h2>
    <p>{esc(I['intro'])}</p>
    <ul class="lhd-plates">
      {nl.join(plates)}
    </ul>
    <p class="lhd-fine">{esc(I['fine'])}</p>
  </section>"""


def sky():
    """One photograph of the night, in the dark half."""
    S = DATA["sky"]
    own("the night sky", [S["name"], S["says"]] + [m["says"] for m in S.get("more", [])])
    more = "".join(f'\n    {room.picture(m["picture"])}\n    <p class="lhd-plate__says">{esc(m["says"])}</p>' for m in S.get("more", []))
    return f"""
  <section class="lhd-card lhd-card--night lhd-sky" aria-labelledby="the-dark-end">
    <h2 id="the-dark-end">{esc(S['name'])}</h2>
    {room.picture(S['picture'])}
    <p class="lhd-plate__says">{esc(S['says'])}</p>{more}
  </section>"""


def dial(words):
    return f"""
  <section class="lhd-dialbox">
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
    r, O, V, E = DATA["room"], DATA["ours"], DATA["voice"], DATA["ends"]
    if "favourite book" not in r.get("favourite", "") or "favourite book" not in E["light"]["says"]:
        room.refuse("the room no longer says The Left Hand of Darkness is Ryan Boren's favourite book (Helen's word, 2026-12-16).")
    own("the room", [DATA["intro"], r["favourite"], r["note"], r["eyebrow"], r["back"], r["dial"], r["credits"], O["intro"], V["intro"],
                     V["interviews_intro"], V["films_intro"], E["intro"], E["light"]["says"], E["light"]["link"],
                     E["dark"]["says"], E["dark"]["link"]] + O["points"] + V["before"])
    pretend = []
    for p in DATA["pretend"]:
        own("what the room will not pretend", [p["says"]])
        pretend.append(f'<li>{esc(p["says"])}{src(p["source"], "what the room will not pretend") if p.get("source") else ""}</li>')
    said = " ".join(p["says"] for p in DATA["pretend"])
    for need, why in (("No line of the novel", "that no line of the novel is printed"), ("Nobody is drawn", "that nobody is drawn"),
                      ("how the book ends", "that it does not say how the book ends"), ("diagnosis", "that nobody in the book is diagnosed")):
        if need not in said:
            room.refuse(f"the room no longer says {why}.")
    if E["light"]["href"] != "solarpunk-hermitage.html" or not E["dark"]["href"].startswith("faery-yurt.html"):
        room.refuse("the crossing's two ends are no longer the Solarpunk Hermitage and the Faery Yurt.")
    nl = "\n      "
    return f"""
  <div class="lhd-day">
  <div class="lhd-top">
    <a class="backlink" href="solarpunk-hermitage.html">&larr; {esc(r['back'])}</a>
    <p class="lhd-top__note">{esc(r['note'])}</p>
  </div>
  <header class="lhd-head">
    <p class="lhd-eyebrow">{esc(r['eyebrow'])}</p>
    <h1>The Left Hand of Darkness</h1>
    <p class="lhd-lede">{esc(DATA['intro'])}</p>
    <p class="lhd-fav">{esc(r['favourite'])}</p>
    {art()}
  </header>
  {room.quote('white')}
{card("lhd-card--day lhd-author", "ursula-k-le-guin", "Ursula K. Le Guin", DATA["author"], "Le Guin")}
{card("lhd-card--day lhd-book", "the-book", "The book", DATA["book"], "the book")}
{card("lhd-card--day lhd-world", "gethen-and-its-worlds", "Gethen and the worlds round it", DATA["world"], "the worlds")}
{ice()}
{card("lhd-card--night lhd-spot lhd-spot--dark", "the-crossing", "The crossing", DATA["crossing"], "the crossing")}
  </div>

  <div class="lhd-night">
{card("lhd-card--night lhd-he", "everybody-was-called-he", "Everybody was called he", DATA["he"], "the pronouns")}

  <section class="lhd-card lhd-card--night lhd-reading" aria-labelledby="why-it-belongs">
    <h2 id="why-it-belongs">Why it belongs on this street</h2>
    <p>{esc(O['intro'])}</p>
    <ul class="lhd-ours">
      {nl.join(f"<li>{esc(t)}</li>" for t in O['points'])}
    </ul>
    <p class="lhd-fine">The double empathy problem and interdependence are both in <a href="https://stimpunks.org/glossary/double-empathy-problem/">our</a> <a href="https://stimpunks.org/glossary/interdependence/">glossary</a>.</p>
  </section>
{card("lhd-card--day lhd-spot lhd-spot--light", "two-hands", "Two hands", DATA["hands"], "the title")}
  {room.quote('pairs')}
{sky()}

  <section class="lhd-card lhd-card--night lhd-voice" aria-labelledby="in-her-own-voice">
    <h2 id="in-her-own-voice">In her own voice</h2>
    <p>{esc(V['intro'])}</p>
    <ul class="lhd-before">
      {nl.join(f"<li>{esc(t)}</li>" for t in V['before'])}
    </ul>
    <p>{esc(V['interviews_intro'])}</p>
    <ul class="lhd-screens">
      {nl.join(screen(v, "the interviews") for v in V['interviews'])}
    </ul>
    <h3 class="lhd-sub" id="a-speech-and-a-film">A speech and a film</h3>
    <p>{esc(V['films_intro'])}</p>
    <ul class="lhd-screens">
      {nl.join(screen(v, "the films") for v in V['films'])}
    </ul>
  </section>

  <section class="lhd-card lhd-card--night lhd-pretend" aria-labelledby="will-not-pretend">
    <h2 id="will-not-pretend">What this room will not pretend</h2>
    <ul>
      {nl.join(pretend)}
    </ul>
  </section>

  <section class="lhd-card lhd-card--night lhd-ends" aria-labelledby="the-two-ends">
    <h2 id="the-two-ends">The two ends</h2>
    <p>{esc(E['intro'])}</p>
    <ul class="lhd-endlist">
      <li class="lhd-end">{end_art("light")}<p class="lhd-end__go"><a href="{esc(E['light']['href'])}">&larr; {esc(E['light']['link'])}</a></p><p class="lhd-end__says">{esc(E['light']['says'])}</p></li>
      <li class="lhd-end">{end_art("dark")}<p class="lhd-end__go"><a href="{esc(E['dark']['href'])}">{esc(E['dark']['link'])} &rarr;</a></p><p class="lhd-end__says">{esc(E['dark']['says'])}</p></li>
    </ul>
  </section>
{dial(r['dial'])}
  <section class="lhd-card lhd-card--night lhd-credits" aria-labelledby="lhd-credits">
    <h2 id="lhd-credits">Whose all this is</h2>
    <p>{esc(r['credits'])} It is all in <a href="liner-notes.html#the-left-hand-of-darkness">the liner notes</a> too.</p>
  </section>
  </div>
  """


def main():
    if "--verify" in sys.argv:
        sys.exit(0 if room.verify() else 1)
    src_ = PAGE.read_text()
    out = swap(room, src_, "left-hand", body(), "the-left-hand-of-darkness.html")
    V = DATA["voice"]
    want = len(V["interviews"]) + len(V["films"])
    got = len(re.findall(r'<button type="button" class="facade"', out))
    if got != want:
        room.refuse(f"the page has {got} play buttons and the data has {want} films.")
    if len(re.findall(r"<blockquote", out)) != len(DATA["quotes"]):
        room.refuse("the page has a quotation that is not one of the checked ones in `quotes`. No line of the novel goes on the page.")
    m = HERS.search(re.sub(r"<[^>]+>", " ", out))
    if m:
        room.refuse(f"{m.group(0)!r} is on the page, and it is a line of the novel.")
    day, night = out.find('<div class="lhd-day">'), out.find('<div class="lhd-night">')
    if not 0 < day < night:
        room.refuse("the page is no longer a light half and then a dark half.")
    elif out[day:night].count("lhd-spot--dark") != 1 or out[night:].count("lhd-spot--light") != 1 or \
            "lhd-spot--light" in out[day:night] or "lhd-spot--dark" in out[night:]:
        room.refuse("each half holds exactly one spot of the other: one dark card in the light half, one light card in the dark.")
    head = out[:out.index("<main")]
    if "data-embed-one" not in head:
        room.refuse("the page's <body> does not say data-embed-one, so two films could play over each other.")
    if 'data-start="max"' not in head:
        room.refuse("the page does not start at MAX GLITTER, Helen's standing call for her rooms.")
    if '<script src="love-embed.js" defer></script>' not in out:
        room.refuse("the page does not load love-embed.js, so no button would ever play.")
    if re.search(r'<script src="(?!love\.js|love-embed\.js|quest\.js)', out):
        room.refuse("the page loads a script of its own. The room keeps nothing and sends nothing.")
    if len(re.findall(r"<img\b", out[out.index("<main"):])) != len(DATA["pictures"]):
        room.refuse("the page has a picture that did not come through the room's pictures, with a credit and a licence.")
    for page, why in (("faery-yurt.html", "its map does that"), ("solarpunk-hermitage.html", "one line near its neighbours does that")):
        if 'href="the-left-hand-of-darkness.html"' not in (ROOT / page).read_text():
            room.refuse(f"{page} does not link to the-left-hand-of-darkness.html; {why}.")
    cel = ROOT / "cel-in-the-left-hand-of-darkness.js"
    cel_new = None
    if cel.is_file():
        js = cel.read_text()
        b = BOARDS_JS.search(js)
        if not b:
            room.refuse("cel-in-the-left-hand-of-darkness.js has lost its lhd:boards markers, which carry the boards' words for a headset.")
        else:
            for s in [x for v in boards().values() for x in [v["title"]] + v["lines"]]:
                own("the boards in a headset", [s])
            cel_new = js[:b.start()] + b.group(1) + "  var BOARDS = " + json.dumps(boards(), ensure_ascii=False) + ";" + b.group(2) + js[b.end():]
    for f in ("cel-in-the-left-hand-of-darkness.js", "walk-the-left-hand-of-darkness.js"):
        if not (ROOT / f).is_file():
            room.refuse(f"{f} is missing: the room is walked into on both 3D streets.")
            continue
        js = (ROOT / f).read_text()
        if "solarpunk-hermitage.html" not in js:
            room.refuse(f"{f} no longer has the way on to Ryan's hermitage at the light end.")
        m = HERS.search(js)
        if m:
            room.refuse(f"{f}: {m.group(0)!r} is a line of the novel. No line of it goes into the 3D room either.")
    for f in ("cel-in-faery-yurt.js", "walk-faery-yurt.js", "cel-in-solarpunk-hermitage.js", "walk-solarpunk-hermitage.js"):
        if "the-left-hand-of-darkness.html" not in (ROOT / f).read_text():
            room.refuse(f"{f} has lost its way into The Left Hand of Darkness.")
    room.unused()
    room.check_css(CSS, moving=("lhd-art__star",))
    for sel, body_ in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if "lhd-art__star" in sel and re.search(r"\banimation(-name)?\s*:", body_) and 'data-intensity="max"' not in sel:
            room.refuse(f"love.css moves the drawing's stars outside MAX GLITTER ({sel.strip()!r}).")
    ok = not room.fail
    room.done("The Left Hand of Darkness: its room written in two halves, every fact linked to where it was read, both quotations sourced, and no line of the novel on the page.")
    if ok and out != src_:
        PAGE.write_text(out)
    if ok and cel_new and cel_new != cel.read_text():
        cel.write_text(cel_new)


if __name__ == "__main__":
    main()
