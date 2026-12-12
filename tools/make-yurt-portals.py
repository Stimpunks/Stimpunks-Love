#!/usr/bin/env python3
"""Three rooms through new ways out of the Faery Yurt: The Secret Garden,
A Midsummer Night's Dream and Avalon.

Helen Edgar's asks, 2026-12-11, off a list of what her yurt could still have
("lets do midsummer nights dream, avalon, secret garden ..."), each a world
that is out of copyright, and for all of them "make all magical and also use
real images, art, quotes like the lord of the rings and other pages". Each has
its own data file (data/the-secret-garden.json, data/a-midsummer-nights-dream.json,
data/avalon.json), its own section of love.css under its own prefix (sgd-,
mnd-, avl-), its own drawing (tools/yurt_portal_art.py, in that room's inks)
and its own small script. make-coworking.py's arrangement: one tool writes
every room's generated parts in a shared shape, and no room shares a look.

For each room it writes, between portal markers in the room's page, the whole
of <main> but the job marker: the way back, the head with the drawing and what
there is to press, the dial, the parts (words, a quotation, photographs and
paintings), what the room will not pretend, some facts with where each was
read, and whose everything is. And between yurt-portal:<key> markers in
faery-yurt.html, the way through: the same drawing, small, and a few words.

WHAT IT HOLDS, each a refusal, beyond tools/yurt_rooms.py's rules for a
picture, a quotation and a room's own words:

  * EVERY ROOM IS A REAL WORK OUT OF COPYRIGHT EVERYWHERE, AND SAYS WHOSE.
    The page must name its author in its credits.
  * NOBODY IS DRAWN. The drawings are places and things; the people of each
    story are in the old paintings, credited to their painters.
  * WHAT A ROOM WILL NOT PRETEND IS ON THE PAGE. The Secret Garden says out
    loud that a garden is not a cure and that the book speaks of India in the
    Empire's words; the tool refuses the page without both, and refuses a
    quotation there that has the garden making anybody well.
  * A MIDSUMMER NIGHT'S DREAM'S CHARM NAMES A THING AND NEVER A PERSON, and
    the tool reads the list.
  * NOTHING MOVES BELOW MAX GLITTER, and at MAX only a slow change of
    opacity (stars, glow-worms); the tool refuses any other animation in the
    three sections. Every change in a drawing is a press, shown at once.
  * EVERY SCRIPT KEEPS NOTHING, SENDS NOTHING, RUNS NO TIMER and writes no
    markup from a string.

Never hand-edit between the markers.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yurt_portal_art as art  # noqa: E402
import yurt_rooms  # noqa: E402
from yurt_rooms import ROOT, esc, swap  # noqa: E402

CSS = (ROOT / "love.css").read_text()
YURT = ROOT / "faery-yurt.html"
ROOMS = (
    {"key": "sgd", "data": "the-secret-garden.json", "page": "the-secret-garden.html", "script": "secret-garden.js", "name": "The Secret Garden"},
    {"key": "mnd", "data": "a-midsummer-nights-dream.json", "page": "a-midsummer-nights-dream.html", "script": "midsummer.js", "name": "A Midsummer Night’s Dream"},
    {"key": "avl", "data": "avalon.json", "page": "avalon.html", "script": "avalon.js", "name": "Avalon"},
)
PEOPLE = re.compile(r"\b(you|your|him|her|them|somebody|someone|anybody|anyone|a person|people|man|woman|boy|girl|child)\b", re.I)


def dial(d):
    return f"""
  <section class="{d['key']}-dialbox">
    <div class="dial">
      <p class="dial__label" id="dial-label">HOW LOUD DO YOU WANT IT?</p>
      <div class="dial__row" role="group" aria-labelledby="dial-label">
        <button type="button" class="dial__btn" data-level="gentle"  aria-pressed="false">Gentle</button>
        <button type="button" class="dial__btn" data-level="regular" aria-pressed="false">Regular</button>
        <button type="button" class="dial__btn" data-level="max"     aria-pressed="false">MAX GLITTER</button>
      </div>
      <p class="dial__note" aria-live="polite"></p>
      <p class="dial__fine">{esc(d['dial'])}</p>
    </div>
  </section>"""


def controls(room, d):
    """What there is to press under the drawing; each room's own, shipped hidden."""
    k, c = d["key"], d["press"]
    off = ' aria-pressed="false"'

    def btn(attr, text, extra=""):
        return f'<button type="button" class="{k}-btn" {attr}{extra}>{esc(text)}</button>'

    says = " ".join(f'data-say-{name}="{esc(text)}"' for name, text in c["says"].items())
    room.words(f"{d['name']}: what its buttons say", list(c["says"].values()))
    if k == "sgd":
        seasons = "".join(btn(f'data-sgd-season="{s}"', s.capitalize(), off) for s in ("winter", "spring", "summer", "autumn"))
        body = (f'<div class="{k}-row">' + btn("data-sgd-robin", "Follow the robin") + btn("data-sgd-key", "Lift the ivy and turn the key")
                + btn("data-sgd-earth", "Ask for a bit of earth") + btn("data-sgd-shut", "Shut the door again") + "</div>"
                + f'<p class="{k}-label" id="sgd-seasons">The garden in</p><div class="{k}-row" role="group" aria-labelledby="sgd-seasons">{seasons}</div>')
    elif k == "mnd":
        things = c["idleness"]
        for t in things:
            if PEOPLE.search(t):
                room.refuse(f"A Midsummer Night's Dream: the charm could land on {t!r}. It names a thing, never a person.")
        body = (f'<div class="{k}-row">' + btn("data-mnd-worms", "Light the glow-worms", off)
                + btn("data-mnd-flower", "Squeeze the little flower") + btn("data-mnd-herb", "Use the other herb")
                + btn("data-mnd-puck", "Send Puck round the earth") + "</div>"
                + f'<ul class="{k}-things" data-mnd-things hidden>' + "".join(f"<li>{esc(t)}</li>" for t in things) + "</ul>")
    else:
        body = f'<div class="{k}-row">' + btn("data-avl-row", "Cast off") + btn("data-avl-sword", "Give the sword back to the lake", off) + "</div>"
    return (f'<div class="{k}-press" data-{k}-press {says} hidden>{body}</div>'
            f'<p class="{k}-said" data-{k}-said aria-live="polite"></p>')


