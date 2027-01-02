#!/usr/bin/env python3
"""check-apps.py -- the CB's apps share one switcher and have no page round them.

Ryan's ask, 2026-12-31: Tasks, the Office, the Desk and the forums lost the page
around them (the nav line, the heading, the sign-off), as the chat did on
2026-10-30, and all five have one way between them (apps.js). This holds what
that took away, so none of it goes missing by a tidy edit:

  · THE BODYMIND BREAK AND THE DIAL ARE STILL THERE, in the bar, and the way
    back to the street beside them. The dial is the page's own box, which
    make-dials.py leaves on the page, never a second dial.
  · THE SWITCHER IS IN ONE FILE. No app keeps links of its own to the others.
  · IT OFFERS ONLY WHAT SOMEBODY CAN OPEN, by the roles TASK_SEE names in
    lib.mjs, or by what the forums' server says. The servers are the lock.
  · THE PAGE STILL SCROLLS on the four, unlike the chat, because steps.js puts
    a view back by how far down the page was.
  · What the page said about who can open it, and its links to what it keeps
    and how it works, are at the foot of the app, from one copy on the page.

  · HELP OPENS THE APP'S OWN SECTION of the CB guide (2027-01-02), on every bar,
    and under You in the chat where the bar has no room. It opens BESIDE the app
    (help.js), not in its place and not as a modal over it where both fit, and it
    reads the guide's own page, so there is one copy of the words.

The friendly edits are the page's heading and sign-off back "so it explains
itself", a sixth app that is a room (a room is a place, and the teleporter and
the Map are the ways to those), and the break or the dial dropped "since the
radio has them", which leaves somebody not signed on with neither.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
bad = []


def need(ok, why):
    if not ok:
        bad.append(why)


def code(src):
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"(?m)^\s*//.*$", "", src)


apps = code((ROOT / "apps.js").read_text())
css = re.sub(r"/\*.*?\*/", "", (ROOT / "apps.css").read_text(), flags=re.S)
lib = (ROOT / "netlify/cb/lib.mjs").read_text()

rows = re.findall(r"\['(\w+)', '[^']+', '/([\w-]+\.html)[^']*', '([\w-]+)'\]", apps)
listed = [(k, p) for k, p, _ in rows]
need({p for _, p in listed} == windows.APPS, f"apps.js lists {sorted(p for _, p in listed)} and tools/windows.py's APPS are {sorted(windows.APPS)}. They are one list.")
need(not re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|setItem|sessionStorage|innerHTML|setInterval|setTimeout|requestAnimationFrame", apps),
     "apps.js sends, stores, writes markup from a string or runs a timer. It only draws links.")
team = re.search(r"var TEAM = \[([^\]]*)\]", apps)
see = re.search(r"TASK_SEE\s*=\s*\[([^\]]*)\]", lib)
roles = lambda m: set(re.findall(r"['\"]([\w-]+)['\"]", m.group(1))) if m else None
need(team and see and roles(team) == roles(see) | {"administrator"}, "apps.js: TEAM is not who lib.mjs's TASK_SEE lets read tasks and the office, with administrators.")
for word, why in (("window.loveTakeBreak", "the bodymind break"), ("window.loveApps.dial", "the Glitter dial"), ("[street(), rest, dial", "the way back to the street")):
    need(word in apps, f"apps.js: the bar has lost {why}.")
need("window.loveApps.dial" in (ROOT / "love.js").read_text() and "inBar" in (ROOT / "love.js").read_text(), "love.js no longer opens the dial from the apps' bar.")
need("aria-current" in apps, "apps.js: nothing says which app you are in but its colour.")

# HELP opens each app's own section of the guide, the one its foot links too.
guide = (ROOT / "cb-guide.html").read_text()
for key, page, part in rows:
    need(f'id="{part}"' in guide, f"apps.js: {key}'s Help opens cb-guide.html#{part}, and the guide has no such section.")
    need(key == "chat" or f'href="cb-guide.html#{part}"' in (ROOT / page).read_text(), f"{page}: its foot and its Help open different parts of the guide.")
need("dial, help(here)]" in apps, "apps.js: the bar has lost Help.")
need(code((ROOT / "cb.js").read_text()).count("window.loveApps.help('chat')") == 2, "cb.js: the chat has lost Help from its bar or from You.")

# BESIDE THE APP: a press never leaves it, and the words are the guide's.
helps = code((ROOT / "help.js").read_text())
need("s.src = '/help.js'" in apps and "opens(a)" in apps and "e.metaKey" in apps, "apps.js: Help leaves the app, or a press with a key held no longer opens the guide as a link does.")
need("'/cb-guide.html'" in helps and helps.count("fetch(") == 1 and "fetch(GUIDE)" in helps, "help.js: it must read the guide's own page, and ask for nothing else.")
need("box.show()" in helps and "box.showModal()" in helps and "'Escape'" in helps and "from.focus(" in helps, "help.js: beside the app where there is room, over it where there is not, Escape closes it, and the keyboard goes back to Help.")
need(not re.search(r"innerHTML|outerHTML|insertAdjacent|localStorage|sessionStorage|setInterval|setTimeout|requestAnimationFrame|scrollIntoView", helps), "help.js: it writes markup from a string, keeps something, runs a timer, or can scroll the app behind it.")
for sheet in ("apps.css", "cb.css"):
    need("var(--cb-help-w, 0px)" in (ROOT / sheet).read_text(), f"{sheet}: the app no longer makes room for Help, which would cover it.")
need("window.loveHelp.room" in code((ROOT / "call.js").read_text()), "call.js: the radio and a call would stand over Help.")
look = re.sub(r"/\*.*?\*/", "", (ROOT / "help.css").read_text(), flags=re.S)
need(not re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(|transition|animation", look), "help.css: a colour that is not the CB's, or something that moves.")
main = guide[guide.index("<main"):guide.index("</main>")]
for key, page, part in rows:
    need(re.search(rf'\n  <h2 id="{part}"', main), f"cb-guide.html: #{part} is not a heading straight under <main>, which is where help.js looks for a section.")

# ← STREET IS ON THE CHAT'S BAR at every width: words on a wide window, a road on a narrow one.
chat_js, chat_css = code((ROOT / "cb.js").read_text()), re.sub(r"/\*.*?\*/", "", (ROOT / "cb.css").read_text(), flags=re.S)
need(chat_js.count("window.loveApps.street()") == 2 and "'Back to the street'" in chat_js, "cb.js: the chat's bar has lost ← Street, or its road has no name.")
need(re.search(r"min-width: 1000px\) \{\s*a\.cb-street-icon\b", chat_css) and re.search(r"max-width: 999\.98px\) \{\s*[^{}]*\.cb-street-words \{ display: none", chat_css),
     "cb.css: the chat must show ← Street in words or as a road, one of them at every width.")
need("'Show every column'" in chat_js and "b.setAttribute('aria-label', says)" in chat_js, "cb.js: Enlarge the chat is a picture, so it must say its name.")

for key, page in listed:
    html = (ROOT / page).read_text()
    order = [html.find(f'<script src="{s}" defer></script>') for s in ("apps.js", "love.js")]
    need(0 <= order[0] < order[1], f"{page}: it must load apps.js before love.js.")
    need('class="signoff"' not in html and 'class="navline"' not in html, f"{page}: the page is back round the app.")
    if key == "chat":
        continue
    js = code((ROOT / f"{key}.js").read_text())
    need(f"window.loveApps.bar('{key}')" in js, f"{key}.js: it has no bar from apps.js, so no way out, no break and no dial.")
    need("window.loveApps.about(box)" in js and html.count("data-app-about") == 1, f"{page}: what it keeps and who can open it is not at the foot of the app.")
    need(re.search(r'<p data-app-about>.*?href="privacy\.html#.*?href="cb-guide\.html#', html, re.S), f"{page}: its line at the foot must link what it keeps and how it works.")
    need('<div class="dial" id="dial" popover' in html, f"{page}: the dial's box is gone, so the bar's Glitter dial opens nothing.")
    need(re.search(r'<body class="[^"]*\bcb-apppage\b', html) and 'href="apps.css"' in html, f"{page}: it does not wear apps.css's cb-apppage.")
    for _, other in listed:
        for m in re.finditer(r"\bnav\w+\.href = '/" + re.escape(other), js):
            bad.append(f"{key}.js: a link of its own to {other} on its bar. The switcher is apps.js's, one list.")
need("window.loveApps.know(me);" in code((ROOT / "forum.js").read_text()), "forum.js: the switcher is not told what the server says this pass reaches.")
need(code((ROOT / "cb.js").read_text()).count("window.loveApps.nav('chat')") == 2, "cb.js: the chat has lost the switcher from its bar or from a phone's Channels tab.")
need("overflow: hidden" not in re.sub(r"\.cb-apppage__h \{[^}]*\}", "", css), "apps.css: the page no longer scrolls, and steps.js puts a view back by how far down the page was.")
need("scroll-padding-top" in css, "apps.css: what is brought into view would stop under the switcher.")
need(set(re.findall(r"var\((--[\w-]+)", css)) <= {"--cb-case", "--cb-steel", "--cb-amber", "--ease-text", "--cb-help-w"} and not re.search(r"#[0-9a-fA-F]{3,8}\b(?![^{]*\{)|rgba?\(", css), "apps.css: a colour that is not the CB's.")

if bad:
    print("REFUSING:")
    for b in bad:
        print("  ·", b)
    sys.exit(1)
print("check-apps.py: the CB's apps share one switcher, each with the way out, the bodymind break and the dial, and no page round any of them.")
