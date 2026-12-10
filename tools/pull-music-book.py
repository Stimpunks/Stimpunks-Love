#!/usr/bin/env python3
"""Refresh Helen Edgar's Music Book from her YouTube channel (her pick, 2026-11-24).

Run it when she has added songs or playlists on YouTube and says "refresh my music
book". It needs the network, so tools/check-all.sh never runs it; make-music-book.py
needs nothing but the file. Do not merge them (pull-arrivals.py's rule).

    python3 tools/pull-music-book.py        says what would change, writes nothing
    python3 tools/pull-music-book.py --go   writes data/music-book.json; then run
                                            tools/make-music-book.py and check-all

For every playlist in the book it reads the playlist's songs off YouTube, in order.
A song already in the book whose words match the song in its place keeps HER words;
a song she has added on YouTube comes in as YouTube's title, tidied to "Song — Artist"
where the title says which is which; a song she took off YouTube comes off the book,
and the report names it first. Every song's video goes into 'tracks', which is what
its play button needs. A playlist on her channel that is not in the book yet is added
under Since the Book with --go. A playlist YouTube will not show is left as it is,
never emptied, because a short list is not an error anywhere.

It reads her channel's public playlists only, and asks YouTube nothing else.
"""
import json
import re
import sys
import time
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "music-book.json"
H = {"User-Agent": "Mozilla/5.0", "Cookie": "CONSENT=YES+1; SOCS=CAI", "Accept-Language": "en"}
GO = "--go" in sys.argv[1:]
SKIP = {"the", "and", "official", "video", "audio", "music", "lyrics", "lyric", "feat",
        "with", "from", "version", "remastered", "live"}


def get(url, data=None):
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={**H, **({"Content-Type": "application/json"} if data else {})})
    return urllib.request.urlopen(req, timeout=30).read().decode()


def texts(o, acc):
    if isinstance(o, dict):
        if isinstance(o.get("content"), str):
            acc.append(o["content"])
        for v in o.values():
            texts(v, acc)
    elif isinstance(o, list):
        for v in o:
            texts(v, acc)


def walk(o, rows, kind):
    tok = None
    if isinstance(o, dict):
        if kind == "videos" and "playlistVideoRenderer" in o:
            v = o["playlistVideoRenderer"]
            rows.append({"id": v.get("videoId"),
                         "title": "".join(r["text"] for r in v.get("title", {}).get("runs", [])),
                         "channel": "".join(r["text"] for r in v.get("shortBylineText", {}).get("runs", []))})
        elif "lockupViewModel" in o:
            l = o["lockupViewModel"]
            ct = l.get("contentType", "")
            if (kind == "videos" and ct.endswith("VIDEO")) or (kind == "lists" and ct.endswith("PLAYLIST")):
                a = []
                texts(l.get("metadata"), a)
                rows.append({"id": l.get("contentId"), "title": a[0] if a else "", "channel": a[1] if len(a) > 1 else ""})
        cc = o.get("continuationCommand")
        if isinstance(cc, dict) and cc.get("token"):
            tok = cc["token"]
        for v in o.values():
            t = walk(v, rows, kind)
            tok = tok or t
    elif isinstance(o, list):
        for v in o:
            t = walk(v, rows, kind)
            tok = tok or t
    return tok


def read(url, kind, tries=2):
    """A page YouTube answered without its data (it happens now and then) is asked once more."""
    for n in range(tries):
        try:
            return read_once(url, kind)
        except AttributeError:
            if n == tries - 1:
                raise
            time.sleep(2)


