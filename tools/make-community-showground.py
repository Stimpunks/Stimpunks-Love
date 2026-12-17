#!/usr/bin/env python3
"""The Community Showground, a field past the Campgrounds.

Helen Edgar's asks, 2026-12-17: "Create a community showground in stimpunks
world", then "add david's Horizons cafe and then also create in a similar
style: Autistic Realms Retreat, Grove Gathering, Stimpunks Offerings", then
"also add Aut collab cafe and add Thriving Autistic Tea House and also link to
https://neurodivergentpractitioners.org/", then "also add https://amase.org.uk/
AMASE Atrium". Its data is
data/community-showground.json.

It writes community-showground.html between its community-showground markers:
one field, a row of marquees, and under each roof a stand laid out the way
Horizons Cafe is (posters to press, a board that says more, a table of
leaflets). Horizons Cafe's own marquee is a signpost up to its room.

WHAT IT HOLDS, each a refusal:

  * NO PRICE IS ON THE PAGE AND NOTHING IS SOLD ON IT. Prices change and each
    site has its own. A pound, dollar or euro sign beside a figure is refused,
    and so is a link to a checkout.
  * NOTHING IS JUDGED. A showground has rosettes and a best in show; this one
    has neither, and the words for them are refused anywhere but the one line
    that says so.
  * EVERY LINK ON A STAND GOES TO THAT STAND'S OWN SITE or to a place that
    site's own pages give (the stand's `hosts`), and every line on a board
    links the page of that site it was read on.
  * EVERY STAND SAYS WHOSE IT IS, and every stand that is not Helen's own says
    it is theirs to keep, change or send back.
  * THE ROOM'S OWN WORDS NEVER SAY WHAT ANYTHING DOES FOR A BODY, and never
    put a quotation inside themselves. A site's own NAME for a thing is kept
    as the site writes it and is not swept.
  * THE FIELD SAYS WHAT IT WILL NOT PRETEND: that nothing is sold, nothing is
    judged, no stand is medical advice or a crisis service, the marquees are
    drawings, Stimpunks runs none of the others, and who has not seen it.
  * IT LINKS BACK TO THE CAMPGROUNDS AND UP TO HORIZONS CAFE, and the
    Campgrounds links to it.
  * NOTHING MOVES, the page has no script of its own, no photograph and no
    quotation. Nobody is drawn.

Never hand-edit between the markers.
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "community-showground.json").read_text())
PAGE = ROOT / "community-showground.html"
CSS = (ROOT / "love.css").read_text()

INKS = ("fir", "rose", "moss", "flag", "sea", "tea", "heather", "dawn", "jade", "chameleon", "bex", "melanie", "laura", "aurora", "tigger", "sensory", "viv", "randimals", "spectrum")
PRICE = re.compile(r"[£$€]\s*\d|\b\d+(\.\d\d)?\s*(pounds|dollars|euros|a month|a year)\b", re.I)
BODY = re.compile(r"\b(heals?|healing|cures?|remed(y|ies)|good for (you|your)|boosts?|immune|detox\w*)\b", re.I)
JUDGE = re.compile(r"\b(rosettes?|best in show|winners?|first prize|runner-up|order of merit)\b", re.I)
SEND_BACK = "keep, change or send back"
fail = []


def refuse(msg):
    fail.append(msg)


def esc(s):
    return html.escape(str(s), quote=True)


def said(where, texts, judging=False):
    """Sweep the field's own sentences."""
    for t in texts:
        if not t:
            refuse(f"{where}: a line with no words.")
            continue
        m = PRICE.search(t)
        if m:
            refuse(f"{where}: {m.group(0)!r} is a price. Each site has its own prices; this field prints none.")
        m = BODY.search(t)
        if m:
            refuse(f"{where}: {m.group(0)!r} in its words. Nothing here says what a thing does for a body.")
        if "“" in t or '"' in t:
            refuse(f"{where}: a quotation inside its own words. Say it in ours and link where it was read.")
        m = JUDGE.search(t)
        if m and not judging:
            refuse(f"{where}: {m.group(0)!r}. Nothing on this field is judged.")


def out(url, hosts, where):
    """A link that leaves the street, to the stand's own site or a place it gives."""
    u = urlparse(url)
    if u.scheme != "https" or u.netloc not in hosts:
        refuse(f"{where}: {url!r} is not on that stand's own site or a place its pages give.")
    if "stripe" in url or "checkout" in url or "basket" in url:
        refuse(f"{where}: {url!r} is a checkout. Nothing is sold from this page.")
    return esc(url)


