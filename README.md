# Stimpunks.World

**One street, no two rooms alike, rooms behind rooms, and an edge at each end &mdash; a campground
past the treeline, a road out of town past the last streetlight.** A Stimpunks
Foundation site, and the loud one.

Live at **[stimpunks.world](https://stimpunks.world/)** since 2026-09-23, and at stimpunks.love from
2026-09-19 until then; the old domain stays registered and 301s path-for-path.

> Queer without fear. Interdependent and here. Divergent and proud. Living out loud.
> Plucky pluralism, for human organisms. Becoming and belonging, with ribald songing.

## The one structural idea

**This site has no single design system, on purpose.** Every other site we run applies one
consistent look across many pages. Here the **street** is the system and the **rooms refuse to
share one** — a visual world per room, more of them behind doors at the back of rooms, and more
again off the end of the street, all allowed to contradict each other and joined by a front door. That is not decoration; it is the architecture, and it is stolen wholesale from
[Danny the Street](danny-the-street.html), who turns up wherever somebody needs shelter and
rearranges what is on them to suit whoever has arrived. **Danny is DC Comics' and the credit
is a page of its own now** — it used to live only in a scrolling marquee that is
`aria-hidden`, which meant the one place this site named what it had taken was unreachable
by a screen reader.

Which means: **do not unify the rooms.** A pull request that harmonises the palettes or settles
on one typeface has removed the product. **A subroom is not an exception, and neither is an
area.** The Chappell is reached through Pink Pony Club and shares nothing with it; the Faery
Yurt is the first thing in the campgrounds and shares nothing with the field it stands on. "It
is only a subroom" and "an area should look like an area" are the two most reasonable-sounding
excuses the tidying instinct has ever been handed.

## The dial

Every page carries a three-position intensity control. It reads the visitor's
`prefers-reduced-motion` for its default and then lets them **turn it up past that**, because
the visitor is the authority on their own tolerance and a media query is not.

- `gentle` — no rotation, no ambient motion, no sparkle. **Nothing is hidden at this setting.**
  A "lite" version that drops content would be a worse site wearing a politer name.
- `regular` — full colour and full type play; motion on hover and focus only.
- `max` — ambient motion as well. Nobody arrives here by default.

The default is applied by a small inline snippet in each `<head>`, **before first paint**.
Deferring it to `love.js` would flash the loud version at somebody whose device asked for the
quiet one. That snippet is byte-identical on every page and its hash is in the CSP — see
`tools/make-csp.py`.

## What stays careful here

Two things, and only two. The rest of our house discipline — careful palettes, careful hedging,
the balanced tone — was dropped deliberately.

- **Attribution.** A licence, not a house style. Every song, typeface, quotation and borrowed
  name is credited in `liner-notes.html`, and the credits are loud rather than hidden.
- **The dial.** Loudness is a thing the visitor holds, not a property of the page — so
  `tools/check-gentle.py` loads every page at all three settings and measures what
  actually moves. The global reset is safe (`!important`); the tilts are not, because each room
  resets its own and a reset is one selector away from being outranked, silently. **It found the
  Faery Yurt's windowsill on its first run** — a book and a pen still rotating at Gentle, in a
  room a day old that two people had read.
- **Contrast.** Clashing is not the same as illegible. `tools/check-contrast.py` holds a pair for
  every text-and-ground combination on the street, each against WCAG 1.4.3, and **found two real
  failures on the first run**, which is the argument for
  having it. It is still finding them: writing the share cards meant naming the grounds the
  ambient glows actually make, and two rooms turned out to be putting text on a background
  nobody had measured. It caught two more in the Faery Yurt before that room shipped — the grey
  under five different labels, and one book spine — which is the whole reason a room designed
  by somebody outside this repo can be taken almost exactly as sent.

## Layout

```
index.html            The Stoop — the front door and the shopfronts
map.html              The whole street as a white card model on a cutting mat. Built from the street
danny-the-street.html The road from above, under one sodium lamp. Where the name came from
pink-pony-club.html   The dancefloor. Ten press-to-play facades
club-chronic.html     Club Chronic. Punk community, a wall of playlists, a rack of records
the-chappell.html     Rhinestone Vatican. A subroom off the dancefloor; thirteen more
zine-table.html       Riot grrrl xerox. The table itself, and issue #1
zine-issue-2.html     Issue #2, distilled from our Neurodiversity and Gender course
hear-queer-here.html  Quantum queering — Barad, Helen Edgar, a superposition panel
enids-room.html       Colorful goth. Sticker wall wired to seven glossary entries
playhouse.html        Four toys, all real buttons, all synthesised
arcade.html           The Arcade's floor: cabinets standing there, walk up to one
quill-drift.html      Esmx gathers drifting quills. Contact is the only verb it has
otterly-adorbs.html   An otter, a kelp bay, and floating that fills nothing up
penguin-pebbling.html A shore, some pebbles, and neighbours with nests. Nothing counted
latibulum.html        A burrow under the hill. A wireless, a tube television, a lamp
jungle-room.html      A viewing room under a canopy. Nature live cams, none with a runtime
the-den.html          Behind it: Graceland's Jungle Room, and the records cut in it
the-mopery.html       A cold library. Books to borrow, one song many ways, Poe with Doré
oracle-deck.html      Behind it: thirteen engravings, and a question on the back of each
the-doomscroll.html   And behind it: public domain doom as a feed, on an actual scroll
adventurers-guild.html  A job board in a manila room. The one tidy room on this street
the-feed.html         A dark concourse of arrival boards, one wire per site, off their feeds
zibaldone.html        A commonplace book open on a desk. Short quotations, each naming its printing
rabbit-hole.html      Not a room: a shaft. Rabbit holing, seven presses, six 1865 engravings
healing-checkpoint.html  Room 429. A save room lit from the floor. Rest, and a bed with no terms on it
dead-tired-society.html  Peer support for the burnt out. Big lights off, door ajar, nobody sitting in the light
community-care.html   The room for asking: mutual aid and peer support under everybody's umbrellas, tied together
coping.html           The eye of the storm: seeds of cope, the science of cope, and cope is not an insult, with doors to the rooms that help
pets.html             Down on the floor at dusk with the animals asleep: why co-regulating with a pet matters, and a pet flap to every pets room
show-your-work.html   A garage with the door rolled up: our community's work, in progress, on a bench lit by the day
volunteers.html       A cloth on the loom, half woven: volunteering with Stimpunks, the values that have to fit, what we need help with, and the way in
laughingstock.html    A comedy club down a ramp. Disabled comics on their own terms; only their lines stand in the light
lightbulb-picture-house.html  Neurodiversity films and every Campfire Learn Together film, racks of cards. House lights up; nothing is blue
samefood-cafe.html    A café for samefoods and safe foods, seen from above the table. Nothing on a plate touches anything
collection-collection.html  A dark gallery of our people's collections, a lamp per cabinet and no two alike. The house describes the photos
vital-plant-living.html  A plant-based kitchen drawn cut through the middle. Build a bowl or wrap from a real pantry and copy it
champuru.html         Ryan's restaurant, a table in the shade of a lane: Mediterranean and Okinawan dishes, and the two mixed
town-hall.html        A round hall under an open dome, one disc of sun on the floor. Doors to the Fishbowl and to rooms for directors, board and moderators
town-hall-executive-session.html Off the Town Hall: the board without staff, lit only by the EXIT sign. Board role only, no administrator key
town-hall-moderators.html Off the Town Hall: above the street at night, lit by the shopfronts' colours on its ceiling. The base's radio
town-hall-board.html  Off the Town Hall: one long table with the same lamp at every seat. The board, and our Governance & Ethics section. The base's radio
town-hall-directors.html Off the Town Hall: lit only through the frosted pane in its door. The directors, linked to our About page. The base's radio
town-hall-fishbowl.html Off the Town Hall: a glass fishbowl on a sunny sill, lit by the sun bent through the water. Community fishbowl meetings on the CB
community-center.html A quiet room in sage lime plaster with a window seat looking north onto a hill. Getting started in our community (joining with an invite, signing on, your username), house norms and the front desk for the CB
dopamine-dress-up-den.html  Helen's idea: a boutique for dopamine dressing. Mix an outfit on a valet stand; nobody's body is drawn
the-open-notebook.html  A notebook open under a window since first light, every hour's sun on the page. Ryan's piece on bullet, junk and interstitial journaling in full, the Infodumplings questions, its videos and a month of journaling channels on the laptop, and a sticker drawer of day and month sheets for a PixCut S1; nowhere to write, on purpose
learning-large.html     A glasshouse at night under red and blue grow lamps, where nothing is green. Learning, making and knowledge gardening with AI, from our own AI pages: spiky profiles complementing each other, this street's own sowing log, and a month of AI channels on the bench screen; no chat box, on purpose
hey-good-cookin.html    A community kitchen with its windows steamed up: nobody turned away, nothing owed, a communication badge placard on every table, an omnivorous menu where every dish card says what is in it, a line and tables built to work from a wheelchair, cooking classes, and a month of cooking channels on the teaching screen
pekoe-and-purrs.html    A cat café with a window at every height, cut to the size of a cat. Coffee, tea and tea sandwiches, every item saying what is in it and how much caffeine; every cat from Rescue A Cat's shelter, read when the room opens, to meet, adopt at the shelter, or put on your lap; look down at your lap and your table; films from other cat cafés on the telly (purrs.js, animals.js)
a-quiet-pint.html       A pub a few steps down, made like McAnally's in Jim Butcher's Dresden Files: thirteen of everything and no two alike, lit by the street through windows at the pavement and passed round by mirrors; a plan and a finder for the table that fits you, every way to it 36 inches wide; every pint alcohol-free first in the same glass; a player piano playing old rolls from Wikimedia Commons; no screens (pint.js, table.js, love-embed.js)
the-run.html            The first lot where the buildings stop: a dog park in a dog's colours, a porch of swings, rocking chairs and plush beds, and every dog from Rescue A Dog out for a run (roam.js); throw the blue ball, shake the treat tin, ask a dog to sit with you; television made for dogs on the dog telly
truckin-food-court.html The Truck Stop: five food trucks round a covered porch, tacos, bánh mì, ramen, dog treats and cold drinks, each item saying what is in it, its allergens and its caffeine, and nothing with a price on it; look down at your table (table.js); films about tacos, bánh mì and ramen
the-green.html          A wooded green with a pond, just after the rain: an accessible boardwalk round it built to the Access Board's trail standard, walked stop by stop (green.js), beds anybody may pick from; films about green cities
the-pile.html           A junk playground: Ryan's list of junk, a den roofed in bubble wrap, make something out of it and knock it down (pile.js); where junk playgrounds come from; adventure playgrounds on the old telly
natures-contribution.html The land past the campgrounds' wood, after the Nature Communications paper on balancing land for conservation, agriculture and renewable energy: the view from the stile, a fingerpost with an arm for every place, what each place gives and where it goes, and the paper quoted under CC BY
all-needs-met.html      West of the stile in Nature's Contribution: a wildlife sanctuary seen on the night round by warmth, with no hue anywhere; its residents, its preserve, what it gives, and a month of fourteen channels on the screen in the keepers' hut (rack.js)
brighter-days.html      North of the stile in Nature's Contribution: an agrivoltaic solar farm at noon, peppers in the panels' shade, after Star Stuff's Two Peppers, and a rack of films in the battery shed (rack.js)
gentle-help.html        North-west of the stile: a cannabis farm in glowing hoop houses, companion plants, strains with their lab figures, harm reduction from our pages and public health's, and a rack in the potting shed (rack.js)
brew-and-stew.html      Pitch 04 on the Campgrounds: a woodland tea room in a cabin, lit by its own wood and no flame. Herbal teas, soups and stews, and breads, all vegan; flowers, grasses and twigs to take to your table; look down at your table (table.js); other people's woodland tea rooms in the looking-glass
your-room.html        The storefront with nothing in it: empty on purpose, terms written down
now-playing.html      A poster column beside the Pebble Board. What every room puts on first, read off the rooms
brass-tacks-board.html The Brass Tacks Board, beside the Pebble Board: posts meant to persist, by our moderators, with their usernames on them. Markdown read on the server into nodes; a feed at /brass-tacks.xml (brass.js)
sandbox.html          The Sandbox, a room built with Claude by somebody in our community: a laptop left open in the sand at dusk. Its suggestion box is the CB's (suggest.js, markdown.js), and its steps for building the street are CONTRIBUTING.md's, both filled in by tools/make-sandbox.py
plural-mural.html     An end wall that repaints itself, because the street is Danny's. By itself at MAX only; propose one in words
cavendish-coworking.html Henry Cavendish's house: a shut, unlocked door onto each of our calls, each opening a room of its own
cavendish-events.html Behind the Events door: a lighthouse's watch room, our events as its light list, and a call anybody can knock on
cavendish-operations.html Behind the Operations door: a plant room, every pipe the colour of what it carries, one caged lamp
cavendish-editorial.html Behind the Editorial door: a light table in a dark studio, the only light the proofs themselves
cavendish-watering-hole.html Behind the Watering Hole door: a pan in the desert at noon, the Jungle Room's desert, otter and jelly cams on a rack
cavendish-campfire.html Behind the Campfire door: a fire in a clearing at night, lit from its centre, Swaying Sweetgrass's fires on a rack
cavendish-cave.html   Behind the Cave door: a tunnel in glacier ice, lit through its walls, caves to leave on
rack.js               A rack's screen and its cards' second press, shared by every room with a rack. Found by data-rack-*, never by class
community-library.html  A public reading room with the sky in its windows. Free to all; our collections on the front desk
l-space.html          Behind it: every library at once, bent by the weight of books. Nothing straight; a ball of string
oook.html             And behind that: a Discworld homage in the Librarian's colours. He is not drawn
widdershins.html      A crooked city with the morning halfway across it: a Discworld appreciation against the way of normativity
broadsheet-broadside.html  A press in the side of a ship. Broadsides printed both sides, ink on white, one to pin up and one to hand over
the-garden.html       The knowledge garden. One bed per site we publish, each linking out
campgrounds.html      The field past the treeline. Marker posts, no ambient layer, ever
faery-yurt.html       Pitch 01. Helen Edgar's candlelit yurt; her design, not ours
solarpunk-hermitage.html  Pitch 03. A cabin on wheels, and the one room the sun is up in
the-outskirts.html    The road past the last streetlight. Hand-painted signs, lit by headlights
black-leather-lagoon.html  Turning 01. A drive-in screen in black water; an appreciation of The Cramps
dance-punks.html      Turning 04. A silent disco on an old airstrip, lit only by the headsets
small-hours.html      Turning 05. An all-night diner seen from the car park; Josephmooon on the jukebox, crayons and a placemat
repeater.html         Turning 06. A radio mast on the ridge; shared-signal space and a line left open
nothing-for-sale.html Turning 07. A free market in a ring of headlights. Solidarity, not charity
rebellion-rave-room.html  Turning 08. An old hangar; the one strobe on the street, opt-in, and festival films
rave.js               The hangar's rig and big screen; nothing runs until pressed, Escape stops all
cooldown-room.html    Behind the rave's ante-chamber. Couches, water, a free vending machine
cooldown.js           The vending machine; drops a snack, keeps nothing
haunted-house.html    Turning 09. A haunted house built of plywood in an empty warehouse; hunt for its things or scroll them, and Halloween's lore
haunted-house.js      The lights and the hunt; clones each thing from the list, keeps nothing, counts nothing
the-mud-room.html     A boot room on the street, and the Slake out its back door: a MUD with nobody to fight
mud.js                Plays the Slake out of its own guidebook; keeps, sends and sounds nothing
arlesglad-caverns.html  Under the street, by lift or stair. A cavern lit only by its handrail
glow-go-gee-gaws.html  Level B3. Glow toys in every colour; charged at the rail, they fade
glow.js               The glow toys' charge and fade; silent, keeps nothing
big-steep-fermentables.html  Level B1. A brewery and cellar; alcohol-free first, every strength before the pour
mycelium-munchies.html  Level B2. A mushroom farm and restaurant; everything grown here
stay-frosty.html      Level B5, the bottom. 68F all year; nothing moves, nothing to press but the dial
stay-breezy.html      Behind Stay Frosty. A hall full of fans, synthesised; nothing plays until switched on
stay-breezy.js        The fans' sound, made in the browser; nothing fetched, sent or kept
liner-notes.html      Who made this noise
changelog.html        What changed, and when. Every Stimpunks site publishes one
love.css              Shared base (§1–§4) then one self-contained world per room (§5 on)
love.js               The dial, the toys, the superposition panel
love-embed.js         The press-to-play facade
cb.js                 The CB's radio and the front desk. Loaded only once signed on
call.js               A room's call window, and the Mover the radio shares. A public room loads it for a guest
callroom.js           Joining a call from inside a room behind a Cavendish door. Nothing is fetched until the press
chalk.js              Plural Mural's chalkboard, which is the CB's too: anybody reads it, a CB pass writes on it
cb.css                The radio's own sheet, inside its shadow root. No room can reach it
cb-rooms.json         The rooms the CB knows by #tag, in walking order. Written by make-sitemap.py
pebbles.js            The pebble bowl by a hosted room's door: reads what was left, leaves one with a CB pass
data/pebbles.json     Each hosted room's basket of things to take, filled by its host and nobody else
pando.js              Pando Calrissian's tree and its fence: draws the grove from the count, waters with a CB pass
fridge.js             The Fridge of Sighs: reads the door and the drawer, puts up one word with a CB pass
stair.js              Count Me In: reads the stair, takes a step by number or by the lift with a CB pass
shelter.js            Rescue A Cat and Rescue A Dog: looks, rescues and adopts with a CB pass; keeps the ones you rescued in love-rescues
animals.js            Every cat and dog, drawn: the shelters and the CB's Profile both draw from here
desk.html, .js, .css  The moderators' desk (/desk): a dashboard, calls and reports, people, invites, the notice, roles and how long things keep
netlify/functions/    The CB's functions: sign on, listen, transmit, moderate, the hourly sweep, and the
                      chalkboard's read, write and rub-out, Pando Calrissian's tree and its fence, the Fridge of Sighs' door, Count Me In's stair, Rescue A Cat's shelter,
                      and the Slake's: be seen at a place, say something there, leave, and the base station's
netlify/cb/lib.mjs    What they share, and every promise the privacy page makes about the channel and the board
package.json          Only there for the CB: the one library its functions need. Not a build step
arcade.js             Quill Drift. Loaded by its own page only; nothing before the coin
otterly.js            Otterly Adorbs. The same, for the cabinet next to it
pebbling.js           Penguin Pebbling. Built on the locution, not on the card game
mopery.js             The shelves' popups, the Raven's font picker, the parlour screen
oracle.js             The draw. Moves a copy of a card that is already on the page
doomscroll.js         Opens a poem that is already on the page. Nothing is fetched
fonts/                Self-hosted families, one per voice a room insisted on + _sources.json
data/jukebox.json     The ten tracks, one source of truth for two pages
data/chappell.json    The thirteen in The Chappell. A separate file for separate provenance
feed.xml              Generated from changelog.html; the only subscribable thing here
data/readings.json    The five spoken passages; a player appears when its audio does
audio/                Recorded passages. Empty until somebody reads one
data/polaroids.json   The consent record for every photograph on the site, wall or not
photos/               Community photographs. Does not exist until somebody sends one
data/chairy.json      Chairy's 28 sayings, each with the page it came from
data/yells.json       Recorded yells, and who agreed to lend their voice
data/yurt-sound.json  The six sounds in the Faery Yurt, and whose voice they are
data/latibulum.json   The burrow's wireless and its television. A third provenance
data/jungle.json      The nature cams, in our own events page's groups and order
data/den.json         The Jungle Room sessions, 1976. A discography, not a list of ours
data/hermitage.json   The cave's books and the campfire's documentaries. Two provenances
data/club.json        Club Chronic's rack, stage and paste-up. The selection is Star Stuff's
data/mopery.json      The Mopery's shelves, its screen, and The Raven with Doré's plates
data/oracle.json      The deck. Thirteen Met open-access engravings, and our questions
data/doomscroll.json  Thirteen poems, newest first, each naming the printing it came from
data/quests.json      Every job on the board, and the marker it sends you to
data/map.json         The rooms behind rooms, and nothing else the map cannot read off the street
data/garden.json      What grows on each site. The roster is read out of arrivals.json
data/the-source.json  The Source's springs, one per repository, and their latest commits
data/zibaldone.json   The quote bank. Every line names its printing and how it was checked
data/rabbit-hole.json The shaft's presses, its engravings and its trail. No lyrics, refused
data/checkpoint.json  Room 429's quotations, its Retry-After slips and its way out
data/dead-tired.json  The pegs by the door: what wore us out, one line from somebody who wrote about it, one of ours
data/community-care.json  The roof's umbrellas, the four things the channel is for, and every quotation, each read on a page of ours
data/coping.json      The eye, the seeds, the words to borrow, the science, the doors, and every quotation, each read on a page of ours
data/pets.json        The floor, the sections, the pet flaps, your own animals, and every quotation, each read on a page of ours
data/show-your-work.json  The bench, the three places to show work, and every quotation, each read on a page of ours
data/volunteers.json  The loom's bands, the help list, the playbooks, the rules, and every quotation, each read on a page of ours
data/haunted-house.json  The house's rooms, every thing hidden in them and where, the lore, and every quotation with where it was read
data/laughingstock.json  The stage, the bill and the lines in the light. Every set names its comics and its runtime
data/picture-house.json  The screens, the rack and the campfire rack. Every card says who made it, how long, and what is in it
data/samefood.json    The table in the window, the menu, the book on the counter, and the regulars' trays as they gave them
data/collection.json  The cabinets, their lamps, the photographs in them and who described each one. Nothing counted or priced
data/dance-punks.json The disco's three channels: where each starts in one crate, and in what colour
data/small-hours.json The diner's quotations, its menu, Up All Night with its permission, the jukebox, and the placemat's crayons and part names
data/repeater.json    The Repeater's two lines of ours and the log's cards, none of which counts anything
data/nothing-for-sale.json  The lay-by's tables, each a free thing of ours, and the headlights, none alike
data/library.json     Every quotation in the library, L-space and Oook, with how it was checked; the desk and the threads
data/widdershins.json The city, the Watch, the people we recognise, Star Stuff's six drawings and The Turtle Moves, and every quotation, each read on a page of ours, on Star Stuff or in one paper
data/champuru.json    Champuru's menu, Ryan's words, the name and where its meaning was read, the kitchen's note and the house rules
data/champuru-month.json  The screen in the doorway's channels and their latest month, refilled every morning
data/community.json   The community service board: a slot for every room that takes something in, and the words each one holds its room to
data/broadside.json   The press's sheets, both sides of each, with their two spot inks. No two sheets share a pair
dance-punks.js        The headset. Tuning is silent while it is off; it asks love-embed.js for the frame
small-hours.js        The whole-album buttons, and the placemat: colour in, scribble, take it home. Stores and sends nothing
notebook-stickers.js  The Open Notebook's sticker drawer: packs and draws sheets of days, months, numbers, words, the weather and the moon, saves or shares them as PNGs. Stores nothing and sends nothing to us; the only script allowed the share sheet
repeater.js           The open line: quiet noise made in the browser. Nothing sent, nothing listened to
quest.js              The job markers, and the guild's board. Works with scripts off
zibaldone.js          The attribution slip. Composes a block of text; sends nothing anywhere
checkpoint.js         Room 429's copy buttons, which ship hidden. The slips work without it
dead-tired.js         The talking piece. Pass is a whole turn; what you type goes nowhere and is not kept
broadside.js          The press's print buttons, which ship hidden. Printing the page prints every sheet without it
raven/                Doré's 1884 engravings and three leaves of an 1865 printing
alice/                Six of Tenniel's 1865 wood engravings. Public domain, scans credited
oracle/               The deck's plates. Public domain, CC0, from one collection
og/                   One share card per page, and one card design per room
tools/                The generators and the checkers, below
```

**The HTML is hand-authored and committed** — it is the artifact, not a build output. A short
list of things is generated, and each of them has a tool:

```bash
python3 tools/make-jukebox.py      # the track list in pink-pony-club.html
python3 tools/make-liner-notes.py  # the same tracks as credits in liner-notes.html
python3 tools/make-chappell.py     # The Chappell's arcade, and its credits with it
python3 tools/make-sitemap.py      # sitemap.xml, llms.txt and the CB's cb-rooms.json, from the pages' own heads
python3 tools/make-csp.py          # the script hash in _headers
python3 tools/make-feed.py         # feed.xml, from changelog.html's own entries
python3 tools/make-readings.py     # the audio room, from data/readings.json
python3 tools/make-polaroids.py    # Enid's wall, from data/polaroids.json
python3 tools/make-toys.py         # the Playhouse's toys, from data/toys.json
python3 tools/make-chairy.py       # what Chairy says, from data/chairy.json
python3 tools/make-yells.py        # the yell button's recordings, from data/yells.json
python3 tools/make-soundboard.py   # the Playhouse's sound board, from data/soundboard.json
python3 tools/make-yurt-sound.py   # the yurt's sounds: their tiles, and their credits
python3 tools/make-yurt-yarn.py    # the yurt's phonograph, its yarn, the rack of songs, and their credits
python3 tools/make-latibulum.py    # the burrow's wireless and television, and their credits
python3 tools/make-jungle.py       # the Jungle Room's viewing galleries, and their credits
python3 tools/make-den.py          # The Den's listening bench, and its credits
python3 tools/make-hermitage.py    # the Hermitage's shelves and campfire, and their credits
python3 tools/make-club.py         # Club Chronic's stage, paste-up and rack, and their credits
python3 tools/make-mopery.py       # the Mopery's shelves, its screen and its Raven nook
python3 tools/make-sweetgrass.py   # the meadow's fire, its readings and its braid
python3 tools/make-oracle.py       # the oracle deck, and its credits
python3 tools/make-doomscroll.py   # the doomscroll's feed, sorted by first publication
python3 tools/make-pebble-board.py # the Pebble Board's current edition, and its back-issue rack
python3 tools/make-map.py          # the model on map.html, from the doors, the board and the signs; refuses an unmapped page
python3 tools/make-guild.py        # the job board, a marker in every room, and the credits
python3 tools/make-arrivals.py     # The Feed's arrival boards; draws what pull-arrivals.py read
python3 tools/make-the-source.py   # The Source's terraces, and the springs the CB's feed bot reads
python3 tools/make-garden.py       # The Garden's beds and credits; roster and order from arrivals.json
python3 tools/make-zibaldone.py    # The Zibaldone's leaves and its attribution slip, and the credits
python3 tools/make-rabbit-hole.py  # The Rabbit Hole's presses, engravings and trail, and the credits
python3 tools/make-checkpoint.py   # Room 429's quotations, slips and way out, and the credits
python3 tools/make-dead-tired.py   # Dead Tired Society's pegs by the door, and the credits
python3 tools/make-community-care.py # Community Care's roof, its quotations and its credits; refuses sorting, debt, a means test, a tally, a form, and a quotation not on our page word for word
python3 tools/make-coping.py # Coping's eye, its sections, its doors and its credits; refuses grit, a sneer, anything clinical, a tally, toxic positivity, a door to a room that no longer says what the door says, and a quotation not on our page word for word
python3 tools/make-pets.py   # Pets' floor, its sections, its pet flaps and its credits; refuses anything clinical, a best pet, a tally, a price, a pets room with no flap, a lit lamp, and a quotation not on our page word for word
python3 tools/make-show-your-work.py # Show Your Work's garage, its quotations, its bench and its credits; refuses a piece nobody turned over, a ranking, a count, a pitch, a genius, and a quotation not on our page word for word
python3 tools/make-volunteers.py # Volunteers' loom, its sections, its help list, its playbooks and its credits; refuses a tally of hours, the martyr, obligation, charity, a lyric, a form, a help line our Volunteer page no longer asks for, and a quotation not on our page word for word
python3 tools/make-haunted-house.py # The Haunted House's set, its hunt, its list, its lore and its credits; refuses the asylum, the freak show's words for a person, a jump scare, a scare you cannot leave, a count, an empty place, a picture that is not public domain, and a script that keeps, sends, sounds or counts
python3 tools/make-breaker-breaker.py # Breaker Breaker's convoy, what our CB took from the citizens band, its quotations, slang, rack and credits; refuses a lamp in any colour but the law's, a blinking lamp, slang that names people unkindly, a song's words, a ranking, and a sentence about our CB its guide no longer says
python3 tools/make-laughingstock.py # Laughingstock's stage, its bill and the lines in the light, and the credits
python3 tools/make-picture-house.py # The Lightbulb Picture House's screens and rack, and the credits; refuses a blue
python3 tools/make-samefood.py     # Samefood Cafe's table, menu, counter and trays, and the credits; refuses anything that touches
python3 tools/make-collection.py   # The Collection Collection's gallery, cabinets and credits; refuses metadata, a filter, or two lamps alike
python3 tools/make-vital.py        # Vital Plant Living's shelf, builder, board, counter and stereo; refuses a combo off the pantry, or Ital on the menu
python3 tools/make-champuru.py     # Champuru's lane, menu, screen and credits; refuses a dish against its diet, a drink whose caffeine is unsettled, or anything about what food does for a body
python3 tools/make-champuru.py --month  # the screen in the doorway's rack only, after tools/pull-nature-month.py champuru
python3 tools/make-open-notebook.py # The Open Notebook's drawing, questions, laptop, racks and sticker drawer; refuses a YouTube link left in Ryan's piece, a question our write-up no longer has, anywhere to type, a list outside the drawer, a drawer script that keeps or sends anything, and a month older than a month
python3 tools/make-learning-large.py # Learning Large's glasshouse, quotations, bench, sowing log and rack; refuses a quotation our page no longer has, a log entry the changelog does not hold, a model given a mind, a chat box, and any green
python3 tools/make-hey-good-cookin.py # Hey, Good Cookin's hall, placards, line, week, classes and rack; works every dish's allergens out of its ingredients, and refuses a vegan dish with an animal in it, a red placard on a large table, anything owed, a calorie count, and any green, yellow or red but a placard's
python3 tools/make-pekoe.py        # Pekoe and Purrs' room, perches, lap view, toys, menu and telly; refuses fewer perches than the shelter can hold, a cat moved by its markings, a cat who wants to be left alone being picked up, a mug of a different colour, a drink whose caffeine cannot be worked out, a price, and a script that stores or sends anything
python3 tools/make-a-quiet-pint.py # A Quiet Pint's room, plan, tables, columns, board and quotations; refuses two of anything alike or in a row, anything but thirteen of Butcher's thirteens, a table with no way to it 36 inches wide, a ramp narrower than the steps, a pint with its alcohol-free pour second, a screen, a roll from outside AUDIO_ORIGINS or by a composer dead seventy years or less, a lamp, a price, a quotation over the cap, and Butcher's invented world in the house's own voice
python3 tools/make-the-run.py      # The Run's field, places, porch, toys, treat tin and dog telly; refuses a colour a dog cannot see, a blue shadow, fewer places than the shelter can hold, a dog moved by its markings, a command, a claim about what a film does for a dog, and a treat with anything the ASPCA lists
python3 tools/make-truckin-food-court.py # The Truck Stop's court, boards, table and rack; refuses a price, a truck not led by a vegan item, a dog treat the ASPCA would refuse, a drink whose caffeine it cannot work out, an oral rehydration solution off the WHO's figures, a ranking, and the song's lyric
python3 tools/make-the-green.py    # The Green's view, trail, trailhead sign and rack; refuses a shadow, sunshine, a trail figure outside ABA 1017, a count of steps, a Latin name, foraging, and a quotation our Nature page no longer has
python3 tools/make-the-pile.py     # The Pile's drawing, parts, history, quotations and rack; refuses a part with no drawing, play sold by its outcome, a score, an instruction, a verdict on risk, and the dripping face anywhere but the name
python3 tools/make-secret-cabin.py # the cabin behind the door marked E, a room you have to know the address of: draws the door and the lights, writes the rack and the door's word; refuses either page without data-unlisted or noindex, the inside's address anywhere on the door, an album off another channel, a field that is not a track, and a runtime that is not the tracks added up
python3 tools/make-natures-contribution.py # Nature's Contribution's view, fingerpost, table of what goes where and quotations; refuses an arm in the wrong state, an offering that goes nowhere, cannabis at the honesty box, anything but manure out of the sanctuary, a quotation over the cap or without its page, and a tally
python3 tools/make-all-needs-met.py # All Needs Met's night round, residents, preserve, gifts and rack (--month: the rack only, for the timer); refuses a colour with a hue, pity or inspiration, a resident for sale, a Latin name, a field guide, and a tally
python3 tools/make-brighter-days.py # Brighter Days' rows, crops, quotations and rack; refuses a crop with no source, a percentage of shade, jalapeños on less water, a zine quotation not word for word, and free energy
python3 tools/make-gentle-help.py  # Gentle Help's hoop house, strains, companions, how to be careful and rack; refuses a medical claim, a label for people, a CBN figure, a shop, the law left off, and a quotation not word for word
python3 tools/make-all-together-now.py # All Together Now's two lights, practices, animals, crops, milk and both racks (--month: Farming While Beige's month only, for the timer); refuses raw milk, the Three Sisters retold, a USDA practice missing or out of order, and a tally
python3 tools/make-the-dairy.py    # The Dairy's room, menu and pantry; refuses an ingredient the land does not grow, a dish its words break (Hey, Good Cookin's engine), a drink whose caffeine is unsettled (Pekoe and Purrs'), raw milk, a verdict on food, and a script
python3 tools/make-the-honesty-box.py # The Honesty Box's stand and board; refuses an item with no price, an item its place does not send here, cannabis, anything from the sanctuary, raw milk, meat without its animal, a cold thing on a warm shelf, and the door gone from the street
python3 tools/make-wide-spread-chaos.py # Wide-Spread Chaos's garden in the wind, mix, gifts and rack; refuses a noxious weed in the mix, a Latin name, a claim of nativeness, a café food the mix lacks, and a tally
python3 tools/pull-nature-month.py sanctuary|farm # (network) the area's two month racks, off the channels' own feeds; run by the morning timers
python3 tools/make-brew-and-stew.py # Brew and Stew's cabin, table, board, arrangements and looking-glass; refuses anything not vegan, a tea with caffeine, a remedy, anything foraged, a flame, a price, and a held video with no reason
python3 tools/make-your-room.py    # Your Room's questions under Build it with us, read out of its own prompt; refuses a question left in the first person, or no prompt to read
python3 tools/make-community.py    # The Community Center's service board; refuses a slot whose room has stopped saying what it repeats
python3 tools/make-dressup.py      # the Dress-Up Den's stand, rails and looks, and the credits; refuses a size, a gendered rail, or no all-black colourway
python3 tools/make-bodymind.py     # the Bodymind Booth, and the avatar lists in avatar.js and lib.mjs; refuses a starting body, an aid sold as clothing, or a camera
node --test tools/avatar.test.mjs  # every avatar choice and garment drawn in every pose, and the page and the CB agreeing about a look
python3 tools/make-chimera-obscura.py  # Chimera Obscura, and the shelf in chimera.js; refuses a missing part, a name that is Randimals' or a slur, the freak show's words, a quiz, a count, a sound or a fetch
node --test tools/chimera.test.mjs  # every pair of animals on the shelf drawn with every part from either, and clean() holding
python3 tools/make-mural.py        # Plural Mural's wall and its list; refuses a mural with no words, painted words under 4.5, a photograph, or a vote
python3 tools/make-accounts.py     # The CB's accounts: refuses a console call in netlify/, a list of accounts, an email field, a desk that does more than find, reset and delete, and a Profile without Delete my account
python3 tools/make-profile.py      # The CB's profile cards: the themes, drawings, decorations, frames, effects and faces written into lib.mjs; refuses a theme love.css cannot paint, a face it does not declare, a decoration with no drawing, or a date
python3 tools/check-props.py       # The CB's props: refuses a time kept with a prop, the writer's mark in an answer, a writer who is not claimed, a prop up before its person confirms it, Forget me leaving props, or a count of them
python3 tools/check-messages.py    # The CB's direct messages and groups: refuses an unclaimed handle at either end, a block that says so, a sender's key in an answer, a moderator's way into a conversation, Forget me leaving one, or a count, a receipt or a timer on the radio
python3 tools/check-push.py        # The CB's notifications: refuses a fetch listener, cache or storage in cb-sw.js, any script but cb.js asking for notifications, an unanchored push host, a call's notification that names anybody, or no privacy section
python3 tools/check-comfort.py     # Text size and the rest of Comfort on the radio: refuses a font size, weight or line height on the CB that Text size, Bolder text and More space do not reach, and less colour laid over a call
python3 tools/check-heard.py       # What a screen reader hears of the CB's messages: refuses a list of messages that announces itself, old messages read out as new, no way past them, a fold's triangle read aloud, and a chat page title that names a person, a search or a staff channel
python3 tools/check-steps.py       # Going back one step in tasks, the office and the forums: refuses a word kept in the tab's history, storage or a request in steps.js, smooth scrolling, an app writing the history itself or not arriving and landing through it, or no privacy line
python3 tools/check-apps.py        # The CB's apps (chat, forums, tasks, the office, the desk): refuses one with a page round it, its own links to the others, no way out, break or dial in its bar, or a list that differs from tools/windows.py
python3 tools/make-brass.py        # The Brass Tacks Board: refuses innerHTML in brass.js, a post by anybody but a moderator, an edit by anybody but the author, a picture with no description or yes, and a board with no feed
python3 tools/make-sandbox.py      # The Sandbox's suggestion box and steps for contributors, in the spaces the room left, and CONTRIBUTING.md from the same steps; refuses innerHTML in suggest.js or markdown.js, an answer without a reply, a take-down outside canTakeOff, a colour not hers, and a space gone missing
tools/setup.sh                     # A contributor's first step: checks Git, Python, Node, Chrome and the rest, installs the CB's one library, runs its tests; installs nothing else
python3 tools/make-rescue.py       # Both shelters and the Pets tray: refuses a shelter or forever list that knows who, a rare animal, a look with no drawing, pets under a raw handle, and a tray without Forget me
python3 tools/make-stair.py        # Count Me In: refuses a stair that names who sent it back, a lift smaller than the stair or one that sends a number, and a script that stores anything
python3 tools/make-fridge.py       # The Fridge of Sighs' numbers, read from the CB's lib; refuses a fridge that says whose a word was, a tally, or a script that stores anything
python3 tools/make-pando.py        # Pando Calrissian's numbers, read from the CB's lib; refuses a tree that keeps who watered, a tally or a goal, and a sentence saying nothing is counted
python3 tools/make-coworking.py    # Cavendish Coworking's doors, from our events page's own words; refuses a line the page has dropped, a door with no password, or a frame
python3 tools/make-live-room.py     # The Live Room's desk, a channel strip per session, and the credits; refuses a set played outside, or a studio with nothing on it
python3 tools/make-doom-scoop.py    # The Doom Scoop's cabinet, a tub per morning for a week, and the credits; refuses a scoop kept past a week, a description or a count, or a screen with no runtime
python3 tools/make-pebbles.py      # the pebble bowl by the Hermitage's and the Yurt's doors; refuses a room the server has no bowl for, a count, or a trade
python3 tools/make-broadside.py    # The Broadsheet Broadside's sheets, both sides; refuses a third side, a long claim line, a shared ink pair, a link that is not its address, or an order to the reader
python3 tools/make-covenstead.py   # Covenstead's tenets and quotations; refuses a tenet written as an order, a contested one that does not say why, or membership
python3 tools/make-lagoon.py       # Black Leather Lagoon's rack and credits; refuses a ranked rack, a note shaped like verse, or a song with no year
python3 tools/make-looming.py      # Looming Rocks' stage and running order; refuses an act not played outdoors, a named lichen, or a ranked bill
python3 tools/make-rave.py         # Rebellion Rave Room's screen; refuses the warning below the rig, a knob past eleven, a coloured flash, or a rig that remembers
python3 tools/make-cooldown.py     # The Cooldown Room's vending machine; refuses a snack that does not say what is in it, a price, or a verdict on food
python3 tools/make-mud.py          # The MUD Room's Slake: guidebook, map and credits; refuses a way on with no way back, no walk home, a fight or a score
python3 tools/make-sithen.py       # Sithen's rules and their sources; refuses advice, or anything drawn from the two novel series
python3 tools/make-library.py      # the library's, L-space's and Oook's quotations, the front desk and the threads; refuses a long passage, a lyric, or the graphic novel
python3 tools/make-widdershins.py  # Widdershins' city, sections, Watch and credits; refuses a diagnosis, a ranking, pity, a fan wiki, an <img>, a figure Star Stuff no longer carries, and a quotation not where it was read word for word
python3 tools/make-dance-punks.py  # the disco's channels and credits; refuses a runtime, shuffle, or two inks alike in greyscale
python3 tools/make-small-hours.py  # the diner's menu, quotations, record, jukebox and placemat; refuses a lyric with no permission, or a placemat that keeps anything
python3 tools/make-repeater.py     # the Repeater's log and quotations; refuses anything that sends, stores or listens
python3 tools/make-nothing-for-sale.py # the lay-by's tables; refuses a price, charity's categories, and a debt
python3 tools/make-foundry.py      # The Foundry's bench, its shelves and its proof
python3 tools/make-now-playing.py  # the bill on the poster column, read off every room's own page; after the rooms, so it reads what they wrote
python3 tools/make-signoff.py      # the sign-off line on every page, and the pavement's links on the front one
python3 tools/make-structured.py   # each page's JSON-LD, built from its own head
python3 tools/make-agent-files.py  # /.well-known/api-catalog and the agent skills index, digest computed
python3 tools/make-webp.py         # JPEGs to WebP where that is measurably worth it; run it before the generators when adding an image
python3 tools/make-og.py           # the share cards, and the og:image tags that point at them
python3 tools/make-icons.py        # favicon.ico, the touch icon and the manifest's icons, all from favicon.svg
python3 tools/make-security.py     # /.well-known/security.txt; refuses from 30 days before it expires
python3 tools/check-contrast.py    # every pair against WCAG; exits 1 on a failure
python3 tools/check-print.py       # renders each zine page to PDF, and the press; exits 1 if a zine is not one sheet or a broadside not two pages
python3 tools/check-gentle.py      # every page at all three dial settings; exits 1 on a leak
python3 tools/check-contrast-live.py # every piece of text on every page, as rendered
python3 tools/check-focus.py       # every focus ring on every page, against the ground it is drawn on
node tools/check-zoom.mjs          # every page at 200% and 400% browser zoom; exits 1 if words run off, are cut off or written over, or the CB or a sticky part covers the page
node tools/check-high-contrast.mjs # every page and the radio in high contrast mode; exits 1 if a page loses something in it
python3 tools/check-headings.py    # refuses a page that skips a heading level, or has other than one h1
python3 tools/check-counts.py      # refuses a sentence that says how many rooms there are
python3 tools/check-ids.py         # refuses a repeated id, and one no page actually has
python3 tools/check-classes.py     # refuses a class two rooms claim, or a page wears wrongly
python3 tools/check-quests.py      # refuses a code a room and the board disagree about
python3 tools/check-faces.py       # refuses a typeface either room about type has lost
python3 tools/check-weights.py     # refuses a weight on the Foundry's bench that renders the same as another, or one love.css does not declare
node tools/split-css.mjs --check    # every page can be served on its own part of love.css; the deploy does the cutting
node tools/check-split-css.mjs      # in Chrome: every page looks the same on its part as on the whole of love.css (changed ones only; --all for every one)
python3 tools/check-unlisted.py    # refuses a page marked data-unlisted without noindex, or its address or name in anything a visitor, crawler or agent follows
```

`make-mopery.py` refuses a book with no way to borrow it, a cut that does not name Jagger and
Richards — eight of the nine on that screen are covers, and a wall of covers is exactly where
crediting only the voice would pass unnoticed — a spine colour the stylesheet has no rule for,
and a stanza of The Raven that is not six lines, because that poem's shape is its metre.
`make-oracle.py` refuses a card that tells a fortune: every card ends in a question mark and
none of them carries the language of prediction, because **a deck on a Disabled people's site
that told somebody how their life was going to go would be doing the thing the rest of these
pages exist to refuse** — and it would arrive as a friendly edit from somebody who thought a
question was a bit thin. It also refuses a plate whose object page is not the Metropolitan
Museum's, because one rights statement only covers one collection.
`make-doomscroll.py` refuses a poem whose author has been dead seventy years or less. That is
not a US-public-domain test, it is a **public domain everywhere** test, and it cost the scroll
its best opening item: Eliot's *The Hollow Men* is free in America and will not be in much of
Europe until the 2030s.
`make-sweetgrass.py` holds the runtime rule the ordinary way and one refusal no other tool here
has: **the book is lent and previewed, never served.** *Braiding Sweetgrass* is in copyright, and
the room's whole argument is the honorable harvest, so the one recording of the book on the page
is the authorised audiobook's preview, read by Kimmerer, with a borrow link beside it. An
unauthorised chapter-by-chapter reading was listed there as doors out until YouTube stopped
serving it, and it came off quietly on 2026-10-10. The tool refuses a `readings` list and
anything on that uploader's channel, because the friendly edit is to find the book read aloud
somewhere else and put it back; and it **counts the
braid** — three bundles of exactly seven — because that number is an Elder's teaching rather than
a layout, which is the opposite of `check-counts.py`'s rule and for the opposite reason.

These are deliberately **outside** that sequence, because they are the ones that need the
network — a checker that fails on a train either blocks a deploy or teaches everyone to skip it:

```bash
python3 tools/check-jukebox.py     # presses nothing; asks YouTube whether every facade still plays
python3 tools/pull-arrivals.py     # reads the sibling sites' RSS feeds into data/arrivals.json
python3 tools/pull-source.py       # reads GitHub's commit feed for each of our repositories into data/the-source.json
python3 tools/pull-doom-scoop.py   # reads The Doom Scoop's sources' YouTube feeds, and each new video's watch page, into data/doom-scoop.json
python3 tools/pull-vital-rack.py   # the same for the cooks on Vital Plant Living's telly, into data/vital-rack.json
python3 tools/pull-notebook-month.py # the same for the journaling channels in The Open Notebook's monthly log, into data/open-notebook-month.json
python3 tools/pull-large-month.py  # the same for the AI channels on Learning Large's rack, into data/learning-large-month.json
python3 tools/pull-cookin-month.py # the same for the cooking channels on Hey, Good Cookin's rack, into data/hey-good-cookin-month.json
python3 tools/pull-green-latest.py # asks YouTube's search for this week's videos on each of the Green's topics, and each new result's watch page, into data/the-green-latest.json
python3 tools/pull-foundry.py      # reads every typeface's own record into data/foundry-faces.json
python3 tools/pull-club.py         # mirrors Club Chronic's playlist ids into data/club.json
python3 tools/pull-club.py --check # reports drift between that mirror and the live playlist
```

And one that is **not a tool you run by hand at all**, listed here only so nobody goes looking for
it in the sequence above: `tools/daily-arrivals.sh` is the single command the **arrivals-board-daily**
scheduled task runs each morning. It pulls, redraws, gates, **commits and pushes** — so it does not
belong in a pre-deploy checklist, where it would quietly publish from whatever laptop ran it.
The task's prompt is tracked here, at `.claude/scheduled-tasks/arrivals-board-daily/SKILL.md`, and
that copy is the source of truth: edit it, then `tools/install-scheduled-task.sh --go` to install it
(no flag reports drift and writes nothing). Its commit subject, `daily arrivals board reset`, is
load-bearing — the Knowledge System's `update-logs` skips it by that exact string.
`tools/daily-scoop.sh` is its twin for The Doom Scoop, run by the same task straight after it: it
pulls, fills the cabinet, re-prints Now Playing, gates, and commits **only** `data/doom-scoop.json`,
`the-doom-scoop.html` and `now-playing.html`, under the fixed subject `daily doom scoop edition`. Two
scripts rather than one so that a news feed failing cannot leave The Feed's board unset, or the other
way round.
`tools/daily-vital.sh`, `tools/daily-notebook.sh`, `tools/daily-large.sh`, `tools/daily-cookin.sh`
and `tools/daily-green.sh` are five more twins on the same task, for Vital Plant Living's telly, The
Open Notebook's monthly log, Learning Large's rack, Hey, Good Cookin's rack and the Green's search
rack, committing only their own data file and page (and, for Learning Large and Hey, Good Cookin', the
Now Playing poster, whose line for each of those rooms is its rack's first video) under `daily vital
telly refill`, `daily open notebook refill`, `daily learning large refill`, `daily good cookin refill`
and `daily green refill`, all of which the Knowledge System's `update-logs` skips by name.
`tools/daily-sanctuary.sh` and `tools/daily-farm.sh` are two more, for the month racks at All Needs
Met and All Together Now Farms in Nature's Contribution, each committing its own data file, its page
and `now-playing.html` under `daily sanctuary refill` and `daily farm refill`.

**`tools/check-all.sh` runs every one of them, in the order that works, and stops at the first
refusal**; it is the command to run before every commit, and on a clean tree it changes nothing.
When the only files changed are notes (DECISIONS.md, README.md, CLAUDE.md, SECURITY.md) it runs
just the checkers that read them, in a few seconds; `tools/check-all.sh --full` runs everything
anyway. The full run prints how long each step took, and its slowest steps at the end; the three
checkers that render every page in Chrome run side by side, and `make-og.py` draws its cards
several at a time.
The list above is for reading, and it was five tools behind the directory when the script was
written, which is why the script is the list. Run them all before a deploy. They **refuse** rather than guess: `make-sitemap.py` stops if a page
is missing a canonical or if an HTML file exists that is not in its page order, `make-csp.py`
stops if the inline snippet has drifted between pages — because a stale hash does not warn, it
silently breaks the dial for everyone — `make-feed.py` stops if a changelog entry has no stable
anchor to serve as its permalink, `make-readings.py` stops if two passages claim the same
superposition-panel button, `make-polaroids.py` stops if a photograph has no alt text, no
named subject, no consent date, or any EXIF left on it — and, since a photograph can now hang
somewhere other than Enid's wall, stops if any page publishes one the record does not mention,
so that deleting a withdrawn entry catches every page instead of one; it also stops on a CSS or
inline filter reaching a photograph, because that page promises we will not filter anybody, `make-chairy.py` stops if a saying has
no source page or contains the pipe that separates them, `make-toys.py` stops on a toy with no handler registered in `love.js`, no noise registered beside it — six of them shipped silent and in a room where the others answer out loud the quiet ones read as broken — or no fill in `love.css`, on two toys claiming one fill, on a credit that is in the data and not on the face of the tile, on an idea line pointing anywhere but our own pages, and on an HTML entity in a field that becomes a `data-` attribute — the script writes those with `textContent`, so an entity there looks correct in the data file and renders as itself in the room; it also carries Chairy's sayings and the yell button's recordings across untouched, because a generator that silently empties another generator's output is the `_headers` trap with two tools in it, `make-yells.py` stops if a yell has
no name on it, `make-soundboard.py` stops on a key whose noise is not registered in `love.js` or whose flourish has no rule and no keyframes in `love.css` — three files have to agree about every key and none of them is near the others, so a key with no voice is a button somebody presses and presses that never makes a sound — and it stops on two keys sharing a flourish, on a key that does not say what it sounds like in words, and on a mood key anywhere but the last row, `make-yurt-sound.py` stops if a recording has no name or no consent date,
stops if two sounds claim the same tile, and measures each runtime off the file rather than
trusting the data, because a label promising one before the press is the same promise the
jukebox makes, `make-club.py` stops on a start point that is not a YouTube id, on one stored twice, on a set of
them attached to a playlist whose frame cannot use one, and on a set carrying no date &mdash; the
stage starts its YouTube playlist at a random one of those ids because **the embed cannot shuffle
and cannot take a position**, which was measured rather than assumed: `shuffle=1` and `index=` are
both inert and only `/embed/<id>?list=` moves the starting point, so the file holds ids rather than
a count and those ids **drift**, which is what the date and `pull-club.py --check` are for.
It reads the framed origins out of `love-embed.js` rather than keeping its own list &mdash; that copy
was removed when Apple Music became the fourth origin, because a hand-kept copy of a generated list
is the `_headers` trap in miniature. It also stops on a deck that is **both a door and a screen**, on a door carrying start points, and
on a deck with no note &mdash; the Qobuz playlist is a door because **Qobuz publishes no embed**, and
the trap is that framing it works perfectly and renders a catalogue page with no play control on it.
`make-chappell.py` stops on an id that is not a YouTube id — which love-embed.js
declines silently, so the failure is a button that never becomes a video and says nothing about
it — or on a track with no runtime, because the label promising one before the press is that
room's own claim, all three audio tools stop on a recording that still carries the device and timestamp
its recorder wrote into it — and `make-yurt-sound.py` sweeps **every** audio file in the repo
rather than only its own, because three tools each guarding their own patch left a hole between
them that four unstripped recordings sat in for an afternoon, and `make-og.py` stops on a page whose room it has no card for —
rather than handing a new room somebody else's face in the one asset nobody looks at — and on a
campgrounds card with no plots on it, because that card lists the field's pitches and used to list
them from a string literal typed twice, in the one file whose whole argument is that a card must
not be able to disagree with its page — and
`check-classes.py` stops on a class name claimed by two rooms' sections of `love.css`, and on a
page wearing a class another room claimed — a section header is a comment and a class name is
global, so the browser applies the winner and says nothing. It found four collisions the day it
was written and three leaks that were already here, including the Faery Yurt's tagline quietly
taking `display: flex` from the street's masthead. `check-ids.py` stops on a page that uses the same id twice, because
`getElementById` returns the first match and says nothing — it found a seven-way clash in the
Faery Yurt that had been live since the nook shipped, six of them dead markup receiving nothing.
`check-counts.py` stops on a sentence that says how many rooms, doors, worlds or share cards
there are, because **the number of storefronts is going to keep growing** and a total is a fact
that gets written in a dozen places and updated in one. The commit that opened the Arcade is the
proof: it changed the count in twelve places and still shipped three sentences carrying the old
one, in a stylesheet comment, a second stylesheet comment, and `CLAUDE.md`.
`make-arrivals.py` stops on a row carrying a summary field, because a row on that board is a
title, a date and a destination and nothing else &mdash; a departures board does not read you the
contents of the train, and that is also what keeps the page from republishing everybody else's
writing onto one surface it does not own; the friendly edit is real and it will arrive, so it is
refused rather than merely not done. It also stops on a row whose link is not on the host its wire
is named after, on a row with no date, on a wire with no feed URL or no note, and on the
vocabulary of a league table in the room's own copy &mdash; **nothing there is ranked and no
site's activity is added up**, because a board showing which of our sites had been busiest would
turn publishing into a race between our own people. The timer that keeps that board current,
`tools/daily-arrivals.sh`, commits **only** `data/arrivals.json`, `the-feed.html` and, since
2026-10-23, The Source's `data/the-source.json` and `the-source.html`, and refuses unless the
tree is on main and those four files are already clean &mdash; so it can never catch a
session mid-edit, which is the lesson `notes-backup-daily` learned the hard way in the Knowledge
System. A failed push is non-fatal and reported: the commit stays local and a session sorts it out,
because a timer that rebases unattended is a timer resolving conflicts nobody is watching.
`pull-arrivals.py` is the half that touches
the network and is kept out of the pre-deploy sequence with `check-jukebox.py` for it; it refuses
a feed that is not RSS 2.0 rather than guessing at Atom, on the grounds that a silent mis-parse
would put a half-empty board on the street and a refusal the day a sibling changes format is the
thing worth having.
`make-garden.py` **does not hold the garden's roster and neither does its data file** &mdash;
which sites exist, in what order, with what names and addresses is read out of `data/arrivals.json`,
the same list The Feed runs on, whose order is stimpunks.org's own feeds page. So a bed cannot be
invented, a site we publish cannot be quietly left out, and re-sorting the garden would mean
overruling a decision made somewhere else. It refuses a bed it has no drawing for and two beds
sharing one, which is `make-og.py`'s refusal for `make-og.py`'s reason; **a drawing whose argument
is not written out in words**, because the habits of growth are the whole point of those pictures
and a claim only sighted readers get is not a claim this site may make; a bed with nobody credited;
a count of what a site holds, because that is wrong within the week and a garden measured by volume
is an inventory; the vocabulary of ranking our own sites; **a date**, which is what would turn this
room into The Feed; and a link inside a note pointing somewhere that is neither ours nor that bed's
own site. It also **walks every coordinate of every green element and refuses one drawn below the
soil line**: `check-contrast.py` put the two greens at 1.38 and 2.14 against the earth, and because
they are only 1.55 apart from each other no brown clears 3:1 against both at once &mdash; so the
palette splits at the soil line the way a plant does, green above and pale below, and the rule is
enforced rather than remembered. It was broken on purpose first, with a stem two pixels under and a
leaf circle whose edge dipped below; it caught both.
**And the garden next door is not a back door around that roster.** Autistic Realms and More
Realms are Helen Edgar's own sites, so they cannot be beds. The Feed carries both since 2026-12-30,
each wire saying `whose` in `data/arrivals.json` and naming her on its board, and the garden's roster
is every wire without one. They are through the ivy instead, and the two refusals now face
each other: a bed that is **not** on the roster is refused, a plot that **is** on it is refused,
and no edit to the garden's own data file moves a site across. A plot must name whose it is and
must say **what of it is already in this garden** &mdash; without that line the section is a list
of a friend's websites on a page about ours; with it, it is the other half of every `with` line in
the beds, which say who helped us. Its drawing **stops where the ivy runs**: the same coordinate
walker with the ink filter taken off, because we do not get to draw the ground of somebody else's
garden, which is also why nothing over there casts a shadow while everything in the beds does.
That boundary was a woven fence for an afternoon and it is ivy because **Helen asked**, and she
was right about more than the picture: a fence says kept out and ivy says this is as far as we
can see. The stars in it are glimmers rather than a sky &mdash; the room is still midday and
nothing ambient was added to the page.
`make-zibaldone.py` refuses **a quotation longer than thirty words** &mdash; the number is in the
tool and the room prints it, because a quote bank is the shape of page that turns into
republishing somebody's book one reasonable-looking entry at a time, and "we quote lightly" is
not a thing a page can promise and not enforce. It refuses **a song**, structurally rather than
by care: music publishing enforces on quotation where prose publishing shrugs, and nothing
musical is hosted anywhere on this street. **The first thing that check ever refused was a false
positive** &mdash; the word *song* matched Whitman's *Song of Myself* &mdash; and the pattern was
narrowed rather than the poem excepted. It refuses a quotation with no **printing** in its source
field, because a title is not a source and these texts differ between printings; one with no
record of **how it was checked and when**, which is `make-sweetgrass.py`'s rule about not letting
an unchecked quotation sit among checked ones looking identical; and a public domain claim that
does not clear seventy years **for the translator as well as the author**, since a translation is
a copyrightable work of its own. It refuses **a quotation set in the hand** &mdash; the room
varies the face per entry, which is what was asked for, and a passage in a handwriting face is an
access failure wearing atmosphere. It refuses a drawing it has not got and two entries sharing
one, a margin note carrying a quotation mark, an emoji in the line that says what a quotation is
*for*, and the vocabulary of ranking. **Nothing in that room is ranked, counted or voted on**: a
quote bank is exactly the shape of thing that grows a leaderboard.

`make-dead-tired.py` refuses **advice in the second person**, **the vocabulary of bouncing back**
and **a tally**, all in the room's own voice and all with the negation window, so the room can say
that it gives no tips, praises nobody for resilience and counts nothing. A burnout page is exactly
the shape of thing that fills up with ways to recover, and every one of them is homework handed to
the person least able to do it. **It skips blockquotes when it sweeps**, which is the one place it
parts from `make-checkpoint.py`: two of the lines on those pegs are the sharpest things anybody has
said *against* resilience, and a quotation criticising a word has to be allowed to contain it. It
refuses the film the name is a play on beyond its name &mdash; characters, school and its two famous
lines, outright &mdash; a quotation over thirty words or without an author, work and link, a peg
whose `entry` is not one of our own glossary entries, and a peg with no drawing, two sharing one, or
a drawing not also said in words.

`make-laughingstock.py` refuses **the vocabulary of inspiration** in the room&rsquo;s own voice &mdash;
brave, courageous, inspiring, an inspiration, overcoming, suffers from &mdash; and **a headliner or a
ranking**, both with the negation window, so the house rules can still say that nobody is called
brave and nobody headlines. The write-up the room is built on says it in as many words: disabled
comedians are not inspiring for being on stage, they are comics who happen to be disabled. It is
narrowed rather than excepted &mdash; bare *inspiration* is allowed, because *inspiration
exploitation* is one of our own glossary entries &mdash; and it **reads the house and nothing in the
light**: the comics&rsquo; own lines are the only blockquotes in that room and are skipped, so that
&ldquo;I suffer from people&rdquo; is allowed to say suffer. It holds `make-club.py`&rsquo;s pair of runtime
rules, refuses a set that does not name its comics, and refuses a line over thirty words or with no
context of ours beside it.

`make-picture-house.py` refuses **a blue anywhere in the room's palette** &mdash; it reads the
`--lph-` colours in `:root` and every literal colour in its own section &mdash; because a lightbulb
theater in a neurodiversity room, lit blue, is Light It Up Blue, and the page says nothing in the
building is blue. It refuses **the vocabulary of awareness** in our own voice (puzzle pieces, cure,
suffers from, functioning labels, *person with autism*), skipping the quotation, the film titles
and anything in curly quotes; **a card with no `content` key**, because every card says what is in
its film before the press and a missing key means nobody looked; **a pronoun for any maker**,
because not one of those films says what theirs are; and `make-club.py`&rsquo;s runtime pair.

`make-samefood.py` **walks every coordinate of the drawing of the table and refuses two foods on
the divided plate that touch** &mdash; a food within a gap of its well's wall or of a different food,
an object whose ring of shade meets the plate's &mdash; because the café defaults to structure,
separation and predictability, and the next drawing will be added by somebody who has not read this.
**It does not separate anybody who does not want separating**: pieces of one food may touch, and each
regular's bowl is their dish the way they eat it. A regular may carry **asks**, their own way of being
served, and the tool checks an ask only against that person's food &mdash; Ronan has red things in a
ramekin of their own, so his ketchup is refused anywhere else and nobody else's is &mdash; because the
house accommodates every guest individually and no one's rules impose on someone else. A path's control points count as if they were on the curve, so the check can
be stricter than the picture and never kinder. It refuses **the vocabulary of correcting somebody's
plate** in our own voice (picky, fussy, one bite, healthy, junk food, hungry enough, sneaking
vegetables in), with the negation window so the room can say nobody in it is a picky eater, and
skipping quotations, titles and the book's own subtitle; **a tally**, above all one across the trays,
because two regulars list the same drink and somebody will want to say so; **advice about eating**;
**a regular with any key but name, items, given and date**, since every other key is the start of
sorting other people's dinners; **a food in the window that is not on somebody's tray exactly as
written**, so a list that comes down takes its food off the plate too; a quotation over thirty words
or without a record of how it was checked; and a book with no library link. The regulars' own words
are not swept: they are theirs.

**Rooms people built with their own AI come in through `tools/import-room.py`.** Your Room hands
out a prompt (`your-room.html#with-your-ai`) that has somebody's AI interview them and build the room
as one self-contained page ending in a `FOR THE STREET` comment. Drop what they send in
`rooms/inbox/` (gitignored) and run `python3 tools/import-room.py rooms/inbox/their-room.html`: it
reads the comment, holds the page to the street's rules, renders it as it would ship with
check-contrast-live.py's and check-gentle.py's own probes, and **writes nothing** until you add
`--go`. Then it writes the page, its section of `love.css` (renumbering the sections after it), its
colours in `:root`, its script, a plain door on the front page, its place in the walking order, a
fractal recipe, its liner-notes credit and `data/rooms/<slug>.json`, whose measured pairs
`check-contrast.py` holds and whose tracks `check-jukebox.py` checks. **It leaves the share card, the
job marker and any Now Playing line to a person**, and `check-all.sh` stops until they are done.
Sending a new version is importing again: everything it wrote is between import markers and is
replaced whole, the quest markers are carried over, and the same artifact twice changes nothing.

**Photographs of people's collections come in through `tools/intake-collection.py`**, which is
the one tool here that exists to take work off somebody: drop phone photographs in
`collection/inbox/` (gitignored) and run `python3 tools/intake-collection.py ryan-pens`. It turns
each one the right way up *before* the orientation tag goes, strips EXIF, GPS, XMP and everything
else a phone writes, shrinks it without cropping, moves the original to `collection/inbox/taken/`
(still gitignored, because it still carries its location) and writes a **stub** into
`data/collection.json` with every descriptive field empty. Then somebody &mdash; in practice Claude,
looking at each file &mdash; writes the title, alt and caption and says they looked at the whole frame.
`make-collection.py` **refuses the stub until then**, so nothing goes up undescribed. It also refuses
any metadata left on a file (stricter than `make-polaroids.py`: XMP and IPTC as well as EXIF); a
photograph nobody has said has **no person in it and nothing that says where it was taken**; **a
maker's name in words Claude wrote** unless it is legible in the photograph and transcribed into
`reads` &mdash; the herbarium's refusal to guess at a binomial, in a room where everything is sold on
its name; value, price, rarity and count in the room's voice and in every description, with the
negation window and with mid-sentence capitals skipped as names (its first refusal was Devon Price);
a filter, blend or fade reaching a photograph; a full cabinet with no lamp, and **two cabinets with
the same lamp**; a file with no entry and an entry with no file. Then run `make-webp.py`, which
decides per photograph whether WebP earns its place.

`make-community.py` builds the Community Center's service board out of `data/community.json`:
a slot for every room that takes something in from our community, saying what it takes, what it
asks and how to send it. **A slot repeats another room's terms, so it is held to them**: each one
names, in `holds`, the words on that room's published page that carry those terms, and the tool
reads the page and refuses if they have gone. The board cannot go on promising what the room has
stopped promising. It also refuses a route no room offers, a form or an input, and the vocabulary
of a score, with a negation window so the board can still say out loud that nothing is ranked.

`make-dressup.py` builds the Dopamine Dress-Up Den out of `data/dressup.json`, and **the drawings of every
garment and every print live in the tool**, so it refuses a garment or print it cannot draw rather than
putting nothing on the stand. It **refuses a garment that does not say how it feels and how it comes off**,
a set of colourways with no all-black one, an ink `love.css` does not declare, a look with somebody's name
on it and not their words, and a cut that names a body part: **nobody's body is drawn**, the clothes hang
on a valet stand. It sweeps the room's own copy, with the negation window, for the vocabulary of bodies
and sizes, gendered rails, fashion rules, brain chemistry, othering and rating, and refuses the bare name
*The Den*, which is Graceland's room behind the Jungle Room. `dressup.js` reads every cut, print and
colourway off the page; the tool refuses it if it ever stores, sends or reads the dial.

`make-bodymind.py` builds the Bodymind Booth out of `data/bodymind.json`, next door to the Den, where a
bodymind is drawn and kept as an avatar on the CB, and **writes the same choices into `avatar.js`, which draws
every avatar on the street, and into `netlify/cb/lib.mjs`, which refuses an avatar kept with anything else in
it**. It refuses a choice with no words, a skin tone named by a word, an aid that shares a key with a garment
on the Den's rails, a page that ships a choice checked, and a `booth.js` or `try-on.js` that asks for a camera,
takes a file, draws onto a canvas, stores anything or sends anywhere but `/cb/avatars`. `tools/avatar.test.mjs`
puts every garment on a body in every pose, varies every choice, and races the page's checker against the
server's; `tools/check-all.sh` runs it before the generators and again after them.

`make-community-care.py` builds Community Care out of `data/community-care.json`, the street's room for asking:
its channel on the CB is where people ask for mutual aid, peer support and any other help. It **draws the roof**,
everybody's umbrellas tied to one another and to the shopfronts either side, and refuses an umbrella untied, two
alike side by side, or four in a rainbow's order. **Every quotation was read on a page of ours** (Community Care,
our glossary's Peer Support, Tuesday Ferguson's Tapping the Radical Roots of Peer Support) and is checked against the
Knowledge System mirror's copy word for word when the mirror is on the machine. It sweeps the room's own words for
**sorting the people who ask, debt, a means test, a tally, advice and pity**, with the negation window and skipping
blockquotes, and refuses the page without its paragraph saying the channel is not a crisis line, with a form or a box
anywhere on it, or with a line about another room that room no longer says.

`make-coping.py` builds Coping out of `data/coping.json`, a shopfront on the street in the eye of the storm that
summarises three pages of our Regulation and Coping hub: Seeds of Cope, The Science of Cope and Cope Is Not an Insult.
It **draws the eye** from a fixed seed, a wall of storm cloud all the way round the clear sky and the dry floor of
the eye, and **draws the doors**, one to each room on the street for coping, regulation and peer support, in this
room's inks and told apart by form, refusing two doors alike, a door to a room that keeps to itself, and a door whose
room no longer says what the door says about it. **Every quotation was read on one of those three pages**, and so
were the cope map, the words to borrow, the groups the doors stand in and the works our science page names; each is
checked against the mirror word for word. It sweeps the room's own words for **grit, the sneer, misreading,
anything clinical, a tally, toxic positivity, advice and pity**, with the negation window and skipping our pages'
own words, refuses the page without its paragraph saying it is not clinical advice and not a crisis line, refuses a
form or anything editable, and refuses a keyframe, an animation or a transition in §126: nothing in the eye moves
by itself at any setting.

`make-pets.py` builds Pets out of `data/pets.json`, a shopfront on the street down on the floor with the animals at
the end of the day, the lamp not on because getting up would mean moving somebody. It **draws the floor** from a
fixed seed, the window going dark, the skirting board with its flaps, the lamp off with its switch on the floor, and
a dog, a cat and a rabbit asleep, and **draws the pet flaps**, one to each room on the street with animals in it, in
this room's inks and told apart by form. **Every room tagged pets in `data/room-tags.json` gets a flap**, and the
tool refuses one missing, two flaps alike, a flap to a room that keeps to itself, and a flap or a sentence about your
own animals whose room no longer says what it says. **Every quotation was read on one of our pages**, most of them
other people's words our glossary quotes, credited to who wrote them and checked against the mirror word for word.
It sweeps the room's own words for **anything clinical, a best pet, a tally, a price and advice**, with the
negation window and skipping the quotations, refuses a lit lamp in the drawing, a form or anything editable, and a
keyframe, an animation or a transition in §127: nothing on the floor moves at any setting.

`make-volunteers.py` builds Volunteers out of `data/volunteers.json`, a shopfront on the street with a loom in the
window and a cloth half woven on it. It **draws the loom**: a band of weft for every thing on our Volunteer page's help
list, each in a natural dye, the undyed warp drawn crossing every band (so no band can be drawn without it), the bare
warp running up to the beam with the window between its threads, and the shuttle on the newest row. It refuses two
bands of one dye touching and four in a rainbow's order. **Every quotation and every holds line was read on one of our
pages** and is checked against the mirror word for word, so when our Volunteer page stops asking for something the
room says it asks for, the build stops. It holds the room's line that the form arrives in the office against
`data/office.json`, sweeps the room's own words for **a tally of hours, the martyr, obligation and charity** with the
negation window and skipping the quotations, refuses the song our page quotes, a form or anything editable, and a
keyframe, an animation or a transition in §130: nothing on the loom moves at any setting.

`make-widdershins.py` builds Widdershins out of `data/widdershins.json`, a shopfront next door to the Community
Library: a Discworld appreciation against the way of normativity. It **draws the city** twice, at night and lit, and
clips the lit one to one side of a slanting line, so the Disc's slow morning is caught halfway across it; every word
is on the night side. **Every quotation was read on one of our pages, on Star Stuff or in one paper** and is checked
word for word against the mirror, Star Stuff's repository beside this one, or the paper's own text (with pdftotext),
whichever is on the machine. **Six of Star Stuff's drawings** (five of No. 49's and Great A'Tuin from its Easter Eggs
collection, whose closing section The Turtle Moves is copied whole) are kept exactly as Star Stuff publishes them and
recoloured here, and the tool refuses one Star Stuff no longer carries. It sweeps the room's own words for **a diagnosis, a
ranking, pity and the cure** with the negation window, skipping the quotations, refuses a fan wiki, an `<img>`, a form,
the GNU header gone from `_headers`, and a keyframe, an animation or a transition in §135.

