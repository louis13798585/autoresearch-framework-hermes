#!/usr/bin/env python3
"""
Autoresearch - Git 操作工具
用法：
  python3 git_utils.py status              # 檢查 git 狀態
  python3 git_utils.py log [n]             # 看最近 n 筆 commit
  python3 git_utils.py diff [n]            # 看最近 n 個變動的檔案
  python3 git_utils.py commit <scope> <desc> # commit 實驗
  python3 git_utils.py revert              # revert 上一個 commit
  python3 git_utils.py check                # 前置檢查
"""

import subprocess
import sys
import os

def run(cmd, cwd=None):
    """執行 git 命令"""
    result = subprocess.run(
        cmd, shell=True, capture_output=True, text=True,
        cwd=cwd or os.getcwd()
    )
    return result.returncode, result.stdout, result.stderr

def check_preconditions(cwd=None):
    """Phase 0 前置檢查"""
    errors = []
    warnings = []

    # 1. 確認是 git repo
    code, out, err = run("git rev-parse --git-dir 2>/dev/null", cwd)
    if code != 0:
        errors.append("FAIL: not a git repo")
        return errors, warnings

    # 2. 檢查是否有未提交的變更
    code, out, err = run("git status --porcelain", cwd)
    if out.strip():
        warnings.append("WARN: dirty tree — uncommitted changes exist")

    # 3. 檢查是否有 stale lock
    code, out, err = run("ls .git/index.lock 2>/dev/null && echo 'LOCKED'", cwd)
    if "LOCKED" in out:
        warnings.append("WARN: stale lock file exists")

    # 4. 檢查是否 detached HEAD
    code, out, err = run("git symbolic-ref HEAD 2>/dev/null || echo 'DETACHED'", cwd)
    if "DETACHED" in out:
        warnings.append("WARN: detached HEAD — suggest checkout to a branch")

    return errors, warnings

def get_log(n=20, cwd=None):
    """取得最近 n 筆記錄"""
    code, out, err = run("git log --oneline -%d" % n, cwd)
    if code != 0:
        return []
    return [l for l in out.split("\n") if l.strip()]

def get_diff(commit="HEAD~1", cwd=None):
    """取得某個 commit 的變動"""
    code, out, err = run("git diff %s --stat 2>/dev/null" % commit, cwd)
    if code != 0:
        return None
    return out

def get_changed_files(cwd=None):
    """取得目前工作目錄的變動檔案"""
    code, out, err = run("git diff --name-only", cwd)
    if code != 0:
        return []
    return [l for l in out.split("\n") if l.strip()]

def stage_files(files, cwd=None):
    """只 stage 指定檔案"""
    if not files:
        return False, "No files to stage"
    files_str = " ".join(['"%s"' % f for f in files])
    code, out, err = run("git add %s" % files_str, cwd)
    if code != 0:
        return False, err
    return True, out

def commit(scope, description, cwd=None):
    """Commit 實驗"""
    msg = "experiment(%s): %s" % (scope, description)
    code, out, err = run('git commit -m "%s"' % msg, cwd)
    if code != 0:
        return False, err
    return True, out

def has_staged_changes(cwd=None):
    """確認是否有 staged 的變更"""
    code, out, err = run("git diff --cached --quiet", cwd)
    return code != 0  # exit code 1 means there are staged changes

def revert_last(cwd=None):
    """Revert 上一個 commit"""
    # 嘗試 git revert（保留歷史）
    code, out, err = run("git revert HEAD --no-edit", cwd)
    if code == 0:
        return True, "reverted via git revert (experiment preserved)"
    # revert 衝突，用 reset
    run("git revert --abort", cwd)
    code, out, err = run("git reset --hard HEAD~1", cwd)
    if code == 0:
        return True, "reverted via git reset (experiment removed)"
    return False, err

def get_commit_hash(cwd=None):
    """取得目前 commit hash"""
    code, out, err = run("git rev-parse --short HEAD", cwd)
    if code == 0:
        return out.strip()
    return "-"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "status":
        code, out, err = run("git status --porcelain")
        print(out if out.strip() else "clean")
        sys.exit(code)

    elif cmd == "log":
        n = int(sys.argv[2]) if len(sys.argv) >= 3 else 20
        for line in get_log(n):
            print(line)

    elif cmd == "diff":
        n = sys.argv[2] if len(sys.argv) >= 3 else "HEAD~1"
        result = get_diff(n)
        print(result if result else "no diff available")

    elif cmd == "commit":
        if len(sys.argv) < 4:
            print("Usage: git_utils.py commit <scope> <description>")
            sys.exit(1)
        ok, msg = commit(sys.argv[2], sys.argv[3])
        print(msg)
        sys.exit(0 if ok else 1)

    elif cmd == "revert":
        ok, msg = revert_last()
        print(msg)
        sys.exit(0 if ok else 1)

    elif cmd == "check":
        errors, warnings = check_preconditions()
        for e in errors:
            print("ERROR:", e)
        for w in warnings:
            print("WARN:", w)
        if not errors and not warnings:
            print("OK: all checks passed")
        sys.exit(0 if not errors else 1)

    elif cmd == "stage":
        if len(sys.argv) < 3:
            print("Usage: git_utils.py stage <file1> [file2] ...")
            sys.exit(1)
        files = sys.argv[2:]
        ok, msg = stage_files(files)
        print(msg)
        sys.exit(0 if ok else 1)

    elif cmd == "hash":
        print(get_commit_hash())

    elif cmd == "changed":
        for f in get_changed_files():
            print(f)

    elif cmd == "has-staged":
        print("yes" if has_staged_changes() else "no")

    else:
        print(__doc__)
        sys.exit(1)