def page(room, d):
    k = d["key"]
    room.words(d["name"], [d["lede"], d["scene_says"], d["credits"], d["dial"], d["yurt"]["words"]] + [w for p in d["parts"] for w in p.get("words", []) + [p.get("after", "")]])
    parts = []
    for p in d["parts"]:
        if not re.fullmatch(r"[a-z][a-z0-9-]*", p.get("id", "")):
            room.refuse(f"{d['name']}: a part's id must be lower case words and hyphens ({p.get('id')!r}).")
        o = [f'<section class="{k}-part" aria-labelledby="{esc(p["id"])}">', f'<h2 id="{esc(p["id"])}">{esc(p["title"])}</h2>']
        o += [f"<p>{esc(s)}</p>" for s in p.get("words", [])]
        for q in ([p["quote"]] if p.get("quote") else []) + p.get("quotes", []):
            o.append(room.quote(q))
        if p.get("after"):
            o.append(f'<p>{esc(p["after"])}</p>')
        if p.get("pictures"):
            o.append(room.pictures(p["pictures"]))
        o.append("</section>")
        parts.append("\n    ".join(o))
    notes = ""
    if d.get("notes"):
        notes = (f'<section class="{k}-part {k}-notes" aria-labelledby="{k}-honest"><h2 id="{k}-honest">{esc(d["notes"]["title"])}</h2>'
                 + "".join(f"<p>{esc(s)}</p>" for s in d["notes"]["words"]) + "</section>")
    facts = ""
    if d.get("facts"):
        facts = (f'<section class="{k}-part" aria-labelledby="{k}-facts"><h2 id="{k}-facts">{esc(d["facts_title"])}</h2><ul class="{k}-facts">'
                 + "".join(room.fact(f) for f in d["facts"]) + "</ul></section>")
    y = d["yurt"]
    return f"""
  <div class="{k}-top">
    <a class="backlink" href="faery-yurt.html#{esc(y['id'])}">&larr; {esc(d['back'])}</a>
    <p class="{k}-top__note">{esc(d['note'])}</p>
  </div>

  <header class="{k}-head">
    <p class="{k}-eyebrow">{esc(d['eyebrow'])}</p>
    <h1>{esc(d['name'])}</h1>
    <p class="{k}-lede">{esc(d['lede'])}</p>
    <div class="{k}-stage" data-{k}-stage>{art.SCENES[k]()}</div>
    <p class="sr">{esc(d['scene_says'])}</p>
    {controls(room, d)}
  </header>
{dial(d)}

  {chr(10).join("  " + p for p in parts).strip()}

  {notes}

  {facts}

  <section class="{k}-part {k}-credits" aria-labelledby="{k}-whose">
    <h2 id="{k}-whose">Whose all this is</h2>
    <p>{esc(d['credits'])}</p>
    <p>Every photograph and painting here is a real one, from Wikimedia Commons, scaled down and saved with no camera data, with whose it is under it and nothing drawn over it. Every quotation was found word for word in the Project Gutenberg text named under it. The drawing at the top is ours, drawn by code for this room; nobody is drawn in it.</p>
  </section>
"""