`make-haunted-house.py` builds The Haunted House out of `data/haunted-house.json`, turning 09 off The Outskirts: an
empty warehouse with a house built inside it out of plywood flats. It **draws the set**, the house's front in the dark
warehouse with the work lights behind it, and draws that light only on a seam, a gap or a crack. It writes **the list**,
the one copy of every thing, and **the hunt**, every room of the house with every place to look as a button that names
where it looks; `haunted-house.js` clones a thing out of the list into the place you looked, starts with the lights up,
and keeps, sends, sounds and counts nothing, which the tool reads it for. It refuses a place with nothing in it, two
places with the same words, a quiet room as a thing, a picture that is not public domain, and a thing from our
community with no day its maker said yes. It sweeps the room's own words for **the asylum, the freak show's words for a
person, a jump scare or a scare you cannot leave, and a count**, with the negation window and skipping the quotations,
checks the quotations from our own pages against the mirror word for word, and refuses a keyframe, an animation or a
transition in §132.

`make-show-your-work.py` builds Show Your Work out of `data/show-your-work.json`, a garage on the street with the
door rolled up where the work of folks in our community is shown before it is finished. It **draws the garage**
from the driveway, with a card pinned over the bench for every piece of work on it and one blank, and **writes the
bench**: every piece names whose it is as they asked to be named, who said yes and when, where it lives and what
state it is in, and says whose words describe it, and the tool refuses a piece without them, a photograph that
is not a record in `data/polaroids.json` hung on this page, and,
where the work's own repository is on the machine, a card whose words that repository no longer says. **Every
quotation was read on a page of ours** (Show Your Work, our Infodumplings post, Default to Open, Scenius) and is
checked against the mirror word for word. It sweeps the room's own words for **a ranking, a count, a pitch, a
genius and marking**, with the negation window and skipping blockquotes and a maker's own words, and refuses a
form, an upload box or anything editable on the page. How long the channel and the forum keep things is read out
of `lib.mjs` and `data/forum.json`, never typed.

