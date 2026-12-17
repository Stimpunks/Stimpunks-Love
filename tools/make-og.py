#!/usr/bin/env python3
"""Build the share card for every page, one visual world per room.

A link to this site gets unfurled into a card by whatever pasted it, and the
card is the only part of the street most people ever see. Left to a default,
that card is a grey rectangle with a favicon in it -- which for a site whose
entire argument is that the rooms refuse to share a look would be the blandest
possible misrepresentation of it.

SO THERE IS NO TEMPLATE. There is one per room, and they are allowed to
contradict each other exactly as love.css's room sections do. The street's card
collides six typefaces on purpose; the zine's is a photocopied ransom note; the
quantum room's is a mono face over interference fringes; the plain rooms get a
quiet one because their job is to hold a list. A card that looked like another
room's card would be the harmonising instinct arriving through the back door,
in the one asset nobody reviews because nobody sees it in the repo.

THE CARDS ARE RENDERED WITH THE SITE'S OWN STYLESHEET, not a copy of it. Each
card is a scrap of markup on `<body class="{the page's own body class}">` with
love.css attached, so a room's card cannot drift from the room: change the
Playhouse's h1 and its card changes with it. The only CSS here is the 1200x630
box itself, which belongs to the card rather than to any room.

WHAT IS LIFTED FROM THE PAGE rather than typed again: the h1's markup verbatim
(so the zine keeps its per-word ransom spans and the street keeps its two-part
wordmark), the og:description, and the canonical. A card cannot say something
the page does not.

IT REFUSES on a page whose body class it does not know. A new room needs a card
designed for it, and the failure mode of guessing -- quietly falling back to the
plain card -- would give the new room somebody else's face and nobody would
notice, because the card is not on the page. The Chappell is the proof: it is a
SUBROOM, the place where inheriting the parent's card would have looked most
reasonable, and it got its own. The Faery Yurt is the second proof: it is the
FIRST PITCH IN A NEW AREA, where "the area should have a look" would have been
the excuse, and the field it stands on is cold blue while it is candlelit brown.

IT ALSO REFUSES on a card whose content does not fit the box. Chrome reports the
layout back out of the same run that takes the screenshot, so "it fits" is
measured rather than eyeballed once and assumed forever. A longer title is
enough to push a word off the edge, and a clipped card looks like a bug in
somebody else's timeline rather than a bug here.

EVERY CARD GETS ALT TEXT, and the tool will not write an og:image without one.
Text baked into an image is text nobody can hear, on a site that exists to say
so. The alt describes the card and quotes the words drawn on it, because both
halves are what a sighted reader gets from the unfurl.
"""
import hashlib
import html
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "og"
# And a window (tools/windows.py) has no card either: nobody shares a call
# window, and a card for an empty one would unfurl a page that shows nothing.
from windows import WINDOWS
import render_cache  # noqa: E402  a card whose inputs are unchanged is not drawn again
NO_CARD = {"404.html"} | WINDOWS
W, H = 1200, 630
# How many cards Chrome draws at once: half the machine's cores, at most six. Each
# is a Chrome of its own, and more than that only queues them. See main().
RENDERERS = max(1, min(6, (os.cpu_count() or 2) // 2))

CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]


def find_browser():
    for c in [os.environ.get("MAKE_OG_BROWSER"), *CANDIDATES,
              shutil.which("google-chrome-stable"), shutil.which("chromium"),
              shutil.which("chrome")]:
        if c and Path(c).exists():
            return c
    raise SystemExit(
        "REFUSING: no Chrome or Chromium found, so the cards cannot be rendered.\n"
        "Point at one with MAKE_OG_BROWSER=/path/to/chrome, or install one.\n"
        "check-print.py needs the same binary."
    )


def card_clk(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE CABIN ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="clk-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="clk-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: clacks-tower.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # Cropped by the drawing's own viewBox to the shutter wall and the squares
    # of sun on the boards in front of it.
    cabin = p["clkcabin"].replace('viewBox="0 0 1200 560"', 'viewBox="222 0 756 550"', 1)
    if cabin == p["clkcabin"]:
        raise SystemExit(
            "REFUSING: clacks-tower.html's cabin is no longer 1200 by 560, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--clk" data-fit="card">'
        f'<div class="og-room">{cabin}</div>'
        f'<div class="og-words"><div class="og-sun"><p class="clk-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="clk-sub">{sub.group(1).strip()}</p></div></div>'
        f'</div>',
        f"A dark card. On the left, the inside of a timber cabin at the top of a tower: a wall with a grid of "
        f"shutters, some tarred shut and some turned edge-on so pale sky shows through, the next tower small on "
        f"a hill through the middle one, a bench of levers under them, and on the dark floorboards hard white "
        f"squares of sun in the same pattern. On the right, in one white square of sun, small grey capitals "
        f"reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large black stencilled letters, and "
        f"under it: {plain(sub.group(1))}",
    )


def card_ssd(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE YARD ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="ssd-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="ssd-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: sunshine-sanctuary.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the yard from the sun down to the sand, cropped by the
    # drawing's own viewBox rather than by a margin.
    yard = p["ssdyard"].replace('viewBox="0 0 1200 420"', 'viewBox="0 52 1200 368"', 1)
    if yard == p["ssdyard"]:
        raise SystemExit(
            "REFUSING: sunshine-sanctuary.html's yard is no longer 1200 by 420, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--ssd" data-fit="card">'
        f'<div class="og-room">{yard}</div>'
        f'<div class="og-words"><p class="ssd-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="ssd-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card the colour of a smoky sky. Across the top, a walled yard of sand under a pale disc of a sun you "
        f"could look straight at: brick pens with open doorways along the wall, buckets at every doorway, chimneys "
        f"over the wall breathing smoke, and small dark green dragons on the sand and on a roof, the ones awake "
        f"each breathing a little flame brighter than the sun, and some asleep. Below, small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large dark serif letters, and under it: "
        f"{plain(sub.group(1))}",
    )


# ── The box ──────────────────────────────────────────────────────────────────
# Everything a card needs that is NOT a room's business: the 1200x630 frame, the
# padding, and the footer. Every card but the street's signs itself -- the
# street's wordmark IS the signature -- and each one signs in its own room's
# hand, which is this site's whole argument compressed into one line of type.
CARD_CSS = f"""
html, body {{ width: {W}px; height: {H}px; margin: 0; padding: 0; overflow: hidden; }}
body {{ display: flex; flex-direction: column; min-height: 0; position: relative; }}
/* A CARD IS A STILL, AND IT MUST COME OUT THE SAME EVERY TIME. Cards are shot at
   Regular, where Swaying Sweetgrass's grass leans on a nine-second loop, so every
   run caught the blades somewhere else in the lean and rewrote that PNG with
   nothing changed -- a generated file that is never clean, which is noise in
   every diff and, with two people committing, a file they would trade back and
   forth forever. Found 2026-09-26 by running tools/check-all.sh on a clean tree.
   Animations are off in the picture; the room still moves on the page. */
*, *::before, *::after {{ animation: none !important; transition: none !important; }}
.og {{
  flex: 1 1 auto; min-height: 0; position: relative; z-index: 1;
  display: flex; flex-direction: column; justify-content: center;
  padding: 50px 60px; gap: 26px;
}}
.og > * {{ margin: 0 !important; }}
/* Nothing on a card shrinks. With the default flex-shrink, a lede two lines too
   long squeezed its own box instead of growing it, the box still measured 630
   tall, and the fit check below waved through a card whose last line had been
   sliced off. Overflow has to be allowed to happen before it can be measured. */
.og > *, .og-top, .og-bottom {{ flex: 0 0 auto; }}

/* A card is read at a third of this size in a timeline, so everything on it is
   set larger than the room sets it. That is not a different design; it is the
   same design at the distance it is actually looked at. */
.og-lede {{ font-size: 31px; line-height: 1.38; max-width: 860px; }}
.og-foot {{ font-size: 20px; letter-spacing: 1px; }}

/* street — six faces arguing, which IS the page */
.og--street {{ gap: 30px; }}
.og--street .wordmark {{ font-size: 116px; }}
.og--street .tagline {{ max-width: 1070px; gap: 10px 22px; }}
.og--street .tagline .t1, .og--street .tagline .t2 {{ font-size: 37px; }}
.og--street .tagline .t3 {{ font-size: 31px; }}
.og--street .tagline .t4 {{ font-size: 40px; }}
.og--street .tagline .t5 {{ font-size: 24px; }}
.og--street .tagline .t6 {{ font-size: 44px; }}
.og--street .og-foot {{ font-family: 'Bungee', sans-serif; color: #c8bfe0; font-size: 18px; }}

/* pony — mirrorball, cream on hot pink */
.og--pony {{ gap: 30px; }}
.og--pony .og-head {{ display: flex; align-items: center; gap: 30px; }}
.og--pony .mirrorball {{ width: 122px; height: 122px; }}
.og--pony h1 {{ font-size: 96px; margin: 0 !important; }}
.og--pony .og-lede {{ color: #2b0a1c; font-weight: 500; max-width: 830px; }}
.og--pony .og-foot {{ font-family: 'Shrikhand', sans-serif; color: #FFF3E6;
  text-shadow: 4px 4px 0 #2b0a1c; letter-spacing: 0; font-size: 28px; }}

/* zine — the ransom note, then typewriter */
.og--zine {{ gap: 32px; }}
.og--zine .ransom {{ max-width: 1080px; gap: 10px 14px; }}
.og--zine .ransom .r1 {{ font-size: 94px; }}
.og--zine .ransom .r2 {{ font-size: 82px; }}
.og--zine .ransom .r3 {{ font-size: 86px; }}
.og--zine .ransom .r4 {{ font-size: 76px; }}
.og--zine .ransom .r5 {{ font-size: 92px; }}
.og--zine .og-lede {{ font-family: 'Courier Prime', monospace; font-size: 28px; max-width: 900px; }}
.og--zine .og-foot {{ font-family: 'Special Elite', sans-serif; color: #2e2a22;
  letter-spacing: 0; font-size: 22px; }}

/* quantum — mono over interference, the fringe as the footer */
.og--quantum {{ gap: 26px; }}
.og--quantum h1 {{ font-size: 124px; margin: 0 !important; }}
.og--quantum .og-lede {{ font-family: 'Instrument Serif', serif; font-style: italic;
  font-size: 38px; line-height: 1.22; color: #d8d4ff; max-width: 900px; }}
.og--quantum .fringe {{ height: 92px; }}
.og--quantum .fringe span {{ bottom: 31px; font-size: 25px; letter-spacing: 2px; }}

/* enid — black walls, the sticker wall under the name */
.og--enid {{ gap: 26px; }}
.og--enid h1 {{ font-size: 92px; margin: 0 !important; }}
.og--enid .og-lede {{ color: #ece8f5; max-width: 880px; font-size: 29px; }}
.og--enid .stickers {{ margin: 0 !important; max-width: 1080px; gap: 14px; }}
.og--enid .stickers a {{ font-size: 21px; padding: 12px 20px; }}
.og--enid .stickers .s3, .og--enid .stickers .s7 {{ font-size: 24px; }}
.og--enid .stickers .s5 {{ font-size: 18px; }}
/* #b9b5c9, not the #7d7a8c the room uses for the same size of aside: that grey
   clears 4.5:1 on the flat black wall and only there. The card's footer sits in
   the bottom-left corner, which is where the green half of the glow peaks, and
   over it the grey falls to 3.22. The room already has this line in its
   top-right corner over the violet half, at 3.39. */
.og--enid .og-foot {{ font-family: 'Special Elite', sans-serif; color: #b9b5c9;
  letter-spacing: 0; font-size: 21px; }}

/* play — bunting above, checkerboard floor below, both lifted from the room */
.og--play {{ gap: 32px; }}
.og--play h1 {{ font-size: 106px; margin: 0 !important; }}
.og--play .og-lede {{ color: #fff; font-weight: 500; max-width: 1010px; font-size: 33px; }}

/* chappell — rhinestone Vatican: gold Monoton under the rose window, and the
   stained glass as the footer. THE ONLY CARD BESIDES THE PONY'S WHOSE ROOM HAS
   AN AMBIENT LAYER OVER ITS HEADLINE, and the one that gets to keep it: the
   pony's cream falls to 2.64 over its own glow, this room's gold measures 6.73
   over the brightest part of the rose window, and both numbers are in
   check-contrast.py. Margin is why the rays stay on, not taste. */
.og--chappell {{ gap: 24px; }}
/* align-self, because .og is a flex column and the plate would otherwise
   stretch the full 1080px into an altar frontal. It is a nameplate in the
   room, so it is a nameplate here. */
.og--chappell .nameplate {{ font-size: 21px; letter-spacing: 4px; padding: 9px 20px;
  align-self: flex-start; }}
.og--chappell h1 {{ font-size: 60px; line-height: 1.12; max-width: 1030px; margin: 0 !important; }}
.og--chappell .og-lede {{ font-family: 'Instrument Serif', serif; font-size: 34px;
  line-height: 1.3; color: #EFE4FF; max-width: 950px; }}
.og-glass {{
  position: relative; height: 96px;
  display: flex; align-items: center; justify-content: center;
}}
.og-glass .niche__glass {{
  position: absolute; inset: 0; height: 96px; margin: 0;
  border-bottom: 0; border-top: 4px solid var(--leaf);
}}
.og-glass span {{
  position: relative; background: var(--glass); border: 2px solid var(--leaf);
  border-radius: 30px; padding: 9px 24px;
  font-family: 'Bungee', sans-serif; font-size: 20px; color: var(--leaf); letter-spacing: 1px;
}}

/* campgrounds — a routed park sign at a gate, and the stream along the foot.
   The one card in the set with nothing glowing behind it, because the field has
   nothing glowing in it. */
/* THE PEBBLE BOARD. The card is the board seen from the pavement: the street's
   night all round the outside, the lamp above it, and Norah's cream paper
   inside the glass. The seam between the two palettes IS the object, so the
   card has to show both grounds rather than picking the prettier one -- the
   same reason The Latibulum's card is the only one made of two. Each edition
   gets its own card keyed to its own body class, because the paper changes
   whole and a shared design would be the shortcut nobody reviews. */
.board-2026-summer {{ background: #14120F; }}
.og--board {{ width: 100%; height: 100%; padding: 0; display: block; position: relative; }}
/* The lamp stays INSIDE the card. It hung 60px off the top edge first and
   make-og.py refused it, which is the tool doing exactly its job: the page can
   let a glow run past the viewport, a 1200x630 picture cannot. Anchored at the
   top edge, the pool reads the same. */
.og--board .og-lamp {{ position: absolute; left: 50%; top: 0; width: 700px; height: 190px;
  transform: translateX(-50%);
  background: radial-gradient(58% 100% at 50% 0, #F6E3B8, transparent 74%); opacity: .38; }}
.og--board .og-case {{ position: absolute; inset: 34px 44px; border-radius: 16px;
  background: linear-gradient(#486A61 0 6px, #2E4640 6px); padding: 20px;
  box-shadow: inset 0 -5px 0 rgba(0,0,0,.35); }}
.og--board .og-plate {{ position: absolute; left: 50%; top: 32px; transform: translateX(-50%);
  background: linear-gradient(#CDB06A, #B99B55); color: #1B1509; padding: 9px 26px;
  font-family: 'Josefin Sans', sans-serif; font-weight: 600; font-size: 22px;
  letter-spacing: 6px; text-transform: uppercase; z-index: 2; }}
.og--board .og-cork {{ position: absolute; inset: 20px; border-radius: 8px; padding: 58px 54px 0;
  background: radial-gradient(90% 60% at 50% 0, rgba(246,227,184,.16), transparent 70%),
    repeating-conic-gradient(rgba(0,0,0,.05) 0 25%, transparent 0 50%) 0 0 / 14px 14px, #6B4F35;
  box-shadow: inset 0 0 0 3px rgba(0,0,0,.3); }}
.og--board .og-sheet {{ background: #FBF8F1; border: 2px solid rgba(43,38,33,.16); padding: 34px 40px 30px;
  box-shadow: 0 20px 40px -20px rgba(0,0,0,.6); }}
.og--board .og-kicker {{ font-family: 'Josefin Sans', sans-serif; font-weight: 600; font-size: 21px;
  letter-spacing: 4px; text-transform: uppercase; color: #574F46; margin: 0 0 10px !important; }}
.og--board h1 {{ font-family: 'Gloria Hallelujah', cursive; font-size: 74px; line-height: 1.08;
  color: #2B2621; margin: 0 0 16px !important; }}
.og--board .og-slug {{ display: inline-block; font-family: 'Gloria Hallelujah', cursive;
  font-size: 27px; color: #8A6D2F; background: #FFF3D0; padding: 7px 18px; margin: 0 0 16px !important; }}
.og--board .og-lede {{ font-size: 25px; line-height: 1.45; color: #574F46; margin: 0 !important; }}
.og--board .og-tabs {{ display: flex; gap: 12px; margin-top: 22px; }}
.og--board .og-tabs span {{ height: 26px; flex: 1 1 0; border-radius: 2px; }}
.og--camp {{ gap: 22px; justify-content: space-between; padding: 52px 60px 0; }}
.og--camp .og-top {{ display: flex; flex-direction: column; gap: 20px; }}
.og--camp .trailmark {{ font-size: 21px; letter-spacing: 2px; }}
.og--camp h1 {{ font-size: 92px; margin: 0 !important; }}
.og--camp .og-lede {{ color: #C6D2C4; max-width: 980px; font-size: 30px; }}
.og--camp .og-foot {{ font-family: 'Alfa Slab One', serif; color: #8FAE88;
  letter-spacing: 1px; font-size: 21px; }}

/* swaying sweetgrass — YOU ARE STANDING IN THE MEADOW LOOKING AT THE CLEARING,
   which is the one view the room has that a card can hold. The clearing is
   LIFTED out of the page rather than redrawn here, the way the campground's
   stream and the yurt's crown and the hermitage's cabin are; it is cropped by
   the foot of the card on purpose, because a meadow does not stop at an edge.
   The light is behind the grass and low, so the glow sits at the top right and
   the ground stays dark — the same physics as the room, which is the whole
   reason this card is not another warm brown one. */
.og--swg {{ width: 100%; padding: 46px 62px 0; gap: 14px;
  justify-content: flex-start; position: relative; overflow: hidden; }}
.og--swg .og-top {{ display: flex; flex-direction: column; gap: 12px; position: relative; z-index: 2; }}
.og--swg .trailmark {{ font-family: 'Alegreya Sans', sans-serif; font-size: 20px;
  letter-spacing: 1px; color: var(--sedge); margin: 0; }}
.og--swg h1 {{ font-size: 92px; margin: 0 !important; }}
.og--swg .og-lede {{ font-family: 'Alegreya Sans', sans-serif; color: var(--straw);
  max-width: 930px; font-size: 26px; line-height: 1.42; }}
.og--swg .og-foot {{ font-family: 'Alegreya Sans', sans-serif; color: var(--sedge);
  letter-spacing: 1px; font-size: 20px; position: relative; z-index: 2; }}
/* Sat exactly ON the bottom edge rather than hanging off it. The first version
   let the clearing run 74px past the foot, which the page is allowed to do and
   a 1200x630 picture is not -- make-og refused it, which is the tool doing its
   job. The crop reads the same, because the bottom of that drawing is trodden
   ground with nothing in it. */
/* SIZED SO THE TYPE CLEARS THE GRASS, which took two goes. The first version
   let the clearing run 74px past the foot of the card -- make-og refused it,
   correctly: the page may bleed off a viewport, a 1200x630 picture may not.
   The second sat it on the bottom edge at full width and the footer line came
   out ON TOP OF A BENCH, unreadable, which nothing refuses because contrast
   against a drawing is not a pair this site can hold. At 780 the tallest grass
   round the clearing tops out below the last line of type. */
.og--swg .swg-pit {{ position: absolute; left: 50%; bottom: 0; width: 780px;
  transform: translateX(-50%); margin: 0; z-index: 1; }}
.og--swg .swg-pit svg {{ max-width: none; width: 100%; }}

/* hermitage — ONE OF THE THREE CARDS ON A LIGHT GROUND, and the only one
   showing a building in daylight. It was the only one when it was drawn; the
   guild's manila and the garden's green-white arrived after, which is what a
   claim about a whole set does when the set grows. Its own room is the first daylit world on
   this street, so a card obeying the set's habit of cream-on-dark would have
   been the card disagreeing with the page on the single thing that page is
   about. The cabin is lifted out of the room rather than redrawn here, the way
   the campground's stream and the yurt's crown are. */
.og--herm {{ width: 100%; padding: 30px 60px 0; gap: 12px; justify-content: space-between; }}
.og--herm .og-top {{ display: flex; flex-direction: column; gap: 10px; }}
.og--herm .trailmark {{ font-family: 'Sora', sans-serif; font-size: 17px; letter-spacing: 2px;
  text-transform: uppercase; color: #1D4D30; margin: 0; }}
.og--herm h1 {{ font-size: 62px; margin: 0 !important; color: #16291C; }}
.og--herm .og-lede {{ font-family: 'Sora', sans-serif; color: #34483A; max-width: 1020px; font-size: 23px; }}
.og--herm .cabin {{ margin: 0; }}
.og--herm .cabin svg {{ width: 860px; margin-inline: auto; }}

/* zibaldone — THE FOURTH PALE CARD, AND THE ONLY ONE THAT IS AN OBJECT LYING ON
   A SURFACE. The hermitage's is a wall with a low sun on it, the guild's is a
   document lit from nowhere, the garden's is ground under leaves; this is a
   BOUND BOOK ON A DESK, so the desk is the card's ground and the paper is a
   thing sitting on it, casting a shadow down and to the right because the lamp
   is on the left. The fold down the left edge is what makes it a book rather
   than a sheet, which is the whole of its separation from The Doomscroll --
   whose card is the same two colours the other way up.
   NO SVG IS COPIED IN HERE. The sheet, the fold and the gummed slips are the
   room's own classes doing their own job, because a second copy of a drawing is
   a drawing that goes stale in one of the two places. */
.og--zibaldone {{ width: 100%; padding: 46px 54px; gap: 0; justify-content: center; }}
.og--zibaldone .og-sheet {{
  flex: 1 1 auto; display: flex; flex-direction: column; justify-content: space-between;
  padding: 40px 46px 36px 60px; position: relative; border-radius: 3px 7px 7px 3px;
  background-color: var(--zb-laid);
  background-image:
    repeating-linear-gradient(90deg, rgba(120, 100, 66, .07) 0 1px, transparent 1px 27px),
    repeating-linear-gradient(0deg, rgba(120, 100, 66, .045) 0 1px, transparent 1px 4px),
    linear-gradient(100deg, rgba(255, 252, 244, .9) 0%, rgba(255, 252, 244, 0) 48%);
  box-shadow: 14px 16px 0 rgba(0, 0, 0, .3);
}}
.og--zibaldone .og-sheet::before {{
  content: ""; position: absolute; inset: 0 auto 0 0; width: 30px;
  background: linear-gradient(90deg, var(--zb-gutter) 0%, rgba(201, 182, 147, .45) 40%, transparent 100%);
  border-radius: 3px 0 0 3px;
}}
.og--zibaldone .trailmark {{ font-family: 'Kalam', cursive; font-size: 23px; color: var(--zb-pencil); }}
.og--zibaldone h1 {{ font-family: 'EB Garamond', Georgia, serif; font-weight: 600;
  font-size: 92px; line-height: 1; color: var(--zb-oak); margin: 14px 0 0 !important; }}
.og--zibaldone .og-lede {{ font-family: 'Lora', Georgia, serif; color: var(--zb-oak);
  max-width: 820px; font-size: 25px; line-height: 1.42; margin-top: 16px !important; }}
.og--zibaldone .og-slips {{ display: flex; flex-wrap: wrap; gap: 11px 12px; }}
.og--zibaldone .og-slips span {{ font-family: 'Kalam', cursive; font-weight: 700;
  font-size: 20px; color: var(--zb-oak); background: var(--zb-laid-2);
  border: 1px solid var(--zb-gutter); padding: 7px 15px;
  box-shadow: 4px 5px 0 rgba(58, 42, 24, .15); }}
.og--zibaldone .og-foot {{ font-family: 'Kalam', cursive; font-size: 20px;
  color: var(--zb-pencil); letter-spacing: 0; margin-top: 18px !important; }}

/* rabbit hole — THE ONLY CARD ON THIS STREET DRAWN AS A HOLE RATHER THAN AS A
   PLACE, and the only one whose ground darkens down the picture. Every other
   dark card is one flat night with things lit on it. The body supplies that
   gradient out of love.css, so the card cannot drift from the room.

   THE DRAWING IS THE ROOM'S OWN SHAFT AND IS NOT ONE OF ITS ENGRAVINGS. Six
   1865 wood engravings hang in that room and not one of them is on the card:
   they are somebody else's line, they are the thing you go down there to look
   at, and a card is this site speaking in its own voice about somebody else's
   work rather than serving it up. It is also the one drawing in that room that
   we made -- abstract, no figures in it -- so the card and the room agree about
   whose hand is whose.

   NO AMBIENT MARKUP. The room's .glow is a fixed radial layer keyed to the
   viewport, which means nothing at 1200x630 -- and the card's light already
   comes from the same place the room's does, because the gradient is the
   ground. It is left off, and the composite the contrast checker holds for this
   room is the panel rather than the wash. */
.og--hole {{ width: 100%; flex-direction: row; padding: 38px 52px; gap: 40px; align-items: center; }}
.og--hole .og-well {{ flex: 0 0 auto; width: 268px; }}
.og--hole .og-well svg {{ display: block; width: 100%; height: auto; }}
.og--hole .og-col {{ flex: 1 1 auto; min-width: 0; }}
.og--hole .rh-eyebrow {{ font-size: 17px; letter-spacing: 3.2px; margin: 0 0 10px !important; }}
.og--hole h1 {{ font-family: 'Playfair Display', Georgia, serif; font-weight: 700;
  font-size: 74px; line-height: 0.98; letter-spacing: -1.2px; color: #fff;
  margin: 0 !important; }}
.og--hole .og-tag {{ font-family: 'Playfair Display', Georgia, serif; font-weight: 700;
  font-size: 31px; line-height: 1.12; color: var(--rh-brass); margin: 11px 0 0 !important; }}
.og--hole .og-lede {{ font-family: 'Jost', sans-serif; color: var(--rh-chalk);
  max-width: 770px; font-size: 21px; line-height: 1.4; margin: 13px 0 0 !important; }}
.og--hole .og-foot {{ font-family: 'Jost', sans-serif; font-weight: 500; font-size: 17px;
  letter-spacing: 2px; color: var(--rh-dim); margin: 15px 0 0 !important; }}

/* checkpoint — THE ONE CARD ON THIS STREET LIT ALONG ITS BOTTOM EDGE. Every
   other card here is lit from above, from one side, from behind or from
   nowhere; room 429's light comes out of the floor, and a card that put it
   anywhere else would be a picture of a different room. So the gradient rises
   from the foot of the frame, the bed is LIFTED whole out of the page rather
   than redrawn here -- the shaft's rule and the burrow's, because a second copy
   of a drawing goes stale in one of the two places it lives -- and it stands IN
   that light rather than beside it.
   NO STEAM. The room's .glow is a fixed viewport layer and means nothing at
   1200x630; the light that matters is the ground, and the composite the
   contrast checker holds is the one the gradient's peak makes. */
.og--checkpoint {{ width: 100%; flex-direction: row; padding: 34px 52px 30px; gap: 38px;
  align-items: center;
  background-image: linear-gradient(to top, rgba(121, 220, 206, 0.16) 0%,
    rgba(121, 220, 206, 0.05) 30%, transparent 62%); }}
.og--checkpoint .og-bed {{ flex: 0 0 auto; width: 340px; }}
.og--checkpoint .og-bed svg {{ display: block; width: 100%; height: auto; }}
.og--checkpoint .og-col {{ flex: 1 1 auto; min-width: 0; }}
.og--checkpoint .og-plate {{ display: inline-block; font-family: 'Quicksand', sans-serif;
  font-weight: 700; font-size: 34px; line-height: 1; letter-spacing: 3.4px;
  color: var(--hc-clay); background: var(--hc-alcove); border-radius: 999px;
  padding: 12px 26px 14px; margin: 0 0 16px !important; }}
.og--checkpoint h1 {{ font-family: 'Quicksand', sans-serif; font-weight: 700;
  font-size: 66px; line-height: 1.0; letter-spacing: -0.8px; color: #fff;
  margin: 0 !important; }}
.og--checkpoint .og-tag {{ font-family: 'Quicksand', sans-serif; font-weight: 700;
  font-size: 29px; line-height: 1.12; color: var(--hc-clay); margin: 11px 0 0 !important; }}
.og--checkpoint .og-lede {{ font-family: 'Rubik', sans-serif; color: var(--hc-steam);
  max-width: 760px; font-size: 20px; line-height: 1.42; margin: 13px 0 0 !important; }}
.og--checkpoint .og-foot {{ font-family: 'Quicksand', sans-serif; font-weight: 700;
  font-size: 16px; letter-spacing: 2px; color: var(--hc-dim); margin: 15px 0 0 !important; }}

/* foundry — THE ONLY MID-GREY CARD, which is the whole reason it reads as its
   own room at thumbnail size. Every other card here is a night ground or a
   sheet of paper; this one is the colour of the metal, halfway between the two,
   and the single pale object on it is a proof lying on the bench. The light is
   flat and from overhead — a north light, which is what a workshop was built
   for — so nothing on the card has a lit face and nothing casts sideways.
   THE GALLEY IS LIFTED WHOLE OUT OF THE PAGE, the bed's rule and the shaft's.
   Its letters are mirrored in the drawing itself, because that is what a line
   standing in a galley looks like, and the alt text says so rather than leaving
   a reader to think the card has a typo in it. */
.og--foundry {{ width: 100%; flex-direction: row; padding: 36px 54px 32px; gap: 40px;
  align-items: center;
  background-image: linear-gradient(to bottom, rgba(110, 122, 128, 0.30) 0%,
    rgba(110, 122, 128, 0.08) 42%, transparent 74%); }}
.og--foundry .og-galley {{ flex: 0 0 auto; width: 300px; }}
.og--foundry .og-galley svg {{ display: block; width: 100%; height: auto; }}
.og--foundry .og-col {{ flex: 1 1 auto; min-width: 0; }}
.og--foundry .og-eyebrow {{ font-family: 'Work Sans', sans-serif; font-weight: 600;
  font-size: 17px; letter-spacing: 3.6px; text-transform: uppercase;
  color: var(--fo-brass); margin: 0 !important; }}
.og--foundry h1 {{ font-family: 'Stardos Stencil', sans-serif; font-weight: 700;
  font-size: 78px; line-height: 0.98; letter-spacing: 1px; color: var(--fo-bone);
  margin: 10px 0 0 !important; }}
.og--foundry .og-tag {{ font-family: 'Work Sans', sans-serif; font-weight: 600;
  font-size: 27px; line-height: 1.18; color: var(--fo-brass);
  margin: 12px 0 0 !important; }}
.og--foundry .og-lede {{ font-family: 'Work Sans', sans-serif; color: var(--fo-oil);
  max-width: 740px; font-size: 20px; line-height: 1.42; margin: 13px 0 0 !important; }}
.og--foundry .og-foot {{ font-family: 'Work Sans', sans-serif; font-weight: 600;
  font-size: 16px; letter-spacing: 2px; color: var(--fo-oil);
  margin: 16px 0 0 !important; }}

/* danny — THE ROAD ITSELF, SEEN FROM ABOVE, WITH THE STREET SIGN LYING ON IT.
   The one card here whose subject is a surface rather than an object standing
   on one, which is what keeps it off the street's own card: that one is a night
   sky of coloured sparks with a wordmark in six typefaces, seen from the
   pavement. This is tarmac under a single sodium lamp — one hue in the whole
   card, because low-pressure sodium has one wavelength in it and nothing under
   it has a colour of its own. The kerb and the broken centre line run off both
   edges, so the card is a piece of something longer rather than a composed
   rectangle, and the nameplate is the only made object on it. */
.og--danny {{ width: 100%; flex-direction: column; justify-content: center;
  align-items: flex-start; padding: 46px 62px 0; gap: 0;
  background-image: radial-gradient(64% 420px at 50% -30px,
    rgba(240, 167, 63, 0.10), rgba(240, 167, 63, 0.04) 58%, transparent); }}
.og--danny .og-eyebrow {{ font-family: 'Overpass', sans-serif; font-weight: 700;
  font-size: 17px; letter-spacing: 4.2px; text-transform: uppercase;
  color: var(--dn-chalk); margin: 0 !important; }}
.og--danny .og-plate {{ margin: 18px 0 0 !important; padding: 18px 30px 22px;
  border: 3px solid var(--dn-paint);
  box-shadow: 0 0 0 6px var(--dn-tar), 0 0 0 9px var(--dn-paint); }}
.og--danny h1 {{ font-family: 'Overpass', sans-serif; font-weight: 700;
  font-size: 76px; line-height: 1; letter-spacing: 3px; text-transform: uppercase;
  color: var(--dn-paint); margin: 0 !important; }}
.og--danny .og-tag {{ font-family: 'Overpass', sans-serif; font-weight: 700;
  font-size: 22px; line-height: 1.2; letter-spacing: 3px; text-transform: uppercase;
  color: var(--dn-sodium); margin: 26px 0 0 !important; }}
.og--danny .og-lede {{ color: var(--dn-chalk); max-width: 900px;
  font-size: 20px; line-height: 1.44; margin: 14px 0 0 !important; }}
.og--danny .og-foot {{ font-family: 'Overpass', sans-serif; font-weight: 700;
  font-size: 16px; letter-spacing: 2.6px; color: var(--dn-chalk);
  margin: 26px 0 0 !important; }}
/* The road running off both edges: kerbstones along the foot with the joints
   cut into them, and one broken centre line above. Ornament, measured in
   check-contrast.py, and it carries nothing. */
.og--danny .og-road {{ position: absolute; left: 0; right: 0; bottom: 0; height: 86px;
  background-image:
    repeating-linear-gradient(90deg, var(--dn-paint) 0 62px, transparent 62px 112px),
    repeating-linear-gradient(90deg, var(--dn-kerb) 0 86px, var(--dn-tar) 86px 90px);
  background-size: 100% 6px, 100% 13px;
  background-position: 0 30px, 0 66px;
  background-repeat: no-repeat; }}

/* garden — THE THIRD PALE CARD AND THE GREEN ONE. The hermitage's is warm lime
   plaster with a building on it and a low sun; the guild's is manila with rules
   on it and no light at all; this is sunlight that has come down through leaves,
   so the pale is green and nothing on it is ruled or built. A row of labels
   rather than a list, because that is what the room is, and the hedge is LIFTED
   out of the page the way the campground's stream and the hermitage's cabin are.
   The gate in the middle of it is the way back onto the street, and what shows
   through the gap is the street's own night. */
.og--garden {{ width: 100%; padding: 40px 60px 0; gap: 14px;
  justify-content: space-between; }}
.og--garden .og-top {{ display: flex; flex-direction: column; gap: 12px; }}
.og--garden .trailmark {{ font-size: 20px; letter-spacing: .04em; }}
.og--garden h1 {{ font-size: 74px; margin: 0 !important; }}
.og--garden .og-lede {{ font-family: 'Mulish', sans-serif; color: var(--gd-loam-2);
  max-width: 930px; font-size: 24px; line-height: 1.38; }}
.og--garden .og-labels {{ display: flex; flex-wrap: wrap; gap: 9px 10px; }}
.og--garden .og-labels span {{ font-family: 'Faustina', serif; font-weight: 600;
  font-size: 19px; color: var(--gd-loam); background: var(--gd-board);
  border: 1px solid var(--gd-edge); padding: 6px 13px;
  box-shadow: 0 4px 0 rgba(43, 32, 19, .14); }}
.og--garden .og-foot {{ font-family: 'Mulish', sans-serif; color: var(--gd-loam-2);
  font-size: 19px; letter-spacing: .02em; }}
/* Bleeds to the card's edges. `.og > *` pins every child to margin 0 with
   !important, so this has to out-specify it rather than out-shout it -- the
   campground's stream's note, one room along. */
.og--garden .gd-hedge {{ margin: 0 -60px !important; }}
.og--garden .gd-hedge svg {{ width: 100%; height: 132px; }}
/* THE LEAF SHADOW IS PINNED TO THE BOX HERE, and its drift stopped. On the page
   that layer hangs off the viewport on every side so the drift can never bring
   an edge into view, and it is fixed rather than absolute so the light stays put
   while the page scrolls. A card neither scrolls nor may bleed, and a translate
   mid-animation would carry it off the edge of a picture that gets measured, so
   the frame's own rules put it back inside the frame. */
.garden .gd-dapple {{ inset: 0; animation: none !important; }}

/* club — A BLACK AWNING AND A WALL OF PAPER, which is the only card in the set
   built out of two grounds stacked rather than one ground with things on it.
   The flyers along the foot are the paste-up, cropped by the card edge the way
   a wall is cropped by a doorway. */
.og--club {{ width: 100%; padding: 0; gap: 0; justify-content: flex-start; }}
.og--club .og-awning {{ background: #0B0A0B; border-bottom: 6px solid #E9E4D6;
  padding: 34px 60px 30px; }}
.og--club h1 {{ font-family: 'Anton', Impact, sans-serif; font-size: 118px; line-height: .9;
  text-transform: uppercase; color: #E9E4D6; margin: 0 !important; letter-spacing: -1px; }}
.og--club .og-sub {{ margin: 12px 0 0; font-family: 'Barlow', sans-serif; font-weight: 600;
  font-size: 21px; letter-spacing: 3px; text-transform: uppercase; color: #A8A296; }}
.og--club .og-body {{ flex: 1; padding: 26px 60px 0; display: flex; flex-direction: column; gap: 16px; }}
.og--club .og-shout {{ margin: 0; font-family: 'Permanent Marker', cursive; font-size: 46px;
  color: #FF5A5A; line-height: 1; }}
.og--club .og-lede {{ font-family: 'Barlow', sans-serif; color: #CFC8B6; max-width: 1020px;
  font-size: 26px; margin: 0 !important; }}
.og--club .og-strip {{ display: flex; gap: 10px; padding: 0 60px; }}
.og--club .og-strip span {{ flex: 1; height: 92px; background: #E9E4D6; }}
.og--club .og-strip span:nth-child(3n) {{ background: #CFC8B6; }}
/* The stream bleeds to the card's edges. `.og > *` pins every child to margin 0
   with !important, so this has to out-specify it rather than out-shout it. */
.og--camp .stream {{ margin: 0 -60px !important; }}
.og--camp .stream svg {{ height: 120px; }}

/* the outskirts — THE VERGE AT NIGHT, SEEN FROM THE ROAD. One bright edge down
   the left, which is the area's whole lighting model: a low, level beam from
   off the card, so the board has a lit face and no back. The turning numbers
   along the foot are READ OFF THE PAGE rather than typed here, the campground's
   rule — this road grows a turning whenever somebody takes one, and a card
   listing a turning that is not there is the one surface nobody would check. */
.og--outskirts {{ width: 100%; padding: 50px 60px 44px 54px; gap: 20px;
  justify-content: space-between; border-left: 14px solid #EDE7D6; }}
.og--outskirts .og-top {{ display: flex; flex-direction: column; gap: 18px; }}
.og--outskirts .trailmark {{ font-size: 20px; letter-spacing: 2px; color: #A9A491; }}
.og--outskirts h1 {{ font-size: 96px; margin: 0 !important; letter-spacing: 1px; }}
.og--outskirts .og-lede {{ color: #A9A491; max-width: 960px; font-size: 29px; }}
.og--outskirts .og-foot {{ font-family: 'Bowlby One SC', Impact, sans-serif;
  color: #D96A3C; letter-spacing: 1.6px; font-size: 20px; }}
.og--outskirts .og-weeds {{ display: flex; align-items: flex-end; gap: 9px; height: 64px; }}
.og--outskirts .og-weeds span {{ flex: 1; background: #6E7358;
  border-radius: 40% 40% 0 0 / 70% 70% 0 0; }}
.og--outskirts .og-weeds span:nth-child(odd) {{ height: 62%; }}
.og--outskirts .og-weeds span:nth-child(3n) {{ height: 100%; }}
.og--outskirts .og-weeds span:nth-child(4n) {{ height: 44%; }}

/* arlesglad caverns — THE PASSAGE AT HAND HEIGHT. The rail crosses the card
   edge to edge a little below the middle, the one light down there, and it
   glows onto the rock above and below it; the words stand clear of the glow.
   The levels along the foot are READ OFF THE LIFT PANEL, the Outskirts' rule
   for its turnings: a card listing a level the panel does not have is the
   surface nobody would think to check. No sky, no lamp, no brown. */
.og--caverns {{ width: 100%; padding: 52px 60px 42px; gap: 22px; justify-content: space-between; }}
.og--caverns .og-top {{ display: flex; flex-direction: column; gap: 16px; }}
.og--caverns .trailmark {{ font-size: 20px; letter-spacing: 2px; color: #A69F94; }}
.og--caverns h1 {{ font-size: 104px; margin: 0 !important; letter-spacing: -1px; }}
.og--caverns .og-lede {{ color: #D9D3C9; max-width: 980px; font-size: 29px; }}
.og--caverns .og-rail {{ height: 5px; background: #FFE2AE; margin: 0 -60px !important;
  box-shadow: 0 0 22px 8px rgba(255, 226, 174, .28); }}
.og--caverns .og-foot {{ font-family: 'Rethink Sans', sans-serif; font-weight: 700;
  color: #FFE2AE; letter-spacing: 2px; font-size: 22px; }}

/* stay frosty — THE BOTTOM, LIT BY REFLECTIONS. A band of wet rock across the
   top with the rail's light in it as points and never as a pool, the name in
   frost, and the dial on the right with the reading READ OFF THE DATA FILE: a
   card is the one surface nobody checks, and a thermometer on it typed by hand
   is the number most likely to drift. Nothing on it glows or shimmers. */
.og--frosty {{ width: 100%; padding: 0 60px 44px; gap: 18px; justify-content: space-between; }}
.og--frosty .og-wall {{ margin: 0 -60px !important; line-height: 0; }}
.og--frosty .og-wall svg {{ display: block; width: 1200px; height: 150px; }}
.og--frosty .og-row {{ display: flex; gap: 48px; align-items: center; }}
.og--frosty .og-copy {{ flex: 1 1 auto; display: flex; flex-direction: column; gap: 14px; }}
.og--frosty .fro-over {{ margin: 0 !important; font-size: 19px; }}
.og--frosty h1 {{ font-size: 104px; margin: 0 !important; }}
.og--frosty .og-lede {{ color: #E3EBEE; max-width: 720px; font-size: 27px; }}
.og--frosty .og-dial {{ flex: 0 0 250px; height: 250px; border-radius: 50%; border: 4px solid #E3EBEE;
  background: #172024; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
.og--frosty .og-dial b {{ font-family: 'Geologica', sans-serif; font-weight: 700; font-size: 72px;
  line-height: 1; color: #E3EBEE; }}
.og--frosty .og-dial span {{ margin-top: 10px; font-family: 'Geologica', sans-serif; font-size: 26px; color: #A3B2B8; }}
.og--frosty .og-foot {{ font-family: 'Geologica', sans-serif; font-weight: 700; color: #FFE2AE;
  letter-spacing: 1px; font-size: 21px; }}

/* stay breezy — THE HALL, LIFTED OFF THE ROOM ITSELF. Three ceiling fans on
   their rods with a lamp hung under each, the air drawn in lines beneath them,
   on the pale painted wall; the name in its round face and Ryan's reason for
   the room under it. Nothing turns on a card. */
.og--breezy {{ width: 100%; padding: 30px 60px 44px; gap: 18px; justify-content: space-between; }}
.og--breezy .og-hall {{ margin: -30px -60px 0 !important; line-height: 0; }}
.og--breezy .og-hall svg {{ display: block; width: 1200px; height: 250px; }}
.og--breezy .bz-over {{ margin: 0 !important; font-size: 19px; }}
.og--breezy h1 {{ font-size: 100px; margin: 0 !important; }}
.og--breezy .og-lede {{ color: #1E2B33; max-width: 1000px; font-size: 28px; }}
.og--breezy .og-foot {{ font-family: 'Urbanist', sans-serif; font-weight: 700; color: #1F5F63;
  letter-spacing: 1px; font-size: 21px; }}

/* mycelium munchies — THE PASS, LIFTED OFF THE ROOM. The heat lamps over three
   plates on a steel counter, the growing shelves in the dark behind with the
   mushrooms on them in their own colours, and the name in its round cap face.
   The lamps' red is the only light on the card, as it is in the room. */
.og--mycelium {{ width: 100%; padding: 0 60px 44px; gap: 16px; justify-content: space-between; }}
.og--mycelium .og-scene {{ margin: 0 -60px !important; line-height: 0; }}
.og--mycelium .og-scene svg {{ display: block; width: 1200px; height: 300px; }}
.og--mycelium .myc-over {{ margin: 0 !important; font-size: 19px; }}
.og--mycelium h1 {{ font-size: 92px; margin: 0 !important; }}
.og--mycelium .og-lede {{ color: #F2EBDF; max-width: 1060px; font-size: 26px; }}
.og--mycelium .og-foot {{ font-family: 'Schibsted Grotesk', sans-serif; font-weight: 700; color: #FF6E57;
  letter-spacing: 1px; font-size: 20px; }}

/* big steep fermentables — THE RACKS, LIFTED OFF THE ROOM. Bottles, carboys
   and tanks on racks in the rock, lit from behind so the light comes through
   the drinks, and the name stamped in its slab. The foot says the rule the
   room is built on: alcohol-free first. */
.og--bigsteep {{ width: 100%; padding: 0 60px 44px; gap: 16px; justify-content: space-between; }}
.og--bigsteep .og-scene {{ margin: 0 -60px !important; line-height: 0; }}
.og--bigsteep .og-scene svg {{ display: block; width: 1200px; height: 300px; }}
.og--bigsteep .bs-over {{ margin: 0 !important; font-size: 19px; }}
.og--bigsteep h1 {{ font-size: 88px; margin: 0 !important; }}
.og--bigsteep .og-lede {{ color: #F1EADB; max-width: 1060px; font-size: 26px; }}
.og--bigsteep .og-foot {{ font-family: 'Red Hat Text', sans-serif; font-weight: 700; color: #E9D27F;
  letter-spacing: 1px; font-size: 20px; }}

/* rebellion rave room — THE HANGAR, LIFTED OFF THE ROOM, WITH THE RIG OFF. The
   scaffold tiers, the booth two floors up and the beams standing still in the
   haze, under a hazard stripe and the name in its stencil. A card is a still
   picture, so the strobe is not on it and nothing on it flashes: the room's
   own rule, that the rig only runs when somebody asks, holds on a card too. */
.og--rave {{ width: 100%; padding: 40px 60px 0; gap: 10px; justify-content: flex-start;
  border-top: 16px solid #FFD23F;
  border-image: repeating-linear-gradient(-45deg, #FFD23F 0 16px, #07080C 16px 32px) 16 0 0 0; }}
.og--rave .rr-over {{ margin: 0 !important; font-size: 18px; letter-spacing: 2.2px; text-transform: uppercase; color: #A7ADBD; }}
.og--rave h1 {{ font-size: 104px; white-space: nowrap; margin: 0 !important; }}
.og--rave .og-sub {{ margin: 0 !important; font-family: 'Exo 2', sans-serif; font-weight: 700; font-size: 30px; color: #4DFF88; }}
.og--rave .og-lede {{ font-family: 'Exo 2', sans-serif; color: #EFF1F7; max-width: 1000px; font-size: 24px; margin: 4px 0 0 !important; }}
.og--rave .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--rave .og-scene svg {{ display: block; width: 1200px; height: 280px; }}

/* the cooldown room — THE LOUNGE, LIFTED OFF THE ROOM: the couches, the low
   table, the water, and the vending machine lighting the room from its side.
   Nothing on it moves, which is the room's rule too. */
.og--cooldown {{ width: 100%; padding: 44px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--cooldown .cool-over {{ margin: 0 !important; font-size: 20px; color: #A9BFBC; }}
.og--cooldown h1 {{ font-size: 104px; margin: 0 !important; }}
.og--cooldown .og-lede {{ font-family: 'Kumbh Sans', sans-serif; color: #EAF2F0; max-width: 1000px; font-size: 26px; margin: 4px 0 0 !important; }}
.og--cooldown .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--cooldown .og-scene svg {{ display: block; width: 1200px; height: 330px; }}

/* the events room — THE WATCH ROOM, LIFTED OFF THE ROOM: the lamp's column
   falling onto the chart table, the ladder, the brass weight on its chain and
   the window with the sea at dusk, under the room's own name in its almanac
   serif. Nothing on it moves; nothing in the room does either. */
.og--watchroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--watchroom .wr-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #A3AFB9; }}
.og--watchroom h1 {{ font-size: 96px; margin: 0 !important; }}
.og--watchroom .og-lede {{ font-family: 'IBM Plex Sans Condensed', sans-serif; color: #DCE3E8; max-width: 1040px; font-size: 27px; margin: 4px 0 0 !important; }}
.og--watchroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--watchroom .og-scene svg {{ display: block; width: 1200px; height: 330px; }}

/* the operations room — THE PLANT ROOM, LIFTED OFF THE ROOM: the mains in their
   service colours, the valves and their tags, the gauge, the log on its
   clipboard, and the caged lamp with its shadow fanning out over all of it. */
.og--oproom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--oproom .op-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .08em; text-transform: uppercase; color: #ABA89F; }}
.og--oproom h1 {{ font-size: 84px; margin: 0 !important; }}
.og--oproom .og-lede {{ font-family: 'Saira', sans-serif; color: #E6E2D8; max-width: 1060px; font-size: 26px; margin: 4px 0 0 !important; }}
.og--oproom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--oproom .og-scene svg {{ display: block; width: 1200px; height: 320px; }}

/* the editorial room — THE LIGHT TABLE, LIFTED OFF THE ROOM: the lit glass in
   the dark studio with its two spreads, their crop marks, the colour bar, the
   registration target, a proofreader's mark and the loupe. */
.og--edroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--edroom .ed-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #A1A7B0; }}
.og--edroom h1 {{ font-size: 92px; margin: 0 !important; }}
.og--edroom .og-lede {{ font-family: 'DM Sans', sans-serif; color: #E3E6EA; max-width: 1060px; font-size: 26px; margin: 4px 0 0 !important; }}
.og--edroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--edroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the watering hole — THE PAN AT NOON, LIFTED OFF THE ROOM: the dunes, the one
   pool and its rock, the camel-thorn, and everybody who has come down to the
   water, each shadow straight under it. The one pale card among the Cavendish rooms, because it is the one room
   among them in the sun. */
.og--whroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--whroom .wh-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #5E4E39; }}
.og--whroom h1 {{ font-size: 90px; margin: 0 !important; }}
.og--whroom .og-lede {{ font-family: 'Readex Pro', sans-serif; color: #2A2016; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--whroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--whroom .og-scene svg {{ display: block; width: 1200px; height: 290px; }}

/* the campfire — THE CLEARING AT NIGHT, LIFTED OFF THE ROOM: the fire in the
   middle, the ring of logs lit on the side facing in, every shadow thrown out,
   and the black trees past them. */
.og--cfroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--cfroom .cf-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #B5A797; }}
.og--cfroom h1 {{ font-size: 78px; margin: 0 !important; }}
.og--cfroom .og-lede {{ font-family: 'Lato', sans-serif; color: #F2E6D8; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--cfroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--cfroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the cave — INSIDE THE ICE, LIFTED OFF THE ROOM: the glow where the ice thins,
   its layers and scallops, the one crack, the icicles and the still melt. */
.og--cvroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--cvroom .cv-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #A6D0DD; }}
.og--cvroom h1 {{ font-size: 88px; margin: 0 !important; }}
.og--cvroom .og-lede {{ font-family: 'Nunito Sans', sans-serif; color: #EAF7FA; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--cvroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--cvroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the town hall — THE ROTUNDA, LIFTED OFF THE ROOM: the drum wall with its
   doors, the floor's rings, and the one disc of sun lying on them. */
.og--townhall {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--townhall .th-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .08em; text-transform: uppercase; color: #D6CEC1; }}
.og--townhall h1 {{ font-size: 92px; margin: 0 !important; }}
.og--townhall .og-lede {{ font-family: 'Gelasio', serif; color: #F3EEE4; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--townhall .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--townhall .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the fishbowl — THE BOWL ON ITS SILL, LIFTED OFF THE ROOM: the inner ring
   with its gap, the goldfish, the outer ring of shells and the bent sun. */
.og--fbroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--fbroom .fb-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .05em; text-transform: uppercase; color: #2A5754; }}
.og--fbroom h1 {{ font-size: 84px; margin: 0 !important; }}
.og--fbroom .og-lede {{ font-family: 'Signika', sans-serif; color: #0D3432; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--fbroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--fbroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the directors' room — THE ROOM FROM INSIDE, LIFTED OFF THE ROOM: the door's
   frosted pane with the name on it backwards, and the round table against it. */
.og--drroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--drroom .dr-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #AFBBC8; }}
.og--drroom h1 {{ font-size: 88px; margin: 0 !important; }}
.og--drroom .og-lede {{ font-family: 'IBM Plex Serif', serif; color: #E8EDF2; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--drroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--drroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the board room — THE LONG TABLE, LIFTED OFF THE ROOM: the same lamp at
   every seat, down both sides, in the dark. */
.og--bdroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--bdroom .bd-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #C3BCB2; }}
.og--bdroom h1 {{ font-size: 92px; margin: 0 !important; }}
.og--bdroom .og-lede {{ font-family: 'Source Sans 3', sans-serif; color: #F2EEE8; max-width: 1060px; font-size: 26px; margin: 4px 0 0 !important; }}
.og--bdroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--bdroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the moderators' room — THE CEILING, LIFTED OFF THE ROOM: the shopfronts'
   colours come up through the window, side by side, and the window below. */
.og--mdroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--mdroom .md-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #BDB6CC; }}
.og--mdroom h1 {{ font-size: 84px; margin: 0 !important; }}
.og--mdroom .og-lede {{ font-family: 'Inter', sans-serif; color: #F1EEF6; max-width: 1060px; font-size: 24px; margin: 4px 0 0 !important; }}
.og--mdroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--mdroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* executive session — THE ROOM, LIFTED OFF THE ROOM: the shut door, the EXIT
   sign over it, and the chairs drawn up close in its green. */
.og--esroom {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--esroom .es-over {{ margin: 0 !important; font-size: 19px; letter-spacing: .06em; text-transform: uppercase; color: #AEBCB3; }}
.og--esroom h1 {{ font-size: 84px; margin: 0 !important; }}
.og--esroom .og-lede {{ font-family: 'Sofia Sans', sans-serif; color: #EDF3EE; max-width: 1060px; font-size: 25px; margin: 4px 0 0 !important; }}
.og--esroom .og-scene {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--esroom .og-scene svg {{ display: block; width: 1200px; height: 300px; }}

/* the mud room — THE VIEW FROM THE BACK STEP, LIFTED OFF THE ROOM: the sky, the
   far shore, the causeway posts going out to the beacon, and the sky lying in
   the mud, under the room's own name. Nothing on it moves, which is the
   Slake's rule too: the tide turns when you wait for it. */
.og--mud {{ width: 100%; padding: 32px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--mud .mud-sign__over {{ margin: 0 !important; font-size: 18px !important; }}
.og--mud h1 {{ font-size: 110px; margin: 0 !important; white-space: nowrap; }}
.og--mud .og-lede {{ font-family: 'Castoro', Georgia, serif; color: #CDD5CF; max-width: 1040px; font-size: 24px; line-height: 1.4; margin: 4px 0 0 !important; }}
.og--mud .og-scene {{ margin: auto -60px 0 !important; line-height: 0; border-top: 1px solid #C3CECC; }}
.og--mud .og-scene svg {{ display: block; width: 1200px; height: 250px; }}

/* glow go gee gaws — THE SHOP WITH THE LIGHTS OFF, LIFTED OFF THE ROOM. The
   shelves with the toys just charged in every colour glow comes in, and the
   name in its moulded face. Nothing on the card glows more than once. */
.og--glowgo {{ width: 100%; padding: 30px 60px 44px; gap: 16px; justify-content: space-between; }}
.og--glowgo .og-scene {{ margin: -30px -60px 0 !important; line-height: 0; }}
.og--glowgo .og-scene svg {{ display: block; width: 1200px; height: 320px; }}
.og--glowgo .gg-over {{ margin: 0 !important; font-size: 19px; }}
.og--glowgo h1 {{ font-size: 104px; margin: 0 !important; }}
.og--glowgo .og-lede {{ color: #ECE9F2; max-width: 1060px; font-size: 26px; }}
.og--glowgo .og-foot {{ font-family: 'Poppins', sans-serif; font-weight: 600; color: #9CF08C;
  letter-spacing: 1px; font-size: 20px; }}

/* black leather lagoon — THE SCREEN OUT IN THE WATER, WHICH IS THE ONE VIEW THE
   ROOM HAS. A bone rectangle standing on two legs, lit and blank; the title in
   the dripping face; the water along the foot with the posts standing in it.
   THE BILL LINE IS LIFTED FROM THE PAGE, so the card cannot say something the
   room does not — and the screen is BLANK on purpose, because what is on it is
   a playlist that changes and a card that showed a frame would be promising a
   particular one. It does not flicker here either. */
.og--lagoon {{ width: 100%; padding: 0; gap: 0; justify-content: flex-start; }}
.og--lagoon .og-top {{ flex: 1; padding: 46px 60px 0; display: flex; gap: 40px;
  align-items: flex-start; }}
.og--lagoon .og-words {{ flex: 1; display: flex; flex-direction: column; gap: 14px; }}
.og--lagoon h1 {{ font-family: 'Creepster', Impact, sans-serif; font-size: 104px;
  line-height: .96; color: #8CC63F; margin: 0 !important; letter-spacing: 2px; }}
.og--lagoon .og-sub {{ margin: 0 !important; font-family: 'Creepster', Impact, sans-serif;
  font-size: 34px; color: #E6E2D2; letter-spacing: 1px; }}
.og--lagoon .og-lede {{ font-family: 'Chivo', sans-serif; color: #A7AFA0; max-width: 700px;
  font-size: 25px; margin: 0 !important; }}
.og--lagoon .og-marquee {{ flex: 0 0 330px; display: flex; flex-direction: column;
  align-items: center; }}
.og--lagoon .og-plate {{ width: 330px; height: 196px; background: #E6E2D2;
  border: 6px solid #B6342F; }}
.og--lagoon .og-legs {{ width: 250px; height: 74px; border-left: 16px solid #E6E2D2;
  border-right: 16px solid #E6E2D2; opacity: .62; }}
.og--lagoon .og-water {{ height: 116px; background: #0F1416; border-top: 3px solid #8CC63F;
  display: flex; align-items: flex-end; gap: 26px; padding: 0 60px 22px; }}
.og--lagoon .og-water span {{ flex: 0 0 13px; background: #B6342F; opacity: .72; }}
.og--lagoon .og-water span:nth-child(odd) {{ height: 46px; }}
.og--lagoon .og-water span:nth-child(even) {{ height: 68px; }}

/* sithen — THE RING ON THE HORIZON UNDER A FULL MOON, which is the one view the
   room has and the only one it will ever have, because the room does not go in.
   The type is the thinnest on the street against the heaviest neighbour: the
   road this turns off sets fat painted capitals, and a card is where two worlds
   in one area are most likely to start resembling each other. No warm value
   anywhere and NO GREEN, which is the section's own rule -- grass under a moon
   has a brightness and not a colour. */
.og--sithen {{ width: 100%; padding: 52px 60px 0; gap: 18px;
  justify-content: flex-start; }}
.og--sithen .og-over {{ margin: 0 !important; font-size: 19px; letter-spacing: 2.6px;
  text-transform: uppercase; color: #A7A2B8; }}
.og--sithen h1 {{ font-size: 122px; margin: 0 !important; letter-spacing: 7px; }}
.og--sithen .og-sub {{ margin: 0 !important; font-family: 'Italiana', serif;
  font-size: 34px; letter-spacing: 2px; color: #BDB0DE; }}
.og--sithen .og-lede {{ font-family: 'Literata', serif; color: #A7A2B8; max-width: 900px;
  font-size: 25px; margin: 0 !important; }}
.og--sithen .og-horizon {{ margin: auto -60px 0 !important; }}
.og--sithen .og-horizon svg {{ display: block; width: 100%; height: 150px; }}

/* covenstead — THE DRESSER SHELF WITH THE GOOD CHINA ON IT, AND NOT ONE CUP
   MATCHING. The room moved off The Outskirts onto the street and changed worlds
   doing it, so this card was redrawn rather than recoloured: it was a dark
   table with three mismatched lamps and it is now a limewashed wall in the
   afternoon with three glazes of crockery. The greeting is LIFTED from the page
   and keeps its three clauses in the three glazes, because that line is the
   only place all three appear together and a card that flattened it to one
   colour would lose the room's whole argument in the one asset nobody reviews. */
.og--covenstead {{ width: 100%; padding: 52px 60px 0; gap: 18px;
  justify-content: flex-start; }}
.og--covenstead .og-over {{ margin: 0 !important; font-size: 19px; letter-spacing: 2.2px;
  text-transform: uppercase; color: #5E5048; }}
.og--covenstead h1 {{ font-size: 104px; margin: 0 !important; }}
.og--covenstead .og-greet {{ margin: 0 !important; font-family: 'Petrona', serif;
  font-weight: 700; font-size: 38px; line-height: 1.24; color: #2F5E86; }}
.og--covenstead .og-greet b:nth-of-type(1) {{ color: #41643A; }}
.og--covenstead .og-greet b:nth-of-type(2) {{ color: #A1384A; }}
.og--covenstead .og-lede {{ font-family: 'Asap', sans-serif; color: #5E5048; max-width: 940px;
  font-size: 24px; margin: 0 !important; }}
.og--covenstead .og-bench {{ margin: auto -60px 0 !important; }}
.og--covenstead .og-bench svg {{ display: block; width: 100%; height: 150px; }}

/* nothing for sale — THE RING OF CARS AND THE TABLES IN THE MIDDLE, lifted whole
   from the page, every table throwing a fan of shadows. The name sits above it
   on the dark gravel. */
.og--nothing-for-sale {{ width: 100%; padding: 38px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--nothing-for-sale .og-over {{ margin: 0 !important; font-size: 18px; font-weight: 700; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--nfs-dim); }}
.og--nothing-for-sale h1 {{ font-size: 100px; line-height: 1; margin: 4px 0 0 !important; }}
.og--nothing-for-sale .og-sub {{ margin: 2px 0 0 !important; font-family: 'Figtree', sans-serif; font-size: 26px;
  line-height: 1.38; color: var(--nfs-text); max-width: 1000px; }}
.og--nothing-for-sale .og-ring {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--nothing-for-sale .og-ring svg {{ display: block; height: 300px; width: auto; margin: 0 auto; }}

/* the repeater — THE RIDGE AND THE MAST AGAINST THE SKYGLOW, lifted whole from
   the page. Everything in the drawing is a silhouette and the two red lamps
   are the only lights of its own; the name stands on the dark cloud above. */
.og--repeater {{ width: 100%; padding: 38px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--repeater .og-over {{ margin: 0 !important; font-size: 18px; font-weight: 700; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--rp-dim); }}
.og--repeater h1 {{ font-size: 80px; line-height: 1.04; margin: 4px 0 0 !important; }}
.og--repeater .og-sub {{ margin: 2px 0 0 !important; font-family: 'IBM Plex Sans', sans-serif; font-size: 27px;
  line-height: 1.38; color: var(--rp-text); max-width: 900px; }}
.og--repeater .og-ridge {{ margin: auto -60px 0 !important; line-height: 0; }}
/* The ridge runs edge to edge: the drawing is sliced from the bottom rather than
   shrunk, so the skyglow and the hill reach both sides of the card. */
.og--repeater .og-ridge svg {{ display: block; width: 100%; height: 330px; }}

/* the small hours — THE DINER FROM THE CAR PARK, lifted whole from the page:
   the lit band of window, the light lying out across the tarmac, and the steady
   OPEN sign on the roof. The name is out on the lot with you. */
.og--small-hours {{ width: 100%; padding: 38px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--small-hours .og-over {{ margin: 0 !important; font-size: 18px; font-weight: 700; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--sh-dim); }}
.og--small-hours h1 {{ font-size: 92px; line-height: 1; margin: 4px 0 0 !important; }}
.og--small-hours .og-sub {{ margin: 2px 0 0 !important; font-family: 'Libre Franklin', sans-serif; font-size: 27px;
  line-height: 1.38; color: var(--sh-text); max-width: 980px; }}
.og--small-hours .og-diner {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--small-hours .og-diner svg {{ display: block; height: 330px; width: auto; margin: 0 auto; }}

/* dance, punks — THE CROWD ON THE RUNWAY, lifted whole from the page, with the
   name above it on the tarmac. Nothing on the card is lit but the headsets,
   which is the room's whole lighting model, and nothing on it moves. */
.og--dance-punks {{ width: 100%; padding: 38px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--dance-punks .og-over {{ margin: 0 !important; font-size: 18px; font-weight: 700; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--dp-dim); }}
.og--dance-punks h1 {{ font-size: 100px; line-height: 1; margin: 4px 0 0 !important; }}
.og--dance-punks .og-sub {{ margin: 2px 0 0 !important; font-family: 'Manrope', sans-serif; font-size: 28px;
  line-height: 1.38; color: var(--dp-text); max-width: 960px; }}
/* The crowd is drawn wider than it is tall, so it is set by HEIGHT and centred:
   the tarmac either side is the card's own ground and the join does not show. */
.og--dance-punks .og-crowd {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--dance-punks .og-crowd svg {{ display: block; height: 344px; width: auto; margin: 0 auto; }}

/* the lightbulb picture house — THE AUDITORIUM WITH THE HOUSE LIGHTS UP, lifted
   whole from the page. The name sits above it on the lit velvet, and nothing on
   the card is blue, for the room's reason. */
.og--picture-house {{ width: 100%; padding: 36px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--picture-house .og-over {{ margin: 0 !important; font-size: 18px; font-weight: 700; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--lph-dim); }}
.og--picture-house h1 {{ font-size: 64px; line-height: 1.05; margin: 0 !important; }}
.og--picture-house .og-lede {{ font-family: 'Outfit', sans-serif; color: var(--lph-cream);
  max-width: 1060px; font-size: 25px; line-height: 1.38; margin: 4px 0 0 !important; }}
.og--picture-house .og-house {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--picture-house .og-house svg {{ display: block; width: 100%; height: auto; }}

/* laughingstock — THE STAGE, WITH NOBODY ON IT AND NOTHING OF OURS IN THE LIGHT.
   The drawing is LIFTED whole out of the page, the doorway's rule and the
   shaft's, because a second copy of a drawing goes stale in one of the two places
   it lives. The neon and the room's own description sit above it in the house,
   in the dark with the audience, so the room's one rule about the light -- only a
   comic's words stand in it -- holds on the surface most people will see. The
   pool on the brick is empty: a mic, a stool, a glass of water. */
.og--laughingstock {{ width: 100%; padding: 30px 60px 0; gap: 4px; justify-content: flex-start; }}
.og--laughingstock .og-over {{ margin: 0 !important; font-size: 18px; font-weight: 700; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--ls-dim); }}
.og--laughingstock h1 {{ font-size: 108px; line-height: 1.02; margin: 0 !important; }}
.og--laughingstock .og-lede {{ font-family: 'Bricolage Grotesque', sans-serif; color: var(--ls-cream);
  max-width: 1040px; font-size: 25px; line-height: 1.38; margin: 2px 0 0 !important; }}
.og--laughingstock .og-stage {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--laughingstock .og-stage svg {{ display: block; width: 100%; height: auto; }}

/* samefood cafe — THE TABLE FROM DIRECTLY ABOVE, AND NOTHING ON IT TOUCHES
   ANYTHING. The drawing is LIFTED whole out of the page, the doorway's rule and
   the bed's, because a second copy of a drawing goes stale in one of the two
   places it lives -- and this one is walked coordinate by coordinate by
   make-samefood.py, so a copy here would be the one drawing on the street that
   nobody checks. The words sit on the bare table above it; the specials line is
   lifted too, because it is the room's one joke. */
.og--samefood {{ width: 100%; padding: 40px 60px 0; gap: 8px; justify-content: flex-start; }}
.og--samefood .og-over {{ margin: 0 !important; font-family: 'Fredoka', sans-serif; font-weight: 600;
  font-size: 18px; letter-spacing: 2.4px; text-transform: uppercase; color: var(--sf-ink-2); }}
.og--samefood h1 {{ font-size: 88px; margin: 0 !important; }}
.og--samefood .og-special {{ margin: 0 !important; font-family: 'Fredoka', sans-serif; font-size: 30px;
  line-height: 1.2; color: var(--sf-ink); }}
.og--samefood .og-special b {{ font-weight: 600; color: var(--sf-sauce); }}
.og--samefood .og-lede {{ font-family: 'Inclusive Sans', sans-serif; color: var(--sf-ink);
  max-width: 1040px; font-size: 23px; line-height: 1.4; margin: 4px 0 0 !important; }}
.og--samefood .og-table {{ margin: auto 0 8px !important; line-height: 0; }}
.og--samefood .og-table svg {{ display: block; width: auto; height: 290px; margin: 0 auto; }}

/* vital plant living — THE SHELF, CUT THROUGH THE MIDDLE, LIFTED OFF THE PAGE.
   A SECTION RATHER THAN A SCENE: the pots are cut open along the foot of the
   card and you can see what grows under the soil, which is the room's one
   claim about its plants, and the drawing is the page's own, so there is one
   shelf and not two. The words stand on the bare turmeric wall above it, the
   name in the room's fat sign face and the tagline in its reading face. No red
   on the card that is not a chili, for the room's reason. */
.og--vital {{ width: 100%; padding: 32px 60px 0; gap: 4px; justify-content: flex-start; }}
.og--vital .og-over {{ margin: 0 !important; font-family: 'Be Vietnam Pro', sans-serif; font-weight: 700;
  font-size: 18px; letter-spacing: 2.4px; text-transform: uppercase; color: var(--vpl-ink-2); }}
.og--vital h1 {{ font-size: 96px; line-height: .98; margin: 0 !important; }}
.og--vital .og-tag {{ margin: 4px 0 0 !important; font-family: 'Be Vietnam Pro', sans-serif; font-size: 30px;
  line-height: 1.2; color: var(--vpl-ink); }}
.og--vital .og-tag b {{ font-weight: 700; color: var(--vpl-beet); }}
.og--vital .og-lede {{ font-family: 'Be Vietnam Pro', sans-serif; color: var(--vpl-ink);
  max-width: 1060px; font-size: 22px; line-height: 1.4; margin: 6px 0 0 !important; }}
.og--vital .og-shelf {{ margin: auto 0 0 !important; line-height: 0; }}
.og--vital .og-shelf svg {{ display: block; width: 100%; height: auto; }}

/* the dopamine dress-up den — THE STAND AS IT STANDS WHEN YOU WALK IN, LIFTED
   OFF THE PAGE. The valet stand is the page's own drawing, dressed in whatever
   the page ships dressed in, rainbows from the crystal and all, so there is one
   stand and not two. No body on the card either: the clothes hang on wood. The
   words stand on the bare lavender wall to its left, under the sign's own
   ribbon of patchwork, and the lede is the page's og:description. */
.og--dressup {{ width: 100%; flex-direction: row; align-items: stretch; padding: 34px 40px 0 60px; gap: 24px; }}
.og--dressup .og-words {{ flex: 1 1 auto; display: flex; flex-direction: column; justify-content: center;
  gap: 0; padding-bottom: 34px; margin: 0 !important; }}
.og--dressup .dd-sign {{ margin: 0 !important; }}
.og--dressup .dd-sign::after {{ max-width: 100%; margin-top: 16px; }}
.og--dressup .dd-over {{ font-size: 17px; }}
.og--dressup h1 {{ font-size: 84px; line-height: 1.0; margin: 8px 0 0 !important; }}
.og--dressup .dd-tag {{ font-size: 28px; margin: 14px 0 0 !important; }}
.og--dressup .og-lede {{ font-family: 'Plus Jakarta Sans', sans-serif; color: var(--dd-ink);
  font-size: 22px; line-height: 1.42; margin: 20px 0 0 !important; max-width: 680px; }}
.og--dressup .og-stand {{ flex: 0 0 396px; align-self: flex-end; margin: 0 !important; line-height: 0; }}
.og--dressup .og-stand svg {{ display: block; width: 396px; height: auto; max-height: none; }}

/* the bodymind booth — THE LAMP BOX, AND THE EMPTY BOOTH. The page's own sign
   and its own drawing of the booth, lifted rather than redrawn: the curtain
   half drawn, the stool empty, and a strip of four frames out of the slot with
   nobody in them. No body on the card, because a card is a picture of the room
   and a body here is only ever somebody's own; the words stand on the curtain
   under the lamp box, and the lede is the page's og:description. */
.og--booth {{ width: 100%; flex-direction: row; align-items: center; padding: 30px 46px 26px 58px; gap: 30px; }}
.og--booth .og-words {{ flex: 1 1 auto; display: flex; flex-direction: column; justify-content: center; margin: 0 !important; }}
.og--booth .bmb-sign {{ margin: 0 !important; }}
.og--booth .bmb-over {{ font-size: 16px; }}
.og--booth h1 {{ font-size: 78px; line-height: 1.02; margin: 4px 0 0 !important; }}
.og--booth .bmb-tag {{ font-size: 27px; margin: 18px 0 0 !important; }}
.og--booth .og-lede {{ font-family: 'Host Grotesk', sans-serif; color: var(--bmb-ink); font-size: 22px; line-height: 1.42; margin: 16px 0 0 !important; max-width: 700px; }}
.og--booth .og-booth {{ flex: 0 0 360px; margin: 0 !important; line-height: 0; }}
.og--booth .og-booth svg {{ display: block; width: 360px; height: auto; max-width: none; }}

/* chimera obscura — THE ROOM FROM THE DOOR. The page's own drawing, lifted
   rather than redrawn: the black room, the lens in the roof, the light coming
   down and the otteraccoon lying on the white table as a picture. The words
   stand on the black above it, the name in the room's own face; nothing is set
   on the light. */
.og--chimera {{ width: 100%; flex-direction: column; align-items: center; padding: 30px 54px 0; gap: 0; }}
.og--chimera .og-words {{ align-self: stretch; margin: 0 !important; }}
.og--chimera .chm-over {{ font-size: 18px; margin: 0 !important; }}
.og--chimera h1 {{ font-size: 88px; margin: 4px 0 0 !important; }}
.og--chimera .chm-sub {{ font-size: 27px; margin: 8px 0 0 !important; max-width: 1000px; }}
.og--chimera .og-scene {{ margin: 4px 0 0 !important; line-height: 0; }}
.og--chimera .og-scene svg {{ display: block; width: 940px; height: auto; max-width: none; }}

/* community care — UNDER THE ROOF. The page's own drawing of everybody's
   umbrellas, lifted rather than redrawn, across the top with the rain on it, and
   every word below it on the dry paving, which is where the room sets every
   word. The name in the room's own face; nothing is set on the sky. */
.og--care {{ width: 100%; padding: 0 0 30px; gap: 0; justify-content: flex-start; }}
.og--care .og-roof {{ margin: 0 !important; line-height: 0; }}
.og--care .og-roof svg {{ display: block; width: 1200px; height: auto; max-width: none; border-radius: 0; }}
.og--care .og-words {{ padding: 18px 60px 0; }}
.og--care .og-words > * {{ margin: 0 !important; }}
.og--care .cmc-over {{ font-size: 18px; }}
.og--care h1 {{ font-size: 112px; margin-top: 4px !important; }}
.og--care .cmc-sub {{ font-size: 32px; margin-top: 10px !important; max-width: 900px; }}

/* show your work — THE GARAGE WITH THE DOOR UP. The page's own drawing, lifted
   rather than redrawn, across the top from the header to the threshold, and every
   word below it in the garage's shade, where the room sets every word. The
   name in the room's own face; nothing is set on the day. */
.og--syw {{ width: 100%; padding: 0 0 30px; gap: 0; justify-content: flex-start; }}
.og--syw .og-garage {{ margin: 0 !important; line-height: 0; }}
.og--syw .og-garage svg {{ display: block; width: 1200px; height: auto; max-width: none; border-radius: 0; }}
.og--syw .og-words {{ padding: 18px 60px 0; }}
.og--syw .og-words > * {{ margin: 0 !important; }}
.og--syw .syw-over {{ font-size: 18px; }}
.og--syw h1 {{ font-size: 104px; margin-top: 2px !important; }}
.og--syw .syw-sub {{ font-size: 30px; margin-top: 8px !important; max-width: 1000px; }}

/* coping — THE EYE OF THE STORM. The page's own drawing, lifted rather than
   redrawn, cropped to the wall of cloud and the floor of the eye, and every word
   below it on the dry floor in the sun, which is where the room sets every word.
   The storm at the page's edges stays off the card: at the card's width it
   would stand where the words are. */
.coping::before {{ display: none; }}
.og--cop {{ width: 100%; padding: 0 0 28px; gap: 0; justify-content: flex-start; }}
.og--cop .og-eye {{ margin: 0 !important; line-height: 0; }}
.og--cop .og-eye svg {{ display: block; width: 1200px; height: auto; max-width: none; border-radius: 0; }}
.og--cop .og-words {{ padding: 16px 60px 0; }}
.og--cop .og-words > * {{ margin: 0 !important; }}
.og--cop .cop-over {{ font-size: 18px; }}
.og--cop h1 {{ font-size: 104px; margin-top: 2px !important; }}
.og--cop .cop-sub {{ font-size: 28px; margin-top: 6px !important; max-width: 1060px; }}

/* pets — THE FLOOR AT DUSK. The page's own drawing, lifted rather than
   redrawn, cropped to the window, the skirting board and the animals asleep on
   the rug, and every word below it in the room's dusk, where the room sets
   every word. The light at the page's edges stays off the card, and the lamp
   stays off everywhere. */
.pets::before {{ display: none; }}
.og--pts {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--pts .og-room {{ margin: 0 !important; line-height: 0; }}
.og--pts .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border-radius: 0; }}
.og--pts .og-words {{ padding: 14px 60px 0; }}
.og--pts .og-words > * {{ margin: 0 !important; }}
.og--pts .pts-over {{ font-size: 18px; }}
.og--pts h1 {{ font-size: 96px; margin-top: 4px !important; line-height: .95; }}
.og--pts .pts-sub {{ font-size: 27px; margin-top: 8px !important; max-width: 1080px; }}

/* volunteers — THE CLOTH ON THE LOOM. The page's own drawing, lifted rather
   than redrawn, cropped to the bare warp against the window and the bands of
   weft under it, and every word below it on the undyed linen, where the room
   sets every word. */
.og--vol {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--vol .og-room {{ margin: 0 !important; line-height: 0; }}
.og--vol .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--vol .og-words {{ padding: 16px 60px 0; }}
.og--vol .og-words > * {{ margin: 0 !important; }}
.og--vol .vol-over {{ font-size: 18px; }}
.og--vol h1 {{ font-size: 84px; margin-top: 6px !important; line-height: 1; }}
.og--vol .vol-sub {{ font-size: 27px; margin-top: 8px !important; max-width: 1080px; }}

/* the quiet stall — THE STALLS FROM THE BENCH. The page's own drawing, lifted
   rather than redrawn, cropped to the ceiling lit from the hidden coves and the
   felt doors under it, and every word below it on the felt, where the room sets
   every word. No light is added for the card. */
.og--qst {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--qst .og-room {{ margin: 0 !important; line-height: 0; }}
.og--qst .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--qst .og-words {{ padding: 16px 60px 0; }}
.og--qst .og-words > * {{ margin: 0 !important; }}
.og--qst .qst-over {{ font-size: 18px; }}
.og--qst h1 {{ font-size: 84px; margin-top: 6px !important; line-height: 1; }}
.og--qst .qst-sub {{ font-size: 26px; margin-top: 8px !important; max-width: 1080px; }}

/* loo with a view — THE GLASS WALL FROM THE DOOR. The page's own drawing,
   lifted rather than redrawn, cropped to the glass with the midnight sun on the
   horizon in it and the light lying across the floor toward you, and every
   word below it in the cool shadow, where the room sets every word. */
.og--lwv {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--lwv .og-room {{ margin: 0 !important; line-height: 0; }}
.og--lwv .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--lwv .og-words {{ padding: 16px 60px 0; }}
.og--lwv .og-words > * {{ margin: 0 !important; }}
.og--lwv .lwv-over {{ font-size: 18px; }}
.og--lwv h1 {{ font-size: 84px; margin-top: 6px !important; line-height: 1; }}
.og--lwv .lwv-sub {{ font-size: 25px; margin-top: 8px !important; max-width: 1080px; }}

/* the haunted house — THE SET IN THE WAREHOUSE. The page's own drawing, lifted
   rather than redrawn, cropped to the house's front with the light in its
   seams, and every word below it on the painted dark, where the room sets every
   word. No light is added for the card. */
.og--hh {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--hh .og-room {{ margin: 0 !important; line-height: 0; }}
.og--hh .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--hh .og-words {{ padding: 14px 60px 0; }}
.og--hh .og-words > * {{ margin: 0 !important; }}
.og--hh .hh-over {{ font-size: 18px; }}
.og--hh h1 {{ font-size: 84px; margin-top: 6px !important; line-height: 1; }}
.og--hh .hh-sub {{ font-size: 26px; margin-top: 8px !important; max-width: 1080px; }}

/* paper street — THE TOY THEATRE'S FRONT. The page's own drawing, lifted
   rather than redrawn, cropped to the proscenium and the flats standing down
   the road, and every word below it on the printed night, where the page sets
   every word. */
.og--ps {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--ps .og-room {{ margin: 0 !important; line-height: 0; }}
.og--ps .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--ps .og-words {{ padding: 14px 60px 0; }}
.og--ps .og-words > * {{ margin: 0 !important; }}
.og--ps .ps-over {{ font-size: 18px; }}
.og--ps h1 {{ font-family: 'Holtwood One SC', Georgia, serif; font-weight: 400; font-size: 80px; margin-top: 6px !important; line-height: 1; color: var(--ps-cream); }}
.og--ps .ps-sub {{ font-size: 25px; margin-top: 8px !important; max-width: 1080px; }}

/* cel street — THE STREET IN THE SUN. The page's own drawing, lifted rather
   than redrawn, cropped to the rooftops, the wires and the shops, and every
   word below it on the page's own pale ground, where the page sets every word. */
.og--cel {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; background: var(--cel-page); }}
.og--cel .og-room {{ margin: 0 !important; line-height: 0; }}
.og--cel .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-bottom: 5px solid var(--cel-ink); border-radius: 0; }}
.og--cel .og-words {{ padding: 14px 60px 0; }}
.og--cel .og-words > * {{ margin: 0 !important; }}
.og--cel .cel-over {{ font-size: 18px; }}
.og--cel h1 {{ font-family: 'Rammetto One', sans-serif; font-weight: 400; font-size: 74px; margin-top: 6px !important; line-height: 1.05; color: var(--cel-print); }}
.og--cel .cel-sub {{ font-size: 24px; margin-top: 8px !important; max-width: 1080px; }}

/* widdershins — THE CITY WITH THE MORNING HALFWAY ACROSS IT. The page's own
   drawing, lifted rather than redrawn, and every word below it on the night,
   where the room sets every word. */
.og--wds {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--wds .og-room {{ margin: 0 !important; line-height: 0; }}
.og--wds .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--wds .og-words {{ padding: 14px 60px 0; }}
.og--wds .og-words > * {{ margin: 0 !important; }}
.og--wds .wds-over {{ font-size: 17px; }}
.og--wds h1 {{ font-size: 92px; margin-top: 2px !important; line-height: .95; }}
.og--wds .wds-sub {{ font-size: 26px; margin-top: 6px !important; max-width: 1080px; }}

/* the clacks tower — THE NAME IN A SQUARE OF SUN. The page's own drawing of the
   cabin, lifted rather than redrawn and cropped to the shutter wall and the
   light on the floor, fills the left of the card in its shade; on the right the
   name and the line under it stand in one square of sun, tar on daylight, the
   way every block of words stands in the room. No other card sets its name in
   the light. */
.og--clk {{ width: 100%; padding: 0; gap: 0; flex-direction: row; align-items: stretch; justify-content: flex-start; background: var(--clk-shade); }}
.og--clk .og-room {{ margin: 0 !important; line-height: 0; flex: 0 0 auto; }}
.og--clk .og-room svg {{ display: block; height: 630px; width: auto; max-width: none; border: 0; }}
.og--clk .og-words {{ flex: 1 1 auto; display: flex; flex-direction: column; justify-content: center; padding: 40px 34px; }}
.og--clk .og-sun {{ background: var(--clk-day); padding: 30px 30px 32px; }}
.og--clk .og-sun > * {{ margin: 0 !important; }}
.og--clk .clk-over {{ font-size: 16px; color: var(--clk-wire-2); }}
.og--clk h1 {{ font-size: 60px; line-height: 1.02; margin-top: 10px !important; color: var(--clk-tar); }}
.og--clk .clk-sub {{ font-size: 23px; line-height: 1.35; margin-top: 16px !important; color: var(--clk-tar); }}

/* the sunshine sanctuary — THE YARD UNDER A SUN YOU CAN LOOK AT. The page's own
   drawing, lifted rather than redrawn and cropped to the sky and the sand, and
   every word below it on the smoky sky, where the room sets every word. The
   only pale card made of a sky the colour of weak tea. */
.og--ssd {{ width: 100%; padding: 0 0 24px; gap: 0; justify-content: flex-start; }}
.og--ssd .og-room {{ margin: 0 !important; line-height: 0; }}
.og--ssd .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--ssd .og-words {{ padding: 14px 60px 0; }}
.og--ssd .og-words > * {{ margin: 0 !important; }}
.og--ssd .ssd-over {{ font-size: 17px; }}
.og--ssd h1 {{ font-size: 60px; max-width: none; margin-top: 4px !important; line-height: 1.02; }}
.og--ssd .ssd-sub {{ font-size: 24px; margin-top: 8px !important; max-width: 1080px; }}

/* the golem trust — THE NAME WRITTEN ON A SLATE, held up against the hall. The
   page's own drawing, lifted rather than redrawn and cropped by its viewBox to
   the windows' lower half, the golems and the long table; under it one slate
   in a frame of fired clay, the line over the name, the name and the line under
   it in chalk on it. The only card on the street whose words are on a slate. */
.og--gtr {{ width: 100%; padding: 0 0 22px; gap: 0; justify-content: flex-start; }}
.og--gtr .og-room {{ margin: 0 !important; line-height: 0; }}
.og--gtr .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-radius: 0; }}
.og--gtr .og-slate {{ flex: 1 1 auto; display: flex; flex-direction: column; justify-content: center; margin: 22px 56px 0 !important; padding: 16px 34px 18px; background: var(--gtr-slate); border: 10px solid var(--gtr-clay); border-radius: 8px; }}
.og--gtr .og-slate > * {{ margin: 0 !important; }}
.og--gtr .gtr-over {{ font-size: 17px; color: var(--gtr-chalk-2); }}
.og--gtr h1 {{ font-size: 92px; margin-top: 2px !important; line-height: .95; color: var(--gtr-chalk); }}
.og--gtr .gtr-sub {{ font-size: 25px; margin-top: 6px !important; color: var(--gtr-chalk); }}

/* the seaside convenience — THE PAVILION ON THE PROMENADE. The page's own
   drawing, lifted rather than redrawn, cropped to the canopy, the cubicle doors
   and the sea, and every word below it on the haze over the front, where the
   room sets every word. */
.og--sea {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--sea .og-room {{ margin: 0 !important; line-height: 0; }}
.og--sea .og-room svg {{ display: block; width: 1200px; height: auto; max-width: none; border: 0; border-bottom: 4px solid var(--sea-iron); border-radius: 0; }}
.og--sea .og-words {{ padding: 16px 60px 0; }}
.og--sea .og-words > * {{ margin: 0 !important; }}
.og--sea .sea-over {{ font-size: 18px; }}
.og--sea h1 {{ font-size: 84px; margin-top: 6px !important; line-height: 1; }}
.og--sea .sea-sub {{ font-size: 27px; margin-top: 8px !important; max-width: 1080px; }}

/* breaker breaker — THE CONVOY AT NIGHT. The page's own drawing, lifted rather
   than redrawn, cropped to the lamps, and every word below it on the dark, where
   the room sets every word. No lamp is added for the card. */
.og--bkb {{ width: 100%; padding: 0 0 26px; gap: 0; justify-content: flex-start; }}
.og--bkb .og-cab {{ margin: 0 !important; line-height: 0; }}
.og--bkb .og-cab svg {{ display: block; width: 1200px; height: auto; max-width: none; }}
.og--bkb .og-words {{ padding: 6px 60px 0; }}
.og--bkb .og-words > * {{ margin: 0 !important; }}
.og--bkb .bkb-over {{ font-size: 18px; }}
.og--bkb h1 {{ font-size: 100px; margin-top: 2px !important; }}
.og--bkb .bkb-sub {{ font-size: 30px; margin-top: 8px !important; max-width: 1040px; }}

/* fantasy fancy dress — THE BACK OF THE SHOP OVER THE SIGN. The sheers and the
   rail of stock are the page's own drawing, across the top; every word sits
   under them on the dark, where the room sets every word. */
.og--fancy {{ width: 100%; padding: 0 0 30px; gap: 0; justify-content: flex-start; }}
.og--fancy .og-veils {{ margin: 0 !important; line-height: 0; height: 320px; overflow: hidden; border-bottom: 2px solid var(--ffd-edge); }}
.og--fancy .og-veils svg {{ display: block; width: 1200px; height: 320px; max-width: none; }}
.og--fancy .og-words {{ margin: 0 !important; padding: 22px 60px 0; }}
.og--fancy .ffd-over {{ font-size: 17px; margin: 0 !important; }}
.og--fancy h1 {{ font-size: 76px; line-height: 1; margin: 6px 0 0 !important; }}
.og--fancy .ffd-sub {{ font-size: 25px; margin: 12px 0 0 !important; }}
.og--fancy .og-lede {{ font-family: 'Kumbh Sans', sans-serif; color: var(--ffd-ink-2); font-size: 19px; line-height: 1.4; margin: 12px 0 0 !important; max-width: 1060px; }}

/* the World room — THE WEB ITSELF. The sky is the room's own body rule, and
   the web is the page's own drawing, so the card is the room's dawn and not a
   picture of it. */
.og--world {{ width: 100%; padding: 18px 70px 34px; justify-content: flex-start; gap: 0; }}
.og--world .og-web {{ margin: 0 !important; line-height: 0; }}
.og--world .og-web svg {{ display: block; width: 100%; height: auto; }}
.og--world .www-head {{ margin: -26px 0 0 !important; text-align: center; }}
.og--world h1 {{ font-size: 92px !important; }}
.og--world .www-tag {{ font-size: 28px; margin: 4px auto 0 !important; max-width: none; }}
.og--world .og-lede {{ font-family: 'Inclusive Sans', sans-serif; color: var(--www-silk); text-align: center; font-size: 21px; line-height: 1.35; margin: 10px 0 0 !important; }}

/* the community center — THE NAME ON THE PLASTER AND THE WINDOW SEAT BESIDE IT.
   The sage lime plaster comes from the room's own body rule, so the card is
   the room's own wall. The three lines are the page's own, in the room's
   rounded face and its ink, and the window, the hill and the seat are lifted
   off the page, so there is one drawing of them and not two. The lede is dark
   ink on the plaster, where the room sets every word. */
.og--community {{ width: 100%; padding: 44px 56px 40px; gap: 18px; justify-content: center; }}
.og--community .og-row {{ display: flex; gap: 34px; align-items: center; margin: 0 !important; }}
.og--community .og-words {{ flex: 1 1 0; margin: 0 !important; }}
.og--community .og-words p {{ margin: 0 !important; font-size: 22px; }}
.og--community h1 {{ font-size: 76px; line-height: 1.04; margin: 10px 0 10px !important; }}
.og--community .og-window {{ flex: 0 0 560px; margin: 0 !important; line-height: 0; }}
.og--community .og-window svg {{ display: block; width: 100%; height: auto; margin: 0 !important; }}
.og--community .og-lede {{ font-family: 'Radio Canada', sans-serif; color: var(--ctr-ink);
  max-width: 1080px; font-size: 25px; line-height: 1.4; margin: 4px 0 0 !important; }}

/* community library — THE READING ROOM'S FAR WALL UNDER ITS LINTEL. The header is
   lifted whole, lintel and all, and the drawing is the page's own, cropped from
   the foot so the shelves and the desk stay in and the tops of the windows go:
   the sky is still in every pane. The lede stands on the plaster like every word
   in the room. */
.og--library {{ width: 100%; padding: 34px 0 0; gap: 0; align-items: center; text-align: center; }}
.og--library .cl-head {{ margin: 0 !important; }}
.og--library .cl-lintel {{ font-size: 19px; }}
.og--library h1 {{ font-size: 76px; margin: 10px 0 4px !important; }}
.og--library .cl-sub {{ font-size: 21px; }}
.og--library .og-lede {{ font-family: 'Andika', sans-serif; color: var(--cl-ink); max-width: 1000px;
  font-size: 22px; line-height: 1.4; margin: 12px 60px 14px !important; }}
.og--library .cl-view {{ width: 100%; margin: 0 !important; flex: 1 1 auto; min-height: 0; }}
.og--library .cl-room {{ width: 100%; height: 100%; }}

/* l-space — THE WARP ON THE RIGHT, THE WORDS ON THE VIOLET. The drawing is the
   page's own, sliced to the card's height so the well sits in the middle of its
   half; the words never stand on a shelf line. */
.og--lspace {{ width: 100%; flex-direction: row; align-items: stretch; gap: 0; padding: 0; }}
.og--lspace .og-words {{ flex: 0 0 540px; padding: 64px 36px 0 60px; margin: 0 !important; }}
.og--lspace .lsp-head {{ margin: 0 !important; }}
.og--lspace .lsp-over {{ font-size: 17px; }}
.og--lspace h1 {{ font-size: 86px; white-space: nowrap; margin: 14px 0 14px !important; }}
.og--lspace .lsp-sub {{ font-size: 23px; }}
.og--lspace .og-lede {{ font-family: 'Source Serif 4', serif; color: var(--lsp-bone);
  font-size: 23px; line-height: 1.45; margin: 26px 0 0 !important; }}
.og--lspace .lsp-view {{ flex: 1 1 auto; margin: 0 !important; }}
.og--lspace .lsp-warp {{ width: 100%; height: 100%; }}

/* oook — THE DISC ON THE LEFT AND THE NAME ON THE RIGHT, in the Librarian's own
   colours. The drawing is the page's own, and nobody is drawn on it. */
.og--oook {{ width: 100%; flex-direction: row; align-items: center; gap: 20px; padding: 0 56px 0 20px; }}
.og--oook .ook-view {{ flex: 0 0 640px; margin: 0 !important; }}
.og--oook .og-words {{ flex: 1 1 auto; margin: 0 !important; }}
.og--oook .ook-head {{ margin: 0 !important; text-align: left; }}
.og--oook .ook-over, .og--oook .ook-sub {{ font-size: 20px; }}
.og--oook h1 {{ font-size: 128px; margin: 6px 0 8px !important; }}
.og--oook .og-lede {{ font-family: 'Libre Baskerville', serif; color: var(--ook-cream);
  font-size: 20px; line-height: 1.5; margin: 18px 0 0 !important; }}

/* cavendish coworking — THE FRONT OF THE HOUSE, LIFTED WHOLE: the header with its
   drawing of a Georgian house front, the door shut in its Coade stone case and
   the green canvas blinds down with the shelves showing through, and the lede
   under the name. The words stand on the painted hall like every word of ours
   in the room. */
/* the live room -- THE CONTROL ROOM, LIFTED WHOLE: the header with the room's
   name on its strip of tape and the drawing of the view over the desk through
   the double glass, and the page's og:description under the name. The words
   stand on the control room like every word of ours in the room. */
/* the doom scoop -- THE CABINET, LIFTED WHOLE: the parlour's name painted in
   its one script, Ryan's line under it, and the drawing of the dipping cabinet
   after closing with its seven tubs, and the page's og:description beside the
   name. The words stand on the dark shop like every word of ours in the room.
   The drawing does not know what day it is, on purpose, so the card does not
   change every morning with the cabinet. */
.og--scoop {{ width: 100%; padding: 30px 60px 0; }}
.og--scoop .ds-head {{ margin: 0 !important; display: flex; flex-direction: column; align-items: flex-start; }}
.og--scoop .ds-over {{ font-size: 16px; margin: 0 !important; }}
.og--scoop h1 {{ margin: 4px 0 0 !important; font-size: 92px; }}
.og--scoop .ds-sub {{ margin: 0 !important; font-size: 26px; color: var(--ds-frost); }}
.og--scoop .og-lede {{ font-family: 'Onest', sans-serif; color: var(--ds-rime);
  max-width: 1060px; font-size: 21px; line-height: 1.45; margin: 12px 0 0 !important; }}
.og--scoop .ds-art {{ order: 5; margin: 14px 0 0 !important; align-self: stretch; }}
.og--scoop .ds-view {{ width: 1080px; height: auto; }}

.og--live {{ width: 100%; padding: 28px 60px 0; }}
.og--live .lvr-head {{ margin: 0 !important; display: flex; flex-direction: column; align-items: flex-start; }}
.og--live .lvr-over {{ font-size: 16px; margin: 0 !important; }}
.og--live h1 {{ margin: 10px 0 0 !important; }}
.og--live h1 span {{ font-size: 86px; padding: 4px 24px 0; }}
.og--live .lvr-sub {{ display: none; }}
.og--live .og-lede {{ font-family: 'B612', sans-serif; color: var(--lvr-text);
  max-width: 1060px; font-size: 22px; line-height: 1.45; margin: 14px 0 0 !important; }}
.og--live .lvr-art {{ order: 5; margin: 16px 0 0 !important; align-self: stretch; }}
.og--live .lvr-view {{ width: 1080px; height: auto; }}

/* the broadsheet broadside -- THE SIDE OF THE SHIP, LIFTED WHOLE: the header
   with the ship's name, the chequer, the open ports with a sheet in each and the
   one crossing your bow, and the page's og:description under the name. The words
   stand on the tarred hull like every word of ours in the room. */
.og--broadside {{ width: 100%; padding: 26px 60px 0; }}
.og--broadside .bb-head {{ margin: 0 !important; display: flex; flex-direction: column; align-items: flex-start; }}
.og--broadside .bb-over {{ font-size: 16px; margin: 0 !important; }}
.og--broadside h1 {{ font-size: 58px; margin: 8px 0 0 !important; }}
.og--broadside .bb-sub {{ font-size: 21px; margin: 6px 0 0 !important; }}
.og--broadside .og-lede {{ font-family: 'Atkinson Hyperlegible Next', sans-serif; color: var(--bb-dim);
  max-width: 1060px; font-size: 19px; line-height: 1.4; margin: 8px 0 0 !important; }}
.og--broadside .bb-art {{ order: 5; margin: 14px 0 0 !important; align-self: stretch; }}
.og--broadside .bb-view {{ width: 834px; height: auto; }}

.og--cavendish {{ width: 100%; padding: 30px 60px 0; }}
.og--cavendish .cw-head {{ margin: 0 !important; display: flex; flex-direction: column; }}
.og--cavendish .cw-over, .og--cavendish .cw-sub {{ font-size: 16px; }}
.og--cavendish h1 {{ font-size: 74px; margin: 4px 0 6px !important; }}
.og--cavendish .og-lede {{ order: 4; font-family: 'Libre Caslon Text', Georgia, serif; color: var(--cw-cream);
  max-width: 1060px; font-size: 24px; line-height: 1.4; margin: 14px 0 0 !important; }}
.og--cavendish .cw-art {{ order: 5; margin: 14px 0 0 !important; }}
.og--cavendish .cw-front {{ width: 1080px; }}

/* plural mural — THE WALL FROM ACROSS THE ROAD, with whichever mural is first up on
   it. The header and the wall are lifted off the page whole, mural and all, so the
   card cannot show paint the wall has not got; the words stand on the road like
   every word in the room. */
.og--mural {{ width: 100%; flex-direction: row; align-items: center; gap: 40px; padding: 0 56px; }}
.og--mural .og-words {{ flex: 0 0 470px; margin: 0 !important; }}
.og--mural .pm-head {{ margin: 0 !important; }}
.og--mural .pm-head p {{ margin: 0 !important; font-size: 17px; }}
.og--mural h1 {{ font-size: 78px; margin: 12px 0 12px !important; }}
.og--mural .og-lede {{ font-family: 'Commissioner', sans-serif; color: var(--pm-line);
  font-size: 25px; line-height: 1.4; margin: 22px 0 0 !important; }}
.og--mural .pm-wall {{ flex: 1 1 auto; margin: 0 !important; padding: 56px 22px 22px; }}
.og--mural .pm-stage {{ margin: 0 !important; }}

/* pando calrissian — THE HILLSIDE AFTER SUNSET, with the room's own drawing of
   the one root and its stems lifted off the page whole. It shows no count and no
   grove drawn from one: the live grove is drawn in the browser from the number,
   and a card is a picture that would go on showing yesterday's. Every word is
   bark or alpenglow on the valley's shade, and none is gold. */
.og--pando {{ width: 100%; flex-direction: row; align-items: center; gap: 44px; padding: 0 60px; }}
.og--pando .og-words {{ flex: 0 0 520px; margin: 0 !important; }}
.og--pando .pdo-head {{ display: block; margin: 0 !important; }}
.og--pando .pdo-head p {{ margin: 0 !important; font-size: 18px; }}
.og--pando h1 {{ font-size: 82px; margin: 12px 0 12px !important; }}
.og--pando .og-lede {{ font-family: 'Averia Sans Libre', sans-serif; color: var(--pdo-bark);
  font-size: 26px; line-height: 1.4; margin: 24px 0 0 !important; }}
.og--pando .pdo-art {{ flex: 1 1 auto; }}
.og--pando .pdo-sign {{ width: 100%; }}

/* the fridge of sighs — THE FREEZER DOOR, straight on: the header lifted whole, the
   name as magnets, on the enamel with the window lying down it. It shows no
   sentence off the door: those are the community's, they change, and none of
   them is ours to put in somebody else's timeline. */
.og--fridge {{ width: 100%; flex-direction: column; align-items: flex-start; justify-content: center;
  padding: 0 70px; }}
.og--fridge .fos-head {{ margin: 0 !important; padding: 0 0 30px; width: 100%; }}
.og--fridge .fos-head p {{ margin: 0 !important; font-size: 20px; }}
.og--fridge .fos-name {{ margin: 22px 0 22px !important; }}
.og--fridge .fos-name .fos-tile {{ font-size: 76px; }}
.og--fridge .og-lede {{ font-family: 'Noticia Text', serif; color: var(--fos-ink);
  font-size: 27px; line-height: 1.4; margin: 28px 0 0 !important; max-width: 1000px; }}
.og--fridge .og-handle {{ position: absolute; right: 44px; top: 70px; bottom: 70px; width: 14px;
  background: var(--fos-chrome); border: 2px solid var(--fos-edge); border-radius: 7px; }}

/* the open notebook — THE DAY ON THE PAGE, across the top of the card, and the
   name in letters made of the page's own dots under it. The dot grid behind it
   is the room's own, because the card is rendered on the room's body class. */
.og--notebook {{ gap: 14px; padding: 34px 60px 30px; justify-content: flex-start; }}
.og--notebook .onb-day {{ width: 1080px; height: auto; margin: 0 !important; }}
.og--notebook .onb-over {{ font-size: 17px; margin: 6px 0 0 !important; }}
.og--notebook h1 {{ font-size: 66px; margin: 0 !important; }}
.og--notebook .og-lede {{ font-family: 'Rosario', sans-serif; color: var(--onb-ink); font-size: 24px;
  line-height: 1.35; max-width: 1080px; }}

/* learning large — THE GLASSHOUSE AT NIGHT across the top of the card, lifted
   off the page whole, and the name painted under it. The night is the room's
   own, because the card is rendered on the room's body class. */
.og--glasshouse {{ gap: 12px; padding: 30px 60px 30px; justify-content: flex-start; }}
.og--glasshouse .ll-glasshouse {{ width: 1080px; height: auto; margin: 0 !important; }}
.og--glasshouse .ll-over {{ font-size: 16px; margin: 4px 0 0 !important; }}
.og--glasshouse h1 {{ font-size: 70px; margin: 0 !important; }}
.og--glasshouse .og-lede {{ font-family: 'Fira Sans', sans-serif; color: var(--ll-text); font-size: 24px;
  line-height: 1.35; max-width: 1080px; }}

/* hey, good cookin' — THE HALL with its windows steamed up across the top of
   the card, lifted off the page whole, and the name under it in the kettle's
   enamel. The wall is the room's own, because the card is rendered on the
   room's body class. */
.og--cookin {{ gap: 12px; padding: 30px 60px 30px; justify-content: flex-start; }}
.og--cookin .hgc-hall {{ width: 1020px; height: auto; margin: 0 !important; }}
.og--cookin .hgc-over {{ font-size: 16px; margin: 4px 0 0 !important; }}
.og--cookin h1 {{ font-size: 64px; margin: 0 !important; }}
.og--cookin .og-lede {{ font-family: 'Parkinsans', sans-serif; color: var(--hgc-ink); font-size: 24px;
  line-height: 1.35; max-width: 1080px; }}

/* pekoe and purrs — THE CAFÉ beside the name, lifted off the page whole: the
   room with a window at every height, and the near side of the box, the basket,
   the hammock and the cubbies over it. NO CATS: which cats are in the café
   changes whenever somebody is adopted, and a card is a picture that would go
   on showing a cat who has gone home. */
.og--purrs {{ flex-direction: row; align-items: center; gap: 34px; padding: 40px 50px; }}
.og--purrs .og-words {{ flex: 0 0 390px; }}
.og--purrs .og-room {{ position: relative; flex: 0 0 680px; border: 3px solid var(--pkp-ink); border-radius: 16px; overflow: hidden; }}
.og--purrs .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--purrs .og-room .pkp-room__front {{ position: absolute; inset: 0; height: 100%; }}
.og--purrs .pkp-over {{ font-size: 16px; margin: 0 0 6px !important; }}
.og--purrs h1 {{ font-size: 70px; line-height: .98; margin: 0 0 14px !important; }}
.og--purrs .og-lede {{ font-family: 'Gabarito', sans-serif; color: var(--pkp-ink); font-size: 25px;
  line-height: 1.35; margin: 0; }}

/* all together now — THE FARM IN ITS TWO LIGHTS, lifted whole, beside the name on
   the sky that runs from the sun's colour to the moon's. */
.og--mixedfarm {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--mixedfarm .og-words {{ flex: 0 0 420px; }}
.og--mixedfarm .og-view {{ flex: 0 0 660px; border-radius: 10px; overflow: hidden; border-left: 5px solid var(--atn-warm); border-right: 5px solid var(--atn-cool); }}
.og--mixedfarm .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--mixedfarm .atn-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--mixedfarm h1 {{ font-size: 56px; line-height: 1.04; margin: 0 0 16px !important; }}
.og--mixedfarm .og-lede {{ font-family: 'PT Serif', sans-serif; color: var(--atn-ink); font-size: 22px; line-height: 1.42; margin: 0; }}

/* the dairy — THE OLD DAIRY FROM ITS DOOR, lifted whole, beside the name on the
   white glaze. */
.og--dairy {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--dairy .og-words {{ flex: 0 0 420px; }}
.og--dairy .og-view {{ flex: 0 0 660px; border-radius: 10px; overflow: hidden; border-top: 6px solid var(--dry-band); border-bottom: 6px solid var(--dry-band); border-radius: 0; }}
.og--dairy .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--dairy .dry-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--dairy h1 {{ font-size: 56px; line-height: 1.04; margin: 0 0 16px !important; }}
.og--dairy .og-lede {{ font-family: 'Oxygen', sans-serif; color: var(--dry-ink); font-size: 22px; line-height: 1.42; margin: 0; }}

/* champuru — THE LANE, lifted whole, beside the name on the shade; the frame
   round the lane is the room's own ink, and nothing on the card is in the sun. */
/* scalable feast ballroom — THE FLOOR, lifted whole, under the name: the
   canopies at each end, the long table between them and the chandeliers'
   lowest tiers hanging into the top. The ivory of the hall is the card. */
.og--ballroom {{ flex-direction: column; align-items: stretch; justify-content: flex-end; padding: 0; }}
.og--ballroom .og-words {{ padding: 12px 60px 6px; text-align: center; }}
.og--ballroom .sfb-over {{ font-size: 15px; margin: 0 0 6px !important; }}
.og--ballroom h1 {{ font-size: 58px; line-height: 1.02; margin: 0 0 8px !important; }}
.og--ballroom .og-lede {{ font-family: 'Wix Madefor Text', sans-serif; color: var(--sfb-ink); font-size: 20px; line-height: 1.35; margin: 0 auto; max-width: 1040px; }}
.og--ballroom .og-view {{ line-height: 0; border-top: 4px solid var(--sfb-gilt); }}
.og--ballroom .og-view svg {{ display: block; width: 1170px; height: auto; margin: 0 auto; }}

.og--champuru {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--champuru .og-words {{ flex: 0 0 420px; }}
.og--champuru .og-view {{ flex: 0 0 660px; border: 3px solid var(--chp-ink); border-radius: 8px; overflow: hidden; }}
.og--champuru .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--champuru .chp-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--champuru h1 {{ font-size: 76px; line-height: 1; margin: 0 0 16px !important; }}
.og--champuru .og-lede {{ font-family: 'M PLUS 2', sans-serif; color: var(--chp-ink); font-size: 22px; line-height: 1.45; margin: 0; }}

/* excursions — THE LOBBY, lifted whole, beside the name: the backlit map and
   the rack of brochures lit off it, framed in the rack's wire. */
.og--excursions {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--excursions .og-words {{ flex: 0 0 420px; }}
.og--excursions .og-view {{ flex: 0 0 660px; border: 3px solid var(--exc-wire); border-radius: 4px; overflow: hidden; }}
.og--excursions .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--excursions .exc-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--excursions h1 {{ font-size: 72px; line-height: 1; margin: 0 0 16px !important; }}
.og--excursions .og-lede {{ font-family: 'Public Sans', sans-serif; color: var(--exc-ink); font-size: 22px; line-height: 1.45; margin: 0; }}

/* retail therapy — NORAH HOBBS'S STOREFRONT, lifted whole off her page, across
   the top of the card on her night sky, and her name for it in her teal
   Shrikhand on her sage floor under it. */
.og--retail-therapy {{ flex-direction: column; align-items: stretch; justify-content: flex-start; gap: 0; padding: 0; }}
.og--retail-therapy .og-view {{ background: var(--rt-sky); border-bottom: 6px solid var(--rt-register); }}
.og--retail-therapy .og-view svg {{ display: block; width: 100%; max-width: 900px; height: auto; margin: 0 auto; }}
.og--retail-therapy .og-words {{ padding: 24px 60px 0; }}
.og--retail-therapy h1 {{ font-size: 78px; line-height: 1.02; margin: 0 0 10px !important; }}
.og--retail-therapy .og-lede {{ font-family: 'Atkinson Hyperlegible', sans-serif; color: var(--rt-ink); font-size: 23px; line-height: 1.4; margin: 0; }}

/* the comfort station — THE HALL, lifted whole, across the top of the card
   down to the terrazzo, over the tile's green band, and the name under it in
   the band's green on the white tile. */
.og--cst {{ flex-direction: column; align-items: stretch; justify-content: flex-start; gap: 0; padding: 0; }}
.og--cst .og-view {{ flex: 0 0 auto; height: 352px; overflow: hidden; border-bottom: 12px solid var(--cst-trim); }}
.og--cst .og-view svg {{ display: block; width: 1200px; height: auto; }}
.og--cst .og-words {{ padding: 22px 52px 0; }}
.og--cst .cst-over {{ font-size: 15px; margin: 0 0 4px !important; }}
.og--cst h1 {{ font-size: 72px; line-height: 1; margin: 0 0 12px !important; }}
.og--cst .og-lede {{ font-family: 'Atkinson Hyperlegible Next', sans-serif; color: var(--cst-ink); font-size: 23px; line-height: 1.4; margin: 0; max-width: 1060px; }}

/* the source — THE HILL OF WHITE TERRACES, lifted whole, beside the name on the
   sunlit stone. Its rounded top is the page's own; nothing on it is straight. */
.og--source {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--source .og-words {{ flex: 0 0 420px; }}
.og--source .og-view {{ flex: 0 0 660px; }}
.og--source .og-view svg {{ display: block; width: 100%; height: auto; border-radius: 30px 30px 0 0; }}
.og--source .src-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--source h1 {{ font-size: 66px; line-height: 1; margin: 0 0 16px !important; }}
.og--source .og-lede {{ font-family: 'Spline Sans', sans-serif; color: var(--src-ink); font-size: 22px; line-height: 1.42; margin: 0; }}

/* the honesty box — THE STAND UNDER ITS LAMP, lifted whole, beside the name on
   the dark street. */
.og--honestybox {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--honestybox .og-words {{ flex: 0 0 420px; }}
.og--honestybox .og-view {{ flex: 0 0 660px; border-radius: 10px; overflow: hidden; }}
.og--honestybox .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--honestybox .hbx-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--honestybox h1 {{ font-size: 56px; line-height: 1.04; margin: 0 0 16px !important; }}
.og--honestybox .og-lede {{ font-family: 'Khula', sans-serif; color: var(--hbx-text); font-size: 22px; line-height: 1.42; margin: 0; }}

/* wide-spread chaos — THE GARDEN IN THE WIND, lifted whole, along the foot of the
   card under the name on the clear sky. */
.og--chaosgarden {{ flex-direction: column; justify-content: flex-start; gap: 18px; padding: 34px 46px 0; }}
.og--chaosgarden .og-words {{ flex: 0 0 auto; max-width: 1000px; }}
.og--chaosgarden .og-view {{ flex: 1 1 auto; margin: 0 -46px; overflow: hidden; display: flex; align-items: flex-end; }}
.og--chaosgarden .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--chaosgarden .wsc-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--chaosgarden h1 {{ font-size: 64px; line-height: 1.04; margin: 0 0 10px !important; }}
.og--chaosgarden .og-lede {{ font-family: 'Catamaran', sans-serif; color: var(--wsc-ink); font-size: 21px; line-height: 1.42; margin: 0; }}

/* gentle help — THE HOOP HOUSE, lifted whole, beside the name on its glowing
   skin. */
.og--gentlehelp {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--gentlehelp .og-words {{ flex: 0 0 420px; }}
.og--gentlehelp .og-view {{ flex: 0 0 660px; border-radius: 26px 26px 6px 6px; overflow: hidden; }}
.og--gentlehelp .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--gentlehelp .ghc-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--gentlehelp h1 {{ font-size: 54px; line-height: 1.08; margin: 0 0 16px !important; }}
.og--gentlehelp .og-lede {{ font-family: 'Cantarell', sans-serif; color: var(--ghc-ink); font-size: 22px; line-height: 1.42; margin: 0; }}

/* brighter days — THE ROWS AT NOON, lifted whole, beside the name on the
   panels' glass. */
.og--solarfarm {{ flex-direction: row; align-items: center; gap: 32px; padding: 40px 46px; }}
.og--solarfarm .og-words {{ flex: 0 0 410px; }}
.og--solarfarm .og-view {{ flex: 0 0 670px; border-radius: 10px; overflow: hidden; border: 3px solid var(--bds-frame); }}
.og--solarfarm .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--solarfarm .bds-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--solarfarm h1 {{ font-size: 58px; line-height: 1.02; margin: 0 0 16px !important; }}
.og--solarfarm .og-lede {{ font-family: 'Montserrat', sans-serif; color: var(--bds-text); font-size: 21px; line-height: 1.42; margin: 0; }}

/* all needs met — THE VIEWER, lifted whole, beside the name, and not one hue on
   the card either: heat has none. */
.og--sanctuary {{ flex-direction: row; align-items: center; gap: 34px; padding: 40px 46px; }}
.og--sanctuary .og-words {{ flex: 0 0 400px; }}
.og--sanctuary .og-view {{ flex: 0 0 680px; padding: 8px; background: var(--anm-case); border-radius: 12px; }}
.og--sanctuary .og-view svg {{ display: block; width: 100%; height: auto; border-radius: 6px; }}
.og--sanctuary .anm-over {{ font-size: 14px; margin: 0 0 10px !important; }}
.og--sanctuary h1 {{ font-size: 60px; margin: 0 0 16px !important; }}
.og--sanctuary .og-lede {{ font-family: 'Geist', sans-serif; color: var(--anm-text); font-size: 23px; line-height: 1.4; margin: 0; }}

/* nature's contribution — THE VIEW FROM THE STILE, lifted whole, beside the
   name in the cloud's shadow, because the card is the page's own picture and
   its own words: the clouds' shadows on the fields and you standing in one. */
.og--natures {{ flex-direction: row; align-items: center; gap: 34px; padding: 40px 46px; }}
.og--natures .og-words {{ flex: 0 0 390px; }}
.og--natures .og-view {{ flex: 0 0 690px; border-radius: 8px; overflow: hidden; }}
.og--natures .og-view svg {{ display: block; width: 100%; height: auto; }}
.og--natures .ncx-over {{ font-size: 14px; letter-spacing: .07em; margin: 0 0 8px !important; }}
.og--natures h1 {{ font-size: 72px; line-height: 1; margin: 0 0 16px !important; }}
.og--natures .og-lede {{ font-family: 'Golos Text', sans-serif; color: var(--ncx-text); font-size: 24px;
  line-height: 1.38; margin: 0; }}

/* brew and stew — THE CABIN beside the name, lifted off the page whole: the
   logs with the foxfire in their joints, the shut stove, the shelves of jars,
   the window onto the night wood and the tables cut from logs. Nobody lit it,
   and the card does not light it either. */
.og--brewstew {{ flex-direction: row; align-items: center; gap: 34px; padding: 40px 50px; }}
.og--brewstew .og-words {{ flex: 0 0 380px; }}
.og--brewstew .og-room {{ flex: 0 0 690px; border: 3px solid var(--bns-log); border-radius: 16px; overflow: hidden; }}
.og--brewstew .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--brewstew .bns-over {{ font-size: 16px; margin: 0 0 6px !important; }}
.og--brewstew h1 {{ font-size: 78px; line-height: .98; margin: 0 0 14px !important; }}
.og--brewstew .og-lede {{ font-family: 'Livvic', sans-serif; color: var(--bns-text); font-size: 25px;
  line-height: 1.35; margin: 0; }}

/* the bough house — THE TREE HOUSE beside the name, lifted off the page whole:
   the trunk up through the floor and out of the roof, the limbs round the
   walls, the autumn crown, the rope ladder and Ben on the platform, standing
   on the sky with no frame, the way the room has it. */
.og--bough {{ flex-direction: row; align-items: center; gap: 30px; padding: 30px 46px; }}
.og--bough .og-words {{ flex: 0 0 470px; }}
.og--bough .og-house {{ flex: 0 0 600px; line-height: 0; }}
.og--bough .og-house svg {{ display: block; width: 100%; height: auto; }}
.og--bough .bgh-over {{ font-size: 17px; margin: 0 0 8px !important; }}
.og--bough h1 {{ font-size: 76px; line-height: 1.04; margin: 0 0 16px !important; }}
.og--bough .og-lede {{ font-family: 'Overlock', sans-serif; color: var(--bgh-bark); font-size: 25px;
  line-height: 1.38; margin: 0 0 16px; }}
.og--bough .og-foot {{ font-family: 'Overlock', sans-serif; color: var(--bgh-bark-2); font-size: 18px; margin: 0; }}

/* the aerial arbour — THE TENT beside the name, lifted off the page whole:
   the silver birch up through the middle holding the canvas up, the stripes
   radiating from it with a string of lights down every seam, and everything
   hanging off its branches, cut to the doorway's round top as on the page. */
.og--arbour {{ flex-direction: row; align-items: center; gap: 34px; padding: 30px 46px; }}
.og--arbour .og-words {{ flex: 0 0 470px; }}
.og--arbour .og-tent {{ flex: 0 0 600px; line-height: 0; }}
.og--arbour .og-tent svg {{ display: block; width: 100%; height: auto; }}
.og--arbour .aar-over {{ font-size: 17px; margin: 0 0 8px !important; }}
.og--arbour h1 {{ font-size: 74px; line-height: 1.05; margin: 0 0 16px !important; }}
.og--arbour .og-lede {{ font-family: 'Quattrocento Sans', sans-serif; color: var(--aar-silver); font-size: 24px;
  line-height: 1.4; margin: 0 0 16px; }}
.og--arbour .og-foot {{ font-family: 'Quattrocento Sans', sans-serif; color: var(--aar-silver-2); font-size: 18px; margin: 0; }}

/* luis's burrow — THE CAVE beside the name, lifted off the page whole: the
   roots through the ceiling, the wood bright through the round mouth, the
   cushions and blankets heaped on the floor and the animals asleep on them. */
.og--luis-burrow {{ flex-direction: row; align-items: center; gap: 34px; padding: 30px 46px; }}
.og--luis-burrow .og-words {{ flex: 0 0 470px; }}
.og--luis-burrow .og-cave {{ flex: 0 0 600px; line-height: 0; }}
.og--luis-burrow .og-cave svg {{ display: block; width: 100%; height: auto; border-radius: 40px 40px 18px 18px; }}
.og--luis-burrow .lbw-over {{ font-size: 17px; margin: 0 0 8px !important; }}
.og--luis-burrow h1 {{ font-size: 74px; line-height: 1.05; margin: 0 0 16px !important; }}
.og--luis-burrow .og-lede {{ font-family: 'Nunito', sans-serif; color: var(--lbw-moss); font-size: 24px;
  line-height: 1.4; margin: 0 0 16px; }}
.og--luis-burrow .og-foot {{ font-family: 'Nunito', sans-serif; color: var(--lbw-moss-2); font-size: 18px; margin: 0; }}

/* cavendish primary classroom — THE ROOM beside the name, lifted off the
   page whole, from a child's height, with its lamps off and its doors open. */
.og--cavendish-classroom {{ flex-direction: row; align-items: center; gap: 30px; padding: 30px 40px; }}
.og--cavendish-classroom .og-words {{ flex: 0 0 440px; }}
.og--cavendish-classroom .og-room {{ flex: 0 0 640px; line-height: 0; margin: 0; max-width: none; }}
.og--cavendish-classroom .og-room svg {{ display: block; width: 100%; height: auto; border-radius: 8px; border: 3px solid var(--cpc-birch-2); }}
.og--cavendish-classroom .cpc-over {{ font-size: 15px; margin: 0 0 8px !important; }}
.og--cavendish-classroom h1 {{ font-size: 54px; line-height: 1.04; margin: 0 0 14px !important; }}
.og--cavendish-classroom .og-lede {{ font-family: 'Andika', sans-serif; color: var(--cpc-ink); font-size: 21px;
  line-height: 1.4; margin: 0 0 14px; }}
.og--cavendish-classroom .og-foot {{ font-family: 'Andika', sans-serif; color: var(--cpc-ink-2); font-size: 17px; margin: 0; }}

/* new partington power's house — THE PORCH beside the name, lifted off the
   page whole: the brick wall and the mint front door, the porch in its own
   shade, the maker space at the end of it, and the farm pastel through the
   screen. */
.og--brickhouse {{ flex-direction: row; align-items: center; gap: 34px; padding: 30px 46px; }}
.og--brickhouse .og-words {{ flex: 0 0 470px; }}
.og--brickhouse .og-porch {{ flex: 0 0 600px; line-height: 0; }}
.og--brickhouse .og-porch svg {{ display: block; width: 100%; height: auto; border-radius: 6px; }}
.og--brickhouse .bkh-over {{ font-size: 16px; margin: 0 0 8px !important; }}
.og--brickhouse h1 {{ font-size: 58px; line-height: 1.06; margin: 0 0 16px !important; }}
.og--brickhouse .og-lede {{ font-family: 'Hanken Grotesk', sans-serif; color: var(--bkh-text); font-size: 22px;
  line-height: 1.4; margin: 0 0 16px; }}
.og--brickhouse .og-foot {{ font-family: 'Hanken Grotesk', sans-serif; color: var(--bkh-dim); font-size: 17px; margin: 0; }}

/* mountain man — THE CABIN beside the name, lifted off the page whole: the
   log walls, the fire behind the stove's glass, the lounge, the big screen
   with its speakers, the strips in teal, the one wolf on the rug and the lake
   under the full moon through the window with the pack outside, standing on
   the night with no frame, the way the room has it. */
.og--summit {{ flex-direction: row; align-items: center; gap: 24px; padding: 30px 46px; }}
.og--summit .og-words {{ flex: 0 0 440px; }}
.og--summit .og-scene {{ flex: 0 0 630px; line-height: 0; }}
.og--summit .og-scene svg {{ display: block; width: 100%; height: auto; }}
.og--summit .efw-over {{ font-size: 15px; margin: 0 0 8px !important; }}
.og--summit h1 {{ font-size: 54px; line-height: .98; margin: 0 0 14px !important; max-width: none; }}
.og--summit .og-lede {{ font-family: 'Assistant', sans-serif; color: var(--efw-text); font-size: 22px;
  line-height: 1.38; margin: 0 0 16px; }}
.og--summit .og-foot {{ font-family: 'Assistant', sans-serif; color: var(--efw-dim); font-size: 18px; margin: 0; }}

/* a quiet pint — THE PUB under the name, lifted off the page whole: the room
   from a seat at the south end, the windows at the top of the street wall,
   the mirrors and the patches of light they pass on, the carved columns, the
   tables at their own heights. A panorama, because the room is long and low,
   so the card stacks the drawing over the words, and its frame stops above the
   empty floor at the drawing's foot. Nobody lit it, and the card does not
   light it either. */
.og--pint {{ gap: 10px; padding: 30px 50px 30px; justify-content: flex-start; }}
.og--pint .og-room {{ width: 1100px; height: 380px; border: 3px solid var(--aqp-col); border-radius: 6px; overflow: hidden; }}
.og--pint .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--pint .og-words {{ display: flex; align-items: baseline; gap: 28px; }}
.og--pint .aqp-over {{ font-size: 16px; margin: 0 !important; }}
.og--pint h1 {{ font-size: 66px; line-height: 1; margin: 0 !important; white-space: nowrap; }}
.og--pint .og-lede {{ font-family: 'Brygada 1918', Georgia, serif; color: var(--aqp-text); font-size: 23px;
  line-height: 1.35; margin: 0; max-width: 1100px; }}

/* the door marked E — THE DOOR beside the name, lifted off the page whole: the
   grey woods, the shut door with the light round its edges and under it, and
   the E it throws on the leaves. A room you have to know the address of, so
   this card shows only what anybody standing outside would see. */
.og--wooddoor {{ flex-direction: row; align-items: center; gap: 30px; padding: 40px 46px; }}
.og--wooddoor .og-words {{ flex: 0 0 440px; }}
.og--wooddoor .og-room {{ flex: 0 0 640px; }}
.og--wooddoor .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--wooddoor .wd-over {{ font-size: 17px; margin: 0 0 8px !important; }}
.og--wooddoor h1 {{ font-size: 58px; line-height: 1.04; margin: 0 0 16px !important; }}
.og--wooddoor .og-lede {{ font-family: 'Hanken Grotesk', sans-serif; color: var(--wd-text); font-size: 24px;
  line-height: 1.4; margin: 0; }}

/* behind the door marked E — THE LIGHTS across the top, lifted off the page
   whole, out of focus the way they are from under a blanket, and the name and
   the first line under them. No record: what is on the turntable is whoever
   is in there's business. */
.og--snug {{ gap: 0; padding: 0 0 34px; justify-content: flex-start; }}
.og--snug .og-glow {{ width: {W}px; height: 270px; overflow: hidden; }}
.og--snug .og-glow svg {{ display: block; width: 100%; height: 100%; }}
.og--snug .og-words {{ padding: 4px 70px 0; text-align: center; }}
.og--snug .snug-over {{ font-size: 18px; margin: 0 0 8px !important; }}
.og--snug h1 {{ font-size: 70px; line-height: 1.08; margin: 0 0 14px !important; }}
.og--snug .og-lede {{ font-family: 'Figtree', sans-serif; color: var(--snug-text); font-size: 30px;
  line-height: 1.4; margin: 0 auto; max-width: 900px; }}

/* the run — THE FIELD beside the name, lifted off the page whole, in a dog's
   colours: the porch, the trees, the clouds' shadows on the grass and the
   blue ball. NO DOGS: which dogs are out changes whenever somebody is
   adopted, and a card is a picture that would go on showing a dog who has
   gone home. */
.og--dogrun {{ flex-direction: row; align-items: center; gap: 34px; padding: 40px 50px; }}
.og--dogrun .og-words {{ flex: 0 0 380px; }}
.og--dogrun .og-room {{ position: relative; flex: 0 0 690px; border: 3px solid var(--run-ink); border-radius: 10px; overflow: hidden; }}
.og--dogrun .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--dogrun .og-room .run-field__front {{ position: absolute; inset: 0; height: 100%; }}
.og--dogrun .run-over {{ font-size: 16px; margin: 0 0 6px !important; }}
.og--dogrun h1 {{ font-size: 92px; line-height: .95; margin: 0 0 14px !important; }}
.og--dogrun .og-lede {{ font-family: 'Mukta', sans-serif; color: var(--run-ink); font-size: 26px; line-height: 1.35; margin: 0; }}

/* truckin' food court — THE COURT beside the name, lifted off the page whole:
   the five trucks with their awnings out and the stripes of light under each,
   from a table under the porch roof. */
.og--truckstop {{ flex-direction: column; align-items: flex-start; gap: 10px; padding: 30px 56px; }}
.og--truckstop .og-court {{ width: 1088px; border: 3px solid var(--tks-ink); border-radius: 6px; overflow: hidden; }}
.og--truckstop .og-court svg {{ display: block; width: 100%; height: auto; }}
.og--truckstop .tks-over {{ font-size: 15px; margin: 4px 0 0 !important; }}
.og--truckstop h1 {{ font-size: 60px; line-height: 1; margin: 0 !important; }}
.og--truckstop .og-lede {{ font-family: 'Familjen Grotesk', sans-serif; color: var(--tks-ink); font-size: 22px; line-height: 1.3; margin: 0; max-width: 1080px; }}

/* the green — THE VIEW FROM THE PORCH beside the name, lifted off the page
   whole, still dripping, and nothing in it casting a shadow. */
.og--greenspace {{ flex-direction: row; align-items: center; gap: 34px; padding: 40px 50px; }}
.og--greenspace .og-words {{ flex: 0 0 370px; }}
.og--greenspace .og-room {{ flex: 0 0 700px; border: 3px solid var(--grn-ink); border-top: 5px solid var(--grn-sheen); border-radius: 8px; overflow: hidden; }}
.og--greenspace .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--greenspace .grn-over {{ font-size: 16px; margin: 0 0 6px !important; }}
.og--greenspace h1 {{ font-size: 92px; line-height: .95; margin: 0 0 14px !important; }}
.og--greenspace .og-lede {{ font-family: 'Alegreya', serif; color: var(--grn-ink); font-size: 27px; line-height: 1.32; margin: 0; }}

/* the pile — THE PILE beside the name, lifted off the page whole: the heap,
   the den roofed in bubble wrap with its rings of light, and paint on
   everything. The dripping face sets the name and nothing else, here too. */
.og--junkpile {{ flex-direction: row; align-items: center; gap: 30px; padding: 40px 46px; }}
.og--junkpile .og-words {{ flex: 0 0 380px; }}
.og--junkpile .og-room {{ flex: 0 0 700px; border: 3px solid var(--pil-ink); border-top: 12px solid var(--pil-tape); border-radius: 6px; overflow: hidden; }}
.og--junkpile .og-room svg {{ display: block; width: 100%; height: auto; }}
.og--junkpile .pil-over {{ font-size: 16px; margin: 0 0 6px !important; }}
.og--junkpile h1 {{ font-size: 104px; line-height: .95; margin: 0 0 14px !important; }}
.og--junkpile .og-lede {{ font-family: 'Shantell Sans', sans-serif; color: var(--pil-ink); font-size: 24px; line-height: 1.38; margin: 0; }}

/* count me in — THE LANDING, straight on: the header, and the flight with the lift
   on its rail lifted off the page whole. The card shows no step number, because
   the stair's number changes with every step and a card is a picture that would
   go on showing an old one; the wall carries the name instead. */
.og--stair {{ width: 100%; flex-direction: row; align-items: center; gap: 44px; padding: 0 60px; }}
.og--stair .og-words {{ flex: 0 0 540px; margin: 0 !important; }}
.og--stair .cmi-head {{ margin: 0 !important; }}
.og--stair .cmi-head p {{ margin: 0 !important; font-size: 19px; }}
.og--stair h1 {{ font-size: 88px; margin: 12px 0 12px !important; }}
.og--stair .og-lede {{ font-family: 'Hind', sans-serif; color: var(--cmi-ink);
  font-size: 27px; line-height: 1.35; margin: 24px 0 0 !important; }}
.og--stair .cmi-art {{ flex: 1 1 auto; }}

/* rescue a cat — THE DARK, and the header lifted whole: the name, and the drawing
   of two eyes shining back from under a parked car in the torch's pool. No cat
   off the shelter: those are named by the people who rescued them, and a name
   somebody gave a cat for a week is not ours to put in a timeline. */
.og--cats {{ width: 100%; flex-direction: column; align-items: flex-start; justify-content: center; padding: 0 70px; }}
.og--cats .rac-head {{ margin: 0 !important; width: 100%; display: grid;
  grid-template-columns: 560px 1fr; column-gap: 40px; align-items: center; }}
.og--cats .rac-head > p, .og--cats .rac-head > h1 {{ grid-column: 1; }}
.og--cats .rac-head p:not(.og-lede) {{ margin: 0 !important; font-size: 19px; }}
.og--cats h1 {{ font-size: 84px; margin: 12px 0 12px !important; }}
.og--cats .rac-sign {{ grid-column: 2; grid-row: 1 / span 4; margin: 0 !important; max-width: none; }}
.og--cats .og-lede {{ font-family: 'PT Sans', sans-serif; color: var(--rac-text);
  font-size: 27px; line-height: 1.4; margin: 26px 0 0 !important; max-width: 560px; }}

/* rescue a dog — THE PARK AFTER SNOW: the header lifted whole, with the bench, its
   blue shadow and the prints leading to the dog under it. No dog off the kennels:
   their names were given by the people who rescued them. */
.og--dogs {{ width: 100%; flex-direction: column; align-items: flex-start; justify-content: center; padding: 0 70px; }}
.og--dogs .rad-head {{ margin: 0 !important; width: 100%; display: grid;
  grid-template-columns: 560px 1fr; column-gap: 40px; align-items: center; }}
.og--dogs .rad-head > p, .og--dogs .rad-head > h1 {{ grid-column: 1; }}
.og--dogs .rad-head p:not(.og-lede) {{ margin: 0 !important; font-size: 19px; }}
.og--dogs h1 {{ font-size: 84px; margin: 12px 0 12px !important; }}
.og--dogs .rad-sign {{ grid-column: 2; grid-row: 1 / span 4; margin: 0 !important; max-width: none; }}
.og--dogs .og-lede {{ font-family: 'Open Sans', sans-serif; color: var(--rad-ink);
  font-size: 26px; line-height: 1.4; margin: 24px 0 0 !important; max-width: 560px; }}

/* the brass tacks board — THE COPPER WALL: the header lifted whole, brass plates
   tacked to green, and no post off the board, whose words are the moderators'. */
.og--brasstacks-room {{ width: 100%; flex-direction: column; align-items: flex-start; justify-content: center; padding: 0 64px; }}
.og--brasstacks-room .btb-head {{ margin: 0 !important; width: 100%; display: grid;
  grid-template-columns: 560px 1fr; column-gap: 40px; align-items: center; }}
.og--brasstacks-room .btb-head > p, .og--brasstacks-room .btb-head > h1 {{ grid-column: 1; }}
.og--brasstacks-room .btb-head p:not(.og-lede) {{ margin: 0 !important; font-size: 18px; }}
.og--brasstacks-room h1 {{ font-size: 76px; margin: 12px 0 12px !important; }}
.og--brasstacks-room .btb-sign {{ grid-column: 2; grid-row: 1 / span 4; margin: 0 !important; max-width: none; }}
.og--brasstacks-room .og-lede {{ font-family: 'Merriweather', serif; color: var(--btb-text);
  font-size: 23px; line-height: 1.45; margin: 22px 0 0 !important; max-width: 560px; }}

/* rescue small animals — UNDER THE FLOORBOARDS: the header lifted whole, the dark
   boards with daylight through the cracks, the strips of it on the dust, and a
   mouse standing in one. No animal off the hutches: their names were given by
   the people who rescued them. */
.og--smalls {{ width: 100%; flex-direction: column; align-items: flex-start; justify-content: center; padding: 0 64px; }}
.og--smalls .rsa-head {{ margin: 0 !important; width: 100%; display: grid;
  grid-template-columns: 560px 1fr; column-gap: 40px; align-items: center; }}
.og--smalls .rsa-head > p, .og--smalls .rsa-head > h1 {{ grid-column: 1; }}
.og--smalls .rsa-head p:not(.og-lede) {{ margin: 0 !important; font-size: 18px; }}
.og--smalls h1 {{ font-size: 72px; margin: 12px 0 12px !important; }}
.og--smalls .rsa-sign {{ grid-column: 2; grid-row: 1 / span 4; margin: 0 !important; max-width: none; }}
.og--smalls .og-lede {{ font-family: 'Balsamiq Sans', sans-serif; color: var(--rsa-text);
  font-size: 25px; line-height: 1.4; margin: 22px 0 0 !important; max-width: 560px; }}

/* now playing — THE SHEET ON ITS DRUM, and the only card on the street printed in
   two inks with nothing in black. The column's painted iron runs down both sides
   and off the foot of the card, which is where the pavement is; the header, the
   over-line and the two screens' ornament are the page's own, lifted rather than
   typed, so the card cannot bill something the poster does not. The fringe on
   the title is the page's own misregistration. */
.og--nowplaying {{ width: 100%; padding: 70px 96px 0; justify-content: flex-start; }}
.og--nowplaying .np-column {{ margin: 0 !important; max-width: none; flex: 1 1 auto; min-height: 0; padding: 22px 16px 0; }}
.og--nowplaying .np-column::before {{ top: -30px; height: 36px; }}
.og--nowplaying .np-sheet {{ height: 100%; margin: 0 !important; padding: 34px 50px 30px; }}
.og--nowplaying .np-head {{ grid-template-columns: 1fr 330px; gap: 8px 40px; margin: 0 !important; }}
.og--nowplaying .np-head p {{ margin: 0 !important; font-size: 16px; }}
.og--nowplaying h1 {{ font-size: 104px; margin: 12px 0 14px !important; }}
.og--nowplaying .og-lede {{ font-family: 'Instrument Sans', sans-serif; color: var(--np-both);
  font-size: 27px; line-height: 1.4; max-width: 900px; margin: 22px 0 0 !important; }}

/* the map — A CORNER OF THE MODEL, LIFTED OFF THE PAGE. The mat and its grid
   come from the room's own body rule, and the piece of street on the right is
   the page's own generated lots -- the first few, with the rooms behind them
   left off -- so the card cannot letter a shopfront the model has not got, or
   stand them in another order. White card and nothing painted, the room's one
   argument, and the only yellow is the flag. */
.og--map {{ width: 100%; flex-direction: row; align-items: center; gap: 44px; padding: 0 0 0 64px; }}
.og--map .og-words {{ flex: 1 1 0; min-width: 0; }}
.og--map .og-over {{ margin: 0 !important; font-family: 'Albert Sans', sans-serif; font-weight: 700;
  font-size: 18px; letter-spacing: 2.6px; text-transform: uppercase; color: var(--mm-dim); }}
.og--map h1 {{ font-size: 120px; margin: 8px 0 0 !important; }}
.og--map .og-sub {{ margin: 12px 0 0 !important; font-family: 'Albert Sans', sans-serif; font-size: 28px;
  line-height: 1.3; color: var(--mm-print); }}
.og--map .og-lede {{ margin: 18px 0 0 !important; font-family: 'Albert Sans', sans-serif; font-size: 21px;
  line-height: 1.45; color: var(--mm-dim); }}
.og--map .og-corner {{ flex: 0 0 470px; align-self: stretch; margin: 0 !important; padding: 40px 26px 0 18px !important;
  box-shadow: -12px 0 0 rgba(12, 36, 28, .5) !important; }}
.og--map .og-corner .mm-lots {{ --mm-lane: 50px; row-gap: 22px; }}
.og--map .og-corner .mm-shop, .og--map .og-corner .mm-table, .og--map .og-corner .mm-notice {{ width: 100%; }}
.og--map .og-corner .mm-name {{ font-size: 16px; }}
.og--map .og-corner .mm-lot--furniture {{ flex-direction: column; flex-wrap: nowrap; }}

/* the collection collection — THE GALLERY FROM THE DOORWAY, DARK, WITH A LAMP
   ONLY WHERE THERE IS SOMETHING TO LIGHT. The drawing is LIFTED whole out of the
   page, the table's rule and the bed's, because make-collection.py draws it from
   the data -- a lamp is lit only over a cabinet with something in it -- and a
   copy here would be the one drawing that could show a light over an empty
   cabinet. The line under the name is lifted too, and so is the sentence that
   says what the drawing shows, which is where the card's alt comes from. */
.og--collection {{ width: 100%; padding: 36px 60px 0; gap: 6px; justify-content: flex-start; }}
.og--collection .og-over {{ margin: 0 !important; font-family: 'Hanken Grotesk', sans-serif; font-weight: 700;
  font-size: 18px; letter-spacing: 2.4px; text-transform: uppercase; color: var(--cc-dust); }}
.og--collection h1 {{ font-size: 84px; margin: 0 !important; }}
.og--collection .og-sub {{ margin: 0 !important; font-family: 'Hanken Grotesk', sans-serif; font-size: 28px;
  line-height: 1.25; color: var(--cc-bone); }}
.og--collection .og-sub b {{ font-weight: 700; color: var(--cc-brass); }}
.og--collection .og-lede {{ font-family: 'Hanken Grotesk', sans-serif; color: var(--cc-dust);
  max-width: 1040px; font-size: 22px; line-height: 1.4; margin: 4px 0 0 !important; }}
.og--collection .og-gallery {{ margin: auto 0 0 !important; line-height: 0; }}
.og--collection .og-gallery svg {{ display: block; width: auto; height: 280px; margin: 0 auto; }}

/* dead tired society — THE DOORWAY, AND NOTHING ON THE CARD STANDS IN ITS LIGHT.
   The drawing is LIFTED whole out of the page, the bed's rule and the shaft's,
   because a second copy of a drawing goes stale in one of the two places it
   lives. It runs along the foot of the card and the words sit above it, on the
   room's own dark, so the one rule the room has about colour -- no word is ever
   set in the light -- holds on the only surface most people will see. No foot
   line: every inch of the lower half is the room. */
.og--dead-tired {{ width: 100%; padding: 44px 60px 0; gap: 10px; justify-content: flex-start; }}
.og--dead-tired .og-over {{ margin: 0 !important; font-size: 18px; letter-spacing: 2.4px;
  text-transform: uppercase; color: var(--dts-dim); }}
.og--dead-tired h1 {{ font-size: 92px; margin: 0 !important; }}
.og--dead-tired .og-est {{ margin: 0 !important; font-family: 'Sorts Mill Goudy', serif;
  font-size: 30px; line-height: 1.2; color: var(--dts-dim); }}
.og--dead-tired .og-lede {{ font-family: 'Lexend', sans-serif; color: var(--dts-text);
  max-width: 1000px; font-size: 23px; line-height: 1.42; margin: 6px 0 0 !important; }}
.og--dead-tired .og-doorway {{ margin: auto -60px 0 !important; line-height: 0; }}
.og--dead-tired .og-doorway svg {{ display: block; width: 100%; height: auto; }}

/* looming rocks — THE TWO FACES WITH THE STAGE BETWEEN THEM, LIT FROM THE
   GROUND UP. The card is mostly rock on purpose: this room's whole claim is
   vertical scale and a thing you cannot see the top of, so the drawing takes
   the bottom half of the box and is cut off by the edge rather than sitting in
   it. The lichen is the only bright colour and the lamps are the only violet,
   which is the room's own division. */
.og--looming {{ width: 100%; padding: 42px 60px 0; gap: 13px;
  justify-content: flex-start; }}
.og--looming .og-over {{ margin: 0 !important; font-size: 19px; letter-spacing: 2.2px;
  text-transform: uppercase; color: #ABA196; }}
.og--looming h1 {{ font-size: 60px; line-height: 1.02; margin: 0 !important; }}
.og--looming .og-sub {{ margin: 0 !important; font-family: 'Archivo', sans-serif;
  font-size: 23px; line-height: 1.28; color: #4FD8C8; max-width: 900px; }}
.og--looming .og-lede {{ font-family: 'Archivo', sans-serif; color: #ABA196; max-width: 880px;
  font-size: 20px; line-height: 1.4; margin: 0 !important; }}
.og--looming .og-cliffs {{ margin: auto -60px 0 !important; }}
.og--looming .og-cliffs svg {{ display: block; width: 100%; height: 168px; }}

/* yurt — the tent at night: fairy lights across the top, the smoke hole, and
   Helen's italic serif on her own canvas. IT KEEPS THE AMBIENT LAYER THAT SITS
   BEHIND ITS HEADLINE, and it keeps it for the reason the pony's lost its: the ember
   crown makes a #31231A ground and every ink on this card is measured against
   that in check-contrast.py, so the glow is margin rather than nerve. */
.og--yurt {{ width: 100%; padding: 30px 60px 44px; gap: 22px; }}
.og--yurt .lights {{ padding: 0 40px; }}
.og--yurt .lights span {{ width: 10px; height: 10px; }}
.og--yurt .og-head {{ display: flex; align-items: center; gap: 34px; }}
.og--yurt .crown {{ flex: 0 0 auto; width: 176px; margin: 0; }}
.og--yurt h1 {{ font-size: 104px; margin: 0 !important; }}
.og--reading {{ width: 100%; padding: 36px 60px 40px; gap: 18px; }}
.og--reading .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--reading .rdr-scene {{ flex: 0 0 auto; width: 460px; margin: 0; }}
.og--reading .og-words {{ display: flex; flex-direction: column; gap: 14px; }}
.og--reading .rdr-eyebrow {{ margin: 0; }}
.og--reading h1 {{ font-size: 84px; margin: 0 !important; }}
.og--reading .og-lede {{ font-size: 27px; }}
/* the music room — the reading room's card one door along: the night window
   scene lifted off the page, the eyebrow, the name and the lede beside it, in
   §114's inks on its claret. The foot says what the room is for. */
.og--music {{ width: 100%; padding: 36px 60px 40px; gap: 18px; }}
.og--music .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--music .mus-scene {{ flex: 0 0 auto; width: 460px; margin: 0; }}
.og--music .og-words {{ display: flex; flex-direction: column; gap: 14px; }}
.og--music .mus-eyebrow {{ margin: 0; }}
.og--music h1 {{ font-size: 84px; margin: 0 !important; }}
.og--music .og-lede {{ font-size: 27px; }}
/* the cinema — the music room's card two doors along: the picture palace
   lifted off the page, house lights down, the eyebrow, the name and the lede
   beside it, in §114's inks on its claret, and the film strip from the top of
   the room along the foot. */
.og--cinema {{ width: 100%; padding: 36px 60px 30px; gap: 18px; }}
.og--cinema .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--cinema .cin-scene {{ flex: 0 0 auto; width: 470px; margin: 0; }}
.og--cinema .og-words {{ display: flex; flex-direction: column; gap: 14px; }}
.og--cinema .cin-eyebrow {{ margin: 0; }}
.og--cinema h1 {{ font-size: 92px; margin: 0 !important; }}
.og--cinema .og-lede {{ font-size: 26px; }}
.og--cinema .cin-strip {{ margin: 0; height: 30px; }}
.og--myths {{ width: 100%; padding: 40px 60px; }}
.og--myths .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--myths .myth-scene {{ flex: 0 0 auto; width: 480px; margin: 0; }}
.og--myths .og-words {{ display: flex; flex-direction: column; gap: 14px; }}
.og--myths .myth-eyebrow {{ margin: 0; }}
.og--myths h1 {{ font-size: 80px; margin: 0 !important; }}
.og--myths .og-lede {{ font-size: 25px; }}
.og--hollow {{ width: 100%; padding: 40px 60px; }}
.og--hollow .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--hollow .hollow-scene {{ flex: 0 0 auto; width: 500px; margin: 0; }}
.og--hollow .og-words {{ display: flex; flex-direction: column; gap: 14px; }}
.og--hollow .hollow-eyebrow {{ margin: 0; }}
.og--hollow h1 {{ font-size: 78px; margin: 0 !important; }}
.og--hollow .og-lede {{ font-size: 25px; color: var(--gwh-ink-2); }}
.og--pod {{ width: 100%; padding: 40px 60px; }}
.og--pod .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--pod .ppd-lamp {{ flex: 0 0 auto; width: 500px; margin: 0; }}
.og--pod .og-words {{ display: flex; flex-direction: column; gap: 14px; }}
.og--pod .ppd-eyebrow {{ margin: 0; }}
.og--pod h1 {{ font-size: 76px; margin: 0 !important; }}
.og--lgh {{ width: 100%; padding: 34px 70px; }}
.og--lgh .og-head {{ display: flex; align-items: center; gap: 56px; }}
.og--lgh .lgh-glass {{ flex: 0 0 auto; width: 400px; margin: 0; }}
.og--lgh .og-words {{ display: flex; flex-direction: column; gap: 10px; }}
.og--lgh .lgh-eyebrow {{ margin: 0; }}
.og--lgh h1 {{ font-size: 84px; margin: 0 !important; }}
.og--lgh .lgh-mirror {{ margin: 0; font-size: 40px; }}
.og--lgh .og-lede {{ font-size: 26px; color: var(--lgh-ink-2); }}
.og--rvd {{ width: 100%; padding: 40px 60px; }}
.og--rvd .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--rvd .rvd-vale {{ flex: 0 0 auto; width: 540px; margin: 0; }}
.og--rvd .og-words {{ display: flex; flex-direction: column; gap: 12px; }}
.og--rvd .rvd-eyebrow {{ margin: 0; font-size: 17px; }}
.og--rvd h1 {{ font-size: 82px; margin: 0 !important; }}
.og--rvd .og-lede {{ font-size: 25px; line-height: 1.4; color: var(--rvd-ink); }}
.og--mdw {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; }}
.og--mdw .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--mdw .mdw__stage {{ flex: 0 0 auto; width: 540px; margin: 0; }}
.og--mdw .og-words {{ display: flex; flex-direction: column; gap: 12px; text-align: left; }}
.og--mdw .mdw-eyebrow {{ margin: 0; font-size: 17px; }}
.og--mdw h1 {{ font-size: 70px; margin: 0 !important; }}
.og--mdw .og-lede {{ font-size: 23px; line-height: 1.4; }}
.og--stw {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; }}
.og--stw .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--stw .stw__sky {{ flex: 0 0 auto; width: 440px; margin: 0; }}
.og--stw .og-words {{ display: flex; flex-direction: column; gap: 12px; text-align: left; }}
.og--stw .stw-eyebrow {{ margin: 0; font-size: 17px; }}
.og--stw h1 {{ font-size: 84px; margin: 0 !important; }}
.og--stw .og-lede {{ font-size: 23px; line-height: 1.4; }}
.og--csg {{ width: 100%; max-width: none; margin: 0; padding: 30px 60px; display: flex; flex-direction: column; gap: 12px; }}
.og--csg .csg-art {{ width: 100%; height: 318px; }}
.og--csg .csg-eyebrow {{ margin: 0; font-size: 17px; }}
.og--csg h1 {{ font-size: 76px; margin: 0 !important; }}
.og--csg .og-lede {{ font-size: 21px; line-height: 1.35; margin: 0; }}
.og--hzc {{ width: 100%; max-width: none; margin: 0; padding: 30px 60px; display: flex; flex-direction: column; gap: 12px; }}
.og--hzc .hzc-art {{ width: 100%; height: 330px; }}
.og--hzc .hzc-eyebrow {{ margin: 0; font-size: 17px; }}
.og--hzc h1 {{ font-size: 80px; margin: 0 !important; }}
.og--hzc .og-lede {{ font-size: 21px; line-height: 1.35; margin: 0; }}
.og--cla {{ width: 100%; max-width: none; margin: 0; padding: 34px 60px; display: flex; flex-direction: column; gap: 13px; }}
.og--cla .cla-art {{ width: 100%; height: 322px; }}
.og--cla .cla-eyebrow {{ margin: 0; font-size: 17px; }}
.og--cla h1 {{ font-size: 78px; margin: 0 !important; }}
.og--cla .og-lede {{ font-size: 21px; line-height: 1.35; margin: 0; }}
.og--lhd {{ width: 100%; max-width: none; margin: 0; padding: 34px 60px; display: flex; flex-direction: column; gap: 13px; background: var(--lhd-night); color: var(--lhd-snow); }}
.og--lhd .lhd-art {{ width: 100%; height: 322px; }}
.og--lhd .lhd-eyebrow {{ margin: 0; font-size: 17px; color: var(--lhd-frost); }}
.og--lhd h1 {{ font-size: 76px; margin: 0 !important; color: var(--lhd-snow); }}
.og--lhd .og-lede {{ font-size: 21px; line-height: 1.35; margin: 0; }}
.og--spt {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; display: flex; flex-direction: column; gap: 20px; }}
.og--spt .spt-art {{ width: 100%; height: 230px; }}
.og--spt .spt-eyebrow {{ margin: 0; font-size: 17px; }}
.og--spt h1 {{ font-size: 84px; margin: 0 !important; }}
.og--spt .og-lede {{ font-size: 23px; line-height: 1.4; margin: 0; }}
.og--kld {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; }}
.og--kld .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--kld .og-kaleid {{ flex: 0 0 440px; width: 440px; height: 440px; margin: 0; }}
.og--kld .og-words {{ display: flex; flex-direction: column; gap: 12px; text-align: left; }}
.og--kld .kld-eyebrow {{ margin: 0; font-size: 17px; }}
.og--kld h1 {{ font-size: 70px; margin: 0 !important; }}
.og--kld .og-lede {{ font-size: 23px; line-height: 1.4; }}
.og--sgd {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; }}
.og--sgd .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--sgd .sgd-stage {{ flex: 0 0 auto; width: 540px; margin: 0; }}
.og--sgd .og-words {{ display: flex; flex-direction: column; gap: 12px; text-align: left; }}
.og--sgd .sgd-eyebrow {{ margin: 0; font-size: 17px; }}
.og--sgd h1 {{ font-size: 74px; margin: 0 !important; }}
.og--sgd .og-lede {{ font-size: 22px; line-height: 1.4; color: var(--sgd-ink); }}
.og--mnd {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; }}
.og--mnd .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--mnd .mnd-stage {{ flex: 0 0 auto; width: 540px; margin: 0; }}
.og--mnd .og-words {{ display: flex; flex-direction: column; gap: 12px; text-align: left; }}
.og--mnd .mnd-eyebrow {{ margin: 0; font-size: 17px; }}
.og--mnd h1 {{ font-size: 64px; margin: 0 !important; }}
.og--mnd .og-lede {{ font-size: 24px; line-height: 1.4; color: var(--mnd-ink); }}
.og--avl {{ width: 100%; max-width: none; margin: 0; padding: 40px 60px; }}
.og--avl .og-head {{ display: flex; align-items: center; gap: 48px; }}
.og--avl .avl-stage {{ flex: 0 0 auto; width: 540px; margin: 0; }}
.og--avl .og-words {{ display: flex; flex-direction: column; gap: 12px; text-align: left; }}
.og--avl .avl-eyebrow {{ margin: 0; font-size: 17px; }}
.og--avl h1 {{ font-size: 104px; margin: 0 !important; }}
.og--avl .og-lede {{ font-size: 24px; line-height: 1.4; color: var(--avl-ink); }}
.og--pod .og-lede {{ font-size: 24px; color: var(--ppd-ink-2); }}
.og--yurt .og-lede {{ font-family: 'Crimson Pro', serif; color: #C2AC91; max-width: 1000px; }}
.og--yurt .og-foot {{ font-family: 'Caveat', cursive; color: #A4907B;
  letter-spacing: 0; font-size: 30px; }}

/* arcade — the cabinet, sideways: the marquee bulbs along the top, the name in
   the room's pixel face, and Esmx standing beside it with a full mane. THE ONE
   CARD THAT IS MOSTLY A DRAWING, because this is the only room whose subject is
   a character rather than an argument, and a share card for a game that showed
   no one playing it would be a poster for the wrong thing. */
.og--arcade {{ flex-direction: row; align-items: center; gap: 44px; padding: 44px 58px; }}
.og--arcade .og-top {{ flex: 1 1 auto; display: flex; flex-direction: column; gap: 20px; min-width: 0; }}
.og--arcade .arc-eyebrow {{ font-size: 17px; line-height: 1.6; }}
.og--arcade h1 {{ font-size: 57px; line-height: 1.22; margin: 0 !important; }}
.og--arcade .og-lede {{ color: #B9C6D6; font-size: 27px; line-height: 1.42; max-width: 700px; }}
.og--arcade .og-foot {{ font-family: 'Press Start 2P', monospace; color: #4BF0C6;
  letter-spacing: 0; font-size: 14px; line-height: 1.7; }}
/* Esmx is absolutely positioned inside the playfield in the room. On a card
   there is no playfield, so the sprite goes back to being an ordinary picture. */
.og--arcade .sprite {{ position: static; transform: none; flex: 0 0 auto; width: 326px; }}
/* Sixteen bulbs at the room's size leave a 326px strip stranded in the middle
   of a 1200px card. The marquee is the full width of a cabinet, so it is the
   full width of this. */
.room-arcade .bulbs {{ gap: 30px; padding: 17px 16px; }}
.room-arcade .bulbs span {{ width: 15px; height: 15px; }}

/* latibulum — under the hill, and THE ONLY CARD IN THE SET MADE OF TWO GROUNDS:
   the earth at the top with the lamp pool on it, and a band of lit plaster
   along the foot carrying dark type. That inversion is the room's whole
   structure rather than a flourish on its card — it is the thing that keeps a
   warm brown burrow from being the Faery Yurt, whose card is cream on dark all
   the way down — so the card that left it out would be describing a different
   room. The lamp pool is the room's own gradient at its own strength; every ink
   on the earth here is measured against the #453620 it composites to, in
   check-contrast.py, which is why it stays on. */
.room-latibulum {{ background-image:
  radial-gradient(ellipse 820px 430px at 33% 36%, rgba(240,195,107,.16), transparent 72%); }}
.og--burrow {{ gap: 26px; padding: 46px 60px; }}
.og--burrow .eyebrow {{ font-size: 20px; letter-spacing: 3px; margin: 0 !important; }}
.og--burrow .og-head {{ display: flex; align-items: center; gap: 42px; }}
/* The round door is the room's one drawing and it is lifted from the page, the
   same way the campground's stream and the yurt's crown are. It is centred in
   its own column on the page; on a card it stands beside the name. */
.og--burrow .roundel {{ flex: 0 0 auto; width: 214px; margin: 0 !important; }}
.og--burrow h1 {{ font-size: 94px; line-height: 1; margin: 0 !important; }}
.og--burrow .og-lede {{ font-family: 'Nunito', sans-serif; color: #C9B99F; max-width: 1010px; }}
.og-plaster {{
  flex: 0 0 auto; height: 108px; display: flex; align-items: center;
  justify-content: space-between; gap: 30px; padding: 0 60px;
  background: linear-gradient(180deg, var(--plaster), var(--plaster-2));
  border-top: 3px solid #A8906C;
}}
.og-plaster b {{ font-family: 'Bree Serif', serif; font-weight: 400; font-size: 33px; color: var(--umber); }}
.og-plaster span {{ font-family: 'Nunito', sans-serif; font-size: 21px; color: var(--umber-2); letter-spacing: 1px; }}

/* jungle — THE ONLY CARD ON THIS STREET WITH A ROOF ON IT. The canopy is
   lifted whole from the page rather than redrawn, the same way the campground's
   stream and the burrow's round door are, so the card cannot come to disagree
   with the room about what is over your head. Under it the ground carries the
   room's own light shaft at the room's own strength -- the #232E1A every ink
   here is measured against in check-contrast.py -- and one leaf-shaped
   aperture, which is the shape every screen in the room is cut to. */
.room-jungle {{ background-image:
  linear-gradient(196deg, transparent 0, rgba(245,208,107,.10) 44px, rgba(245,208,107,.10) 78px, transparent 132px),
  radial-gradient(ellipse 900px 420px at 40% 0, rgba(245,208,107,.12), transparent 70%);
  background-position: 22% 0, 50% 0; background-repeat: no-repeat; }}
/* TOP-ALIGNED, and the only card here that is: the roof has to be at the top
   edge rather than centred with everything else, so this one lays out from the
   top and spaces itself. */
.og--jungle {{ gap: 26px; padding: 0 60px 44px; justify-content: flex-start; }}
/* The band carries NO ground of its own — the leaves are drawn straight onto
   the card, so there is no rectangle whose edge can show. And it is WIDER than
   the column rather than pulled sideways by margins: `width: 100%` resolves
   against the padding box, so a negative right margin moved nothing and left a
   visible step 60px in from the right edge of the card. */
.og--jungle .canopy-roof {{ height: 138px; width: calc(100% + 120px) !important; margin: 0 -60px !important; }}
.og--jungle .og-head {{ display: flex; align-items: center; gap: 46px; }}
.og--jungle .eyebrow {{ font-size: 19px; letter-spacing: 4px; margin: 0 !important; }}
.og--jungle h1 {{ font-size: 88px; line-height: 1; margin: 0 !important; }}
.og--jungle .og-lede {{ font-family: 'Cabin', sans-serif; color: #BFD6AC; max-width: 780px; }}
.og--jungle .og-aperture {{
  flex: 0 0 auto; width: 250px; aspect-ratio: 16 / 11;
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 12px;
  background: #041209; border-radius: 68px 8px 68px 8px;
  box-shadow: inset 0 0 0 2px rgba(87,160,92,.55), inset 0 0 70px rgba(0,0,0,.85);
}}
.og--jungle .og-aperture b {{
  font-family: 'Cabin', sans-serif; font-weight: 700; font-size: 21px;
  letter-spacing: 4px; color: var(--sun);
}}
.og--jungle .og-aperture i {{ width: 16px; height: 16px; border-radius: 50%; background: var(--heliconia); }}
.og--jungle .og-foot {{ font-family: 'Cabin', sans-serif; font-weight: 700; color: #57A05C; letter-spacing: 3px; }}

/* den — THE ONE CARD ON THIS STREET THAT IS MOSTLY CARPET. Its parent's card is
   a dark green field with a roof of leaves over the top and the light coming
   down; this one is a brown panelled wall with a slab of bright shag laid
   across the bottom of it and the type set DARK on that. Two cards for two
   rooms with the same name and the same colour: if they did not invert, the
   split that gave them separate cards would have bought nothing. The waterfall
   is lifted from the page, the way the campground's stream and the burrow's
   round door are. */
.room-den {{ background-image:
  radial-gradient(ellipse 620px 460px at 14% 74%, rgba(240,176,64,.14), transparent 70%),
  radial-gradient(ellipse 520px 380px at 90% 20%, rgba(242,112,90,.09), transparent 72%),
  repeating-linear-gradient(90deg, rgba(0,0,0,.20) 0 3px, transparent 3px 44px); }}
.og--den {{ gap: 24px; padding: 40px 60px 34px; justify-content: center; }}
.og--den .og-head {{ display: flex; align-items: center; gap: 40px; }}
.og--den .falls {{ flex: 0 0 auto; width: 176px; margin: 0 !important; }}
.og--den .eyebrow {{ font-size: 19px; letter-spacing: 4px; margin: 0 !important; }}
.og--den h1 {{ font-size: 96px; line-height: 1; margin: 0 !important; }}
.og--den .og-lede {{ font-family: 'Karla', sans-serif; color: #CBB392; max-width: 1010px; }}
/* A SIBLING OF .og RATHER THAN A CHILD OF IT, the same as the burrow's band of
   plaster — so it is already the full width of the card and wants no negative
   margins. The first version pulled it sideways anyway and it came out 1320
   wide hanging off both edges, which the fit check caught: `width: 100%` on a
   body-level element is already 1200. */
.og-shag {{
  flex: 0 0 auto; width: 100%;
  height: 132px; display: flex; align-items: center; justify-content: space-between;
  gap: 30px; padding: 0 60px;
  background-image:
    repeating-linear-gradient(64deg, rgba(0,0,0,.09) 0 3px, transparent 3px 7px),
    repeating-linear-gradient(-51deg, rgba(255,255,255,.07) 0 3px, transparent 3px 8px),
    linear-gradient(170deg, var(--shag), var(--shag-2));
  border-top: 10px solid var(--teak);
}}
.og-shag b {{ font-family: 'Ultra', serif; font-weight: 400; font-size: 31px; color: var(--cocoa); }}
.og-shag span {{ font-family: 'Karla', sans-serif; font-weight: 700; font-size: 21px; color: var(--cocoa-2); letter-spacing: 1px; }}

/* quill — THE SCREEN, where the arcade's own card is the cabinet from outside.
   Two cards for one room's machines have to differ from each other as well as
   from the foyer's, or the split that gave them their own cards has bought
   nothing. This one is the flat dark field with Esmx on it and loose quills
   drifting past. */
.og--quill {{ justify-content: space-between; padding: 52px 60px 56px; position: relative; z-index: 1; }}
.og--quill .og-top {{ flex: 0 0 auto; display: flex; flex-direction: column; gap: 18px; }}
.og--quill h1 {{ font-size: 62px; line-height: 1.2; margin: 0 !important; }}
.og--quill .og-lede {{ color: #B9C6D6; font-size: 26px; line-height: 1.42; max-width: 640px; }}
.og--quill .og-foot {{ font-family: 'Press Start 2P', monospace; color: #4BF0C6; letter-spacing: 0; font-size: 14px; }}
.game-quill .og-scene {{ position: absolute; inset: 0; pointer-events: none; z-index: 0; }}
.game-quill .sprite {{ position: absolute; left: 78%; top: 56%; width: 300px; }}
.game-quill .og-quill {{ position: absolute; width: 46px; transform: translate(-50%, -50%); }}
.game-quill .og {{ background: none; }}
.game-quill {{ background: var(--crt); background-image: repeating-linear-gradient(0deg, transparent 0 4px, rgba(255,255,255,.035) 4px 8px); }}

/* otter — the water, which no other card on this street has. Same cabinet,
   nothing behind the glass in common. */
.og--otter {{ justify-content: space-between; padding: 52px 60px 56px; position: relative; z-index: 1; }}
.og--otter .og-top {{ flex: 0 0 auto; display: flex; flex-direction: column; gap: 18px; }}
.og--otter h1 {{ font-size: 58px; line-height: 1.2; margin: 0 !important; }}
.og--otter .og-lede {{ color: #F0D6B4; font-size: 26px; line-height: 1.42; max-width: 660px; }}
.og--otter .og-foot {{ font-family: 'Press Start 2P', monospace; color: #7ABF5A; letter-spacing: 0; font-size: 14px; }}
.game-otter .og-scene {{ position: absolute; inset: 0; pointer-events: none; z-index: 0; }}
.game-otter .otter {{ position: absolute; left: 79%; top: 27%; width: 290px; }}
.game-otter .otter .pose[data-pose="float"] {{ visibility: visible; }}
.game-otter .og-waterline {{ position: absolute; left: 0; right: 0; top: 18%; height: 4px; background: #7ABF5A; opacity: .5; }}
.game-otter .og-frond {{ position: absolute; bottom: 0; width: 84px; transform: translateX(-50%); }}
.game-otter .og {{ background: none; }}
.game-otter {{ background-image: repeating-linear-gradient(0deg, transparent 0 4px, rgba(255,255,255,.035) 4px 8px), linear-gradient(180deg, var(--shoal) 0 44%, var(--bay) 100%); }}

/* pebble — THE ONLY PALE CARD ON THIS STREET. Every other one here is dark,
   because every other room is; this screen is a shore under overcast, so the
   card inverts and sets its type dark on light. Gold on a pale sky measures
   1.9 and was never an option, which is how the inversion got decided rather
   than chosen. */
.og--pebble {{ justify-content: space-between; padding: 52px 60px 56px; position: relative; z-index: 1; }}
.og--pebble .og-top {{ flex: 0 0 auto; display: flex; flex-direction: column; gap: 18px; }}
.og--pebble h1 {{ font-size: 50px; line-height: 1.24; color: #1E2833; text-shadow: none; margin: 0 !important; }}
.og--pebble .og-lede {{ color: #1E2833; font-size: 26px; line-height: 1.42; max-width: 660px; }}
.og--pebble .og-foot {{ font-family: 'Press Start 2P', monospace; color: #1E2833; letter-spacing: 0; font-size: 14px; }}
.game-pebble {{
  background-image:
    repeating-linear-gradient(0deg, transparent 0 4px, rgba(0,0,0,.05) 4px 8px),
    linear-gradient(180deg, var(--sky) 0 40%, var(--sea) 40% 52%, var(--shingle) 52% 100%);
}}
.game-pebble .og {{ background: none; }}
.game-pebble .og-scene {{ position: absolute; inset: 0; pointer-events: none; z-index: 0; }}
.game-pebble .peng {{ position: absolute; left: 78%; top: 88%; width: 190px; }}
.game-pebble .peng .pose[data-pose="stand"] {{ visibility: visible; }}
.game-pebble .og-nest {{ position: absolute; width: 230px; transform: translate(-50%, -100%); }}

/* mopery — A COLD CARD WITH WARM POINTS ON IT, which is the room's whole
   argument and the one thing this card must not soften. The candles are drawn
   here rather than lifted, because on the page they stand on a bookcase and on
   a card they run along the top of the frame; the spines ARE lifted, from the
   page's first shelf, so the card cannot show a book the library does not have.
   Everything glows for about twenty pixels and then stops. */
.og--mopery {{ gap: 26px; padding: 44px 60px 46px; }}
.og--mopery .og-candles {{ display: flex; gap: 30px; align-items: flex-end; height: 48px; }}
.og--mopery .og-candle {{ position: relative; width: 11px; height: 34px;
  background: linear-gradient(180deg, #D9C7A6, var(--mop-wax)); border-radius: 3px 3px 0 0; }}
.og--mopery .og-candle:nth-child(even) {{ height: 22px; }}
.og--mopery .og-candle::before {{ content: ""; position: absolute; left: 50%; bottom: 100%;
  width: 9px; height: 15px; margin-left: -4.5px; border-radius: 50% 50% 40% 40%;
  background: radial-gradient(circle at 50% 70%, #FFF1CE, var(--mop-flame) 55%, rgba(243,185,95,0) 100%); }}
.og--mopery .og-candle::after {{ content: ""; position: absolute; left: 50%; bottom: 100%;
  width: 78px; height: 78px; margin: 0 0 -26px -39px; border-radius: 50%;
  background: radial-gradient(circle, rgba(243,185,95,0.15), rgba(243,185,95,0) 70%); }}
.og--mopery .og-head {{ display: flex; align-items: flex-end; gap: 44px; }}
.og--mopery .mop-shelf {{ flex: 0 0 auto; margin: 0 !important; padding: 0 0 12px;
  gap: 6px; border-bottom: 9px solid var(--mop-shelf); }}
.og--mopery .mop-spine {{ font-size: 15px; padding: 14px 9px; pointer-events: none; }}
.og--mopery h1 {{ font-size: 92px; line-height: 0.98; margin: 0 !important; color: var(--mop-gilt); }}
.og--mopery .og-lede {{ font-family: 'Spectral', serif; color: var(--mop-bone); max-width: 640px; }}
.og--mopery .og-foot {{ font-family: 'Spectral', serif; color: var(--mop-dim); }}

/* oracle — THE ONLY CARD ON THIS STREET MADE OF PHOTOGRAPHS OF PAPER. Three of
   the plates, at the size a card can carry them, on a ground with no light
   source in it: the prints are the only warm thing in the room and they have to
   be the only warm thing on the card too, or the deck starts looking like the
   library it hangs off. The lettering is CUT rather than printed. */
.og--oracle {{ gap: 22px; padding: 44px 60px 46px; align-items: center; justify-content: center; }}
.og--oracle .og-fan {{ display: flex; gap: 18px; align-items: center; }}
.og--oracle .og-fan img {{ width: 176px; height: 220px; object-fit: cover; object-position: top center;
  background: #0B0A09; border: 1px solid var(--orc-edge); }}
.og--oracle h1 {{ font-family: 'Cinzel', serif; font-weight: 700; font-size: 78px;
  letter-spacing: 6px; text-transform: uppercase; color: var(--orc-cut);
  margin: 0 !important; text-align: center; }}
.og--oracle .og-ask {{ font-family: 'Cardo', serif; font-style: italic; font-size: 34px;
  color: var(--orc-red); margin: 0 !important; text-align: center; }}
.og--oracle .og-foot {{ font-family: 'Cinzel', serif; color: var(--orc-dim);
  letter-spacing: 3px; text-align: center; }}
.og--oracle .og-cutline {{ display: flex; align-items: center; gap: 14px; color: var(--orc-edge); }}
.og--oracle .og-cutline i {{ flex: 0 0 150px; height: 1px; background: currentColor; }}
/* Clipped rather than rotated, for the reason written beside .orc-cut-rule in
   love.css: a decorative rotate is indistinguishable from a tilt to the tool
   that guards the Gentle setting. */
.og--oracle .og-cutline b {{ width: 12px; height: 12px; background: var(--orc-brass);
  clip-path: polygon(50% 0, 100% 50%, 50% 100%, 0 50%); }}

/* doomscroll — TWO GROUNDS, LIKE THE BURROW'S, AND FOR THE OPPOSITE REASON.
   The burrow inverts because the room does. This one has a dark desk and a pale
   roll on it because that is the object: a sheet of newsprint lying on a table,
   curling at both ends, which is a thing you can see the edges of. The
   blackletter is the masthead and nothing else, here as in the room. */
.og--doom {{ padding: 26px 44px; justify-content: center; }}
.og--doom .og-roll {{ background: linear-gradient(90deg, var(--dsc-paper-2) 0, var(--dsc-paper) 5%,
  var(--dsc-paper) 95%, var(--dsc-paper-2) 100%); color: var(--dsc-ink);
  padding: 0; box-shadow: 0 20px 50px -26px #000; }}
.og--doom .og-curl {{ height: 20px; background: linear-gradient(180deg, var(--dsc-paper-2), var(--dsc-paper));
  border-bottom: 1px solid var(--dsc-rule); }}
.og--doom .og-curl--foot {{ background: linear-gradient(0deg, var(--dsc-paper-2), var(--dsc-paper));
  border-bottom: 0; border-top: 1px solid var(--dsc-rule); }}
.og--doom .og-body {{ padding: 20px 42px 24px; }}
.og--doom h1 {{ font-family: 'UnifrakturMaguntia', serif; font-size: 78px; line-height: 1;
  color: var(--dsc-ink); margin: 0 !important; text-align: center; }}
.og--doom .og-double {{ height: 0; border-top: 3px double var(--dsc-rule); margin: 12px 0 16px !important; }}
.og--doom .og-story {{ margin: 0 0 14px !important; }}
.og--doom .og-story:last-child {{ margin: 0 !important; }}
.og--doom .og-when {{ font-family: 'Vollkorn', serif; font-size: 17px; letter-spacing: 3px;
  text-transform: uppercase; color: var(--dsc-red); margin: 0 0 3px !important; }}
.og--doom .og-hed {{ font-family: 'Vollkorn', serif; font-weight: 600; font-size: 33px;
  line-height: 1.1; color: var(--dsc-ink); margin: 0 !important; }}
.og--doom .og-foot {{ font-family: 'Vollkorn', serif; color: var(--dsc-paper);
  text-align: center; padding-top: 14px; }}

/* plain — the four pages with a job rather than a vibe. Quiet, but pinned to
   the frame at both ends rather than floating in the middle of it: an empty
   card reads as unfinished, which is a different thing from restrained. */
.og--plain {{ justify-content: space-between; padding: 54px 60px 58px; }}
.og--plain .og-top {{ display: flex; flex-direction: column; gap: 16px; }}
.og--plain .og-bottom {{ display: flex; flex-direction: column; gap: 24px; }}
.og--plain h1 {{ font-size: 88px; margin: 0 !important; }}
.og--plain .og-kicker {{ font-family: 'Bungee', sans-serif; font-size: 20px;
  letter-spacing: 3px; color: #00D4FF; margin: 0 !important; }}
.og--plain .og-lede {{ color: #c8bfe0; max-width: 1000px; }}
.og--plain .og-rule {{ width: 210px; height: 9px; background: #FF2D95; }}

/* guild -- a docket, not a picture. THE ONE TIDY CARD: no gradient, no shadow,
   no rounded corner, nothing rotated, and a stamp pressed square. Everything
   else on this street that is made of paper is paper somebody CUT UP; this is
   paper somebody filed. */
.og--guild {{ justify-content: flex-start; gap: 0; padding: 0; }}
.og--guild .og-sheet {{ flex: 1 1 auto; min-height: 0; display: flex; flex-direction: column;
  justify-content: space-between; padding: 34px 58px 30px;
  border-top: 14px solid var(--gu-ink); }}
/* The docket, the name and the lede sit together at the head; the ruled
   classes and the stamp fall to the foot. A form is not centred. */
.og--guild .og-head {{ display: flex; flex-direction: column; }}
.og--guild .og-docket {{ display: flex; gap: 46px; font-family: 'Public Sans', sans-serif;
  font-size: 17px; letter-spacing: 3px; text-transform: uppercase;
  color: var(--gu-ink-2); margin: 0 0 12px !important; }}
.og--guild h1 {{ font-family: 'Rye', serif; font-weight: 400; font-size: 58px;
  line-height: 1.04; color: var(--gu-ink); margin: 0 !important;
  border-bottom: 4px solid var(--gu-ink); padding-bottom: 14px; }}
.og--guild .og-lede {{ color: var(--gu-ink-2); font-size: 25px; line-height: 1.36;
  margin: 16px 0 0 !important; max-width: 940px; }}
.og--guild .og-grid {{ margin: 18px 0 0 !important; border-top: 2px solid var(--gu-rule); }}
.og--guild .og-row {{ display: flex; align-items: baseline; gap: 20px;
  padding: 7px 0; border-bottom: 1px solid var(--gu-rule); margin: 0 !important; }}
.og--guild .og-cl {{ font-family: 'Rye', serif; font-size: 24px; color: var(--gu-file);
  width: 62px; margin: 0 !important; }}
.og--guild .og-cw {{ font-family: 'Public Sans', sans-serif; font-size: 19px;
  letter-spacing: 2px; text-transform: uppercase; color: var(--gu-ink); margin: 0 !important; }}
.og--guild .og-stampwrap {{ display: flex; justify-content: space-between;
  align-items: flex-end; margin: 18px 0 0 !important; }}
.og--guild .og-foot {{ font-family: 'Public Sans', sans-serif; color: var(--gu-ink-2);
  margin: 0 !important; }}
.og--guild .og-stamp {{ font-family: 'Public Sans', sans-serif; font-weight: 700;
  font-size: 22px; letter-spacing: 6px; color: var(--gu-stamp);
  border: 5px double var(--gu-stamp); padding: 6px 17px; margin: 0 !important; }}

/* feed -- AN OBJECT STANDING ON A FLOOR, which is the one thing this card has
   to be. The guild's card is a sheet and the guild's room is a sheet; this
   room's whole separation from it is that a board is a MACHINE with a light
   inside it, standing in a dark hall on two legs and casting a shadow. A card
   that drew this as a panel on a page would have thrown away the only thing
   keeping the two rooms apart, in the asset nobody reviews. So: a pool of its
   own light on the floor under it, a hairline seam across the middle of every
   row, and legs. */
.og--feed {{ flex-direction: row; align-items: center; gap: 46px; padding: 46px 54px;
  background:
    radial-gradient(90% 55% at 66% 78%, rgba(239,234,224,.07), rgba(239,234,224,0) 72%),
    var(--fd-hall); }}
.og--feed .og-fdtext {{ flex: 0 1 430px; min-width: 0; }}
.og--feed .og-kicker {{ font-family: 'Space Mono', monospace; font-size: 16px;
  letter-spacing: 6px; text-transform: uppercase; color: var(--fd-dim);
  margin: 0 0 18px !important; }}
.og--feed h1 {{ font-family: 'Michroma', sans-serif; font-weight: 400; font-size: 46px;
  line-height: 1.14; letter-spacing: 1px; text-transform: uppercase;
  color: var(--fd-lamp); margin: 0 !important; }}
.og--feed .og-lede {{ font-size: 21px; line-height: 1.44; color: var(--fd-dim);
  margin: 20px 0 0 !important; }}
.og--feed .og-foot {{ font-family: 'Space Mono', monospace; font-size: 17px;
  letter-spacing: 2px; color: var(--fd-signal); margin: 22px 0 0 !important; }}
/* The machine. Two legs on a ::after, so it stands rather than floats. */
.og--feed .og-fdboard {{ position: relative; flex: 1 1 auto; min-width: 0;
  background: var(--fd-enamel); border: 3px solid var(--fd-girder); border-radius: 4px;
  padding: 20px 22px 18px;
  box-shadow: 0 0 46px rgba(239,234,224,.07), 0 18px 0 -10px rgba(4,7,10,.9); }}
.og--feed .og-fdboard::after {{ content: ""; position: absolute; left: 14%; right: 14%;
  bottom: -30px; height: 30px;
  border-left: 10px solid var(--fd-girder); border-right: 10px solid var(--fd-girder); }}
.og--feed .og-fdname {{ font-family: 'Michroma', sans-serif; font-size: 17px;
  letter-spacing: 5px; text-transform: uppercase; color: var(--fd-lamp);
  border-bottom: 2px solid var(--fd-girder); padding-bottom: 13px;
  margin: 0 0 13px !important; }}
.og--feed .og-fdrow {{ position: relative; overflow: hidden; display: flex;
  align-items: baseline; gap: 20px; background: var(--fd-flap); border-radius: 2px;
  padding: 11px 15px 22px; margin: 0 0 5px !important;
  box-shadow: 0 2px 0 rgba(4,7,10,.9); }}
.og--feed .og-fdcell {{ font-family: 'Space Mono', monospace; font-weight: 700;
  font-size: 16px; letter-spacing: 1px; text-transform: uppercase;
  color: var(--fd-amber); width: 130px; flex: 0 0 auto; margin: 0 !important; }}
.og--feed .og-fddest {{ font-family: 'Space Mono', monospace; font-weight: 700;
  font-size: 16px; letter-spacing: 1px; text-transform: uppercase;
  color: var(--fd-lamp); margin: 0 !important; }}
/* The lower leaf of the flap, at the FOOT of the row -- see the long note in
   love.css §27. This card is where the first version was caught: a hairline
   through the middle of the letters is what the real machine does, and at the
   size a card is actually seen the row lettered NEVER read as a word struck
   out. */
.og--feed .og-fdseam {{ position: absolute; left: 0; right: 0; bottom: 0; height: 10px;
  background: var(--fd-flap-lo); border-top: 1px solid var(--fd-fold); }}
.og--feed .og-fdplate {{ font-family: 'Space Mono', monospace; font-size: 14px;
  letter-spacing: 3px; text-transform: uppercase; color: var(--fd-dim);
  border-top: 2px solid var(--fd-girder); padding-top: 13px;
  margin: 14px 0 0 !important; }}
/* neurohome — ISHA SNOW'S ROOM, imported from her own artifact, and the card
   is ours. It carries her front window lifted out of the page rather than
   redrawn, the way the yurt's crown and the hermitage's cabin are, so the card
   cannot disagree with the room: her firs, her river, her bridge, her ferry,
   in her wooden frame, on her meadow-green ground. Her three faces, at card
   size. The light is hers too: daylight through firs off the river, which is
   why this is a pale card and the window is the brightest thing on it. */
.og--nh {{ flex-direction: row; align-items: center; gap: 44px; padding: 50px 60px; }}
.og--nh .og-top {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 16px; }}
.og--nh .og-top > * {{ margin: 0 !important; }}
.og--nh .nh-eyebrow {{ font-size: 17px; }}
.og--nh h1 {{ font-size: 88px; line-height: 1; }}
.og--nh .og-lede {{ font-family: 'Atkinson Hyperlegible', sans-serif; font-size: 28px; line-height: 1.4; }}
.og--nh .nh-card-window {{ flex: 0 0 460px; }}
.og--nh .nh-card-window .nh-view {{ display: block; width: 100%; height: auto; }}
/* words-bud-beats — KRISTINA BROOKE'S ROOM, imported from her own artifact, and
   the card is ours. It carries her west window lifted out of the page, sky,
   sun, mesa, saguaro and sill, and her kept-by line, so the card cannot
   disagree with the room. The title sits on her lit wall, the amber patch the
   window throws, wearing her own .wbb-lit and its slant; around it is her dim
   room. Her own faces, at card size. */
.og--wbb {{ flex-direction: row; align-items: center; gap: 40px; padding: 50px 60px; }}
.og--wbb .wbb-lit {{ flex: 1 1 0; min-width: 0; max-width: none; margin: 0 !important;
  display: flex; flex-direction: column; gap: 16px; padding: 44px 48px 48px 44px; }}
.og--wbb .wbb-lit > * {{ margin: 0 !important; }}
.og--wbb .wbb-lit h1 {{ font-size: 86px; line-height: 1; text-align: left; }}
.og--wbb .wbb-kept {{ font-size: 21px; text-align: left; }}
.og--wbb .og-lede {{ font-family: 'Literata', serif; font-size: 28px; line-height: 1.4; }}
.og--wbb .wbb-window {{ flex: 0 0 440px; margin: 0 !important; max-width: none; }}
/* spaceholder-saloon — NORAH'S ROOM, imported from her own artifact, and the
   card is ours. It carries her hearth lifted out of the page, the fireplace,
   the two oil lamps on the mantle, the rocking chair and the swing, so the card
   cannot disagree with the room: the title is her sign over the swinging doors
   in her own .ss-sign and Rye, on her walnut ground, and the lamps on the mantle
   are the light. Her own faces, at card size. */
.og--ss {{ flex-direction: row; align-items: center; gap: 40px; padding: 50px 56px; }}
.og--ss .og-top {{ flex: 1 1 0; min-width: 0; display: flex; flex-direction: column; gap: 22px; }}
.og--ss .og-top > * {{ margin: 0 !important; }}
.og--ss .ss-sign {{ text-align: left; }}
.og--ss .ss-sign h1 {{ font-size: 76px; line-height: 1.02; }}
.og--ss .og-lede {{ font-family: 'Alegreya', serif; font-size: 29px; line-height: 1.42; }}
.og--ss .ss-card-hearth {{ flex: 0 0 560px; margin: 0 !important; }}
.og--ss .ss-card-hearth svg {{ display: block; width: 100%; height: auto; border-radius: 6px; }}
/* sandbox — SOMEBODY'S OWN ROOM, imported from their artifact, and the card is
   ours. It carries the room's laptop title bar and prompt line, its dune and its
   sandcastle, lifted out of the page rather than redrawn and built into the
   room's own lid and screen with its own classes, so the card cannot disagree
   with the room: the screen is the only light, glowing out over sand at dusk,
   and the description sits on it where the welcome does. The room's faces, at
   card size. Its maker is named in its credits only, at their ask. */
.og--sb {{ flex-direction: row; align-items: center; gap: 36px; padding: 40px 56px; }}
.og--sb .sb-laptop {{ flex: 0 0 660px; margin: 0 !important; max-width: none; }}
.og--sb .sb-lid {{ padding: 14px; }}
.og--sb .sb-titlebar {{ font-size: 15px; padding: 7px 14px; }}
.og--sb .sb-dot {{ width: 12px; height: 12px; }}
.og--sb .sb-screen-body {{ padding: 22px 26px 24px; display: flex; flex-direction: column; gap: 14px; }}
.og--sb .sb-screen-body > * {{ margin: 0 !important; }}
.og--sb h1 {{ font-size: 82px; line-height: 1; }}
.og--sb .og-lede {{ font-size: 25px; line-height: 1.42; max-width: none; }}
.og--sb .sb-prompt {{ font-size: 19px; }}
.og--sb .og-sb-castle {{ flex: 1 1 0; min-width: 0; align-self: flex-end; margin-bottom: 6px !important; }}
.og--sb .og-sb-castle .sb-castle {{ margin: 0; max-width: none; }}
"""

# Chrome hands the layout back out of the same run that takes the picture. A
# card that overflows is a card with a word sliced off in somebody's timeline.
#
# IT MEASURES EVERY ELEMENT, not the card's outer box. The first version checked
# the container and the page's scroll size, and both are blind here: the card is
# a flex item pinned to 630px and the page clips at the frame, so a description
# long enough to push two lines past the bottom edge grew the text INSIDE a box
# that never changed size, and the check passed on a card that was visibly cut.
# getBoundingClientRect reports where a thing was actually laid out whether or
# not an ancestor clipped it, which is the only measurement that answers the
# question being asked.
FIT_JS = f"""
document.fonts.ready.then(function () {{
  var bad = [];
  document.querySelectorAll('body *').forEach(function (el) {{
    var r = el.getBoundingClientRect();
    if (!r.width && !r.height) return;              // nothing drawn, nothing to clip
    // INSIDE A CLIPPING <svg>, A RECT IS GEOMETRY AND NOT INK. An outermost
    // <svg> establishes a viewport and clips to it, so a shape whose box runs
    // past the edge paints nothing there -- which is how the Jungle Room's
    // canopy is drawn: leaves hanging off both sides of the band, cut by the
    // band. Measuring those is measuring a coordinate rather than a picture,
    // and it failed that card on the first run for a crop that does not exist.
    // The <svg> ITSELF is still measured, and so is any descendant of an svg
    // that has been told NOT to clip -- read off the computed style rather than
    // assumed, so this stays a statement about what is painted.
    var clip = el.closest('svg');
    if (clip && clip !== el && getComputedStyle(clip).overflow.indexOf('hidden') === 0) return;
    var n = String(el.getAttribute('data-fit') || el.className.baseVal ||
                   el.className || el.tagName.toLowerCase()).split(' ')[0];
    if (r.right > {W} + 0.5 || r.bottom > {H} + 0.5 || r.left < -0.5 || r.top < -0.5)
      bad.push(n + ' runs to ' + [r.left, r.top, r.right, r.bottom].map(Math.round).join(','));
    // NOT scrollHeight against clientHeight: half the faces on this street are
    // set with a line-height below 1, so their glyph boxes are legitimately
    // taller than their line boxes and every card failed. Where the ink lands is
    // the question, and the rect above is what answers it.
  }});
  var m = document.createElement('meta');
  m.id = 'og-fit';
  m.setAttribute('content', bad.length
    ? 'OVERFLOW: ' + bad.slice(0, 4).join('; ') + (bad.length > 4 ? '; +' + (bad.length - 4) + ' more' : '')
    : 'ok');
  document.head.appendChild(m);
}});
"""

# ── Same card, different Mac ─────────────────────────────────────────────────
# TWO PEOPLE COMMIT HERE AND THEIR MACS DO NOT DRAW TEXT IDENTICALLY. Chrome
# 154.0.8037.93 on macOS 27.0 and on macOS 26.5.1 drew every card differently on
# the soft edges of letters -- 0.07% to 0.41% of pixels, measured on Helen
# Edgar's Mac, 2026-10-01 -- and each Mac drew its own version the same way
# every time. So whoever ran check-all.sh last rewrote every card on the street
# and the next run rewrote them back, which is the Sweetgrass lean above
# arriving through the operating system.
#
# THE PICTURE CANNOT SETTLE IT, AND THAT WAS MEASURED. A pixel rule was built
# first and tried against renders: anti-aliasing moves a thin stroke's core by
# about ten levels, and recolouring that stroke's ink moves it by twenty-odd,
# so any tolerance loose enough for the first swallows the second. That second
# one is exactly the change this repo makes -- a grey darkened a few levels to
# clear contrast -- and a card that kept the old grey would no longer match its
# room, which is the one thing this tool exists to prevent.
#
# SO IT ASKS WHAT DECIDES THE PICTURE INSTEAD. PRINT_JS records the card's
# markup and every computed style of every element and pseudo-element, and
# names every font family and file the card asks for; made_from() hashes those
# files. If all of that is what made the committed card, and the committed card
# is still the file data/og-prints.json recorded, the only thing that can
# differ is how this Mac rasterises it, and the committed card is put back.
# Anything else -- a word, a colour, a face, an image, one stroke of an SVG --
# is a new card. Tested 2026-10-01 with every picture nudged as another Mac
# would draw it: a colour moved three levels, one word and one byte of an image
# were each redrawn, and every other card was kept. A picture that does not
# match its recorded hash (a merge that took one side of og/ and the other
# side of the prints) is redrawn too.
# Stylesheets are not hashed, because what they decide is already in the
# computed styles, and hashing love.css would redraw every card on every edit.
# The repository's own path is written as / so two Macs' prints can agree.
# A different Chrome lists different properties, so the two Macs agree only
# while they run the same Chrome; until then, cards are redrawn as before.
PRINT_JS = r"""
window.addEventListener('load', function () { document.fonts.ready.then(async function () {
  var root = new URL('..', location.href).href, here = new URL('.', location.href).href;
  function local(s) { return s.split(here).join('<card>/').split(root).join('/'); }
  var parts = [], files = new Set(), families = new Set();
  function grab(s) {
    (s.match(/url\("[^"]+"\)/g) || []).forEach(function (u) {
      u = u.slice(5, -2);
      if (u.indexOf(root) === 0) files.add(local(u));
    });
  }
  function quiet(el) { return el.tagName === 'SCRIPT' || /^og-/.test(el.id || ''); }
  var copy = document.documentElement.cloneNode(true);
  copy.querySelectorAll('script, [id^="og-"]').forEach(function (el) { el.remove(); });
  parts.push(copy.outerHTML);
  var els = [document.documentElement].concat(Array.from(document.querySelectorAll('*')));
  els.forEach(function (el) {
    if (quiet(el)) return;
    // Nothing in SVG generates a pseudo-element, and asking six times over for
    // every shape made one card take ten seconds.
    var svg = el.namespaceURI === 'http://www.w3.org/2000/svg';
    (svg ? [null] : [null, '::before', '::after', '::marker', '::first-letter', '::first-line'])
    .forEach(function (ps) {
      var cs = getComputedStyle(el, ps), v = [];
      // Not the custom properties: every one in :root is inherited by every
      // element, so one colour changed anywhere in section 2 redrew every card
      // on the street. What they decide is already here, resolved, in the
      // real properties -- color: var(--tallow) arrives as the colour itself.
      for (var i = 0; i < cs.length; i++)
        if (cs[i].indexOf('--') !== 0) v.push(cs[i] + ':' + cs.getPropertyValue(cs[i]));
      var t = (ps || '') + '{' + v.sort().join(';') + '}';
      parts.push(t); grab(t);
      cs.getPropertyValue('font-family').split(',').forEach(function (f) {
        f = f.trim().replace(/^["']|["']$/g, '');
        if (f) families.add(f);
      });
    });
    ['currentSrc', 'src'].forEach(function (k) {
      if (typeof el[k] === 'string' && el[k].indexOf(root) === 0) files.add(local(el[k]));
    });
    var h = el.getAttribute('href') || el.getAttribute('xlink:href');
    if (h && el.namespaceURI === 'http://www.w3.org/2000/svg') {
      h = new URL(h, location.href).href;
      if (h.indexOf(root) === 0) files.add(local(h.split('#')[0]));
    }
  });
  var bytes = new TextEncoder().encode(local(parts.join('\n')));
  var digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)))
    .map(function (b) { return b.toString(16).padStart(2, '0'); }).join('');
  // Families asked for, not faces loaded: Space Grotesk's 700 shares a file
  // with its 400 and only sometimes counts as loaded by now, so a print built
  // on load state moved between runs with nothing changed.
  var m = document.createElement('meta');
  m.id = 'og-print';
  m.setAttribute('content', JSON.stringify({ digest: digest,
    families: Array.from(families).sort(), files: Array.from(files).sort() }));
  document.head.appendChild(m);
}); });
"""
PRINTS = ROOT / "data/og-prints.json"
OG_CACHE = render_cache.CACHE / "make-og.json"


def font_files():
    """family -> every file love.css declares for any face of it."""
    faces = {}
    for block in re.findall(r"@font-face\s*\{([^}]*)\}", (ROOT / "love.css").read_text()):
        def desc(name, default):
            m = re.search(rf"{name}\s*:\s*([^;]+)", block)
            return re.sub(r"\s+", " ", m.group(1).strip().strip("'\"")) if m else default
        srcs = re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", desc("src", ""))
        faces.setdefault(desc("font-family", ""), set()).update(srcs)
    return faces


def made_from(raw, faces):
    """One hash of everything that decides what a card looks like."""
    got = json.loads(html.unescape(raw))
    h = hashlib.sha256(got["digest"].encode())
    # A family love.css does not declare is a generic or a system face: its
    # name is already in the digest, and it has no file here to hash.
    for fam in got["families"]:
        for src in sorted(faces.get(fam, ())):
            h.update(f"\nface {fam} {src} ".encode())
            h.update(hashlib.sha256((ROOT / src).read_bytes()).digest())
    for f in got["files"]:
        path = ROOT / f.lstrip("/")
        h.update(f"\nfile {f} ".encode())
        h.update(hashlib.sha256(path.read_bytes()).digest() if path.is_file() else b"missing")
    return h.hexdigest()


# ── The cards ────────────────────────────────────────────────────────────────
# One function per room. They are allowed to share nothing, and mostly do not.
# Each returns (ambient markup, card markup, alt text). `p` is the page.

def card_street(p):
    return (
        '<div class="sparkle" aria-hidden="true"></div>',
        f'<div class="og og--street" data-fit="card">'
        f'{p["h1"]}{p["tagline"]}'
        f'<p class="og-foot" data-fit="footer">ONE STREET · NO TWO ROOMS ALIKE · A FIELD PAST THE TREELINE</p>'
        f'</div>',
        "A night-black card scattered with small coloured sparks. “stimpunks” in "
        "white block capitals with pink and cyan offset shadows, “.world” below it "
        "in hot pink script, and six taglines each set in a different typeface: "
        "Queer without fear. Interdependent and here. Divergent and proud. Living "
        "out loud. Plucky pluralism, for human organisms. Becoming and belonging, "
        "with ribald songing. Along the bottom: one street, no two rooms alike, a field "
        "past the treeline.",
    )


def card_pony(p):
    # THE ONLY CARD THAT LEAVES ITS ROOM'S AMBIENT LAYER OFF, and not for taste.
    # The room's headline is cream on hot pink, which measures 3.01:1 flat -- it
    # clears WCAG's 3:1 for large text by four thousandths. The mirrorball glow
    # is a conic sweep of rgba(255,243,230,.16) over that same pink, and at the
    # bright end of a ray the ground goes to #FF5AA6, where cream measures 2.64
    # and the room's own claim stops being true. That is a fault in the room
    # rather than in the card, and it is the room's to fix; what the card can do
    # is not ship a second copy of it. The mirrorball disc stays, so the room is
    # still recognisable. Put the rays back when the headline has margin.
    return (
        "",
        f'<div class="og og--pony" data-fit="card">'
        f'<div class="og-head"><div class="mirrorball" aria-hidden="true"></div>{p["h1"]}</div>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">stimpunks.world</p>'
        f'</div>',
        f"A flat hot pink card. A mirrorball beside "
        f"“{p['h1text']}” in cream script with a dark red shadow, then the line: "
        f"{p['desc_plain']} Signed stimpunks.world.",
    )


def card_zine(p):
    return (
        '<div class="grain" aria-hidden="true"></div>',
        f'<div class="og og--zine" data-fit="card">'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">stimpunks.world · photocopied at 2am · free, always</p>'
        f'</div>',
        f"A photocopied grey-white card with visible scanner grain. “{p['h1text']}” "
        f"as a ransom note — every word a different typeface, some pasted on blocks "
        f"of yellow, black, cyan and red, each at its own angle. Under it, in "
        f"typewriter type: {p['desc_plain']} Along the bottom: stimpunks.world, "
        f"photocopied at 2am, free, always.",
    )


def card_quantum(p):
    return (
        '<div class="glow" aria-hidden="true"></div>',
        f'<div class="og og--quantum" data-fit="card">'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="fringe" data-state="open" aria-hidden="true"><span>stimpunks.world</span></div>'
        f'</div>',
        f"A near-black card ruled with fine cyan and violet interference fringes. "
        f"“{p['h1text']}” in a large cyan terminal face, split at the edges into "
        f"pink and green. Below it in italic serif: {p['desc_plain']} A band of "
        f"overlapping interference patterns runs along the foot with stimpunks.world "
        f"across it.",
    )


def card_enid(p):
    return (
        '<div class="glow" aria-hidden="true"></div>',
        f'<div class="og og--enid" data-fit="card">'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'{p["stickers"]}'
        f'<p class="og-foot" data-fit="footer">stimpunks.world · knock first</p>'
        f'</div>',
        f"A black card washed with violet and green at opposite corners. "
        f"“{p['h1text']}” in a hollow, striped display face in green, then the line: "
        f"{p['desc_plain']} Below, a row of crooked stickers in pink, green, yellow, "
        f"cyan, violet, orange and red reading AUTISTIC, DISABLED, monotropic, QUEER, "
        f"neuroqueer, STIMMING, not a phase. Along the bottom: stimpunks.world, knock first.",
    )


def card_play(p):
    return (
        '<div class="bunting" aria-hidden="true"></div>',
        f'<div class="og og--play" data-fit="card">'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="floor" data-fit="floor"><span>stimpunks.world</span></div>',
        f"A bright blue card. A strip of red, yellow, green and violet bunting along "
        f"the top; “{p['h1text']}” in a fat rounded yellow face with a hard black "
        f"shadow; then in white: {p['desc_plain']} A black-and-white checkerboard "
        f"floor across the bottom with stimpunks.world on a black tag.",
    )


def card_chappell(p):
    return (
        '<div class="glow" aria-hidden="true"></div>',
        f'<div class="og og--chappell" data-fit="card">'
        f'<p class="nameplate">THE CHAPPELL</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="og-glass" data-fit="glass">'
        f'<div class="niche__glass" aria-hidden="true"></div><span>stimpunks.world</span>'
        f'</div>',
        f"A near-black indigo card lit from the top by a violet rose window with "
        f"thin gold rays fanning out of it. A small gold plate reading THE CHAPPELL, "
        f"then \u201c{p['h1text']}\u201d in a gold neon-marquee face, and below it in "
        f"serif: {p['desc_plain']} A band of stained glass in ruby, gold, sapphire, "
        f"emerald and amethyst runs along the foot, with stimpunks.world on a gold-"
        f"edged tag across it.",
    )


def card_board(p):
    # NO SCATTER ON THE CARD. Every pinned card on the page is tilted and the
    # dial takes the tilt away; a share card has no dial on it, so it is drawn
    # the way somebody at Gentle sees the board -- square. A picture that only
    # matches two of the three settings is the card quietly promising the loud
    # one.
    tabs = "".join(f'<span style="background:{c}"></span>' for c in
                   ("#C9A6A0", "#A9B18C", "#D7B67E", "#E0C15A", "#9FA8C0", "#C68B5C", "#D4AF37"))
    return (
        "",
        f'<div class="og og--board" data-fit="card">'
        f'<span class="og-lamp"></span>'
        f'<div class="og-case"><div class="og-cork">'
        f'<div class="og-sheet">'
        f'<p class="og-kicker">Stimpunks \u00b7 community board</p>'
        f'{p["h1"]}'
        f'<p class="og-slug">Summer 2026 \u00b7 kept by Norah Hobbs</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-tabs">{tabs}</div>'
        f'</div>'
        f'</div></div>'
        f'<p class="og-plate">Stimpunks \u00b7 community board</p>'
        f'</div>',
        f"A dark card showing a community noticeboard standing on a pavement at "
        f"night, lit by a lamp above it. The board is a deep green painted case "
        f"with a brass plate across the top reading, in spaced capitals, Stimpunks "
        f"community board. Inside the glass is a cork panel, and pinned to it a "
        f"single sheet of cream paper: small brown capitals reading Stimpunks "
        f"community board, then \u201c{p['h1text']}\u201d in a large brown "
        f"felt-tip handwriting, then on a pale yellow strip, Summer 2026, kept by "
        f"Norah Hobbs. Under that: {p['desc_plain']} Along the bottom of the sheet, "
        f"a row of coloured tape strips in dusty pink, sage, tan, yellow, "
        f"blue-grey, terracotta and gold, one for each drawer of the board.",
    )


def card_camp(p):
    # NO AMBIENT MARKUP, deliberately, and it is the only one. Every other card
    # here opens with a sparkle, a grain, a glow or a run of bunting. The
    # campgrounds page has no ambient layer at any dial setting -- that is the
    # whole argument for the area existing -- so putting one on its card would
    # be the card promising quiet in a picture that is not quiet.
    return (
        "",
        f'<div class="og og--camp" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="trailmark">OFF THE STREET · PAST THE TREELINE · NO GATE, NO BELL</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<p class="og-foot" data-fit="footer">{p["pitches"]} · stimpunks.world</p>'
        f'{p["stream"]}'
        f'</div>',
        f"A cold, dark blue-green card with nothing moving on it. Small green "
        f"capitals reading off the street, past the treeline, no gate, no bell, "
        f"then \u201c{p['h1text']}\u201d in a heavy bone-white slab face like a "
        f"routed park sign, and under it: {p['desc_plain']} Lower down, in the "
        f"same slab face: {p['pitches_alt']}, stimpunks.world. Along the "
        f"foot, a drawing of a stream winding across the card with three stones "
        f"in it.",
    )


def card_garden(p):
    # THE DAPPLE STAYS ON. Every other ambient layer this file emits is a
    # judgement call about which dial setting the card should look like -- the
    # pebble board is drawn square because its scatter is a Regular-and-above
    # thing, and the campground has no layer to draw. The garden's leaf shadow is
    # present at ALL THREE settings and only its drift is taken away, so a card
    # with it on is a true picture of the room at Gentle as well.
    return (
        '<div class="gd-dapple"></div>',
        f'<div class="og og--garden" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="trailmark">through the gate in the wall &middot; midday &middot; '
        f'one bed per site we publish</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-labels" data-fit="labels">{p["labels"]}</div>'
        f'</div>'
        f'<p class="og-foot" data-fit="footer">every bed links off this street &middot; '
        f'stimpunks.world</p>'
        f'{p["hedge"]}'
        f'</div>',
        f"A card on a pale green-white ground, lit as though the sun were overhead "
        f"and coming down through leaves. Small brown letters reading through the "
        f"gate in the wall, midday, one bed per site we publish, then "
        f"\u201c{p['h1text']}\u201d in a large dark-green serif, and under it: "
        f"{p['desc_plain']} Below that, a row of small white plant labels, one for "
        f"each bed: {p['labels_alt']}. Along the foot, a drawing of a clipped hedge "
        f"with a wooden gate standing in the middle of it, and the dark of the "
        f"street showing through the gap.",
    )


def card_zibaldone(p):
    # The three slips are the room's three promises, and each one is a thing
    # tools/make-zibaldone.py actually refuses -- so the card states what the
    # generator enforces rather than what the room aspires to.
    slips = ("short quotations only", "nothing ranked", "every line names its printing")
    return (
        "",
        f'<div class="og og--zibaldone" data-fit="card">'
        f'<div class="og-sheet">'
        f'<div>'
        f'<p class="trailmark">a heap of things worth keeping</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div>'
        f'<div class="og-slips">{"".join(f"<span>{w}</span>" for w in slips)}</div>'
        f'<p class="og-foot" data-fit="footer">nothing here is ranked &middot; stimpunks.world</p>'
        f'</div>'
        f'</div>'
        f'</div>',
        f"A sheet of warm cream laid paper lying on a dark walnut desk, lit from "
        f"the left so the paper's tooth shows and the sheet casts a hard shadow "
        f"down and to the right; a soft fold runs down its left edge, so it reads "
        f"as a page of a bound book. Small brown handwriting at the top reads a "
        f"heap of things worth keeping. Below it \u201c{p['h1text']}\u201d in a "
        f"large oldstyle serif, and under that: {p['desc_plain']} Along the foot, "
        f"three small pasted slips reading short quotations only, nothing ranked, and "
        f"every line names its printing, and beneath them, in the same "
        f"handwriting: nothing here is ranked, stimpunks.world."
    )

def card_hole(p):
    # THE SHAFT IS LIFTED WHOLE OUT OF THE PAGE rather than redrawn here, the
    # way the burrow's round door is: a second copy of a drawing is a drawing
    # that goes stale in one of the two places it lives.
    return (
        "",
        f'<div class="og og--hole" data-fit="card">'
        f'<div class="og-well">{p["well"]}</div>'
        f'<div class="og-col">'
        f'<p class="rh-eyebrow">A DOOR ON THE STREET \u00b7 NO FLOOR BEHIND IT</p>'
        f'{p["h1"]}'
        f'<p class="og-tag">You meant to look up one thing.</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">NOTHING PLAYS UNTIL YOU PRESS PLAY '
        f'\u00b7 STIMPUNKS.WORLD</p>'
        f'</div>'
        f'</div>',
        f"A wet-slate card that darkens from the top of the picture to the bottom, "
        f"lit only from above. On the left, a drawing of a shaft seen from inside "
        f"it looking up: a small pale disc of daylight at the top, ring after ring "
        f"of cut earth widening away from it, and roots and loose stones at the "
        f"near rim. On the right, small spaced grey capitals reading a door on the "
        f"street, no floor behind it, then \u201c{p['h1text']}\u201d in a large "
        f"high-contrast engraved serif in white, under it in brass: You meant to "
        f"look up one thing. Then, in a geometric sans: {p['desc_plain']} Along the "
        f"foot, in grey capitals: nothing plays until you press play, stimpunks.world.",
    )


def card_checkpoint(p):
    # THE BED IS LIFTED WHOLE OUT OF THE PAGE, the way the shaft and the burrow's
    # round door are: a second copy of a drawing is a drawing that goes stale in
    # one of the two places it lives.
    return (
        "",
        f'<div class="og og--checkpoint" data-fit="card">'
        f'<div class="og-bed">{p["bed"]}</div>'
        f'<div class="og-col">'
        f'<p class="og-plate">429</p>'
        f'{p["h1"]}'
        f'<p class="og-tag">The bed is not a reward.</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">NOTHING HERE IS COUNTED '
        f'\u00b7 STIMPUNKS.WORLD</p>'
        f'</div>'
        f'</div>',
        f"A dark green-black card with a band of pale aqua light lying along the "
        f"whole bottom edge, as if the floor were lit. Standing in that light on "
        f"the left, a drawing of a low bed in an arched alcove: a rounded "
        f"headboard, one pillow with a dent in it, a cover turned down, and every "
        f"underside of it rimmed with light while every top surface stays dark. On "
        f"the right, a soft enamel plaque reading 429, then \u201c{p['h1text']}\u201d "
        f"in a large rounded geometric sans in white, under it in warm stone: The "
        f"bed is not a reward. Then, smaller: {p['desc_plain']} Along the foot, in "
        f"grey capitals: nothing here is counted, stimpunks.world.",
    )


def card_foundry(p):
    # NO SPECIMEN ALPHABET ON THE CARD AND NO LIST OF FACES. A card is a PNG
    # rendered once and linked to for months, and the shelves in that room grow;
    # four family names baked into an image is The Feed's stale snapshot with
    # serifs on it. What is permanently true of the room is what it says.
    return (
        "",
        f'<div class="og og--foundry" data-fit="card">'
        f'<div class="og-galley">{p["galley"]}</div>'
        f'<div class="og-col">'
        f'<p class="og-eyebrow">Cast, proofed, and credited</p>'
        f'{p["h1"]}'
        f'<p class="og-tag">Every typeface on this street, and the name of '
        f'whoever drew it.</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">NOTHING HERE IS COUNTED '
        f'\u00b7 STIMPUNKS.WORLD</p>'
        f'</div>'
        f'</div>',
        f"An iron-grey card lit flatly from above, as if through a dirty workshop "
        f"roof. On the left, a drawing of a compositor\u2019s galley holding three "
        f"pieces of metal type standing on their feet, each with a nick cut across "
        f"the shank and its letter mirrored the way cast type is, with one proof "
        f"sheet lying under them. On the right, small brass capitals reading cast, "
        f"proofed, and credited, then \u201c{p['h1text']}\u201d in a heavy stencil "
        f"face in bone, the strokes bridged where a stencil holds itself together. "
        f"Under it in brass: Every typeface on this street, and the name of whoever "
        f"drew it. Then, smaller: {p['desc_plain']} Along the foot, in grey "
        f"capitals: nothing here is counted, stimpunks.world.",
    )


def card_herm(p):
    return (
        "",
        f'<div class="hermitage og og--herm" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="trailmark">pitch 03 · furthest from the street · the sun is up</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'{p["cabin"]}'
        f'</div>',
        f"A card on a warm off-white ground, the only pale one in the set. Small "
        f"green capitals reading pitch 03, furthest from the street, the sun is up, "
        f"then \u201c{p['h1text']}\u201d in a large dark-green serif whose strokes "
        f"swell, and under it: {p['desc_plain']} Across the foot, a daylit drawing "
        f"of a wood cabin standing on a trailer with wheels, its roof and one wall "
        f"covered in dark solar panels, a stove pipe, an open door with deep red "
        f"showing through it, four sunflowers taller than the door on the left, a "
        f"tilted panel on a pole and a tall aerial on the right.",
    )


def card_club(p):
    return (
        "",
        f'<div class="club og og--club" data-fit="card">'
        f'<div class="og-awning">{p["h1"]}'
        f'<p class="og-sub">punk music · punk community · a vivifying overlap</p></div>'
        f'<div class="og-body">'
        f'<p class="og-shout">Freaks to the front.</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="og-strip" data-fit="strip"><span></span><span></span><span></span>'
        f'<span></span><span></span><span></span><span></span><span></span></div>'
        f'</div>',
        f"A card split in two. Across the top, a black awning like a venue's, edged "
        f"in off-white, with \u201c{p['h1text']}\u201d across it in tall condensed "
        f"capitals and under that, in small spaced capitals: punk music, punk "
        f"community, a vivifying overlap. Below it on a near-black wall, in red "
        f"marker handwriting, Freaks to the front. Then: {p['desc_plain']} Along the "
        f"very bottom, a row of blank off-white flyers pasted edge to edge and cut "
        f"off by the edge of the card.",
    )


def card_yurt(p):
    return (
        "",
        f'<div class="yurt og og--yurt" data-fit="card">'
        f'{p["lights"]}'
        f'<div class="og-head">{p["crown"]}{p["h1"]}</div>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">a pitch in the campgrounds · stimpunks.world</p>'
        f'</div>',
        f"A warm near-black card lit amber from the top, with a row of twelve "
        f"small gold and orange fairy-light bulbs strung across it. Below them a "
        f"line drawing of a yurt\u2019s crown \u2014 a lit ring with five roof poles "
        f"fanning down from it \u2014 beside \u201c{p['h1text']}\u201d in large cream "
        f"italic serif capitals. Under that: {p['desc_plain']} Along the bottom, "
        f"handwritten: a pitch in the campgrounds, stimpunks.world.",
    )


def card_reading(p):
    return (
        "",
        f'<div class="rdr og og--reading" data-fit="card">'
        f'<div class="og-head">{p["scene"]}<div class="og-words">'
        f'<p class="rdr-eyebrow">behind the faery yurt &middot; through the bookcase door</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'<p class="og-foot" data-fit="footer">every spine is a door &middot; stimpunks.world</p>'
        f'</div>',
        f"A claret card. On the left, a drawing of a firelit room: a pointed stone "
        f"fireplace with logs burning, two candles and a raven on its mantel, a brass "
        f"candelabra either side of it, a velvet sofa to one side and two leather "
        f"armchairs to the other, a rug between them, and a candle in a brass sconce "
        f"on each wall. Beside it, small cream capitals "
        f"reading behind the faery yurt, through the bookcase door, then "
        f"\u201c{p['h1text']}\u201d in large cream italic serif. Under that: "
        f"{p['desc_plain']} Along the bottom: every spine is a door, stimpunks.world.",
    )


def card_music(p):
    return (
        "",
        f'<div class="mus og og--music" data-fit="card">'
        f'<div class="og-head">{p["mscene"]}<div class="og-words">'
        f'<p class="mus-eyebrow">behind the faery yurt &middot; through the door by the phonograph</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'<p class="og-foot" data-fit="footer">just the music, nothing to scroll past &middot; stimpunks.world</p>'
        f'</div>',
        f"A claret card. On the left, a drawing of a candlelit room at night: a tall "
        f"pointed window with a crescent moon and a bare branch behind its glass, a "
        f"raven on its sill, a brass candelabra either side of it, a cello leaning on "
        f"one wall and a harp on the other, a rug between them, a candle in a brass "
        f"sconce on each wall and a cobweb in the top corner. Beside it, small cream "
        f"capitals reading behind the faery yurt, through the door by the phonograph, then "
        f"\u201c{p['h1text']}\u201d in large cream italic serif. Under that: "
        f"{p['desc_plain']} Along the bottom: just the music, nothing to scroll past, "
        f"stimpunks.world.",
    )


def card_cinema(p):
    return (
        "",
        f'<div class="cin og og--cinema" data-fit="card">'
        f'<div class="og-head">{p["cscene"]}<div class="og-words">'
        f'<p class="cin-eyebrow">behind the faery yurt &middot; through the cinema door</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'{p["cstrip"]}'
        f'</div>',
        f"A claret card. On the left, a drawing of an old picture palace with the "
        f"house lights down, seen from the back row: a gilt arch round a pale screen, "
        f"claret velvet curtains tied back either side under a fringed pelmet, a "
        f"candle in a brass sconce on each wall, the tops of three rows of velvet "
        f"seats, and a soft wedge of light falling onto the screen from the "
        f"projection box high at the back. Beside it, small cream capitals reading "
        f"behind the faery yurt, through the cinema door, then "
        f"\u201c{p['h1text']}\u201d in large cream italic serif. Under that: "
        f"{p['desc_plain']} Along the bottom, a strip of film with its sprocket holes.",
    )


def card_myths(p):
    return (
        "",
        f'<div class="myth og og--myths" data-fit="card">'
        f'<div class="og-head">{p["myscene"]}<div class="og-words">'
        f'<p class="myth-eyebrow">behind the faery yurt &middot; through the alchemist&rsquo;s arch</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A claret card. On the left, a drawing looking out through an old stone "
        f"arch set with purple amethyst crystals up both sides and round amber "
        f"stones round its curve, four small triangles carved in the keystone. "
        f"Through it, a stone circle stands dark on chalk downland at dawn, under a "
        f"sky running from deep amethyst to amber, with the sun coming up beside a "
        f"single standing stone. Beside it, small cream capitals reading behind the "
        f"faery yurt, through the alchemist\u2019s arch, then "
        f"\u201c{p['h1text']}\u201d in large cream italic serif. Under that: "
        f"{p['desc_plain']}",
    )


def card_hollow(p):
    return (
        "",
        f'<div class="hollow og og--hollow" data-fit="card">'
        f'<div class="og-head">{p["hscene"]}<div class="og-words">'
        f'<p class="hollow-eyebrow">behind the faery yurt &middot; down and into the rhizome</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card as dark as a night with no moon. On the left, a drawing looking out "
        f"from under the glowing gills of a great mushroom into a hollow that runs down "
        f"to the sea: an old log glowing green with little mushrooms on one slope, "
        f"glow-worms shining yellow-green on grass stems on the other, the waves "
        f"breaking in a line of blue sparkle, and a small jellyfish glowing green under "
        f"the water. Beside it, small pale capitals reading behind the faery yurt, down "
        f"and into the rhizome, then \u201c{p['h1text']}\u201d in large pale "
        f"italic serif. Under that: {p['desc_plain']}",
    )


def _og_sky():
    """The Star Window's card: the round window with a sky in it, drawn here from a
    fixed seed in the room's own classes (the page's chart is drawn in the
    visitor's browser, for their own night, so there is nothing to lift)."""
    import math
    import random
    rnd = random.Random(1877)
    o = ['<svg class="stw__sky" viewBox="0 0 640 640" aria-hidden="true">',
         '<circle class="stw__ring" cx="320" cy="320" r="312"/>', '<circle class="stw__night" cx="320" cy="320" r="300"/>']
    pts = []
    for _ in range(230):
        a, r = rnd.uniform(0, 2 * math.pi), 292 * math.sqrt(rnd.random())
        pts.append((320 + r * math.cos(a), 320 + r * math.sin(a), rnd.choice((1.1, 1.3, 1.6, 2.0, 2.6))))
    # A few shapes: from a bright star, to the nearest star not yet joined, and on.
    free = list(range(len(pts)))
    for seed in [i for i, q in enumerate(pts) if q[2] > 2.5][:11]:
        if seed not in free:
            continue
        chain, here = [seed], seed
        free.remove(seed)
        for _ in range(rnd.choice((3, 4, 5))):
            near = min(free, key=lambda j: (pts[j][0] - pts[here][0]) ** 2 + (pts[j][1] - pts[here][1]) ** 2)
            free.remove(near)
            chain.append(near)
            here = near
        d = " L".join(f"{pts[j][0]:.0f} {pts[j][1]:.0f}" for j in chain)
        o.append(f'<g class="stw__lines"><path d="M{d}"/></g>')
    for x, y, r in pts:
        o.append(f'<circle class="stw__star{" stw__star--bright" if r > 2.5 else ""}" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>')
    return "".join(o) + "</svg>"


def _og_glass():
    """The Kaleidoscope's card: a mandala in the glass, drawn here in the yurt's
    paints on the glass's own ground (the page's glass is a canvas)."""
    import math
    o = ['<svg class="og-kaleid" viewBox="0 0 400 400" width="440" height="440" aria-hidden="true">',
         '<circle cx="200" cy="200" r="194" fill="var(--hearth)" stroke="var(--kld-tube)" stroke-width="10"/>']
    for k in range(16):
        a = k * 22.5
        o.append(f'<g transform="rotate({a} 200 200)">'
                 f'<path d="M200 200 C214 150 214 110 200 70 C186 110 186 150 200 200 Z" fill="none" stroke="var(--yurt-fog-rose)" stroke-width="3"/>'
                 f'<path d="M200 60 C224 44 224 26 200 16 C176 26 176 44 200 60 Z" fill="none" stroke="var(--yurt-fog-sky)" stroke-width="3"/>'
                 f'<circle cx="200" cy="112" r="6" fill="var(--candle)"/><circle cx="222" cy="150" r="4" fill="var(--yurt-fog-mint)"/>'
                 f'<path d="M200 200 L212 168 L200 150 L188 168 Z" fill="var(--yurt-fog-lilac)"/></g>')
    o.append('<circle cx="200" cy="200" r="14" fill="var(--toadstool)"/><circle cx="200" cy="200" r="6" fill="var(--candle)"/>')
    return "".join(o) + "</svg>"


def card_mdw(p):
    return (
        "",
        f'<div class="mdw-page og og--mdw" data-fit="card">'
        f'<div class="og-head">{p["mdwstage"]}<div class="og-words">'
        f'<p class="mdw-eyebrow">off the faery yurt &middot; out in the snow</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card the deep blue of a snowy night. On the left, under a cap of snow, a drawing of a round "
        f"tent with snow on its roof, a wreath on its door and a lantern in its round window, among "
        f"snowy fir trees under a moon, with fairy lights strung to a tree and snow in the air. Beside "
        f"it, small pale words reading off the faery yurt, out in the snow, then "
        f"\u201c{p['h1text']}\u201d in large snow-white lettering. Under that: {p['desc_plain']}",
    )


def card_stw(p):
    return (
        "",
        f'<div class="stw-page og og--stw" data-fit="card">'
        f'<div class="og-head">{_og_sky()}<div class="og-words">'
        f'<p class="stw-eyebrow">off the faery yurt &middot; up through the crown</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A near-black card. On the left, a round window ringed in dark timber with a night sky in it: "
        f"hundreds of small stars, a few of them gold, and thin lines joining some into shapes. Beside "
        f"it, small pale words reading off the faery yurt, up through the crown, then "
        f"\u201c{p['h1text']}\u201d in large thin pale lettering. Under that: {p['desc_plain']}",
    )


def card_csg(p):
    return (
        "",
        '<div class="csg-page og og--csg" data-fit="card">'
        + p["csgart"].replace('viewBox="0 0 1200 400"', 'viewBox="0 0 1200 400" preserveAspectRatio="xMidYMid slice"') +
        f'<p class="csg-eyebrow">a field past the campgrounds &middot; show day, every day</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A card the colour of tent canvas, with a drawing across the top: a mown field with a row of marquees in a "
        f"row, each with a striped roof in a colour of its own, a small flag on its pole and a table of leaflets "
        f"inside, with bunting strung between the poles and a fingerpost by the gate. Under it, small words "
        f"reading a field past the campgrounds, show day, every day, then \u201c{p['h1text']}\u201d in large "
        f"brown lettering. Under that: {p['desc_plain']}",
    )


def card_hzc(p):
    return (
        "",
        '<div class="hzc-page og og--hzc" data-fit="card">'
        + p["hzcart"].replace('viewBox="0 0 1200 400"', 'viewBox="0 0 1200 400" preserveAspectRatio="xMidYMid slice"') +
        f'<p class="hzc-eyebrow">an annexe off david&rsquo;s cabin &middot; at the summit</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A pale card, the colour of light off snow, with a drawing across the top: a bright cafe with three big "
        f"windows full of snowy peaks, posters between them, a counter with a coffee machine, armchairs round a "
        f"low table, a long table with leaflets and books on it, and plants everywhere. Under it, small words "
        f"reading an annexe off David\u2019s cabin, at the summit, then \u201c{p['h1text']}\u201d in large "
        f"coffee-brown lettering. Under that: {p['desc_plain']}",
    )


def card_cla(p):
    return (
        "",
        '<div class="cla-page og og--cla" data-fit="card">'
        + p["claart"].replace('viewBox="0 0 1200 400"', 'viewBox="0 0 1200 400" preserveAspectRatio="xMidYMid slice"') +
        f'<p class="cla-eyebrow">off the faery yurt &middot; on the way up to david&rsquo;s cabin</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A deep blue card with a drawing across the top: a small yurt on the ground at the left, layers of "
        f"white cloud stepped up the sky with a dotted gold path between them, and a cabin with one lit "
        f"window on a snowy peak at the right. Under it, small words reading off the faery yurt, on the way "
        f"up to David\u2019s cabin, then \u201c{p['h1text']}\u201d in large pale lettering. Under that: {p['desc_plain']}",
    )


def card_lhd(p):
    return (
        "",
        '<div class="lhd-page og og--lhd" data-fit="card">'
        + p["lhdart"].replace('viewBox="0 0 1200 400"', 'viewBox="0 0 1200 400" preserveAspectRatio="xMidYMid slice"') +
        f'<p class="lhd-eyebrow">ursula k. le guin &middot; between the solarpunk hermitage and the faery yurt</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A near-black card with a drawing across the top: a sky that is pale daylight on the left and night with "
        f"stars and a moon on the right, parted by one curved line, over a sheet of white ice with a cabin on "
        f"wheels at one end, a round tent with a lit doorway at the other, and a small tent, a sledge and two "
        f"sets of tracks between them. Under it, small words reading Ursula K. Le Guin, between the solarpunk "
        f"hermitage and the faery yurt, then \u201c{p['h1text']}\u201d in large pale lettering. Under that: {p['desc_plain']}",
    )


def card_spt(p):
    return (
        "",
        '<div class="spt-page og og--spt" data-fit="card">'
        + p["sptart"].replace('viewBox="0 0 1200 400"', 'viewBox="0 0 1200 400" preserveAspectRatio="xMidYMid slice"') +
        f'<p class="spt-eyebrow">off the faery yurt &middot; everything you can see is long ago</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A dark ember-red card with a deep field drawn across the top: small red galaxies, larger pale "
        f"blue ones and a few spiked stars. Under it, small words reading off the faery yurt, everything "
        f"you can see is long ago, then \u201c{p['h1text']}\u201d in large pale lettering. Under that: {p['desc_plain']}",
    )


def card_kld(p):
    return (
        "",
        f'<div class="kld-page og og--kld" data-fit="card">'
        f'<div class="og-head">{_og_glass()}<div class="og-words">'
        f'<p class="kld-eyebrow">off the faery yurt &middot; in at the eyepiece</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card of dark plum velvet. On the left, a round glass with a purple rim and a mandala in "
        f"it: sixteen rose petals, sky-blue buds, gold and mint beads and lilac darts, all the way "
        f"round a red and gold centre. Beside it, small pale words reading off the faery yurt, in at "
        f"the eyepiece, then \u201c{p['h1text']}\u201d in large pale curly lettering. Under that: "
        f"{p['desc_plain']}",
    )


def card_sgd(p):
    return (
        "",
        f'<div class="sgd og og--sgd" data-fit="card">'
        f'<div class="og-head">{p["sgdstage"]}<div class="og-words">'
        f'<p class="sgd-eyebrow">off the faery yurt &middot; through the door in the ivy</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card the dark red of old brick. On the left, a drawing of a high brick wall hung with ivy, "
        f"and in it an arched door of faded green planks with long iron hinges and a keyhole with light "
        f"behind it, half under a curtain of ivy. A spade stands in the earth at the foot of the wall "
        f"with a robin on its handle. Beside it, small pale capitals reading off the faery yurt, through "
        f"the door in the ivy, then \u201c{p['h1text']}\u201d in large cream serif. Under that: "
        f"{p['desc_plain']}",
    )


def card_mnd(p):
    return (
        "",
        f'<div class="mnd og og--mnd" data-fit="card">'
        f'<div class="og-head">{p["mndstage"]}<div class="og-words">'
        f'<p class="mnd-eyebrow">off the faery yurt &middot; through the honeysuckle</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card the deep indigo of a midsummer night. On the left, under an arch, a drawing of a bank "
        f"in a wood: a thin new moon and stars, dark oaks, a mound of purple thyme with yellow oxlips "
        f"and violets under an arch of honeysuckle and wild roses, and a bed of petals with nobody in "
        f"it. Beside it, small pale italics reading off the faery yurt, through the honeysuckle, then "
        f"\u201c{p['h1text']}\u201d in large moon-pale lettering. Under that: {p['desc_plain']}",
    )


def card_avl(p):
    return (
        "",
        f'<div class="avl og og--avl" data-fit="card">'
        f'<div class="og-head">{p["avlstage"]}<div class="og-words">'
        f'<p class="avl-eyebrow">off the faery yurt &middot; down to the boat</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card the pale pearl of mist. On the left, a drawing of a still lake at dawn: an island with "
        f"a steep hill, a small tower on top and apple trees in blossom along its shore, the sun just up "
        f"behind it and the whole island upside down in the water, bands of mist, and a dark boat with a "
        f"lantern waiting in the reeds. Beside it, small dark capitals reading off the faery yurt, down "
        f"to the boat, then \u201c{p['h1text']}\u201d in large dark capitals. Under that: "
        f"{p['desc_plain']}",
    )


def card_rvd(p):
    return (
        "",
        f'<div class="rvd og og--rvd" data-fit="card">'
        f'<div class="og-head">{p["rvdvale"]}<div class="og-words">'
        f'<p class="rvd-eyebrow">off the faery yurt &middot; through the stone arch</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card the deep blue-green of a valley at dusk. On the left, a drawing of the valley: snowy "
        f"peaks far behind under a sky full of stars and one great star, dark wooded cliffs with white "
        f"waterfalls coming down them everywhere, the brightest things in the picture, a river, a house "
        f"of pale stone with a row of pointed arches lit gold, a dome and a slim tower, trees in autumn "
        f"gold, and a narrow bridge with a dotted road coming up to it. Beside it, small pale "
        f"capitals reading off the faery yurt, through the stone arch, then \u201c{p['h1text']}\u201d "
        f"in a large pale italic serif. Under that: {p['desc_plain']}",
    )


def card_lgh(p):
    return (
        "",
        f'<div class="lgh og og--lgh" data-fit="card">'
        f'<div class="og-head">{p["lghglass"]}<div class="og-words">'
        f'<p class="lgh-eyebrow">off the faery yurt &middot; through the looking-glass</p>'
        f'{p["h1"]}'
        f'<p class="lgh-mirror" aria-hidden="true">{p["h1text"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card the pale green-grey of old mirror glass. On the left, a tall oval looking-glass "
        f"in a carved gilt frame, and in it, back to front, the inside of a candlelit yurt: a "
        f"criss-cross lattice wall, roof poles fanning up to a lit ring, a string of small lights, "
        f"a shelf of books and a candle. Beside it, small grey capitals reading off the faery yurt, "
        f"through the looking-glass, then \u201c{p['h1text']}\u201d in a large dark serif, and the "
        f"same words again under it in mirror writing. Under that: {p['desc_plain']}",
    )


def card_pod(p):
    return (
        "",
        f'<div class="ppd og og--pod" data-fit="card">'
        f'<div class="og-head"><figure class="ppd-lamp" data-lamp="on">{p["podscene"]}</figure><div class="og-words">'
        f'<p class="ppd-eyebrow">off the faery yurt &middot; through the door under the glimmer window</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div></div>'
        f'</div>',
        f"A card as dark as a room with only a UV lamp on. On the left, a drawing of a "
        f"big round tuff tray on a low stand under a long violet UV tube, everything in "
        f"it glowing: swirls of foam paint pink and green, a jar of tonic water blue, a "
        f"galaxy jar, two glow sticks, and finger marks in yellow. Beside it, small pale "
        f"capitals reading off the faery yurt, through the door under the glimmer window, "
        f"then \u201c{p['h1text']}\u201d in large round pale letters. Under that: "
        f"{p['desc_plain']}",
    )


def card_swg(p):
    return (
        "",
        f'<div class="og og--swg" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="trailmark">pitch 02 &middot; the campgrounds &middot; left alone</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">nothing plays until you press play &middot; stimpunks.world</p>'
        f'</div>'
        f'{p["clearing"]}'
        f'</div>',
        f"A dark olive card lit low and gold from the top right, as though the sun "
        f"has just gone. Small sage lowercase letters reading pitch 02, the "
        f"campgrounds, left alone, then \u201c{p['h1text']}\u201d in a large "
        f"gold-green flared serif. Under it: {p['desc_plain']} Then, in sage: nothing "
        f"plays until you press play, stimpunks.world. Filling the bottom of the card "
        f"and running off its edge, a drawing of a clearing trodden into tall grass "
        f"\u2014 a ring of stones with a small fire burning in it, split-log benches on "
        f"stumps set round the ring, and a strip of worn ground coming in from the "
        f"front between two of them.",
    )


def card_arcade(p):
    # The mane is drawn FULL here and it is the markup's own default rainbow,
    # not a colour picked for the card: arcade.js only ever overwrites those
    # twelve fills with what a player actually walked into, so a card that shows
    # them is showing the room's own idea of a finished Esmx rather than a
    # dressed-up one. Nothing here is a second copy of the drawing.
    return (
        p["bulbs"],
        f'<div class="og og--arcade" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="arc-eyebrow">ROOM 07 · THERE IS NO COIN SLOT</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">QUILL DRIFT · OTTERLY ADORBS · NO SCORE · stimpunks.world</p>'
        f'</div>'
        f'{p["esmx"]}'
        f'</div>',
        f"A dark grape card with a row of gold and pink marquee bulbs along the "
        f"top. On the left, small grey pixel capitals reading room 07, there is "
        f"no coin slot, then \u201c{p['h1text']}\u201d in a large "
        f"gold pixel face with a hard black shadow, and under it: "
        f"{p['desc_plain']} Along the foot, in mint: Quill Drift, "
        f"Otterly Adorbs, no score, stimpunks.world. On the right stands Esmx the "
        f"Porkypine \u2014 a pink pig-porcupine with a green snout and belly, an "
        f"earring in one ear and a chunk missing from the other \u2014 with a full "
        f"rainbow mane of twelve spikes trailing back off their shoulders.",
    )


def card_quill(p):
    # The three loose quills are DRAWN HERE and not lifted, and that is the one
    # place this file retypes a shape. The quills on the playfield do not exist
    # in the page: arcade.js makes them when somebody presses start, so there is
    # nothing to lift. Esmx is lifted, mane and all.
    q = ('<svg class="og-quill" viewBox="0 0 40 100" style="left:%s;top:%s"><polygon points="9,97 29,93 22,4" '
         'fill="%s" stroke="#0B0413" stroke-width="2.4" stroke-linejoin="round"/></svg>')
    scene = ('<div class="og-scene" aria-hidden="true">'
             + q % ("62%", "26%", "#FFD93D") + q % ("50%", "72%", "#49D8FF")
             + q % ("88%", "82%", "#FF7AC8") + p["esmx"] + '</div>')
    return (
        scene,
        f'<div class="og og--quill" data-fit="card">'
        f'<div class="og-top">{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'<p class="og-foot" data-fit="footer">A CABINET IN THE ARCADE · NO TIMER · NO SCORE · stimpunks.world</p>'
        f'</div>',
        f"A flat near-black screen ruled with faint scanlines. \u201c{p['h1text']}\u201d in a "
        f"large gold pixel face, and under it: {p['desc_plain']} Along the foot, in mint: a "
        f"cabinet in the Arcade, no timer, no score, stimpunks.world. On the right stands Esmx "
        f"the Porkypine \u2014 a pink pig-porcupine with a green snout and belly, an earring in "
        f"one ear and a chunk missing from the other \u2014 with a full rainbow mane. Three "
        f"loose quills in gold, blue and pink drift across the screen around them.",
    )


def card_otter(p):
    frond = ('<svg class="og-frond" viewBox="0 0 40 300" style="left:%s;height:%s"><path d="M20 300 '
             'C 6 230, 32 190, 18 130 C 8 86, 28 50, 20 4" fill="none" stroke="#6FB050" stroke-width="7" '
             'stroke-linecap="round"/><path d="M20 250 q16 -12 20 2 M20 180 q-16 -12 -20 2 '
             'M20 110 q16 -12 20 2 M20 56 q-16 -12 -20 2" fill="none" stroke="#7ABF5A" stroke-width="5" '
             'stroke-linecap="round"/></svg>')
    scene = ('<div class="og-scene" aria-hidden="true"><div class="og-waterline"></div>'
             + frond % ("64%", "62%") + frond % ("80%", "50%") + frond % ("94%", "66%")
             + p["otter"] + '</div>')
    return (
        p["ottdefs"] + scene,
        f'<div class="og og--otter" data-fit="card">'
        f'<div class="og-top">{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'<p class="og-foot" data-fit="footer">NOBODY HAS TO WATCH · stimpunks.world</p>'
        f'</div>',
        f"A kelp bay seen from the side, ruled with faint scanlines: lighter green-blue water "
        f"above a pale green waterline, darker below, and three kelp stipes rising from the "
        f"bottom. \u201c{p['h1text']}\u201d in a large gold pixel face, and under it: "
        f"{p['desc_plain']} Along the foot, in green: nobody has to watch, "
        f"stimpunks.world. On the right a sea otter floats on its back at the surface, "
        f"pale belly up and paws on its chest.",
    )


def card_pebble(p):
    # The nest is drawn here because pebbling.js builds the ring at runtime and
    # there is nothing in the page to lift. The penguin IS lifted, drawing and
    # defs both.
    ring = '<ellipse cx="50" cy="58" rx="40" ry="17" fill="none" stroke="#1E2833" stroke-width="3"/>'
    import math as _m
    for _k in range(9):
        _a = _m.pi * 2 * (_k / 9)
        ring += (f'<ellipse cx="{50 + _m.cos(_a) * 40:.1f}" cy="{58 + _m.sin(_a) * 17:.1f}" '
                 'rx="8" ry="6" fill="#A69C90" stroke="#1E2833" stroke-width="2.6"/>')
    for _i, _f in enumerate(("#E8A874", "#6FBFA4", "#EDE9E2")):
        ring += (f'<ellipse cx="{34 + _i * 16}" cy="60" rx="7" ry="5.5" fill="{_f}" '
                 'stroke="#1E2833" stroke-width="2.4"/>')
    scene = ('<div class="og-scene" aria-hidden="true">'
             f'<svg class="og-nest" viewBox="0 0 100 80" style="left:64%;top:93%">{ring}</svg>'
             + p["peng"] + '</div>')
    return (
        p["pengdefs"] + scene,
        f'<div class="og og--pebble" data-fit="card">'
        f'<div class="og-top">{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'<p class="og-foot" data-fit="footer">NOTHING IS COUNTED · stimpunks.world</p>'
        f'</div>',
        f"A pale card: an overcast sky over a band of grey-blue sea over a shingle beach, ruled "
        f"with faint scanlines. \u201c{p['h1text']}\u201d in a large dark pixel face \u2014 the only "
        f"card on this site that sets its type dark on light \u2014 and under it: {p['desc_plain']} "
        f"Along the foot: nothing is counted, stimpunks.world. On the right "
        f"a penguin stands beside a nest made of a ring of stones, with a broken shell, a piece of "
        f"sea glass and a pale pebble inside it.",
    )


def card_latibulum(p):
    # NO AMBIENT MARKUP, and for the opposite reason to the campground's. That
    # field has no ambient layer to draw; this room's lamp IS the ground rather
    # than a thing floating over it, so it belongs to the body in CARD_CSS and
    # not to a div. The one drawing on the card is the door, lifted whole.
    return (
        "",
        f'<div class="og og--burrow" data-fit="card">'
        f'<p class="eyebrow">A DOOR ON THE STREET \u00b7 A HILL BEHIND IT</p>'
        f'<div class="og-head">{p["roundel"]}'
        f'<div>{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>'
        f'</div>'
        f'<div class="og-plaster" data-fit="wall">'
        f'<b>A burrow of belonging for burnouts.</b><span>stimpunks.world</span>'
        f'</div>',
        f"A dark earth-brown card lit by a low lamp. Small capitals reading a door "
        f"on the street, a hill behind it, then a drawing of a round green door in "
        f"a wooden frame with a brass knob in the middle of it, and beside it "
        f"\u201c{p['h1text']}\u201d in a soft cream slab serif with the line: "
        f"{p['desc_plain']} Along the whole foot of the card, a band of lamplit "
        f"plaster carrying, in dark brown: A burrow of belonging for burnouts. "
        f"stimpunks.world.",
    )


def card_jungle(p):
    # The canopy goes INSIDE the card rather than behind it, because it is the
    # roof and a roof is the first thing you are under rather than a texture you
    # are over. Every other room's ambient layer is a wash; this one is a thing.
    return (
        "",
        f'<div class="og og--jungle" data-fit="card">'
        f'{p["canopy"]}'
        f'<p class="eyebrow">A DOOR ON THE STREET \u00b7 A CANOPY BEHIND IT</p>'
        f'<div class="og-head">'
        f'<div>{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-aperture"><i></i><b>LIVE</b></div>'
        f'</div>'
        f'<p class="og-foot" data-fit="footer">NO RUNTIME \u00b7 NOTHING ENDS \u00b7 stimpunks.world</p>'
        f'</div>',
        f"A deep wet-green card with a band of overlapping dark leaves hanging "
        f"across the top of it and one shaft of pale gold light coming down "
        f"through them. Small magenta capitals reading a door on the street, a "
        f"canopy behind it, then \u201c{p['h1text']}\u201d in a large cream serif "
        f"whose strokes swell as they curve, and under it: {p['desc_plain']} To "
        f"the right, a leaf-shaped aperture cut out of the dark \u2014 two pointed "
        f"corners and two round ones \u2014 with an orange dot and the word LIVE in "
        f"it. Along the foot, in green capitals: no runtime, nothing ends, "
        f"stimpunks.world.",
    )


def card_den(p):
    # The carpet runs off both sides and sits along the foot, because that is
    # where it is in the room: the brightest thing in the place, and underfoot.
    return (
        "",
        f'<div class="og og--den" data-fit="card">'
        f'<p class="eyebrow">BEHIND THE JUNGLE ROOM \u00b7 THE OTHER JUNGLE ROOM</p>'
        f'<div class="og-head">{p["falls"]}'
        f'<div>{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>'
        f'</div>'
        f'<div class="og-shag" data-fit="carpet">'
        f'<b>Sixteen cuts, and all of them say how long.</b><span>stimpunks.world</span>'
        f'</div>',
        f"A dark brown card, panelled like a wall and lit low from one side. Small "
        f"jade capitals reading behind the jungle room, the other jungle room, then a "
        f"drawing of a wall of cut fieldstone with green water falling down it into a "
        f"pool, and beside that \u201c{p['h1text']}\u201d in an enormous flat slab face "
        f"with the line: {p['desc_plain']} Across the whole foot of the card, behind a "
        f"thick wooden edge, a band of bright green shag carpet carrying, in dark brown: "
        f"Sixteen cuts, and all of them say how long. stimpunks.world.",
    )


def card_mopery(p):
    # The spines are LIFTED from the page's first bookcase rather than written
    # here, the same way the burrow's door and the campground's stream are: a
    # card that typed its own titles could show a book the shop does not have,
    # in the one asset nobody opens. The candles are drawn here because they run
    # along the top of a card and along a bookcase in the room.
    return (
        "",
        f'<div class="og og--mopery" data-fit="card">'
        f'<div class="og-candles" data-fit="candles">'
        + "".join('<span class="og-candle"></span>' for _ in range(9)) +
        f'</div>'
        f'<div class="og-head">{p["spines"]}'
        f'<div>{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>'
        f'<p class="og-foot" data-fit="footer">NOTHING PLAYS UNTIL YOU PRESS PLAY '
        f'\u00b7 stimpunks.world</p>'
        f'</div>',
        f"A blue-black card, cold as stone. Along the top, a row of small lit "
        f"candles whose glow stops a short way from each flame. Beneath them a "
        f"shelf of coloured book spines standing on a dark board, and beside it "
        f"\u201c{p['h1text']}\u201d in a battered gilt seventeenth-century serif "
        f"with the line: {p['desc_plain']} Along the foot, in small letters: "
        f"nothing plays until you press play. stimpunks.world.",
    )


def card_oracle(p):
    # THE PICTURES ARE THE ACTUAL CARDS, at ../ because this renders from a
    # temporary directory inside the repository. A drawn stand-in would have
    # been easier and would have made the one asset nobody reviews the only
    # place on the site where the deck is not the deck.
    return (
        "",
        f'<div class="og og--oracle" data-fit="card">'
        f'<div class="og-fan" data-fit="fan">'
        f'<img src="../oracle/melencolia.webp" alt="">'
        f'<img src="../oracle/moon-full.webp" alt="">'
        f'<img src="../oracle/meryon-vampire.webp" alt="">'
        f'</div>'
        f'<div class="og-cutline" data-fit="rule"><i></i><b></b><i></i></div>'
        f'{p["h1"]}'
        f'<p class="og-ask">It asks. It does not answer.</p>'
        f'<p class="og-foot" data-fit="footer">ENGRAVINGS FROM 1514 TO 1891 '
        f'\u00b7 PUBLIC DOMAIN \u00b7 stimpunks.world</p>'
        f'</div>',
        f"A warm ash-grey card with no light source in it. Three narrow cards sit "
        f"in a row across the middle, each a dark rectangle holding a pale old "
        f"engraving \u2014 a winged figure among scattered tools, the full moon, and "
        f"a horned stone gargoyle leaning on its hands. Under them a thin cut rule "
        f"with a small brass lozenge in the middle, then \u201c{p['h1text']}\u201d "
        f"in wide inscriptional Roman capitals cut in bone white, and beneath that, "
        f"in vermilion italic: it asks, it does not answer. Along the foot: "
        f"engravings from 1514 to 1891, public domain, stimpunks.world.",
    )


def card_doom(p):
    # THE FIRST TWO ITEMS ARE LIFTED FROM THE FEED, dateline and headline both,
    # so the card cannot advertise a story the scroll does not carry -- and so
    # that when something newer goes on the top of the feed the card follows it
    # without anybody remembering to.
    return (
        "",
        f'<div class="og og--doom" data-fit="card">'
        f'<div class="og-roll" data-fit="roll">'
        f'<div class="og-curl"></div>'
        f'<div class="og-body">'
        f'{p["h1"]}'
        f'<div class="og-double"></div>'
        f'{p["stories"]}'
        f'</div>'
        f'<div class="og-curl og-curl--foot"></div>'
        f'</div>'
        f'<p class="og-foot" data-fit="footer">Public domain poems of doom, newest '
        f'first, back to {p["doom_oldest"]} \u00b7 stimpunks.world</p>'
        f'</div>',
        f"A dark desk with a long sheet of foxed grey newsprint unrolled across it, "
        f"curling at the top and bottom edges. Across the top of the sheet, in heavy "
        f"blackletter, \u201c{p['h1text']}\u201d, over a double rule. Below it two "
        f"feed entries in a serif column, each with a small dark-red dateline above "
        f"a bold headline: {p['stories_alt']}. Along the foot of the card, off the "
        f"paper and on the desk: public domain poems of doom, newest first, back to "
        f"{p['doom_oldest']}. stimpunks.world.",
    )


def card_guild(p):
    # THE CLASSES ARE READ OFF THE BOARD rather than typed here, the campground's
    # rule: if a class is never posted, the card does not advertise it, and if a
    # fourth one is ever added the card follows without anybody remembering to.
    # There is no count of jobs on this card and there is not going to be one --
    # a total on the face of a board whose first house rule is that nothing is
    # scored would be the scoreboard arriving in the one asset nobody reviews.
    return (
        "",
        f'<div class="og og--guild" data-fit="card">'
        f'<div class="og-sheet">'
        f'<div class="og-head">'
        f'<p class="og-docket"><span>Job board</span><span>Hints at every job</span>'
        f'<span>No score kept</span></p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="og-grid">{p["classes"]}</div>'
        f'<div class="og-stampwrap">'
        f'<p class="og-foot">stimpunks.world</p>'
        f'<p class="og-stamp">DONE</p>'
        f'</div>'
        f'</div>'
        f'</div>',
        f"A flat manila card with a thick black bar across the top, ruled like a "
        f"printed form and with nothing on it tilted or overlapping. Small spaced "
        f"capitals reading job board, hints at every job, no score kept, then "
        f"\u201c{p['h1text']}\u201d in a heavy woodtype face over a rule, and the "
        f"line: {p['desc_plain']} Under that, ruled rows giving the difficulty "
        f"classes: {p['classes_alt']}. At the foot, stimpunks.world on the left and "
        f"the word DONE on the right in vermilion inside a double-ruled box, pressed "
        f"square.",
    )


def card_feed(p):
    # THE ROWS ARE THE ROOM'S OWN RULES AND NOT FOUR REAL ARRIVALS, deliberately.
    # A card is a PNG rendered once and then linked to for months, and the board
    # in the room is re-set every time somebody runs the puller -- so four real
    # titles and a real date baked into an image would be a snapshot of a
    # snapshot, going stale at a rate nobody can see, in the one asset that is
    # never reviewed. make-jungle.py refuses a runtime on a live cam for the
    # identical reason: do not publish a number that is wrong tomorrow and
    # authoritative-looking in the meantime. So the machine on the card is
    # lettered with what is permanently true of it.
    rows = [
        ("One wire", "per feed, off our own RSS"),
        ("A title", "a date, and where it goes"),
        ("Never", "the words themselves"),
        ("Set at", "a time, and it says which"),
    ]
    flaps = "".join(
        f'<p class="og-fdrow"><span class="og-fdcell">{a}</span>'
        f'<span class="og-fddest">{b}</span>'
        f'<span class="og-fdseam"></span></p>'
        for a, b in rows
    )
    return (
        "",
        f'<div class="og og--feed" data-fit="card">'
        f'<div class="og-fdtext">'
        f'<p class="og-kicker">The concourse</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot">stimpunks.world</p>'
        f'</div>'
        f'<div class="og-fdboard">'
        f'<p class="og-fdname">Arrivals</p>'
        f'{flaps}'
        f'<p class="og-fdplate">The board is not the railway</p>'
        f'</div>'
        f'</div>',
        f"A dark concourse. On the left, small spaced monospaced capitals reading "
        f"the concourse, then \u201c{p['h1text']}\u201d in very wide squared "
        f"capitals, the line: {p['desc_plain']} and under it stimpunks.world in "
        f"green. On the right, a freestanding split-flap indicator board standing "
        f"on two metal legs and lit from inside, with a pale pool of its own light "
        f"on the floor beneath it. A nameboard across the top reads ARRIVALS, and "
        f"under it four machined rows, each a flap with a hairline seam across the "
        f"middle of its letters and an amber cell on the left: ONE WIRE, per site, "
        f"off their own feeds. A TITLE, a date, and where it goes. NEVER, the words "
        f"themselves. SET AT, a time, and it says which. On a plate along the foot "
        f"of the board: THE BOARD IS NOT THE RAILWAY.",
    )


def card_danny(p):
    # NO DRAWING OF DANNY, and that is the card's own version of the page's
    # rule: Danny belongs to DC Comics, so what is on this card is a road, and
    # a road is a thing nobody owns. The plate is the only made object on it.
    return (
        "",
        f'<div class="og og--danny" data-fit="card">'
        f'<p class="og-eyebrow">The street is named after somebody</p>'
        f'<div class="og-plate">{p["h1"]}</div>'
        f'<p class="og-tag">We borrowed the architecture</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">DANNY IS THE STREET '
        f'\u00b7 STIMPUNKS.WORLD</p>'
        f'<span class="og-road" aria-hidden="true"></span>'
        f'</div>',
        f"A card the colour of wet tarmac at night, with one pool of amber "
        f"street-lamp light falling across the top of it and no other colour "
        f"anywhere. Along the bottom edge, drawn from directly above: a broken "
        f"white centre line and a row of kerbstones with the joints cut into "
        f"them, both running off both sides of the card. Small grey capitals "
        f"read: The street is named after somebody. Under them, bolted to the "
        f"road, an enamel street nameplate with a double rule round it reading "
        f"\u201c{p['h1text']}\u201d in large cream capitals. Under the plate, "
        f"in amber capitals: We borrowed the architecture. Then, smaller: "
        f"{p['desc_plain']} Along the foot, in grey capitals: Danny is the "
        f"street, stimpunks.world.",
    )


def card_plain(p):
    return (
        "",
        f'<div class="og og--plain" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="og-kicker">STIMPUNKS.WORLD</p>'
        f'<div class="og-rule" aria-hidden="true"></div>'
        f'</div>'
        f'<div class="og-bottom">{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>',
        f"A dark indigo card, deliberately quiet. Small cyan capitals reading "
        f"stimpunks.world above a short pink rule, then “{p['h1text']}” in yellow "
        f"block capitals, and the line: {p['desc_plain']}",
    )


def card_outskirts(p):
    # NO AMBIENT MARKUP, the campground's reason arriving in the second area:
    # that page has no ambient layer at any dial setting and neither does this
    # one, so a card with a sparkle on it would be promising a road that moves.
    return (
        "",
        f'<div class="og og--outskirts" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="trailmark">PAST THE LAST STREETLIGHT · NO PAVEMENT FROM HERE</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<p class="og-foot" data-fit="footer">{p["turnings"]} · stimpunks.world</p>'
        f'<div class="og-weeds">{"<span></span>" * 22}</div>'
        f'</div>',
        f"A black card with a single bright bone-white bar down the left edge, "
        f"like a headlight catching the side of a sign. Small grey capitals "
        f"reading past the last streetlight, no pavement from here, then "
        f"“{p['h1text']}” in a fat rounded bone-coloured face of painted "
        f"capitals, and under it: {p['desc_plain']} Lower down, in the same painted "
        f"face in rust red: {p['turnings_alt']}, stimpunks.world. Along the very "
        f"bottom, a ragged row of dead grass silhouettes in dull khaki.",
    )


def card_caverns(p):
    # NO AMBIENT MARKUP: the passage has no ambient layer at any setting, and a
    # card that shimmered would be promising a rail that flickers.
    return (
        "",
        f'<div class="og og--caverns" data-fit="card">'
        f'<div class="og-top">'
        f'<p class="trailmark">UNDER THE STREET · LIFT AND STAIR · HOLD THE RAIL</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="og-rail"></div>'
        f'<p class="og-foot" data-fit="footer">{p["levels"]} · stimpunks.world</p>'
        f'</div>',
        f"A near-black card like the inside of a cave. Small grey capitals reading "
        f"under the street, lift and stair, hold the rail, then “{p['h1text']}” in a "
        f"wide, heavy face in warm white, and under it in pale grey: {p['desc_plain']} "
        f"Below that a single thin warm-white line runs straight across the card from "
        f"edge to edge, glowing softly onto the dark above and below it, like a "
        f"handrail with a light strip in it. Under the line, in plain bold warm white: "
        f"{p['levels_alt']}, stimpunks.world.",
    )


def card_frosty(p):
    # NO AMBIENT MARKUP: nothing in that room moves at any setting, and its own
    # tool refuses motion in its stylesheet.
    return (
        "",
        f'<div class="og og--frosty" data-fit="card">'
        f'<div class="og-wall">{p["frosty_wall"]}</div>'
        f'<div class="og-row"><div class="og-copy">'
        f'<p class="fro-over">Arlesglad Caverns, level B5</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="og-dial"><b>{p["frosty_f"]}°F</b><span>{p["frosty_c"]}°C</span></div></div>'
        f'<p class="og-foot" data-fit="footer">UNDER THE STREET · THE BOTTOM · stimpunks.world</p>'
        f'</div>',
        f"A very dark blue-grey card. Across the top, a band of wet rock scattered "
        f"with tiny points of warm light and duller grey beads, and no other light "
        f"anywhere. Small grey capitals reading Arlesglad Caverns, level B5, then "
        f"“{p['h1text']}” in a plain heavy sans in frosty white, and under it: "
        f"{p['desc_plain']} On the right, a round dial outlined in the same white "
        f"reading {p['frosty_f']}°F, and under that {p['frosty_c']}°C in grey. Along "
        f"the foot, in warm white: under the street, the bottom, stimpunks.world.",
    )


def card_breezy(p):
    # NO AMBIENT MARKUP: a card cannot be switched on, so nothing on it turns.
    return (
        "",
        f'<div class="og og--breezy" data-fit="card">'
        f'<div class="og-hall">{p["breezy_hall"]}</div>'
        f'<p class="bz-over">Arlesglad Caverns, behind Stay Frosty</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">A ROOM FULL OF FANS · NOTHING PLAYS UNTIL YOU SWITCH IT ON · stimpunks.world</p>'
        f'</div>',
        f"A pale cream card. Across the top, three ceiling fans hang on rods, each "
        f"with a small warm lamp under its blades and a soft pool of light beneath, "
        f"and under them three long wavy lines of pale grey-green drawn air. Small "
        f"grey capitals reading Arlesglad Caverns, behind Stay Frosty, then "
        f"“{p['h1text']}” in a round, open face in dark blue-grey, and under it: "
        f"{p['desc_plain']} Along the foot, in teal: a room full of fans, nothing "
        f"plays until you switch it on, stimpunks.world.",
    )


def card_mycelium(p):
    # NO AMBIENT MARKUP: nothing in the room moves and the lamps do not flicker.
    return (
        "",
        f'<div class="og og--mycelium" data-fit="card">'
        f'<div class="og-scene">{p["myc_scene"]}</div>'
        f'<p class="myc-over">Arlesglad Caverns, level B2</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">A MUSHROOM FARM AND A RESTAURANT · EVERYTHING GROWN HERE · stimpunks.world</p>'
        f'</div>',
        f"A dark kitchen card. Across the top, shelves stand in the dark with "
        f"mushrooms on them in their own colours, grey, pink, yellow, blue, white and "
        f"tan, and in front of them three heat lamps hang low over a steel counter, "
        f"each throwing a faint red cone onto a plate. Small grey capitals reading "
        f"Arlesglad Caverns, level B2, then “{p['h1text']}” in a soft, fat, rounded "
        f"serif in cream, and under it: {p['desc_plain']} Along the foot, in red: a "
        f"mushroom farm and a restaurant, everything grown here, stimpunks.world.",
    )


def card_bigsteep(p):
    # NO AMBIENT MARKUP: nothing in the cellar moves, no bubble rises.
    return (
        "",
        f'<div class="og og--bigsteep" data-fit="card">'
        f'<div class="og-scene">{p["bs_scene"]}</div>'
        f'<p class="bs-over">Arlesglad Caverns, level B1</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">EVERY POUR SAYS HOW STRONG IT IS · ALCOHOL-FREE FIRST · stimpunks.world</p>'
        f'</div>',
        f"A dark rock card. Across the top, racks of bottles, glass carboys and "
        f"small tanks stand against the rock, lit from behind so each one glows the "
        f"colour of what is in it: amber, straw, pale gold, deep red, black and "
        f"pink-red. Small grey capitals reading Arlesglad Caverns, level B1, then "
        f"“{p['h1text']}” in a heavy slab face in cream, and under it: {p['desc_plain']} "
        f"Along the foot, in pale gold: every pour says how strong it is, "
        f"alcohol-free first, stimpunks.world.",
    )


def card_rave(p):
    # THE RIG IS OFF ON THE CARD. A picture of the strobe going would be a
    # flash somebody met in a timeline without asking, which is the one thing
    # this room exists to prevent.
    return (
        "",
        f'<div class="og og--rave" data-fit="card">'
        f'<p class="rr-over">Turning 08, The Outskirts · hangar 8</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["rave_sub"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["rave_scene"]}</div>'
        f'</div>',
        f"A near-black card with a yellow and black hazard stripe along its top edge. Small "
        f"grey capitals reading turning 08, The Outskirts, hangar 8, then “{p['h1text']}” in a "
        f"huge condensed stencil face in safety yellow, and under it in bright green: "
        f"{p['rave_sub_plain']}. Then, in white: {p['desc_plain']} Along the foot, the inside of "
        f"an aircraft hangar at night: scaffolding climbing both walls in tiers with speaker "
        f"stacks and lights on every deck, a DJ booth raised on a tower in the middle with a "
        f"magenta front, tables and chairs at the edges of an empty floor with a yellow dashed "
        f"line painted on it, and thin green, magenta and cyan laser beams standing still in the "
        f"haze. Nothing on the card is flashing.",
    )


def card_cooldown(p):
    return (
        "",
        f'<div class="og og--cooldown" data-fit="card">'
        f'<p class="cool-over">Next to the ante-chamber at the Rebellion Rave Room</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["cool_scene"]}</div>'
        f'</div>',
        f"A dark blue-green card. A small grey line reading next to the ante-chamber at the "
        f"Rebellion Rave Room, then “{p['h1text']}” in a soft, round, chewy face in coral, and "
        f"under it in pale grey-white: {p['desc_plain']} Along the foot, a small lounge: a "
        f"dusty teal sofa with coral, mint and lilac cushions, a low table with two cups on it, "
        f"a plum armchair, a floor cushion, and on the right a vending machine with a lit pale "
        f"front full of small coloured packets, its light lying across the floor, with a water "
        f"cooler beside it. Every couch has a pale edge on the side facing the machine.",
    )


def card_watchroom(p):
    return (
        "",
        f'<div class="og og--watchroom" data-fit="card">'
        f'<p class="wr-over">Behind the Events door at Cavendish Coworking</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["wr_scene"]}</div>'
        f'</div>',
        f"A dark slate card. A small line in grey capitals reading behind the Events door at "
        f"Cavendish Coworking, then “{p['h1text']}” in a tall nineteenth-century serif, and under "
        f"it in pale grey: {p['desc_plain']} Along the foot, the round room under the lantern: a "
        f"column of pale light falling from a hatch in the ceiling onto a chart table with an open "
        f"book on it, a ladder going up into the light, a brass weight hanging on a chain by the "
        f"wall, and a small arched window with the sea at dusk and a far light on the horizon.",
    )


def card_oproom(p):
    return (
        "",
        f'<div class="og og--oproom" data-fit="card">'
        f'<p class="op-over">Behind the Operations door at Cavendish Coworking</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["op_scene"]}</div>'
        f'</div>',
        f"A near-black concrete card. A small line in grey capitals reading behind the Operations "
        f"door at Cavendish Coworking, then “{p['h1text']}” in squared capitals like an engraved "
        f"label, and under it in pale grey: {p['desc_plain']} Along the foot, a plant room: pipes "
        f"running across the wall painted green, blue and yellow, a red fire main coming down, "
        f"valves with brass tags hanging from them, a round gauge, a clipboard with a ruled log "
        f"sheet on it, and one bulb in a wire cage hanging from a pipe, its cage throwing lines of "
        f"shadow out across everything.",
    )


def card_edroom(p):
    return (
        "",
        f'<div class="og og--edroom" data-fit="card">'
        f'<p class="ed-over">Behind the Editorial door at Cavendish Coworking</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["ed_scene"]}</div>'
        f'</div>',
        f"A near-black card. A small line in grey capitals reading behind the Editorial door at "
        f"Cavendish Coworking, then “{p['h1text']}” in a heavy old-style serif, and under it in "
        f"pale grey: {p['desc_plain']} Along the foot, a light table glowing white in a dark "
        f"studio: two page spreads laid out on it with crop marks at their corners, text lines and "
        f"crossed-out picture boxes, a small colour bar in cyan, magenta, yellow and black, a "
        f"registration target, a magenta proofreader's mark in a margin, and a loupe lying on the "
        f"proofs, with a switched-off desk lamp overhead caught by the glow.",
    )


def card_whroom(p):
    return (
        "",
        f'<div class="og og--whroom" data-fit="card">'
        f'<p class="wh-over">Behind the Watering Hole door at Cavendish Coworking</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["wh_scene"]}</div>'
        f'</div>',
        f"A bleached pale sand card. A small line in brown capitals reading behind the Watering "
        f"Hole door at Cavendish Coworking, then “{p['h1text']}” in heavy dark-brown letters, and "
        f"under it: {p['desc_plain']} Along the foot, a desert pan at noon under a white sky: low "
        f"dunes, one pool of deep teal water with a round rock in it, and round it two gemsbok with "
        f"long straight horns, three zebras drinking, a giraffe splayed to drink, a file of gnus "
        f"coming in, two ostriches, a rhino and her calf, an elephant drinking with her trunk and "
        f"her calf beside her, a second giraffe browsing a flat-topped camel-thorn tree, and "
        f"springbok, one of them leaping, each with a black pool of shadow directly beneath it.",
    )


def card_cfroom(p):
    return (
        "",
        f'<div class="og og--cfroom" data-fit="card">'
        f'<p class="cf-over">Behind the Campfire door at Cavendish Coworking</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["cf_scene"]}</div>'
        f'</div>',
        f"A warm near-black card. A small line in grey capitals reading behind the Campfire door "
        f"at Cavendish Coworking, then “{p['h1text']}” in heavy wood-type capitals, and under it in "
        f"pale cream: {p['desc_plain']} Along the foot, a clearing at night: a small fire of "
        f"orange and gold in a ring of stones, a ring of logs round it each lit brown on the side "
        f"facing the fire, every log's shadow thrown outward away from it, black trees at the "
        f"edges, and smoke going straight up.",
    )


def card_cvroom(p):
    return (
        "",
        f'<div class="og og--cvroom" data-fit="card">'
        f'<p class="cv-over">Behind the Cave door at Cavendish Coworking</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["cv_scene"]}</div>'
        f'</div>',
        f"A deep blue card. A small line in pale blue capitals reading behind the Cave door at "
        f"Cavendish Coworking, then “{p['h1text']}” in wide pale letters, and under it: "
        f"{p['desc_plain']} Along the foot, a tunnel inside a glacier: an arch of deep blue ice, "
        f"its far wall glowing pale blue where the ice is thin, bands of layered ice, scallops cut "
        f"by the melt, one white crack, and icicles hanging along the arch.",
    )


def card_townhall(p):
    return (
        "",
        f'<div class="og og--townhall" data-fit="card">'
        f'<p class="th-over">Stimpunks Foundation &middot; a shopfront on the street</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["th_scene"]}</div>'
        f'</div>',
        f"A dark warm stone card. A small line in pale capitals reading Stimpunks Foundation, "
        f"a shopfront on the street, then “{p['h1text']}” in carved Roman capitals, and under it: "
        f"{p['desc_plain']} Along the foot, the inside of a round hall: a drum wall in shade with "
        f"dark arched doorways, each with a plaque over it, a floor of red and grey stone "
        f"rings, and one bright disc of sun lying on the floor.",
    )


def card_fbroom(p):
    return (
        "",
        f'<div class="og og--fbroom" data-fit="card">'
        f'<p class="fb-over">Through a door off the Town Hall</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["fb_scene"]}</div>'
        f'</div>',
        f"A pale aqua card. A small line in dark teal capitals reading through a door off the Town "
        f"Hall, then “{p['h1text']}” in round bold letters, and under it: {p['desc_plain']} Along the "
        f"foot, a round glass bowl of water on a sunny sill: a ring of round stones on the gravel "
        f"inside it with one gap at the front, a goldfish, a wider ring of shells round the foot of "
        f"the glass, and the sun bent by the water into bright tangled lines on the gravel and the sill.",
    )


def card_drroom(p):
    return (
        "",
        f'<div class="og og--drroom" data-fit="card">'
        f'<p class="dr-over">Through a door off the Town Hall</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["dr_scene"]}</div>'
        f'</div>',
        f"A dark blue-grey card. A small line in pale capitals reading through a door off the Town "
        f"Hall, then “{p['h1text']}” in heavy gilded capitals, and under it: {p['desc_plain']} Along "
        f"the foot, the room from inside: a shut door whose frosted pane glows with the light of the "
        f"hall behind it, the word DIRECTORS gilded on the glass and reading backwards, soft light "
        f"falling across the floor, and a round table with its chairs dark against it.",
    )


def card_bdroom(p):
    return (
        "",
        f'<div class="og og--bdroom" data-fit="card">'
        f'<p class="bd-over">Through a door off the Town Hall</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["bd_scene"]}</div>'
        f'</div>',
        f"A near-black card. A small line in pale capitals reading through a door off the Town Hall, "
        f"then “{p['h1text']}” in a high-contrast serif, and under it: {p['desc_plain']} Along the "
        f"foot, one long table seen down its length in a dark room, with the same small shaded lamp at "
        f"every seat down both sides, each throwing the same warm pool on the table, and the chairs "
        f"dark beyond its edge.",
    )


def card_mdroom(p):
    return (
        "",
        f'<div class="og og--mdroom" data-fit="card">'
        f'<p class="md-over">Through a door off the Town Hall</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["md_scene"]}</div>'
        f'</div>',
        f"A near-black card. A small line in pale capitals reading through a door off the Town Hall, "
        f"then “{p['h1text']}” in squared letters, and under it: {p['desc_plain']} Along the foot, a "
        f"dark room at night: bands of pink, gold, green, blue and violet light lying side by side on "
        f"the ceiling, fading as they spread, and below them one window, the street's colours glowing "
        f"at its foot, with a desk and a chair dark against the wall.",
    )


def card_neurohome(p):
    return (
        "",
        f'<div class="og og--nh" data-fit="card">'
        f'<div class="og-top"><p class="nh-eyebrow">{p["nh_over"]}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="nh-card-window"><div class="nh-frame">{p["nh_window"]}</div></div>'
        f'</div>',
        f"A pale meadow-green card. A small line in grey capitals reading {p['nh_over_plain']}, then "
        f"“{p['h1text']}” in a heavy serif, and under it: {p['desc_plain']} To the right, the room's front "
        f"window in a wooden frame: tall dark firs on either side, and beyond them the wide grey-blue "
        f"Columbia flecked with sun, a steel truss bridge humping over to a long flat green island with a "
        f"red barn, a small ferry crossing, and a white hall with a bell tower on a hill downriver.",
    )


def card_wbb(p):
    return (
        "",
        f'<div class="og og--wbb" data-fit="card">'
        f'<div class="wbb-lit">{p["h1"]}<p class="wbb-kept">{p["wbb_kept"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="wbb-window">{p["wbb_window"]}</div>'
        f'</div>',
        f"A dim brown card. On a slanted patch of amber light, “{p['h1text']}” in a tall, heavy serif, "
        f"a line in typewriter letters reading {p['wbb_kept_plain']}, and under it: {p['desc_plain']} To "
        f"the right, a window at dusk in a wooden frame: a sky going from violet to rose to orange, a low "
        f"sun on a dark mesa, a saguaro, and on the sill a monstera, a fern and a succulent in clay pots, "
        f"a stack of books, a glass jar and a small brass bell.",
    )


def card_ss(p):
    return (
        "",
        f'<div class="og og--ss" data-fit="card">'
        f'<div class="og-top"><div class="ss-sign">{p["h1"]}</div><p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="ss-card-hearth">{p["ss_hearth"]}</div>'
        f'</div>',
        f"A dark walnut-brown card. On the left, “{p['h1text']}” in tall amber Western slab letters like a "
        f"saloon sign, and under it in cream: {p['desc_plain']} On the right, the inside of the saloon: plank "
        f"walls, a stone fireplace with a low fire, two oil lamps burning on the wooden mantle, a rocking chair "
        f"with a red quilted cushion on the left beside a small table, and a big table and a porch swing piled "
        f"with cushions on the right.",
    )


def card_sandbox(p):
    return (
        "",
        f'<div class="og og--sb" data-fit="card">'
        f'<div class="sb-laptop"><div class="sb-lid"><div class="sb-screen">{p["sb_titlebar"]}'
        f'<div class="sb-screen-body">{p["h1"]}<p class="og-lede">{p["desc"]}</p>'
        f'<p class="sb-prompt">{p["sb_prompt"]}</p></div></div></div>'
        f'<div class="sb-deck" aria-hidden="true"></div>{p["sb_dune"]}</div>'
        f'<div class="og-sb-castle">{p["sb_castle"]}</div>'
        f'</div>',
        f"A dark brown-black card, the colour of sand in shadow after sundown. On the left, an open laptop "
        f"glowing pale blue: a window with three round buttons and the words {p['sb_title_plain']}, and in it "
        f"“{p['h1text']}” in round letters, then in typewriter letters: {p['desc_plain']} Under that, a prompt "
        f"reading {p['sb_prompt_plain']}, and a cursor. The laptop stands on a dune of sand lit by its screen. "
        f"To the right, a sandcastle with towers, walls and a flag, a bucket and a spade on one side and a "
        f"beach ball on the other.",
    )


def card_esroom(p):
    return (
        "",
        f'<div class="og og--esroom" data-fit="card">'
        f'<p class="es-over">Through a door off the Town Hall</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["es_scene"]}</div>'
        f'</div>',
        f"A near-black card. A small line in pale capitals reading through a door off the Town Hall, "
        f"then “{p['h1text']}” in tall condensed capitals, and under it: {p['desc_plain']} Along the "
        f"foot, a dark room with its door shut, a green EXIT sign lit over it and its green falling on "
        f"the door and the floor, and a few chairs drawn up close round a small table, each with a green "
        f"edge on the side facing the sign.",
    )


def card_mud(p):
    return (
        "",
        f'<div class="og og--mud" data-fit="card">'
        f'<p class="mud-sign__over">{p["mud_over"]}</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-scene">{p["mud_view"]}</div>'
        f'</div>',
        f"A dark mud-grey card. Small pale capitals reading {p['mud_over_plain']}, then "
        f"“{p['h1text']}” in a large, pale, old-style serif, and under it in grey-white: "
        f"{p['desc_plain']} Along the foot, a wide flat estuary at low tide seen from the "
        f"back step under a pale overcast sky: a dark line of far shore with a small island "
        f"and a black-and-white striped beacon on it, channels of water lying in the dark mud "
        f"and shining with the sky, a line of posts going out across the mud towards the "
        f"island, a heron standing dark in a channel on the right, and reeds in the "
        f"foreground on the left.",
    )


def card_glowgo(p):
    # NO AMBIENT MARKUP: a card cannot be charged, so nothing on it fades.
    return (
        "",
        f'<div class="og og--glowgo" data-fit="card">'
        f'<div class="og-scene">{p["gg_scene"]}</div>'
        f'<p class="gg-over">Arlesglad Caverns, level B3</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">EVERY COLOUR GLOW COMES IN · NOTHING FOR SALE · stimpunks.world</p>'
        f'</div>',
        f"A near-black card. Across the top, two dark shelves with glow-in-the-dark "
        f"toys on them just charged, each glowing a different colour: a green star, an "
        f"aqua ball, a blue dinosaur, a white moon, a violet bat, yellow putty, pink "
        f"beads, orange dice, a red keyring and a green glow stick, with two toys still "
        f"dark. Small grey capitals reading Arlesglad Caverns, level B3, then "
        f"“{p['h1text']}” in a round, fat, moulded face in pale lilac-white, and under "
        f"it: {p['desc_plain']} Along the foot, in green: every colour glow comes in, "
        f"nothing for sale, stimpunks.world.",
    )


def card_lagoon(p):
    # THE SCREEN IS BLANK, and that is a decision rather than a shortcut. What
    # is actually on it is a playlist we keep adding to, so a card showing a
    # frame of anything would be promising one particular thing -- the same
    # reason the room's own screen carries no runtime. A lit empty rectangle is
    # the true picture.
    return (
        "",
        f'<div class="og og--lagoon" data-fit="card">'
        f'<div class="og-top">'
        f'<div class="og-words">'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["billsub"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>'
        f'<div class="og-marquee">'
        f'<div class="og-plate"></div><div class="og-legs"></div>'
        f'</div>'
        f'</div>'
        f'<div class="og-water" data-fit="water">{"<span></span>" * 9}</div>'
        f'</div>',
        f"A near-black card. On the left, “{p['h1text']}” in a large acid-green "
        f"horror-poster face with the letters dripping, and under it in the same "
        f"dripping face in bone white: {p['billsub_plain']} Then, in a plain "
        f"grotesque: {p['desc_plain']} On the right, a blank bone-white drive-in "
        f"screen in a dark red frame, standing on two pale legs. Along the bottom, "
        f"a band of black water edged in acid green with a row of short dark red "
        f"posts standing up out of it.",
    )


def card_sithen(p):
    # THE RING IS DRAWN HERE RATHER THAN LIFTED, and it is the one card in this
    # file that redraws its room's own picture on purpose. The page's mound is
    # wide and shallow because you are looking across a field at it; a card is
    # 1200x630 and the same drawing at that ratio would put the horizon
    # somewhere a horizon is not. Same object, same inks, its own proportions.
    return (
        "",
        f'<div class="og og--sithen" data-fit="card">'
        f'<p class="og-over">Turning 02 &middot; The Outskirts &middot; the door is not opened</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["moundsub"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-horizon" data-fit="horizon">'
        f'<svg viewBox="0 0 1200 150" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="1052" cy="30" r="17" fill="#EDEAF2" opacity=".85"/>'
        f'<circle cx="1052" cy="30" r="29" fill="#EDEAF2" opacity=".07"/>'
        f'<path d="M0 108 Q160 100 320 104 Q480 108 640 101 Q800 95 960 103 Q1080 109 1200 103 '
        f'L1200 150 L0 150 Z" fill="#14121B"/>'
        f'<path d="M416 108 Q484 44 600 42 Q718 40 784 107 Z" fill="#1A1822" '
        f'stroke="#6E6880" stroke-width="2.2"/>'
        f'<path d="M600 42 L600 2 M600 22 L578 4 M600 22 L622 4" stroke="#6E6880" '
        f'stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M470 106 L470 60 M470 80 L452 64 M470 80 L488 64" stroke="#6E6880" '
        f'stroke-width="1.7" stroke-linecap="round"/>'
        f'<path d="M732 106 L732 62 M732 82 L714 66 M732 82 L750 66" stroke="#6E6880" '
        f'stroke-width="1.7" stroke-linecap="round"/>'
        f'<circle cx="578" cy="2" r="3.4" fill="#EDEAF2" opacity=".8"/>'
        f'<circle cx="623" cy="2" r="3.4" fill="#EDEAF2" opacity=".8"/>'
        f'<circle cx="452" cy="62" r="3" fill="#EDEAF2" opacity=".75"/>'
        f'<circle cx="489" cy="62" r="3" fill="#EDEAF2" opacity=".75"/>'
        f'<circle cx="714" cy="64" r="3" fill="#EDEAF2" opacity=".75"/>'
        f'<circle cx="751" cy="64" r="3" fill="#EDEAF2" opacity=".75"/>'
        f'<path d="M0 124 Q200 117 400 121 Q600 125 800 118 Q1000 112 1200 119" '
        f'stroke="#6E6880" stroke-width="1" fill="none" opacity=".35"/>'
        f'</svg></div>'
        f'</div>',
        f"A cold grey-violet card with no warm colour on it. Small lilac capitals reading "
        f"turning 02, The Outskirts, the door is not opened, then "
        f"“{p['h1text']}” in a very thin, widely spaced display serif in "
        f"off-white, and under it in the same thin face in pale lilac: "
        f"{p['moundsub_plain']} Then, in a plain reading serif: {p['desc_plain']} Across "
        f"the bottom, a low horizon with a ring of banked earth standing on it, three bare "
        f"thorn trees growing out of the bank with small white blossoms on their branches, "
        f"and a full moon low in the sky to the right.",
    )


def card_covenstead(p):
    # THE CHINA IS THE CARD. Drawn rather than lifted, because the page's own
    # shelf is 900x140 and this box is a different shape -- same objects, same
    # three glazes, its own proportions, which is the call sithen's card made.
    # Every cup is a different shape as well as a different colour: three
    # identical outlines in three inks would be a matching set that had been
    # painted over, which is the opposite of what this room is about.
    return (
        "",
        f'<div class="og og--covenstead" data-fit="card">'
        f'<p class="og-over">On the street &middot; nobody is initiated</p>'
        f'{p["h1"]}'
        f'<p class="og-greet">{p["greeting"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-bench" data-fit="bench">'
        f'<svg viewBox="0 0 1200 150" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="M0 112 H1200" stroke="#5E5048" stroke-width="3"/>'
        f'<path d="M0 112 H1200 V122 H0 Z" fill="#5E5048" opacity=".22"/>'
        f'<path d="M104 112 V64 q0 -13 16 -13 h36 q16 0 16 13 v48 Z" fill="none" '
        f'stroke="#2F5E86" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M172 70 q22 4 22 15 q0 12 -22 15" fill="none" stroke="#2F5E86" stroke-width="3"/>'
        f'<path d="M110 80 h60" stroke="#2F5E86" stroke-width="1.8" opacity=".6"/>'
        f'<path d="M300 112 V58 h70 v54 Z" fill="none" stroke="#41643A" stroke-width="3.2" '
        f'stroke-linejoin="round"/>'
        f'<path d="M370 66 q21 5 21 16 q0 11 -21 14" fill="none" stroke="#41643A" stroke-width="3"/>'
        f'<path d="M306 86 h58" stroke="#41643A" stroke-width="1.8" opacity=".6"/>'
        f'<path d="M486 112 q-6 -46 36 -46 q42 0 36 46 Z" fill="none" stroke="#A1384A" '
        f'stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M560 80 q19 6 18 15 q-1 10 -19 11" fill="none" stroke="#A1384A" stroke-width="3"/>'
        f'<path d="M676 112 V80 q0 -11 14 -11 h42 q14 0 14 11 v32 Z" fill="none" '
        f'stroke="#2F5E86" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<ellipse cx="711" cy="69" rx="35" ry="7" fill="none" stroke="#2F5E86" stroke-width="2.6"/>'
        f'<path d="M846 112 V54 q0 -12 15 -12 h30 q15 0 15 12 v58 Z" fill="none" '
        f'stroke="#A1384A" stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M906 64 q22 5 22 17 q0 12 -22 15" fill="none" stroke="#A1384A" stroke-width="3"/>'
        f'<path d="M852 78 h54" stroke="#A1384A" stroke-width="1.8" opacity=".6"/>'
        f'<path d="M1012 112 q-4 -40 34 -40 q38 0 34 40 Z" fill="none" stroke="#41643A" '
        f'stroke-width="3.2" stroke-linejoin="round"/>'
        f'<path d="M1082 86 q18 6 17 14 q-1 8 -18 9" fill="none" stroke="#41643A" stroke-width="3"/>'
        f'<path d="M16 112 V76 h42 v36 Z" fill="none" stroke="#41643A" stroke-width="2.8" '
        f'stroke-linejoin="round"/>'
        f'<path d="M22 100 q15 -8 30 0" fill="none" stroke="#41643A" stroke-width="1.8" opacity=".7"/>'
        f'<path d="M1146 112 V72 q0 -10 13 -10 h20 q13 0 13 10 v40 Z" fill="none" '
        f'stroke="#2F5E86" stroke-width="2.8" stroke-linejoin="round"/>'
        f'</svg></div>'
        f'</div>',
        f"A warm limewashed card, the colour of old distemper, with a patch of afternoon "
        f"light on it. Small brown capitals reading on the street, nobody is initiated, then "
        f"\u201c{p['h1text']}\u201d in a heavy serif in dark brown. Under it the greeting "
        f"{p['greeting_plain']} set in three different colours, one clause each: willow "
        f"blue, sage green, then rose. Then, in a plain sans: {p['desc_plain']} Across the "
        f"bottom, the edge of a dresser shelf with eight pieces of crockery standing on it "
        f"\u2014 mugs, a jug, a teapot, a bowl \u2014 every one a different shape and "
        f"drawn in one of the three colours, and no two alike.",
    )


def card_nothing_for_sale(p):
    # THE RING AND THE SUBTITLE ARE LIFTED FROM THE PAGE.
    return (
        "",
        f'<div class="og og--nothing-for-sale" data-fit="card">'
        f'<p class="og-over">Turning 07 &middot; The Outskirts &middot; the only free market on the road</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["nfssub"]}</p>'
        f'<div class="og-ring">{p["ring"]}</div>'
        f'</div>',
        f"A very dark card, the colour of a gravel lay-by at night. Small grey capitals "
        f"reading turning 07, The Outskirts, the only free market on the road, then "
        f"\u201c{p['h1text']}\u201d in large, neat hand-lettered capitals. Then, in pale "
        f"grey: {p['nfssub_plain']} Across the bottom, a ring of dark parked cars with their "
        f"headlights on, pointing into a lit clearing; no two lamps are the same colour, "
        f"warm, cold white and yellow. In the middle stand three trestle tables with small "
        f"things on them and a cardboard sign on each, and every table throws a whole fan "
        f"of shadows across the ground, one for every car.",
    )


def card_repeater(p):
    # THE RIDGE AND THE SUBTITLE ARE LIFTED FROM THE PAGE.
    return (
        "",
        f'<div class="og og--repeater" data-fit="card">'
        f'<p class="og-over">Turning 06 &middot; The Outskirts &middot; as far as the road goes</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["rpsub"]}</p>'
        f'<div class="og-ridge">{p["ridge"]}</div>'
        f'</div>',
        f"A very dark, warm grey card, the colour of low cloud at night. Small grey capitals "
        f"reading turning 06, The Outskirts, as far as the road goes, then "
        f"\u201c{p['h1text']}\u201d in wide off-white capitals. Then, in pale grey: "
        f"{p['rpsub_plain']} Across the bottom, a black ridge against a dull amber glow along "
        f"the horizon, with tiny distant lights scattered along it and a brighter smear of a "
        f"town far off to the left. On the ridge a lattice radio mast rises up off the top of "
        f"the drawing into the dark, held by guy wires, with a small hut at its foot. "
        f"Everything on the ridge is a black silhouette; the only light of its own is one "
        f"small steady red lamp partway up the mast.",
    )


def card_small_hours(p):
    # THE DINER AND THE SUBTITLE ARE LIFTED FROM THE PAGE.
    return (
        "",
        f'<div class="og og--small-hours" data-fit="card">'
        f'<p class="og-over">Turning 05 &middot; The Outskirts &middot; the lights are on</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["shsub"]}</p>'
        f'<div class="og-diner">{p["diner"]}</div>'
        f'</div>',
        f"A very dark blue-black card, the colour of a car park at night. Small grey capitals "
        f"reading turning 05, The Outskirts, the lights are on, then \u201c{p['h1text']}\u201d "
        f"in a rounded, streamlined off-white face like diner signage. Then, in pale grey: "
        f"{p['shsub_plain']} Across the bottom, a long low diner seen from the dark car park: a "
        f"band of bright white plate-glass windows all along its side, a teal counter and red "
        f"stools and booths inside, a round clock on the back wall with no hands, a steady red "
        f"neon sign on the roof reading OPEN, and the windows' light lying out across the "
        f"tarmac in pale shapes. Nobody is drawn.",
    )


def card_dance_punks(p):
    # THE CROWD AND THE SUBTITLE ARE LIFTED FROM THE PAGE, so the card cannot
    # describe a party the room does not throw.
    return (
        "",
        f'<div class="og og--dance-punks" data-fit="card">'
        f'<p class="og-over">Turning 04 &middot; The Outskirts &middot; you cannot hear it from the road</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["dpsub"]}</p>'
        f'<div class="og-crowd">{p["crowd"]}</div>'
        f'</div>',
        f"A near-black card, the colour of an unlit runway at night. Small grey capitals "
        f"reading turning 04, The Outskirts, you cannot hear it from the road, then "
        f"\u201c{p['h1text']}\u201d in a very wide, heavy off-white face. Then, in pale grey: "
        f"{p['dpsub_plain']} Across the bottom, a crowd of dancers seen from behind on an old "
        f"airstrip, the runway's faded centre line running away to the horizon between "
        f"them. Nobody's face can be seen. Every dancer wears headphones glowing one of three "
        f"colours, blue, orange or white, with a soft halo of the same colour round their "
        f"head, and those small lights are the only light anywhere on the card.",
    )


def card_picture_house(p):
    # THE AUDITORIUM IS LIFTED FROM THE PAGE and the lede is the page's own
    # og:description, so the card cannot say what the room does not.
    return (
        "",
        f'<div class="og og--picture-house" data-fit="card">'
        f'<p class="og-over">On the street &middot; a picture house</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-house">{p["house"]}</div>'
        f'</div>',
        f"A deep red velvet card, the colour of a picture house with the lights on. Small "
        f"pale capitals reading on the street, a picture house, then \u201c{p['h1text']}\u201d "
        f"in a cream Art Deco display face. Then, in cream: {p['desc_plain']} Across the "
        f"bottom, a drawing of the auditorium from the back row with the house lights up: a "
        f"pale screen in a stepped brass frame with a lit lightbulb drawn on it and a gold "
        f"infinity symbol above, red curtains either side, warm bulbs glowing in brass "
        f"sconces down both walls, and rows of seats in darker red. In the aisle there is a "
        f"floor cushion; ear defenders hang on one seat and a tub of popcorn sits on "
        f"another. Nothing in it is blue.",
    )


def card_laughingstock(p):
    # THE STAGE IS LIFTED FROM THE PAGE and the lede is the page's own
    # og:description, so the card cannot say what the room does not.
    return (
        "",
        f'<div class="og og--laughingstock" data-fit="card">'
        f'<p class="og-over">On the street &middot; a comedy club</p>'
        f'{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-stage">{p["stage"]}</div>'
        f'</div>',
        f"A near-black card, the dark of a comedy club seen from the back of the room. "
        f"Small grey capitals reading on the street, a comedy club, then "
        f"\u201c{p['h1text']}\u201d in a large glowing script in pale neon blue. Then, in "
        f"cream: {p['desc_plain']} Across the bottom, a drawing of the stage: a dark brick "
        f"wall with one hard-edged oval of spotlight on it, where the bricks show red. In "
        f"the light stand an empty microphone on its stand and a bar stool with a glass of "
        f"water on it, both throwing their shadows straight back onto the brick. Nobody is "
        f"on stage. A ramp with a handrail runs up to the stage from the left, and the edges "
        f"of two empty cabaret tables sit in the dark at the bottom.",
    )


def card_samefood(p):
    # THE TABLE IS LIFTED FROM THE PAGE, and so is the specials line, and the
    # lede is the page's own og:description, so the card cannot say what the
    # room does not. The alt describes the drawing, which is aria-hidden on the
    # page and said there in words by the window line.
    sp = re.search(r'<p class="sf-special">(.*?)</p>', p["src"], re.S)
    if not sp:
        raise SystemExit(
            "REFUSING: samefood-cafe.html has no specials line under its name, and its\n"
            "card is built around one. Redesign the card on purpose.")
    sp_html = sp.group(1).strip()
    sp_plain = html.unescape(re.sub(r"<[^>]+>", "", sp_html)).strip()
    return (
        "",
        f'<div class="og og--samefood" data-fit="card">'
        f'<p class="og-over">On the street &middot; the same as last time</p>'
        f'{p["h1"]}'
        f'<p class="og-special">{sp_html}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-table">{p["table"]}</div>'
        f'</div>',
        f"A pale lilac-grey card, the colour of a laminate café table seen from directly "
        f"above. Small grey capitals reading on the street, the same as last time, then "
        f"\u201c{p['h1text']}\u201d in a large, round, soft dark-aubergine face, and under it: "
        f"{sp_plain} Then: {p['desc_plain']} Across the bottom, a drawing of the table from "
        f"above: on the left a ramekin of red apple slices and a smaller ramekin of ketchup, "
        f"in the middle one cream divided plate with four wells \u2014 green pasta pieces in "
        f"the big one, popcorn in another, cubes of cheese in a third and peanut butter in a "
        f"small one of its own \u2014 and a mug of coffee on the right. Every thing sits in its "
        f"own soft ring of shade, and nothing touches anything else.",
    )


def card_vital(p):
    # THE SHELF IS LIFTED FROM THE PAGE, and so is the tagline, and the lede is
    # the page's own og:description, so the card cannot say what the room does
    # not. The alt describes the drawing, which is aria-hidden on the page and
    # said there in words by the window line under it.
    tg = re.search(r'<p class="vpl-tag">(.*?)</p>', p["src"], re.S)
    if not tg:
        raise SystemExit(
            "REFUSING: vital-plant-living.html has no tagline under its name, and its\n"
            "card is built around one. Redesign the card on purpose.")
    tg_html = tg.group(1).strip()
    tg_plain = html.unescape(re.sub(r"<[^>]+>", "", tg_html)).strip()
    # THE PLANTS IN THE ALT ARE READ OFF THE PAGE'S OWN WINDOW LINE, which the
    # generator writes from the same data as the drawing, so the card cannot
    # describe a pot the shelf has not got.
    win = re.search(r'<p class="vpl-window">.*?in here: (.*?)\. Every pot', p["src"], re.S)
    if not win:
        raise SystemExit(
            "REFUSING: vital-plant-living.html has no window line under its shelf, and\n"
            "the card's alt text is read off it. Redesign the card on purpose.")
    shelf = html.unescape(win.group(1)).strip()
    return (
        "",
        f'<div class="og og--vital" data-fit="card">'
        f'<p class="og-over">A plant-based kitchen on the street</p>'
        f'{p["h1"]}'
        f'<p class="og-tag">{tg_html}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-shelf">{p["shelf"]}</div>'
        f'</div>',
        f"A saturated turmeric-yellow card. Small dark capitals reading a plant-based kitchen "
        f"on the street, then \u201c{p['h1text']}\u201d in a very heavy, round, dark aubergine "
        f"face, and under it: {tg_plain} Then: {p['desc_plain']} Along the foot of the card, a "
        f"shelf of terracotta pots drawn cut through the middle, so the dark soil shows inside "
        f"each one and what grows under it can be seen: {shelf}.",
    )


def card_dressup(p):
    # THE SIGN'S TWO LINES ARE LIFTED FROM THE PAGE, the stand is the page's own
    # drawing, and the lede is its og:description, so the card cannot say what
    # the room does not. The alt describes the clothes on the stand by reading
    # the page's own readout line, which make-dressup.py writes from the same
    # data as the drawing, so it cannot describe a garment the stand has not got.
    over = re.search(r'<p class="dd-over">(.*?)</p>', p["src"], re.S)
    tag = re.search(r'<p class="dd-tag">(.*?)</p>', p["src"], re.S)
    ro = re.search(r'<p class="dd-readout" id="dd-readout">(.*?)</p>', p["src"], re.S)
    if not over or not tag or not ro:
        raise SystemExit(
            "REFUSING: dopamine-dress-up-den.html has lost the line over its name, its\n"
            "tagline or the readout under the stand, and the card is built out of all\n"
            "three. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    on = plain(ro.group(1))
    return (
        "",
        f'<div class="og og--dressup" data-fit="card">'
        f'<div class="og-words"><header class="dd-sign"><p class="dd-over">{over.group(1).strip()}</p>'
        f'{p["h1"]}<p class="dd-tag">{tag.group(1).strip()}</p></header>'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-stand">{p["stand"]}</div>'
        f'</div>',
        f"A pale lavender card. Small dark capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in a soft, puffed, near-black face, and a ribbon of patchwork "
        f"squares in tomato, marigold, lime, turquoise, indigo, violet and hot pink sewn along a "
        f"running stitch. Under it: {plain(tag.group(1))} Then: {p['desc_plain']} On the right, "
        f"a wooden valet stand with no one in it, a knob for a hat, a bar for the shoulders and "
        f"a bar for the waist, dressed in clothes outlined in dark ink. {on} Small rainbows "
        f"from a crystal hanging in the top corner are scattered on the wall behind it.",
    )


def card_chimera(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE ROOM ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="chm-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="chm-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: chimera-obscura.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--chimera" data-fit="card">'
        f'<div class="og-words"><p class="chm-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="chm-sub">{sub.group(1).strip()}</p></div>'
        f'<div class="og-scene">{p["chmscene"]}</div>'
        f'</div>',
        f"A black card. Small pale capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in large cream serif letters, and under it: {plain(sub.group(1))} "
        f"Below, a dark room seen from the door: a small brass lens in the ceiling, a faint cone of light "
        f"coming down from it onto a round white table on a pedestal, with a rail round it, and on the "
        f"table, lying flat like a picture, a brown otter with a raccoon's mask, pointed ears and ringed tail.",
    )

def card_syw(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE GARAGE ARE
    # LIFTED FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="syw-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="syw-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: show-your-work.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the drawing from the header to the threshold, cropped by
    # its own viewBox rather than by a margin, so nothing runs off the card.
    garage = p["sywgarage"].replace('viewBox="0 0 1200 440"', 'viewBox="0 42 1200 340"', 1)
    if garage == p["sywgarage"]:
        raise SystemExit(
            "REFUSING: show-your-work.html's garage is no longer 1200 by 440, and the card\n"
            "crops it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--syw" data-fit="card">'
        f'<div class="og-garage">{garage}</div>'
        f'<div class="og-words"><p class="syw-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="syw-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card in the dark grey of a garage out of the day. Across the top, a garage seen from the "
        f"driveway with its white door rolled up under the header, daylight on the concrete floor by the "
        f"door and the back wall in shade. On the back wall, tools hang on a board inside orange outlines "
        f"painted round them, with one outline empty; over a long bench, cream cards are pinned up with "
        f"masking tape, the last one blank with a dashed edge; and at the end of the bench a box of blue "
        f"cards stands with their backs turned. Below, small grey capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in large sketched cream letters, hatched as if drawn in pencil, "
        f"and under it: {plain(sub.group(1))}",
    )


def card_cop(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE EYE ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="cop-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="cop-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: coping.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the wall of cloud and the floor of the eye, cropped by the
    # drawing's own viewBox rather than by a margin, so nothing runs off the card.
    eye = p["copeye"].replace('viewBox="0 0 1200 420"', 'viewBox="0 60 1200 360"', 1)
    if eye == p["copeye"]:
        raise SystemExit(
            "REFUSING: coping.html's eye is no longer 1200 by 420, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--cop" data-fit="card">'
        f'<div class="og-eye">{eye}</div>'
        f'<div class="og-words"><p class="cop-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="cop-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A pale, sunlit card. Across the top, the eye of a storm seen from its floor: a wall of cloud "
        f"standing all the way round, its tops white in the sun and its foot dark slate with rain slanting "
        f"out of it, and clear blue sky hanging down into the middle between them. On the dry floor of the "
        f"eye a few plain white doors stand on their own, each with a gold line of sun along its top. "
        f"Below, small grey capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"large, wide, heavy slate letters, and under it: {plain(sub.group(1))}",
    )


def card_pts(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE FLOOR ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="pts-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="pts-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: pets.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the window, the skirting board and the rug, cropped by the
    # drawing's own viewBox rather than by a margin, so nothing runs off it.
    floor = p["ptsfloor"].replace('viewBox="0 0 1200 440"', 'viewBox="0 48 1200 392"', 1)
    if floor == p["ptsfloor"]:
        raise SystemExit(
            "REFUSING: pets.html's floor is no longer 1200 by 440, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--pts" data-fit="card">'
        f'<div class="og-room">{floor}</div>'
        f'<div class="og-words"><p class="pts-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="pts-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A dusky blue card. Across the top, the far wall of a room at the end of the day, seen from down on the "
        f"floor: one low window with the sky going pale gold over dark trees and blue above, a floor lamp in the "
        f"corner with its light off, pet flaps of different sizes along the skirting board, and on the rug a fawn "
        f"dog curled up asleep with a ginger cat curled up beside it, and a grey rabbit by the wall. Below, small "
        f"lilac capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large, round, heavy "
        f"cream letters, and under it: {plain(sub.group(1))}",
    )


def card_vol(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE LOOM ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="vol-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="vol-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: volunteers.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the bare warp against the window and the cloth under it,
    # cropped by the drawing's own viewBox rather than by a margin.
    loom = p["volloom"].replace('viewBox="0 0 1200 380"', 'viewBox="0 24 1200 356"', 1)
    if loom == p["volloom"]:
        raise SystemExit(
            "REFUSING: volunteers.html's loom is no longer 1200 by 380, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--vol" data-fit="card">'
        f'<div class="og-room">{loom}</div>'
        f'<div class="og-words"><p class="vol-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="vol-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card the colour of undyed linen. Across the top, a loom against a window: the bare warp threads run "
        f"up to the beam with the daylight between them, and under them the cloth is half woven, band after band "
        f"of weft in red, blue, yellow, crimson, green, brown and purple, every band crossed by the same pale "
        f"warp, with a wooden shuttle lying on the newest row. Below, small grey capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large, heavy dark capitals, and under it: "
        f"{plain(sub.group(1))}",
    )


def card_qst(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE STALLS ARE
    # LIFTED FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="qst-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="qst-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: the-quiet-stall.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the lit ceiling and the stalls, cropped by the drawing's
    # own viewBox rather than by a margin.
    room = p["qstroom"].replace('viewBox="0 0 1200 380"', 'viewBox="0 0 1200 340"', 1)
    if room == p["qstroom"]:
        raise SystemExit(
            "REFUSING: the-quiet-stall.html's drawing is no longer 1200 by 380, and the card crops\n"
            "it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--qst" data-fit="card">'
        f'<div class="og-room">{room}</div>'
        f'<div class="og-words"><p class="qst-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="qst-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card the colour of dusky felt. Across the top, a quiet public restroom: the ceiling lit pale by "
        f"light from coves you cannot see, a row of felt stall doors with rounded corners, each with a small lamp "
        f"over it and a plate saying FREE or IN USE, a bench with a heavy purple blanket folded on it, a basin, "
        f"and a speckled cork floor. Below, small pale capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in large rounded cream letters, and under it: {plain(sub.group(1))}",
    )




def card_lwv(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE VIEW ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="lwv-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="lwv-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: loo-with-a-view.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the glass wall with the sun in it and the light on the
    # floor, cropped by the drawing's own viewBox rather than by a margin.
    view = p["lwvview"].replace('viewBox="0 0 1200 420"', 'viewBox="0 30 1200 340"', 1)
    if view == p["lwvview"]:
        raise SystemExit(
            "REFUSING: loo-with-a-view.html's view is no longer 1200 by 420, and the card\n"
            "crops it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--lwv" data-fit="card">'
        f'<div class="og-room">{view}</div>'
        f'<div class="og-words"><p class="lwv-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="lwv-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card in a cool, dark slate. Across the top, the inside of a restroom seen from its door: a glass wall "
        f"at the far end with a pale night sky in it and the sun sitting on the horizon over a fjord, dark "
        f"mountains either side with gold along their ridges, a road of light across the water, rusted steel "
        f"between the panes edged in gold, a counter of basins and a bench against the light, and the light "
        f"lying across the concrete floor toward you between long shadows. Below, small grey capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large gold letters, and under it: "
        f"{plain(sub.group(1))}",
    )


def card_hh(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE SET ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="hh-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="hh-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: haunted-house.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the house's front and the light in its seams, cropped by
    # the drawing's own viewBox rather than by a margin.
    house = p["hhset"].replace('viewBox="0 0 1200 420"', 'viewBox="0 30 1200 384"', 1)
    if house == p["hhset"]:
        raise SystemExit(
            "REFUSING: haunted-house.html's set is no longer 1200 by 420, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--hh" data-fit="card">'
        f'<div class="og-room">{house}</div>'
        f'<div class="og-words"><p class="hh-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="hh-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card in the dark. Across the top, the front of a house built of painted plywood inside a dark "
        f"warehouse, with timber props at both ends: thin lines of pale light come through the seams between "
        f"the sheets, round and under the door, between the boards over two windows and a round attic window, "
        f"and through a cellar grating, and nothing else is lit. A pumpkin nobody lit sits on the steps. Below, "
        f"small grey capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large pale "
        f"hand-painted letters, and under it: {plain(sub.group(1))}",
    )


def card_ps(p):
    # THE LINES OVER AND UNDER THE NAME AND THE THEATRE'S FRONT ARE LIFTED FROM
    # THE PAGE, so the card cannot say what the page does not.
    over = re.search(r'<p class="ps-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="ps-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: paper-street.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    front = p["psarch"].replace('viewBox="0 0 1200 420"', 'viewBox="0 30 1200 330"', 1)
    if front == p["psarch"]:
        raise SystemExit(
            "REFUSING: paper-street.html's theatre front is no longer 1200 by 420, and the card\n"
            "crops it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--ps" data-fit="card">'
        f'<div class="og-room">{front}</div>'
        f'<div class="og-words"><p class="ps-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="ps-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card the deep blue of a printed night. Across the top, a toy theatre's front in cream card, "
        f"with a scalloped valance over its arched opening: inside, a night sky with painted stars, and a "
        f"road with a dashed centre line running away from you to a point, with shopfronts cut out of card "
        f"standing down both sides of it, pink, blue, yellow, green, violet and orange, each with a striped "
        f"awning, a white edge and a fold under its foot, smaller and smaller the further down the road. "
        f"Below, small pale capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large "
        f"cream wood-type capitals, and under it: {plain(sub.group(1))}",
    )


def card_cel(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING ARE LIFTED FROM THE
    # PAGE, so the card cannot say what the page does not.
    over = re.search(r'<p class="cel-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="cel-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: cel-street.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    sky = p["celsky"].replace('viewBox="0 0 1200 420"', 'viewBox="0 40 1200 330"', 1)
    if sky == p["celsky"]:
        raise SystemExit(
            "REFUSING: cel-street.html's drawing is no longer 1200 by 420, and the card\n"
            "crops it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--cel" data-fit="card">'
        f'<div class="og-room">{sky}</div>'
        f'<div class="og-words"><p class="cel-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="cel-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card in summer daylight. Across the top, a street drawn like an animation cel, every edge inked: "
        f"a blue sky going pale toward the horizon with two white cumulus clouds, blue hills, and a row of "
        f"apartment blocks in cream, orange and brown, each with a shop on its ground floor in pink, blue, "
        f"yellow, green, violet or orange under a striped awning, rows of dark blue solar panels tipped up on "
        f"every roof, and three concrete utility poles with many black wires sagging between them over a grey "
        f"road. Below, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large "
        f"rounded heavy letters, and under it: {plain(sub.group(1))}",
    )


def card_sea(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE FRONT ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="sea-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="sea-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: seaside-convenience.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the canopy, the doors and the sea, cropped by the
    # drawing's own viewBox rather than by a margin.
    front = p["seafront"].replace('viewBox="0 0 1200 380"', 'viewBox="0 30 1200 350"', 1)
    if front == p["seafront"]:
        raise SystemExit(
            "REFUSING: seaside-convenience.html's front is no longer 1200 by 380, and the card\n"
            "crops it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--sea" data-fit="card">'
        f'<div class="og-room">{front}</div>'
        f'<div class="og-words"><p class="sea-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="sea-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A pale card in the glare off the sea. Across the top, a long pavilion of green glazed tile under a glass "
        f"canopy on curly iron brackets stands on a promenade, with a row of cream cubicle doors and a little lamp "
        f"over each, an arch with an enamel sign that says Toilets, iron benches facing the water, and the "
        f"railings, the hazy sea and its glare beyond. Below, small grey italic words reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large iron-green serif letters, and under it: "
        f"{plain(sub.group(1))}",
    )


def card_wds(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE CITY ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="wds-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="wds-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: widdershins.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the city from the roofs down, cropped by the drawing's own
    # viewBox rather than by a margin, with the compass and the morning's edge.
    city = p["wdscity"].replace('viewBox="0 0 1200 420"', 'viewBox="0 20 1200 380"', 1)
    if city == p["wdscity"]:
        raise SystemExit(
            "REFUSING: widdershins.html's city is no longer 1200 by 420, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--wds" data-fit="card">'
        f'<div class="og-room">{city}</div>'
        f'<div class="og-words"><p class="wds-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="wds-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A dark card. Across the top, a crowded city of crooked roofs on the bank of a thick river with a brass "
        f"bridge over it, a thin tower and a clacks tower, and a slanting edge of morning light halfway across "
        f"it: to the right the plaster is pale and the tiles are red, to the left everything is still night. In "
        f"the night sky a compass names the Disc's four directions, with widdershins pointing into the morning. "
        f"Below, small pale capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large "
        f"amber letters halfway between a roman and a blackletter, and under it: {plain(sub.group(1))}",
    )


def card_gtr(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE HALL ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="gtr-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="gtr-sub">(.*?)</p>', p["src"], re.S)
    hall = re.search(r'(<svg class="gtr-hall".*?</svg>)', p["src"], re.S)
    if not (over and sub and hall):
        raise SystemExit(
            "REFUSING: golem-trust.html has lost its hall, or the line over its name or\n"
            "the one under it, and the card is built out of all three. Redesign it on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    crop = hall.group(1).replace('viewBox="0 0 1200 420"', 'viewBox="0 80 1200 330"', 1)
    if crop == hall.group(1):
        raise SystemExit(
            "REFUSING: golem-trust.html's hall is no longer 1200 by 420, and the card crops it\n"
            "by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--gtr" data-fit="card">'
        f'<div class="og-room">{crop}</div>'
        f'<div class="og-slate"><p class="gtr-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="gtr-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card the warm pale colour of clay with daylight behind it. Across the top, a dark hall seen from "
        f"inside: the lower half of three tall windows whose panes are thin clay glowing apricot, marked with "
        f"thumbprints and pressed lines; drawers between them; and three golems, blocky figures of clay with no "
        f"faces, standing in outline against the light, the middle one holding up a slate behind a long table of "
        f"slates. Below, a dark slate in a frame of red fired clay, and on it in chalk: small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a large handwritten face, and under it: "
        f"{plain(sub.group(1))}",
    )


def card_bkb(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE CONVOY ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="bkb-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="bkb-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: breaker-breaker.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the lamps and leaves the dash off, cropped by the drawing's
    # own viewBox rather than by a margin, so nothing runs off the card.
    cab = p["bkbcab"].replace('viewBox="0 0 1200 460"', 'viewBox="0 30 1200 340"', 1)
    if cab == p["bkbcab"]:
        raise SystemExit(
            "REFUSING: breaker-breaker.html's convoy is no longer 1200 by 460, and the card\n"
            "crops it by its viewBox. Crop it again on purpose.")
    return (
        "",
        f'<div class="og og--bkb" data-fit="card">'
        f'<div class="og-cab">{cab}</div>'
        f'<div class="og-words"><p class="bkb-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="bkb-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card as dark as a road at night. Across the top, a convoy on the interstate seen from the "
        f"driver's seat, drawn only by its marker lamps: three red lamps in a row high on the back of the "
        f"trailer ahead with its red tail lamps under them, the same red smaller and smaller up the lane, "
        f"a long row of amber lamps down the side of a rig in the next lane, small clusters of amber over "
        f"the median where trucks come the other way, and three amber dots in the driver's mirror. Below, "
        f"small grey capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large "
        f"leaning amber letters, and under it: {plain(sub.group(1))}",
    )


def card_care(p):
    # THE LINES OVER AND UNDER THE NAME AND THE DRAWING OF THE ROOF ARE LIFTED
    # FROM THE PAGE, so the card cannot say what the room does not.
    over = re.search(r'<p class="cmc-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="cmc-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: community-care.html has lost the line over its name or the one\n"
            "under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--care" data-fit="card">'
        f'<div class="og-roof">{p["cmcroof"]}</div>'
        f'<div class="og-words"><p class="cmc-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="cmc-sub">{sub.group(1).strip()}</p></div>'
        f'</div>',
        f"A card in the dim warm grey of dry paving under a roof. Across the top, a row of open "
        f"umbrellas seen from the side, overlapping, each a different colour -- red, teal, yellow, "
        f"purple, green, pink and blue -- with a second row behind them, all outlined in black, and "
        f"grey rain falling on them from a grey sky. Under them their handles hang down in a row, "
        f"tied one to the next by a loose white cord with a loop at each handle, and tied at both "
        f"ends to the walls either side. Below, small grey capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in large round heavy cream letters, and under it: "
        f"{plain(sub.group(1))}",
    )

def card_booth(p):
    # THE SIGN'S LINES AND THE DRAWING OF THE BOOTH ARE LIFTED FROM THE PAGE,
    # and the lede is its og:description, so the card cannot say what the room
    # does not.
    over = re.search(r'<p class="bmb-over">(.*?)</p>', p["src"], re.S)
    tag = re.search(r'<p class="bmb-tag">(.*?)</p>', p["src"], re.S)
    if not over or not tag:
        raise SystemExit(
            "REFUSING: bodymind-booth.html has lost the line over its name or its\n"
            "tagline, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--booth" data-fit="card">'
        f'<div class="og-words"><header class="bmb-sign"><div class="bmb-lamp"><p class="bmb-over">{over.group(1).strip()}</p>'
        f'{p["h1"]}</div><p class="bmb-tag">{tag.group(1).strip()}</p></header>'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-booth">{p["booth"]}</div>'
        f'</div>',
        f"A tangerine card in soft vertical folds, like a curtain, lit brighter at both edges. A cream "
        f"lamp box outlined in near-black holds small capitals reading {plain(over.group(1))}, and "
        f"\u201c{p['h1text']}\u201d in a dark, rounded script. Under it: {plain(tag.group(1))} Then: "
        f"{p['desc_plain']} On the right, a photo booth of cream enamel with a lamp box on top, its "
        f"tangerine curtain drawn back to show two strip lights and an empty round stool, a coin slot "
        f"on its side, and a strip of four frames sticking out of its slot with nobody in any of them.",
    )


def card_fancy(p):
    # THE BACK OF THE SHOP AND THE SIGN ARE LIFTED FROM THE PAGE: the sheers,
    # the rail of stock dark against the light, and the words under them on
    # the dark, where the room sets every word.
    over = re.search(r'<p class="ffd-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="ffd-sub">(.*?)</p>', p["src"], re.S)
    if not over or not sub:
        raise SystemExit(
            "REFUSING: fantasy-fancy-dress.html has lost the line over its name or the\n"
            "line under it, and the card is built out of both. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--fancy" data-fit="card">'
        f'<div class="og-veils">{p["veils"]}</div>'
        f'<div class="og-words"><p class="ffd-over">{over.group(1).strip()}</p>{p["h1"]}'
        f'<p class="ffd-sub">{sub.group(1).strip()}</p><p class="og-lede">{p["desc"]}</p></div>'
        f'</div>',
        f"A dark violet card. Across the top, lengths of sheer fabric hang from the ceiling in rose, "
        f"mint, gold and lilac, overlapping, lit from behind by a pale glow, and in front of them a rail "
        f"of stock on hangers, dark against the light: a pair of butterfly wings, a suit with round ears "
        f"on its hood, a curling tail, a strand of beads and a pair of great faery wings. Under it, small "
        f"capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a heavy, "
        f"high-contrast serif, then {plain(sub.group(1))} Then: {p['desc_plain']}",
    )


def card_library(p):
    # THE HEADER AND THE DRAWING ARE LIFTED WHOLE, so the card cannot show a
    # reading room the page has not got, or a lintel with different words on it.
    head = re.search(r'(<header class="cl-head">.*?</header>)', p["src"], re.S)
    room = re.search(r'(<svg class="cl-room".*?</svg>)', p["src"], re.S)
    lintel = re.search(r'<p class="cl-lintel">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="cl-sub">(.*?)</p>', p["src"], re.S)
    if not (head and room and lintel and sub):
        raise SystemExit(
            "REFUSING: community-library.html has lost its header or its drawing of the\n"
            "reading room, and the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--library" data-fit="card">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="cl-view">{room.group(1)}</div></div>',
        f"A pale plaster card. A band of stone with {plain(lintel.group(1)).upper()} cut into it, "
        f"then \u201c{p['h1text']}\u201d in carved Roman capitals, then {plain(sub.group(1))} "
        f"Under it: {p['desc_plain']} Across the foot, the far wall of a reading room: tall "
        f"arched windows full of blue sky and white cloud, a long run of shelves under them "
        f"packed with books in every colour, and the front desk in the middle with a pile of "
        f"returns and a date stamp on it.",
    )


def card_lspace(p):
    # THE HEADER AND THE WARP ARE LIFTED WHOLE: the card's shelves are the page's
    # shelves, bending into the same well, with the same string through them.
    head = re.search(r'(<header class="lsp-head">.*?</header>)', p["src"], re.S)
    warp = re.search(r'(<svg class="lsp-warp".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="lsp-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="lsp-sub">(.*?)</p>', p["src"], re.S)
    if not (head and warp and over and sub):
        raise SystemExit(
            "REFUSING: l-space.html has lost its header or its warp, and the card is\n"
            "those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--lspace" data-fit="card">'
        f'<div class="og-words">{head.group(1)}<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="lsp-view">{warp.group(1)}</div></div>',
        f"A deep violet card. Small pale capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in a very heavy, high-contrast letter, then "
        f"{plain(sub.group(1))} Under it: {p['desc_plain']} On the right, a grid of shelves "
        f"with books standing on them, every line bending in towards a dark well in the middle, "
        f"and one cream string winding through them and round the well.",
    )


def card_oook(p):
    # THE HEADER AND THE DISC ARE LIFTED WHOLE. Nobody is drawn on it, and the
    # card says so, because the Librarian is not drawn anywhere on this site.
    head = re.search(r'(<header class="ook-head">.*?</header>)', p["src"], re.S)
    disc = re.search(r'(<svg class="ook-disc".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="ook-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="ook-sub">(.*?)</p>', p["src"], re.S)
    if not (head and disc and over and sub):
        raise SystemExit(
            "REFUSING: oook.html has lost its header or its drawing of the Disc, and\n"
            "the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--oook" data-fit="card">'
        f'<div class="ook-view">{disc.group(1)}</div>'
        f'<div class="og-words">{head.group(1)}<p class="og-lede">{p["desc"]}</p></div></div>',
        f"A rust-orange card with small banana-yellow stars. On the left, a flat round world "
        f"with a mountain at its middle and the sea running off its edge, on the backs of four "
        f"pale elephants standing on the shell of a great turtle, with a small sun off to one "
        f"side; nobody is drawn on it. On the right, {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in a big, round banana-yellow letter, then "
        f"{plain(sub.group(1))}. Under it: {p['desc_plain']}",
    )


def card_scoop(p):
    # THE HEADER IS LIFTED WHOLE, name, line and drawing, and the lede is the
    # page's og:description, so the card cannot show a parlour the page has not
    # got. The alt names no source and counts nothing: the cabinet changes every
    # morning and the card must not.
    head = re.search(r'(<header class="ds-head">.*?</header>)', p["src"], re.S)
    over = re.search(r'<p class="ds-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="ds-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="ds-view"' in head.group(1)):
        raise SystemExit(
            "REFUSING: the-doom-scoop.html has lost its header, its line or its drawing of\n"
            "the cabinet, and the card is those three. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    block = head.group(1).replace("</header>", f'<p class="og-lede">{p["desc"]}</p></header>')
    return (
        "",
        f'<div class="og og--scoop" data-fit="card">{block}</div>',
        f"A dark cold teal card, the colour of an ice cream parlour with its lights off. Small "
        f"pale capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d painted in a "
        f"fat white brush script, and under it \u201c{plain(sub.group(1))}\u201d In a paler grey: "
        f"{p['desc_plain']} Across the bottom, a drawing of a dipping cabinet seen straight on: a "
        f"steel frame with a curved glass top, frost along the edges of the glass and a cold white "
        f"tube along the underside of the lid, and in a row under it tubs of ice cream in pistachio, "
        f"lemon, mint, vanilla, mango, blueberry and taro, the first heaped up with a scoop "
        f"standing in it and each one after it scraped further down, the last nearly empty.",
    )


def card_live(p):
    # THE HEADER IS LIFTED WHOLE, tape, drawing and all, and the lede is the
    # page's og:description, so the card cannot show a control room the page has
    # not got. The alt names no studio and counts no sessions: both will grow.
    head = re.search(r'(<header class="lvr-head">.*?</header>)', p["src"], re.S)
    over = re.search(r'<p class="lvr-over">(.*?)</p>', p["src"], re.S)
    if not (head and over and 'class="lvr-view"' in head.group(1)):
        raise SystemExit(
            "REFUSING: live-room.html has lost its header or its drawing of the view\n"
            "through the glass, and the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    block = head.group(1).replace("</header>", f'<p class="og-lede">{p["desc"]}</p></header>')
    return (
        "",
        f'<div class="og og--live" data-fit="card">{block}</div>',
        f"A dark blue-grey card, the colour of a control room kept dim. Small grey capitals "
        f"reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d written in black "
        f"marker on a torn strip of cream masking tape. Under it, in pale grey: "
        f"{p['desc_plain']} Across the bottom, a drawing of the view from the control room: "
        f"a wide window of angled double glass, and through it a pale, evenly lit live room "
        f"with acoustic panels on the walls, a microphone on a stand, a stool and an amp, "
        f"each drawn a second time, faintly and a little lower, as the reflection in the inner "
        f"pane. A red lamp is lit over the window. Studio monitors stand either side, and "
        f"along the foot runs a mixing desk of channel strips with rows of knobs and faders, "
        f"a few green level lights, and a strip of masking tape scribbled with names. Nobody "
        f"is drawn.",
    )


def card_broadside(p):
    # THE HEADER IS LIFTED WHOLE, ship and all, and the lede is the page's
    # og:description, so the card cannot show a ship the page has not got. The
    # alt counts no sheets and names no sheet: both will grow.
    head = re.search(r'(<header class="bb-head">.*?</header>)', p["src"], re.S)
    over = re.search(r'<p class="bb-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="bb-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="bb-view"' in head.group(1)):
        raise SystemExit(
            "REFUSING: broadsheet-broadside.html has lost its header or its drawing of\n"
            "the ship, and the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    block = head.group(1).replace("</header>", f'<p class="og-lede">{p["desc"]}</p></header>')
    return (
        "",
        f'<div class="og og--broadside" data-fit="card">{block}</div>',
        f"A near-black card, the colour of a tarred hull. Small grey capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a tall yellow ochre "
        f"serif, and under it in pale italic: {plain(sub.group(1))} Then, in grey: "
        f"{p['desc_plain']} Across the bottom, a drawing of the side of a ship seen from the "
        f"waterline, painted in black with two yellow bands along it. The lower row of "
        f"gunports is shut; every port in the upper row is open, its lid swung up to show a "
        f"red inside, and in each one is a white sheet of paper where a gun would be. One "
        f"sheet is in the air on a dotted line, crossing in front of the pale bow of a small "
        f"boat in the foreground. Short dashes of light lie on the sea and low on the hull. "
        f"No gun is drawn.",
    )


def card_cavendish(p):
    # THE HEADER IS LIFTED WHOLE, drawing and all, and the lede is the page's
    # og:description, so the card cannot show a house the page has not got. The
    # alt counts no doors: they are the events page's and there will be more.
    head = re.search(r'(<header class="cw-head">.*?</header>)', p["src"], re.S)
    over = re.search(r'<p class="cw-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="cw-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="cw-front"' in head.group(1)):
        raise SystemExit(
            "REFUSING: cavendish-coworking.html has lost its header or its drawing of the\n"
            "house front, and the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    block = head.group(1).replace("</header>", f'<p class="og-lede">{p["desc"]}</p></header>')
    return (
        "",
        f'<div class="og og--cavendish" data-fit="card">{block}</div>',
        f"A card in a deep Georgian green, the colour of a painted hall. Small pale capitals "
        f"reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a large old-style "
        f"serif in cream, then {plain(sub.group(1))}. Under it: {p['desc_plain']} Across the "
        f"bottom, a drawing of the front of a Georgian brick house: a six-panel mahogany door, "
        f"shut, with a brass knocker, in a pale stone case with a rounded fanlight over it and "
        f"steps up to it; tall sash windows with wrought-iron balconies on the floor above; and "
        f"in every window a green canvas blind drawn down, with shelves of books showing "
        f"through it. Iron railings run along the front. Nobody is drawn.",
    )


def card_mural(p):
    # THE HEADER AND THE WALL ARE LIFTED WHOLE, and the wall carries only the
    # mural that is first up and the lamppost's shadow, exactly as the page paints
    # them before anybody turns it over. The alt reads that mural's own words
    # off the page, so the card cannot describe a painting that is not there.
    head = re.search(r'(<header class="pm-head">.*?</header>)', p["src"], re.S)
    first = re.search(r'(<svg class="pm-mural pm-mural--up".*?</svg>)', p["src"], re.S)
    shadow = re.search(r'(<svg class="pm-shadow".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="pm-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="pm-sub">(.*?)</p>', p["src"], re.S)
    if not (head and first and shadow and over and sub):
        raise SystemExit(
            "REFUSING: plural-mural.html has lost its header, its first mural or the\n"
            "lamppost's shadow, and the card is those three. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    shows = html.unescape(re.search(r'data-shows="([^"]*)"', first.group(1)).group(1))
    return (
        "",
        f'<div class="og og--mural" data-fit="card">'
        f'<div class="og-words">{head.group(1)}<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="pm-wall"><div class="pm-stage">{first.group(1)}{shadow.group(1)}</div></div>'
        f'</div>',
        f"A card the colour of sunlit tarmac. Small pale capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in a very fat, round, yellow brush letter, then "
        f"{plain(sub.group(1))}. Under it: {p['desc_plain']} On the right, the end wall of a "
        f"building in evening sun, a strip of sky and a capping along its top, with a mural "
        f"painted on it: {shows} The shadow of a lamppost lies up the wall across the paint.",
    )


def card_pando(p):
    # THE WORDS AND THE DRAWING ARE LIFTED WHOLE from the page's header, so the
    # card cannot show a tree the room has not drawn. The live grove is left
    # off on purpose: it is drawn from a number that keeps rising, and a card is
    # the one surface that would keep showing an old one.
    words = re.search(r'<header class="pdo-head">\s*(<div>.*?</div>)', p["src"], re.S)
    sign = re.search(r'(<svg class="pdo-sign".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="pdo-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="pdo-sub">(.*?)</p>', p["src"], re.S)
    if not (words and sign and over and sub):
        raise SystemExit(
            "REFUSING: pando-calrissian.html has lost its header or the drawing in it,\n"
            "and the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--pando" data-fit="card">'
        f'<div class="og-words"><div class="pdo-head">{words.group(1)}</div>'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="pdo-art">{sign.group(1)}</div>'
        f'</div>',
        f"A dusk-blue card. Small pale capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in a soft, rounded serif in pale alpenglow pink, then "
        f"{plain(sub.group(1))}. Under it: {p['desc_plain']} On the right, a hillside after "
        f"sunset, a band of pink in the sky above the blue of the earth's shadow, and seven "
        f"white aspen stems of different heights standing on it, each with dark marks on its "
        f"bark and a crown of gold leaves, lit at the top and in shade at the foot. Under the "
        f"ground one pale line runs from the foot of every stem to the next: the one root.",
    )


def card_fridge(p):
    # THE HEADER IS LIFTED WHOLE, the name's magnets and all, so the card cannot
    # spell the name differently from the door. The body is the page's own, so
    # the window's reflection is the page's gradient and not a copy of it.
    head = re.search(r'(<header class="fos-head">.*?</header>)', p["src"], re.S)
    over = re.search(r'<p class="fos-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="fos-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub):
        raise SystemExit(
            "REFUSING: fridge-of-sighs.html has lost its header, and the card is the\n"
            "header. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--fridge" data-fit="card">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p><span class="og-handle"></span></div>',
        f"A turquoise card like the door of an old fridge, a paler band of window light lying "
        f"down it and a chrome handle down the right-hand edge. Small dark capitals reading "
        f"{plain(over.group(1))}, then the name, \u201c{p['h1text']}\u201d, as four white word "
        f"magnets, one word to each, sitting a little unevenly, then {plain(sub.group(1))}. A "
        f"dark seam runs across under them, where the freezer door meets the fridge. Under it: "
        f"{p['desc_plain']}",
    )


def card_notebook(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a day
    # the page does not, and the lede is the page's og:description.
    day = re.search(r'(<svg class="onb-day".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="onb-over">(.*?)</p>', p["src"], re.S)
    if not (day and over and p["h1"]):
        raise SystemExit(
            "REFUSING: the-open-notebook.html has lost the drawing of the day or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--notebook" data-fit="card">'
        f'{day.group(1)}<p class="onb-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A card the colour of dot-grid notebook paper, with a faint grid of dots all over it. Across "
        f"the top, the top of a notebook page in shade, with the patch of light from a window lying on it "
        f"at five times of day at once: a long pale blue patch leaning in from the left marked 6:40, a "
        f"pale yellow one marked 9:15, a square white one marked 12:05, an amber one marked 15:30 and a "
        f"long rose one leaning in from the right marked 18:20, each split into four panes by the "
        f"window's frame, and two ribbon bookmarks, green and pink, hanging down at the right. Under it, "
        f"small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large black "
        f"letters made of round dots, then: {p['desc_plain']}",
    )


def card_glasshouse(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a
    # glasshouse the page does not, and the lede is the page's og:description.
    gh = re.search(r'(<svg class="ll-glasshouse".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="ll-over">(.*?)</p>', p["src"], re.S)
    if not (gh and over and p["h1"]):
        raise SystemExit(
            "REFUSING: learning-large.html has lost the drawing of the glasshouse or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--glasshouse" data-fit="card">'
        f'{gh.group(1)}<p class="ll-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A card the dark plum of a glasshouse at night. Across the top, the inside of the glasshouse: "
        f"a row of dark roof panes, each showing a pink streak where the glass reflects the lamp instead "
        f"of the sky, then a long grow lamp hanging on two chains with a row of tiny red and blue lights "
        f"along it, and its magenta light falling on a shelf of three seed trays. The seedlings in the "
        f"trays come up at all different heights, each a dark silhouette with two small leaves edged in "
        f"pink, and every tray throws a red shadow on one side and a blue one on the other. Nothing in "
        f"it is green. Under it, small capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in large pink letters like a painted sign, then: {p['desc_plain']}",
    )


def card_cookin(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a hall
    # the page does not, nor a placard on a table the page's rules forbid, and
    # the lede is the page's og:description.
    hall = re.search(r'(<svg class="hgc-hall".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="hgc-over">(.*?)</p>', p["src"], re.S)
    if not (hall and over and p["h1"]):
        raise SystemExit(
            "REFUSING: hey-good-cookin.html has lost the drawing of the hall or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--cookin" data-fit="card">'
        f'{hall.group(1)}<p class="hgc-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A pale warm-white card. Across the top, the inside of a hall: a long row of tall windows fogged "
        f"white with steam, each with a few thin clear runs down the glass where drops have slid, and pale "
        f"blue sky showing through the runs. On the left, a steel serving line with domed lids, a blue "
        f"enamel soup kettle with white flecks, and white steam rising from them up into the windows. On "
        f"the right, a row of white tables on steel legs, each with chairs and one place with no chair, "
        f"and on some of the tables a small folded placard: a red one with a white square, a yellow one "
        f"with a dark triangle, green ones with a white circle. At the far right, a stand with a stack of "
        f"spare placards in all three colours. Under it, small capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in large rounded blue letters, then: {p['desc_plain']}",
    )


def card_purrs(p):
    # THE ROOM AND THE NAME ARE LIFTED WHOLE, so the card cannot show a café the
    # page does not, and the lede is the page's og:description. The perches are
    # empty on purpose: the cats are the shelter's, read when the room opens,
    # and a card is a picture that would go on showing somebody adopted.
    draw = re.search(r'(<svg class="pkp-room__draw".*?</svg>)', p["src"], re.S)
    front = re.search(r'(<svg class="pkp-room__front".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="pkp-over">(.*?)</p>', p["src"], re.S)
    if not (draw and front and over and p["h1"]):
        raise SystemExit(
            "REFUSING: pekoe-and-purrs.html has lost the drawing of the café or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--purrs" data-fit="card">'
        f'<div class="og-words"><p class="pkp-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-room">{draw.group(1)}{front.group(1)}</div>'
        f'</div>',
        f"A coral card. On the right, the inside of a café drawn in dark outline: small windows at every "
        f"height, round, square and arched, each with a sill and a pale square of day on the wall below it; "
        f"cream shelves stepping up the left wall; a clear glass bridge across the ceiling with a mustard "
        f"hammock slung under it; a long ledge; two small tables with teal mugs and teapots on them and teal "
        f"chairs; a sisal cat tree with mustard platforms; two open cubbies; a hatch to the kitchen with a "
        f"teapot on its ledge; a basket and a cardboard box on the floor; and every perch empty. On the "
        f"left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large round "
        f"dark letters, then: {p['desc_plain']}",
    )


def whole_svg(src, cls):
    """An <svg> lifted whole, the drawings inside it included. The Truck Stop's
    court and the Pile set each part down as an <svg> of its own inside the
    picture, so a lift that stops at the first </svg> takes one truck, or a tree
    and a heap, and calls it the room."""
    start = src.find(f'<svg class="{cls}"')
    if start < 0:
        return None
    depth, i = 0, start
    for m in re.finditer(r"<svg\b|</svg>", src[start:]):
        depth += 1 if m.group(0) != "</svg>" else -1
        if depth == 0:
            return src[start:start + m.end()]
    return None


def card_dogrun(p):
    # THE FIELD AND THE NAME ARE LIFTED WHOLE, so the card cannot show a Run the
    # page does not, and it shows no dog: the dogs are the shelter's.
    draw = re.search(r'(<svg class="run-field__draw".*?</svg>)', p["src"], re.S)
    front = re.search(r'(<svg class="run-field__front".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="run-over">(.*?)</p>', p["src"], re.S)
    if not (draw and front and over and p["h1"]):
        raise SystemExit("REFUSING: the-run.html has lost the drawing of the field or its\n"
                         "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--dogrun" data-fit="card">'
        f'<div class="og-words"><p class="run-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-room">{draw.group(1)}{front.group(1)}</div>'
        f'</div>',
        f"A khaki card, every colour on it a blue, a yellow or a grey. On the right, a dog park in those "
        f"colours: a covered porch along a clubhouse wall with a swing on chains, two blue rocking chairs and "
        f"plush beds, a little television hung low on the wall, steps and a ramp down to the grass; a field of "
        f"yellowish grass with soft darker cloud shadows lying on it and a pale blue sky with white clouds; a row "
        f"of olive trees along the back fence, each with its pool of shade; a water trough; a double gate in the "
        f"right-hand fence; and a blue ball in the grass; and no dogs. On the left, small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large round navy letters, then: {p['desc_plain']}",
    )


def card_truckstop(p):
    # THE COURT AND THE NAME ARE LIFTED WHOLE, so the card cannot show a Truck
    # Stop the page does not.
    draw = whole_svg(p["src"], "tks-court__draw")
    over = re.search(r'<p class="tks-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit("REFUSING: truckin-food-court.html has lost the drawing of the court or its\n"
                         "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    # The card shows the court from the porch roof down to the light on the
    # ground, which is the trucks and their awnings, and leaves the tables off.
    court = draw.replace('viewBox="0 0 1200 600"', 'viewBox="0 0 1200 440"', 1)
    return (
        "",
        f'<div class="og og--truckstop" data-fit="card">'
        f'<div class="og-court">{court}</div><p class="tks-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A pale concrete-coloured card. Across the top, five white food trucks in a row on a sunlit lot, seen from "
        f"under a porch roof whose edge runs along the top, each truck with its hatch open, something it makes set "
        f"out on its counter, and a striped awning out over it in two colours -- marigold, jade, vermilion, sky "
        f"blue and plum, each with cream -- and the stripes of coloured light lying on the counter and the ground "
        f"in front, and trees over the fence at either end. Under it, small capitals "
        f"reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in heavy signwriter's letters, then: "
        f"{p['desc_plain']}",
    )


def card_greenspace(p):
    # THE VIEW AND THE NAME ARE LIFTED WHOLE, and the view casts no shadow.
    draw = re.search(r'(<svg class="grn-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="grn-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit("REFUSING: the-green.html has lost the view from the porch or its\n"
                         "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--greenspace" data-fit="card">'
        f'<div class="og-words"><p class="grn-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-room">{draw.group(1)}</div>'
        f'</div>',
        f"A wet green card. On the right, the view from a covered porch just after rain: the roof's edge across the "
        f"top with drops hanging from it, dark green trees all round with a line of white along the top of each, a "
        f"pond in the middle with the pale sky lying in it and rain rings, a wooden boardwalk curving round the pond "
        f"behind and in front, raised beds of herbs, vegetables, flowers and ferns along it, a little bridge and a "
        f"rain garden of rushes, and nothing anywhere casting a shadow. On the left, small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large inscribed capitals, then: {p['desc_plain']}",
    )


def card_junkpile(p):
    # THE PILE AND THE NAME ARE LIFTED WHOLE.
    draw = whole_svg(p["src"], "pil-pile__draw")
    over = re.search(r'<p class="pil-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit("REFUSING: the-pile.html has lost the drawing of the Pile or its\n"
                         "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--junkpile" data-fit="card">'
        f'<div class="og-words"><p class="pil-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-room">{draw}</div>'
        f'</div>',
        f"A sandy card with a strip of grey duct tape across the picture's top. On the right, a junk playground: a "
        f"big tree with a rope swing, a den of two pallets roofed in bubble wrap with a pink curtain for a door and "
        f"rings of light on the sand inside, a heap of sand piled with leaning pallets, plywood and chairs, a flag "
        f"at the top, an old upright piano at its foot, a metal slide down its side, splats of tempera paint on "
        f"everything, and in front a heap of sand, buckets, a shovel, paint pots, a coil of rope, tree stumps and "
        f"an old television on a stump. On the left, small capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in big purple letters that drip like wet paint, then: {p['desc_plain']}",
    )


def card_pint(p):
    # THE PUB AND THE NAME ARE LIFTED WHOLE, so the card cannot show a pub the
    # page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="aqp-room__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="aqp-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: a-quiet-pint.html has lost the drawing of the pub or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--pint" data-fit="card">'
        f'<div class="og-room">{draw.group(1)}</div>'
        f'<div class="og-words">{p["h1"]}<p class="aqp-over">{over.group(1)}</p></div>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A dark brown card. Across the top, a long low pub seen from a seat at one end: a panelled ceiling with dark "
        f"beams and ceiling fans between them, a row of small windows of different widths along the top of the far "
        f"wall with the pale street in them, old sea-green mirrors on the walls each with a streak of light in it, a "
        f"bar with stools along the left, carved wooden columns of different thicknesses standing about the floor, "
        f"tables at many heights with chairs and stools, and pale patches of light lying on the floor and on some "
        f"table tops; no lamp and no flame anywhere. Below it, \u201c{p['h1text']}\u201d in large sea-green letters "
        f"and small capitals reading {plain(over.group(1))}, then: {p['desc_plain']}",
    )


def card_mixedfarm(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a room
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="atn-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="atn-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: all-together-now.html has lost its drawing or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--mixedfarm" data-fit="card">'
        f'<div class="og-words"><p class="atn-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A card in the colours of dusk, apricot on the left running to periwinkle on the right. On the right, a farm under two lights: the sun half down on the left horizon and a full moon just up on the right, a line of trees along the back, a brook, a red barn and a small white dairy each with a warm edge on its left wall and a silver one on its right, two rows of round nut trees with mounds of corn, beans and squash between them, sheep, goats and hens under the trees, every one rimmed warm on its left and cool on its right. "
        f"On the left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"large dark plum slab-serif letters, then: {p['desc_plain']}",
    )


def card_dairy(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a room
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="dry-room__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="dry-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: the-dairy.html has lost its drawing or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--dairy" data-fit="card">'
        f'<div class="og-words"><p class="dry-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A white card of small glazed tiles. On the right, the inside of an old dairy: white tile to the ceiling with a band of green tile at hand height, two small high windows, a steel counter with a steel pasteuriser and its round thermometer, two milk churns and a round cheese on it, and two tables, each with a plate of something orange and a glass of milk. Nothing has a shadow. "
        f"On the left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"tall narrow green letters, then: {p['desc_plain']}",
    )


def card_comfort_station(p):
    # THE HALL AND THE NAME ARE LIFTED WHOLE, so the card cannot show a hall the
    # page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="cst-hall__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="cst-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: comfort-station.html has lost its hall or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--cst" data-fit="card">'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'<div class="og-words"><p class="cst-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>',
        f"A card the colour of white glazed tile. Across the top, a long tiled hall under a ceiling of small violet glass dots set in a dark iron grid: on the left, steps going up to daylight and a lift with brass doors beside them; then a glass-fronted cabinet, a row of white basins under one long brass-framed mirror, a bench with cushions, and a row of oak doors, each with a small plate over it reading FREE on green or IN USE on red. A green band runs along the tile at the height of a hand, and daylight lies on the terrazzo floor in a grid of pale dots. "
        f"Under a thick green band, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"green serif letters, then: {p['desc_plain']}",
    )


def card_champuru(p):
    # THE LANE AND THE NAME ARE LIFTED WHOLE, so the card cannot show a lane
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="chp-lane__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="chp-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: champuru.html has lost its lane or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--champuru" data-fit="card">'
        f'<div class="og-words"><p class="chp-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A pale lavender-grey card, the colour of whitewash in shade. On the right, a narrow lane seen from one end, running away to a strip of blue sea under blue sky: a white wall in bright sun on the left with a green arched door, a green shutter and magenta bougainvillea over the top, and a grey coral-stone wall in shade on the right under a red-tiled eave. In front, in the shade, a round table with a white cloth, two plates, chopsticks and a glass, lit on the side facing the white wall, its shadow falling softly away. "
        f"On the left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"a sea-green pen hand, then: {p['desc_plain']}",
    )


def card_ballroom(p):
    # THE FLOOR AND THE NAME ARE LIFTED WHOLE, so the card cannot show a
    # canopy the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="sfb-floor__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="sfb-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: scalable-feast-ballroom.html has lost its floor or its header,\n"
            "and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--ballroom" data-fit="card">'
        f'<div class="og-words"><p class="sfb-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"An ivory card. Across the bottom, the floor of a ballroom seen standing on it: herringbone parquet, "
        f"an ivory wall with gilt pilasters and two tall arched mirrors, a long table down the middle with a "
        f"white cloth to the floor and velvet chairs drawn up to it, and at each end three canopies in "
        f"different cloths, a striped cabana in rose, a round pavilion in teal, a four-poster in plum, a bell "
        f"tent in saffron, a sail in sage and blue hangings falling from a gilt crown, each with a sofa or "
        f"chairs on a rug under it. The lowest tiers of three crystal chandeliers hang into the top of the "
        f"picture. Above it, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"tall, fine Didone capitals in deep gilt, then: {p['desc_plain']}",
    )


def card_excursions(p):
    # THE LOBBY AND THE NAME ARE LIFTED WHOLE, so the card cannot show a rack
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'<figure class="exc-view"[^>]*>.*?(<svg.*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="exc-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: excursions.html has lost its lobby or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--excursions" data-fit="card">'
        f'<div class="og-words"><p class="exc-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A near-black card, the colour of a lobby after the lights are off. On the right, framed in grey wire: "
        f"a backlit map glowing on the wall, pale cream with blue lakes, green woods and an orange route, and "
        f"beside it a wire rack of cream brochures, each lit along its left edge and throwing its shadow to the "
        f"right, with the map's light lying across the floor between them. On the left, small grey capitals "
        f"reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in tall yellow capitals, then: "
        f"{p['desc_plain']}",
    )


def card_retail_therapy(p):
    # NORAH HOBBS'S STOREFRONT IS LIFTED WHOLE off her page, so the card shows
    # the shop she drew and nothing of ours, and the lede is the page's
    # og:description.
    draw = re.search(r'<div class="rth-front"[^>]*>\s*(<svg.*?</svg>)', p["src"], re.S)
    if not (draw and p["h1"]):
        raise SystemExit(
            "REFUSING: retail-therapy.html has lost its storefront or its name,\n"
            "and the card is those. Redesign the card on purpose, with Norah.")
    return (
        "",
        f'<div class="og og--retail-therapy" data-fit="card">'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'<div class="og-words">{p["h1"]}<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>',
        f"A pale sage card. Across the top, on a pale night sky over a teal line, a red-brick shopfront: a teal "
        f"sign reading Retail Therapy in a round, heavy script, a teal and cream striped awning, two shop "
        f"windows with shapes on their shelves, a glass door with a yellow sign reading QUIET HRS, and a shopping "
        f"cart with a big teal seat parked outside. Below, \u201c{p['h1text']}\u201d in the same teal script, "
        f"then: {p['desc_plain']}",
    )


def card_source(p):
    # THE HILLSIDE AND THE NAME ARE LIFTED WHOLE, so the card cannot show a hill
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="src-hill".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="src-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: the-source.html has lost its hillside or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--source" data-fit="card">'
        f'<div class="og-words"><p class="src-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A card the white of sunlit stone. On the right, a hillside of white terraces under a pale sky, a small spring at the top, and below it rows of scalloped pools of milky turquoise water stepping down the hill like scales, each rim bright white with a hard shadow under it, the stone between them streaked with rust and with water spilling over the lowest point of every rim. "
        f"On the left, small rust capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"a smooth, slightly calligraphic teal bold, then: {p['desc_plain']}",
    )


def card_honestybox(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a room
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="hbx-stand__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="hbx-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: the-honesty-box.html has lost its drawing or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--honestybox" data-fit="card">'
        f'<div class="og-words"><p class="hbx-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A dark olive card, a street at night. On the right, a small wooden farm stand at the kerb with a solar panel on its roof and a white lamp under its eave throwing a cone of light over two shelves of corn, squash, peppers, tomatoes, herbs, marigolds, eggs, wool, nuts, rope, cloth and seed packets, a fridge, a freezer and a battery under the counter, a wooden box with a slot and a padlock, and a painted board leaning on the post with lines of red writing. "
        f"On the left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"large rounded cream letters, then: {p['desc_plain']}",
    )


def card_chaosgarden(p):
    # THE DRAWING AND THE NAME ARE LIFTED WHOLE, so the card cannot show a room
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="wsc-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="wsc-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: wide-spread-chaos.html has lost its drawing or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--chaosgarden" data-fit="card">'
        f'<div class="og-words"><p class="wsc-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A clear blue card, a cloudless sky. Along the bottom, a garden with no paths and no rows, crowded with flowers of every colour on thin stems that all bend to the right in the wind, with tufts of seed blowing across the sky the same way. "
        f"On the top, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"large bouncy dark navy letters, then: {p['desc_plain']}",
    )


def card_gentlehelp(p):
    # THE HOOP HOUSE AND THE NAME ARE LIFTED WHOLE, so the card cannot show a
    # farm the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="ghc-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="ghc-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: gentle-help.html has lost the hoop house or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--gentlehelp" data-fit="card">'
        f'<div class="og-words"><p class="ghc-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A pale, warm card, the glow of light through milky plastic. On the right, the inside of a hoop "
        f"house: pale hoops arching overhead to a bright doorway, cannabis plants in flower on both sides of a "
        f"path, with big fan leaves of seven narrow leaflets and pale green flowering tops dotted with orange "
        f"hairs and white frost, two with purple flowers, and basil, yellow dill and orange marigolds along the "
        f"beds. On the left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"large, soft, round dark green letters, then: {p['desc_plain']}",
    )


def card_solarfarm(p):
    # THE ROWS AND THE NAME ARE LIFTED WHOLE, so the card cannot show a farm the
    # page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="bds-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="bds-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: brighter-days.html has lost the rows at noon or its header, and\n"
            "the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--solarfarm" data-fit="card">'
        f'<div class="og-words"><p class="bds-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A deep blue card, the blue of solar panels with the sky in them. On the right, three rows of dark blue "
        f"panels on tall posts under a pale blue noon sky with a small white sun overhead, a bright white line of "
        f"sun along the top of every panel, shade on the soil straight under each row, bushy pepper plants with "
        f"small red and long green peppers and caged cherry tomatoes and basil growing in the shade, two sheep "
        f"grazing between the rows, and a small pale battery shed at the end. On the left, small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large wide yellow letters, then: {p['desc_plain']}",
    )


def card_sanctuary(p):
    # THE VIEWER AND THE NAME ARE LIFTED WHOLE, so the card cannot show a night
    # round the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="anm-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="anm-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: all-needs-met.html has lost the viewer's picture or its header,\n"
            "and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--sanctuary" data-fit="card">'
        f'<div class="og-words"><p class="anm-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A black card with no colour anywhere on it. On the right, a picture as a viewer that sees warmth "
        f"shows it at night: a black sky and a black pond with grey reeds, a grey barn with a bright doorway, "
        f"a wire enclosure with an owl inside, a small hut with a bright window, and animals glowing soft white "
        f"with their own warmth: a goat on three legs, two hens, a dog lying down, a pig, a sheep, a rabbit with "
        f"its head on one side, a duck, a heron in the water, a deer at the trees and bats over the pond. On the "
        f"left, small grey capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large "
        f"white monospaced letters, then: {p['desc_plain']}",
    )


def card_natures(p):
    # THE VIEW AND THE NAME ARE LIFTED WHOLE, so the card cannot show a valley
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="ncx-view__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="ncx-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: natures-contribution.html has lost the view from the stile or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--natures" data-fit="card">'
        f'<div class="og-words"><p class="ncx-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-view">{draw.group(1)}</div>'
        f'</div>',
        f"A card the deep green of a hayfield in a cloud's shadow. On the right, the view from a stile at "
        f"the edge of a wood: a pale sky with white clouds coming apart, a blue-grey ridge, and a valley of "
        f"fields in greens, golds and browns divided by hedges, with a wetland and a low barn, three white "
        f"hoop houses, rows of dark solar panels with sheep under them, a red barn among rows of trees and "
        f"corn, and a field speckled with flowers of every colour; soft dark cloud shadows lie across some "
        f"of the fields, and dark trees stand either side. On the left, small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large straw-gold slab letters, then: "
        f"{p['desc_plain']}",
    )


def card_brewstew(p):
    # THE CABIN AND THE NAME ARE LIFTED WHOLE, so the card cannot show a tea room
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="bns-room__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="bns-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: brew-and-stew.html has lost the drawing of the cabin or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--brewstew" data-fit="card">'
        f'<div class="og-words"><p class="bns-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-room">{draw.group(1)}</div>'
        f'</div>',
        f"A dark heather card. On the right, the inside of a log cabin at night: rows of logs with a pale mint "
        f"glow in the joints between them, herbs drying from the beam, a window onto dark fir trees, a shut "
        f"black iron stove with a kettle and a stew pot on it and a little steam, shelves of jars of tea, a "
        f"shelf of small arrangements by a plank door, two tables cut from slices of log on stumps, one with a "
        f"teapot and one with a bowl, and small glowing mint mushrooms at the foot of the walls; no flame "
        f"anywhere. On the left, small capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in "
        f"large mint storybook letters, then: {p['desc_plain']}",
    )


def card_arbour(p):
    # THE TENT AND THE NAME ARE LIFTED WHOLE, so the card cannot show a tent
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="aar-tent__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="aar-over">(.*?)</p>', p["src"], re.S)
    trail = re.search(r'<p class="aar-trail">(.*?)</p>', p["src"], re.S)
    if not (draw and over and trail and p["h1"]):
        raise SystemExit(
            "REFUSING: the-aerial-arbour.html has lost the drawing of the tent or\n"
            "its header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--arbour" data-fit="card">'
        f'<div class="og-words"><p class="aar-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">{trail.group(1)} &middot; stimpunks.world</p></div>'
        f'<div class="og-tent">{draw.group(1)}</div>'
        f'</div>',
        f"A deep purple card. On the right, the inside of a round circus tent seen through its door: a "
        f"silver birch standing up through the middle holding the canvas up, the canvas in stripes of purple, "
        f"teal and dark pink running down from the top of the tree, a string of small silver lights along every "
        f"seam, and hanging off the branches a dark pink and a teal silk, a rope ladder, a rope, a taped hoop and "
        f"an aerial pole, with a tightrope out to a post, a pink hammock between two poles and three beanbags on "
        f"a round rug. Nobody is in it. On the left, small capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in large pink candy-striped lettering, then: {p['desc_plain']} "
        f"Below it: {plain(trail.group(1))}, stimpunks.world.",
    )


def card_burrow(p):
    # THE CAVE AND THE NAME ARE LIFTED WHOLE, so the card cannot show a burrow
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="lbw-cave__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="lbw-over">(.*?)</p>', p["src"], re.S)
    trail = re.search(r'<p class="lbw-trail">(.*?)</p>', p["src"], re.S)
    if not (draw and over and trail and p["h1"]):
        raise SystemExit(
            "REFUSING: luis-burrow.html has lost the drawing of the cave or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--luis-burrow" data-fit="card">'
        f'<div class="og-words"><p class="lbw-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">{trail.group(1)} &middot; stimpunks.world</p></div>'
        f'<div class="og-cave">{draw.group(1)}</div>'
        f'</div>',
        f"A dark moss-green card. On the right, the inside of a cave seen from the back, looking out: "
        f"the roots of a tree coming through the ceiling, a round mouth with a green wood bright through "
        f"it, a wedge of daylight on the floor, orange and apricot blankets and cushions heaped over "
        f"everything, a fox curled asleep on a blanket, two rabbits on a long cushion, an owl dozing on a "
        f"root, a dormouse asleep in a fold of a green blanket, and a small telly on a cushion in the corner "
        f"with its aerials up. On the left, small capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in large orange rounded lettering, then: {p['desc_plain']} "
        f"Below it: {plain(trail.group(1))}, stimpunks.world.",
    )


def card_classroom(p):
    # THE ROOM AND THE NAME ARE LIFTED WHOLE, so the card cannot show a
    # classroom the page does not, and the lede is the page's og:description.
    # The settings are the page's script's; the card shows the room as it ships.
    draw = re.search(r'(<svg class="cpc-room__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="cpc-over">(.*?)</p>', p["src"], re.S)
    trail = re.search(r'<p class="cpc-trail">(.*?)</p>', p["src"], re.S)
    if not (draw and over and trail and p["h1"]):
        raise SystemExit(
            "REFUSING: cavendish-primary-classroom.html has lost the drawing of the room or\n"
            "its header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--cavendish-classroom" data-fit="card">'
        f'<div class="og-words"><p class="cpc-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">{trail.group(1)} &middot; stimpunks.world</p></div>'
        f'<div class="og-room cpc-room" data-cpc-room data-light="day" data-blind="up" data-fan="off" data-cave="off">{draw.group(1)}</div>'
        f'</div>',
        f"A putty-coloured card. On the right, a primary classroom seen from a child's height, its lamps off "
        f"and lit by daylight: on the left, garden doors glazed to the floor standing open onto a fenced garden "
        f"with grass, a tree and a sail over an outdoor space; on the back wall a felt pinboard with three plain "
        f"sheets, a picture timetable of simple shapes, a screen on a stand, a small plate with a dimmer and a "
        f"thermostat, and a rail of headphones; a low shelf of books with blocks under it; on the right a "
        f"sensory cave of plum cloth with cushions and a string of small lights; on the floor a round low table "
        f"with a chair and a wobble stool and a den under it behind a hung cloth, a standing desk with a task lamp, "
        f"a beanbag, a tray of loose parts, an ochre rug with floor cushions, a small tent in the garden, and a "
        f"movement corner with a crash mat, a balance board and a rocking chair. Nobody is drawn. On the left, small capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in large rounded teal lettering, then: {p['desc_plain']} "
        f"Below it: {plain(trail.group(1))}, stimpunks.world.",
    )


def card_brickhouse(p):
    # THE PORCH AND THE NAME ARE LIFTED WHOLE, so the card cannot show a house
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="bkh-porch__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="bkh-over">(.*?)</p>', p["src"], re.S)
    trail = re.search(r'<p class="bkh-trail">(.*?)</p>', p["src"], re.S)
    if not (draw and over and trail and p["h1"]):
        raise SystemExit(
            "REFUSING: new-partington-power.html has lost the drawing of the porch or\n"
            "its header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--brickhouse" data-fit="card">'
        f'<div class="og-words"><p class="bkh-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">{trail.group(1)} &middot; stimpunks.world</p></div>'
        f'<div class="og-porch">{draw.group(1)}</div>'
        f'</div>',
        f"A dark grey-green card. On the right, a glazed porch seen from just inside: on the left the "
        f"house's red brick wall with a mint front door, across the rest pale posts and a rail over a brick "
        f"knee wall, and through the clear glass between the posts a farm in soft pastels, sky, a hedge of "
        f"trees, a barn and a silo, sheep, corn and a back fence. On the porch boards, in the shade, two "
        f"wooden chairs with a mug on a little table between them, and at the far end a makeshift maker "
        f"space: a pegboard of tools leaned on the last screen, an old door across two sawhorses with a VCR, "
        f"a coffee can, an old television switched off, a soldering iron and three tapes on it, a stool, and "
        f"an extension lead run across the floor. On the left, small capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in large peach serif lettering, then: {p['desc_plain']} "
        f"Below it: {plain(trail.group(1))}, stimpunks.world.",
    )


def card_bough(p):
    # THE TREE HOUSE AND THE NAME ARE LIFTED WHOLE, so the card cannot show a
    # house the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="bgh-house__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="bgh-over">(.*?)</p>', p["src"], re.S)
    trail = re.search(r'<p class="bgh-trail">(.*?)</p>', p["src"], re.S)
    if not (draw and over and trail and p["h1"]):
        raise SystemExit(
            "REFUSING: the-bough-house.html has lost the drawing of the tree house or\n"
            "its header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--bough" data-fit="card">'
        f'<div class="og-words"><p class="bgh-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">{trail.group(1)} &middot; stimpunks.world</p></div>'
        f'<div class="og-house">{draw.group(1)}</div>'
        f'</div>',
        f"A pale autumn card. On the right, a tree house up in a grove: a trunk rising through the middle of "
        f"a little house of silvered planks with a rust-red roof, two limbs curling round its walls, a gold "
        f"window and a dark door, a rope ladder hanging down to fallen leaves, an arched fairy door with a round window at the foot of the trunk, a toadstool beside it, and a tiny black dog on the "
        f"platform, under a crown of gold, rust, crimson and green leaves. On the left, small capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large brush lettering, then: "
        f"{p['desc_plain']} Below it: {plain(trail.group(1))}, stimpunks.world.",
    )


def card_summit(p):
    # THE SUMMIT AND THE NAME ARE LIFTED WHOLE, so the card cannot show a cabin
    # the page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="efw-scene__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="efw-over">(.*?)</p>', p["src"], re.S)
    trail = re.search(r'<p class="efw-trail">(.*?)</p>', p["src"], re.S)
    if not (draw and over and trail and p["h1"]):
        raise SystemExit(
            "REFUSING: the-mountain-cabin.html has lost the drawing of the summit or\n"
            "its header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--summit" data-fit="card">'
        f'<div class="og-words"><p class="efw-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<p class="og-foot" data-fit="footer">{trail.group(1)} &middot; stimpunks.world</p></div>'
        f'<div class="og-scene">{draw.group(1)}</div>'
        f'</div>',
        f"A dark blue-charcoal card. On the right, the inside of a log cabin at night: a window the width of the "
        f"back wall with a lake under a full moon through it, the moon's path on the water, white steam at the "
        f"near edge and three grey wolves lying on the ground outside; a glass-fronted stove on the left with an "
        f"orange fire in it, a coffee pot on top and two shelves of cups above; a teal corner sofa, a high-back "
        f"sofa and two high-back armchairs round a low table with bowls of crisps, sweets and rainbow sweets, bright "
        f"cushions on every seat and bright bean bags on the floor; a "
        f"big dark screen on the right wall with a speaker standing either side; thin teal LED strips along the "
        f"top of the walls and under the screen; an oil diffuser on a side table with wisps rising; and one grey "
        f"wolf asleep on the rug by the stove. On the left, small pale capitals reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in tall cream capitals, then: {p['desc_plain']} Below it: "
        f"{plain(trail.group(1))}, stimpunks.world.",
    )


def card_wooddoor(p):
    # THE DOOR AND THE NAME ARE LIFTED WHOLE, so the card cannot show a door the
    # page does not, and the lede is the page's og:description.
    draw = re.search(r'(<svg class="wd-scene__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="wd-over">(.*?)</p>', p["src"], re.S)
    if not (draw and over and p["h1"]):
        raise SystemExit(
            "REFUSING: the door marked E has lost its drawing or its header, and the\n"
            "card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--wooddoor" data-fit="card">'
        f'<div class="og-words"><p class="wd-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="og-room">{draw.group(1)}</div>'
        f'</div>',
        f"A near-black card. On the right, woods at night in greys with no colour, the dark wall of a log "
        f"cabin, and a shut plank door with iron straps. The only light is warm and comes from inside: "
        f"through a flowing calligraphy capital E cut in the door, in a thin line round the door's edges and "
        f"under it, and as the same E thrown upside down on the leaves in front of it. On the left, small carved capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in carved pale capitals with the E in the "
        f"warm light, then: {p['desc_plain']}",
    )


def card_snug(p):
    # THE LIGHTS AND THE NAME ARE LIFTED WHOLE, and the lede is the page's
    # og:description. Not the record player: what is playing is nobody's
    # business on a card.
    glow = re.search(r'(<svg class="snug-glow__draw".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="snug-over">(.*?)</p>', p["src"], re.S)
    if not (glow and over and p["h1"]):
        raise SystemExit(
            "REFUSING: the room behind the door marked E has lost its lights or its\n"
            "header, and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--snug" data-fit="card">'
        f'<div class="og-glow">{glow.group(1)}</div>'
        f'<div class="og-words"><p class="snug-over">{over.group(1)}</p>{p["h1"]}'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'</div>',
        f"A near-black card with a rose tint. Across the top, warm lights seen out of focus, as soft "
        f"overlapping discs of amber, rose and gold: two strings of faery lights sagging across, and in front "
        f"of them a long row of lit cream candles of every height. Under them, small round letters reading {plain(over.group(1))}, then "
        f"\u201c{p['h1text']}\u201d in large round rose letters with the E in amber, then: {p['desc_plain']}",
    )


def card_stair(p):
    # THE HEADER AND THE FLIGHT ARE LIFTED WHOLE, lift and all, so the card
    # cannot draw a stair without its lift. No step number: it would be stale by
    # the next step.
    head = re.search(r'(<header class="cmi-head">.*?</header>)', p["src"], re.S)
    flight = re.search(r'(<svg class="cmi-flight".*?</svg>)', p["src"], re.S)
    over = re.search(r'<p class="cmi-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="cmi-sub">(.*?)</p>', p["src"], re.S)
    if not (head and flight and over and sub):
        raise SystemExit(
            "REFUSING: count-me-in.html has lost its header or the flight with the lift\n"
            "on it, and the card is those two. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--stair" data-fit="card">'
        f'<div class="og-words">{head.group(1)}<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="cmi-art">{flight.group(1)}</div>'
        f'</div>',
        f"A pale green card, the colour of a painted stairwell wall. Small dark capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in large dark green stencilled "
        f"letters, then {plain(sub.group(1))}. Under it: {p['desc_plain']} On the right, a flight of "
        f"concrete stairs seen from the side, rising left to right with a white edge on every "
        f"step, a dark green painted lower wall following it up, a lamp on the wall above the "
        f"landing, and a stairlift: a rail running up beside the steps, and at the top, on the "
        f"landing, its dark green chair with a white seat and a footrest.",
    )


def card_cats(p):
    # THE HEADER IS LIFTED WHOLE, drawing and all, so the card cannot show a
    # different street; the lede goes under it on the dark.
    head = re.search(r'<header class="rac-head">(.*?)</header>', p["src"], re.S)
    over = re.search(r'<p class="rac-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="rac-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="rac-sign"' in head.group(1)):
        raise SystemExit(
            "REFUSING: rescue-a-cat.html has lost its header or the drawing in it, and\n"
            "the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--cats" data-fit="card"><header class="rac-head">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p></header></div>',
        f"A card the dark of a street with the lights out. Small grey capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a round, soft-edged, "
        f"yellow-green letter, the colour of eyes in torchlight, then {plain(sub.group(1))}. Under "
        f"it: {p['desc_plain']} On the right, a parked car in the dark, and a torch's beam coming "
        f"in from the left to a pale pool on the ground, and in the dark gap under the car, between "
        f"its wheels, two yellow-green eyes with slit pupils shining back.",
    )


def card_brasstacks(p):
    # THE HEADER IS LIFTED WHOLE, so the card cannot show a different wall; no
    # post is on it, because the posts are the moderators' and change.
    head = re.search(r'<header class="btb-head">(.*?)</header>', p["src"], re.S)
    over = re.search(r'<p class="btb-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="btb-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="btb-sign"' in head.group(1)):
        raise SystemExit(
            "REFUSING: brass-tacks-board.html has lost its header or the drawing in it,\n"
            "and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--brasstacks-room" data-fit="card"><header class="btb-head">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p></header></div>',
        f"A dark green card, the colour of old copper gone to verdigris. Small pale capitals reading "
        f"{plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a tall, fine, engraved-looking letter, "
        f"then {plain(sub.group(1))}. Under it: {p['desc_plain']} On the right, four polished brass plates "
        f"tacked to the green wall, each with a bright line along its top edge, a brass tack in each "
        f"corner and lines of dark engraving standing in for words.",
    )


def card_smalls(p):
    # THE HEADER IS LIFTED WHOLE, drawing and all, so the card cannot show a
    # different floor; the lede goes under it on the dust.
    head = re.search(r'<header class="rsa-head">(.*?)</header>', p["src"], re.S)
    over = re.search(r'<p class="rsa-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="rsa-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="rsa-sign"' in head.group(1)):
        raise SystemExit(
            "REFUSING: rescue-small-animals.html has lost its header or the drawing in it,\n"
            "and the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--smalls" data-fit="card"><header class="rsa-head">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p></header></div>',
        f"A dark card, the dark under a wooden floor. Small pale capitals reading {plain(over.group(1))}, "
        f"then \u201c{p['h1text']}\u201d in a chunky, friendly pale letter, then {plain(sub.group(1))}. "
        f"Under it: {p['desc_plain']} On the right, the underside of the floorboards along the top with "
        f"thin bright lines of daylight showing between them, long pale strips of that light lying on the "
        f"dusty ground below, and a small brown mouse with pink ears standing in one of the strips.",
    )


def card_dogs(p):
    # THE HEADER IS LIFTED WHOLE, drawing and all, so the card cannot show a
    # different park; the lede goes under it on the snow.
    head = re.search(r'<header class="rad-head">(.*?)</header>', p["src"], re.S)
    over = re.search(r'<p class="rad-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="rad-sub">(.*?)</p>', p["src"], re.S)
    if not (head and over and sub and 'class="rad-sign"' in head.group(1)):
        raise SystemExit(
            "REFUSING: rescue-a-dog.html has lost its header or the drawing in it, and\n"
            "the card is those. Redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--dogs" data-fit="card"><header class="rad-head">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p></header></div>',
        f"A card as white as snow with a pale blue-grey sky along the top and a low pale sun in it. "
        f"Small grey capitals reading {plain(over.group(1))}, then \u201c{p['h1text']}\u201d in a "
        f"heavy, round, dark letter, then {plain(sub.group(1))}. Under it: {p['desc_plain']} On the "
        f"right, a park bench in the snow with a long blue shadow falling away from the sun, a line of "
        f"blue paw prints leading across the snow to it, and a golden dog sitting beside the bench "
        f"with a floppy ear, a red collar and its tail up.",
    )


def card_nowplaying(p):
    # THE HEADER IS LIFTED WHOLE -- over-line, h1, sub-line and the two screens'
    # ornament -- and the lede is the page's og:description, so the card cannot
    # say what the poster does not. It names no room and no song: the bill is
    # printed off the rooms and changes when they do, and a card is the one
    # surface nobody would think to reprint.
    head = re.search(r'(<header class="np-head">.*?</header>)', p["src"], re.S)
    over = re.search(r'<p class="np-over">(.*?)</p>', p["src"], re.S)
    sub = re.search(r'<p class="np-sub">(.*?)</p>', p["src"], re.S)
    if not head or not over or not sub:
        raise SystemExit(
            "REFUSING: now-playing.html has lost its header, the line over its name\n"
            "or the line under it, and the card is the header. Redesign the card on\n"
            "purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--nowplaying" data-fit="card">'
        f'<div class="np-column"><div class="np-sheet">{head.group(1)}'
        f'<p class="og-lede">{p["desc"]}</p></div></div>'
        f'</div>',
        f"A night-dark card with a dark green painted poster column standing up it, a domed "
        f"cap on top and its foot running off the bottom, and a pale screenprinted poster "
        f"pasted round the column, "
        f"shaded where the column curves away at both edges. In small capitals: "
        f"{plain(over.group(1))}. Then \u201c{p['h1text']}\u201d in a wide, heavy, round-"
        f"shouldered face, printed in a dark aubergine with a thin red edge on one side and "
        f"a thin blue edge on the other, where the two screens have slipped. Then, in small "
        f"capitals: {plain(sub.group(1))}. Beside the title, a red disc like a record and a "
        f"blue wave printed over it, and where they cross a third, darker colour. Under it: "
        f"{p['desc_plain']}",
    )


def card_community(p):
    # THE THREE LINES ARE LIFTED FROM THE PAGE, the window seat is the page's own
    # drawing, and the lede is the page's og:description, so the card cannot say
    # what the room does not.
    over = re.search(r'<p class="ctr-over">(.*?)</p>', p["src"], re.S)
    line = re.search(r'<p class="ctr-head__line">(.*?)</p>', p["src"], re.S)
    if not over or not line or not p.get("window"):
        raise SystemExit(
            "REFUSING: community-center.html has lost the line over its name, the line\n"
            "under it or its window seat, and the card is built around all three.\n"
            "Redesign the card on purpose.")
    o_html, l_html = over.group(1).strip(), line.group(1).strip()
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    return (
        "",
        f'<div class="og og--community" data-fit="card">'
        f'<div class="og-row">'
        f'<div class="og-words"><p class="ctr-over">{o_html}</p>{p["h1"]}'
        f'<p class="ctr-head__line">{l_html}</p></div>'
        f'<div class="og-window">{p["window"]}</div>'
        f'</div>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A wall of pale sage lime plaster. In dark rounded letters: {plain(o_html)}, then "
        f"\u201c{p['h1text']}\u201d, then {plain(l_html)}. Beside them, a drawing of a deep window "
        f"bay with a rounded top, its edge catching the light, and in it a big arched window with "
        f"pale wooden frames looking out onto soft green hills under a pale sky, a few round trees "
        f"and a path going over the hill. On the sill a plant in a terracotta pot trails down; "
        f"under the window a deep built-in wooden seat with a moss-green cushion, two pillows, a "
        f"folded throw and a book. Under it all, in dark ink on the plaster: {p['desc_plain']}",
    )


def card_world(p):
    # THE WEB IS THE PAGE'S OWN DRAWING, lifted from what make-world.py wrote, so
    # there is one drawing of it and not two; the name, the tagline and the line
    # under them are the page's own. Nothing live is on it: a card is not a
    # snapshot of who was in which room on the day it was drawn.
    web = re.search(r"<!-- world:web:begin -->(.*?)<!-- world:web:end -->", p["src"], re.S)
    tag = re.search(r'<p class="www-tag">(.*?)</p>', p["src"], re.S)
    if not (web and "<svg" in web.group(1) and tag):
        raise SystemExit(
            "REFUSING: world.html has lost its web or its tagline, and its card is built out\n"
            "of both. Run make-world.py, or redesign the card on purpose.")
    plain = lambda h: html.unescape(re.sub(r"<[^>]+>", "", h)).strip()
    t_html = tag.group(1).strip()
    return (
        "",
        f'<div class="og og--world" data-fit="card">'
        f'<div class="www-web og-web">{web.group(1)}</div>'
        f'<div class="www-head">{p["h1"]}<p class="www-tag">{t_html}</p></div>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'</div>',
        f"A spider\u2019s orb web on a deep indigo ground, the moment the dawn reaches it: "
        f"the threads on the left lit a warm rose gold along their length, with drops of dew "
        f"on them, the threads on the right still dark, and a small garden of leaves at every "
        f"point the web is tied to. At its hub a garden spider with a cross on its back. Under "
        f"it, in a fine italic serif, \u201c{p['h1text']}\u201d, then: {plain(t_html)}. Then: {p['desc_plain']}",
    )


def card_map(p):
    # THE CORNER OF THE MODEL IS LIFTED FROM THE PAGE: the first few lots out of
    # what make-map.py wrote, with the rooms behind them and the back stair left
    # off and the ids taken out, because a card is not a second map and an id
    # belongs to the page. The words beside it are the page's own.
    sub = re.search(r'<p class="mm-sub">(.*?)</p>', p["src"], re.S)
    lots = re.findall(r'<li class="mm-lot mm-lot--[we][^"]*">.*?</li>(?=\s*<li class="mm-lot|\s*</ol>)', p["src"], re.S)
    if not (sub and len(lots) >= 4):
        raise SystemExit(
            "REFUSING: map.html has lost its line under the name or the model's lots, and\n"
            "its card is built out of both. Run make-map.py, or redesign the card on purpose.")
    corner = []
    for lot in lots[:4]:
        # The toy theatre on the stoop row is Paper Street's way in, with a card
        # of its own; the corner stays the size it was drawn for.
        lot = re.sub(r'<span class="sr">.*?</span>|<ul class="mm-behind">.*?</ul>|<p class="mm-stair">.*?</p>|<div class="mm-stack">.*?</ul></div>|<a class="mm-theatre".*?</a>', "", lot, flags=re.S)
        corner.append(re.sub(r'\s(id|href|aria-current)="[^"]*"', "", lot).replace("<a ", "<span ").replace("</a>", "</span>"))
    names = [html.unescape(re.sub(r"<[^>]+>", "", n)) for n in re.findall(r'<span class="mm-name">(.*?)</span>', "".join(corner))]
    sub_html = sub.group(1).strip()
    sub_plain = html.unescape(re.sub(r"<[^>]+>", "", sub_html)).strip()
    return (
        "",
        f'<div class="og og--map" data-fit="card">'
        f'<div class="og-words"><p class="og-over">On the pavement, by the front door</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{sub_html}</p>'
        f'<p class="og-lede">{p["desc"]}</p></div>'
        f'<div class="mm-board og-corner" aria-hidden="true"><ol class="mm-lots">{"".join(corner)}</ol></div>'
        f'</div>',
        f"A card the dark green of a cutting mat, with its grid printed across it in paler "
        f"lines. Small pale capitals reading on the pavement, by the front door, then "
        f"\u201c{p['h1text']}\u201d very large in white upright hand-lettered capitals, and "
        f"under it: {sub_plain} Then: {p['desc_plain']} Down the right-hand side, a corner "
        f"of the model on a pale board: a pencilled road with a dashed centre line and "
        f"small white card buildings standing either side of it, each lettered by hand "
        f"\u2014 {', '.join(names)} \u2014 with a strip of yellow tape on one reading "
        f"you are here.",
    )


def card_collection(p):
    # THE GALLERY IS LIFTED FROM THE PAGE, and so are the line under the name
    # and the window line that says in words what the drawing shows -- so the
    # card's alt cannot claim a lamp is lit that the room has switched off. The
    # lede is the page's own og:description.
    sub = re.search(r'<p class="cc-sub">(.*?)</p>', p["src"], re.S)
    win = re.search(r'<p class="cc-window">In the picture: (.*?)</p>', p["src"], re.S)
    if not (sub and win):
        raise SystemExit(
            "REFUSING: collection-collection.html has lost its line under the name or the\n"
            "window line under the drawing, and its card is built out of both. Redesign the\n"
            "card on purpose.")
    sub_html = sub.group(1).strip()
    sub_plain = html.unescape(re.sub(r"<[^>]+>", "", sub_html)).strip()
    win_plain = html.unescape(re.sub(r"<[^>]+>", "", win.group(1))).strip()
    return (
        "",
        f'<div class="og og--collection" data-fit="card">'
        f'<p class="og-over">A shopfront on the street</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{sub_html}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-gallery">{p["gallery"]}</div>'
        f'</div>',
        f"A near-black card, the unlit floor of a gallery. Small pale-grey capitals reading a "
        f"shopfront on the street, then \u201c{p['h1text']}\u201d in a large, sharp, "
        f"high-contrast bone-white serif, and under it: {sub_plain} Then: {p['desc_plain']} "
        f"Across the bottom, a drawing in thin dim lines of {win_plain[0].lower() + win_plain[1:]}",
    )


def card_dead_tired(p):
    # THE DOORWAY IS LIFTED FROM THE PAGE and the est. line is written here
    # because it is the room's one joke rather than its description; the lede
    # is the page's own og:description, so the card cannot say what the room
    # does not.
    est = re.search(r'<p class="dts-est">(.*?)</p>', p["src"], re.S)
    if not est:
        raise SystemExit(
            "REFUSING: dead-tired-society.html has no est. line under its name, and its\n"
            "card is built around one. Redesign the card on purpose.")
    est_html = est.group(1).strip()
    est_plain = html.unescape(re.sub(r"<[^>]+>", "", est_html)).strip()
    return (
        "",
        f'<div class="og og--dead-tired" data-fit="card">'
        f'<p class="og-over">On the street &middot; borrowed after hours</p>'
        f'{p["h1"]}'
        f'<p class="og-est">{est_html}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-doorway">{p["doorway"]}</div>'
        f'</div>',
        f"A dark plum card, the colour of a room with the lights off. Small grey capitals "
        f"reading on the street, borrowed after hours, then \u201c{p['h1text']}\u201d in a "
        f"large old-fashioned serif in pale lilac, and under it in the same serif: "
        f"{est_plain}. Then, in a plain rounded sans: {p['desc_plain']} Across the bottom "
        f"half, a drawing of the room from inside by the door: the door stands ajar on the "
        f"left and a hard wedge of pale green-white corridor light comes through the gap and "
        f"lies across the floor. Everything else is in the shade outside that wedge \u2014 a "
        f"beanbag with a blanket on it, a mug, a stacking chair with a coat over it, a "
        f"mattress on the floor with a pillow, a pair of kicked-off shoes and an armchair "
        f"\u2014 and nobody is drawn. The long light on the ceiling is off, and so is the "
        f"switch by the door.",
    )


def card_looming(p):
    # THE SUBTITLE IS LIFTED FROM THE PAGE, so the card cannot describe a room
    # the room does not describe. The cliffs are drawn here rather than lifted
    # because the page's own drawing is 900x300 and this is a 1200x630 box with
    # most of the height already spoken for by words.
    return (
        "",
        f'<div class="og og--looming" data-fit="card">'
        f'<p class="og-over">Turning 03 &middot; The Outskirts &middot; the rocks were here first</p>'
        f'{p["h1"]}'
        f'<p class="og-sub">{p["amphisub"]}</p>'
        f'<p class="og-lede">{p["desc"]}</p>'
        f'<div class="og-cliffs" data-fit="cliffs">'
        f'<svg viewBox="0 0 1200 210" fill="none" xmlns="http://www.w3.org/2000/svg">'
        f'<path d="M0 210 V44 L62 8 L112 44 L158 0 L212 56 L252 26 L296 92 L330 64 L366 128 '
        f'L392 150 L392 210 Z" fill="#241E18"/>'
        f'<path d="M1200 210 V30 L1138 2 L1092 42 L1042 0 L992 62 L954 34 L912 100 L880 76 '
        f'L846 136 L820 156 L820 210 Z" fill="#241E18"/>'
        f'<path d="M0 210 V128 L52 100 L104 136 L152 106 L200 146 L244 120 L292 158 L336 136 '
        f'L392 168 L392 210 Z" fill="#1B1713"/>'
        f'<path d="M1200 210 V116 L1148 88 L1096 124 L1048 94 L1000 134 L956 110 L908 148 '
        f'L864 126 L820 160 L820 210 Z" fill="#1B1713"/>'
        f'<path d="M392 210 V168 H820 V210 Z" fill="#0C0A09"/>'
        f'<path d="M392 168 H820" stroke="#4FD8C8" stroke-width="2.4" opacity=".75"/>'
        f'<path d="M410 168 L392 86 L434 168 Z" fill="#A579F0" opacity=".11"/>'
        f'<path d="M802 168 L820 80 L778 168 Z" fill="#A579F0" opacity=".11"/>'
        f'<path d="M350 178 L332 108 L376 178 Z" fill="#A579F0" opacity=".14"/>'
        f'<path d="M862 178 L880 102 L836 178 Z" fill="#A579F0" opacity=".14"/>'
        f'<rect x="344" y="176" width="16" height="11" rx="2" fill="#A579F0"/>'
        f'<rect x="852" y="176" width="16" height="11" rx="2" fill="#A579F0"/>'
        f'<rect x="402" y="164" width="14" height="9" rx="2" fill="#A579F0"/>'
        f'<rect x="796" y="164" width="14" height="9" rx="2" fill="#A579F0"/>'
        f'<ellipse cx="86" cy="148" rx="22" ry="11" fill="#4FD8C8" opacity=".8"/>'
        f'<ellipse cx="156" cy="120" rx="14" ry="7" fill="#4FD8C8" opacity=".6"/>'
        f'<ellipse cx="42" cy="182" rx="17" ry="8" fill="#4FD8C8" opacity=".74"/>'
        f'<ellipse cx="232" cy="162" rx="25" ry="10" fill="#4FD8C8" opacity=".66"/>'
        f'<ellipse cx="308" cy="192" rx="15" ry="7" fill="#4FD8C8" opacity=".56"/>'
        f'<ellipse cx="180" cy="196" rx="20" ry="8" fill="#4FD8C8" opacity=".6"/>'
        f'<ellipse cx="1114" cy="142" rx="23" ry="11" fill="#4FD8C8" opacity=".8"/>'
        f'<ellipse cx="1042" cy="116" rx="14" ry="7" fill="#4FD8C8" opacity=".58"/>'
        f'<ellipse cx="1158" cy="178" rx="17" ry="8" fill="#4FD8C8" opacity=".72"/>'
        f'<ellipse cx="968" cy="158" rx="24" ry="10" fill="#4FD8C8" opacity=".64"/>'
        f'<ellipse cx="892" cy="190" rx="15" ry="7" fill="#4FD8C8" opacity=".55"/>'
        f'<ellipse cx="1020" cy="194" rx="19" ry="8" fill="#4FD8C8" opacity=".58"/>'
        f'<ellipse cx="128" cy="62" rx="10" ry="5" fill="#4FD8C8" opacity=".28"/>'
        f'<ellipse cx="1072" cy="50" rx="10" ry="5" fill="#4FD8C8" opacity=".28"/>'
        f'</svg></div>'
        f'</div>',
        f"A very dark card, almost black, with two enormous rock masses rising from the "
        f"bottom corners and going up off the top edge, and a low dark stage between them. "
        f"Small grey capitals reading turning 03, The Outskirts, the rocks were here first, "
        f"then “{p['h1text']}” in a heavy slab in off-white, and under it in "
        f"cyan-green: {p['amphisub_plain']} Then, in a plain sans: {p['desc_plain']} Four "
        f"small violet lamps stand at the foot of the rocks throwing pale violet cones "
        f"upward, and scattered across both rock faces are patches of lichen glowing "
        f"cyan-green, brightest near the ground and fainter further up.",
    )


CARDS = {
    "street":       card_street,
    "room-pony":    card_pony,
    "room-zine":    card_zine,
    "room-quantum": card_quantum,
    "room-enid":    card_enid,
    "room-play":    card_play,
    "room-chappell": card_chappell,
    "room-arcade":  card_arcade,
    "game-quill":   card_quill,
    "game-otter":   card_otter,
    "game-pebble":  card_pebble,
    # KEYED TO THE EDITION, not to .pebbleboard, so a new edition cannot inherit
    # the last one's face by sharing the room's chrome class. Same split as the
    # Arcade's: the thing that styles and the thing that unfurls are never one
    # word, and no ordering inside a class attribute decides which card a page
    # gets.
    "board-2026-summer": card_board,
    "campgrounds":  card_camp,
    "outskirts":    card_outskirts,
    "caverns":      card_caverns,
    "frosty":       card_frosty,
    "breezy":       card_breezy,
    "mycelium":     card_mycelium,
    "bigsteep":     card_bigsteep,
    "glowgo":       card_glowgo,
    "rave":         card_rave,
    "cooldown":     card_cooldown,
    "watchroom":    card_watchroom,
    "oproom":       card_oproom,
    "edroom":       card_edroom,
    "whroom":       card_whroom,
    "cfroom":       card_cfroom,
    "cvroom":       card_cvroom,
    "townhall":     card_townhall,
    "fbroom":       card_fbroom,
    "drroom":       card_drroom,
    "bdroom":       card_bdroom,
    "mdroom":       card_mdroom,
    "esroom":       card_esroom,
    "room-neurohome": card_neurohome,
    "room-words-bud-beats": card_wbb,
    "room-sandbox": card_sandbox,
    "room-spaceholder-saloon": card_ss,
    "mud":          card_mud,
    "lagoon":       card_lagoon,
    "sithen":       card_sithen,
    "covenstead":   card_covenstead,
    "samefood":     card_samefood,
    "vital":        card_vital,
    "community":    card_community,
    "now-playing":  card_nowplaying,
    "plural-mural": card_mural,
    "pando":        card_pando,
    "fridge":       card_fridge,
    "stair":        card_stair,
    "notebook":     card_notebook,
    "glasshouse":   card_glasshouse,
    "cookin":       card_cookin,
    "purrs":        card_purrs,
    "brewstew":     card_brewstew,
    "bough":        card_bough,
    "arbour":       card_arbour,
    "luis-burrow":  card_burrow,
    "brickhouse":   card_brickhouse,
    "cavendish-classroom": card_classroom,
    "summit":       card_summit,
    "natures":      card_natures,
    "sanctuary":    card_sanctuary,
    "solarfarm":    card_solarfarm,
    "gentlehelp":   card_gentlehelp,
    "chaosgarden":  card_chaosgarden,
    "honestybox":   card_honestybox,
    "dairy":        card_dairy,
    "champuru":     card_champuru,
    "ballroom":     card_ballroom,
    "excursions":   card_excursions,
    "retail-therapy": card_retail_therapy,
    "comfort-station": card_comfort_station,
    "mixedfarm":    card_mixedfarm,
    # A room you have to know the address of, and the room behind its door
    # (tools/unlisted.py). Each its own card, for every room's reason.
    "wooddoor":     card_wooddoor,
    "snug":         card_snug,
    "pint":         card_pint,
    "dogrun":       card_dogrun,
    "truckstop":    card_truckstop,
    "greenspace":   card_greenspace,
    "junkpile":     card_junkpile,
    "cats":         card_cats,
    "dogs":         card_dogs,
    "smalls":       card_smalls,
    "brasstacks-room": card_brasstacks,
    "cavendish":    card_cavendish,
    "live-room":    card_live,
    "doom-scoop":   card_scoop,
    "room-broadside": card_broadside,
    "room-library": card_library,
    "room-lspace":  card_lspace,
    "room-oook":    card_oook,
    "widdershins": card_wds,
    "clacks-tower": card_clk,
    "sunshine":    card_ssd,
    "golem-trust": card_gtr,
    "dressup":      card_dressup,
    "bodymind-booth": card_booth,
    "chimera-obscura": card_chimera,
    "community-care": card_care,
    "coping": card_cop,
    "pets": card_pts,
    "volunteers": card_vol,
    "quiet-stall": card_qst,
    "loo-with-a-view": card_lwv,
    "seaside": card_sea,
    "haunted": card_hh,
    "paper-street": card_ps,
    "cel-street": card_cel,
    "show-your-work": card_syw,
    "breaker": card_bkb,
    "fancy-dress": card_fancy,
    "collections":  card_collection,
    "mapping":      card_map,
    "dead-tired":   card_dead_tired,
    "laughingstock": card_laughingstock,
    "picture-house": card_picture_house,
    "dance-punks":  card_dance_punks,
    "small-hours":  card_small_hours,
    "repeater":     card_repeater,
    "nothing-for-sale": card_nothing_for_sale,
    "looming":      card_looming,
    "garden":       card_garden,
    "room-yurt":    card_yurt,
    "room-reading": card_reading,
    "room-music":   card_music,
    "room-cinema":  card_cinema,
    "room-myths":   card_myths,
    "room-hollow":  card_hollow,
    "room-pod":     card_pod,
    "room-looking-glass": card_lgh,
    "room-rivendell": card_rvd,
    "room-secret-garden": card_sgd,
    "room-midwinter": card_mdw,
    "room-star-window": card_stw,
    "room-kaleidoscope": card_kld,
    "room-space-time": card_spt,
    "room-cloud-atlas": card_cla,
    "room-horizons-cafe": card_hzc,
    "room-community-showground": card_csg,
    "room-left-hand": card_lhd,
    "room-midsummer": card_mnd,
    "room-avalon": card_avl,
    "hermitage":    card_herm,
    "club":         card_club,
    "room-latibulum": card_latibulum,
    "room-jungle":  card_jungle,
    "room-den":     card_den,
    "room-mopery":  card_mopery,
    "room-oracle":  card_oracle,
    "meadow":       card_swg,
    "room-doom":    card_doom,
    "room-guild":   card_guild,
    "room-feed":    card_feed,
    "room-source":  card_source,
    "room-zibaldone": card_zibaldone,
    "room-rabbit-hole": card_hole,
    "room-checkpoint": card_checkpoint,
    "room-foundry": card_foundry,
    "room-danny":   card_danny,
    "room-plain":   card_plain,
    "room-world":   card_world,
}


# ── Reading the pages ──────────────────────────────────────────────────────

def field(src, pat, flags=re.S):
    m = re.search(pat, src, flags)
    return m.group(1).strip() if m else ""


def read_page(path):
    src = path.read_text()
    body = field(src, r'<body[^>]*class="([^"]+)"')
    h1 = field(src, r"(<h1\b.*?</h1>)")
    desc = field(src, r'<meta property="og:description" content="([^"]*)"')
    canon = field(src, r'<link rel="canonical" href="([^"]+)"')
    room = next((c for c in body.split() if c in CARDS), None)
    return {
        "file": path.name,
        "stem": path.stem,
        "body": body,
        "room": room,
        "h1": h1,
        "h1text": re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h1))).strip(),
        "desc": desc,
        "desc_plain": html.unescape(desc),
        "canonical": canon,
        "src": src,
        "path": path,
    }


def main():
    browser = find_browser()
    # 404.html IS THE ONE PAGE WITH NO CARD, AND IT IS NAMED RATHER THAN
    # SKIPPED BY SHAPE. It is served at whatever address somebody mistyped, so
    # it has no og:url to hang a card on, and a card for it would unfurl a
    # broken link as though it were a page. Everything else still refuses to
    # build without a card of its own.
    pages = [read_page(p) for p in sorted(ROOT.glob("*.html")) if p.name not in NO_CARD]

    unknown = [(p["file"], p["body"]) for p in pages if not p["room"]]
    if unknown:
        raise SystemExit(
            "REFUSING: no card is designed for these pages' rooms:\n  "
            + "\n  ".join(f"{f}  (body class=\"{b}\")" for f, b in unknown)
            + "\n\nA new room needs a card of its own, written in this file beside the "
            "others.\nDo not let it fall back to the plain one: the card is the "
            "only part\nof a room most people see, and it would wear somebody else's "
            "face silently."
        )

    thin = [p["file"] for p in pages if not (p["h1"] and p["desc"] and p["canonical"])]
    if thin:
        raise SystemExit(
            f"REFUSING: h1, og:description or canonical missing on: {', '.join(thin)}.\n"
            "The card is built out of the page's own words; it cannot invent them."
        )

    # og:image has to be absolute, and the site's own origin is already written
    # down once in every page's canonical. Taking it from there rather than from
    # a constant in this file means one fewer place for the domain to be stale.
    origins = {p["canonical"].split("/")[0] + "//" + p["canonical"].split("/")[2]
               for p in pages}
    if len(origins) != 1:
        raise SystemExit(
            "REFUSING: the pages disagree about what site they are on:\n  "
            + "\n  ".join(sorted(origins))
            + "\nog:image must be absolute, so the wrong origin is a card that never loads."
        )
    base = origins.pop()

    # Some rooms build their card out of something the page already holds --
    # lifted whole rather than retyped, for the same reason the h1 is: a card
    # that repeats the page in its own words is a card that can come to
    # disagree. The campground's stream and the yurt's crown and fairy lights
    # are drawings rather than lists, and the rule is the same for a drawing.
    lifted = {}
    for key, page, pat in (
        ("tagline",  "index.html",        r'(<ul class="tagline">.*?</ul>)'),
        ("stickers", "enids-room.html",   r'(<ul class="stickers">.*?</ul>)'),
        ("stream",   "campgrounds.html",  r'(<div class="stream".*?</div>)'),
        ("hedge",    "the-garden.html",   r'(<div class="gd-hedge".*?</svg>\s*</div>)'),
        ("lights",   "faery-yurt.html",   r'(<div class="lights".*?</div>)'),
        ("scene",    "faery-reading-room.html", r'(<svg class="rdr-scene".*?</svg>)'),
        ("mscene",   "faery-music-room.html", r'(<svg class="mus-scene".*?</svg>)'),
        ("cscene",   "faery-cinema-room.html", r'(<svg class="cin-scene".*?</svg>)'),
        ("cstrip",   "faery-cinema-room.html", r'(<svg class="cin-strip".*?</svg>)'),
        ("myscene",  "faery-myths-room.html", r'(<svg class="myth-scene".*?</svg>)'),
        ("hscene",   "glow-wild-hollow.html", r'(<svg class="hollow-scene".*?</svg>)'),
        ("podscene", "play-pod.html",     r'(<svg class="ppd-scene".*?</svg>)'),
        ("lghglass", "looking-glass-house.html", r'(<svg class="lgh-glass".*?</svg>)'),
        ("rvdvale", "the-road-to-rivendell.html", r'(<svg class="rvd-vale".*?</svg>)'),
        ("sgdstage", "the-secret-garden.html", r'(<div class="sgd-stage".*?</svg>\s*</div>)'),
        ("mdwstage", "midwinter-in-the-yurt.html", r'(<div class="mdw__stage".*?</svg>\s*</div>)'),
        ("sptart", "space-time.html", r'(<svg class="spt-art".*?</svg>)'),
        ("claart", "cloud-atlas.html", r'(<svg class="cla-art".*?</svg>)'),
        ("hzcart", "horizons-cafe.html", r'(<svg class="hzc-art".*?</svg>)'),
        ("csgart", "community-showground.html", r'(<svg class="csg-art".*?</svg>)'),
        ("lhdart", "the-left-hand-of-darkness.html", r'(<svg class="lhd-art".*?</svg>)'),
        ("mndstage", "a-midsummer-nights-dream.html", r'(<div class="mnd-stage".*?</svg>\s*</div>)'),
        ("avlstage", "avalon.html", r'(<div class="avl-stage".*?</svg>\s*</div>)'),
        ("crown",    "faery-yurt.html",   r'(<div class="crown".*?</svg>\s*</div>)'),
        ("cabin",    "solarpunk-hermitage.html", r'(<div class="cabin".*?</svg>\s*</div>)'),
        ("esmx",     "quill-drift.html",  r'(<svg class="sprite".*?</svg>)'),
        ("bulbs",    "arcade.html",       r'(<div class="bulbs".*?</div>)'),
        ("roundel",  "latibulum.html",    r'(<div class="roundel".*?</svg>\s*</div>)'),
        ("canopy",   "jungle-room.html",  r'(<svg class="canopy-roof".*?</svg>)'),
        ("well",     "rabbit-hole.html",  r'(<svg class="rh-well".*?</svg>)'),
        ("bed",      "healing-checkpoint.html", r'(<svg class="hc-bed".*?</svg>)'),
        ("doorway",  "dead-tired-society.html", r'(<svg class="dts-doorway".*?</svg>)'),
        ("table",    "samefood-cafe.html", r'(<svg class="sf-table-art".*?</svg>)'),
        ("shelf",    "vital-plant-living.html", r'(<svg class="vpl-shelf-art".*?</svg>)'),
        ("window",   "community-center.html", r'(<svg class="ctr-window".*?</svg>)'),
        ("stand",    "dopamine-dress-up-den.html", r'(<svg class="dd-stand".*?</svg>)'),
        ("booth",    "bodymind-booth.html", r'(<svg class="bmb-booth".*?</svg>)'),
        ("chmscene", "chimera-obscura.html", r'(<svg class="chm-scene__draw".*?</svg></g></svg>)'),
        ("cmcroof",  "community-care.html", r'(<svg class="cmc-canopy".*?</svg>)'),
        ("copeye",   "coping.html",       r'(<svg class="cop-eye".*?</svg>)'),
        ("ptsfloor", "pets.html",         r'(<svg class="pts-floor".*?</svg>)'),
        ("volloom",  "volunteers.html",   r'(<svg class="vol-loom".*?</svg>)'),
        ("qstroom",  "the-quiet-stall.html", r'(<svg class="qst-room".*?</svg>)'),
        ("lwvview",  "loo-with-a-view.html", r'(<svg class="lwv-view".*?</svg>)'),
        ("seafront", "seaside-convenience.html", r'(<svg class="sea-front".*?</svg>)'),
        ("wdscity",  "widdershins.html",  r'(<svg class="wds-city".*?</svg>)'),
        ("clkcabin", "clacks-tower.html", r'(<svg class="clk-cabin".*?</svg>)'),
        ("ssdyard",  "sunshine-sanctuary.html", r'(<svg class="ssd-yard".*?</svg>)'),
        ("hhset",    "haunted-house.html", r'(<svg class="hh-set".*?</svg>)'),
        ("psarch",   "paper-street.html", r'(<svg class="ps-arch".*?</svg>)'),
        ("celsky",   "cel-street.html",   r'(<svg class="cel-sky".*?</svg>)'),
        ("sywgarage", "show-your-work.html", r'(<svg class="syw-garage".*?</svg>)'),
        ("bkbcab",   "breaker-breaker.html", r'(<svg class="bkb-cab".*?</svg>)'),
        ("veils",    "fantasy-fancy-dress.html", r'(<svg class="ffd-veils".*?</svg>)'),
        ("gallery",  "collection-collection.html", r'(<svg class="cc-gallery".*?</svg>)'),
        ("stage",    "laughingstock.html", r'(<svg class="ls-stage".*?</svg>)'),
        ("house",    "lightbulb-picture-house.html", r'(<svg class="lph-auditorium".*?</svg>)'),
        ("crowd",    "dance-punks.html",  r'(<svg class="dp-crowd".*?</svg>)'),
        ("diner",    "small-hours.html",  r'(<svg class="sh-diner".*?</svg>)'),
        ("ridge",    "repeater.html",     r'(<svg class="rp-ridge".*?</svg>)'),
        ("ring",     "nothing-for-sale.html", r'(<svg class="nfs-ring".*?</svg>)'),
        ("galley",   "foundry.html",      r'(<svg class="fo-galley".*?</svg>)'),
        ("falls",    "the-den.html",      r'(<svg class="falls".*?</svg>)'),
        ("otter",    "otterly-adorbs.html", r'(<div class="otter" id="otter".*?</div>\s*</div>)'),
        ("ottdefs",  "otterly-adorbs.html", r'(<svg class="arc-defs" width="0" height="0".*?</defs></svg>)'),
        ("peng",     "penguin-pebbling.html", r'(<div class="peng" id="peng-you".*?</div>\s*</div>)'),
        ("spines",   "the-mopery.html",   r'(<div class="mop-shelf">.*?</div>)'),
        ("clearing", "swaying-sweetgrass.html", r'(<div class="swg-band swg-pit".*?</div>)'),
        ("pengdefs", "penguin-pebbling.html", r'(<svg class="pen-defs" width="0" height="0".*?</defs></svg>)'),
    ):
        lifted[key] = field((ROOT / page).read_text(), pat)
        if not lifted[key]:
            raise SystemExit(
                f"REFUSING: the {key} list is gone from {page}, and that room's card "
                "is built\nout of it. Redesign the card on purpose rather than "
                "letting it render empty."
            )

    # THE GUILD'S CARD LISTS THE DIFFICULTY CLASSES THAT ARE ACTUALLY POSTED,
    # read off the board's own rows for the campground's reason: a card must not
    # be able to advertise something its page does not have. If every job in the
    # field were ever taken down, this card would stop claiming class III rather
    # than keep saying it out of a string literal in this file.
    guild = (ROOT / "adventurers-guild.html").read_text()
    seen, rows, spoken = set(), [], []
    for numeral, where in re.findall(
            r'<p class="job__class"><span class="sr">[^<]*</span>'
            r'([IVX]+)<span class="job__where">([^<]+)</span>', guild):
        if numeral in seen:
            continue
        seen.add(numeral)
        rows.append(f'<div class="og-row"><p class="og-cl">{numeral}</p>'
                    f'<p class="og-cw">{where}</p></div>')
        spoken.append(f"{numeral}, {where}")
    if not rows:
        raise SystemExit(
            "REFUSING: adventurers-guild.html has no jobs posted on it, and its card\n"
            "is a list of the classes they come in. Redesign the card on purpose rather\n"
            "than letting it render an empty board."
        )
    lifted["classes"] = "".join(rows)
    lifted["classes_alt"] = "; ".join(spoken)

    # THE CAMPGROUND'S CARD LISTS ITS PITCHES, AND IT USED TO LIST THEM BY HAND.
    # Three of them, typed into a string literal here and again into the alt
    # text, in a file whose whole argument is that a card must not be able to
    # disagree with its page. The field grows a plot every time somebody takes
    # one, so the card reads them off the board's own posts instead. The alt
    # text is the same list lowercased, for the same reason.
    nos = re.findall(r'<span class="pitch__no">([^<]+)</span>',
                     (ROOT / "campgrounds.html").read_text())
    if not nos:
        raise SystemExit(
            "REFUSING: campgrounds.html has no pitch numbers on it, and its card\n"
            "is a list of them. Redesign the card on purpose rather than letting it\n"
            "render a field with no plots in it."
        )
    lifted["pitches"] = " · ".join(nos)
    # The alt text takes commas rather than the card's middots, because a middot
    # is a piece of typesetting and a screen reader reads it out as one.
    lifted["pitches_alt"] = ", ".join(n.lower() for n in nos)

    # THE OUTSKIRTS' CARD LISTS ITS TURNINGS, read off its own boards -- the
    # campground's rule, one area over. A road out of town grows a turning
    # whenever somebody takes one, and a card naming a turning that is not there
    # is the surface nobody would think to check.
    turns = re.findall(r'<span class="turning__no">([^<]+)</span>',
                       (ROOT / "the-outskirts.html").read_text())
    if not turns:
        raise SystemExit(
            "REFUSING: the-outskirts.html has no turning numbers on it, and its card\n"
            "is a list of them. Redesign the card on purpose rather than letting it\n"
            "render a road with nothing off it."
        )
    lifted["turnings"] = " · ".join(turns)
    # Commas rather than middots, lowercased: the field's card made the same
    # call, because a middot is typesetting and a screen reader says it out loud.
    lifted["turnings_alt"] = ", ".join(t.lower() for t in turns)

    # THE CAVERNS' CARD LISTS ITS LEVELS, read off the lift panel for the same
    # reason: a panel grows a button whenever a room opens under the street.
    levels = re.findall(r'<span class="cav-stop__no">(?:LEVEL )?([^<]+)</span>',
                        (ROOT / "arlesglad-caverns.html").read_text())
    if not levels:
        raise SystemExit(
            "REFUSING: arlesglad-caverns.html has no levels on its lift panel, and\n"
            "its card is a list of them. Redesign the card on purpose rather than\n"
            "letting it render a lift that goes nowhere."
        )
    lifted["levels"] = " · ".join(levels)
    lifted["levels_alt"] = ", ".join(levels)

    # STAY FROSTY'S CARD CARRIES THE ROOM'S OWN WALL AND THE DATA FILE'S NUMBER,
    # so neither the drawing nor the reading can drift from the room.
    frosty = (ROOT / "stay-frosty.html").read_text()
    wall = re.search(r'<div class="fro-wall" aria-hidden="true">\s*(<svg.*?</svg>)', frosty, re.S)
    if not wall:
        raise SystemExit("REFUSING: stay-frosty.html has lost its wall, and its card is built out of it.")
    lifted["frosty_wall"] = wall.group(1)
    temp = json.loads((ROOT / "data/stay-frosty.json").read_text())["temperature"]
    lifted["frosty_f"], lifted["frosty_c"] = temp["f"], temp["c"]
    breezy = re.search(r'<div class="bz-hall" aria-hidden="true">\s*(<svg.*?</svg>)',
                       (ROOT / "stay-breezy.html").read_text(), re.S)
    if not breezy:
        raise SystemExit("REFUSING: stay-breezy.html has lost its hall, and its card is built out of it.")
    lifted["breezy_hall"] = breezy.group(1)
    myc = re.search(r'<div class="myc-scene" aria-hidden="true">\s*(<svg.*?</svg>)',
                    (ROOT / "mycelium-munchies.html").read_text(), re.S)
    if not myc:
        raise SystemExit("REFUSING: mycelium-munchies.html has lost its pass, and its card is built out of it.")
    lifted["myc_scene"] = myc.group(1)
    bs = re.search(r'<div class="bs-cellar" aria-hidden="true">\s*(<svg.*?</svg>)',
                   (ROOT / "big-steep-fermentables.html").read_text(), re.S)
    if not bs:
        raise SystemExit("REFUSING: big-steep-fermentables.html has lost its racks, and its card is built out of them.")
    lifted["bs_scene"] = bs.group(1)
    rr = re.search(r'<div class="rr-scene" id="rr-scene">\s*(<svg.*?</svg>)',
                   (ROOT / "rebellion-rave-room.html").read_text(), re.S)
    rrsub = re.search(r'<p class="rr-head__sub">(.*?)</p>',
                      (ROOT / "rebellion-rave-room.html").read_text(), re.S)
    if not rr or not rrsub:
        raise SystemExit("REFUSING: rebellion-rave-room.html has lost its hangar or its tagline, and its card is built out of both.")
    # CROPPED BY ITS VIEWBOX to the decks, the booth and the floor, so nothing
    # runs past the card to be clipped.
    lifted["rave_scene"] = rr.group(1).replace('viewBox="0 0 1200 640"', 'viewBox="0 360 1200 280"', 1)
    lifted["rave_sub"] = rrsub.group(1).strip()
    lifted["rave_sub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", rrsub.group(1))).strip()
    cl = re.search(r'<div class="cool-head__art">\s*(<svg.*?</svg>)',
                   (ROOT / "cooldown-room.html").read_text(), re.S)
    if not cl:
        raise SystemExit("REFUSING: cooldown-room.html has lost its lounge, and its card is built out of it.")
    lifted["cool_scene"] = cl.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 150 1200 330"', 1)
    wr = re.search(r'<div class="wr-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "cavendish-events.html").read_text(), re.S)
    if not wr:
        raise SystemExit("REFUSING: cavendish-events.html has lost its watch room, and its card is built out of it.")
    lifted["wr_scene"] = wr.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 120 1200 330"', 1)
    op = re.search(r'<div class="op-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "cavendish-operations.html").read_text(), re.S)
    if not op:
        raise SystemExit("REFUSING: cavendish-operations.html has lost its plant room, and its card is built out of it.")
    lifted["op_scene"] = op.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 84 1200 320"', 1)
    ed = re.search(r'<div class="ed-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "cavendish-editorial.html").read_text(), re.S)
    if not ed:
        raise SystemExit("REFUSING: cavendish-editorial.html has lost its light table, and its card is built out of it.")
    lifted["ed_scene"] = ed.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 180 1200 300"', 1)
    wh = re.search(r'<div class="wh-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "cavendish-watering-hole.html").read_text(), re.S)
    if not wh:
        raise SystemExit("REFUSING: cavendish-watering-hole.html has lost its pan, and its card is built out of it.")
    lifted["wh_scene"] = wh.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 170 1200 290"', 1)
    cf = re.search(r'<div class="cf-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "cavendish-campfire.html").read_text(), re.S)
    if not cf:
        raise SystemExit("REFUSING: cavendish-campfire.html has lost its clearing, and its card is built out of it.")
    lifted["cf_scene"] = cf.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 150 1200 300"', 1)
    cv = re.search(r'<div class="cv-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "cavendish-cave.html").read_text(), re.S)
    if not cv:
        raise SystemExit("REFUSING: cavendish-cave.html has lost its ice, and its card is built out of it.")
    lifted["cv_scene"] = cv.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 56 1200 300"', 1)
    th = re.search(r'<div class="th-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "town-hall.html").read_text(), re.S)
    if not th:
        raise SystemExit("REFUSING: town-hall.html has lost its rotunda, and its card is built out of it.")
    lifted["th_scene"] = th.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 176 1200 300"', 1)
    fb = re.search(r'<div class="fb-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "town-hall-fishbowl.html").read_text(), re.S)
    if not fb:
        raise SystemExit("REFUSING: town-hall-fishbowl.html has lost its bowl, and its card is built out of it.")
    lifted["fb_scene"] = fb.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 180 1200 300"', 1)
    dr = re.search(r'<div class="dr-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "town-hall-directors.html").read_text(), re.S)
    if not dr:
        raise SystemExit("REFUSING: town-hall-directors.html has lost its door, and its card is built out of it.")
    lifted["dr_scene"] = dr.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 150 1200 300"', 1)
    bd = re.search(r'<div class="bd-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "town-hall-board.html").read_text(), re.S)
    if not bd:
        raise SystemExit("REFUSING: town-hall-board.html has lost its table, and its card is built out of it.")
    lifted["bd_scene"] = bd.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 170 1200 300"', 1)
    md = re.search(r'<div class="md-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "town-hall-moderators.html").read_text(), re.S)
    if not md:
        raise SystemExit("REFUSING: town-hall-moderators.html has lost its ceiling, and its card is built out of it.")
    lifted["md_scene"] = md.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 172 1200 300"', 1)
    es = re.search(r'<div class="es-head__art">\s*(?:<!--.*?-->\s*)?(<svg.*?</svg>)',
                   (ROOT / "town-hall-executive-session.html").read_text(), re.S)
    if not es:
        raise SystemExit("REFUSING: town-hall-executive-session.html has lost its door, and its card is built out of it.")
    lifted["es_scene"] = es.group(1).replace('viewBox="0 0 1200 480"', 'viewBox="0 70 1200 300"', 1)
    # ISHA SNOW'S CARD CARRIES HER FRONT WINDOW AND HER OVER-LINE, lifted out of
    # the page she built rather than redrawn, so the card cannot disagree with it.
    nh_src = (ROOT / "neurohome.html").read_text()
    nw = re.search(r'<div class="nh-frame">(<svg class="nh-view".*?</svg>)</div>', nh_src, re.S)
    no = re.search(r'<p class="nh-eyebrow">(.*?)</p>', nh_src, re.S)
    if not nw or not no:
        raise SystemExit("REFUSING: neurohome.html has lost its front window or its over-line, and its card is built out of both.")
    lifted["nh_window"] = nw.group(1).replace('role="img" aria-labelledby="nh-view-t nh-view-d"', 'aria-hidden="true"', 1)
    lifted["nh_over"] = no.group(1).strip()
    lifted["nh_over_plain"] = html.unescape(re.sub(r"<[^>]+>", "", no.group(1))).strip().lower()
    # KRISTINA BROOKE'S CARD CARRIES HER WINDOW AND HER KEPT-BY LINE, lifted out of
    # the page she built rather than redrawn. Her ids are renamed for the card,
    # and the link round her name is taken off, because a picture cannot be pressed.
    wbb_src = (ROOT / "words-bud-beats.html").read_text()
    ww = re.search(r'<div class="wbb-window" aria-hidden="true">\s*(<svg.*?</svg>)', wbb_src, re.S)
    wk = re.search(r'<p class="wbb-kept">(.*?)</p>', wbb_src, re.S)
    if not ww or not wk:
        raise SystemExit("REFUSING: words-bud-beats.html has lost its window or its kept-by line, and its card is built out of both.")
    lifted["wbb_window"] = (ww.group(1).replace('<svg ', '<svg aria-hidden="true" ', 1)
                            .replace('id="wbb-sky"', 'id="og-wbb-sky"').replace('url(#wbb-sky)', 'url(#og-wbb-sky)')
                            .replace('id="wbb-pane"', 'id="og-wbb-pane"').replace('url(#wbb-pane)', 'url(#og-wbb-pane)'))
    lifted["wbb_kept"] = re.sub(r"</?a\b[^>]*>", "", wk.group(1)).strip()
    lifted["wbb_kept_plain"] = html.unescape(re.sub(r"<[^>]+>", "", wk.group(1))).strip().lower()
    # NORAH'S CARD CARRIES HER HEARTH, lifted out of the page she built rather than
    # redrawn. Its title and ids go, because on a card it is a picture.
    ss_src = (ROOT / "spaceholder-saloon.html").read_text()
    ssh = re.search(r'<figure class="ss-scene">\s*(<svg viewBox="0 0 640 380".*?</svg>)', ss_src, re.S)
    if not ssh:
        raise SystemExit("REFUSING: spaceholder-saloon.html has lost its hearth, and its card is built out of it.")
    hearth = re.sub(r"<title\b.*?</title>", "", ssh.group(1), flags=re.S)
    hearth = re.sub(r'\s(?:role|aria-labelledby)="[^"]*"', "", hearth).replace("<svg ", '<svg aria-hidden="true" ', 1)
    lifted["ss_hearth"] = hearth.replace('id="ss-glow-grad"', 'id="og-ss-glow-grad"').replace(
        'url(#ss-glow-grad)', 'url(#og-ss-glow-grad)')
    # THE SANDBOX'S CARD CARRIES ITS LAPTOP'S TITLE BAR AND PROMPT, ITS DUNE AND
    # ITS SANDCASTLE, lifted out of the page rather than redrawn. The castle
    # loses its name and its ids, because on a card it is a picture, not a thing
    # with a label somebody can press.
    sb_src = (ROOT / "sandbox.html").read_text()
    sbt = re.search(r'(<div class="sb-titlebar".*?</div>)', sb_src, re.S)
    sbp = re.search(r'<p class="sb-prompt">(.*?)</p>', sb_src, re.S)
    sbd = re.search(r'(<svg class="sb-dune".*?</svg>)', sb_src, re.S)
    sbc = re.search(r'(<svg class="sb-castle".*?</svg>)', sb_src, re.S)
    if not (sbt and sbp and sbd and sbc):
        raise SystemExit("REFUSING: sandbox.html has lost its laptop's title bar, its prompt, its dune or its "
                         "sandcastle, and its card is built out of all four.")
    lifted["sb_titlebar"] = sbt.group(1)
    lifted["sb_title_plain"] = html.unescape(re.sub(r"<[^>]+>", " ", sbt.group(1))).split()
    lifted["sb_title_plain"] = " ".join(lifted["sb_title_plain"]).replace(" — ", ", ")
    lifted["sb_prompt"] = sbp.group(1).strip()
    lifted["sb_dune"] = sbd.group(1)
    lifted["sb_prompt_plain"] = html.unescape(re.sub(r"<[^>]+>", "", sbp.group(1))).split("$", 1)[-1].strip()
    castle = re.sub(r"<title\b.*?</title>", "", sbc.group(1), flags=re.S)
    castle = re.sub(r'\s(?:role|aria-labelledby)="[^"]*"', "", castle)
    castle = castle.replace("<svg ", '<svg aria-hidden="true" ', 1)
    lifted["sb_castle"] = re.sub(r'\sid="sb-[\w-]+"', "", castle)
    # THE MUD ROOM'S CARD CARRIES THE ROOM'S OWN VIEW AND OVER-LINE, cropped by its
    # viewBox to the horizon and the mud, so the card cannot disagree with the room.
    mud_src = (ROOT / "the-mud-room.html").read_text()
    mv = re.search(r'<div class="mud-view" aria-hidden="true">\s*(<svg.*?</svg>)', mud_src, re.S)
    mo = re.search(r'<p class="mud-sign__over">(.*?)</p>', mud_src, re.S)
    if not mv or not mo:
        raise SystemExit("REFUSING: the-mud-room.html has lost its view or its over-line, and its card is built out of both.")
    lifted["mud_view"] = mv.group(1).replace('viewBox="0 0 1200 400"', 'viewBox="0 120 1200 250"', 1).replace(
        'id="mud-sky-g"', 'id="og-mud-sky-g"').replace('url(#mud-sky-g)', 'url(#og-mud-sky-g)').replace(
        'id="mud-lie-g"', 'id="og-mud-lie-g"').replace('url(#mud-lie-g)', 'url(#og-mud-lie-g)')
    lifted["mud_over"] = mo.group(1).strip()
    lifted["mud_over_plain"] = html.unescape(re.sub(r"<[^>]+>", "", mo.group(1))).strip().lower()
    gg = re.search(r'<div class="gg-shop" aria-hidden="true">\s*(<svg.*?</svg>)',
                   (ROOT / "glow-go-gee-gaws.html").read_text(), re.S)
    if not gg:
        raise SystemExit("REFUSING: glow-go-gee-gaws.html has lost its shelves, and its card is built out of them.")
    lifted["gg_scene"] = gg.group(1)

    # THE LAGOON'S CARD CARRIES THE ROOM'S OWN BILL LINE. Typed here it would be
    # one more place the room's tagline lives, in the file whose entire argument
    # is that a card must not be able to disagree with its page.
    bill = re.search(r'<p class="bill__sub">(.*?)</p>',
                     (ROOT / "black-leather-lagoon.html").read_text(), re.S)
    if not bill:
        raise SystemExit(
            "REFUSING: black-leather-lagoon.html has no bill line on it, and its card\n"
            "is built around one. Redesign the card on purpose rather than letting it\n"
            "render a blank marquee."
        )
    lifted["billsub"] = bill.group(1).strip()
    lifted["billsub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", bill.group(1))).strip()

    # SITHEN'S CARD CARRIES THE ROOM'S OWN SUBTITLE, which is a translation of
    # its own name and therefore the single line on that page most likely to be
    # corrected later. Typed here it would be a second copy of a definition,
    # in the file whose whole argument is that a card cannot disagree with its
    # page.
    mnd = re.search(r'<p class="mound__sub">(.*?)</p>',
                    (ROOT / "sithen.html").read_text(), re.S)
    if not mnd:
        raise SystemExit(
            "REFUSING: sithen.html has no subtitle on it, and its card is built around\n"
            "one. Redesign the card on purpose rather than letting it render a blank line.")
    lifted["moundsub"] = mnd.group(1).strip()
    lifted["moundsub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", mnd.group(1))).strip()

    # COVENSTEAD'S CARD CARRIES THE ROOM'S OWN GREETING, markup and all, because
    # the three clauses are set in the three lamp colours and that division is
    # the room's argument rather than a flourish. Lifted rather than typed, so
    # the card cannot keep a greeting the page has changed.
    gr = re.search(r'<p class="meet__sub">(.*?)</p>',
                   (ROOT / "covenstead.html").read_text(), re.S)
    if not gr:
        raise SystemExit(
            "REFUSING: covenstead.html has no greeting on it, and its card is built\n"
            "around one. Redesign the card on purpose rather than letting it render a\n"
            "blank line where the room's own welcome should be.")
    lifted["greeting"] = gr.group(1).strip()
    lifted["greeting_plain"] = html.unescape(re.sub(r"<[^>]+>", "", gr.group(1))).strip()

    # LOOMING ROCKS' CARD CARRIES THE ROOM'S OWN SUBTITLE, lifted rather than
    # typed, for the reason every other lift in this file exists: a card must
    # not be able to describe a room the room does not describe.
    amp = re.search(r'<p class="amphi__sub">(.*?)</p>',
                    (ROOT / "looming-rocks.html").read_text(), re.S)
    if not amp:
        raise SystemExit(
            "REFUSING: looming-rocks.html has no subtitle on it, and its card is built\n"
            "around one. Redesign the card on purpose rather than letting it render a\n"
            "blank line under the name of the venue.")
    lifted["amphisub"] = amp.group(1).strip()
    lifted["amphisub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", amp.group(1))).strip()

    # DANCE, PUNKS' CARD CARRIES THE ROOM'S OWN SUBTITLE, lifted rather than
    # typed: it says three channels and one crate, and if either ever changes
    # the card must change with the page rather than go on saying the old thing.
    dps = re.search(r'<p class="dp-sub">(.*?)</p>', (ROOT / "dance-punks.html").read_text(), re.S)
    if not dps:
        raise SystemExit(
            "REFUSING: dance-punks.html has no subtitle on it, and its card is built\n"
            "around one. Redesign the card on purpose rather than letting it render a\n"
            "blank line under the name.")
    lifted["dpsub"] = dps.group(1).strip()
    lifted["dpsub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", dps.group(1))).strip()

    # THE SMALL HOURS' CARD CARRIES THE ROOM'S OWN SUBTITLE, for the same reason.
    shs = re.search(r'<p class="sh-sub">(.*?)</p>', (ROOT / "small-hours.html").read_text(), re.S)
    if not shs:
        raise SystemExit(
            "REFUSING: small-hours.html has no subtitle on it, and its card is built\n"
            "around one. Redesign the card on purpose rather than letting it render a\n"
            "blank line under the name.")
    lifted["shsub"] = shs.group(1).strip()
    lifted["shsub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", shs.group(1))).strip()

    # THE REPEATER'S CARD CARRIES THE ROOM'S OWN SUBTITLE, for the same reason.
    rps = re.search(r'<p class="rp-sub">(.*?)</p>', (ROOT / "repeater.html").read_text(), re.S)
    if not rps:
        raise SystemExit(
            "REFUSING: repeater.html has no subtitle on it, and its card is built\n"
            "around one. Redesign the card on purpose rather than letting it render a\n"
            "blank line under the name.")
    lifted["rpsub"] = rps.group(1).strip()
    lifted["rpsub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", rps.group(1))).strip()

    # NOTHING FOR SALE'S CARD CARRIES THE ROOM'S OWN SUBTITLE, for the same reason.
    nfs = re.search(r'<p class="nfs-sub">(.*?)</p>', (ROOT / "nothing-for-sale.html").read_text(), re.S)
    if not nfs:
        raise SystemExit(
            "REFUSING: nothing-for-sale.html has no subtitle on it, and its card is built\n"
            "around one. Redesign the card on purpose rather than letting it render a\n"
            "blank line under the name.")
    lifted["nfssub"] = nfs.group(1).strip()
    lifted["nfssub_plain"] = html.unescape(re.sub(r"<[^>]+>", "", nfs.group(1))).strip()

    # THE GARDEN'S CARD IS A ROW OF ITS OWN LABELS, read off the beds rather
    # than typed here -- the campground's pitches' rule, and it matters more in
    # this room because the roster is not even ours: it comes from the order our
    # sites appear in on stimpunks.org's own feeds page, by way of
    # data/arrivals.json. A card listing sites we no longer publish, or missing
    # one we just added, would be the only surface nobody would think to check.
    names = re.findall(r'<div class="gd-bed__label">\s*<h3><a href="[^"]*">([^<]+)</a>',
                       (ROOT / "the-garden.html").read_text())
    if not names:
        raise SystemExit(
            "REFUSING: the-garden.html has no beds on it, and its card is a row of\n"
            "their labels. Run tools/make-garden.py, or redesign the card on purpose\n"
            "rather than letting it render an empty garden."
        )
    lifted["labels"] = "".join(f"<span>{n}</span>" for n in names)
    # Commas rather than middots, and lowercased, because this is read out loud
    # rather than looked at -- the field's card made the same call.
    lifted["labels_alt"] = ", ".join(html.unescape(n).lower() for n in names)

    # THE DOOMSCROLL'S CARD CARRIES THE TOP OF ITS OWN FEED, which is the only
    # way a card for a reverse-chronological page can stay true: the moment
    # something older than 1609 or newer than the current top item goes on that
    # scroll, this follows it without anybody remembering to. The oldest year is
    # read off the same page for the same reason.
    doom = (ROOT / "the-doomscroll.html").read_text()
    items = re.findall(
        r'<p class="dsc-when">(.*?)</p>\s*<h2 class="dsc-headline">(.*?)</h2>', doom, re.S)
    if len(items) < 2:
        raise SystemExit(
            "REFUSING: the-doomscroll.html has fewer than two items on it, and its\n"
            "card is the top of that feed. Redesign the card on purpose rather than\n"
            "letting it render a newspaper with no stories in it."
        )
    years = [int(y) for y in re.findall(r'<p class="dsc-when">(\d{4})', doom)]
    lifted["doom_oldest"] = str(min(years))
    lifted["stories"] = "".join(
        f'<div class="og-story"><p class="og-when">{when.split("&middot;")[0].strip()}</p>'
        f'<p class="og-hed">{hed}</p></div>'
        for when, hed in items[:2])
    # Commas rather than middots, and the headlines lowercased, because this is
    # read out loud rather than looked at -- the same call the field's card made.
    lifted["stories_alt"] = "; ".join(
        f'{when.split("&middot;")[0].strip()}, '
        f'{html.unescape(re.sub(r"<[^>]+>", "", hed)).lower()}'
        for when, hed in items[:2])

    OUT.mkdir(exist_ok=True)
    built, failed = [], []
    faces = font_files()
    prints = json.loads(PRINTS.read_text()) if PRINTS.exists() else {}
    fresh, kept = {}, []
    # This Mac's record of what each committed card was drawn from (never committed).
    og_base = render_cache.base(__file__, browser, f"{W}x{H}")
    try:
        og_cache = {} if render_cache.FRESH else json.loads(OG_CACHE.read_text())
    except Exception:
        og_cache = {}
    reused = 0

    # SEVERAL CARDS AT A TIME (Ryan's ask, 2026-10-24, when this was the slowest
    # step in check-all.sh at over three minutes). Each card is one Chrome call
    # that knows nothing of the others, so RENDERERS of them run at once; then
    # every card is decided -- whether it fits, what it was made from, keep or
    # redraw -- in page order, exactly as when they ran one after another. Every
    # print came out the same, measured against the one-at-a-time run.
    # NEVER GIVE THESE CHROMES A --user-data-dir. A profile of its own changes the
    # height of the viewport Chrome lays a card out in (one card's min-height came
    # out 487px instead of 543px), which moved thirteen cards' prints and would
    # have redrawn them all with nothing changed. Headless Chrome keeps a
    # throwaway profile per run already, so side by side they never share one.
    # (The checkers in check-all.sh do take a profile each, because it starts
    # Chrome faster and they keep no prints.)
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        tmpdir = Path(tmp)
        (tmpdir / "card.css").write_text(CARD_CSS)
        jobs = []
        for p in pages:
            p.update(lifted)
            ambient, card, alt = CARDS[p["room"]](p)
            doc = (
                '<!DOCTYPE html>\n<html lang="en" data-intensity="regular">\n<head>\n'
                '<meta charset="utf-8">\n'
                '<link rel="stylesheet" href="../love.css">\n'
                '<link rel="stylesheet" href="card.css">\n'
                f"</head>\n<body class=\"{p['body']}\">\n{ambient}\n{card}\n"
                f"<script>{FIT_JS}</script>\n<script>{PRINT_JS}</script>\n</body>\n</html>\n"
            )
            html_path = tmpdir / f"{p['stem']}.html"
            html_path.write_text(doc)
            png = OUT / f"{p['stem']}.png"
            before = png.read_bytes() if png.exists() else None
            # A CARD MADE FROM EXACTLY WHAT MADE IT LAST TIME IS NOT DRAWN AGAIN
            # (Ryan's ask, 2026-11-08: this was a Chrome per card, every run, for
            # cards nothing had touched). What decides a card: its markup and
            # inline scripts (the doc), card.css and this tool's source, love.css
            # and every file it names in url() (render_cache.base), every file
            # the doc names, and this Mac's Chrome. If all of that is what this
            # Mac drew the committed card from, and the committed card is still
            # the picture data/og-prints.json records, the card and its print
            # are carried over without starting Chrome.
            refs = []
            for u in re.findall(r'''(?:src|href)="([^"#?]+)|url\(['"]?([^'")#?]+)''', doc):
                u = u[0] or u[1]
                if not u or u.startswith(("data:", "http:", "https:")) or u == "card.css":
                    continue
                try:
                    refs.append((tmpdir / u).resolve().relative_to(ROOT).as_posix())
                except ValueError:
                    continue
            inputs = render_cache.key(og_base, doc.encode(), refs)
            was_in = og_cache.get(p["stem"], {})
            skip = (before is not None and was_in.get("inputs") == inputs
                    and hashlib.sha256(before).hexdigest() == was_in.get("png")
                    == prints.get(p["stem"], {}).get("png"))
            jobs.append({"p": p, "alt": alt, "html": html_path, "png": png,
                         "before": before, "inputs": inputs, "skip": skip})

        def render(job):
            # A CARD IS TRIED THREE TIMES. Headless Chrome now and then exits
            # with status 2 having drawn nothing, six at a time or not (twice on
            # 2026-10-24, both on gentle-help, in check-all.sh), and the same
            # card draws at once on the next try. A HANG IS TRIED AGAIN TOO
            # (2026-11-08): a card's Chrome sat for the whole timeout twice that
            # day, home.png and otterly-adorbs.png, each of which draws in a few
            # seconds, and each stopped a fourteen-minute run. A card takes a few
            # seconds, so ninety is plenty; three hangs in a row still stop it.
            for attempt in range(3):
                # Out of the way first, so a picture left from an earlier run
                # can never pass for one Chrome has just made.
                job["png"].unlink(missing_ok=True)
                try:
                    proc = subprocess.run(
                        [browser, "--headless=new", "--disable-gpu", "--no-sandbox",
                         "--hide-scrollbars", "--force-device-scale-factor=1",
                         "--force-color-profile=srgb",
                         f"--window-size={W},{H}",
                         "--virtual-time-budget=5000",
                         f"--screenshot={job['png']}", "--dump-dom", job["html"].as_uri()],
                        check=True, capture_output=True, timeout=90,
                    )
                    break
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    if attempt == 2:
                        raise
            job["out"] = proc.stdout.decode("utf-8", "replace")
            job["done"] = True

        pool = ThreadPoolExecutor(max_workers=RENDERERS)
        try:
            for f in [pool.submit(render, j) for j in jobs if not j["skip"]]:
                f.result()
        except BaseException:
            # A Chrome that hangs or crashes, or a run stopped part way, must not
            # cost the cards it was replacing: once the renders still going have
            # finished, every committed picture goes back before stopping, the
            # finished ones too, because nothing has been decided about any of
            # them, and a finished card is drawn a few bytes differently every
            # time (one was left changed in the tree that way on 2026-10-24).
            pool.shutdown(wait=True, cancel_futures=True)
            for j in jobs:
                if j["before"] is not None:
                    j["png"].write_bytes(j["before"])
            raise
        pool.shutdown(wait=True)

        decided = 0
        try:
            for j in jobs:
                p, alt, png, before = j["p"], j["alt"], j["png"], j["before"]
                if j["skip"]:
                    fresh[p["stem"]] = prints[p["stem"]]
                    built.append((p, alt, "ok"))
                    reused += 1
                    decided += 1
                    continue
                fit = field(j["out"], r'<meta id="og-fit" content="([^"]*)"')
                if not png.exists():
                    raise SystemExit(f"REFUSING: Chrome produced no image for {p['file']}.")
                raw = png.read_bytes()
                w, h = struct.unpack(">II", raw[16:24])
                if (w, h) != (W, H):
                    raise SystemExit(
                        f"REFUSING: {png.name} came out {w}x{h}, not {W}x{H}. Every "
                        "unfurler\ncrops to its own aspect ratio from the size it is given."
                    )
                if not fit:
                    raise SystemExit(
                        f"REFUSING: {p['file']}'s card did not report whether it fits.\n"
                        "The measurement is the only reason to trust the picture; a card\n"
                        "that skipped it is a card nobody checked."
                    )
                got = field(j["out"], r'<meta id="og-print" content="([^"]*)"')
                if not got:
                    raise SystemExit(
                        f"REFUSING: {p['file']}'s card did not report what it was made from,\n"
                        "so there is no telling a new card from the old one drawn by another Mac."
                    )
                made = made_from(got, faces)
                note = ""
                was = prints.get(p["stem"], {})
                if (before is not None and before != raw and was.get("made_from") == made
                        and was.get("png") == hashlib.sha256(before).hexdigest()):
                    png.write_bytes(before)
                    raw = before
                    kept.append(p["stem"])
                    note = "kept: same card, this Mac draws its edges differently"
                fresh[p["stem"]] = {"made_from": made, "png": hashlib.sha256(raw).hexdigest()}
                ok = fit == "ok"
                (failed if not ok else built).append((p, alt, fit))
                print(f"{'ok  ' if ok else 'FAIL'} {p['room']:<13} {png.name:<22} "
                      f"{len(raw)//1024:>4} KB  {note if ok else fit}")
                decided += 1
        except BaseException:
            # Stopping part way through deciding puts back the committed picture
            # of the card that refused and of every card not yet decided.
            for j in jobs[decided:]:
                if j["before"] is not None:
                    j["png"].write_bytes(j["before"])
            raise

    if failed:
        print(
            f"\n{len(failed)} card(s) do not fit {W}x{H}. Shorten the page's "
            "og:description or\nits h1 — or give that room's card more room in "
            "CARD_CSS. Do not ship a clipped\ncard: the crop lands in somebody "
            "else's timeline, where it reads as our bug."
        )
        sys.exit(1)

    PRINTS.write_text(json.dumps(dict(sorted(fresh.items())), indent=1) + "\n")
    og_cache.clear()
    for j in jobs:
        og_cache[j["p"]["stem"]] = {"inputs": j["inputs"], "png": fresh[j["p"]["stem"]]["png"]}
    render_cache.CACHE.mkdir(parents=True, exist_ok=True)
    OG_CACHE.write_text(json.dumps(og_cache, sort_keys=True))

    # ── Write the tags back into the pages ───────────────────────────────────
    # Alt first, then the image: the tool has no way to emit one without the
    # other, which is the point. Existing tags are removed rather than edited so
    # a card that changed shape cannot leave a stale width behind.
    for p, alt, _ in built:
        src = p["src"]
        src = re.sub(r'^[ \t]*<meta (?:property="og:image[^"]*"|name="twitter:card")'
                     r'[^>]*>\n', "", src, flags=re.M)
        url = f"{base}/og/{p['stem']}.png"
        tags = (
            f'<meta property="og:image" content="{url}">\n'
            f'<meta property="og:image:type" content="image/png">\n'
            f'<meta property="og:image:width" content="{W}">\n'
            f'<meta property="og:image:height" content="{H}">\n'
            f'<meta property="og:image:alt" content="{html.escape(alt, quote=True)}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n'
        )
        anchor = re.search(r'<meta property="og:url" content="[^"]*">\n', src)
        if not anchor:
            raise SystemExit(f"REFUSING: {p['file']} has no og:url to hang the card on.")
        src = src[:anchor.end()] + tags + src[anchor.end():]
        p["path"].write_text(src)

    rooms = len({p["room"] for p, _, _ in built})
    print(f"\n{len(built)} cards at {W}x{H}, {rooms} rooms, "
          f"{len(built)} pages tagged with an image and its alt text.")
    print(f"{len(jobs) - reused} drawn in Chrome, {reused} unchanged since this Mac last drew them "
          "and carried over (tools/render_cache.py).")
    if kept:
        print(f"{len(kept)} kept as committed: made from exactly what made them, and only\n"
              "drawn differently by this Mac. Anything that changes a card is a new card.")


if __name__ == "__main__":
    main()
