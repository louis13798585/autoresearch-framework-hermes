#!/usr/bin/env python3
"""
Autoresearch - 主迴圈引擎
用法：
  python3 loop.py setup <cwd> <goal> <verify_cmd> [guard_cmd] [direction]
  python3 loop.py iteration <iteration_num> <description> --files <file1> [file2]
  python3 loop.py status
  python3 loop.py report
"""

import subprocess
import sys
import os
import json
import re

SKILL_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_SCRIPT = os.path.join(SKILL_DIR, "log.py")
VERIFY_SCRIPT = os.path.join(SKILL_DIR, "verify.py")
STATE_FILE = os.path.expanduser("~/.hermes/logs/autoresearch-state.json")

def sh(cmd, cwd=None):
    """執行 shell 命令"""
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout, r.stderr

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f:
            return json.load(f)
    return None

def save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)

# ===== setup =====

def do_setup(cwd, goal, verify_cmd, guard_cmd=None, direction="higher"):
    """初始化 autoresearch"""
    print("=== Autoresearch 初始化 ===")

    # 檢查 git
    code, out, err = sh("git status --porcelain", cwd)
    if code != 0:
        print("ERROR: 不是 git repo 或無法存取: %s" % cwd)
        return False

    print("Git repo: %s" % cwd)
    uncommitted = len([l for l in out.split("\n") if l.strip()])
    if uncommitted:
        print("WARN: 有 %d 個未提交的變更" % uncommitted)

    # 初始化 log
    code, out, err = sh("python3 %s init '%s' %s" % (LOG_SCRIPT, goal.replace("'", "'\"'\"'"), direction))
    if code != 0:
        print("ERROR: log init failed: %s" % err)
        return False

    # Baseline 驗證
    metric_val = None
    if verify_cmd:
        print("執行 baseline 驗證...")
        code, out, err = sh("python3 %s run '%s'" % (VERIFY_SCRIPT, verify_cmd.replace("'", "'\"'\"'")))
        if code == 0:
            m = re.search(r'metric = ([\d.]+)', out)
            if m:
                metric_val = float(m.group(1))
                print("Baseline metric: %s" % metric_val)
        else:
            print("WARN: 驗證命令失敗（這可能是預期的）")

    # 記錄 baseline
    if metric_val is not None:
        sh("python3 %s add 0 - %s 0.0 pass baseline initial state" % (
            LOG_SCRIPT, metric_val))
    else:
        sh("python3 %s add 0 - - 0.0 pass baseline initial state" % LOG_SCRIPT)

    # 儲存狀態
    state = {
        "goal": goal,
        "verify_cmd": verify_cmd,
        "guard_cmd": guard_cmd,
        "direction": direction,
        "baseline": metric_val,
        "current_iteration": 0,
        "best_metric": metric_val,
        "best_iteration": 0,
        "cwd": os.path.abspath(cwd) if cwd else os.getcwd()
    }
    save_state(state)

    print("\nOK: 初始化完成")
    print("Goal: %s" % goal)
    print("Verify: %s" % verify_cmd)
    if guard_cmd:
        print("Guard: %s" % guard_cmd)
    print("Direction: %s" % direction)
    print("Baseline: %s" % (metric_val if metric_val is not None else "N/A"))
    return True

# ===== iteration =====

