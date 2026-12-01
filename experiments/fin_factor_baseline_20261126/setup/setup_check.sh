#!/usr/bin/env bash
# Install the handover data and check the environment before the formal runs.
# Run from anywhere after extracting the archive into the project root: bash handover/setup_check.sh
# Changes it makes: extracts qlib data into ~/.qlib/qlib_data/cn_data_20261025 and points ~/.qlib/qlib_data/cn_data to it.
# Everything else is read-only checks. Exit code 0 = all checks passed.
set -u
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
ROOT=$(pwd)
FAIL=0
ok()   { echo "  [OK]   $*"; }
bad()  { echo "  [FAIL] $*"; FAIL=1; }
warn() { echo "  [WARN] $*"; }

echo "Project root: $ROOT"

echo "1. Archive checksums"
if sha256sum --quiet -c handover/SHA256SUMS; then ok "all files match"; else bad "checksum mismatch: copy the archive again"; fi

echo "2. Code version"
if git rev-parse --git-dir >/dev/null 2>&1; then
  BR=$(git rev-parse --abbrev-ref HEAD)
  if git merge-base --is-ancestor 9ee255c6 HEAD 2>/dev/null; then ok "branch $BR at $(git rev-parse --short HEAD) (contains 9ee255c6)"
  else bad "HEAD does not contain commit 9ee255c6: git checkout repro/wsl-qlib-reproduction"; fi
  [ "$(git status --porcelain --untracked-files=no | wc -l)" -eq 0 ] && ok "no uncommitted changes" || warn "tracked files modified"
else
  bad "not a git checkout: extract the archive into the cloned repository root"
fi

echo "3. qlib data"
QD=$HOME/.qlib/qlib_data
mkdir -p "$QD"
if [ ! -d "$QD/cn_data_20261025" ]; then
  echo "  extracting qlib data (851 MB) ..."
  tar -xf handover/qlib_cn_data_20261025.tar -C "$QD" && ok "extracted to $QD/cn_data_20261025" || bad "extract failed"
fi
if [ -L "$QD/cn_data" ] || [ ! -e "$QD/cn_data" ]; then
  ln -sfn cn_data_20261025 "$QD/cn_data"
  ok "cn_data -> $(readlink "$QD/cn_data")"
else
  bad "$QD/cn_data exists and is not a symlink; move it away and rerun"
fi
grep -q 0a2974da97b4 "$QD/cn_data_20261025/qlib_bin.manifest.json" 2>/dev/null && ok "manifest sha256 0a2974da97b4..." || bad "qlib manifest missing or different"
CAL=$(tail -1 "$QD/cn_data/calendars/day.txt" 2>/dev/null)
[ "$CAL" = "2026-10-23" ] && ok "calendar ends $CAL" || bad "calendar ends '$CAL' (expected 2026-10-23)"

echo "4. Factor source data and .env"
for f in git_ignore_folder/factor_implementation_source_data/daily_pv.h5 git_ignore_folder/factor_implementation_source_data_debug/daily_pv.h5 .env; do
  [ -s "$f" ] && ok "$f" || bad "$f missing"
done
if [ -s .env ]; then
  for k in DEEPSEEK_API_KEY LITELLM_PROXY_API_KEY CHAT_MODEL EMBEDDING_MODEL; do
    grep -qE "^$k=.+" .env && ok ".env has $k" || bad ".env missing $k"
  done
  grep -q "^QLIB_DOCKER_BUILD_FROM_DOCKERFILE=true" .env && ok "Docker image will be built from the repo Dockerfile" || warn "QLIB_DOCKER_BUILD_FROM_DOCKERFILE is not true: local_qlib:latest must already exist"
fi

echo "5. Python environment"
VENV=${RDAGENT_VENV:-$HOME/.venvs/rdagent}
[ -f "$VENV/bin/activate" ] && source "$VENV/bin/activate"
if command -v rdagent >/dev/null; then
  ok "rdagent: $(command -v rdagent)"
  PYV=$(python -c 'import platform; print(platform.python_version())')
  [[ $PYV == 3.10.* ]] && ok "python $PYV" || warn "python $PYV (original machine: 3.10.12)"
  # run from / so the checkout in the current directory does not shadow the installed package
  RDP=$(cd / && python -c "import rdagent; print(list(rdagent.__path__)[0])" 2>/dev/null)
  [[ $RDP == "$ROOT"/* ]] && ok "rdagent installed from this checkout" || bad "rdagent package comes from '$RDP', not this checkout: pip install -e ."
  pip freeze 2>/dev/null | grep -v -e "^-e " -e " @ " | sort > /tmp/freeze_now.txt
  grep -v -e "^-e " -e " @ " handover/requirements-freeze.txt | sort > /tmp/freeze_orig.txt
  for pkg in numpy pandas pyarrow litellm lightgbm tables scipy scikit-learn; do
    a=$(grep -i "^$pkg==" /tmp/freeze_orig.txt); b=$(grep -i "^$pkg==" /tmp/freeze_now.txt)
    [ "$a" = "$b" ] && ok "$a" || warn "$pkg: original '$a', here '$b'"
  done
  N=$(comm -3 /tmp/freeze_orig.txt /tmp/freeze_now.txt | wc -l)
  [ "$N" -eq 0 ] && ok "all package versions match" || warn "$N package lines differ (comm -3 /tmp/freeze_orig.txt /tmp/freeze_now.txt)"
else
  bad "rdagent not found: create the venv (see handover/README.zh-CN.md) or set RDAGENT_VENV"
fi

echo "6. Docker"
if docker info >/dev/null 2>&1; then
  ok "docker reachable without sudo"
  docker image inspect local_qlib:latest >/dev/null 2>&1 && ok "image local_qlib:latest present" || warn "image local_qlib:latest not built yet (first run builds it, 10-30 min)"
else
  bad "docker not reachable (Docker Desktop WSL integration / docker group)"
fi

echo "7. Memory"
read -r _ MT _ < <(free -m | awk '/^Mem:/')
read -r _ ST _ < <(free -m | awk '/^Swap:/')
TOT=$((MT + ST))
echo "  RAM ${MT} MB + swap ${ST} MB = ${TOT} MB (one run peaked at ~17 GB RAM+swap on the old machine)"
[ "$TOT" -ge 20000 ] && ok "enough for one run at a time" || warn "below 20 GB: risk of OOM kill"

echo
if [ "$FAIL" -eq 0 ]; then echo "ALL CHECKS PASSED. Start: tmux new -s rdformal 'handover/formal_queue.sh <tag>'"
else echo "SOME CHECKS FAILED (see [FAIL] above)"; fi
exit $FAIL
