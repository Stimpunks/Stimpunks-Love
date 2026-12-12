#!/usr/bin/env python3
"""Midwinter in the Faery Yurt.

Helen Edgar's ask, 2026-12-11, off a list of what her yurt could still have:
"start with midwinter in the yurt", and then, for it and everything after it,
"make all magical and also use real images, art, quotes like the lord of the
rings and other pages". Its data is data/yurt-midwinter.json and its drawing is
tools/yurt_winter_art.py.

It writes, into faery-yurt.html:

  * between yurt-midwinter markers, the whole section: a drawing of the yurt on
    a snowy night with a lantern to light and snow to let fall, and then its
    parts, each with its words, its photographs or paintings, and a quotation;
  * between yurt-midwinter:crown markers, in the overlay beside the crown at
    the head of the page, a cap of snow and a few flakes, shipped hidden;
  * between yurt-midwinter:globe markers, among the Small odd things, a snow
    globe with the yurt in it (the same drawing, small), there all year, whose
    snow flies up and settles on a press of Shake the snow globe and never by
    itself: at Regular and MAX, with the words the same at Gentle;

and into cel-in-faery-yurt.js, between yurt-midwinter markers, YURT_MIDWINTER:
the same first and last day, which the room on Cel Street dresses itself by.

yurt-midwinter.js shows the crown's snow and leaves the box open from the
first of December to Twelfth Night by the date on the visitor's own device,
folds the box the rest of the year (it still opens), and says how many nights
it is to the longest one. It keeps and sends nothing.

WHAT THIS TOOL HOLDS, each a refusal:

  * EVERY PICTURE IS A REAL ONE, FREE TO USE AND CREDITED WHERE IT HANGS: on
    disk, a JPEG with no camera data, under a licence this site can use (no NC,
    no ND), with its Commons page, who made it, what it shows in words and how
    it is known to be real, and a painting its title and date. Glow Wild
    Hollow's rules. Nothing is drawn over one, so the snow falls only in the
    drawing: the tool refuses a §14 rule that filters or covers a picture.
  * EVERY QUOTATION NAMES ITS AUTHOR, WORK, YEAR AND THE TEXT IT WAS READ IN,
    and --verify fetches that text and finds every line in it, word for word.
    That needs the network, so check-all.sh never passes --verify.
  * THE DRAWING USES HER DECLARED INKS BY NAME and writes no word.
  * THE SNOW FALLS AND THE LIGHTS TWINKLE ONLY UNDER THE DIAL: by themselves at
    MAX GLITTER, the snow at Regular only after Let it snow, and nothing at
    Gentle. The tool refuses a rule that animates them anywhere else, and a
    script that keeps, sends or runs on a timer.
  * NOTHING HERE IS A REMEDY. The room's own words never say what a plant or
    the cold does for a body; mistletoe's line is a warning, and stays one.

Never hand-edit between the markers. The words are the yurt's and Helen's to
change, in the data file.
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import imgsize  # noqa: E402
import yurt_winter_art as art  # noqa: E402

DATA = json.loads((ROOT / "data" / "yurt-midwinter.json").read_text())
PAGE = ROOT / "faery-yurt.html"
ROOMPAGE = ROOT / "midwinter-in-the-yurt.html"
CSS = (ROOT / "love.css").read_text()
SCRIPT = ROOT / "yurt-midwinter.js"
ROOM = ROOT / "cel-in-faery-yurt.js"
ART = Path(__file__).resolve().parent / "yurt_winter_art.py"
FREE = {"Public domain", "CC0", "CC BY 2.0", "CC BY 3.0", "CC BY 4.0",
        "CC BY-SA 2.0", "CC BY-SA 2.5", "CC BY-SA 3.0", "CC BY-SA 4.0"}
CURE = re.compile(r"\b(heals?|healing|cures?|remed(y|ies)|good for (you|your)|boosts?|immune|medicin\w*|"
                  r"treats?|treatment|wellness|detox\w*)\b", re.I)
fail = []


def refuse(msg):
    fail.append(msg)


def esc(s):
    return html.escape(s, quote=True)


def jpeg_exif(path):
    b = path.read_bytes()
    if b[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 4 < len(b) and b[i] == 0xFF:
        m, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
        if m == 0xE1 and (b[i + 4:i + 8] == b"Exif" or b[i + 4:i + 9] == b"http:"):
            return True
        if m == 0xDA:
            break
        i += 2 + n
    return False


def picture(key):
    ph = DATA["pictures"].get(key)
    w = f"picture {key!r}"
    if not ph:
        refuse(f"{w}: a part asks for it and the data has no such picture.")
        return ""
    f = ROOT / ph.get("file", "")
    if not f.is_file():
        refuse(f"{w}: no file at {ph.get('file')}.")
        return ""
    ex = jpeg_exif(f)
    if ex is None:
        refuse(f"{w}: {ph['file']} is not a JPEG.")
    elif ex:
        refuse(f"{w}: {ph['file']} still carries camera data. Save it again without.")
    if ph.get("licence") not in FREE:
        refuse(f"{w}: licence {ph.get('licence')!r} is not one this site can use (no NC, no ND).")
    lu = ph.get("licence_url") or ""
    if ph.get("licence") not in ("Public domain", "CC0") and not lu.startswith("https://creativecommons.org/"):
        refuse(f"{w}: no link to its licence, which crediting it needs.")
    if not str(ph.get("commons", "")).startswith("https://commons.wikimedia.org/wiki/File:"):
        refuse(f"{w}: no Commons file page, where its licence lives.")
    for k in ("by", "shows", "real"):
        if not ph.get(k):
            refuse(f"{w}: no {k}.")
    kind = ph.get("kind")
    if kind not in ("photograph", "painting"):
        refuse(f"{w}: kind must be photograph or painting.")
    if kind == "painting" and not (ph.get("title") and ph.get("date")):
        refuse(f"{w}: a painting needs its title and its date.")
    if ph.get("licence") in ("Public domain", "CC0"):
        lic = "public domain"
    else:
        lic = f'<a href="{esc(lu)}">{esc(ph["licence"])}</a>'
    when = f', {esc(ph["date"])}' if ph.get("date") else ""
    if kind == "painting":
        who = f'<cite>{esc(ph["title"])}</cite> by {esc(ph["by"])}{when}'
    else:
        who = f'Photograph by {esc(ph["by"])}{when}'
    cls = "mdw__pic" + (" mdw__pic--big" if ph.get("big") else "") + (" mdw__pic--tall" if ph.get("tall") else "")
    return (f'<figure class="{cls}"><img class="mdw__img" src="{esc(ph["file"])}" {imgsize.attrs(f)} '
            f'alt="{esc(ph.get("shows", ""))}" loading="lazy" decoding="async">'
            f'<figcaption class="mdw__credit">{who}, {lic}, <a href="{esc(ph["commons"])}">via Wikimedia Commons</a>; resized.</figcaption></figure>')


def quote(key):
    q = DATA["quotes"].get(key)
    w = f"quotation {key!r}"
    if not q:
        refuse(f"{w}: a part asks for it and the data has no such quotation.")
        return ""
    for k in ("lines", "by", "work", "year", "where", "source", "text", "source_name"):
        if not q.get(k):
            refuse(f"{w}: no {k}.")
    if not str(q.get("source", "")).startswith("https://www.gutenberg.org/"):
        refuse(f"{w}: its source is not a Project Gutenberg text, which is where these were read.")
    verses, cur = [], []
    for line in q.get("lines", []):
        if line == "":
            verses.append(cur)
            cur = []
        else:
            cur.append(esc(line))
    verses.append(cur)
    body = "".join("<p>" + "<br>".join(v) + "</p>" for v in verses if v)
    gloss = f' {esc(q["gloss"])}' if q.get("gloss") else ""
    return (f'<figure class="mdw__quote"><blockquote>{body}</blockquote>'
            f'<figcaption>{esc(q.get("by", ""))}, <cite>{esc(q.get("work", ""))}</cite>, {esc(q.get("year", ""))}: '
            f'{esc(q.get("where", ""))}. Read in <a href="{esc(q.get("source", ""))}">{esc(q.get("source_name", ""))}</a>.{gloss}</figcaption></figure>')


def link(l):
    return f'<p class="mdw__go"><a href="{esc(l["href"])}">{esc(l["text"])}</a></p>'


def part(p):
    w = f"part {p.get('id')!r}"
    if not re.fullmatch(r"[a-z][a-z0-9-]*", p.get("id", "")):
        refuse(f"{w}: its id must be lower case words and hyphens.")
    if not p.get("title") or not p.get("words"):
        refuse(f"{w}: no title or no words.")
    for s in list(p.get("words", [])) + [p.get("after", "")]:
        m = CURE.search(s)
        if m:
            refuse(f"{w}: {m.group(0)!r} in its words. Nothing in the midwinter box says what a plant or the cold does for a body.")
        if "“" in s or '"' in s:
            refuse(f"{w}: a quotation inside its own words. A quotation goes in `quotes`, with its source.")
    o = [f'<section class="mdw-card mdw__part" aria-labelledby="{esc(p["id"])}"><h2 id="{esc(p["id"])}">{esc(p["title"])}</h2>']
    o += [f"<p>{esc(s)}</p>" for s in p.get("words", [])]
    if p.get("quote"):
        o.append(quote(p["quote"]))
    if p.get("after"):
        o.append(f'<p>{esc(p["after"])}</p>')
    pics = [picture(k) for k in p.get("pictures", [])]
    if pics:
        o.append('<div class="mdw__pics">' + "".join(pics) + "</div>")
    if p.get("source"):
        o.append(link(p["source"]))
    if p.get("link"):
        o.append(link(p["link"]))
    o.append("</section>")
    return "\n    ".join(o)


def dial():
    return f"""
  <section class="mdw-dialbox">
    <div class="dial">
      <p class="dial__label" id="dial-label">HOW LOUD DO YOU WANT IT?</p>
      <div class="dial__row" role="group" aria-labelledby="dial-label">
        <button type="button" class="dial__btn" data-level="gentle"  aria-pressed="false">Gentle</button>
        <button type="button" class="dial__btn" data-level="regular" aria-pressed="false">Regular</button>
        <button type="button" class="dial__btn" data-level="max"     aria-pressed="false">MAX GLITTER</button>
      </div>
      <p class="dial__note" aria-live="polite"></p>
      <p class="dial__fine">{esc(DATA['room']['dial'])}</p>
    </div>
  </section>"""


def section():
    """The whole room, between the midwinter markers in its own page."""
    s, r = DATA["season"], DATA["room"]
    md = lambda v: f"{v[0]}-{v[1]}"  # noqa: E731
    for txt in (r["note"], r["eyebrow"], r["back"], r["dial"], r["credits"]):
        m = CURE.search(txt)
        if m:
            refuse(f"the room's own words: {m.group(0)!r}.")
    parts = "\n    ".join(part(p) for p in DATA["parts"])
    return f"""
  <div class="mdw-top">
    <a class="backlink" href="faery-yurt.html#yurt-map-h">&larr; {esc(r['back'])}</a>
    <p class="mdw-top__note">{esc(r['note'])}</p>
  </div>
  <header class="mdw-head">
    <p class="mdw-eyebrow">{esc(r['eyebrow'])}</p>
    <h1>Midwinter in the Yurt</h1>
    <p class="mdw-lede">{esc(DATA['intro'])}</p>
  </header>
  <section class="mdw" aria-label="The yurt in the snow" data-yurt-midwinter data-from="{md(s['from'])}" data-to="{md(s['to'])}" data-night="{md(s['night'])}">
    <p class="mdw__when" data-mdw-when>The yurt is dressed for midwinter {esc(s['says'])}, by the date on your own device. The days are the northern hemisphere&rsquo;s.</p>
    <div class="mdw__stage">{art.scene()}</div>
    <p class="sr">{esc(DATA['scene_says'])}</p>
    <div class="mdw__row" data-mdw-controls hidden>
      <button type="button" class="mdw-btn" data-mdw-lantern aria-pressed="false">Light the lantern</button>
      <button type="button" class="mdw-btn" data-mdw-snow aria-pressed="false">Let it snow</button>
    </div>
    <p class="mdw-said" data-mdw-said aria-live="polite"></p>
  </section>
{dial()}
  <div class="mdw-parts">
    {parts}
    {globe()}
  </div>
  <section class="mdw-card mdw-credits" aria-labelledby="mdw-credits">
    <h2 id="mdw-credits">Whose all this is</h2>
    <p>{esc(r['credits'])} Every picture&rsquo;s maker and licence is under it, and all of them are in <a href="liner-notes.html#midwinter-in-the-yurt">the liner notes</a>.</p>
  </section>
  """


def globe():
    g = DATA["globe"]
    f = g["fact"]
    for txt in (g["words"], f["says"]):
        m = CURE.search(txt)
        if m:
            refuse(f"the snow globe: {m.group(0)!r} in its words.")
    if not str(f.get("source", "")).startswith("https://"):
        refuse("the snow globe's fact names no source.")
    return f"""
