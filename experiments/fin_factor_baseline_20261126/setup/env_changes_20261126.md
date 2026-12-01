# Environment changes before formal_20261126

- libgomp1 16-20260322-1ubuntu1 installed in WSL Ubuntu (apt). Host lightgbm 4.6.0 now imports.
  Previously missing: host-side factor code using LightGBM failed with
  "libgomp.so.1: cannot open shared object file". Not recorded in the original handover
  whether the original machine had it.
- .wslconfig: memory=20GB, swap=48GB (was 16GB/16GB; run formal_20261125 r1 was OOM-killed).
- Unchanged: Docker image local_qlib:latest sha256:7ddc4342b428..., repo HEAD, .env,
  host venv packages, qlib data (per-file sha256 verified UNCHANGED 2026-11-26 15:3x),
  handover SHA256SUMS all OK.
- Run order changed (user, 2026-11-26): r1 csi300/csi500/csi1000, then r2, then r3 (9 runs).
  Original 6-run script kept as handover/formal_queue.orig6.sh. Queue tag 20261126 restarted;
  the 3-minute partial start is in log/formal_20261126_aborted (discarded).
- 2026-11-26 16:02 run 1 (CSI300 r1) OOM again: generated factor PV_CORR20_Z used
  groupby('instrument').rolling(20).corr(ungrouped volume), which aligns every stock with the whole
  volume column (>68GB). Kernel killed the factor process; systemd then stopped the whole tmux scope.
- Fix (user approved): FACTOR_CoSTEER_PYTHON_BIN=handover/python_memcap.sh (ulimit -v 16GiB). Tested:
  PV_CORR20_Z now fails with MemoryError at ~14.5GB in 35s; normal factor unaffected (1.2GB, 7s).
- Run 1 resumed from checkpoint log/2026-11-26_07-38-43-928263 (user decision; OOM = environment cause). Entry 1 in
  formal_queue.sh now points to that dir; part-1 console log kept as 1_csi300_r1_part1_oom.log.
- 2026-11-29 00:14 run 6 (CSI1000 r2) OOM at loop 30 running step. Cause: deduplicate_new_factors uses
  pandarallel parallel_apply; pandarallel.initialize() defaulted to one forked worker per core (20 here),
  each holding a copy of SOTA+new factor frames (21 rdagent children, ~5GB+ each). Reproduced 2026-11-29.
- Fix (user approved): factor_runner.py pandarallel.initialize(nb_workers=4, verbose=1). Same correlation
  values, only fewer workers. Code is now dirty vs HEAD (manifest 'dirty' column shows it from run 6 on).
- Run 6 resumed from checkpoint log/2026-11-28_10-05-13-449259 (loop 30). Part-1 log: 6_csi1000_r2_part1_oom.log; diagnostic attempt
  in log/formal_20261126/diag_20261129 (discarded).

## 2026-11-30 C: disk full -> WSL stopped; cleanup (user-approved options A + B)
- 2026-11-30 02:03: C: filled up (ext4.vhdx had grown to 202 GB, swap.vhdx 51 GB, both on C:). WSL went down and reported WSL_E_DISK_CORRUPTED. After `wsl --shutdown` freed the swap file, Ubuntu booted normally (ext4 journal recovery complete).
  Run 6 csi1000 r2 had already finished; run 7 csi300 r3 stopped while running loop 26 (log/2026-11-29_09-14-09-027535; no manifest row).
- Cause: git_ignore_folder/RD-Agent_workspace had grown to 151 GB (combined_factors_df.parquet 107 GB + factor result.h5 41 GB).
- Deleted (A): log/formal_20261125(+.queue.out), log/2026-11-25_08-14-05-646240, log/2026-11-25_06-12-12-354027, log/formal_20261126_aborted,
  log/2026-11-26_07-34-55-525210, log/2026-11-29_09-00-56-205198, log/formal_20261126/diag_20261129, log/formal_20261126/junk_failed_resume;
  524 workspace dirs not referenced by any formal-run loop's final result (~24.7 GB).
- Deleted (B): 836 *.parquet / *.h5 regular files (104 GB) in 656 workspaces of rejected loops (code, configs, mlruns, qlib_res.csv kept).
- Kept intact: all 7 formal run log dirs, console logs, manifest, mem tsv, OOM part1 logs; 355 workspaces used by accepted/SOTA experiments; 22 workspaces touched by run 7's last loop.
- After: ext4 usage 201 GB -> 73 GB. Trajectory analysis: handover/agent_trajectory_analysis_20261130.md (Windows copy E:\yifei\RD-Agent\handover).
## 2026-11-30 resume after disk cleanup
- ext4.vhdx compacted with diskpart (202 GB -> 74.6 GB; C: free 51 -> 178 GB). .wslconfig: swapfile=F:\\wsl\\swap.vhdx.
- Backup before compaction: F:\rdagent_backup_20261130\rdagent_logs_handover.tar (log, handover, .env).
- Verified after restart: qlib data per-file sha256 UNCHANGED, handover SHA256SUMS OK, image 7ddc4342b428, HEAD 9ee255c (+ factor_runner nb_workers=4).
- formal_queue.sh: entry 7 -> resume log/2026-11-29_09-14-09-027535; watchdog now also stops when C: has < 20 GB free (reason disk-low-C-*).
  Previous version kept as handover/formal_queue.before_diskguard.sh. Run 7 part-1 console log kept as 7_csi300_r3_part1_diskfull.log.
