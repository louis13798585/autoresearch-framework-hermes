# Autoresearch Framework for Hermes

中文 | [English](#english)

---

## 1. 專案說明 | Project Description

本專案是 [Karpathy Autoresearch](https://github.com/karpathy/autoresearch) 框架的復刻版本，專為 [Hermes Agent](https://github.com/nousresearch/hermes-agent) 設計。

This project is a re-implementation of the [Karpathy Autoresearch](https://github.com/karpathy/autoresearch) framework, designed for the [Hermes Agent](https://github.com/nousresearch/hermes-agent).

Autoresearch 是一套「自主目標導向迭代」方法論，核心原理：**Modify → Verify → Keep/Discard → Repeat**。適用於任何有數字指標的優化任務——只要你能用一個命令取得數字，就能用它來自動迭代改進。

Autoresearch is an "autonomous goal-directed iteration" methodology. Core principle: **Modify → Verify → Keep/Discard → Repeat**. It applies to any task with a measurable numeric metric — if you can express your goal as a number, you can use this framework to iteratively improve it.

---

## 2. 功能特色 | Features

### 核心功能 | Core Features

- **自動迭代迴圈**：設定目標和驗證命令，框架自動執行 Modify → Verify → Keep/Discard → Repeat
  - Autonomous iteration loop: set a goal and verify command, the framework handles the iteration automatically
- **Git 整合**：每個變更自動 commit，失敗時自動 revert，隨時可回溯
  - Git integration: every change is auto-committed, failed iterations are auto-reverted, full history available
- **TSV 記錄**：所有迭代結果存入 TSV 格式，方便追蹤和分析
  - TSV logging: all iteration results stored in TSV format for easy tracking and analysis
- **Guard 保護**：可選的安全命令，每次變更前先驗證，確保不破壞既有功能
  - Guard protection: optional safety command runs before every change to prevent regressions
- **雙向支援**：支援「數字越高越好」和「數字越低越好」兩種優化方向
  - Bidirectional support: works with both "higher is better" and "lower is better" optimization directions

### 可用命令 | Available Commands

| 命令 | 功能 | 說明 |
|------|-----|------|
| `autoresearch` | 主迴圈 | 核心迭代流程，適用於任何有數字指標的任務 |
| `autoresearch:debug` | 錯誤追蹤 | 科學方法驅動的 bug 搜尋 |
| `autoresearch:fix` | 錯誤修復 | 一次修一個錯誤，修到沒有為止 |
| `autoresearch:ship` | 發布流程 | 通用發布工作流（8 階段、9 種發布類型） |
| `autoresearch:scenario` | 情境探索 | 12 維度邊緣案例探索 |
| `autoresearch:plan` | 互動規劃 | 互動式精靈，引導設定目標、指標、方向 |
| `autoresearch:security` | 安全審計 | STRIDE + OWASP 安全審計 |
| `autoresearch:learn` | 文件學習 | 自動文件生成與驗證流程 |

| Command | Function | Description |
|---------|----------|-------------|
| `autoresearch` | Main loop | Core iteration for any numeric metric task |
| `autoresearch:debug` | Debug | Scientific method-driven bug hunting |
| `autoresearch:fix` | Fix | Fix one error at a time until zero errors |
| `autoresearch:ship` | Ship | Universal shipping workflow (8 phases, 9 shipment types) |
| `autoresearch:scenario` | Scenario | 12-dimension edge case exploration |
| `autoresearch:plan` | Plan | Interactive wizard for goal/metric/direction setup |
| `autoresearch:security` | Security | STRIDE + OWASP security audit |
| `autoresearch:learn` | Learn | Autonomous documentation generation and validation |

---

## 3. 已知限制 | Known Limitations

以下來自原始 uditgoenka 框架的命令**目前無法使用**：

The following commands from the original uditgoenka framework **cannot be used** in this re-implementation:

| 無法使用的命令 | 原因 |
|---------------|------|
| `autoresearch:predict` | 需要 agents/ 目錄定義 5 個專家角色（Security Adversary、Devil's Advocate 等），這是 Claude Code 的原生功能，Hermes Agent 無法直接實作 |
| `autoresearch:reason` | 需要多角色辯論流程（generate → critique → synthesize → blind judge），同樣依賴 Claude Code 的 sub-agent 機制 |

| Unavailable Command | Reason |
|--------------------|--------|
| `autoresearch:predict` | Requires an `agents/` directory with 5 expert persona definitions (Security Adversary, Devil's Advocate, etc.). This is a Claude Code native feature that cannot be directly replicated in Hermes Agent |
| `autoresearch:reason` | Requires multi-persona debate flow (generate → critique → synthesize → blind judge), also depends on Claude Code's sub-agent mechanism |

除上述兩項外，其餘所有命令均可正常運作。

All other commands work normally.

---

## 4. 安裝方式 | Installation

### 前置需求 | Prerequisites

- [Hermes Agent](https://github.com/nousresearch/hermes-agent) 已安裝
- 建議使用 Git repository 作為工作目錄（框架依賴 Git 進行版本控制）
- Hermes Agent installed
- A Git repository is recommended as the working directory (the framework relies on Git for version control)

### 安裝步驟 | Installation Steps

**Step 1：確認技能目錄存在 | Verify the skills directory exists**

```bash
ls ~/.hermes/skills/productivity/
```

若不存在，請先安裝 Hermes Agent。

If it doesn't exist, please install Hermes Agent first.

**Step 2：建立技能目錄 | Create the skill directory**

```bash
mkdir -p ~/.hermes/skills/productivity/autoresearch
```

**Step 3：下載本專案 | Download this project**

方法一：直接複製（適合已安裝 Git 的使用者）
Method 1: Direct copy (for users with Git installed)

```bash
git clone https://github.com/[your-username]/autoresearch-framework-hermes.git ~/.hermes/skills/productivity/autoresearch
```

方法二：手動下載（適合不熟悉 Git 的使用者）
Method 2: Manual download (for non-Git users)

1. 到 GitHub 頁面點擊「Code」→「Download ZIP」
2. 解壓縮後將內容放入 `~/.hermes/skills/productivity/autoresearch/`

**Step 4：確認檔案結構 | Verify file structure**

```bash
ls ~/.hermes/skills/productivity/autoresearch/
```

應包含以下 6 個檔案：
Should contain these 6 files:

```
SKILL.md     # 技能說明文件 / Skill description
README.md    # 本說明文件 / This file
loop.py      # 主迴圈引擎 / Main loop engine
verify.py    # 驗證工具 / Verification tool
git_utils.py # Git 操作工具 / Git utilities
log.py       # TSV 記錄工具 / TSV logging tool
```

**Step 5：測試安裝 | Test installation**

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py
```

若顯示用法說明，代表安裝成功。
If you see usage instructions, the installation is successful.

---

## 5. 使用方式 | Usage

### 基本範例 | Basic Example

以下以「提高測試覆蓋率」為目標：

Setting "increase test coverage" as the goal:

**步驟 1：初始化 | Step 1: Initialize**

```bash
cd your-project-directory
python3 ~/.hermes/skills/productivity/autoresearch/loop.py setup \
  "$(pwd)" \
  "提高測試覆蓋率" \
  "find tests/ -name 'test_*.py' | wc -l" \
  "echo ok && exit 0" \
  "higher"
```

參數說明：
- `$(pwd)` — 專案目錄（需為 Git repo）
- `"提高測試覆蓋率"` — 目標描述
- `"find tests/ -name 'test_*.py' | wc -l"` — 驗證命令（輸出數字）
- `"echo ok && exit 0"` — Guard 命令（可選）
- `"higher"` — 方向（higher = 越高越好，lower = 越低越好）

Parameters:
- `$(pwd)` — project directory (must be a Git repo)
- `"Increase test coverage"` — goal description
- `"find tests/ -name 'test_*.py' | wc -l"` — verify command (outputs a number)
- `"echo ok && exit 0"` — guard command (optional)
- `"higher"` — direction (higher = higher is better, lower = lower is better)

**步驟 2：執行迭代 | Step 2: Run iteration**

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py iteration 1 "新增一個測試檔" --files tests/test_new.py
```

框架會自動：
The framework will automatically:
1. 檢視 git log 歷史
   - Review git log history
2. 提交變更
   - Commit the change
3. 執行驗證命令
   - Run the verify command
4. 檢查 Guard（如果有的話）
   - Check Guard (if defined)
5. 根據結果決定 KEEP 或 DISCARD
   - Decide KEEP or DISCARD based on results
6. 記錄到 TSV
   - Log to TSV

**步驟 3：查看狀態 | Step 3: Check status**

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py status
```

### 降低某個數值（lower 方向）| Lower is Better

若目標是「減少編譯錯誤」：

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py setup \
  "$(pwd)" \
  "減少編譯錯誤數" \
  "make 2>&1 | grep -c error" \
  "echo ok && exit 0" \
  "lower"
```

**注意 | Note**：direction=lower 時，delta 顯示負號代表進步（例如 -3 表示錯誤數減少 3）。

When direction=lower, negative delta means improvement (e.g., -3 means errors decreased by 3).

---

## 6. 隱私與資料安全 | Privacy & Security

### 隱私檢查結果 | Privacy Check Results

本專案已完成隱私檢查，結果如下：

This project has been privacy-checked with the following results:

| 檢查項目 | 結果 |
|---------|------|
| 機敏資料（API key、token、密碼）| ✅ 無此類資料 |
| 個人路徑或主機名稱 | ✅ 無此類資料 |
| 測試暫存檔（.pyc、__pycache__）| ✅ 已清理 |
| 測試 log 檔 | ✅ 已清理 |
| 第三方追蹤或分析 | ✅ 無 |

| Check Item | Result |
|-----------|--------|
| Sensitive data (API keys, tokens, passwords) | ✅ None found |
| Personal paths or hostnames | ✅ None found |
| Test artifacts (.pyc, __pycache__) | ✅ Cleaned |
| Test log files | ✅ Cleaned |
| Third-party tracking or analytics | ✅ None |

### 安全說明 | Security Notes

- 本專案所有腳本都是本機執行，不會上傳任何資料
  - All scripts execute locally and do not upload any data
- 所有變更都經過 Git 管理，可隨時 revert
  - All changes are managed by Git and can be reverted at any time
- 建議在使用前先確認 guard 命令的行為，避免執行未預期的操作
  - It is recommended to verify the guard command's behavior before use to avoid unexpected operations
- 建議在正式使用前先在測試 repository 演練一遍
  - It is recommended to practice in a test repository before production use

---

## 7. 致謝 | Acknowledgments

本專案復刻自以下兩個開源專案：

This project is a re-implementation inspired by:

1. **[Karpathy Autoresearch](https://github.com/karpathy/autoresearch)** — Andrej Karpathy 的 ML 訓練優化框架，提出的 Modify → Verify → Keep/Discard → Repeat 核心理念是本專案的基礎
   - Andrej Karpathy's ML training optimization framework. The core idea of Modify → Verify → Keep/Discard → Repeat is the foundation of this project.

2. **[uditgoenka Autoresearch](https://github.com/uditgoenka/autoresearch)** — 將 Karpathy 框架通用化的 Claude Code 插件，本專案的 SKILL.md 結構和 workflow 描述參考自此專案
   - A generalized Claude Code plugin of Karpathy's framework. This project's SKILL.md structure and workflow descriptions are based on this project.

特別感謝 Karpathy 和 uditgoenka 的開源貢獻。

Special thanks to Karpathy and uditgoenka for their open-source contributions.

---

## 8. 授權 | License

本專案採用與原始專案相同的授權方式。

This project uses the same license as the original projects.

請參閱 [Karpathy Autoresearch LICENSE](https://github.com/karpathy/autoresearch/blob/master/LICENSE) 和 [uditgoenka Autoresearch LICENSE](https://github.com/uditgoenka/autoresearch/blob/master/LICENSE)。

Please refer to the [Karpathy Autoresearch LICENSE](https://github.com/karpathy/autoresearch/blob/master/LICENSE) and [uditgoenka Autoresearch LICENSE](https://github.com/uditgoenka/autoresearch/blob/master/LICENSE).

---

# English Version

## 1. Project Description

This project is a re-implementation of the [Karpathy Autoresearch](https://github.com/karpathy/autoresearch) framework, designed for the [Hermes Agent](https://github.com/nousresearch/hermes-agent).

Autoresearch is an "autonomous goal-directed iteration" methodology. Core principle: **Modify → Verify → Keep/Discard → Repeat**. It applies to any task with a measurable numeric metric — if you can express your goal as a number, you can use this framework to iteratively improve it.

## 2. Features

### Core Features

- **Autonomous iteration loop**: Set a goal and verify command, the framework handles the iteration automatically
- **Git integration**: Every change is auto-committed, failed iterations are auto-reverted, full history available
- **TSV logging**: All iteration results stored in TSV format for easy tracking and analysis
- **Guard protection**: Optional safety command runs before every change to prevent regressions
- **Bidirectional support**: Works with both "higher is better" and "lower is better" optimization directions

### Available Commands

| Command | Function | Description |
|---------|----------|-------------|
| `autoresearch` | Main loop | Core iteration for any numeric metric task |
| `autoresearch:debug` | Debug | Scientific method-driven bug hunting |
| `autoresearch:fix` | Fix | Fix one error at a time until zero errors |
| `autoresearch:ship` | Ship | Universal shipping workflow (8 phases, 9 shipment types) |
| `autoresearch:scenario` | Scenario | 12-dimension edge case exploration |
| `autoresearch:plan` | Plan | Interactive wizard for goal/metric/direction setup |
| `autoresearch:security` | Security | STRIDE + OWASP security audit |
| `autoresearch:learn` | Learn | Autonomous documentation generation and validation |

**Unavailable**: `autoresearch:predict` and `autoresearch:reason` require Claude Code-specific `agents/` definitions that cannot be replicated in Hermes Agent.

## 3. Known Limitations

The following commands from the original uditgoenka framework **cannot be used** in this re-implementation:

| Unavailable Command | Reason |
|--------------------|--------|
| `autoresearch:predict` | Requires an `agents/` directory with 5 expert persona definitions (Security Adversary, Devil's Advocate, etc.). This is a Claude Code native feature that cannot be directly replicated in Hermes Agent |
| `autoresearch:reason` | Requires multi-persona debate flow (generate → critique → synthesize → blind judge), also depends on Claude Code's sub-agent mechanism |

All other commands work normally.

## 4. Installation

### Prerequisites

- [Hermes Agent](https://github.com/nousresearch/hermes-agent) installed
- A Git repository is recommended as the working directory

### Installation Steps

**Step 1: Verify the skills directory exists**

```bash
ls ~/.hermes/skills/productivity/
```

**Step 2: Create the skill directory**

```bash
mkdir -p ~/.hermes/skills/productivity/autoresearch
```

**Step 3: Download this project**

```bash
git clone https://github.com/[your-username]/autoresearch-framework-hermes.git ~/.hermes/skills/productivity/autoresearch
```

Or manually download the files from GitHub and place them in the directory.

**Step 4: Verify file structure**

```bash
ls ~/.hermes/skills/productivity/autoresearch/
# Should contain: SKILL.md, README.md, loop.py, verify.py, git_utils.py, log.py
```

**Step 5: Test installation**

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py
```

If you see usage instructions, the installation is successful.

## 5. Usage

**Step 1: Initialize**

```bash
cd your-project-directory
python3 ~/.hermes/skills/productivity/autoresearch/loop.py setup \
  "$(pwd)" \
  "Increase test coverage" \
  "find tests/ -name 'test_*.py' | wc -l" \
  "echo ok && exit 0" \
  "higher"
```

Parameters: project_dir, goal_description, verify_command, guard_command (optional), direction (higher/lower)

**Step 2: Run iteration**

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py iteration 1 "Add a test file" --files tests/test_new.py
```

**Step 3: Check status**

```bash
python3 ~/.hermes/skills/productivity/autoresearch/loop.py status
```

**For "lower is better" goals**: Use `direction=lower`. Negative delta means improvement (e.g., -3 means the metric decreased by 3, which is better).

## 6. Privacy & Security

**Privacy Check Results:**

| Check Item | Result |
|-----------|--------|
| Sensitive data (API keys, tokens, passwords) | ✅ None found |
| Personal paths or hostnames | ✅ None found |
| Test artifacts (.pyc, __pycache__) | ✅ Cleaned |
| Test log files | ✅ Cleaned |
| Third-party tracking or analytics | ✅ None |

**Security Notes:**
- All scripts execute locally, no data is uploaded
- All changes are managed by Git and can be reverted
- Review guard commands before use
- Practice in a test repository first

## 7. Acknowledgments

This project is a re-implementation inspired by:

1. **[Karpathy Autoresearch](https://github.com/karpathy/autoresearch)** — The core idea of Modify → Verify → Keep/Discard → Repeat is the foundation.

2. **[uditgoenka Autoresearch](https://github.com/uditgoenka/autoresearch)** — The Claude Code plugin that generalized Karpathy's framework. This project's SKILL.md structure references this work.

Special thanks to Karpathy and uditgoenka for their open-source contributions.

## 8. License

This project uses the same license as the original projects.

Please refer to the [Karpathy Autoresearch LICENSE](https://github.com/karpathy/autoresearch/blob/master/LICENSE) and [uditgoenka Autoresearch LICENSE](https://github.com/uditgoenka/autoresearch/blob/master/LICENSE).

---

*取之於社會，用之於社會 | Give back to society what you take from it*
