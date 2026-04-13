---
name: autoresearch
description: Autonomous Goal-directed Iteration Framework. Loop Modify → Verify → Keep/Discard → Repeat. 主代理控制每輪決策，子代理執行單一 iteration。已知 bug：delta=0 時需防顯示 +-0.0000；direction=lower 時正 delta=退步顯示負號。三方合作驗證流程（Hermes + Claude Code + 用戶）可有效補足盲點。
version: 1.0.0-hermes
category: productivity
---

# Autoresearch Framework — 自主迭代框架

基於 [Karpathy's autoresearch](https://github.com/karpathy/autoresearch) 和 [uditgoenka/autoresearch](https://github.com/uditgoenka/autoresearch)。

## 核心概念

```
人類設定目標 → 主代理控制決策 → 子代理執行一個 iteration → 主代理驗證結果 → 決定保留或放棄 → 重複
```

**與原本差異：**
- 原本：子代理完全自主跑 Loop
- 我們：主代理控制每輪決策，子代理專門執行（更安全、可随时中止）

---

## 8 個核心規則

| # | 規則 | 說明 |
|---|------|------|
| 1 | **持續 Loop** | 直到完成或你中斷 |
| 2 | **修改前先讀懂** | 先看上下文再改 |
| 3 | **每次一個改動** | 原子性變更，出問題時知道原因 |
| 4 | **機械化驗證** | 用數字，不靠主觀感覺 |
| 5 | **失敗自動 rollback** | commit 了就等於記住了，失敗了就 revert |
| 6 | **越簡單越好** | 同樣結果，程式碼越少越好 |
| 7 | **Git 是記憶** | 看 git log 學習，避免重複失敗 |
| 8 | **卡住了用力想** | 重讀、組合近成功的、嘗試激進變化 |

---

## Loop 流程（Phase 0-8）

### Phase 0: 前置檢查（Loop 開始前）

```
1. 確認是 git repo
2. 檢查是否有未提交的變更
3. 檢查是否有 stale lock 檔
4. 檢查是否在正確的 branch
```

### Phase 1: 回顧（每輪開始）

```
1. 看目前檔案狀態
2. 看最近 10-20 筆 log 記錄
3. 跑 git log --oneline -20
4. 看上一個 keep 的變動（git diff HEAD~1）
5. 判斷：什麼成功了、什麼失敗了、什麼還沒試
```

### Phase 2: 規劃（戰略性）

```
優先順序：
1. 先修上一輪的崩潰/失敗
2. 沿用成功方向（看 git diff，找出哪裡有效）
3. 探索新方向（從 log + git history 找還沒試過的）
4. 合併近成功（兩個單獨沒效的合在一起可能有效）
5. 簡化：刪碼但維持指標
6. 激進實驗：當漸進改變停滯，嘗試完全不同的方向
```

### Phase 3: 改動（執行一個原子變更）

```
- 只改一個專注的變動
- 變動應該用一句話可以解釋
- 如果需要 "和" 來描述，就是兩個變動，要分開
```

### Phase 4: Commit（驗證前）

```
1. git add 只加上在 scope 內的檔案（絕對不用 git add -A）
2. 確認有實際變更（git diff --cached --quiet）
3. commit 格式：experiment(<scope>): <一句話描述>
```

### Phase 5: 驗證（機械化）

```
- 跑驗證命令
- 解析輸出，提取數字指標
- 如果超時 2x 就當作崩潰
```

### Phase 5.5: Guard（迴歸檢查）

```
- 如果有 guard 命令，驗證後執行
- guard 是安全網，保護現有功能
- guard 失敗了 → revert → 嘗試重新實作（最多 2 次）
```

### Phase 6: 決定

```
IF 指標進步 AND (無 guard OR guard 通過):
    → keep（不做任何事，commit 保留）
ELIF 指標進步 AND guard 失敗:
    → revert → 重新實作（最多 2 次）→ 還失敗就放棄
ELIF 指標相同或退步:
    → discard → revert
ELIF 崩潰:
    → 嘗試修復（最多 3 次）→ 還失敗就 revert
```

### Phase 7: 記錄

```
寫入 TSV 格式：
iteration | commit | metric | delta | guard | status | description
```

### Phase 8: 重複

```
IF 有下一輪 → 回 Phase 1
IF 目標達成 → 總結並停止
IF 連續 5 次 discard → 觸發「卡住了」協議
```

---

## TSV Log 格式

```
iteration\tcommit\tmetric\tdelta\tguard\tstatus\tdescription
```

**Status 有效值：**
- `baseline` — 初始狀態
- `keep` — 保留
- `discard` — 放棄
- `crash` — 崩潰
- `no-op` — 無變更
- `hook-blocked` — hook 阻擋

**範例：**
```
0	a1b2c3d	85.2	0.0	pass	baseline	initial state — test coverage 85.2%
1	b2c3d4e	87.1	+1.9	pass	keep	add tests for auth middleware
2	-	86.5	-0.6	-	discard	refactor test helpers
```

---

## 主代理控制流程

```
當你說「執行 autoresearch」時：

Step 1: 收集設定
  - Goal: 目標
  - Scope: 範圍（檔案）
  - Metric: 指標（數字）
  - Verify: 驗證命令
  - Guard: 迴歸命令（可選）
  - Direction: higher 或 lower 比較好

Step 2: 初始化
  - 建立 TSV log
  - 執行 baseline 驗證
  - 記錄 iteration 0

Step 3: Loop
  FOR 每個 iteration:
    a. 主代理 Phase 1-2（看歷史、做決策）
    b. 主代理 spawn 子代理，執行 Phase 3-5（改動 + commit + 驗證）
    c. 子代理回報結果
    d. 主代理 Phase 6（決定 keep/discard）
    e. 主代理 Phase 7（記錄）
    f. 主代理 Phase 8（決定是否繼續）
```

---

## 子代理職責（單一 iteration）

```
當主代理 spawn 子代理時，傳入：
- Goal、Scope、Metric、Verify、Guard
- 這次要做的具體變動描述
- 前一個成功的 git diff（用來借鏡方向）

子代理執行：
1. 讀取 scope 內的檔案
2. 做出一個變動
3. git add + git commit
4. 執行 verify 命令，提取指標
5. 如果有 guard，執行 guard 命令
6. 回報：指標、guard 結果、變動內容
```

---

## 與原本框架的差異

| 項目 | 原本 | 我們 |
|------|------|------|
| 觸發 | `/autoresearch` | 說「執行 autoresearch」|
| Loop 控制 | 子代理自主 | 主代理控制每輪 |
| Wizard | `AskUserQuestion` | 主代理用 input() 收集 |
| 互動 | 無 | 可以隨時中斷 |
| commit | 子代理 | 子代理執行 |
| rollback | 子代理 | 主代理決策 |

---

## 適用情境

- 任何有數字指標的優化任務
- 需要多次迭代的改進專案
- 當你需要確保每步都正確時

## 不適用情境

- 沒有機械化指標的任務
- 需要創意/主觀判斷的工作
- 一次性、不需要迭代的任務

## 功能限制

以下 uditgoenka 原始版的命令目前無法使用（缺少 agents/ 角色定義）：

- `predict` — 多角色預測（需要 5 個專家 agent 定義）
- `reason` — 對抗性辯論（需要 multi-agent 辯論流程）

其餘命令（autoresearch / debug / fix / ship / scenario / plan / security / learn）均可正常使用。
