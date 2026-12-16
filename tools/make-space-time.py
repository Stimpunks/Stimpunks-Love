#!/usr/bin/env python3
"""Space Time, a room off Helen Edgar's Faery Yurt.

Helen's asks, 2026-12-15: "Add a new room called space time. Add in best
playlists for 8D bilateral music and videos of deep space and galaxies to relax
to", then "some facts and research about space time adhd and 8d bilateral music
on the page", and three films of her own choosing to embed "so can watch video
too", with "keep others as sound bars". Its data is data/space-time.json; the
pictures' and quotations' rules are tools/yurt_rooms.py's.

It writes space-time.html between its space-time markers.

WHAT IT HOLDS, each a refusal:

  * EVERY FILM SAYS HOW LONG IT RUNS BEFORE THE PRESS, and a playlist never
    does: a list somebody keeps adding to has no length to give, so it says it
    runs until you stop it and names what it opens on (make-club.py's pair).
  * EVERY ID IS YOUTUBE'S SHAPE, because love-embed.js returns quietly on one
    that is not, and the button never becomes a player.
  * HELEN'S PICKS ARE SCREENS AND THE OTHER MUSIC IS BARS, her call.
  * A TRACK ON SPOTIFY IS A BAR THAT SAYS ITS LENGTH (her ask, 2026-12-16), and
    its note says a signed-out listener gets a preview and that it takes a
    second press inside Spotify's own player.
  * A LINE OF RESEARCH NAMES WHO FOUND IT, WHAT KIND OF STUDY IT WAS AND WHERE
    IT WAS READ, and never says more than its study did: the tool refuses the
    vocabulary of proof and of what sound does for a brain in those lines.
  * THE ROOM SAYS WHAT IT WILL NOT PRETEND, and the tool refuses the page
    without the lines saying it is not therapy and that moving sound can make
    somebody dizzy.
  * A PICTURE WITH A DISTANCE LINKS THE PAGE THE DISTANCE WAS READ ON.
  * THE STARS IN THE DRAWING TWINKLE ONLY AT MAX GLITTER, and the page has no
    script of its own: it keeps nothing and sends nothing.
  * ONLY ONE PLAYER PLAYS AT A TIME (data-embed-one on the body).

Never hand-edit between the markers.
"""
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yurt_rooms  # noqa: E402
from yurt_rooms import ROOT, esc, swap  # noqa: E402

DATA = yurt_rooms.load("space-time.json")
PAGE = ROOT / "space-time.html"
CSS = (ROOT / "love.css").read_text()
room = yurt_rooms.Room("Space Time", "spt-", DATA)
YT = re.compile(r"^[A-Za-z0-9_-]{11}$")
PL = re.compile(r"^PL[A-Za-z0-9_-]{10,40}$")
SPOTIFY = re.compile(r"^[A-Za-z0-9]{22}$")
RUNS = re.compile(r"^(\d{1,2}:)?\d{1,2}:\d{2}$")
# What a line of research may not say in our voice: more than its study did.
PROOF = re.compile(r"\b(proves?|proven|scientifically|clinically|guaranteed|rewires?|cures?|heals?|boosts? (your|the)|"
                   r"will (calm|help|fix|improve)|works for adhd)\b", re.I)


def spoken(runtime):
    p = [int(x) for x in runtime.split(":")]
    s = sum(v * 60 ** i for i, v in enumerate(reversed(p)))
    h, m = s // 3600, round((s % 3600) / 60)
    if h:
        return f"{h} hr {m} min" if m else f"{h} hr"
    return f"{m} min" if m else "under a minute"


