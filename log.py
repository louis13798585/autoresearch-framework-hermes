#!/usr/bin/env python3
"""
Autoresearch - TSV Log 管理工具
用法：
  python3 log.py init <goal> <direction>         # 初始化 log
  python3 log.py add <iteration> <commit> <metric> <delta> <guard> <status> <description>  # 新增記錄
  python3 log.py read [n]                         # 讀取最近 n 筆
  python3 log.py stats                            # 統計
  python3 log.py baseline <metric>                # 設定 baseline
"""

import sys
import os
import csv
import subprocess
from datetime import datetime

LOG_FILE = os.path.expanduser("~/.hermes/logs/autoresearch-results.tsv")

def ensure_dir():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

def init_log(goal, direction):
    """初始化 log 檔"""
    ensure_dir()
    with open(LOG_FILE, "w") as f:
        f.write("# goal: %s\n" % goal)
        f.write("# direction: %s\n" % direction)
        f.write("# created: %s\n" % datetime.now().isoformat())
        f.write("iteration\tcommit\tmetric\tdelta\tguard\tstatus\tdescription\n")
    print("OK: Log initialized at %s" % LOG_FILE)
    print("Goal: %s" % goal)
    print("Direction: %s" % direction)

def add_entry(iteration, commit, metric, delta, guard, status, description):
    """新增一筆記錄"""
    ensure_dir()
    with open(LOG_FILE, "a") as f:
        f.write("%s\t%s\t%s\t%s\t%s\t%s\t%s\n" % (
            iteration, commit, metric, delta, guard, status, description
        ))
    print("OK: Iteration %s logged as '%s'" % (iteration, status))

def read_log(n=20):
    """讀取最近 n 筆記錄"""
    if not os.path.exists(LOG_FILE):
        print("No log found at %s" % LOG_FILE)
        return []

    entries = []
    with open(LOG_FILE) as f:
        lines = f.readlines()

    # 跳過 header comments 和 column header
    data_lines = [l for l in lines if not l.startswith("#") and l.strip() and not l.startswith("iteration")]

    for line in data_lines[-n:]:
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 6:
            entries.append(parts)

    for e in entries:
        print("\t".join(e))

    return entries

def get_stats():
    """取得統計"""
    if not os.path.exists(LOG_FILE):
        print("No log found")
        return {}

    keeps = 0
    discards = 0
    crashes = 0
    noops = 0

    with open(LOG_FILE) as f:
        lines = f.readlines()

    data_lines = [l for l in lines if not l.startswith("#") and l.strip() and not l.startswith("iteration")]

    for line in data_lines:
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 6:
            status = parts[5]
            if status == "keep":
                keeps += 1
            elif status == "discard":
                discards += 1
            elif status == "crash":
                crashes += 1
            elif status in ("no-op", "hook-blocked"):
                noops += 1

    print("=== Stats ===")
    print("Keeps: %d" % keeps)
    print("Discards: %d" % discards)
    print("Crashes: %d" % crashes)
    print("Skipped: %d" % noops)
    print("Total iterations: %d" % (keeps + discards + crashes + noops))

    return {"keeps": keeps, "discards": discards, "crashes": crashes, "noops": noops}

def set_baseline(metric):
    """設定或更新 baseline"""
    if not os.path.exists(LOG_FILE):
        print("No log found - use 'init' first")
        return

    with open(LOG_FILE) as f:
        lines = f.readlines()

    # 找到並更新 baseline 行
    new_lines = []
    for line in lines:
        if line.startswith("0\t"):
            parts = line.rstrip("\n").split("\t")
            parts[2] = str(metric)
            parts[3] = "0.0"
            new_lines.append("\t".join(parts) + "\n")
        else:
            new_lines.append(line)

    with open(LOG_FILE, "w") as f:
        f.writelines(new_lines)

    print("OK: Baseline set to %s" % metric)

def get_last_metric():
    """取得最後一個有效指標"""
    if not os.path.exists(LOG_FILE):
        return None

    with open(LOG_FILE) as f:
        lines = f.readlines()

    data_lines = [l for l in lines if not l.startswith("#") and l.strip() and not l.startswith("iteration")]

    for line in reversed(data_lines):
        parts = line.rstrip("\n").split("\t")
        if len(parts) >= 3 and parts[2] not in ("-", "0.0"):
            try:
                return float(parts[2])
            except:
                pass
    return None

def get_direction():
    """取得 metric 方向"""
    if not os.path.exists(LOG_FILE):
        return None

    with open(LOG_FILE) as f:
        for line in f:
            if line.startswith("# direction:"):
                return line.split(":", 1)[1].strip()
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "init" and len(sys.argv) >= 4:
        init_log(sys.argv[2], sys.argv[3])
    elif cmd == "add" and len(sys.argv) >= 9:
        add_entry(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
                  sys.argv[6], sys.argv[7], sys.argv[8])
    elif cmd == "read":
        n = int(sys.argv[2]) if len(sys.argv) >= 3 else 20
        read_log(n)
    elif cmd == "stats":
        get_stats()
    elif cmd == "baseline" and len(sys.argv) >= 3:
        set_baseline(sys.argv[2])
    elif cmd == "last-metric":
        m = get_last_metric()
        print(m if m is not None else "0.0")
    elif cmd == "direction":
        d = get_direction()
        print(d if d else "unknown")
    else:
        print(__doc__)
        sys.exit(1)
