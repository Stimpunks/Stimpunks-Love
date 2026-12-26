# Sourced by every tools/daily-*.sh, straight after ff-main.sh. Not run on its own.
#
# WHY: on 2026-12-20 the arrivals run drew The Feed's board and then stopped
# before it committed. Its half-finished files stayed in the working tree, and
# every morning after that the script refused to start, correctly, because its
# own files were modified. The Feed and The Source stood still for a week over
# one bad morning, and several of these scripts share now-playing.html, so one
# of them stopping could have stopped the others.
#
# WHAT IT DOES: if the run ends any way but well (a refusal, an error, a signal),
# the files it OWNS go back to the last commit, so tomorrow's run can try again.
# Only OWNED, never anything else in the tree.
#
# WHY THAT IS SAFE: it is sourced only after the script has checked that OWNED
# is clean, so what is thrown away is this run's. A refusal BEFORE that point (a
# session mid-edit on them) never reaches here, and must not: do not move the
# line that sources this above the dirty_owned check. A session could still save
# one of these files while the run is going, so what is put back is kept first,
# as a patch in .cache/daily-failed/ (gitignored, the latest one per script),
# which is also where to look for what a failed run had drawn.
#
# It cannot catch a kill -9 or the Mac losing power.

_put_back() {
  local status=$?
  trap - EXIT
  [ "$status" -eq 0 ] && exit 0
  if [ -n "$(git status --porcelain -- "${OWNED[@]}")" ]; then
    local kept=".cache/daily-failed/$(basename "$0" .sh).patch"
    if mkdir -p .cache/daily-failed && git diff --binary HEAD -- "${OWNED[@]}" > "$kept" \
       && git restore --source=HEAD --staged --worktree -- "${OWNED[@]}"; then
      echo "put back: this run's own files are as they were, so the next run can start."
      echo "          What it had drawn is in $kept."
    else
      echo "WARNING: could not put this run's own files back. The next run will refuse until a session does."
    fi
  fi
  exit "$status"
}
trap _put_back EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM
