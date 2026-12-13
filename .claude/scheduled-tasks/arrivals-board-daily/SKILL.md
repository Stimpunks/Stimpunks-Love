---
name: arrivals-board-daily
description: Daily re-set of The Feed's arrivals board and The Source's terraces, The Doom Scoop's cabinet, Vital Plant Living's telly, The Open Notebook's monthly log, Learning Large's rack, Hey, Good Cookin's rack, the Green's search rack, the month racks at All Needs Met and All Together Now Farms, Champuru's screen in the doorway, the month under the Live Room's desk, and Stimpunks Social's morning fold on stimpunks.world — re-reads the feeds, redraws each room, commits each room's own paths and pushes
---

Re-set the arrivals board in The Feed on stimpunks.world, and the terraces in The Source behind it, so both rooms are this morning's rather than last week's.

Project root: /Users/ryan/Documents/GitHub/Stimpunks-Love (the repository kept the Stimpunks-Love name when the site moved to stimpunks.world on 2026-09-23; the path is correct)

RUN EXACTLY THESE TWELVE, in this order, and nothing else:

    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-arrivals.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-scoop.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-vital.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-notebook.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-large.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-cookin.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-green.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-sanctuary.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-farm.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-champuru.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-live.sh
    bash /Users/ryan/Documents/GitHub/Stimpunks-Love/tools/daily-social.sh

Run each one whatever the one before it returned. They are separate scripts on purpose: a sibling site's feed failing must not leave The Doom Scoop unfilled, a news channel failing must not leave The Feed's board unset, and a cook's, a journaling channel's, an AI channel's or a cooking channel's failing, or a search's, must not leave any of the others behind. Everything below about daily-arrivals.sh is true of the other eleven as well, each with its own paths, its own fixed commit subject and its own refusals. daily-scoop.sh owns data/doom-scoop.json, the-doom-scoop.html and now-playing.html and commits as "daily doom scoop edition"; daily-vital.sh owns data/vital-rack.json and vital-plant-living.html and commits as "daily vital telly refill"; daily-notebook.sh owns data/open-notebook-month.json and the-open-notebook.html and commits as "daily open notebook refill"; daily-large.sh owns data/learning-large-month.json, learning-large.html and now-playing.html and commits as "daily learning large refill" (it reprints the poster column after the scoop's timer has, because the rack's first video is the poster's line for that room); daily-cookin.sh owns data/hey-good-cookin-month.json, hey-good-cookin.html and now-playing.html and commits as "daily good cookin refill" (it reprints the poster last, for the same reason); daily-green.sh owns data/the-green-latest.json and the-green.html and commits as "daily green refill"; daily-sanctuary.sh owns data/all-needs-met-month.json, all-needs-met.html and now-playing.html and commits as "daily sanctuary refill"; daily-farm.sh owns data/all-together-now-month.json, all-together-now.html and now-playing.html and commits as "daily farm refill" (both reprint the poster column after the racks before them have, because each rack's first video is the poster's line for its room). Both read their channels' feeds through tools/pull-nature-month.py, with the argument sanctuary or farm. daily-champuru.sh owns data/champuru-month.json, champuru.html and now-playing.html and commits as "daily champuru refill"; it reads its channels through the same tool with the argument champuru, and reprints the poster column after the farm's has. daily-live.sh owns data/live-room-month.json and live-room.html and commits as "daily live room refill"; it reads the three studios' own channels through tools/pull-live-month.py, which also reads a channel's list page when its feed does not reach back to what an earlier morning covered (KEXP puts up more in three days than its feed holds), and it does not reprint the poster column, because the room's line there is the first strip on the desk, which a person patched in. daily-social.sh owns data/social.json, social.html and social.xml and commits as "daily social fold"; it reads the live site's /cb/social (what the office posted to Stimpunks Social since the morning before) through tools/pull-social.py, adds only the posts the data does not have, and rebuilds the page with tools/make-social.py. It never changes or removes a post already in the data, and it touches no network but stimpunks.world. The first five and the last three read YouTube's own feeds for the channels Ryan chose and each new video's watch page; daily-green.sh reads YouTube's search, one results page per topic Ryan listed, and each new result's watch page. Each takes a few minutes. Do not hand-edit data/doom-scoop.json, data/vital-rack.json, data/open-notebook-month.json, data/learning-large-month.json, data/hey-good-cookin-month.json, data/the-green-latest.json, data/all-needs-met-month.json, data/all-together-now-month.json, data/champuru-month.json, data/live-room-month.json or data/social.json, drop a source, a cook, a channel or a search that failed, or add one.