def read_once(url, kind):
    h = get(url)
    d = json.loads(re.search(r"var ytInitialData = (\{.*?\});</script>", h).group(1))
    key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', h).group(1)
    ver = re.search(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"', h).group(1)
    rows, seen = [], set()
    tok = walk(d, rows, kind)
    while tok and tok not in seen:
        seen.add(tok)
        j = json.loads(get(f"https://www.youtube.com/youtubei/v1/browse?key={key}",
                           {"context": {"client": {"clientName": "WEB", "clientVersion": ver}}, "continuation": tok}))
        tok = walk(j, rows, kind)
    out, ids = [], set()
    for r in rows:
        if r["id"] and r["id"] not in ids:
            ids.add(r["id"])
            out.append(r)
    return out


def words(s):
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return {w for w in s.split() if len(w) > 2 and w not in SKIP}


def same(song, row):
    """Her song and YouTube's row are the same song: a word of her title in its title or channel,
    or one word the start of the other (Liebestraum, Liebesträume)."""
    a, b = words(song.split(" — ")[0]), words(row["title"] + " " + row["channel"])
    return bool(a & b) or any(len(x) >= 6 and len(y) >= 6 and (x.startswith(y) or y.startswith(x)) for x in a for y in b)


def tidy(row):
    """YouTube's title as "Song — Artist" where it says which is which, else as it is."""
    t = re.sub(r"\s*[\(\[][^)\]]*(official|video|audio|lyric|visuali[sz]er|remaster|hd|4k)[^)\]]*[\)\]]", "", row["title"], flags=re.I).strip()
    who = re.sub(r"\s*-\s*Topic$|VEVO$", "", row["channel"]).strip()
    m = re.match(r"^(.+?)\s+[-–|]\s+(.+)$", t)
    if m:
        a, b = m.group(1).strip(), m.group(2).strip()
        if words(b) & words(who) and not words(a) & words(who):
            return f"{a} — {b}"  # "Song - Artist"
        return f"{b} — {a}"  # "Artist - Song", the usual way round
    return f"{t} — {who}" if who else t


book = json.loads(DATA.read_text())
lists = [l for p in book["parts"] + [book["since"]] for l in p["lists"]]
changed = []
for l in lists:
    if not l.get("list"):
        continue
    try:
        rows = read("https://www.youtube.com/playlist?list=" + l["list"], "videos")
    except Exception as e:
        print(f"  {l['name']}: YouTube would not show it ({type(e).__name__}); left as it is.")
        continue
    if not rows:
        print(f"  {l['name']}: YouTube showed no songs; left as it is.")
        continue
    mine = list(l["songs"])
    used = [False] * len(mine)
    songs, tracks, added = [], [], []
    for i, r in enumerate(rows):
        hit = None
        # Her song in the same place first: it matches by its words, or it has none to match by (K.).
        if i < len(mine) and not used[i] and (same(mine[i], r) or not words(mine[i].split(" — ")[0])):
            hit = i
        else:
            for k in range(len(mine)):
                if not used[k] and same(mine[k], r):
                    hit = k
                    break
        if hit is not None:
            used[hit] = True
            songs.append(mine[hit])
        else:
            songs.append(tidy(r))
            added.append(songs[-1])
        tracks.append(r["id"])
    gone = [s for s, u in zip(mine, used) if not u]
    if songs != l["songs"] or tracks != l.get("tracks"):
        changed.append(l["name"])
        print(f"  {l['name']}:")
        for s in gone:
            print(f"      comes off the book (not on the playlist now): {s}")
        for s in added:
            print(f"      comes in from YouTube: {s}")
        if not gone and not added:
            print("      the same songs, in YouTube's order now")
        l["songs"], l["tracks"] = songs, tracks
    time.sleep(0.4)

try:
    on_channel = read(book["channel"].rstrip("/") + "/playlists", "lists")
except Exception as e:
    on_channel = []
    print(f"  Her channel's playlists could not be read ({type(e).__name__}); none added.")
have = {l.get("list") for l in lists} | {l.get("was") for l in lists}
for pl in on_channel:
    if pl["id"] in have:
        continue
    rows = read("https://www.youtube.com/playlist?list=" + pl["id"], "videos")
    print(f"  New on her channel, for Since the Book: {pl['title']} ({len(rows)} songs)")
    book["since"]["lists"].append({"name": pl["title"], "list": pl["id"],
                                   "songs": [tidy(r) for r in rows], "tracks": [r["id"] for r in rows]})
    changed.append(pl["title"])

if not changed:
    print("music book: every playlist matches YouTube; nothing to change.")
elif GO:
    book["tracks_read"] = time.strftime("%Y-%m-%d")
    book["since"]["read"] = time.strftime("%Y-%m-%d")
    DATA.write_text(json.dumps(book, indent=2, ensure_ascii=False) + "\n")
    print(f"music book: {len(changed)} playlist(s) brought up to date. Now run tools/make-music-book.py and tools/check-all.sh.")
else:
    print("music book: nothing written. Run with --go to write these changes.")
