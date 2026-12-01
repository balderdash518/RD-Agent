# RD-Agent 统一对比实验：换机交接包（2026-11-24）

用途：在新电脑上从头跑 RD-Agent R&D-Factor 基线（CSI300 / CSI500 各 3 次，每次 36 轮）。
实验设定见仓库 `RUN_GUIDE.zh-CN.md` 的"统一对比实验设定"。

## 包里有什么

解压到**项目根目录**（`git clone` 出来的 `RD-Agent` 文件夹）后：

| 路径（相对项目根目录） | 内容 |
|---|---|
| `.env` | 实验参数和 API key（**含密钥，不要提交到 Git**）。与原机器相比只改了一行：`QLIB_DOCKER_BUILD_FROM_DOCKERFILE=true`，让新机器自动构建 Docker 镜像 |
| `git_ignore_folder/factor_implementation_source_data/` | 因子源数据 `daily_pv.h5`（全市场，截为 2014-07-01–2021-12-31） |
| `git_ignore_folder/factor_implementation_source_data_debug/` | 调试样本 |
| `handover/qlib_cn_data_20261025.tar` | qlib 数据（chenditc 2026-10-25），由检查脚本解压到 `~/.qlib/qlib_data/` |
| `handover/formal_queue.sh` | 正式运行队列（6 次，依次跑） |
| `handover/night.sh` | 只在指定时段跑（可选） |
| `handover/setup_check.sh` | 安装 qlib 数据并检查环境 |
| `handover/parse_runs.py` | 从控制台日志整理每轮结果 |
| `handover/requirements-freeze.txt` | 原机器的 Python 包版本 |
| `handover/SHA256SUMS` | 所有数据文件的校验和 |

路径都是相对的，放在哪个目录、用什么用户名都可以，不用改。

## 步骤（在 WSL / Linux 里执行）

1. 装好 Docker（Windows 上用 Docker Desktop，并在 Settings → Resources → WSL integration 打开对应发行版），以及 Python 3.10。
2. 拉代码：
   ```bash
   git clone https://github.com/balderdash518/RD-Agent.git
   cd RD-Agent
   git checkout repro/wsl-qlib-reproduction
   ```
3. 把交接包解压到这个目录：
   ```bash
   tar -xzf /path/to/rdagent_handover_20261124.tar.gz -C .
   ```
4. 建 Python 环境（默认位置 `~/.venvs/rdagent`，放别处就设 `RDAGENT_VENV=路径`）：
   ```bash
   python3.10 -m venv ~/.venvs/rdagent
   source ~/.venvs/rdagent/bin/activate
   pip install -e .
   grep -v -e "^-e " -e " @ " handover/requirements-freeze.txt > /tmp/req.txt
   pip install -r /tmp/req.txt
   ```
5. 检查（会解压 qlib 数据并建软链接，其余只读）：
   ```bash
   bash handover/setup_check.sh
   ```
   全部 `[OK]` 才继续；`[WARN]` 看情况，`[FAIL]` 必须先解决。
6. 内存：原机器一次运行峰值约 9.4 GB 内存 + 7–8 GB 交换区。WSL 的内存 + 交换区合计建议不少于 20 GB，在 Windows 的 `C:\Users\<用户名>\.wslconfig` 里设置，例如：
   ```
   [wsl2]
   memory=14GB
   swap=16GB
   ```
   改完在 PowerShell 执行 `wsl --shutdown` 再重新打开。
7. 开跑（在 tmux 里，关掉终端也不会停）：
   ```bash
   tmux new -d -s rdformal "handover/formal_queue.sh 20261124"
   ```
   只想晚上跑：`tmux new -d -s rdnight "handover/night.sh 23:00 08:00 20261124"`。
   第一次运行会先构建 Docker 镜像（下载几 GB，10–30 分钟）。

## 运行中和结束后

- 输出在 `log/formal_<tag>/`：`manifest.tsv`（每次运行的起止时间、退出原因、日志目录、代码版本、数据版本），`*_mem.tsv`（内存记录），`*.log`（控制台日志）。
- 看每轮结果：`python3 handover/parse_runs.py log/formal_<tag>/*.log`
- 每次 36 轮约 8 小时；6 次依次跑约 50 小时。
- 队列遇到内存不足、非零退出或 45 分钟无进展就停下，不会继续下一次。中断的那次可以续跑：把 `formal_queue.sh` 里对应行的 `new` 换成它的日志目录（`manifest.tsv` 里的 `log_dir`），再用 `handover/formal_queue.sh <tag> <序号>` 从该序号开始。续跑时 `--loop-n` 仍传 36（总轮数，不是剩余轮数），脚本已处理。
- CSI1000 三次在 `formal_queue.sh` 里注释掉了，内存够时再打开。
