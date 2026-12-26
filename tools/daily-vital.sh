#!/usr/bin/env bash
#
# Refill the telly in Vital Plant Living with the last month of the cooks'
# videos and put it on the live site. tools/daily-scoop.sh's twin, and a twin
# rather than a third half of that script on purpose: a cook's channel failing
# to answer must not leave The Doom Scoop unfilled or The Feed unset, and the
# other way round. Each timer's refusal stays its own.
#
# WHAT IT DOES, in order, stopping at the first refusal:
#   1. refuses unless the tree is on main and the files it owns are clean
#   2. pull-vital-rack.py   — reads both of every cook's feeds and each new
#                             video's watch page (the only step that needs network)
#   3. make-vital.py --rack — redraws the telly and nothing else on the page
#   4. the fast offline checkers, as a gate on committing a broken page
#   5. commits ONLY its own paths, and pushes
#
# IT COMMITS ITS OWN PATHS AND NOTHING ELSE, for daily-arrivals.sh's reason: a
# timer that commits whatever happens to be dirty will one day catch an
# interactive session's half-finished work and land it under a message that
# says nothing. If anything else is dirty this says so and leaves it alone.
# now-playing.html is NOT one of them: the poster reads Vital Plant Living's
# stereo, which comes before the telly and does not move in the morning.
#
# A PUSH FAILURE IS NOT FATAL. The commit stays local and the next run or the
# next session pushes it. Never rebased, never retried.
#
# EXIT CODES:  0 committed, or a clean no-op   2 a guard refused, nothing written
#              1 an error
#
set -uo pipefail

REPO="/Users/ryan/Documents/GitHub/Stimpunks-Love"
OWNED=("data/vital-rack.json" "vital-plant-living.html")
cd "$REPO" || { echo "error: cannot cd to $REPO"; exit 1; }

refuse() { echo "REFUSED: $*"; exit 2; }

# ── 1. Is it safe to write here at all? ──────────────────────────────────────
branch="$(git rev-parse --abbrev-ref HEAD)"
[ "$branch" = "main" ] || refuse "on branch '$branch', not main. Nothing written."

dirty_owned="$(git status --porcelain -- "${OWNED[@]}")"
[ -z "$dirty_owned" ] || refuse $'the telly'"'"$'s own files are already modified — a session is\n         mid-edit on them. Nothing written.\n'"$dirty_owned"

# Catch up with GitHub by fast-forward only, so a commit made elsewhere cannot
# strand this run's push. See tools/ff-main.sh.
. "$REPO/tools/ff-main.sh"
# From here on, a run that fails puts its own files back. See tools/put-back.sh.
. "$REPO/tools/put-back.sh"

# ── 2 & 3. Read the feeds, refill the telly ──────────────────────────────────
# pull-vital-rack.py reads EVERY feed before it writes anything, so a refusal
# part-way leaves yesterday's telly standing rather than half-filling it.
python3 tools/pull-vital-rack.py || refuse "a feed did not answer, or answered with something this does not parse.
         Yesterday's telly is still standing. See the output above."
python3 tools/make-vital.py --rack || refuse "the telly would not fill from what was read."

# ── 4. The gate ──────────────────────────────────────────────────────────────
# Fast, offline, and every one of them reads the published HTML. The ones that
# need a browser are not here, for daily-arrivals.sh's reason.
for check in check-ids check-classes check-counts check-headings check-contrast; do
  python3 "tools/$check.py" >/dev/null 2>&1 || refuse "tools/$check.py failed after the telly was filled.
         The unpublished telly is put back and kept in .cache/daily-failed/.
         Apply that patch and run the check by hand to see what it says."
done

# ── 5. Commit and push, or say plainly that nothing changed ──────────────────
if [ -z "$(git status --porcelain -- "${OWNED[@]}")" ]; then
  echo "no change: every feed read the same videos it had. Nothing committed."
  exit 0
fi

rows="$(python3 - <<'PY'
import json
d = json.load(open("data/vital-rack.json"))
live = [v for v in d["telly"] if v["state"] in ("screen", "door")]
print(f"{len(live)} videos on the telly from {len(d['sources'])} cooks, filled {d['set']}")
PY
)"

# THE SUBJECT IS FIXED AND MACHINE-SHAPED ON PURPOSE, daily-arrivals.sh's
# reason: the Knowledge System's update-logs-daily writes Ryan's changelog out of
# this repository's commits and skips the subjects its AUTOMATED pattern names.
# That pattern names this one too, or a telly refill lands in the changelog
# every morning. Change it only together with that pattern.
git add -- "${OWNED[@]}"
git commit --quiet -m "daily vital telly refill" -m "$rows

Written by tools/daily-vital.sh on a timer. Nothing here is a decision: the
telly is a snapshot of the cooks' own feeds and this is the snapshot being
retaken. See vital-plant-living.html and DECISIONS.md." \
  || { echo "error: commit failed"; exit 1; }

echo "committed: $rows"

if git push --quiet 2>/dev/null; then
  echo "pushed. The live telly is this morning's."
else
  echo "push FAILED — the commit is saved locally and the live telly is still yesterday's."
  echo "Not retried and not rebased; a session should look at it."
fi

stray="$(git status --porcelain | grep -v -F -e "data/vital-rack.json" -e "vital-plant-living.html" | wc -l | tr -d ' ')"
[ "$stray" != "0" ] && echo "note: $stray path(s) dirty outside this script's scope, left untouched."

exit 0
