#!/usr/bin/env bash
# Formal RD-Agent fin_factor runs (unified comparison), 36 loops per repeat, run one after another.
# Each entry: repeat, pool, and either "new" or a log dir to resume from its latest checkpoint.
# Before each run: kill leftover rdagent processes and qlib containers.
# Watchdog: stop on a new OOM kill, or log stale >45 min with no docker job.
# The queue stops at the first run that did not exit cleanly (watchdog, OOM, or non-zero exit code).
# Usage (from anywhere): handover/formal_queue.sh <queue_tag> [first_index]
# Python env: activates $RDAGENT_VENV (default ~/.venvs/rdagent) if it exists, otherwise uses the current env.
set -u
QTAG=$1; FIRST=${2:-1}
LOOPS=36
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1   # project root = parent of handover/
VENV=${RDAGENT_VENV:-$HOME/.venvs/rdagent}
[ -f "$VENV/bin/activate" ] && source "$VENV/bin/activate"
command -v rdagent >/dev/null || { echo "rdagent not found: activate the env or set RDAGENT_VENV"; exit 1; }
RUNS=(
  # Order (user, 2026-11-26): every pool once, then repeats.
  "r1 cn_csi300 log/2026-11-26_07-38-43-928263"
  "r1 cn_csi500 new"
  "r1 cn_csi1000 new"
  "r2 cn_csi300 new"
  "r2 cn_csi500 new"
  "r2 cn_csi1000 log/2026-11-28_10-05-13-449259"
  "r3 cn_csi300 log/2026-11-29_09-14-09-027535"
  "r3 cn_csi500 new"
  "r3 cn_csi1000 new"
)
OUT=log/formal_${QTAG}
mkdir -p "$OUT"
MAN=$OUT/manifest.tsv
[ -f "$MAN" ] || printf "idx\trepeat\tpool\tmode\tstart\tend\texit_reason\trdagent_exit\tlog_dir\tconsole_log\tcommit\tdirty\tcn_data_target\tdaily_pv\n" > "$MAN"

cleanup() {
  pkill -TERM -f "[b]in/rdagent fin_factor" 2>/dev/null; sleep 5
  pkill -KILL -f "[b]in/rdagent fin_factor" 2>/dev/null
  docker ps -q --filter ancestor=local_qlib:latest | xargs -r docker kill >/dev/null 2>&1
}

for i in $(seq "$FIRST" ${#RUNS[@]}); do
  read -r REP POOL SRC <<< "${RUNS[$((i-1))]}"
  TAG=${POOL#cn_}_${REP}
  LOG=$OUT/${i}_${TAG}.log
  MEM=$OUT/${i}_${TAG}_mem.tsv
  cleanup
  COMMIT=$(git rev-parse --short HEAD)
  DIRTY=$(git status --porcelain --untracked-files=no | wc -l)
  CNDATA=$(readlink ~/.qlib/qlib_data/cn_data)
  PV=$(sha256sum git_ignore_folder/factor_implementation_source_data/daily_pv.h5 | cut -c1-12)
  START=$(date "+%F %T")
  BEFORE=$(ls -d log/20* 2>/dev/null | grep -v formal_ | sort | tail -1)
  OOM0=$(dmesg 2>/dev/null | grep -c "Out of memory")
  if [ "$SRC" = new ]; then
    MODE=new; ARGS=(--loop-n "$LOOPS")
  else
    # --loop-n is the total: on resume the loop index restarts at 0 and finished loops also count against it
    LAST=$(ls "$SRC/__session__" | sort -n | tail -1)
    MODE="resume@loop$LAST"; ARGS=(--path "$SRC" --loop-n "$LOOPS")
  fi
  echo "[$START] run $i/${#RUNS[@]}: $REP $POOL $MODE -> $LOG"
  (
    set -a; source .env; source "rdagent/scenarios/qlib/market_profiles/$POOL.profile"; set +a
    exec rdagent fin_factor "${ARGS[@]}" --all-duration 24h
  ) > "$LOG" 2>&1 &
  PID=$!
  printf "time\tmem_used_MB\tmem_avail_MB\tswap_used_MB\tlog_age_s\tdocker_running\n" > "$MEM"
  REASON=finished
  while kill -0 $PID 2>/dev/null; do
    read -r _ _ used _ _ _ avail < <(free -m | awk '/^Mem:/')
    read -r _ _ sused _ < <(free -m | awk '/^Swap:/')
    age=$(( $(date +%s) - $(stat -c %Y "$LOG") ))
    dk=$(docker ps -q 2>/dev/null | wc -l)
    printf "%s\t%s\t%s\t%s\t%s\t%s\n" "$(date +%H:%M:%S)" "$used" "$avail" "$sused" "$age" "$dk" >> "$MEM"
    if [ "$(dmesg 2>/dev/null | grep -c "Out of memory")" -gt "$OOM0" ]; then REASON="oom-kill"; break; fi
    if [ "$age" -gt 2700 ] && [ "$dk" -eq 0 ]; then REASON="log-stale-45min"; break; fi
    cfree=$(df -BG --output=avail /mnt/c 2>/dev/null | tail -1 | tr -dc 0-9); if [ -n "$cfree" ] && [ "$cfree" -lt 20 ]; then REASON="disk-low-C-${cfree}G"; break; fi
    sleep 30
  done
  if kill -0 $PID 2>/dev/null; then
    echo "  WATCHDOG STOP: $REASON"
    pkill -TERM -P $PID; kill -TERM $PID; sleep 15
  fi
  wait $PID; RC=$?
  if [ "$REASON" = finished ]; then
    if [ "$(dmesg 2>/dev/null | grep -c "Out of memory")" -gt "$OOM0" ]; then REASON="oom-kill"
    elif [ "$RC" -ne 0 ]; then REASON="exit-code-$RC"; fi
  fi
  cleanup
  if [ "$SRC" = new ]; then
    LOGDIR=$(ls -d log/20* 2>/dev/null | grep -v formal_ | sort | tail -1); [ "$LOGDIR" = "$BEFORE" ] && LOGDIR="-"
  else
    LOGDIR=$SRC
  fi
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n" "$i" "$REP" "$POOL" "$MODE" "$START" "$(date "+%F %T")" "$REASON" "$RC" "$LOGDIR" "$LOG" "$COMMIT" "$DIRTY" "$CNDATA" "$PV" >> "$MAN"
  echo "  done: reason=$REASON rc=$RC log_dir=$LOGDIR"
  if [ "$REASON" != finished ]; then echo "Queue stopped after run $i"; exit 2; fi
done
echo "Queue complete $(date "+%F %T")"