# ── The drawing ──────────────────────────────────────────────────────────────
def marquee(x, w, h, ink, n):
    """One marquee seen from the front: a striped roof in the stand's own ink,
    canvas walls with the front rolled open, a pennant on the pole, and a
    table inside with a few leaflets standing on it."""
    base, eave = 318, 318 - h
    peak = eave - h * .62
    cx = x + w / 2
    o = [f'<path class="csg-art__pole" d="M{cx:.0f} {peak:.0f} V{peak - 44:.0f}"/>',
         f'<path class="csg-art__flag csg-art__flag--{ink}" d="M{cx:.0f} {peak - 44:.0f} L{cx + 34:.0f} {peak - 34:.0f} L{cx:.0f} {peak - 24:.0f} Z"/>',
         f'<rect class="csg-art__wall" x="{x:.0f}" y="{eave:.0f}" width="{w:.0f}" height="{h:.0f}"/>',
         f'<rect class="csg-art__inside" x="{x + w * .2:.0f}" y="{eave + 10:.0f}" width="{w * .6:.0f}" height="{h - 10:.0f}"/>',
         f'<path class="csg-art__roof csg-art__roof--{ink}" d="M{x - 10:.0f} {eave:.0f} L{cx:.0f} {peak:.0f} L{x + w + 10:.0f} {eave:.0f} Z"/>']
    for k in range(1, 6, 2):
        a, b = x - 10 + (w + 20) * k / 6, x - 10 + (w + 20) * (k + 1) / 6
        o.append(f'<path class="csg-art__stripe" d="M{a:.0f} {eave:.0f} L{cx:.0f} {peak:.0f} L{b:.0f} {eave:.0f} Z"/>')
    scallops = " ".join(f"q{(w + 20) / 16:.1f} 12 {(w + 20) / 8:.1f} 0" for _ in range(8))
    o.append(f'<path class="csg-art__roof csg-art__roof--{ink}" d="M{x - 10:.0f} {eave:.0f} {scallops} Z"/>')
    tx, tw = x + w * .27, w * .46
    o.append(f'<rect class="csg-art__table" x="{tx:.0f}" y="{base - 34:.0f}" width="{tw:.0f}" height="34"/>')
    for k in range(3):
        lx = tx + 8 + k * (tw - 34) / 2
        o.append(f'<rect class="csg-art__leaf csg-art__flag--{ink}" x="{lx:.0f}" y="{base - 58:.0f}" width="18" height="24" rx="2"/>')
    if n % 2:
        o.append(f'<path class="csg-art__rope" d="M{x:.0f} {eave:.0f} L{x - 26:.0f} {base:.0f} M{x + w:.0f} {eave:.0f} L{x + w + 26:.0f} {base:.0f}"/>')
    return "".join(o)


def art():
    """The field from the gate, in the room's declared inks, by class: a pale
    sky, a far hedge, mown grass in stripes, a row of marquees each with a roof in
    the ink of one of the first stands, bunting strung between the poles, and a fingerpost.
    No word in it, and nobody."""
    W, H = 1200, 400
    o = [f'<svg class="csg-art" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of a mown field on a bright day: a row of marquees, each with a striped roof in a colour of its own, a small flag on its pole and a table of leaflets inside its open front; bunting strung from pole to pole above them; a hedge along the far side; and a wooden fingerpost by the gate at the left. Nobody is in it.">',
         f'<rect class="csg-art__sky" width="{W}" height="320"/>',
         f'<path class="csg-art__hedge" d="M0 236 Q60 214 120 232 T240 228 T360 234 T480 226 T600 232 T720 226 T840 234 T960 228 T1080 232 T1200 226 V330 H0 Z"/>',
         f'<rect class="csg-art__grass" y="300" width="{W}" height="100"/>']
    for i in range(0, 8, 2):
        o.append(f'<path class="csg-art__mown" d="M{i * 150} 400 L{560 + (i - 4) * 20} 300 H{560 + (i - 3) * 20} L{(i + 1) * 150} 400 Z"/>')
    shapes = [(92, 126, 88), (246, 134, 100), (408, 126, 88), (562, 168, 116), (758, 132, 94), (918, 126, 100), (1072, 108, 88)]
    tops = []
    for n, ((x, w, h), ink) in enumerate(zip(shapes, INKS)):
        o.append(marquee(x, w, h, ink, n))
        tops.append((x + w / 2, 318 - h - h * .62 - 30))
    # bunting from pole to pole, a pennant in each stand's ink in turn
    for n, ((ax, ay), (bx, by)) in enumerate(zip(tops, tops[1:])):
        mx, my = (ax + bx) / 2, max(ay, by) + 30
        o.append(f'<path class="csg-art__string" d="M{ax:.0f} {ay:.0f} Q{mx:.0f} {my + 16:.0f} {bx:.0f} {by:.0f}"/>')
        for k in range(1, 6):
            t = k / 6
            px = (1 - t) ** 2 * ax + 2 * (1 - t) * t * mx + t ** 2 * bx
            py = (1 - t) ** 2 * ay + 2 * (1 - t) * t * (my + 16) + t ** 2 * by
            o.append(f'<path class="csg-art__flag csg-art__flag--{INKS[(n + k) % len(INKS)]}" d="M{px - 7:.0f} {py:.0f} H{px + 7:.0f} L{px:.0f} {py + 16:.0f} Z"/>')
    # the fingerpost by the gate
    o.append('<rect class="csg-art__pole" x="38" y="228" width="8" height="120"/>')
    for y, d in ((238, 1), (262, -1), (286, 1)):
        o.append(f'<path class="csg-art__arm" d="M42 {y} h{52 * d} l{10 * d} 8 l{-10 * d} 8 h{-52 * d} Z"/>')
    o.append("</svg>")
    return "".join(o)