def do_iteration(iteration_num, description, files):
    """執行單一 iteration"""
    state = load_state()
    if not state:
        print("ERROR: 未初始化，請先執行 setup")
        return False

    cwd = state.get("cwd", os.getcwd())
    verify_cmd = state.get("verify_cmd")
    guard_cmd = state.get("guard_cmd")
    direction = state.get("direction", "higher")
    baseline = state.get("baseline", 0)

    print("=== Iteration %s ===" % iteration_num)
    print("Change: %s" % description)

    # Phase 1: 看 git history
    print("\n[Phase 1] 檢視歷史...")
    code, out, err = sh("git log --oneline -10", cwd)
    if code == 0 and out.strip():
        print(out.strip())

    # Phase 4: Commit
    print("\n[Phase 4] Commit 變動...")
    commit_hash = "-"
    status = "no-op"

    if files:
        # Stage 只在 scope 內的檔案
        staged = []
        for f in files:
            code, out, err = sh("git add '%s'" % f.replace("'", "'\"'\"'"), cwd)
            if code == 0:
                staged.append(f)

        if not staged:
            print("WARN: 沒有成功 stage 任何檔案")
        else:
            print("Staged: %s" % ", ".join(staged))
            scope = state.get("goal", "unknown")[:20]
            msg = "experiment(%s): %s" % (scope, description.replace("'", "\\'"))
            code, out, err = sh("git commit -m '%s'" % msg, cwd)
            if code == 0:
                # 取得 commit hash
                _, cout, _ = sh("git rev-parse --short HEAD", cwd)
                commit_hash = cout.strip()
                print("Committed: %s" % commit_hash)
                status = None
            else:
                print("WARN: commit 失敗（可能沒有變更）: %s" % err[:200])
                status = "no-op"
    else:
        print("WARN: 沒有指定檔案")

    # Phase 5: Verify
    new_metric = None
    guard_passed = True

    if verify_cmd and status != "no-op":
        print("\n[Phase 5] 驗證...")
        code, out, err = sh("python3 %s run '%s'" % (VERIFY_SCRIPT, verify_cmd.replace("'", "'\"'\"'")), cwd)
        if code == 0:
            m = re.search(r'metric = ([\d.]+)', out)
            if m:
                new_metric = float(m.group(1))
                print("Metric: %s" % new_metric)
            else:
                print("WARN: 無法解析 metric")
        else:
            print("WARN: 驗證失敗")

        # Guard
        if guard_cmd:
            print("\n[Phase 5.5] Guard...")
            code, out, err = sh("python3 %s guard '%s'" % (VERIFY_SCRIPT, guard_cmd.replace("'", "'\"'\"'")), cwd)
            guard_passed = (code == 0)
            print("Guard: %s" % ("PASS" if guard_passed else "FAIL"))

    # Phase 6: 決定
    print("\n[Phase 6] 決定...")

    if new_metric is not None and status != "no-op":
        if direction == "higher":
            improved = new_metric > baseline
        else:
            improved = new_metric < baseline

        if improved and guard_passed:
            status = "keep"
            if new_metric > state.get("best_metric", baseline):
                state["best_metric"] = new_metric
                state["best_iteration"] = iteration_num
            print("Decision: KEEP")
        elif improved and not guard_passed:
            status = "discard"
            sh("git revert HEAD --no-edit", cwd)
            print("Decision: DISCARD (guard failed, reverted)")
        else:
            status = "discard"
            sh("git revert HEAD --no-edit", cwd)
            print("Decision: DISCARD (metric not improved, reverted)")
    else:
        status = status or "no-op"
        new_metric = baseline

    # Phase 7: 記錄
    print("\n[Phase 7] 記錄...")
    if direction == "higher":
        delta = new_metric - baseline if new_metric else 0
    else:
        delta = baseline - new_metric if new_metric else 0

    guard_str = "pass" if guard_passed else "fail"
    metric_str = "%.4f" % new_metric if new_metric else "-"
    # direction=lower: positive delta = we got WORSE (metric went up but lower is better)
    # direction=higher: positive delta = we got BETTER
    if delta == 0:
        delta_str = "0.0000"
    elif direction == "lower":
        delta_str = "-%.4f" % delta if delta > 0 else "+%.4f" % (-delta)
    else:
        delta_str = "+%.4f" % delta if delta > 0 else "%.4f" % delta
    desc_esc = description.replace("'", "\\'")
    cmd = "python3 %s add %s %s %s %s %s %s '%s'" % (
        LOG_SCRIPT, iteration_num, commit_hash,
        metric_str, delta_str, guard_str, status, desc_esc)
    sh(cmd)

    # Phase 8: 更新
    state["current_iteration"] = iteration_num
    save_state(state)

    print("\n[Phase 8] 結果")
    print("Status: %s" % status)
    print("Metric: %s (baseline: %s)" % (new_metric, baseline))
    return True

# ===== status / report =====

def do_status():
    state = load_state()
    if not state:
        print("ERROR: 未初始化")
        return

    print("=== Autoresearch 狀態 ===")
    print("Goal: %s" % state.get("goal"))
    print("CWD: %s" % state.get("cwd"))
    print("Direction: %s" % state.get("direction"))
    print("Baseline: %s" % state.get("baseline"))
    print("Current: %s" % state.get("current_iteration"))
    print("Best: %s (iteration %s)" % (state.get("best_metric"), state.get("best_iteration")))

    print("\n=== 最近記錄 ===")
    code, out, err = sh("python3 %s read 10" % LOG_SCRIPT)
    print(out)

    print("=== 統計 ===")
    code, out, err = sh("python3 %s stats" % LOG_SCRIPT)
    print(out)

def do_report():
    state = load_state()
    if not state:
        print("ERROR: 未初始化")
        return

    print("=== Autoresearch 最終報告 ===")
    print("Goal: %s" % state.get("goal"))
    print("CWD: %s" % state.get("cwd"))
    print("Baseline: %s" % state.get("baseline"))
    best = state.get("best_metric")
    delta = (best or 0) - (state.get("baseline") or 0)
    print("Best: %s (delta: %+.4f)" % (best, delta))
    print("")
    code, out, err = sh("python3 %s stats" % LOG_SCRIPT)
    print(out)

# ===== main =====

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "setup":
        # 用法: loop.py setup <cwd> <goal> <verify_cmd> [guard_cmd] [direction]
        if len(sys.argv) < 5:
            print("Usage: loop.py setup <cwd> <goal> <verify_cmd> [guard_cmd] [direction]")
            sys.exit(1)
        cwd = sys.argv[2]
        goal = sys.argv[3]
        verify_cmd = sys.argv[4]
        guard_cmd = sys.argv[5] if len(sys.argv) >= 6 else None
        direction = sys.argv[6] if len(sys.argv) >= 7 else "higher"
        do_setup(cwd, goal, verify_cmd, guard_cmd, direction)

    elif cmd == "iteration":
        # 用法: loop.py iteration <num> <description> --files <file1> [file2]
        if len(sys.argv) < 4:
            print("Usage: loop.py iteration <num> <description> --files <file1> [file2]")
            sys.exit(1)
        iteration_num = sys.argv[2]
        desc = sys.argv[3]
        files = []
        i = 4
        while i < len(sys.argv):
            if sys.argv[i] == "--files":
                i += 1
                while i < len(sys.argv) and not sys.argv[i].startswith("--"):
                    files.append(sys.argv[i])
                    i += 1
            else:
                i += 1
        do_iteration(iteration_num, desc, files)

    elif cmd == "status":
        do_status()

    elif cmd == "report":
        do_report()

    else:
        print(__doc__)
        sys.exit(1)
