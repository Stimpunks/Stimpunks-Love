"""Shared plumbing for the rooms and things Helen Edgar asked for on 2026-12-11
("make all magical and also use real images, art, quotes like the lord of the
rings and other pages"): the star window, the kaleidoscope, The Secret Garden,
A Midsummer Night's Dream and Avalon.

It holds NO colour, NO class of its own and NO drawing, tools/natures.py's
arrangement: every room passes its own prefix, so the markup wears that room's
classes and is dressed in that room's own section of love.css. What it holds
is the rules those rooms share, each a refusal:

  * A PICTURE IS A REAL ONE, FREE TO USE AND CREDITED WHERE IT HANGS: on disk,
    a JPEG with no camera data, under a licence this site can use (no NC, no
    ND), with its Commons page, who made it, what it shows in words and how it
    is known to be real, and an artwork its title and date. Never a picture
    made by AI. Nothing is drawn over one and none is filtered.
  * A QUOTATION NAMES ITS AUTHOR, WORK, YEAR AND THE TEXT IT WAS READ IN, a
    Project Gutenberg text of a work out of copyright everywhere, and
    verify() fetches that text and finds every line in it, word for word. That
    needs the network, so no tool calls verify() unless asked with --verify.
  * A FACT NAMES WHERE IT WAS READ.
  * A ROOM'S OWN WORDS NEVER SAY WHAT ANYTHING DOES FOR A BODY (no cure, no
    remedy), and never put a quotation inside themselves: a quotation goes in
    `quotes`, with its source.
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

FREE = {"Public domain", "CC0", "CC BY 2.0", "CC BY 2.5", "CC BY 3.0", "CC BY 4.0",
        "CC BY-SA 2.0", "CC BY-SA 2.5", "CC BY-SA 3.0", "CC BY-SA 4.0"}
CURE = re.compile(r"\b(heals?|healing|cures?|remed(y|ies)|good for (you|your)|boosts?|immune|medicin\w*|"
                  r"treats?|treatment|wellness|detox\w*|therap\w+)\b", re.I)
COUNT = re.compile(r"\b(\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozens? of|hundreds? of) "
                   r"(rooms|pictures|photographs|paintings|quotations|portals|doors)\b", re.I)


def esc(s):
    return html.escape(str(s), quote=True)


class Room:
    """One room's pictures, quotations and refusals. `prefix` is the room's own
    class prefix (with its hyphen), `name` is what a refusal calls the room."""

    def __init__(self, name, prefix, data):
        self.name, self.p, self.data, self.fail = name, prefix, data, []
        self.hung, self.spoken = set(), set()

    def refuse(self, msg):
        self.fail.append(msg)

    @staticmethod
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

    def credit(self, ph):
        """Who made a picture and under what licence, as markup."""
        lu = ph.get("licence_url") or ""
        lic = "public domain" if ph.get("licence") in ("Public domain", "CC0") else f'<a href="{esc(lu)}">{esc(ph.get("licence"))}</a>'
        when = f', {esc(ph["date"])}' if ph.get("date") else ""
        if ph.get("kind") == "painting":
            who = f'<cite>{esc(ph.get("title", ""))}</cite> by {esc(ph.get("by", ""))}{when}'
        else:
            who = f'Photograph by {esc(ph.get("by", ""))}{when}'
        return f'{who}, {lic}, <a href="{esc(ph.get("commons", ""))}">via Wikimedia Commons</a>; resized.'

    def check_picture(self, key):
        ph = self.data.get("pictures", {}).get(key)
        w = f"picture {key!r}"
        if not ph:
            self.refuse(f"{w}: something asks for it and the data has no such picture.")
            return None
        f = ROOT / ph.get("file", "")
        if not f.is_file():
            self.refuse(f"{w}: no file at {ph.get('file')}.")
            return None
        ex = self.jpeg_exif(f)
        if ex is None:
            self.refuse(f"{w}: {ph['file']} is not a JPEG.")
        elif ex:
            self.refuse(f"{w}: {ph['file']} still carries camera data. Save it again without.")
        if ph.get("licence") not in FREE:
            self.refuse(f"{w}: licence {ph.get('licence')!r} is not one this site can use (no NC, no ND).")
        if ph.get("licence") not in ("Public domain", "CC0") and not str(ph.get("licence_url", "")).startswith("https://creativecommons.org/"):
            self.refuse(f"{w}: no link to its licence, which crediting it needs.")
        if not str(ph.get("commons", "")).startswith("https://commons.wikimedia.org/wiki/File:"):
            self.refuse(f"{w}: no Commons file page, where its licence lives.")
        for k in ("by", "shows", "real"):
            if not ph.get(k):
                self.refuse(f"{w}: no {k}.")
        if re.search(r"\b(AI|generated|midjourney|dall-?e|stable diffusion)\b", str(ph.get("real", "")) + str(ph.get("by", "")), re.I):
            self.refuse(f"{w}: reads as a picture made by AI. Real ones only.")
        if ph.get("kind") not in ("photograph", "painting"):
            self.refuse(f"{w}: kind must be photograph or painting.")
        if ph.get("kind") == "painting" and not (ph.get("title") and ph.get("date")):
            self.refuse(f"{w}: an artwork needs its title and its date.")
        self.hung.add(key)
        return ph

    def picture(self, key, extra=""):
        ph = self.check_picture(key)
        if not ph:
            return ""
        p = self.p
        cls = f"{p}pic" + (f" {p}pic--big" if ph.get("big") else "") + (f" {p}pic--tall" if ph.get("tall") else "") + (f" {extra}" if extra else "")
        return (f'<figure class="{cls}"><img class="{p}img" src="{esc(ph["file"])}" {imgsize.attrs(ROOT / ph["file"])} '
                f'alt="{esc(ph.get("shows", ""))}" loading="lazy" decoding="async">'
                f'<figcaption class="{p}credit">{self.credit(ph)}</figcaption></figure>')

    def pictures(self, keys):
        got = [self.picture(k) for k in keys]
        return f'<div class="{self.p}pics">' + "".join(got) + "</div>" if got else ""

    def quote(self, key):
        q = self.data.get("quotes", {}).get(key)
        w = f"quotation {key!r}"
        if not q:
            self.refuse(f"{w}: something asks for it and the data has no such quotation.")
            return ""
        for k in ("lines", "by", "work", "year", "where", "source", "text", "source_name"):
            if not q.get(k):
                self.refuse(f"{w}: no {k}.")
        if not str(q.get("source", "")).startswith("https://www.gutenberg.org/"):
            self.refuse(f"{w}: its source is not a Project Gutenberg text, which is where these are read.")
        self.spoken.add(key)
        verses, cur = [], []
        for line in q.get("lines", []):
            if line == "":
                verses.append(cur)
                cur = []
            else:
                cur.append(esc(line))
        verses.append(cur)
        # Verse keeps its lines; prose is a paragraph to a line. Project
        # Gutenberg marks italics _so_, which the data keeps, so that verify()
        # finds the line as the text has it, and the page draws as emphasis.
        if q.get("prose"):
            body = "".join(f"<p>{line}</p>" for v in verses for line in v)
        else:
            body = "".join("<p>" + "<br>".join(v) + "</p>" for v in verses if v)
        body = re.sub(r"_([^_<>]+)_", r"<em>\1</em>", body)
        gloss = f' {esc(q["gloss"])}' if q.get("gloss") else ""
        return (f'<figure class="{self.p}quote"><blockquote>{body}</blockquote>'
                f'<figcaption>{esc(q.get("by", ""))}, <cite>{esc(q.get("work", ""))}</cite>, {esc(q.get("year", ""))}: '
                f'{esc(q.get("where", ""))}. Read in <a href="{esc(q.get("source", ""))}">{esc(q.get("source_name", ""))}</a>.{gloss}</figcaption></figure>')

    def words(self, where, texts):
        """Sweep the room's own sentences."""
        for s in texts:
            if not s:
                continue
            m = CURE.search(s)
            if m:
                self.refuse(f"{where}: {m.group(0)!r} in its words. Nothing in {self.name} says what a thing does for a body.")
            if "“" in s or '"' in s:
                self.refuse(f"{where}: a quotation inside its own words. A quotation goes in `quotes`, with its source.")
            m = COUNT.search(s)
            if m:
                self.refuse(f"{where}: {m.group(0)!r} counts things. Say what is true however many there are.")

    def fact(self, f):
        if not (f.get("says") and str(f.get("source", "")).startswith("https://")):
            self.refuse(f"a fact with no words or no source: {f.get('says', '')[:60]!r}.")
        self.words("a fact", [f.get("says", "")])
        name = f.get("source_name") or "Wikipedia"
        return f'<li>{esc(f.get("says", ""))} <a class="{self.p}src" href="{esc(f.get("source", ""))}">Read on {esc(name)}</a></li>'

    def unused(self):
        for k in self.data.get("pictures", {}):
            if k not in self.hung:
                self.refuse(f"picture {k!r} is in the data and nothing hangs it.")
        for k in self.data.get("quotes", {}):
            if k not in self.spoken:
                self.refuse(f"quotation {k!r} is in the data and nothing says it.")

    def check_css(self, css, moving=()):
        """No filter on a picture, and what may move moves only under the dial."""
        p = self.p
        for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            if f"{p}img" in sel and re.search(r"\bfilter\s*:|mix-blend-mode|opacity\s*:", body):
                self.refuse(f"love.css filters or fades one of {self.name}'s pictures ({sel.strip()!r}). Nothing is done to a picture but framing it.")
            if moving and re.search(r"\banimation(-name)?\s*:", body) and any(m in sel for m in moving):
                for one in sel.split(","):
                    if any(m in one for m in moving) and "data-intensity" not in one:
                        self.refuse(f"love.css animates {one.strip()!r} outside the dial. It moves only under html[data-intensity].")

    def check_script(self, path, allow=()):
        """A room's script keeps nothing, sends nothing and writes no markup
        from a string; `allow` names what this one may do (e.g. 'timer')."""
        if not path.is_file():
            self.refuse(f"{path.name} is missing.")
            return
        js = re.sub(r"/\*.*?\*/|(?<![:'\"])//[^\n]*", "", path.read_text(), flags=re.S)
        rules = (("store", r"localStorage|sessionStorage|indexedDB|document\.cookie", "keeps something"),
                 ("send", r"\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource", "sends or fetches something"),
                 ("timer", r"setInterval|setTimeout|requestAnimationFrame", "runs on a timer"),
                 ("markup", r"innerHTML|insertAdjacentHTML|document\.write", "writes markup from a string"),
                 ("where", r"geolocation", "asks the browser where the visitor is"))
        for key, rx, why in rules:
            if key not in allow and re.search(rx, js):
                self.refuse(f"{path.name} {why}.")

    def verify(self):
        ok, texts = True, {}
        for key, q in self.data.get("quotes", {}).items():
            if q["text"] not in texts:
                req = urllib.request.Request(q["text"], headers={"User-Agent": "stimpunks.world quotation check"})
                texts[q["text"]] = re.sub(r"\s+", " ", urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace"))
            for line in q["lines"]:
                if line and re.sub(r"\s+", " ", line) not in texts[q["text"]]:
                    ok = False
                    print(f"NOT FOUND in {q['text']}: {key}: {line}")
        print(f"{self.name}: every line of every quotation is in its Project Gutenberg text, word for word." if ok
              else f"REFUSING: {self.name}: a quotation is not in its source as written.")
        return ok

    def done(self, what):
        if self.fail:
            print(f"REFUSING: {self.name}.\n  " + "\n  ".join(self.fail))
            sys.exit(1)
        print(what)


def headset_board(title, lines, height_px=751):
    """The words for a board as a WebGL plaque in a headset (cel-street.js's
    kit.plaque), which shows no lifted page. The plaque stands where the
    page's own board stands, so on a screen the board covers it; it has to
    fit inside the board's height (height_px on the plaque's 1024-wide
    canvas), so the largest type that fits is chosen, and a line is left
    off rather than the plaque running past the board."""
    def rows(size, ls):
        per = max(1, int((1024 - 96) / (size * 0.52)))
        return sum(max(1, -(-len(s) // per)) for s in ls)
    def tall(size, ls):
        return 96 + int(size * 1.5) + 18 + int(rows(size, ls) * size * 1.3)
    ls = [s for s in lines if s]
    # the first line is the board's own opening; every line after it is a
    # point of its list, and gets the list's bullet so lines do not run on
    ls = ls[:1] + ["\u2022 " + s for s in ls[1:]]
    while ls:
        for size in (38, 34, 30, 27, 24, 22):
            if tall(size, ls) <= height_px:
                return {"title": title, "lines": ls, "size": size}
        ls = ls[:-1]
    return {"title": title, "lines": [], "size": 38}


def swap(room, src, name, body, where="the page", open_="<!-- ", close=" -->"):
    a, b = f"{open_}{name}:begin{close}", f"{open_}{name}:end{close}"
    if src.count(a) != 1 or src.count(b) != 1:
        room.refuse(f"{where} needs exactly one pair of {name} markers.")
        return src
    i, j = src.index(a) + len(a), src.index(b)
    return src[:i] + body + src[j:]


def load(name):
    return json.loads((ROOT / "data" / name).read_text())