<section class="mdw-card mdw-globe" aria-labelledby="a-snow-globe-on-the-sill" data-mdw-globe data-shaken="{esc(g['shaken'])}" data-gentle="{esc(g['gentle'])}">
        {art.globe()}
        <h2 id="a-snow-globe-on-the-sill">{esc(g['title'])}</h2>
        <p>{esc(g['words'])}</p>
        <p class="mdw-globe__fact">{esc(f['says'])} <a href="{esc(f['source'])}">Read about snow globes on {esc(f['source_name'])}</a></p>
        <button type="button" class="mdw-btn" data-mdw-globe-shake hidden>Shake the snow globe</button>
        <p class="mdw-said" data-mdw-globe-said aria-live="polite"></p>
      </section>"""


def swap(src, name, body, where="faery-yurt.html"):
    a, b = f"<!-- {name}:begin -->", f"<!-- {name}:end -->"
    if src.count(a) != 1 or src.count(b) != 1:
        refuse(f"{where} needs exactly one pair of {name} markers.")
        return src
    i, j = src.index(a) + len(a), src.index(b)
    return src[:i] + body + src[j:]


def check_art():
    src = ART.read_text()
    declared = set(re.findall(r"(--[a-z0-9-]+)\s*:", CSS))
    for name in set(re.findall(r'ink\("([a-z0-9-]+)"\)', src)):
        if "--" + name not in declared:
            refuse(f"yurt_winter_art.py draws in --{name}, which love.css does not declare.")
    if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", src):
        refuse("yurt_winter_art.py writes a colour out. It draws only in her declared inks, by name.")
    if "<text" in src or "<image" in src:
        refuse("yurt_winter_art.py writes a word or brings in a picture. The drawing is a drawing, and its words are in the data.")


def check_css():
    moving = ("mdw__fall", "mdw__star", "mdw__bulb", "crown-snow__fall", "mdw-globe__flake", "mdw-globe__star")
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", CSS):
        if re.search(r"\banimation(-name)?\s*:", body) and any(m in sel for m in moving):
            for one in sel.split(","):
                if any(m in one for m in moving) and "data-intensity" not in one:
                    refuse(f"love.css animates {one.strip()!r} outside the dial. The snow and the lights move only under html[data-intensity].")
                if any(m in one for m in moving) and 'data-intensity="gentle"' in one and ":not(" not in one:
                    refuse(f"love.css animates {one.strip()!r} at Gentle.")
        if "mdw__img" in sel and re.search(r"\bfilter\s*:|mix-blend-mode|opacity\s*:", body):
            refuse(f"love.css filters or fades a midwinter picture ({sel.strip()!r}). Nothing is done to a picture but framing it.")
    for k in ("mdw__fall", "mdw__img", "mdw__quote", "crown-snow"):
        if k not in CSS:
            refuse(f"love.css has no rule for .{k}.")


def check_script():
    if not SCRIPT.is_file():
        refuse("yurt-midwinter.js is missing.")
        return
    js = re.sub(r"/\*.*?\*/|//[^\n]*", "", SCRIPT.read_text(), flags=re.S)
    for bad, why in ((r"localStorage|sessionStorage|indexedDB|document\.cookie", "keeps something"),
                     (r"\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource", "sends something"),
                     (r"setInterval|setTimeout|requestAnimationFrame", "runs on a timer"),
                     (r"innerHTML|insertAdjacentHTML|document\.write", "writes markup from a string"),
                     (r"geolocation|getTimezoneOffset|Intl\.DateTimeFormat", "asks where the visitor is")):
        if re.search(bad, js):
            refuse(f"yurt-midwinter.js {why}. It reads the date once, answers two buttons, and that is all.")


def verify():
    ok = True
    for key, q in DATA["quotes"].items():
        req = urllib.request.Request(q["text"], headers={"User-Agent": "stimpunks.world quotation check"})
        text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
        flat = re.sub(r"\s+", " ", text)
        for line in q["lines"]:
            if line and line not in flat:
                ok = False
                print(f"NOT FOUND in {q['text']}: {key}: {line}")
    print("Every line of every quotation is in its Project Gutenberg text, word for word." if ok
          else "REFUSING: a quotation is not in its source as written.")
    return ok


def main():
    if "--verify" in sys.argv:
        sys.exit(0 if verify() else 1)
    used = {k for p in DATA["parts"] for k in p.get("pictures", [])}
    for k in DATA["pictures"]:
        if k not in used:
            refuse(f"picture {k!r} is in the data and no part hangs it.")
    usedq = {p["quote"] for p in DATA["parts"] if p.get("quote")}
    for k in DATA["quotes"]:
        if k not in usedq:
            refuse(f"quotation {k!r} is in the data and no part says it.")
    ids = [p.get("id") for p in DATA["parts"]]
    if len(ids) != len(set(ids)):
        refuse("two parts share an id.")
    # The yurt's own page keeps one thing, the snow past its crown, with the
    # season's days on it for yurt-midwinter.js. Everything else is the room's.
    s = DATA["season"]
    days = f' data-from="{s["from"][0]}-{s["from"][1]}" data-to="{s["to"][0]}-{s["to"][1]}"'
    crown = art.crown_snow().replace(" data-crown-snow", " data-crown-snow" + days, 1)
    src = PAGE.read_text()
    out = swap(src, "yurt-midwinter:crown", crown)
    if '<script src="yurt-midwinter.js" defer></script>' not in out:
        refuse("faery-yurt.html does not load yurt-midwinter.js, which shows the snow past the crown.")
    for gone in ("<!-- yurt-midwinter:begin -->", "<!-- yurt-midwinter:globe:begin -->", 'id="midwinter"'):
        if gone in out:
            refuse("faery-yurt.html still carries the midwinter section. Helen asked for it off her first page, in a room of its own (2026-12-12).")
    if 'href="midwinter-in-the-yurt.html"' not in out:
        refuse("faery-yurt.html does not link to Midwinter in the Yurt; its map does that.")
    rsrc = ROOMPAGE.read_text()
    rout = swap(rsrc, "midwinter", section(), "midwinter-in-the-yurt.html")
    for need, why in (('<script src="yurt-midwinter.js" defer></script>', "does not load yurt-midwinter.js"),
                      ('data-start="max"', "does not start at MAX GLITTER, Helen's standing call for her rooms"),
                      ('class="backlink" href="faery-yurt.html', "has no way back to the yurt")):
        if need not in rout:
            refuse(f"midwinter-in-the-yurt.html {why}.")
    room = ROOM.read_text()
    a, b = "/* yurt-midwinter:begin */", "/* yurt-midwinter:end */"
    if room.count(a) != 1 or room.count(b) != 1:
        refuse("cel-in-faery-yurt.js needs exactly one pair of yurt-midwinter markers.")
        room2 = room
    else:
        days = json.dumps({"from": DATA["season"]["from"], "to": DATA["season"]["to"]})
        room2 = room[:room.index(a) + len(a)] + f"\n      var YURT_MIDWINTER = {days};\n" + room[room.index(b):]
    check_art()
    check_css()
    check_script()
    if fail:
        print("REFUSING: Midwinter in the yurt.\n  " + "\n  ".join(fail))
        sys.exit(1)
    if out != src:
        PAGE.write_text(out)
    if rout != rsrc:
        ROOMPAGE.write_text(rout)
    if room2 != room:
        ROOM.write_text(room2)
    print("Midwinter in the Yurt: its room written, with the snow past the crown on the yurt's own page; every picture credited and every quotation sourced.")


if __name__ == "__main__":
    main()
