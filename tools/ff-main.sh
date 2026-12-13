# Sourced by every tools/daily-*.sh, straight after its own safety check and
# before it reads a single feed. Not run on its own.
#
# WHY: between 2026-11-24 and 2026-12-11 every morning's refills committed and
# then failed to push, because commits had landed on GitHub from somewhere else
# and nothing here ever pulled. By the time a session noticed, main was 110
# commits ahead and stimpunks.world had not changed in over two weeks. Each run
# reported the failure correctly; nobody was reading.
#
# WHAT IT DOES: a FAST-FORWARD ONLY catch-up. A fast-forward cannot conflict and
# cannot rewrite history, so it is safe with nobody watching. It is the same
# rule as the Knowledge System's pull-garden-daily. It never rebases, never
# merges, never force-pushes. If main has diverged (local commits AND new
# upstream ones), it says so loudly and leaves it for a person, as before.
# The scripts run one after another, so the first one does the catching up and
# the other eleven find nothing to do.

if ! git fetch --quiet origin main 2>/dev/null; then
  echo "note: could not fetch from GitHub; carrying on from the local copy."
else
  _ahead="$(git rev-list --count origin/main..HEAD)"
  _behind="$(git rev-list --count HEAD..origin/main)"
  if [ "$_behind" -gt 0 ] && [ "$_ahead" -eq 0 ]; then
    if git merge --ff-only --quiet origin/main 2>/dev/null; then
      echo "fast-forwarded $_behind commit(s) from GitHub before writing."
    else
      echo "WARNING: could not fast-forward $_behind commit(s) from GitHub (a local edit is in the way)."
      echo "         Carrying on; this run's push will fail. A session should look at it."
    fi
  elif [ "$_behind" -gt 0 ]; then
    echo "WARNING: main has DIVERGED from GitHub: $_ahead local commit(s), $_behind upstream."
    echo "         Not rebased. This run's push will fail. A session should reconcile it."
  fi
  unset _ahead _behind
fi