def dial(words):
    return f"""
  <section class="csg-dialbox">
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


def stand(s):
    nl = "\n        "
    name, hosts = s.get("name", "?"), set(s.get("hosts", []))
    for k in ("id", "ink", "name", "whose", "site", "site_name", "short", "intro", "seen", "hosts"):
        if not s.get(k):
            refuse(f"stand {name!r}: no {k}.")
    if s.get("ink") not in INKS:
        refuse(f"stand {name!r}: its ink {s.get('ink')!r} is not one of {INKS}.")
    said(name, [s["name"], s["whose"], s["short"], s["intro"], s["seen"]])
    if "Helen’s own" not in s["seen"] and SEND_BACK not in s["seen"]:
        refuse(f"stand {name!r} no longer says it is its people's to {SEND_BACK}.")
    parts = [f'<p class="csg-stand__intro">{esc(s["intro"])}</p>']
    if s.get("room"):
        r = s["room"]
        if not (ROOT / r["href"]).is_file():
            refuse(f"stand {name!r}: {r['href']} is not a page on the street.")
        said(name, [r["label"], r["says"]])
        parts.append(f'<p class="csg-stand__room"><a href="{esc(r["href"])}">{esc(r["label"])} &rarr;</a> <span class="csg-way__says">{esc(r["says"])}</span></p>')
    elif not (s.get("posters") and s.get("boards") and s.get("tables")):
        refuse(f"stand {name!r} has no room of its own on the street, so it needs posters, a board and a table.")
    if s.get("posters"):
        got = []
        for p in s["posters"]:
            for k in ("kind", "name", "says", "href"):
                if not p.get(k):
                    refuse(f"{name}: poster {p.get('name')!r} has no {k}.")
            said(f"{name}: poster {p['name']}", [p["says"], p["kind"]])
            got.append(f'<li class="csg-poster"><a class="csg-poster__go" href="{out(p["href"], hosts, name)}">'
                       f'<span class="csg-poster__kind">{esc(p["kind"])}</span><span class="csg-poster__name">{esc(p["name"])}</span>'
                       f'<span class="csg-poster__says">{esc(p["says"])}</span></a></li>')
        parts.append(f'<h3 class="csg-stand__part">The posters</h3>\n      <ul class="csg-posters">\n        {nl.join(got)}\n      </ul>')
    for b in s.get("boards", []):
        said(f"{name}: {b['name']}", [b["name"], b["go"]["label"]])
        lines = []
        for f in b["lines"]:
            said(f"{name}: {b['name']}", [f.get("says")])
            if urlparse(f.get("source", "")).netloc not in hosts:
                refuse(f"{name}: {b['name']}: {f.get('source')!r} is not a page of that stand's own site, where its facts were read.")
            lines.append(f'<li>{esc(f["says"])} <a class="csg-src" href="{esc(f["source"])}">Read on {esc(b["read_on"])}</a></li>')
        parts.append(f'<div class="csg-board"><h3 class="csg-board__name">{esc(b["name"])}</h3>\n      <ul class="csg-board__lines">\n        {nl.join(lines)}\n      </ul>'
                     f'<p class="csg-board__go"><a href="{out(b["go"]["href"], hosts, name)}">{esc(b["go"]["label"])} &rarr;</a></p></div>')
    for t in s.get("tables", []):
        said(f"{name}: {t['name']}", [t["name"], t["says"]])
        leaves = []
        for x in t["leaflets"]:
            said(f"{name}: {t['name']}", [x["says"]])
            leaves.append(f'<li class="csg-leaflet"><a href="{out(x["href"], hosts, name)}">{esc(x["name"])}</a> <span class="csg-leaflet__says">{esc(x["says"])}</span></li>')
        parts.append(f'<div class="csg-table"><h3 class="csg-table__name">{esc(t["name"])}</h3><div class="csg-table__top">'
                     f'<p class="csg-table__says">{esc(t["says"])}</p>\n      <ul class="csg-leaflets">\n        {nl.join(leaves)}\n      </ul></div></div>')
    parts.append(f'<p class="csg-stand__seen">{esc(s["seen"])}</p>')
    parts.append(f'<p class="csg-stand__site"><a href="{out(s["site"], hosts, name)}">Go to {esc(s["site_name"])} &rarr;</a></p>')
    inner = "\n      ".join(parts)
    return f"""
  <section class="csg-stand csg-stand--{esc(s['ink'])}" id="{esc(s['id'])}" aria-labelledby="{esc(s['id'])}-h">
    <header class="csg-awning">
      <h2 class="csg-awning__name" id="{esc(s['id'])}-h">{esc(s['name'])}</h2>
      <p class="csg-awning__whose">{esc(s['whose'])}</p>
    </header>
    <div class="csg-stand__in">
      {inner}
    </div>
  </section>"""


def body():
    r, P, S, Wy = DATA["room"], DATA["plan"], DATA["stands"], DATA["ways"]
    nl = "\n      "
    said("the field", [DATA["intro"], r["eyebrow"], r["note"], r["back"], r["dial"], r["credits"], P["name"], P["intro"], Wy["name"]])
    ids = [s.get("id") for s in S]
    if len(set(ids)) != len(ids) or len({s.get("ink") for s in S}) != len(S):
        refuse("two stands have the same id or the same ink. A stand is told apart by its name first and its colour second, and each has its own.")
    if not any(s.get("room", {}).get("href") == "horizons-cafe.html" for s in S):
        refuse("the field has lost Horizons Cafe's marquee, which Helen asked for first.")
    plan = [f'<li class="csg-pitch csg-pitch--{esc(s["ink"])}"><a href="#{esc(s["id"])}">{esc(s["name"])}</a> <span class="csg-pitch__says">{esc(s["short"])}</span></li>' for s in S]
    stands = "".join(stand(s) for s in S)
    told = " ".join(p["says"] for p in DATA["pretend"])
    for p in DATA["pretend"]:
        said("what the field will not pretend", [p["says"]], judging="Nothing here is judged" in p["says"])
    for need, why in (("Nothing is sold", "that nothing is sold on the page"), ("Nothing here is judged", "that nothing is judged"),
                      ("medical advice", "that no stand is medical advice"), ("crisis", "that none of these places is a crisis service"),
                      ("drawings", "that the marquees are drawings"), ("Stimpunks does not run", "that Stimpunks runs none of the others"),
                      (SEND_BACK, "that each stand is its people's to keep, change or send back")):
        if need not in told:
            refuse(f"the field no longer says {why}.")
    ways = []
    for w in Wy["list"]:
        said("the ways out", [w["label"], w["says"]])
        if not (ROOT / w["href"].split("#")[0]).is_file():
            refuse(f"the ways out: {w['href']} is not a page on the street.")
        ways.append(f'<li><a href="{esc(w["href"])}">{esc(w["label"])} &rarr;</a> <span class="csg-way__says">{esc(w["says"])}</span></li>')
    if [w["href"] for w in Wy["list"]][:2] != ["campgrounds.html", "horizons-cafe.html"]:
        refuse("the ways out no longer go back to the Campgrounds first and then up to Horizons Cafe.")
    return f"""
  <div class="csg-top">
    <a class="backlink" href="campgrounds.html">&larr; {esc(r['back'])}</a>
    <p class="csg-top__note">{esc(r['note'])}</p>
  </div>
  <header class="csg-head">
    <p class="csg-eyebrow">{esc(r['eyebrow'])}</p>
    <h1>The Community Showground</h1>
    <p class="csg-lede">{esc(DATA['intro'])}</p>
    {art()}
  </header>

  <section class="csg-card csg-plan" aria-labelledby="the-plan-of-the-field">
    <h2 id="the-plan-of-the-field">{esc(P['name'])}</h2>
    <p>{esc(P['intro'])}</p>
    <ol class="csg-pitches">
      {nl.join(plan)}
    </ol>
  </section>
{stands}

  <section class="csg-card csg-pretend" aria-labelledby="will-not-pretend">
    <h2 id="will-not-pretend">What this field will not pretend</h2>
    <ul>
      {nl.join(f"<li>{esc(p['says'])}</li>" for p in DATA['pretend'])}
    </ul>
  </section>

  <section class="csg-card csg-ways" aria-labelledby="the-ways-out">
    <h2 id="the-ways-out">{esc(Wy['name'])}</h2>
    <ul class="csg-waylist">
      {nl.join(ways)}
    </ul>
  </section>
{dial(r['dial'])}
  <section class="csg-card csg-credits" aria-labelledby="csg-credits">
    <h2 id="csg-credits">Whose all this is</h2>
    <p>{esc(r['credits'])} Who each stand belongs to is in <a href="liner-notes.html#community-showground">the liner notes</a> too.</p>
  </section>
  """


def main():
    src = PAGE.read_text()
    a, b = "<!-- community-showground:begin -->", "<!-- community-showground:end -->"
    if src.count(a) != 1 or src.count(b) != 1:
        refuse("community-showground.html needs exactly one pair of community-showground markers.")
        new = src
    else:
        new = src[:src.index(a) + len(a)] + body() + src[src.index(b):]
    if re.search(r'<script src="(?!love\.js|quest\.js)', new):
        refuse("community-showground.html loads a script of its own. The field keeps nothing and sends nothing.")
    if "<blockquote" in new or "<img" in new:
        refuse("community-showground.html has a quotation or a picture, and this field has none that was checked.")
    if 'class="backlink" href="campgrounds.html"' not in new:
        refuse("community-showground.html has no way back to the Campgrounds.")
    if 'href="community-showground.html"' not in (ROOT / "campgrounds.html").read_text():
        refuse("campgrounds.html does not link to community-showground.html, and the Campgrounds is the way in.")
    for sel, body_ in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if "csg-" in sel and re.search(r"\b(animation|transition)(-name)?\s*:", body_):
            refuse(f"love.css moves something on the Community Showground ({sel.strip()!r}). Nothing on this field moves.")
    # The field on Cel Street and on Paper Street (Helen's ask, the same day: "Build it in 3D"): a
    # marquee for every stand, its name and ink written into both files between csg:stands markers,
    # never by hand, and both rooms open off the Campgrounds, which has a way into them.
    stands = [dict({"name": s["name"], "ink": s["ink"]}, **({"room": {"href": s["room"]["href"], "label": s["room"]["label"], "says": s["room"]["says"]}} if s.get("room") else {})) for s in DATA["stands"]]
    pad = "\n      "
    line = ("var STANDS = " + json.dumps(stands, ensure_ascii=False) + ";" + pad
            + "function INK(k) { return { " + ", ".join(f"{s['ink']}: '--csg-{s['ink']}'" for s in stands) + " }[k]; }" + pad
            + "function LIFT(from, k, o) {" + pad + "  switch (k) {"
            + "".join(f"{pad}    case '{s['ink']}': return kit.lift(from, '.csg-stand.csg-stand--{s['ink']}', o);" for s in stands)
            + pad + "  }" + pad + "}")
    for f in ("cel-in-community-showground.js", "walk-community-showground.js"):
        p = ROOT / f
        if not p.exists():
            refuse(f"{f} is missing, and the showground is walked on Cel Street and Paper Street.")
            continue
        js = p.read_text()
        if js.count("// csg:stands:begin") != 1 or js.count("// csg:stands:end") != 1:
            refuse(f"{f} has lost its csg:stands markers.")
            continue
        js_new = re.sub(r"(// csg:stands:begin\n)\s*.*?(\n\s*// csg:stands:end)", lambda m: m.group(1) + "      " + line + m.group(2), js, flags=re.S)
        if "from: 'campgrounds.html'" not in js_new:
            refuse(f"{f} no longer opens off the Campgrounds.")
        if re.search(r"rosette|best in show|winner|prize", re.sub(r"/\*.*?\*/|//[^\n]*", "", js_new, flags=re.S), re.I):
            refuse(f"{f} judges something. Nothing on this field is judged.")
        if js_new != js:
            p.write_text(js_new)
    for f in ("cel-in-campgrounds.js", "walk-campgrounds.js"):
        if "community-showground.html" not in (ROOT / f).read_text():
            refuse(f"{f} has no way into the showground.")
    if fail:
        print("REFUSING: the Community Showground.\n  " + "\n  ".join(fail))
        sys.exit(1)
    print("The Community Showground: its field written, every poster, board line and leaflet linked to its stand's own site, every stand saying whose it is, nothing judged and no price on the page.")
    if new != src:
        PAGE.write_text(new)


if __name__ == "__main__":
    main()
