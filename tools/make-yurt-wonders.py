#!/usr/bin/env python3
"""The Star Window and the Kaleidoscope in the Faery Yurt.

Helen Edgar's asks, 2026-12-11, off a list of what her yurt could still have:
"kaleidoscope mandala painter" and "star window", with, for everything she
asked for that day, "make all magical and also use real images, art, quotes
like the lord of the rings and other pages". Their data is
data/yurt-wonders.json; the pictures' and quotations' rules are
tools/yurt_rooms.py's.

It writes two sections into faery-yurt.html:

  * between yurt-stars markers, THE STAR WINDOW: the sky over the yurt for a
    date, a time and a place, looking straight up through the crown, drawn by
    yurt-stars.js from yurt-stars.json (the stars the eye can see, out of
    d3-celestial's data, BSD 3-Clause, its licence in data/) and worked out by
    arithmetic. Nothing is fetched until the window is opened, and then that
    one file of ours. The place is the Moon Calendar's, read through
    window.loveYurtMoon; the star window keeps nothing itself.
  * between yurt-kaleidoscope markers, THE KALEIDOSCOPE: a round glass to paint
    a mandala in (every stroke drawn again all round and mirrored), or to look
    at one of the yurt's real photographs through, drawn by
    yurt-kaleidoscope.js on a canvas. It keeps and sends nothing.

WHAT IT HOLDS, each a refusal, beyond tools/yurt_rooms.py's rules for a
picture and a quotation:

  * A TALE IS A STORY AND NEVER A FORTUNE. A constellation's line says its
    best-known story or how to find it; the tool refuses a star sign's
    character, a horoscope or what the stars mean for anybody.
  * EVERY TALE IS FOR A CONSTELLATION THE CATALOGUE HAS, and the catalogue has
    stars, lines and names for every one of them.
  * THE STAR WINDOW FETCHES ONE FILE OF OURS AND KEEPS NOTHING; it never asks
    the browser where the visitor is.
  * THE KALEIDOSCOPE TURNS BY ITSELF ONLY AFTER A PRESS, never quicker than
    once round in a minute (TURN in the script, in seconds), and never at
    Gentle; the tool reads the script for all three. Every ink it paints in is
    one of the yurt's declared colours, by name. Every photograph it looks at
    hangs on the page as it really is, with its credit.
  * THE STARS TWINKLE ONLY AT MAX GLITTER.

Never hand-edit between the markers.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yurt_rooms  # noqa: E402
from yurt_rooms import ROOT, esc, swap  # noqa: E402

DATA = yurt_rooms.load("yurt-wonders.json")
PAGE = ROOT / "faery-yurt.html"
CSS = (ROOT / "love.css").read_text()
STARS_JS = ROOT / "yurt-stars.js"
KAL_JS = ROOT / "yurt-kaleidoscope.js"
MOON_JS = ROOT / "yurt-moon.js"
CATALOGUE = ROOT / "yurt-stars.json"
FORTUNE = re.compile(r"\b(horoscopes?|star signs?|zodiac sign|born under|your sign|fortune|destin(y|ed)|fate|"
                     r"personalit(y|ies)|lucky|luck|compatib\w+|rules? (your|their))\b", re.I)
room = yurt_rooms.Room("the Star Window and the Kaleidoscope", "yurt-won__", DATA)


def stars():
    import json
    s = DATA["stars"]
    room.words("the star window", [s["intro"], s["fine"], s["under"]])
    try:
        cat = json.loads(CATALOGUE.read_text())
    except (OSError, ValueError):
        room.refuse("yurt-stars.json is missing or is not JSON.")
        cat = {"stars": [], "lines": {}, "constellations": {}}
    if len(cat["stars"]) < 500 or not all(len(x) >= 3 for x in cat["stars"]):
        room.refuse("yurt-stars.json has too few stars, or a star without its place and brightness.")
    if "Olaf Frohn" not in cat.get("_source", "") or not (ROOT / "data" / "yurt-stars-LICENSE.txt").is_file():
        room.refuse("the star catalogue has lost its credit to Olaf Frohn's d3-celestial, or its licence file in data/.")
    for cid in cat["constellations"]:
        if cid not in cat["lines"]:
            room.refuse(f"yurt-stars.json names the constellation {cid} and has no lines for it.")
    tales = []
    for cid, tale in s["tales"].items():
        c = cat["constellations"].get(cid)
        if not c:
            room.refuse(f"a tale for {cid!r}, which the catalogue does not have.")
            continue
        room.words(f"the tale of {c['name']}", [tale])
        m = FORTUNE.search(tale)
        if m:
            room.refuse(f"the tale of {c['name']}: {m.group(0)!r}. A tale is a story or how to find it, never a fortune.")
        tales.append(f'<li><b>{esc(c["name"])}</b>: <span data-stars-tale="{esc(cid)}">{esc(tale)}</span></li>')
    link = s["source"]
    return f"""
  <section class="hearth-card yurt-stars" aria-labelledby="star-window" data-yurt-stars>
    <h2 id="star-window">The Star Window</h2>
    <p class="section-intro">{esc(s['intro'])}</p>
    {room.quote(s['quote'])}
    <button type="button" class="yurt-magic__btn" data-stars-open hidden>Open the star window</button>
    <p class="yurt-bell__said" data-stars-said aria-live="polite"></p>
    <div class="yurt-stars__panel" data-stars-panel hidden>
      <svg class="yurt-stars__sky" data-stars-sky viewBox="0 0 640 640" role="img" aria-label="A chart of the sky, with north at the top and east on the left. The same sky is in words underneath."></svg>
      <p class="yurt-stars__when" data-stars-when></p>
      <div class="yurt-stars__row" role="group" aria-label="Turn the sky to another time">
        <button type="button" class="yurt-magic__btn" data-stars-step="-1">An hour earlier</button>
        <button type="button" class="yurt-magic__btn" data-stars-step="now">Now</button>
        <button type="button" class="yurt-magic__btn" data-stars-step="nine">Tonight at nine</button>
        <button type="button" class="yurt-magic__btn" data-stars-step="midnight">Midnight</button>
        <button type="button" class="yurt-magic__btn" data-stars-step="1">An hour later</button>
      </div>
      <h3 id="up-now">Up now</h3>
      <p class="yurt-stars__hint">Highest first. Press one to pick it out on the chart and hear about it.</p>
      <ul class="yurt-stars__list" data-stars-list></ul>
      <p class="yurt-stars__story" data-stars-story aria-live="polite"></p>
    </div>
    <details class="yurt-stars__tales">
      <summary>What the stories say about some of them</summary>
      <ul>
        {chr(10).join("        " + t for t in tales).strip()}
      </ul>
    </details>
    {room.pictures(s['pictures'])}
    <p class="yurt-stars__under">{esc(s['under'])} <a href="{esc(link['href'])}">{esc(link['text'])}</a></p>
    <p class="yurt-stars__fine">{esc(s['fine'])} The place is set in <a href="#moon-calendar">the Moon Calendar</a>.</p>
  </section>
  """


def kaleidoscope():
    k = DATA["kaleidoscope"]
    room.words("the kaleidoscope", [k["intro"], k["fine"], k["fact"]["says"]])
    declared = set(re.findall(r"(--[a-z0-9-]+)\s*:", CSS))
    inks = []
    for i, (name, says) in enumerate(k["inks"]):
        if name not in declared:
            room.refuse(f"the kaleidoscope paints in {name}, which love.css does not declare.")
        inks.append(f'<button type="button" class="yurt-kal__ink" data-kal-ink="{esc(name)}" aria-pressed="{"true" if i == 0 else "false"}">'
                    f'<span class="yurt-kal__swatch" style="background:var({esc(name)})" aria-hidden="true"></span>{esc(says)}</button>')
    looks = []
    for key, says in k["looks"]:
        ph = room.check_picture(key)
        if not ph:
            continue
        credit = re.sub(r"<[^>]+>", "", room.credit(ph)).replace("; resized.", ".")
        looks.append(f'<figure class="yurt-won__pic yurt-kal__look"><img class="yurt-won__img" src="{esc(ph["file"])}" {yurt_rooms.imgsize.attrs(ROOT / ph["file"])} '
                     f'alt="{esc(ph["shows"])}" loading="lazy" decoding="async">'
                     f'<figcaption class="yurt-won__credit">{room.credit(ph)}</figcaption>'
                     f'<button type="button" class="yurt-magic__btn" data-kal-pic="{esc(ph["file"])}" data-kal-says="{esc(says)}" data-kal-credit="{esc(credit)}" aria-pressed="false" hidden>Look at {esc(says)} through it</button></figure>')
    f = k["fact"]
    parts = "".join(f'<button type="button" class="yurt-magic__btn" data-kal-parts="{n}" aria-pressed="{"true" if n == 8 else "false"}">{n}</button>' for n in (6, 8, 12, 16))
    widths = "".join(f'<button type="button" class="yurt-magic__btn" data-kal-width="{w}" aria-pressed="{"true" if w == 6 else "false"}">{says}</button>'
                     for w, says in ((3, "Fine"), (6, "Medium"), (12, "Bold")))
    return f"""
  <section class="hearth-card yurt-kal" aria-labelledby="kaleidoscope" data-yurt-kal>
    <h2 id="kaleidoscope">The Kaleidoscope</h2>
    <p class="section-intro">{esc(k['intro'])}</p>
    <div class="yurt-kal__bench">
      <canvas class="yurt-kal__glass" data-kal-glass width="900" height="900" role="img" aria-label="The glass of the kaleidoscope."></canvas>
      <div class="yurt-kal__controls" data-kal-controls hidden>
        <div class="yurt-kal__row" role="group" aria-label="What the glass does">
          <button type="button" class="yurt-magic__btn" data-kal-mode-btn="paint" aria-pressed="true">Paint a mandala</button>
          <button type="button" class="yurt-magic__btn" data-kal-mode-btn="look" aria-pressed="false">Look through the kaleidoscope</button>
        </div>
        <p class="yurt-kal__label" id="kal-parts">How many parts</p>
        <div class="yurt-kal__row" role="group" aria-labelledby="kal-parts">{parts}</div>
        <div data-kal-for="paint">
          <p class="yurt-kal__label" id="kal-inks">Paint in</p>
          <div class="yurt-kal__row" role="group" aria-labelledby="kal-inks">{''.join(inks)}</div>
          <p class="yurt-kal__label" id="kal-brush">Brush</p>
          <div class="yurt-kal__row" role="group" aria-labelledby="kal-brush">{widths}</div>
          <div class="yurt-kal__row">
            <button type="button" class="yurt-magic__btn" data-kal-one>Paint one for me</button>
            <button type="button" class="yurt-magic__btn" data-kal-undo>Take that back</button>
            <button type="button" class="yurt-magic__btn" data-kal-clear>Start again</button>
          </div>
          <p class="yurt-kal__hint">Drag in the glass to paint. With a keyboard, Tab to the glass, then the arrow keys move the brush and Space puts it down and lifts it.</p>
        </div>
        <div data-kal-for="look" hidden>
          <div class="yurt-kal__row">
            <button type="button" class="yurt-magic__btn" data-kal-turn>Turn it</button>
            <button type="button" class="yurt-magic__btn" data-kal-drift aria-pressed="false">Let it turn slowly</button>
          </div>
          <p class="yurt-kal__hint">Choose what to look at from the photographs below.</p>
        </div>
        <div class="yurt-kal__row"><button type="button" class="yurt-magic__btn" data-kal-save>Save it as a picture</button></div>
      </div>
    </div>
    <p class="yurt-bell__said" data-kal-said aria-live="polite"></p>
    <h3 id="what-it-can-look-at">What it can look at</h3>
    <div class="yurt-won__pics">{''.join(looks)}</div>
    <p class="yurt-kal__fact">{esc(f['says'])} <a href="{esc(f['source'])}">Read about kaleidoscopes on {esc(f['source_name'])}</a></p>
    <p class="yurt-stars__fine">{esc(k['fine'])}</p>
  </section>
  """


def check_scripts():
    room.check_script(STARS_JS, allow=("send",))
    if STARS_JS.is_file():
        js = re.sub(r"/\*.*?\*/", "", STARS_JS.read_text(), flags=re.S)
        got = re.findall(r"fetch\(\s*'([^']+)'", js)
        if got != ["/yurt-stars.json"]:
            room.refuse(f"yurt-stars.js fetches {got}. It fetches /yurt-stars.json, once, on a press, and nothing else.")
    room.check_script(KAL_JS, allow=("timer",))
    if KAL_JS.is_file():
        js = re.sub(r"/\*.*?\*/", "", KAL_JS.read_text(), flags=re.S)
        m = re.search(r"var TURN = (\d+)", js)
        if not m or int(m.group(1)) < 60:
            room.refuse("yurt-kaleidoscope.js turns quicker than once round in a minute (TURN). Slower is the rule.")
        if "setInterval" in js or "setTimeout" in js:
            room.refuse("yurt-kaleidoscope.js runs a timer. It draws while turning, by animation frames, and only after a press.")
        if "level() === 'gentle'" not in js or "document.hidden" not in js:
            room.refuse("yurt-kaleidoscope.js no longer stops turning at Gentle or in a hidden tab.")
        if "requestAnimationFrame(frame)" not in js or js.count("turning = requestAnimationFrame(frame)") != 2:
            room.refuse("yurt-kaleidoscope.js starts turning somewhere other than the press and its own next frame.")
    if "window.loveYurtMoon" not in MOON_JS.read_text():
        room.refuse("yurt-moon.js no longer tells the star window where the Moon Calendar is set to (window.loveYurtMoon).")


def main():
    if "--verify" in sys.argv:
        sys.exit(0 if room.verify() else 1)
    src = PAGE.read_text()
    out = swap(room, src, "yurt-stars", stars(), "faery-yurt.html")
    out = swap(room, out, "yurt-kaleidoscope", kaleidoscope(), "faery-yurt.html")
    for href, what in (('href="#star-window"', "The Star Window"), ('href="#kaleidoscope"', "The Kaleidoscope")):
        if href not in out:
            room.refuse(f"the yurt's contents list has no line for {what}.")
    for js in ("yurt-stars.js", "yurt-kaleidoscope.js"):
        if f'<script src="{js}" defer></script>' not in out:
            room.refuse(f"faery-yurt.html does not load {js}.")
    room.unused()
    room.check_css(CSS, moving=("yurt-stars__star",))
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if "yurt-stars__star" in sel and re.search(r"\banimation(-name)?\s*:", body) and 'data-intensity="max"' not in sel:
            room.refuse(f"love.css twinkles the star window's stars outside MAX GLITTER ({sel.strip()!r}).")
    check_scripts()
    room.done("The Star Window and the Kaleidoscope: written into faery-yurt.html, every picture credited and every quotation sourced.")
    if out != src:
        PAGE.write_text(out)


if __name__ == "__main__":
    main()