def way(room, d):
    """The way through, on the yurt's page: the room's drawing, small, in the
    yurt's own classes (a page never wears another room's class names)."""
    k, y = d["key"], d["yurt"]
    svg = art.SCENES[k](uid="-y")
    svg = re.sub(r'class="([^"]*)"', lambda m: 'class="' + " ".join("yw-" + c for c in m.group(1).split()) + '"', svg)
    return f"""
  <section>
    <h2 id="{esc(y['id'])}">{esc(d['name'])}</h2>
    <div class="yurt-way yurt-way--{k}">
      <a class="yurt-way__go" href="{esc(d['page'])}" aria-label="{esc(y['label'])}">{svg}</a>
      <div>
        <p>{esc(y['words'])}</p>
        <p><a href="{esc(d['page'])}">{esc(y['go'])}</a></p>
      </div>
    </div>
  </section>
  """


def check_section(room, d):
    """Nothing in a room's section moves below MAX, and at MAX only opacity."""
    k = d["key"]
    start = CSS.find(f"SUBROOM: {d['plain']}")
    if start < 0:
        room.refuse(f"love.css has no section headed SUBROOM: {d['plain']}.")
        return
    end = CSS.find("\n/* §", start + 10)
    sec = CSS[start:end if end > 0 else len(CSS)]
    if re.search(r"(?<![-\w])transition\s*:|(?<![-\w])transform\s*:", re.sub(r"/\*.*?\*/", "", sec, flags=re.S)):
        room.refuse(f"{d['name']}'s section of love.css has a transition or a transform. Every change there is a press, shown at once.")
    for name, body in re.findall(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)", sec):
        if re.search(r"transform|translate|rotate|scale|left|top|width|height", body):
            room.refuse(f"{d['name']}: the keyframes {name} move something. Only a slow change of opacity is allowed, at MAX.")
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", sec):
        if re.search(r"\banimation(-name)?\s*:", body) and 'data-intensity="max"' not in sel:
            room.refuse(f"{d['name']}: love.css animates {sel.strip()!r} outside MAX GLITTER.")
    room.check_css(sec)
    declared = set(re.findall(r"(--[a-z0-9-]+)\s*:", CSS))
    for name in set(re.findall(rf"var\((--{k}-[a-z0-9-]+)\)", sec)):
        if name not in declared:
            room.refuse(f"{d['name']}: love.css uses {name} and never declares it.")


