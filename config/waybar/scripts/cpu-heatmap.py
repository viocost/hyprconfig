#!/usr/bin/env python3
import json
import math
import os
import sys
import time

COLORS = [
    (10, "#4c5470"),
    (30, "#69ff94"),
    (55, "#ffffa5"),
    (80, "#ff9977"),
    (101, "#dd532e"),
]
CELL = "■"


def read_stat():
    cores = []
    with open("/proc/stat") as f:
        for line in f:
            if line.startswith("cpu") and line[3].isdigit():
                v = list(map(int, line.split()[1:]))
                idle = v[3] + v[4]
                cores.append((sum(v), idle))
    return cores


def color(load):
    for limit, c in COLORS:
        if load < limit:
            return c
    return COLORS[-1][1]


def grid(loads, rows, size, lh):
    cols = math.ceil(len(loads) / rows)
    lines = []
    for r in range(rows):
        row = loads[r * cols:(r + 1) * cols]
        lines.append("".join(f"<span color='{color(l)}'>{CELL}</span>" for l in row))
    return f"<span size='{size}' line_height='{lh}'>" + "\n".join(lines) + "</span>"


def tooltip(loads):
    cols = 4 if len(loads) > 8 else 1
    per = math.ceil(len(loads) / cols)
    out = []
    for r in range(per):
        cells = []
        for c in range(cols):
            i = c * per + r
            if i < len(loads):
                cells.append(f"<span color='{color(loads[i])}'>{CELL}</span> cpu{i:<2} {loads[i]:3.0f}%")
        out.append("   ".join(cells))
    avg = sum(loads) / len(loads)
    return f"avg {avg:.0f}%   max {max(loads):.0f}%\n\n" + "\n".join(out)


def main():
    n = os.cpu_count() or 1
    rows = int(sys.argv[1]) if len(sys.argv) > 1 else (2 if n <= 16 else 4)
    pt = 9 if rows <= 2 else 5
    size = f"{pt}pt"
    lh = str(pt * 1024)
    prev = read_stat()
    while True:
        time.sleep(1)
        cur = read_stat()
        loads = []
        for (t0, i0), (t1, i1) in zip(prev, cur):
            dt = t1 - t0
            loads.append(0.0 if dt <= 0 else 100.0 * (1 - (i1 - i0) / dt))
        prev = cur
        print(json.dumps({"text": grid(loads, rows, size, lh), "tooltip": tooltip(loads)}), flush=True)


if __name__ == "__main__":
    main()
