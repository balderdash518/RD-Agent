"""Per-loop feedback metrics and accept decisions from RD-Agent console logs.

Usage: python parse_runs.py <log>...
Prints a TSV: run, loop, IC, ann_ret, mdd (current), the SOTA values it was compared with, decision.
"""
import re
import sys
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;]*m")
LOOP = re.compile(r"Start Loop (\d+), Step 3: feedback")
CMP = re.compile(
    r"IC of Current Result is ([-\d.e]+), of SOTA Result is ([-\d.e]+); "
    r"1day\.excess_return_with_cost\.annualized_return of Current Result is ([-\d.e]+), of SOTA Result is ([-\d.e]+); "
    r"1day\.excess_return_with_cost\.max_drawdown of Current Result is ([-\d.e]+), of SOTA Result is ([-\d.e]+)"
)
DEC = re.compile(r'"Replace Best Result"\s*:\s*"(yes|no)"', re.I)

print("run\tloop\tIC\tann_ret\tmdd\tsota_IC\tsota_ret\tsota_mdd\taccept")
for path in sys.argv[1:]:
    text = ANSI.sub("", Path(path).read_text(errors="replace"))
    parts = LOOP.split(text)
    run = Path(path).stem
    for i in range(1, len(parts), 2):
        loop, body = parts[i], parts[i + 1]
        m = CMP.search(body)
        d = DEC.findall(body)
        vals = [m.group(k) for k in (1, 3, 5, 2, 4, 6)] if m else ["-"] * 6
        print("\t".join([run, loop, *vals, d[-1].lower() if d else "-"]))