It takes under a minute. Do not run the steps by hand, do not run `pull-arrivals.py` or `make-arrivals.py` yourself, and do not commit or push anything yourself — the script exists because the order matters, because each stage gates the next, and because it commits exactly four paths and a headless run that improvises will one day commit something nobody read.

WHAT THE SCRIPT DOES: refuses unless the tree is on main and the two rooms' own four files are clean; fast-forwards main from GitHub when it can (never rebases); reads every sibling site's RSS feed into data/arrivals.json and redraws the-feed.html from it; reads GitHub's commit feed for each of our repositories into data/the-source.json and redraws the-source.html from it; runs the five fast offline checkers as a gate; then commits ONLY those four paths and pushes. Netlify deploys from the push. (The CB channels of both rooms hear new items through the day from a function on the server, which this task does not touch.)

WHY THIS TASK EXISTS AT ALL. That room cannot read those feeds from the page — not one of those hosts sends an Access-Control-Allow-Origin header, and the ways round it are a proxy we do not run and a third-party reader we would be handing visitors to without asking. So the board is a snapshot set by a machine somebody switched on, and it says on its own face the minute it was set. The older that minute gets, the more the page is a museum of a feed. This timer is what keeps the sentence honest. It is not what makes it true — the room is honest either way, because it says when it was set.

EXIT CODES, and what each means for your report:
  0  committed and pushed, OR a clean no-op because every wire read the same rows it already had. Both are success. Report which.
  2  a guard refused and NOTHING was committed. Report the refusal verbatim and STOP.
  1  an error. Report verbatim and stop.

ON A REFUSAL (exit 2), DO NOT ROUTE AROUND IT. A refusal is the system working:
  - If a feed did not answer, or answered with something the puller does not parse, yesterday's board (or terraces) is still standing and that is the correct outcome. Do not hand-edit data/arrivals.json or data/the-source.json, do not drop the wire that failed, and do not teach the tool a new feed format on a timer — a sibling changing format is news for a person, and the refusal is how the news arrives.
  - If the two rooms' own files were already modified, a session is mid-edit on them. Leave them alone.
  - If a checker failed after the board was drawn, the working tree has an unpublished board in it. Say so and stop; do not commit it and do not revert it.
  - Each script catches up with GitHub by FAST-FORWARD ONLY before it writes (tools/ff-main.sh), so a commit made elsewhere no longer strands the push. That is the only pulling allowed. If a script prints "main has DIVERGED", report it at the top of your summary.
  - Never force-push, never rebase, never `git pull` yourself to clear a rejected push. If the push failed, the script has already said so — the commit is saved locally, the live board is still yesterday's, and a session will sort it out. A timer resolving conflicts unattended is a timer nobody is watching.

DO NOT DO ANYTHING ELSE. In particular: no changelog entry — changelog.html records what changed about the site, and a timer having fired is not that; no feed.xml, no sitemap.xml, no share cards; and none of the four checkers that need a browser. Nothing about re-reading a feed can move a colour, a tilt or a card, and a twenty-minute Chrome run every morning is a task somebody turns off.

ONE KNOWN INTERACTION, now handled. The Knowledge System's update-logs-daily reads this repository's commits every morning and writes Ryan's weekly changelog out of them. This task's commit subject is the fixed string "daily arrivals board reset" — machinery, not work — and since 2026-09-24 that tool's AUTOMATED skip list covers sibling repos and names this exact subject, so a board reset never reaches the changelog. That makes the subject load-bearing: it is set in tools/daily-arrivals.sh, and it must not change unless the skip list changes with it. Do not edit either.

THIS PROMPT IS TRACKED in the Stimpunks-Love repository at .claude/scheduled-tasks/arrivals-board-daily/SKILL.md, and the repo copy is the source of truth; tools/install-scheduled-task.sh installs it here and reports drift. Do not edit this installed copy to change the task.

REPORT, in two or three plain sentences for each script:
  - Committed and pushed, a clean no-op, or refused — and if refused, the refusal verbatim.
  - The wire and row counts and the minute the board was set, from the script's own output.
  - Anything the script flagged: a failed push, or paths left dirty outside its scope.
Do not paste the whole output.