def art():
    """A deep field, drawn from a fixed seed in the room's declared inks, by
    class: near things large and blue-white, far ones small and ember red, a few
    drawn out into arcs. No word in it."""
    r = random.Random(1508)
    W, H = 1200, 400
    out = [f'<svg class="spt-art" viewBox="0 0 {W} {H}" role="img" aria-label="A drawing of a deep field: a dark sky full of galaxies, the near ones large, pale and blue-white, the far ones small and red, a few of them stretched into thin arcs, and some bright stars with spikes of light.">']
    for _ in range(230):
        x, y, a = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 180)
        rx = r.uniform(1.6, 5.2)
        out.append(f'<ellipse class="spt-art__far" cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.1f}" ry="{rx * r.uniform(.3, .8):.1f}" transform="rotate({a:.0f} {x:.0f} {y:.0f})" opacity="{r.uniform(.35, .9):.2f}"/>')
    cx, cy = 600, 205
    for k in range(9):
        rad, a0 = r.uniform(120, 210), r.uniform(0, 360)
        a1 = a0 + r.uniform(14, 30)
        x0, y0 = cx + rad * math.cos(math.radians(a0)), cy + rad * .62 * math.sin(math.radians(a0))
        x1, y1 = cx + rad * math.cos(math.radians(a1)), cy + rad * .62 * math.sin(math.radians(a1))
        out.append(f'<path class="spt-art__arc" d="M{x0:.0f} {y0:.0f} A{rad:.0f} {rad * .62:.0f} 0 0 1 {x1:.0f} {y1:.0f}"/>')
    for _ in range(46):
        x, y, a = r.uniform(0, W), r.uniform(0, H), r.uniform(0, 180)
        rx = r.uniform(5, 11)
        out.append(f'<ellipse class="spt-art__mid" cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.1f}" ry="{rx * r.uniform(.3, .7):.1f}" transform="rotate({a:.0f} {x:.0f} {y:.0f})" opacity="{r.uniform(.5, .95):.2f}"/>')
    for _ in range(9):
        x, y, a = r.uniform(60, W - 60), r.uniform(40, H - 40), r.uniform(0, 180)
        rx = r.uniform(18, 34)
        out.append(f'<g transform="rotate({a:.0f} {x:.0f} {y:.0f})"><ellipse class="spt-art__near" cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{rx * .42:.0f}" opacity=".55"/>'
                   f'<ellipse class="spt-art__near" cx="{x:.0f}" cy="{y:.0f}" rx="{rx * .62:.0f}" ry="{rx * .24:.0f}" opacity=".8"/>'
                   f'<ellipse class="spt-art__core" cx="{x:.0f}" cy="{y:.0f}" rx="{rx * .22:.0f}" ry="{rx * .12:.0f}"/></g>')
    for i in range(8):
        x, y, s = r.uniform(40, W - 40), r.uniform(30, H - 30), r.uniform(12, 26)
        out.append(f'<g class="spt-art__star spt-art__star--{i % 4}"><path d="M{x - s:.0f} {y:.0f} H{x + s:.0f} M{x:.0f} {y - s:.0f} V{y + s:.0f} M{x - s * .45:.0f} {y - s * .45:.0f} L{x + s * .45:.0f} {y + s * .45:.0f} M{x - s * .45:.0f} {y + s * .45:.0f} L{x + s * .45:.0f} {y - s * .45:.0f}"/><circle cx="{x:.0f}" cy="{y:.0f}" r="{s * .16:.1f}"/></g>')
    out.append("</svg>")
    return "".join(out)


def screen(v, where):
    """One film: a 16:9 plate that says how long before the press."""
    if not YT.match(v.get("id", "")):
        room.refuse(f"{where}: {v.get('id')!r} is not a YouTube id, and the button would never become a player.")
    if not RUNS.match(v.get("runtime", "")):
        room.refuse(f"{where}: {v.get('title', '')[:50]!r} has no runtime. Every film says how long before the press.")
        return ""
    for k in ("title", "channel", "says"):
        if not v.get(k):
            room.refuse(f"{where}: a film with no {k}.")
    room.words(where, [v.get("says", "")])
    return (f'<li class="spt-screen"><h3 class="spt-screen__name">{esc(v["title"])}</h3>'
            f'<button type="button" class="facade" data-embed-id="{esc(v["id"])}" data-embed-title="{esc(v["title"])}, from {esc(v["channel"])}">Play &mdash; {esc(v["runtime"])} <span class="spt-screen__long">(about {spoken(v["runtime"])})</span></button>'
            f'<p class="spt-screen__by">From {esc(v["channel"])}.</p><p class="spt-screen__says">{esc(v["says"])}</p></li>')


