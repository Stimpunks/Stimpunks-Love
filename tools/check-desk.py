#!/usr/bin/env python3
"""Hold the moderators' desk (desk.html, desk.js, desk.css, /cb/desk) to its word.

Ryan's ask, 2026-12-31: the desk's tools left the Moderators' room for a page of
their own, with a menu, a dashboard and the CB's clothes. Refused here:

  · A SCRIPT THAT DOES MORE THAN ASK. It opens only for a base pass, reads
    love-cb and never writes it, keeps nothing in the browser, builds no markup
    from a string, and asks only the desk's own functions.
  · A USERNAME IN THE ADDRESS. The # says which part is open, out of the menu,
    and nothing else, because the address goes into the browser's history.
  · A DASHBOARD THAT SAYS TOO MUCH: deskSummary answering anybody but the base,
    writing anything, or carrying the words of a call or a report or who sent
    one; or a part that could not be read said as nothing waiting.
  · A TIMER asking for it, or the reports' words or the list of everybody
    fetched before their own button is pressed.
  · AN ADMINISTRATOR'S TOOL IN ANYBODY ELSE'S MENU.
  · A CHANNEL OF ITS OWN: its radio is the Moderators' room's.
  · A COLOUR OF ITS OWN, or anything that moves.
  · THE MODERATORS' ROOM WITH A TOOL BACK IN IT, or without its link here.
  · THE PRIVACY PAGE WITHOUT ITS SECTION.

The friendly edit is a list of what moderators did lately on the dashboard: a
record of moderation kept against people, which privacy.html says is not kept.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bad = []


def code(src):
    src = re.sub(r"/\*.*?\*/", " ", src, flags=re.S)
    return re.sub(r"(?m)^\s*//.*$", "", src)


def need(ok, why):
    if not ok:
        bad.append(why)


js = code((ROOT / "desk.js").read_text())
page = (ROOT / "desk.html").read_text()
css = re.sub(r"/\*.*?\*/", " ", (ROOT / "desk.css").read_text(), flags=re.S)
lib = (ROOT / "netlify/cb/lib.mjs").read_text()
fn = code((ROOT / "netlify/functions/cb-desk.mjs").read_text())
room = (ROOT / "town-hall-moderators.html").read_text()
priv = (ROOT / "privacy.html").read_text()

# The script.
need("!/^cb2\\.base\\./.test(me.pass)" in js, "desk.js: it no longer opens only for a base pass.")
m = re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|DOMParser|createContextualFragment", js)
need(not m, f"desk.js: {m and m.group(0)}. What somebody typed is never markup here.")
m = re.search(r"\.setItem\(|\.removeItem\(|sessionStorage|indexedDB|document\.cookie|localStorage\[", js)
need(not m, f"desk.js: {m and m.group(0)}. It reads love-cb and keeps nothing.")
need(re.findall(r"getItem\(([^)]*)\)", js) == ["'love-cb'"], "desk.js: it reads something other than love-cb from the browser.")
m = re.search(r"setInterval|setTimeout|requestAnimationFrame", js)
need(not m, f"desk.js: {m and m.group(0)}. The dashboard is asked for on a press, never on a timer.")
ASKS = {"/cb/desk", "/cb/account/admin", "/cb/invites", "/cb/notice", "/cb/mod-calls", "/cb/dm/reports", "/cb/roles",
        "/cb/channel-rules", "/cb/forum-rules", "/cb/rooms", "/cb-rooms.json"}
got = set(re.findall(r"fetch\('([^']+)'", js))
need(got == ASKS and js.count("fetch(") == len(re.findall(r"fetch\('", js)), f"desk.js: it asks for {sorted(got ^ ASKS) or 'an address it works out'}.")

# The address.
need(re.findall(r"location\.hash = ([^;]+);", js) == ["'#/' + key"], "desk.js: the address is set to something other than a part of the desk.")
need("hasOwnProperty.call(VIEWS, key)" in js, "desk.js: an address that is no part of the desk is not turned away.")
m = re.search(r"history\.(push|replace)State|location\.(search|assign|replace|href\s*=)", js)
need(not m, f"desk.js: {m and m.group(0)}. The address says which part is open, by its #.")

# Opening a part shows it, but for the reports and everybody.
menu = re.search(r"var MENU = \[(.*?)\n  \];", js, re.S)
need(menu, "desk.js: no MENU.")
if menu:
    loads = dict(re.findall(r"\['(\w+)', '[^']*', '\w+'(?:, '([\w-]+)')?\]", menu.group(1)))
    need(set(loads) == {"dashboard", "calls", "reports", "people", "invites", "notice", "roles", "channels", "forums"},
         f"desk.js: the menu is {sorted(loads)}. Every tool is on it, once.")
    need(not loads.get("reports") and not loads.get("people"),
         "desk.js: opening Reported messages or People fetches somebody's words or everybody's name before a button is pressed.")
    parts = set(re.findall(r'data-part="(\w+)"', page)) | {"dashboard"}
    named = {x for x in re.findall(r"\['\w+', '[^']*', '(\w+)'", menu.group(1))}
    need(parts == named, f"desk.html's parts and the menu disagree: {sorted(parts ^ named)}.")
    last = menu.group(1)[menu.group(1).find("['Administrators'"):]
    for k in ("roles", "channels", "forums"):
        need(f"['{k}'" in last, f"desk.js: {k} is out of the administrators' group.")
need("if (g[0] === 'Administrators' && !admin) return;" in js, "desk.js: the administrators' tools are in everybody's menu.")
need("LOST" in js and "if (!d) c.appendChild(el('p', LOST));" in js, "desk.js: a part that could not be read is not said to be.")

# The summary.
m = re.search(r"export async function deskSummary\(.*?\n\}\n", lib, re.S)
need(m, "lib.mjs: no deskSummary.")
if m:
    b = code(m.group(0))
    need("if (!who || who.role !== 'base') return null;" in b, "lib.mjs: deskSummary answers somebody who is not a moderator.")
    x = re.search(r"\.set(JSON)?\(|update\w*\(|\.delete\(", b)
    need(not x, f"lib.mjs: deskSummary writes ({x and x.group(0)}). It is worked out and kept nowhere.")
    need("({ count: list.length, oldest: list.length ? Math.min(...list.map((x) => x.t)) : null })" in b.replace("(list ? {", "(list ? ({").replace(": null } : null)", ": null }) : null)"),
         "lib.mjs: deskSummary says more about the calls and reports than how many and since when.")
need("who.role !== 'base'" in fn and "method: 'POST'" in fn and "body(" not in fn, "cb-desk.mjs: it is not the base's alone, or it takes something from the page.")

# The page.
body = re.search(r"<body[^>]*>", page).group(0)
for a in ('data-cb="mods"', 'data-cb-role="moderator"', 'data-cb-channel="town-hall-moderators"'):
    need(a in body, f"desk.html: <body> has lost {a}.")
need("'desk': ['moderator']," in lib, "lib.mjs: MOD_ROOMS no longer locks #desk, so anybody could make a channel under its name.")
order = [page.find(f'<script src="{s}" defer></script>') for s in ("call.js", "markdown.js", "notice.js", "desk.js", "love.js")]
need(min(order) >= 0 and order == sorted(order), "desk.html: it must load call.js, markdown.js, notice.js, desk.js and then love.js.")
need('<template id="desk-parts">' in page and page.find('<template id="desk-parts">') > page.find("</main>"), "desk.html: the tools are not in their template, after <main>.")

# The clothes.
m = re.search(r"#[0-9a-fA-F]{3,8}\b(?![^{]*\{)|\brgba?\(|\bhsla?\(", css)
need(not m, f"desk.css: a literal colour ({m and m.group(0)}). The desk wears the CB's seven.")
need(set(re.findall(r"var\((--[\w-]+)", css)) <= {"--cb-case", "--cb-bar", "--cb-steel", "--cb-steel-2", "--cb-lcd", "--cb-amber", "--cb-amber-2",
     "--ease-text", "--cb-display", "--cb-display-scale", "--cb-display-track", "--cb-display-case"}, "desk.css: a colour that is not one of the CB's seven.")
m = re.search(r"animation|transition|transform(?!:?\s*var\(--cb-display|-)|@keyframes", re.sub(r"text-transform", "", css))
need(not m, f"desk.css: {m and m.group(0)}. Nothing on the desk moves.")

# The bars that link here (Ryan's ask, 2026-12-31). The forums are everybody's, so theirs waits for the server.
for f in ("forum.js", "tasks.js", "office.js"):
    need("navDesk.href = '/desk.html#/dashboard'" in code((ROOT / f).read_text()), f"{f}: its bar no longer links the desk.")
fj = code((ROOT / "forum.js").read_text())
need("navDesk.hidden = true;" in fj and "navDesk.hidden = !(me && me.mod);" in fj, "forum.js: the desk is offered to somebody the server has not said is a moderator.")
need("mod: who.role === 'base'" in (ROOT / "netlify/functions/cb-forum.mjs").read_text(), "cb-forum.mjs: me.mod is not the base's alone.")

# The room it came from, and the privacy page.
need("desk.js" not in room and 'href="desk.html"' in room, "town-hall-moderators.html: a tool is back in the room, or it does not link the desk.")
need('<h2 id="desk"' in priv, "privacy.html: no section on the desk.")

if bad:
    print("REFUSING:")
    for b in bad:
        print("  ·", b)
    sys.exit(1)
print("check-desk.py: the desk asks and keeps nothing, says what waits and never its words, and is the moderators' alone.")