def check_art():
    src = (Path(__file__).resolve().parent / "yurt_portal_art.py").read_text()
    declared = set(re.findall(r"(--[a-z0-9-]+)\s*:", CSS))
    problems = []
    classes = {c for m in re.findall(r'class="([^"]*)"', src) for c in m.replace("{uid}", "").split()}
    names = set(re.findall(r'ink\(\s*"([a-z0-9-]+)"\s*\)', src)) | (set(re.findall(r'"((?:sgd|mnd|avl)-[a-z0-9-]+)"', src)) - classes)
    for name in names:
        if "--" + name not in declared:
            problems.append(f"yurt_portal_art.py draws in --{name}, which love.css does not declare.")
    if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", src):
        problems.append("yurt_portal_art.py writes a colour out. Each drawing uses its own room's declared inks, by name.")
    if "<text" in src or "<image" in src:
        problems.append("yurt_portal_art.py writes a word or brings in a picture.")
    return problems


def main():
    verify = "--verify" in sys.argv
    yurt_src = YURT.read_text()
    yurt_out = yurt_src
    failed, ok = False, True
    art_problems = check_art()
    for r in ROOMS:
        d = yurt_rooms.load(r["data"])
        d.update(r)
        room = yurt_rooms.Room(d["name"], d["key"] + "-", d)
        if verify:
            ok = room.verify() and ok
            continue
        for p in art_problems:
            room.refuse(p)
        pg = ROOT / d["page"]
        src = pg.read_text()
        out = swap(room, src, "portal", page(room, d), d["page"])
        yurt_out = swap(room, yurt_out, f"yurt-portal:{d['key']}", way(room, d), "faery-yurt.html")
        if f'href="#{d["yurt"]["id"]}"' not in yurt_out:
            room.refuse(f"the yurt's contents list has no line for {d['name']}.")
        if f'<script src="{d["script"]}" defer></script>' not in out:
            room.refuse(f"{d['page']} does not load {d['script']}.")
        if 'data-start="max"' not in out:
            room.refuse(f"{d['page']} does not start at MAX GLITTER, Helen's standing call for her rooms.")
        if d["author"] not in d["credits"]:
            room.refuse(f"{d['name']}'s credits do not name {d['author']}.")
        # Each room says what it will not pretend, where a visitor reads it: the
        # garden is not a cure, the play's charm is used without consent, Avalon
        # is stories. The friendly edit is to cut the section to shorten the page.
        need = {"sgd": ("cure", "India"), "mnd": ("say-so",), "avl": ("stories", "heal")}[d["key"]]
        said = " ".join((d.get("notes") or {}).get("words", []))
        if not said or any(w not in said for w in need) or 'id="' + d["key"] + '-honest"' not in out:
            room.refuse(f"{d['name']}'s page has lost its notes on what the room will not pretend.")
        if d["key"] == "sgd":
            flat = " ".join(d["notes"]["words"])
            if "cure" not in flat or "India" not in flat:
                room.refuse("The Secret Garden's page no longer says that a garden is not a cure and how the book speaks of India.")
            for key, q in d["quotes"].items():
                if re.search(r"making me (strong|well)|get well|I shall live", " ".join(q["lines"])):
                    room.refuse(f"The Secret Garden: quotation {key!r} has the garden making somebody well. The room does not say that, in its own words or the book's.")
        room.unused()
        check_section(room, d)
        room.check_script(ROOT / d["script"])
        if room.fail:
            failed = True
            print(f"REFUSING: {d['name']}.\n  " + "\n  ".join(room.fail))
        elif out != src:
            pg.write_text(out)
    if verify:
        sys.exit(0 if ok else 1)
    if failed:
        sys.exit(1)
    if yurt_out != yurt_src:
        YURT.write_text(yurt_out)
    print("The Secret Garden, A Midsummer Night's Dream and Avalon: written, with their ways through on the yurt's page; every picture credited and every quotation sourced.")


if __name__ == "__main__":
    main()