def bar(l, where):
    """One playlist: a bar that says it runs until you stop it."""
    if not PL.match(l.get("list", "")):
        room.refuse(f"{where}: {l.get('list')!r} is not a YouTube playlist id.")
    if "runtime" in l:
        room.refuse(f"{where}: the playlist {l.get('title', '')[:40]!r} has a runtime. A list somebody adds to has no length to give.")
    for k in ("title", "channel", "says", "opens"):
        if not l.get(k):
            room.refuse(f"{where}: a playlist with no {k}.")
    room.words(where, [l.get("says", "")])
    src = f'https://www.youtube-nocookie.com/embed/videoseries?list={l["list"]}&amp;autoplay=1&amp;rel=0'
    return (f'<li class="spt-bar"><h3 class="spt-bar__name">{esc(l["title"])}</h3>'
            f'<p class="spt-bar__by">A playlist from {esc(l["channel"])}. {esc(l["says"])}</p>'
            f'<div class="spt-bar__play"><button type="button" class="facade" data-embed-src="{src}" data-embed-title="{esc(l["title"])}, a playlist from {esc(l["channel"])}">Put the playlist on &mdash; runs until you stop it</button></div>'
            f'<p class="spt-bar__opens">It opens on <cite>{esc(l["opens"])}</cite>. <a href="https://www.youtube.com/playlist?list={esc(l["list"])}">See the whole list on YouTube</a></p></li>')


def spot(t, where):
    """One track on Spotify: a bar that says how long before the press. A
    track has a length, as a film does, so it must say it."""
    if not SPOTIFY.match(t.get("id", "")):
        room.refuse(f"{where}: {t.get('id')!r} is not a Spotify track id, and the button would never become a player.")
    if not RUNS.match(t.get("runtime", "")):
        room.refuse(f"{where}: {t.get('title', '')[:50]!r} has no runtime. Every track says how long before the press.")
        return ""
    for k in ("title", "artist", "says"):
        if not t.get(k):
            room.refuse(f"{where}: a Spotify track with no {k}.")
    room.words(where, [t.get("says", "")])
    src = f'https://open.spotify.com/embed/track/{t["id"]}'
    return (f'<li class="spt-bar spt-spot"><h3 class="spt-bar__name">{esc(t["title"])}</h3>'
            f'<p class="spt-bar__by">By {esc(t["artist"])}, on Spotify. {esc(t["says"])}</p>'
            f'<div class="spt-bar__play spt-spot__play"><button type="button" class="facade" data-embed-src="{src}" data-embed-title="{esc(t["title"])}, by {esc(t["artist"])}, on Spotify">Play on Spotify &mdash; {esc(t["runtime"])} <span class="spt-screen__long">(about {spoken(t["runtime"])})</span></button></div>'
            f'<p class="spt-bar__opens"><a href="https://open.spotify.com/track/{esc(t["id"])}">Open it on Spotify</a></p></li>')


def facts(lines, where):
    out = []
    for f in lines:
        if not (f.get("says") and str(f.get("source", "")).startswith("https://")):
            room.refuse(f"{where}: a line with no words or no source: {f.get('says', '')[:50]!r}.")
            continue
        m = PROOF.search(f["says"])
        if m:
            room.refuse(f"{where}: {m.group(0)!r}. A line says what its study found and no more.")
        if "who" in f:
            if not f.get("kind"):
                room.refuse(f"{where}: {f['who']!r} does not say what kind of study it was.")
            tail = f' <span class="spt-fact__who">{esc(f["who"])}; {esc(f.get("kind", ""))}. <a href="{esc(f["source"])}">Read it</a></span>'
        else:
            if not f.get("source_name"):
                room.refuse(f"{where}: a fact that does not name where it was read.")
            tail = f' <a class="spt-src" href="{esc(f["source"])}">Read on {esc(f.get("source_name", ""))}</a>'
        out.append(f'<li>{esc(f["says"])}{tail}</li>')
    return "\n        ".join(out)


