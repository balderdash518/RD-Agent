#!/usr/bin/env bash
# Run the formal queue inside a daily time window, then stop the running rdagent (it can resume from its checkpoint later).
# Usage: handover/night.sh <start HH:MM> <stop HH:MM> <queue_tag>
set -u
HERE=$(dirname "$(readlink -f "$0")")
cd "$HERE/.." || exit 1
QTAG=$3
OUT=log/formal_${QTAG}
mkdir -p "$OUT"
now=$(date +%s)
start=$(date -d "$1" +%s); [ "$start" -lt "$now" ] && start=$((start + 86400))
stop=$(date -d "$2" +%s); while [ "$stop" -le "$start" ]; do stop=$((stop + 86400)); done
echo "[$(date "+%F %T")] waiting; start $(date -d @"$start" "+%F %T"), stop $(date -d @"$stop" "+%F %T")" >> "$OUT/queue.out"
sleep $((start - now))
(
  sleep $((stop - $(date +%s)))
  echo "[$(date "+%F %T")] scheduled stop" >> "$OUT/queue.out"
  pkill -TERM -f "[b]in/rdagent fin_factor"
) &
STOPPER=$!
"$HERE/formal_queue.sh" "$QTAG" >> "$OUT/queue.out" 2>&1
kill "$STOPPER" 2>/dev/null
echo "[$(date "+%F %T")] window closed" >> "$OUT/queue.out"
