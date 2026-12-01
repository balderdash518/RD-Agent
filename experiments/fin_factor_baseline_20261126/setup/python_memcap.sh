#!/usr/bin/env bash
# Factor-code interpreter with a per-process memory cap (user decision 2026-11-26).
# A runaway factor (e.g. groupby().rolling().corr(ungrouped_series)) then fails with MemoryError
# inside Python, like a timeout, instead of triggering the kernel OOM killer, which makes
# systemd stop the whole tmux scope (queue + watchdog + rdagent).
ulimit -v 16777216   # 16 GiB virtual memory, in KiB
exec "$HOME/.venvs/rdagent/bin/python" "$@"
