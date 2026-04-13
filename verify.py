#!/usr/bin/env python3
"""
Autoresearch - 驗證工具
用法：
  python3 verify.py run "<command>" [pattern]  # 執行驗證命令並提取數字
  python3 verify.py guard "<command>"          # 執行 guard 命令（只看 exit code）
  python3 verify.py median "<command>" [n]     # 執行 n 次取中位數（處理噪音）
"""

import subprocess
import sys
import re
import time

def extract_number(output, pattern=None):
    """從輸出中提取數字"""
    if pattern:
        match = re.search(pattern, output)
        if match:
            try:
                # Try to find a number near the pattern
                numbers = re.findall(r'\d+\.?\d*', output[match.end():match.end()+50])
                if numbers:
                    return float(numbers[0])
            except:
                pass

    # Fallback: find last number in output
    numbers = re.findall(r'\d+\.?\d*', output)
    if numbers:
        return float(numbers[-1])
    return None

def run_verify(command, pattern=None, timeout=60):
    """執行驗證命令"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        output = result.stdout + result.stderr

        if result.returncode != 0 and "error" not in output.lower():
            return None, output, "exit_%d" % result.returncode

        metric = extract_number(output, pattern)
        if metric is None:
            return None, output, "no_metric_found"

        return metric, output, "ok"

    except subprocess.TimeoutExpired:
        return None, "", "timeout"
    except Exception as e:
        return None, str(e), "error"

def run_guard(command, timeout=60):
    """執行 guard 命令（只看 exit code）"""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        if result.returncode == 0:
            return True, result.stdout + result.stderr, "pass"
        else:
            return False, result.stdout + result.stderr, "fail"
    except subprocess.TimeoutExpired:
        return False, "", "timeout"
    except Exception as e:
        return False, str(e), "error"

def run_median(command, n=3, pattern=None, timeout=60):
    """執行 n 次取中位數"""
    results = []
    outputs = []

    for i in range(n):
        metric, output, status = run_verify(command, pattern, timeout)
        if status == "ok":
            results.append(metric)
        outputs.append((i+1, status, metric, output[:100]))

    if not results:
        return None, outputs, "all_failed"

    results.sort()
    median = results[len(results) // 2]
    return median, outputs, "ok"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == "run":
        if len(sys.argv) < 3:
            print("Usage: verify.py run '<command>' [pattern]")
            sys.exit(1)
        command = sys.argv[2]
        pattern = sys.argv[3] if len(sys.argv) >= 4 else None

        metric, output, status = run_verify(command, pattern)
        if status == "ok":
            print("OK: metric = %s" % metric)
            print("Output: %s" % output[:200])
        else:
            print("FAIL: %s" % status)
            print("Output: %s" % output[:200])
        sys.exit(0 if status == "ok" else 1)

    elif cmd == "guard":
        if len(sys.argv) < 3:
            print("Usage: verify.py guard '<command>'")
            sys.exit(1)
        command = sys.argv[2]

        passed, output, status = run_guard(command)
        if passed:
            print("PASS")
        else:
            print("FAIL: %s" % status)
            print("Output: %s" % output[:200])
        sys.exit(0 if passed else 1)

    elif cmd == "median":
        if len(sys.argv) < 3:
            print("Usage: verify.py median '<command>' [n=3]")
            sys.exit(1)
        command = sys.argv[2]
        n = int(sys.argv[3]) if len(sys.argv) >= 4 else 3
        pattern = sys.argv[4] if len(sys.argv) >= 5 else None

        median, outputs, status = run_median(command, n, pattern)
        if status == "ok":
            print("Median: %s" % median)
            for i, s, m, o in outputs:
                print("  Run %d: %s (%s)" % (i, m if m is not None else "-", s))
        else:
            print("FAIL: all runs failed")
            for i, s, m, o in outputs:
                print("  Run %d: %s (%s)" % (i, m if m is not None else "-", s))
        sys.exit(0 if status == "ok" else 1)

    else:
        print(__doc__)
        sys.exit(1)
