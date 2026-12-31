"""The pages that are windows, not rooms.

A WINDOW IS A PAGE OF OURS THAT OPENS IN A BROWSER WINDOW OF ITS OWN TO HOLD ONE
THING. The first is call-window.html (Ryan, 2026-10-13): Pop out on a call moves
the call into it, and it stays open while somebody goes from room to room in the
window they came from, which is the only way a call can follow anybody here,
because every room is a page and a page that goes takes its call with it. The
second is cb-window.html (Ryan, 2026-10-19), which Pop out on the radio moves the
radio into, for the same reason.

It is the radio's furniture in a window, not a place on the street, so the tools
that hold every page to the street's rules for a PLACE name it here and leave it
out, each saying why where it does, the way 404.html is named and never skipped
by pattern:

  · make-sitemap.py  no sitemap entry, no line in llms.txt, no room in
                     cb-rooms.json, so the teleporter, #tags and the search never
                     offer it: there is nothing in it until a call is popped out.
  · make-og.py       no share card: nobody shares a call window, and a card for
                     an empty one would unfurl a page that shows nothing.
  · make-guild.py    no job marker, because nothing is ever found in it.
  · make-signoff.py  no sign-off: every link in one would take the window, and
                     the call in it, somewhere else.
  · fractals.py      no fractal recipe, because the fractal window's switch is
                     in the sign-off it does not have.

Everything else holds it as it holds any page: one h1, no stray inline script,
ids, classes, contrast as it renders, focus rings, Gentle. It has no canonical,
so make-structured.py writes it no structured data, as with the 404.

Adding a window is a line here and a reason in each of those tools. A room is
never a window: a place goes in make-sitemap.py's ORDER.
"""

WINDOWS = {"call-window.html", "cb-window.html"}


def is_window(name):
    return name in WINDOWS


"""AND A PAGE THAT IS AN APP. chat.html (Ryan, 2026-10-30, after Discord's mobile
app) is a page on the street, with its sitemap entry, share card and place on
the Map, whose radio fills the whole screen, so that a phone scrolls only the
part of the chat it is in and never a page round it. Like a window it has no
sign-off (make-signoff.py) and so no fractal switch (fractals.py): every link in
one would leave the chat, and a footer under the screen is the page's scroll
back again. Its job marker was never there (make-guild.py names it).

SINCE 2026-12-31 THE FORUMS, TASKS, THE OFFICE AND THE DESK ARE APPS TOO (Ryan's
ask), with one switcher between all five, apps.js, which tools/check-apps.py
holds to this list. Those four still scroll as pages do, and they keep the
Glitter dial and the bodymind break in their bar: make-dials.py leaves the
dial's box on each. The chat has both on the radio."""

APPS = {"chat.html", "forum.html", "tasks.html", "office.html", "desk.html"}


# The one app whose dial is the radio's, because the radio is all of it.
RADIO_APP = "chat.html"


def no_signoff(name):
    return name in WINDOWS or name in APPS