`make-breaker-breaker.py` builds Breaker Breaker out of `data/breaker-breaker.json`, a shopfront on the street for CB
radios, CB slang, CB history and trucking. It **draws the convoy** at night from the driver's seat in perspective,
every lamp where the law puts it on a real rig, in amber and red and nothing else, and refuses any other colour in
the drawing and any keyframe, animation or transition in the room's section. It writes **what our CB took from the
citizens band**, each line held to words `cb-guide.html`, `cb.js` or `lib.mjs` still say; **the slang**, from
Wikipedia's list in our words, refusing every phrase in `left_off` anywhere in the room; the quotations, ours checked
against the mirror word for word; and **the rack**: Dale Watson's Truckin' Sessions as whole albums, every song on
the back of its sleeve with its own button and its length here and on the record (MusicBrainz's), and Convoy. It
refuses verse-shaped values, Convoy's best-known line, a ranked rack, and a song whose length here is more than eight
seconds off the record's without saying what plays instead. It also writes the records into the liner notes.

`make-chimera-obscura.py` builds Chimera Obscura out of `data/chimera-obscura.json`, a camera obscura on the
street where a chimera is made out of two animals, the body from one and every other part from either, and
**writes the shelf into `chimera.js`, which draws every chimera on the street**, fitting each part to whatever
body it lands on. It works out every name the room suggests and refuses one that is a Randimals character or
carries a slur (which is why raccoon's end is *accoon* and otter plus raccoon is an otteraccoon), an animal
missing a part, the freak show's words, a quiz, a count, and a `chimera.js` or `chimera-obscura.js` that makes a
sound, fetches anywhere but `/cb/chimeras`, stores, or writes markup from a string. Chimeras kept in Profile are the CB's (`/cb/chimeras`, `/cb/chimeras/of`, `cleanChimera` in `lib.mjs`), and the tool refuses Forget me or deleting a username losing them. **Nothing in it calls an AI**:
an animal the shelf lacks is asked for in the suggestion box and drawn later. `tools/chimera.test.mjs` draws
every pair of animals with every part from either of the two.

`make-vital.py` builds Vital Plant Living out of `data/vital.json`, **where the pantry is Ryan's own**,
the list he cooks from at home, written down as he gave it. It **refuses a combo that brings in
anything the pantry does not keep**, and one that stands on none of the flavour bases off his list,
so the board cannot quietly serve something the kitchen has not got; **refuses an item with no look**,
because the failure is a thing somebody ticked that never appears in the drawing of their bowl;
refuses a pot on the shelf that is not in the pantry, and two pots drawn alike; holds
`make-club.py`'s pair of runtime rules for the stereo; and **refuses the word Ital anywhere on the
menu**, because the room was briefed under that name and renamed, Ryan's call, 2026-09-24: this
kitchen cooks with salt, MSG and processed food, and how Ital is kept is not ours to settle. It
also refuses authentic, exotic and ethnic, and the vocabulary of wellness and of counting, in the
room's own voice, with the negation window. **Its first refusal was a sentence of ours**: the
credits line listing what the tool refuses said "the vocabulary of … authenticity" with the
"refuses" too far back for the window, and the sentence was rewritten rather than excepted.
`vital.js` reads every item, shape and ink off the page and keeps no copy; the copy button puts a
plain-text ticket on the visitor's own clipboard and nothing is stored or sent.

`make-ballroom.py` builds the Scalable Feast Ballroom out of `data/ballroom.json`, Ryan's big comfortable ballroom on
the street, cozy and grand. It **draws the ceiling, the chandeliers, the height and the floor** (every canopy on the
floor drawn from the same list its card is written from) and writes both ends, the floor's words and two quotations
from our Biophilic Design page, checked against the mirror word for word when the mirror is here. It **refuses an end
with no canopy, two canopies alike, a canopy with nowhere to sit or nothing soft underfoot, the height out of order, a
guest list, a dress code, a ticket or a word for who sits out, a count, a page with no way straight down past the
height or back up, and any motion in §150 below MAX GLITTER**.

`make-champuru.py` builds Champuru out of `data/champuru.json`, Ryan's restaurant on the street: a table in the shade
of a lane at noon, lit by the sunlit wall across from it. It **draws the lane**, writes the name, Ryan's own words
(quoted as his and never swept), the menu, the kitchen's note and the house rules. **Every dish goes through Hey, Good
Cookin's `check_dish`** and every drink through Pekoe and Purrs' caffeine, both imported, so the allergen lines are
worked out from what is in each dish. It **refuses anything about what food does for a body** in the room's own words
(blood sugar, heart health, longevity, a cure, a diet named for what it treats), authentic, exotic and ethnic, sorting
eaters and a tally, with the negation window; refuses the kitchen's note losing the pork and SPAM that keep the menu
from passing for how Okinawa eats; and refuses a form, a script beyond the rack's and anything moving in §136. **The
screen in the doorway** is a month rack of every channel Ryan took to winnow, refilled by `tools/daily-champuru.sh`;
its titles are the channels' and are not swept, and the tool refuses the page without the sentence saying so.

`make-guild.py` refuses a job with no estimate of how long it takes &mdash; the street's oldest
promise arriving at a job board, where the cost is a walk rather than a runtime &mdash; refuses a
room it has no marker drawing for, which is `make-og.py`'s refusal for `make-og.py`'s reason,
refuses a room with no job in it at all, so a new room cannot ship without one, refuses an answer
the answer box would not accept, and **refuses the vocabulary of scoring**: a board is exactly the
shape of thing that grows a score, and a score beside a walking tour of a Disabled people's site
turns a wander into a workload. **The first thing it ever refused was a false positive** &mdash;
"a book it points at" is the verb &mdash; and the pattern was narrowed rather than given an
exception, which is the lesson `check-counts.py` learned by refusing "no two rooms alike" on its
own first run.
`check-quests.py` reads the published HTML and never the data file, because a checker that
re-derived the answer from the generator's own source would only be testing that Python is
deterministic. It is there for every moment *after* the generator runs, when a generated line in a
committed file gets edited by hand &mdash; the `frame-src` shape exactly. **It found a bug in
itself on its first run**: it sliced each marker at the next `</details>`, the markers' own hints
*are* `<details>`, and it reported eighteen missing escapes that were all present.

`check-print.py` and `check-gentle.py` stop if they cannot find a Chrome to render with, rather
than passing a claim they did not test.

Three tools need something *installed* — a Chrome or Chromium, which they all drive headless.
Point them elsewhere with `CHECK_PRINT_BROWSER=`, `MAKE_OG_BROWSER=` and `CHECK_GENTLE_BROWSER=`.

`check-print.py` renders a real PDF and checks both halves of the zine room's claim: one sheet,
and "in black and white", the latter by reading the inks out of the PDF against an allowlist.
Borders keep their own colour — the reset covers backgrounds, text and shadows — which is why
the two near-neutral border tints are on that list.

`make-og.py` renders each share card and reads the layout back out of the same run, so "it fits
in 1200×630" is measured rather than eyeballed once and assumed forever. A longer title is
enough to push a word off the edge, and the crop lands in somebody else's timeline.

## The share cards

A pasted link gets unfurled into a card, and for most people that card is the only part of the
street they ever see. **There is no card template.** There is one per room, and they
contradict each other exactly as `love.css` §5–§15 do — the street's collides six typefaces,
the zine's is a ransom note, the quantum room's is a mono face over interference fringes, The
Chappell's is gold neon under a rose window, the campground's is a routed park sign with a
stream along the foot and **no ambient layer at all**, because the field has none, the
arcade's is a marquee of bulbs over a pixel face with Esmx standing beside it, and the burrow's is
the only one made of **two grounds** — lamplit earth above, a band of lit plaster along the foot,
which is the inversion that room is built on; the plain
rooms get a quiet one. One template would
be the harmonising instinct arriving in the one asset nobody reviews, because nobody sees it in
the repo — and the subroom got a card of its own for the same reason, in the one place where
borrowing its parent's would have looked most defensible.

Each card is a scrap of markup on **the page's own body class with `love.css` attached**, so a
room's card cannot drift from the room, and the h1 is lifted from the page verbatim — which is
how the zine keeps its per-word ransom spans and the street keeps its two-part wordmark.

**Every card has alt text and the tool will not write an `og:image` without one.** Text baked
into an image is text nobody can hear, on a site that exists to say so.

## Serving it locally

```bash
npx -y serve . -l 8919
```

Or start it from `.claude/launch.json`, which is tracked here for the same reason it is in
every sibling repo. There is nothing to build here (the deploy cuts `love.css` into parts, one for
each page, `tools/split-css.mjs`, and `serve` shows the whole file); the only thing to install is a Chrome for
`check-print.py`.

**Building on the street from a fork of your own** starts with `tools/setup.sh`, which checks this
computer for everything the tools need and installs the CB's one library, and is written out step
by step in [`CONTRIBUTING.md`](CONTRIBUTING.md) and in [The Sandbox](https://stimpunks.world/sandbox.html#sbs-dig),
both from the same data: fork, Claude, a branch, `tools/check-all.sh`, a pull request. It also says
how to run the CB on your own computer, with passwords you make up.

**The CB does not run on that server.** `serve` serves files and nothing else, so `/cb/*`
answers 404 there and the radio says it has no signal. Everything the CB does is a handful of Netlify
Functions in `netlify/functions/`, and they run under `netlify dev` (after `npm install`) or on
the live site. They need two environment variables set in Netlify, never in this repository:
`CB_PASSWORD`, the shared password, and `CB_MOD_PASSWORD`, the base station's, each at least
eight characters. **A room's call needs two more**, from an API key made in the JaaS console
(8x8's Jitsi as a Service): `CB_JAAS_KID`, the key's id, which starts with our App ID and a
slash, and `CB_JAAS_KEY`, the private key's PEM. Without both, `/cb/call` answers that calls are
not switched on and the radio shows no call button. **Rotating the password is changing `CB_PASSWORD` and redeploying**: every
pass is an HMAC keyed by it, so the redeploy signs everybody off at once and there is nothing
else to clear. Nothing on the channel survives two weeks from when it was sent, whatever you do.
**The chalkboard on Plural Mural is the one exception, and it is public**: Helen Edgar's idea,
and Ryan's call on 2026-09-25 that anybody can read it and a note stays seven days. A pass is
needed to write. `privacy.html` has its own section on it, and every read asks search engines
not to keep it.
**The suggestion box in The Sandbox is public too, and keeps until it is taken down**: anybody signed
on drops in a suggestion, a feature request or a bug report with their handle on it, anybody reads
it, and a moderator answers with their own username on the reply. Whoever dropped one in, or any
moderator, takes it down.
**Four things on the CB are kept for good, and none of them holds anything about who** (Ryan,
2026-09-30): Pando Calrissian's tree, which is a number and the time of its last watering; the Fridge
of Sighs' finished sentences, with no names in them; Count Me In's stair, which is the step it is on
and the highest it has reached; and the list of every cat and dog ever adopted, which never says who
adopted them. The fridge and the stair each keep one scrambled mark of whoever went last, replaced by
the next. The tree's fence runs on the chalkboard's rules.
**Your pets are the one thing kept under a person**: every cat and dog you adopt, filed under a plain
hash of your folded handle so they follow you to any device, until you press Forget me under Account
on your radio. An unclaimed handle is not an account, and the radio says so; claim it under Account
with a password of your own and only that password reaches them. **That username is the only account on
the street**: no email, and moderators can find one by name, reset it, delete it or clear its
profile card, but never list them.

## Attribution

Text, markup and design are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), and
the code (`tools/`, `netlify/` and the scripts) is MIT from 2026-11-03, except the pictures and words
a script carries. The typefaces keep their own OFL or Apache 2.0 licences; the songs keep their own copyright and
**nothing musical is hosted here**. See `LICENSE` and `liner-notes.html`.