def dial(words):
    return f"""
  <section class="spt-dialbox">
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
    r, L, M, F, R = DATA["room"], DATA["light"], DATA["music"], DATA["films"], DATA["research"]
    room.words("the room", [DATA["intro"], r["note"], r["eyebrow"], r["back"], r["dial"], L["intro"], L["fine"], M["intro"], F["intro"], M["own"]["says"]])
    near = []
    for n in L["near"]:
        if not str(n.get("source", "")).startswith("https://"):
            room.refuse(f"{n.get('what')}: no page its distance was read on.")
        room.words(n["what"], [n["says"]])
        near.append(f'<li><b>{esc(n["what"])}</b> {esc(n["says"])} <a class="spt-src" href="{esc(n["source"])}">Read on {esc(n["source_name"])}</a></li>')
    far = []
    for f in L["far"]:
        if f.get("age") not in ("near", "mid", "far"):
            room.refuse(f"{f.get('name')}: its age must be near, mid or far.")
        if not str(f.get("source", "")).startswith("https://"):
            room.refuse(f"{f.get('name')}: no page its distance was read on.")
        room.words(f["name"], [f["says"]])
        far.append(f'<li class="spt-far spt-far--{esc(f["age"])}"><h3 class="spt-far__name">{esc(f["name"])}</h3>{room.picture(f["picture"])}'
                   f'<p class="spt-far__says">{esc(f["says"])} <a class="spt-src" href="{esc(f["source"])}">Read on {esc(f["source_name"])}</a></p></li>')
    for t in M["before"] + DATA["pretend"]:
        if "“" in t or '"' in t:
            room.refuse("a quotation inside the room's own notes.")
    pretend = " ".join(DATA["pretend"])
    if "not therapy" not in pretend or "dizzy" not in pretend:
        room.refuse("the room no longer says it is not therapy, or that moving sound can make somebody dizzy.")
    if len(M["picks"]) < 1:
        room.refuse("Helen's own films have gone from the music.")
    own = M["own"]
    if not (ROOT / own["href"].split("#")[0]).is_file() or f'id="{own["href"].split("#")[1]}"' not in (ROOT / own["href"].split("#")[0]).read_text():
        room.refuse(f"Helen's own playlist is no longer at {own['href']}.")
    nl = "\n      "
    S = M.get("spotify") or {}
    spotify = ""
    if S.get("tracks"):
        if "preview" not in S.get("note", "") or "second press" not in S.get("note", ""):
            room.refuse("the Spotify note no longer says a signed-out listener gets a preview, or that it takes a second press.")
        room.words("the Spotify note", [S["note"]])
        spotify = (f'    <h3 class="spt-sub" id="from-spotify">From Spotify</h3>\n    <p class="spt-fine">{esc(S["note"])}</p>\n'
                   f'    <ul class="spt-bars">\n      {nl.join(spot(x, "the Spotify tracks") for x in S["tracks"])}\n    </ul>\n')
    return f"""
  <div class="spt-top">
    <a class="backlink" href="faery-yurt.html#yurt-map-h">&larr; {esc(r['back'])}</a>
    <p class="spt-top__note">{esc(r['note'])}</p>
  </div>
  <header class="spt-head">
    <p class="spt-eyebrow">{esc(r['eyebrow'])}</p>
    <h1>Space Time</h1>
    <p class="spt-lede">{esc(DATA['intro'])}</p>
    {art()}
  </header>
  {room.quote('shakespeare')}

  <section class="spt-card spt-light" aria-labelledby="looking-back">
    <h2 id="looking-back">Looking out is looking back</h2>
    <p>{esc(L['intro'])}</p>
    <ul class="spt-near">
      {nl.join(near)}
    </ul>
    <ol class="spt-fars">
      {nl.join(far)}
    </ol>
    <p class="spt-fine">{esc(L['fine'])}</p>
  </section>
  {room.quote('teasdale')}

  <section class="spt-card spt-music" aria-labelledby="music-that-moves">
    <h2 id="music-that-moves">Music that moves round you</h2>
    <p>{esc(M['intro'])}</p>
    <ul class="spt-before">
      {nl.join(f"<li>{esc(t)}</li>" for t in M['before'])}
    </ul>
    <ul class="spt-screens spt-screens--picks">
      {nl.join(screen(v, "Helen's picks") for v in M['picks'])}
    </ul>
    <h3 class="spt-sub" id="sound-bars">More, as sound bars</h3>
    <ul class="spt-bars">
      {nl.join(bar(l, "the sound bars") for l in M['lists'])}
    </ul>
{spotify}    <p class="spt-own">{esc(own['says'])} <a href="{esc(own['href'])}">{esc(own['name'])}</a>.</p>
  </section>

  <section class="spt-card spt-films" aria-labelledby="deep-space">
    <h2 id="deep-space">Deep space to drift in</h2>
    <p>{esc(F['intro'])}</p>
    <h3 class="spt-sub" id="long-drifts">Long, slow ones</h3>
    <ul class="spt-screens">
      {nl.join(screen(v, "the long films") for v in F['drifts'])}
    </ul>
    <h3 class="spt-sub" id="short-flights">Short flights</h3>
    <ul class="spt-screens">
      {nl.join(screen(v, "the short flights") for v in F['flights'])}
    </ul>
    <ul class="spt-bars">
      {bar(F['list'], "the films' playlist")}
    </ul>
  </section>
  {room.quote('whitman')}

  <section class="spt-card spt-research" aria-labelledby="facts-and-research">
    <h2 id="facts-and-research">Facts and research</h2>
    <p>{esc(R['intro'])}</p>
    <h3 class="spt-sub" id="research-space-and-time">Space and time</h3>
    <ul class="spt-facts">
        {facts(R['space'], "space and time")}
    </ul>
    <h3 class="spt-sub" id="research-adhd-and-time">ADHD and time</h3>
    <p>{esc(R['adhd_intro'])}</p>
    <ul class="spt-facts">
        {facts(R['adhd'], "ADHD and time")}
    </ul>
    <h3 class="spt-sub" id="research-8d-and-bilateral-sound">8D and bilateral sound</h3>
    <p>{esc(R['sound_intro'])}</p>
    <ul class="spt-facts">
        {facts(R['sound'], "8D and bilateral sound")}
    </ul>
    <p class="spt-so">{esc(R['so'])}</p>
  </section>

  <section class="spt-card spt-pretend" aria-labelledby="will-not-pretend">
    <h2 id="will-not-pretend">What this room will not pretend</h2>
    <ul>
      {nl.join(f"<li>{esc(t)}</li>" for t in DATA['pretend'])}
    </ul>
  </section>
{dial(r['dial'])}
  <section class="spt-card spt-credits" aria-labelledby="spt-credits">
    <h2 id="spt-credits">Whose all this is</h2>
    <p>{esc(r['credits'])} Every picture&rsquo;s maker and licence is under it, and all of them are in <a href="liner-notes.html#space-time">the liner notes</a>.</p>
  </section>
  """


def main():
    if "--verify" in sys.argv:
        sys.exit(0 if room.verify() else 1)
    src = PAGE.read_text()
    out = swap(room, src, "space-time", body(), "space-time.html")
    M, F = DATA["music"], DATA["films"]
    want = len(M["picks"]) + len(M["lists"]) + len(F["drifts"]) + len(F["flights"]) + 1 + len((M.get("spotify") or {}).get("tracks", []))
    got = len(re.findall(r'<button type="button" class="facade"', out))
    if got != want:
        room.refuse(f"space-time.html has {got} play buttons and the data has {want} films and playlists.")
    head = out[:out.index("<main")]
    if "data-embed-one" not in head:
        room.refuse("the page's <body> does not say data-embed-one, so two films could play over each other.")
    if 'data-start="max"' not in head:
        room.refuse("space-time.html does not start at MAX GLITTER, Helen's standing call for her rooms.")
    if '<script src="love-embed.js" defer></script>' not in out:
        room.refuse("space-time.html does not load love-embed.js, so no button would ever play.")
    if 'class="backlink" href="faery-yurt.html' not in out:
        room.refuse("space-time.html has no way back to the yurt.")
    if 'href="space-time.html"' not in (ROOT / "faery-yurt.html").read_text():
        room.refuse("faery-yurt.html does not link to space-time.html; its map does that.")
    room.unused()
    room.check_css(CSS, moving=("spt-art__star",))
    for sel, body_ in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if "spt-art__star" in sel and re.search(r"\banimation(-name)?\s*:", body_) and 'data-intensity="max"' not in sel:
            room.refuse(f"love.css twinkles the drawing's stars outside MAX GLITTER ({sel.strip()!r}).")
    ok = not room.fail
    room.done("Space Time: its room written, every film with its runtime, every picture credited, every quotation and line of research sourced.")
    if ok and out != src:
        PAGE.write_text(out)


if __name__ == "__main__":
    main()
