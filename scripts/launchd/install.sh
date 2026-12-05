#!/bin/sh
# Installs (or reinstalls) the launchd agent that runs the toplo.bg
# collector every 15 minutes while the Mac is awake. The plist is a
# template, so the repo path is filled in here for each machine.
set -e
LABEL=bg.fmi.heating-twin.collect
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$HERE/../.." && pwd)"
DST="$HOME/Library/LaunchAgents/$LABEL.plist"
mkdir -p "$REPO_DIR/data/logs"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
sed "s#__REPO_DIR__#$REPO_DIR#g" "$HERE/$LABEL.plist" > "$DST"
launchctl bootstrap "gui/$(id -u)" "$DST"
echo "installed $LABEL"
