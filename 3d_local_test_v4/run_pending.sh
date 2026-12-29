#!/usr/bin/env bash
# Build/resume every pending asset (v4_pending.py is resumable); relaunch up to 6 times if
# Blender stops before printing "[pending] ALL DONE" in this run.
cd "$(dirname "$0")"
LOG="../3D a valider/_sources/build.log"
mkdir -p "$(dirname "$LOG")"
[ -f "$LOG" ] || : > "$LOG"
START=$(wc -l < "$LOG")
echo "=== pending build start $(date +%H:%M:%S)" >> "$LOG"
for attempt in 1 2 3 4 5 6; do
  ./bl45.sh -b --factory-startup -P v4_pending.py -- all >> "$LOG" 2>&1
  if tail -n +$((START + 1)) "$LOG" | grep -q "\[pending\] ALL DONE"; then break; fi
  echo "=== relaunch attempt $attempt $(date +%H:%M:%S)" >> "$LOG"
done
echo "PENDING_RUNNER_DONE $(date +%H:%M:%S)" >> "$LOG"
