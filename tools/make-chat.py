#!/usr/bin/env python3
"""Write the chat page's channel groups, and hold the chat page to what it says.

Ryan's ask, 2026-10-22: "a /chat page with a Discord style interface for our
room chat channels", with the channels in groups:

  · INFORMATION, at the top (Ryan's ask, 2026-12-26): Events, which used to
    stand above the groups on its own, then the channels of the forums'
    Announcements, Introductions and Help desk (INFORMATION, below). cb.js puts
    Events there; it is a list and not a room. The three stay after The forums
    under its tags as well.
  · COMMUNITY: World, the Community Center, Community Care (the street's room
    for asking for mutual aid, peer support and other help, Ryan's, the same
    day), Coping (the eye of the storm, for talking about coping, Ryan's,
    2026-10-24), Pets (for talking about your animals, Ryan's, the same day),
    Show Your Work (where our community shows what it is making, Ryan's,
    2026-10-23), Volunteers (for volunteering with Stimpunks, Ryan's,
    2026-10-27), the channels of the forums' Props & Gratitude and Discourse
    (COMMUNITY_FORUMS, below; Ryan's ask, 2026-12-26, and they stay after The
    forums under its tags as well), and every room at Cavendish Coworking. Dead Tired
    Society was in Community from 2026-10-22 and came out of it on 2026-10-24,
    Ryan's call, so that it does not compete with Coping; it is still under its
    tags, Coping and Calm, like every other room.
  · RECENTLY ACTIVE, after Community (a request from our community, Ryan's
    call, 2026-12-26): up to ten channels, newest message first, for everybody.
    cb.js makes it from /cb/chat-order, taken when the page opens and on Look
    again, never as messages arrive. Most active stays an order somebody
    chooses: as a group it would be a ranking put in front of everybody.
  · INTERESTS, after that (Ryan's ask, 2026-12-26): every
    category the forums keep in their Interests group, in the forums' order,
    out of data/forum.json, so a category added there is in the chat at the
    next build. They stay after The forums under its tags as well.
  · STAFF: the Town Hall's private rooms, and Tasks and the Office (Ryan's
    ask, 2026-10-26), whose channels are their pages' readers'.
  · EVERY ROOM BUT STAFF'S AND WORLD, BY ITS TAGS (Ryan's ask, 2026-10-24,
    "Give rooms tags and use those tags to group them in /chat", replacing the
    one group called World that held everything else; and the same morning,
    "Tag Community's rooms as well", so Community's are in Community and under
    their tags too). data/room-tags.json gives every room on
    the street's list its tags, says what each tag means and the order the
    groups come in, and a room is under every tag it has, A to Z unless the reader
    chooses Recently active or Most active (cb.js, chatSorted, 2026-10-24). Ryan's
    come first, Music to Make/build; the rest were added so every room has one
    that is true of it. The forums' public categories follow The forums wherever it
    is, as everywhere on the radio.

chat.html is the radio on a page of its own (cb.js, inChat): docked into the
page at Full, with every room's channel down its left. This tool writes the
groups the page cannot work out for itself onto [data-cb-dock], between the
chat:dock markers, and cb.js reads them there: Community's rooms out of
data/coworking.json (the house and every door and suite in it), in the street's
walking order after World; Staff's out of MOD_ROOMS in netlify/cb/lib.mjs, with
the roles each takes and whether the administrator key opens it, as the Town
Hall pages carry them, so the page lists a room only for a pass that can go in.
The forums' locked categories join Staff on the page itself, because the server
names a category only to its readers (forumRooms, `locked`). Every other room
in cb-rooms.json is in the groups its tags name, out of data/room-tags.json.
Never hand-edit between the markers.

The channels under tags are A to Z, by activity (/cb/chat-order, two orders and
never a time or a count) or in a claimed username's own order (/cb/chat-arrange,
kept under the username with nothing about when, never a quiet room, deleted
with it); this tool refuses each of those promises broken, and arranging that
is dragging alone.

WHAT IT REFUSES, because a friendly edit could break each without a test
noticing:

  · A ROOM IN A GROUP THAT THE STREET'S LIST DOES NOT HAVE. A door or a suite
    at Cavendish, or a private Town Hall room, missing from cb-rooms.json would
    drop out of the chat without a word.
  · A ROOM THAT KEEPS TO ITSELF ON THE PAGE. QUIET_ROOMS can be locked too
    (the cabin), and this page is public: naming one here would list the
    address the room exists not to have. check-unlisted.py would refuse it as
    well; this refuses it before writing.
  · THE PAGE NOT SAYING IT IS THE CHAT: no data-cb-chat on its <body>, or no
    markers to write between.
  · cb.js FORGETTING WHAT IT PROMISES HERE: the page's own name as CHAT_PAGE,
    and CHAT_OWN keeping the other pages' radio as they left it (folded, size,
    where it sits, World or This room, popped out). The friendly edit is to let
    the chat page save the radio's size "so it opens the same next time", and
    that resizes the radio on every other page.
  · forumRooms NOT SAYING WHICH CATEGORIES ARE LOCKED, so a staff category
    would sit under World.
  · A ROOM WITH NO TAG, A TAG ON NO ROOM, OR A TAG THE LIST DOES NOT HAVE. A
    new room on the street's list with no entry in data/room-tags.json would
    sit in no group but the radio's fallback, so this stops until it has one.
    A Staff room is refused a tag, because a tag group is listed for anybody
    and the chat lists a Staff room only for a pass that can go in; so is
    World, which is the whole street's channel and first in Community, and the
    chat page itself. A page the street's list does not have is refused too.
  · MUSIC OR VIDEOS ON A ROOM WITH NOTHING TO PRESS AND PLAY, or a room on the
    Now Playing bill with neither. Those two tags are the only ones something
    else on the street can check, so they are checked against
    data/now-playing.json both ways: a tag is a claim about a room, and this
    one is a claim somebody pressing will test.
  · AN INFORMATION OR COMMUNITY CATEGORY THE FORUMS DO NOT HAVE, or one only some may read,
    or a subcategory, whose room is its top category's.
  · AN INTERESTS GROUP WITH NOTHING IN IT, OR WITH A STAFF CATEGORY. This page
    is public, and a category with roles is named only to its readers.
  · A ROOM CALLED events. The chat page's #events is its Events, the list of
    scheduled events under Information (cb.js, evFromHash; Ryan's
    ask, 2026-10-23), so a room with that tag would be a channel nobody could
    pick there. And cb.js must still read #events before it reads a channel.

What a channel says it is for, under its name, is the room's own words until a
moderator changes it there (Ryan's ask, 2026-12-26; setChannelAbout in lib.mjs,
/cb/channel-about). This tool refuses it keeping who or when, reaching anybody
who may not go into the room, or being written as markup.

Since 2026-10-30 the chat page is an app (cb.js, inApp; Ryan's ask, after
Discord's mobile app): no page round the radio, which fills the screen, one part
at a time on a phone, chosen from tabs along its foot. So its <body> must say
data-cb-app too, and it has no sign-off (tools/windows.py, APPS).

IF THIS REFUSES: fix the cause. Do not widen a list to make it quiet.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "chat.html"
ROOMS = ROOT / "cb-rooms.json"
COWORKING = ROOT / "data" / "coworking.json"
FORUM = ROOT / "data" / "forum.json"
TAGS = ROOT / "data" / "room-tags.json"
PLAYING = ROOT / "data" / "now-playing.json"
LIB = ROOT / "netlify" / "cb" / "lib.mjs"
CB = ROOT / "cb.js"
HOUSE = "cavendish-coworking.html"
# Community's rooms beside World and Cavendish's, in this order (Ryan, 2026-10-22;
# Coping in and Dead Tired Society out, 2026-10-24; Pets in, the same day;
# Volunteers in, 2026-10-27).
COMMUNITY = ["community-center.html", "community-care.html", "coping.html", "pets.html", "show-your-work.html",
             "volunteers.html"]
# Community's forum categories, after those rooms and before Cavendish's, in this order (Ryan, 2026-12-26).
COMMUNITY_FORUMS = ["props-and-gratitude", "discourse"]
# Information's forum categories, after Events, in this order (Ryan, 2026-12-26).
INFORMATION = ["announcements", "introductions", "help-desk"]

problems = []


def refuse(msg):
    problems.append(msg)


def lib_array(src, name):
    m = re.search(r"export const " + name + r" = \[(.*?)\];", src, re.S)
    if not m:
        refuse(f"{LIB.name} has no {name} array to read.")
        return []
    return re.findall(r"'([a-z0-9-]+)'", m.group(1))


def lib_rolemap(src, name):
    m = re.search(r"export const " + name + r" = \{(.*?)\};", src, re.S)
    if not m:
        refuse(f"{LIB.name} has no {name} map to read.")
        return {}
    return {tag: re.findall(r"'([a-z]+)'", roles)
            for tag, roles in re.findall(r"'([a-z0-9-]+)':\s*\[([^\]]*)\]", m.group(1))}


def tag_of(page):
    return re.sub(r"\.html$", "", page)


lib = LIB.read_text()
cb = CB.read_text()
rooms = json.loads(ROOMS.read_text())["rooms"]
order = {r["tag"]: i for i, r in enumerate(rooms)}

world = re.search(r"var WORLD_CALL = '([a-z0-9-]+)'", cb)
world = world.group(1) if world else None
if not world:
    refuse("cb.js has no WORLD_CALL, so this tool cannot tell which channel is World.")

# COMMUNITY: World, the rooms named above, then the house at Cavendish and every room in it.
# The house is make-coworking.py's page; its doors and suites are the data's.
cw = json.loads(COWORKING.read_text())
pages = [HOUSE] + [d.get("page") for d in cw.get("doors", [])] + [x.get("page") for x in cw.get("suites", [])]
cav = []
for p in pages:
    if not isinstance(p, str) or not p.endswith(".html"):
        refuse(f"{COWORKING.name}: every door and suite needs a page, and one has none.")
        continue
    t = tag_of(p)
    if t not in order:
        refuse(f"{COWORKING.name} names {p}, and cb-rooms.json has no such room, so the chat would drop it.")
        continue
    if t not in cav:
        cav.append(t)
named = []
for p in COMMUNITY:
    t = tag_of(p)
    if t not in order:
        refuse(f"Community names {p}, and cb-rooms.json has no such room, so the chat would drop it.")
    elif t not in named and t not in cav:
        named.append(t)

# THE FORUMS' CATEGORIES NAMED ABOVE, Community's and Information's, each public, because this page is.
forum_cats = {c["slug"]: c for c in json.loads(FORUM.read_text())["categories"]}


def forum_tags(group, slugs):
    out = []
    for slug in slugs:
        c = forum_cats.get(slug)
        if not c or c.get("parent"):
            refuse(f"{group} names the forums' {slug}, and {FORUM.name} has no top category of that name, so the chat would drop it.")
        elif c.get("see"):
            refuse(f"{FORUM.name}: only some may read {slug}, and this page is public: {group} cannot name it.")
        else:
            out.append("forum-" + slug)
    return out


community = [world] + named + forum_tags("Community", COMMUNITY_FORUMS) + sorted(cav, key=lambda t: order[t]) if world else []
if "if (FORUMTAG.test(t)) { forumsIn(community)(t); return; }" not in cb:
    refuse("cb.js no longer lists Community's forum categories by their own names.")
information = forum_tags("Information", INFORMATION)
if "key: 'information', name: 'Information'" not in cb or "ev: true, tag: 'events'" not in cb:
    refuse("cb.js no longer lists Information, with Events in it, at the top of the chat page's channels.")

# INTERESTS: the forums' own group of that name, its top categories in their order. The page is
# public, so a category only some may read is refused here rather than named.
interests = []
for c in json.loads(FORUM.read_text())["categories"]:
    if c.get("group") != "Interests" or c.get("parent"):
        continue
    if c.get("see"):
        refuse(f"{FORUM.name}: {c['slug']} is under Interests and only some may read it, and this page is public: it cannot be named here.")
        continue
    interests.append("forum-" + c["slug"])
if not interests:
    refuse(f"{FORUM.name} has no categories in a group called Interests, so the chat's Interests would be empty.")
if "key: 'interests', name: 'Interests'" not in cb:
    refuse("cb.js no longer lists Interests, the group this tool writes, on the chat page.")

# STAFF: MOD_ROOMS, the Town Hall's private rooms and Tasks' and the Office's, never one that keeps to itself.
mods = lib_rolemap(lib, "MOD_ROOMS")
strict = set(lib_array(lib, "STRICT_ROOMS"))
quiet = set(lib_array(lib, "QUIET_ROOMS"))
staff = []
# A page whose radio is another room's (`channel`, make-sitemap.py) has no channel to list.
borrowed = {r["tag"] for r in rooms if "channel" in r}
for t, roles in mods.items():
    if t in quiet or t in borrowed:
        continue
    if t not in order:
        refuse(f"MOD_ROOMS names {t}, and cb-rooms.json has no such room, so the chat would drop it.")
        continue
    if not roles:
        refuse(f"MOD_ROOMS gives {t} no roles.")
        continue
    staff.append({"tag": t, "roles": roles, "strict": t in strict})
staff.sort(key=lambda x: order[x["tag"]])
# THE TELEPORTER'S #CHANNELS read which rooms are staff's off cb-rooms.json, where
# make-sitemap.py writes it from each page's <body>, because off this page the
# radio has no other list (Ryan's ask, 2026-10-28). The two must be one list, or
# the teleporter offers a channel this page would not, or the other way round.
said = {r["tag"]: r["staff"] for r in rooms if "staff" in r and "channel" not in r}
held = {x["tag"]: {"roles": sorted(x["roles"]), "strict": x["strict"]} for x in staff}
for t in sorted(set(said) | set(held)):
    a = said.get(t)
    a = a and {"roles": sorted(a.get("roles", [])), "strict": a.get("strict") is True}
    if a != held.get(t):
        refuse(f"cb-rooms.json says #{t}'s channel is for {a or 'everybody'}, and MOD_ROOMS and STRICT_ROOMS "
               f"say {held.get(t) or 'everybody'}. Make the page's data-cb, data-cb-role and data-cb-strict "
               "agree with the server, then run tools/make-sitemap.py.")
for t in community + [x["tag"] for x in staff]:
    if t in quiet:
        refuse(f"{t} keeps to itself (QUIET_ROOMS), and this page is public: it cannot be listed here.")

stem = PAGE.stem

# EVERY OTHER ROOM, BY ITS TAGS. A room is a page on the street's list, named by
# its file (the street's own page is index.html, whose #tag is street).
def page_of(room):
    return "index.html" if room["path"] == "/" else room["path"].lstrip("/")


tagdoc = json.loads(TAGS.read_text())
by_page = {page_of(r): r["tag"] for r in rooms}
vocab, names = [], set()
for t in tagdoc.get("tags", []):
    k, n = t.get("key"), t.get("name")
    if not isinstance(k, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", k):
        refuse(f"{TAGS.name}: a tag's key must be lower case letters, digits and hyphens, and {k!r} is not.")
        continue
    if not isinstance(n, str) or not n.strip():
        refuse(f"{TAGS.name}: the tag {k} has no name to show on the chat.")
        continue
    if not isinstance(t.get("means"), str) or not t["means"].strip():
        refuse(f"{TAGS.name}: the tag {k} does not say what it means, so the next room cannot be tagged by it.")
    if k in [v["key"] for v in vocab] or n.casefold() in names:
        refuse(f"{TAGS.name}: the tag {k} ({n}) is listed twice.")
        continue
    names.add(n.casefold())
    vocab.append({"key": k, "name": n.strip()})
known = {v["key"] for v in vocab}
grouped = set(mods) | ({world} if world else set())
tagged = {v["key"]: [] for v in vocab}
given = tagdoc.get("rooms", {})
for p, ts in given.items():
    t = by_page.get(p)
    if t is None:
        refuse(f"{TAGS.name} tags {p}, and the street's list (cb-rooms.json) has no such room.")
        continue
    if t in grouped or t == stem:
        refuse(f"{TAGS.name} tags {p}, which is a Staff room, World or the chat itself, and those are never under a tag: take its tags off.")
        continue
    if not isinstance(ts, list) or not ts:
        refuse(f"{TAGS.name}: {p} has no tags.")
        continue
    if len(set(ts)) != len(ts):
        refuse(f"{TAGS.name}: {p} has a tag twice.")
    for k in ts:
        if k not in known:
            refuse(f"{TAGS.name}: {p} has the tag {k!r}, which its list of tags does not have.")
for r in rooms:
    p, t = page_of(r), r["tag"]
    if t in grouped or t == stem:
        continue
    if p not in given:
        refuse(f"{p} is on the street's list and has no tags in {TAGS.name}, so the chat has no group for it. Give it the tags that are true of it.")
for r in rooms:
    for k in given.get(page_of(r)) or []:
        if k in tagged and r["tag"] not in tagged[k]:
            tagged[k].append(r["tag"])
for v in vocab:
    if not tagged[v["key"]]:
        refuse(f"{TAGS.name}: no room has the tag {v['key']}, so the chat would show an empty group. Use it or take it off the list.")

# MUSIC AND VIDEOS ARE THINGS TO PRESS AND PLAY, AND NOW PLAYING KNOWS WHICH ROOMS HAVE THEM.
venues = {v.get("page") for v in json.loads(PLAYING.read_text()).get("venues", [])}
for p, ts in given.items():
    if not isinstance(ts, list) or p not in by_page:
        continue
    plays = [k for k in ("music", "videos") if k in ts]
    if plays and p not in venues:
        refuse(f"{TAGS.name}: {p} is tagged {' and '.join(plays)}, and Now Playing says it has nothing to press and play.")
for p in sorted(venues):
    t = by_page.get(p)
    if t is None or t in grouped:
        continue
    if not any(k in (given.get(p) or []) for k in ("music", "videos")):
        refuse(f"{TAGS.name}: {p} is on the Now Playing bill, so it has something to press and play, and it is tagged neither music nor videos.")

# cb.js keeps its promises about this page.
m = re.search(r"var CHAT_PAGE = '([a-z0-9-]+)'", cb)
if not m or m.group(1) != stem:
    refuse(f"cb.js must say CHAT_PAGE = '{stem}', the chat page's own name, so the page is never a channel on itself.")
own = re.search(r"var CHAT_OWN = \[(.*?)\];", cb, re.S)
kept = set(re.findall(r"'([a-z]+)'", own.group(1))) if own else set()
for k in ("folded", "size", "small", "popped", "band", "x", "y"):
    if k not in kept:
        refuse(f"cb.js: CHAT_OWN must keep '{k}' as the other pages left it; without it the chat page changes the radio everywhere.")
# Your page (2026-10-25) is docked the same way, so save() may ask docked(), which must take in the chat page.
if not (re.search(r"function save\(v\) \{[^}]*inChat\(\)", cb, re.S)
        or (re.search(r"function save\(v\) \{[^}]*docked\(\)", cb, re.S) and re.search(r"function docked\(\) \{ return inChat\(\) \|\|", cb))):
    refuse("cb.js: save() must write back CHAT_OWN's keys as they are stored when it is on the chat page.")
if "data-chat-groups" not in cb:
    refuse("cb.js must read the groups this tool writes, data-chat-groups.")
if "events" in order:
    refuse("cb-rooms.json has a room called events, and the chat page's #events is its list of events: rename the room.")
if "function evFromHash()" not in cb or "var evAt = evFromHash();" not in cb:
    refuse("cb.js must read #events as the chat page's Events (evFromHash in chatTake) before it reads a channel.")
fr = re.search(r"export function forumRooms\(.*?\n\}", lib, re.S)
if not fr or "locked: true" not in fr.group(0):
    refuse(f"{LIB.name}: forumRooms must say which categories are locked, so the chat lists them under Staff.")

begin, end = "<!-- chat:dock:begin -->", "<!-- chat:dock:end -->"
src = PAGE.read_text()
if not re.search(r"<body[^>]*\bdata-cb-chat\b", src):
    refuse(f"{PAGE.name}: its <body> must say data-cb-chat, or cb.js floats the radio over it like any page.")
if not re.search(r"<body[^>]*\bdata-cb-app\b", src):
    refuse(f"{PAGE.name}: its <body> must say data-cb-app, or the radio sits in a page that scrolls round it, "
           "which is the second scroll the app was made to end.")
if begin not in src or end not in src:
    refuse(f"{PAGE.name} has no chat:dock markers to write between.")
if "function inApp() { return inChat() &&" not in cb:
    refuse("cb.js: inApp() must be the chat page and more, so the app keeps every promise this tool holds the chat page to.")

# THE ORDERS (2026-10-24). By activity: two orders, never a time or a count.
# My own order: kept under the claimed username, groups and channels and
# nothing about when, never a room that keeps to itself, shown to nobody else,
# deleted with the username and by Forget me, and arranged with Move buttons
# and the keyboard as well as by dragging. privacy.html#chat-order says so.
lib_src = LIB.read_text()
def _code(t):
    return re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", t, flags=re.S))
act = re.search(r"export async function channelActivity\(.*?\n\}", lib_src, re.S)
if not act or "return { recent, active };" not in act.group(0):
    refuse("channelActivity in lib.mjs must answer two orders, { recent, active }, and nothing else: never a time or a count.")
# RECENTLY ACTIVE (2026-12-26): one group, from the newest-first order, and asked for only when the
# page opens and on a press.
rec = re.search(r"function chatRecent\(groups\) \{.*?\n  \}", cb, re.S)
if not rec or "o.recent" not in rec.group(0) or "o.active" in rec.group(0) or "there[t]" not in rec.group(0):
    refuse("cb.js: chatRecent must list the server's recent order, only channels another group already lists for this pass, and never Most active.")
if "key: 'recent', name: 'Recently active'" not in cb:
    refuse("cb.js no longer lists Recently active on the chat page.")
if "name: 'Most active'" in cb:
    refuse("cb.js lists Most active as a group: it is an order somebody chooses, never a ranking put in front of everybody (Ryan, 2026-12-26).")
asks = [re.findall(r"Radio\.prototype\.(\w+) = function", cb[:m.start()])[-1] for m in re.finditer(r"\.chatActAsk\(\)", cb)]
if sorted(set(asks)) != ["chatActTake", "chatSortAsk", "chatWait"]:
    refuse(f"cb.js asks for the order by activity from {', '.join(sorted(set(asks))) or 'nowhere'}: only when the page opens (chatWait) and on a press "
           "(chatActTake, chatSortAsk), or channels move out from under somebody's pointer.")
# THE TAGS START SHUT, UNDER A LINE (Ryan, 2026-12-30), and a shut one still says something is new.
shut = re.search(r"Radio\.prototype\.chatShut = .*?\n  \};", cb, re.S)
if not shut or "return key !== this.chatTuned.key && (this.state.chatTags || []).indexOf(key) < 0;" not in shut.group(0):
    refuse("cb.js: chatShut must keep a tag shut until somebody opens it or goes to a channel under it.")
if "me.chatRule = el('hr', 'cb-chan-rule')" not in cb:
    refuse("cb.js no longer draws the line before the tags on the chat page.")
if "markNew(g.button, shut && !!g.ul.querySelector('.cb-chan--new'));" not in cb:
    refuse("cb.js: a shut group on the chat page must have the dot while a channel in it has something new, or shutting it hides that.")
own = re.search(r"export const CHAT_ORDER_GROUPS.*?export async function forgetChatOrder\(.*?\n\}", lib_src, re.S)
if not own:
    refuse("lib.mjs has no part for My own order (CHAT_ORDER_GROUPS to forgetChatOrder) for this tool to hold.")
else:
    oc = _code(own.group(0))
    writes = re.findall(r"updateDoc\(chatOrderBlob\([^)]*\)\),\s*\(\)\s*=>\s*\(([^;]*)\),\s*s\)", oc)
    if writes != ["empty ? false : { groups: clean }"]:
        refuse(f"My own order is written as {writes}: it holds {{ groups }} and nothing else, so nothing about when is ever kept.")
    if re.search(r"\bnow\b|Date\.now", oc):
        refuse("My own order's code in lib.mjs reads the clock: it keeps nothing about when.")
    if "quietRoom(tag)" not in oc:
        refuse("cleanChatOrder in lib.mjs must leave out a room that keeps to itself, whose tag is its address.")
    if oc.count("if (!forumReader(who))") < 2:
        refuse("readChatOrder and keepChatOrder in lib.mjs must each refuse anything but a claimed username.")
da = re.search(r"export async function deleteAccount\(.*?\n\}", lib_src, re.S)
if not da or "await forgetChatOrder(petKey(handle), s);" not in da.group(0):
    refuse("deleting a username (deleteAccount in lib.mjs) no longer deletes its own order for the chat page.")
if "forgetChatOrder(pk)" not in (ROOT / "netlify/functions/cb-pets.mjs").read_text():
    refuse("Forget me (cb-pets.mjs) no longer deletes the own order for the chat page.")
if 'id="chat-order"' not in (ROOT / "privacy.html").read_text():
    refuse("privacy.html has no #chat-order saying what My own order keeps, which it must say before the order is kept.")
cb_code = _code(CB.read_text())
if "cb-chan-move" not in cb_code or "e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown')" not in cb_code:
    refuse("cb.js: arranging must keep Move up and Move down beside each channel, and Alt and an arrow on one, "
           "as well as dragging, which shuts out a keyboard, a screen reader and a phone.")

# STARRED (2026-12-31): one person's, sealed, naming nobody, and never outlasting a conversation.
sp = re.search(r"const STARS = 'stars/';.*?(?=\n/\* Forget me, and deleting the username: the bookmarks)", lib_src, re.S)
sc = re.search(r"var STAR_EVERY = .*?Radio\.prototype\.arrangeSaid = [^\n]*", _code(cb), re.S)
if not sp or not sc:
    refuse("Starred has no part in lib.mjs (STARS) or cb.js (STAR_EVERY to arrangeSaid) for this tool to hold.")
else:
    t, u = _code(sp.group(0)), sc.group(0)
    if "updateDm(STARS + me, starsDoc, change, s, true)" not in t or re.search(r"s\.set(?:JSON)?\(", t):
        refuse("Starred is written without sealing it: a starred conversation says who somebody talks to.")
    if "const star = ch && !quietRoom(ch) ? { ch } : id(x.group) ? { group: x.group } : id(x.dm) ? { dm: x.dm } : null;" not in t:
        refuse("a star is a room's tag, a group's id or the other person's dmKey, and nothing else: never a username, never when, never a room that keeps to itself.")
    if t.count("if (!forumReader(who)) return { error: 'claim' };") != 3 or t.count("if (!dmReady()) return { error: 'shut' };") != 3:
        refuse("every way to read or change Starred must ask for a claimed username and shut without the key.")
    if "roomAllows(who, x.ch)" not in t or "!roomAllows(who, ch)" not in t:
        refuse("Starred must leave out a room its person may not enter, when one is starred and when the list is read.")
    if "if (await sweepStars(s, now)) any = true;" not in _code(lib_src):
        refuse("the hourly sweep no longer takes out a star whose conversation has gone, and who talked to whom is not kept past the last message.")
    if not da or "await forgetStars(acct.handle, acct.since, s);" not in da.group(0) or "forgetStars(who.handle, who.since)" not in (ROOT / "netlify/functions/cb-pets.mjs").read_text():
        refuse("Forget me and deleting the username must both delete what somebody starred.")
    if re.search(r"localStorage|\bsave\(|setInterval|notify|\.latest|\.news\b", u):
        refuse("Starred in cb.js keeps, notifies or sorts by what is new: it is a list in the order its person put it, kept on the server alone.")
    if "item(this.isStarred(tag) ? 'Unstar' : 'Star'" not in _code(cb):
        refuse("cb.js: Star and Unstar must be in the menu beside every channel, conversation and group.")
if 'id="starred"' not in (ROOT / "privacy.html").read_text():
    refuse("privacy.html has no #starred saying what starring keeps.")

# WHAT A CHANNEL SAYS IT IS FOR, changed by a moderator (Ryan's ask, 2026-12-26).
ab = re.search(r"export const ABOUT_MAX = (\d+);.*?export async function setChannelAbout\(.*?\n\}", lib_src, re.S)
if not ab:
    refuse("lib.mjs has no part for what a channel says it is for (ABOUT_MAX to setChannelAbout) for this tool to hold.")
else:
    ac = _code(ab.group(0))
    if "return Object.keys(rooms).length ? { rooms } : false;" not in ac or re.search(r"\bhandle\b|Date\.now|\bnow\b", ac):
        refuse("a channel's description is kept as its words by room and nothing else: never who changed it, nor when.")
    if "who.role !== 'base'" not in ac or "quietRoom(tag) || !roomAllows(who, tag)" not in ac:
        refuse("setChannelAbout must refuse anybody but a moderator, a room that keeps to itself, and a room the moderator may not enter.")
    if "filter(([tag]) => roomAllows(who, tag))" not in ac:
        refuse("channelAbouts must send a channel's words only to somebody who may go into it.")
    if f"var ABOUT_MAX = {ab.group(1)};" not in cb_code:
        refuse("cb.js and lib.mjs disagree about ABOUT_MAX, how long a channel's description can be.")
if "/^channel-about$/" not in (re.search(r"const STAFF_SEALED = \[(.*?)\];\n", lib_src, re.S) or [None, ""])[1]:
    refuse("STAFF_SEALED no longer seals the channels' descriptions, and a staff room's are among them.")
if "this.chatAbout.textContent = aboutNow;" not in cb_code:
    refuse("cb.js must write a channel's description as text, never markup: somebody typed it.")
if 'id="channel-descriptions"' not in (ROOT / "privacy.html").read_text():
    refuse("privacy.html has no #channel-descriptions saying what changing one keeps.")

# You and your call, under the channels (Ryan, 2026-12-30): a shortcut that never says what it cannot know.
strip = re.search(r"Radio\.prototype\.meMake = .*?(?=\n  Radio\.prototype\.appTo = )", cb_code, re.S)
if not strip:
    refuse("cb.js has no strip for you and your call under the chat's channels (meMake to appTo) for this tool to hold.")
else:
    strip = strip.group(0)
    if re.search(r"\bOnline\b|setInterval|Date\.now|getUserMedia", strip):
        refuse("the strip under the chat's channels says something about being online or time, or asks for a microphone itself: Be seen "
               "here is room by room, nothing on it is timed, and the microphone is the call's.")
    # Mute (Ryan, 2026-12-30): only what the call itself says, and nothing while it has not said.
    if "typeof on === 'boolean'" not in strip or "b.hidden = !known" not in strip or "mic.hidden = true" not in strip:
        refuse("the strip's mute button must be hidden until the call has said whether you are muted: a wrong one is worse than none.")
    if "lc.setMic(want).then(function (on)" not in strip:
        refuse("the strip must say what the call answers after Mute or Unmute, never what was pressed.")
    call_js = (ROOT / "call.js").read_text()
    mic = re.search(r"var MIC_ID = .*?(?=/\* .. The call's own window)", call_js, re.S)
    if not mic:
        refuse("call.js has no part that asks the call whether you are muted (MIC_ID).")
    else:
        mic = mic.group(0)
        if "e.source !== current.frame.contentWindow || e.origin !== MIC_FROM" not in mic:
            refuse("call.js must hear about mute only from the call's own frame, at 8x8's own address.")
        if mic.count("'toggle-audio'") != 1 or not re.search(r"micLook\(\)\.then\(function \(now\) \{\s*if \(now === null \|\| now === on", mic):
            refuse("call.js must ask whether you are muted before it flips mute: the call can only flip it, and a flip on a guess opens a microphone.")
        if re.search(r"displayName|participant|getUserMedia|localStorage|fetch\(", mic):
            refuse("call.js must take only joining, leaving and your own mute from the call's frame, and keep and send none of it.")
    if set(re.findall(r"call\('([^']+)'", strip)) != {"/cb/avatars"}:
        refuse("the strip under the chat's channels must ask only for your avatars: a status is sent by setChatStatus and setAvailability.")
    if "typeof this.chatStatusMine === 'string'" not in strip or "this.availInputs && this.availMine" not in strip:
        refuse("the strip's menu must offer a status only once the street has said what you show now.")

# Drafts and the short list (Ryan, 2026-12-30): unsent words stay where they were written, in this page's
# memory and nowhere else, and never go with you into the next channel or conversation.
drafts = re.search(r"Radio\.prototype\.draftBox = .*?(?=\n  Radio\.prototype\.retune = )", cb_code, re.S)
tops = re.search(r"var TOP_SAYS = .*?(?=\n  var SEARCH_HAS = )", cb_code, re.S)
if not drafts or not tops:
    refuse("cb.js has no part for drafts (draftBox to retune) or for the short list (TOP_SAYS to SEARCH_HAS) for this tool to hold.")
else:
    # Unreads in full stands among the rows and does ask the server: held on its own, below.
    held = drafts.group(0) + re.sub(r"Radio\.prototype\.unreadAsk = .*?(?=Radio\.prototype\.topLeave = )", "", tops.group(0), flags=re.S)
    if re.search(r"localStorage|sessionStorage|indexedDB|\bsave\(|\bcall\(|\bfetch\(|history\.|location\.", held):
        refuse("a draft is kept in the page's memory and nowhere else: not in the browser, where it would be left on a shared computer, "
               "not in the address, and not on our server, which would be words nobody sent.")
    if re.search(r"length \+|\+ [\w.()]*\.length", held):
        refuse("the short list says there are drafts and never how many.")
    for name, asks in (("bandShown", "this.draftFor(false, 'c|'"), ("dmOpen", "this.draftFor(true, 'd|'"), ("dmShowInbox", "this.draftFor(true, null)")):
        fn = re.search(r"Radio\.prototype\." + name + r" = function.*?\n  \};", cb_code, re.S)
        if not fn or asks not in fn.group(0):
            refuse(f"cb.js: {name} must say whose the message box is now ({asks}…), or what is half-written follows you into the next one.")
    for name, asks in (("transmit", "me.draftGone(false, key)"), ("dmSend", "me.draftGone(true, key)"), ("pickPicture", "if (me.sayFor !== key) { me.draftLate(key,"),
                       ("dmPickPicture", "if (me.dmFor !== key) { me.draftLate(key,"), ("pickGif", "me.draftLate(key, 'gif'"), ("dmPickGif", "me.draftLate(key, 'gif'")):
        fn = re.search(r"Radio\.prototype\." + name + r" = function.*?\n  \};", cb_code, re.S)
        if not fn or asks not in fn.group(0):
            refuse(f"cb.js: {name} finishes after it began, so it must ask which box it was for ({asks}), or it lands in somebody else's.")
# THE RAIL (Ryan, 2026-12-30): Channels, DMs, Activity, Files and To-dos, in place of the bar's tray there.
if "ib.hidden = chat;" not in cb_code or "this.ibBtn.hidden = folded || inChat();" not in cb_code:
    refuse("cb.js shows the Inbox's tray on the chat page's bar, where Activity and To-dos are on the rail already: one place, not two.")
if "home.hidden" in cb_code or re.search(r"\['\w+', 'Home'", cb_code):
    refuse("cb.js: Home is the house on the bar, on the chat page as everywhere, and nothing else there is called Home.")
rail = re.search(r"var RAIL = (\[.*?\]);", cb_code)
lists = re.findall(r"\['(\w+)', '[^']+', '[^']+'\]", rail.group(1)) if rail else []
if lists != ["chans", "dms", "act", "files", "todo"]:
    refuse(f"cb.js: the rail is {lists or 'gone'}, and it is Channels, DMs, Activity, Files and To-dos, in that order.")
says = re.search(r"var TOP_SAYS = \{(.*?)\n  \};", cb_code, re.S)
to = re.search(r"var TOP_RAIL = \{(.*?)\};", cb_code, re.S)
rows = set(re.findall(r"^    (\w+): \[", says.group(1), re.M)) if says else set()
homes = dict(re.findall(r"(\w+): '(\w+)'", to.group(1))) if to else {}
if not rows or rows != set(homes) or not set(homes.values()) <= set(lists):
    refuse("cb.js: every row opened in the middle (TOP_SAYS) needs the one list of the rail it belongs to (TOP_RAIL), or Back leaves the rail on another.")
views = re.search(r"var CHAT_VIEWS = /\^\(([^)]*)\)\$/;", cb_code)
if not views or not rows <= set(views.group(1).split("|")):
    refuse("cb.js: a row of the rail is not one of CHAT_VIEWS, so Back and Forward cannot come back to it.")
railed = re.search(r"Radio\.prototype\.railMake = .*?(?=\n  function railIcon)", cb_code, re.S)
if not railed or re.search(r"\bsave\(|localStorage|\bcall\(|setInterval|\.length \+", railed.group(0)):
    refuse("the rail keeps nothing, asks nothing and counts nothing: a dot at most.")
# A THREAD (Ryan, 2027-01-02): the replies there already are, gathered. It asks nothing, keeps nothing, counts nothing,
# sends only an ordinary reply, and never leaves a message off the channel.
thread = re.search(r"Radio\.prototype\.threadMake = .*?(?=\n  Radio\.prototype\.reJump = )", cb_code, re.S)
if not thread or "this.threadMake()" not in cb_code or "this.threadShown(messages, mine);" not in cb_code:
    refuse("cb.js has lost the chat's thread view (threadMake to threadSend), or show() no longer keeps it in step.")
else:
    t = thread.group(0)
    if re.findall(r"\bcall\('([^']*)'", t) != ["/cb/transmit", "/cb/dm"] or re.search(r"\bsave\(|localStorage|setInterval|setTimeout|smooth|innerHTML", t):
        refuse("a thread must ask the server nothing, keep nothing and send only an ordinary reply, through /cb/transmit or, in a conversation, /cb/dm.")
    if "{ with: who, send: text, re: to.id }" not in t or "Goes in the conversation too." not in t or "!this.dmLive" not in t:
        refuse("a conversation's thread sends an ordinary reply there, says so, and takes none until the conversation is accepted.")
    if re.search(r"\+ [\w.()]*\.length|\.length \+", t):
        refuse("a thread must never say how many replies it has.")
    if "re: to.id" not in t or "Goes on the channel too." not in t:
        refuse("what is written in a thread is a reply on the channel, and its box must say so.")
    if cb_code.count("if (this.threadAlone()) return;") != 2:
        refuse("readTick and dmReadTick must mark nothing read while a thread stands where the channel or the conversation was.")
# NEW UNREADS, over the foot of the list (Ryan, 2027-01-02): it jumps to the next one and never counts, asks, keeps or glides.
below = re.search(r"Radio\.prototype\.belowMake = .*?(?=\n  // A to Z|\n  function chatNameKey)", cb_code, re.S)
if not below or "this.belowMake()" not in cb_code:
    refuse("cb.js has lost New unreads over the foot of the chat's list (belowMake, belowShown, belowGo).")
else:
    if re.search(r"\bsave\(|localStorage|\bcall\(|setInterval|setTimeout|smooth|\.length \+|\+ [\w.()]*\.length|readUpTo|markRead", below.group(0)):
        refuse("New unreads must only jump: no count, no glide, nothing asked or kept, and nothing marked as read.")
    if "to.focus({ preventScroll: true })" not in below.group(0) or "further down the list" not in below.group(0):
        refuse("New unreads must put the keyboard on what it brings into view, and say to a screen reader where that is.")
found = re.search(r"Radio\.prototype\.foundLoad = function.*?\n  \};", cb_code, re.S)
if not found or "call('/cb/search', { body: q }" not in found.group(0) or re.search(r"\btotal\b|localStorage|\bsave\(|setInterval", found.group(0)):
    refuse("Sent, Pictures and GIFs must be a search of the channels the reader can hear, asked when opened, and never kept nor counted.")
asked = [re.findall(r"Radio\.prototype\.(\w+) = function", cb_code[:m.start()])[-1] for m in re.finditer(r"\.(?:topAsk|foundLoad|filesLoad|activityLoad)\(", cb_code)]
if not set(asked) <= {"topMake", "topAsk", "chatViewTop"}:
    refuse(f"cb.js asks for one of the rail's rows from {', '.join(sorted(set(asked)))}: only when it is opened and on a press.")

# UNREADS IN FULL (Ryan, 2026-12-30): marked as read on a press and never by looking, never counted, never on a timer.
unread = re.search(r"Radio\.prototype\.unreadAsk = .*?(?=Radio\.prototype\.topLeave = )", cb_code, re.S)
serve = re.search(r"export async function unreadIn\(.*?\n\}", _code(lib_src), re.S)
if not unread or not serve:
    refuse("Unreads in full has no part in cb.js (unreadAsk to topLeave) or lib.mjs (unreadIn) for this tool to hold.")
else:
    u, v = unread.group(0), serve.group(0)
    marks = [m.start() for m in re.finditer(r"readUpTo\(", u)]
    if len(marks) != 1 or "read.addEventListener('click', function () {" not in u[max(0, marks[0] - 90):marks[0]] or re.search(r"IntersectionObserver|'scroll'|readTick", u):
        refuse("Unreads marks a channel as read only when Mark as read is pressed, never by scrolling past it or opening the list.")
    if re.search(r"setInterval|setTimeout|localStorage|\bsave\(|\.length\s*\+|\+\s*[\w.]+\.length|\btotal\b|\bcount\b", u):
        refuse("Unreads counts, keeps or refreshes itself: there is more or there is not, and nothing moves under somebody reading.")
    if re.search(r"\bdm\w*\(|/cb/dm", u) or "x.dm" in u:
        refuse("a conversation is a link under Unreads and its words never come up there by themselves.")
    if "if (!forumReader(who)) return null;" not in v or "!quietRoom(tag) && (tag === WORLD_CALL || roomAllows(who, tag)) && !staffShut(tag)" not in v:
        refuse("unreadIn must answer a claimed username, for the channels it may hear, and never a room that keeps to itself.")
    if re.search(r"\.set(?:JSON)?\(|update\w+\(|markRead|count|total|console", v) or "older: fresh.length > shown.length" not in v:
        refuse("unreadIn writes, marks or counts something: looking at Unreads keeps nothing, and says there is more but never how much.")
    # Mark everything as read (Ryan, 2026-12-30): a press, every channel on the list and never a conversation.
    every = re.search(r"Radio\.prototype\.unreadAll = .*?\n  \};", u, re.S)
    if (not every or "body: { all: upto }" not in every.group(0) or "upto[g.dataset.room] = me.unSeen[" not in every.group(0) or "upto[tag] = me.unAt[tag]" not in every.group(0)
            or len(re.findall(r"\.unreadAll\(", cb_code)) != 1 or "this.unAll.addEventListener('click', function () { me.unreadAll(); });" not in cb_code):
        refuse("Mark everything as read marks the channels on the list, up to what the list knew of, and only when it is pressed.")
    both = re.search(r"export async function markAllRead\(.*?\n\}", _code(lib_src), re.S)
    if (not both or "if (!forumReader(who)) return { error: 'claim' };" not in both.group(0) or re.search(r"\bdm:|was\.dm|console", both.group(0))
            or "if (!tag || quietRoom(tag) || (tag !== WORLD_CALL && !roomAllows(who, tag))) continue;" not in both.group(0)):
        refuse("markAllRead must hold markRead's rules for every channel, and never mark a conversation as read.")
    a, b = re.search(r"UNREAD_ROOMS = (\d+)", _code(lib_src)), re.search(r"UNREAD_ROOMS = (\d+)", cb_code)
    if not a or not b or a.group(1) != b.group(1):
        refuse("cb.js and lib.mjs disagree about UNREAD_ROOMS, so More channels would skip some.")

# TO-DOS (Ryan, 2026-12-30): one person's, sealed, and never a scoreboard.
todo = re.search(r"const TODOS = 'todos/';.*?(?=export async function inboxMentions)", _code(lib_src), re.S)
page = re.search(r"var TODO_MAX = .*?(?=\n  Radio\.prototype\.toTodos = )", cb_code, re.S)
if not todo or not page:
    refuse("the to-dos have no part in lib.mjs (TODOS) or cb.js (TODO_MAX to toTodos) for this tool to hold.")
else:
    t = todo.group(0)
    if "updateDm(todoBlob(who), todoDoc, change, s, true)" not in t or re.search(r"s\.set(?:JSON)?\(", t):
        refuse("a to-do is written without sealing it: the words are private ones, and privacy.html#todos says they are encrypted.")
    if "items.push({ id: x.id, text, ...(msg && room ? { room, msg } : {}), done: x.done === true });" not in t:
        refuse("a to-do keeps its words, the message it points at and whether it is ticked, and nothing else: never when.")
    if t.count("if (!forumReader(who)) return { error: 'claim' };") != 5 or t.count("if (!dmReady()) return { error: 'shut' };") != 5:
        refuse("every way to read or change a to-do must ask for a claimed username and shut without the key.")
    if "await s.delete(TODOS + me);" not in _code(lib_src):
        refuse("Forget me and deleting the username no longer delete somebody's to-dos.")
    if re.search(r"\b(?:streak|overdue|percent|progress)\b|length \+|\+ [\w.()]*\.length|localStorage|\bsave\(|setInterval", page.group(0)):
        refuse("To-dos in cb.js count, hurry or keep something: a list somebody asked for is not a scoreboard.")
    a, b = re.search(r"TODO_MAX = (\d+)", t), re.search(r"TODO_MAX = (\d+)", page.group(0))
    if not a or not b or a.group(1) != b.group(1):
        refuse("cb.js and lib.mjs disagree about TODO_MAX, how long a to-do can be.")
if 'id="todos"' not in (ROOT / "privacy.html").read_text():
    refuse("privacy.html has no #todos saying what a to-do keeps, which it must say before one is kept.")
if 'id="drafts"' not in (ROOT / "privacy.html").read_text():
    refuse("privacy.html has no #drafts saying where what you have not sent is kept.")

if problems:
    print("make-chat.py refused:")
    for p in problems:
        print("  · " + p)
    sys.exit(1)

groups = json.dumps({"information": information, "community": community, "interests": interests, "staff": staff,
                     "tagged": [dict(v, rooms=tagged[v["key"]]) for v in vocab]},
                    ensure_ascii=False, separators=(",", ":"))
block = (
    f'  <div data-cb-dock data-chat-groups="{html.escape(groups, quote=True)}">\n'
    '    <p>The chat opens here for anybody signed on to the CB in this browser. Not on the CB yet? It is by invite: '
    '<a href="community-center.html#getting-started">Getting started</a> says how to ask for one, and an invite&rsquo;s '
    'link brings you to <a href="join.html">Join the CB</a>, where you choose a username and a password of your own. '
    '<a href="cb-guide.html#chat">How the chat works</a> &middot; <a href="privacy.html#cb">What the CB keeps</a> &middot; '
    '<a href="index.html">The street</a>.</p>\n'
    '    <noscript><p>The chat is the CB&rsquo;s, and it needs JavaScript to be heard at all.</p></noscript>\n'
    '  </div>'
)
new = re.sub(re.escape(begin) + r".*?" + re.escape(end),
             lambda _: begin + "\n" + block + "\n  " + end, src, flags=re.S)
if new != src:
    PAGE.write_text(new)
    print(f"make-chat.py: wrote the channel groups into {PAGE.name}.")
print("make-chat.py: the chat's groups agree with the street's rooms, Cavendish Coworking's, the forums' Interests, MOD_ROOMS and every room's tags.")
