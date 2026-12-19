# agy-codex-workflow

> **Antigravity（主 Agent）+ OpenAI Codex CLI（执行 & 独立审阅 Agent）** 纯 CLI 极简双 Agent 协作工作流（v3.1）。
> **零脚本、零 Python、零第三方依赖**、跨平台（Windows / macOS / Linux）、技术栈无关，**支持两边做完后自动同步与双向审阅收敛（直至达成 ≥ 95% 一致），直接复用本地 `codex` CLI 登录态且对日常 Codex 对话 0 侵入**。

## 项目介绍

**`agy-codex-workflow`** 是一套面向日常工程开发的**跨模型双 Agent 协作协议与 Antigravity Skill**。它把 **Antigravity** 与 **OpenAI Codex CLI** 按各自优势明确分工，并内置**双向自动同步与 95% 一致性审阅闭环**：

- **Antigravity 做主控与审美担当**：负责需求对齐、架构规划、任务拆解、**前端页面与 UI/UX 设计**、**极小快改**，以及对 Codex 产出的独立验收。
- **Codex CLI 做重型工程执行与独立只读审阅**：负责后端服务、核心逻辑与算法、多文件重构、CLI/脚本工具、接口联调与自动化测试；同时在 Antigravity 完成前端 UI / 重要架构 ADR / 非极小代码改动后，以只读沙箱独立审阅并打分。

### 为什么做成纯 CLI 极简版？

在同时使用多个 AI 编程工具时，常见 4 个痛点：
1. **单模型通吃效率低**：让偏工程的模型画前端 UI 往往审美一般；让主对话直接改大段多文件代码又容易拉长上下文、增加跑偏风险。
2. **手动跨客户端交接与单向盲区**：人工复制改动与测试结果容易丢上下文；而且只让一方审另一方，主 Agent 自己写的前端/架构缺少独立工程交叉检验。
3. **重型脚本/框架维护负担高**：外围包装上千行编排代码后，一旦 `codex-cli` 参数升级就要反复修脚手架，开源用户也不愿先审计大段脚本再授权运行。
4. **缺少边界、成本与收敛控制**：开放权限下模型可能改到不该动的文件，小改动易默认拉满最高推理，且无量化门槛的来回审阅容易死循环。

`agy-codex-workflow` v3.1 彻底去掉了所有编排脚本，只保留 **「项目内轻量 `.ai/` 任务工单 + `SKILL.md` 规范的原生 `codex` CLI 命令 + 双向 100 分制 95% 收敛协议」**：中文需求、同步摘要与返工意见统一落盘 ASCII 文件名的工单，命令行仅通过管道传 100% 纯 ASCII 英文短句给 `-`，天然跨平台且 1 分钟即可看懂全部源码。

> 如果你需要带 Python 自动 `.env` 哈希越界拦截与硬退出码的旧版脚本，仓库已保留标签 [`v2.0.0-py`](https://github.com/807454213/agy-codex-workflow/tree/v2.0.0-py) 供随时切回。

### 适用场景

- 同时使用 **Antigravity** 与 **OpenAI Codex（ChatGPT 订阅或 API）** 的个人开发者或小团队。
- 希望把 **规划 / 前端视觉 / 验收** 与 **重编码 / 重构 / 独立工程审阅** 解耦，并通过自动化双向审阅把交付质量收敛到 `≥ 95%` 一致。
- 既有全新项目（直接复制 `.ai/` 模板），也有老仓库（标记区块无损追加规则，不覆盖原有 `GEMINI.md` / `AGENTS.md`）。

### 协作与双向 95% 收敛流程图

```text
用户提出需求
   │
   ▼
Antigravity（主 Agent）── Phase 0 目标不明确则多轮提问收敛 → 一次性确认理解 ──┐
   │                                              │
   ├── 极小快改（typo / 1 行文案）与常规拆单 ──► Antigravity 直接完成（默认跳过双向审阅省额度）
   │
   ├── 前端页面与 UI/UX / 重要架构 ADR / 多行直接代码（Flow B）
   │      │  记录 base_head → 完成改动 → 写工单「## 同步摘要」与自评（review_round = 1）
   │      ▼
   │   自动调只读 Codex（codex exec -s read-only）检查 git status / diff / 未跟踪文件并打分
   │      ├── 异常/输出无效 ──► blocked + 写 .ai/review.md (ESCALATED)
   │      ├── 0 未决 P0/P1 且 min(双评分) ≥ 95 ──► CONSENSUS_PASS（.ai/review.md + done）
   │      └── 未达标 ──► 修复 P0/P1 与提分 P2 → codex exec resume 增量复审（最多 3 轮，停滞熔断）
   │
   └── 后端 / 核心逻辑 / 多文件重构 / 测试（Flow A）
          │  记录 base_head → 写 .ai/tasks/TASK-NNN-<ascii-slug>.md → 调原生 codex exec [--worktree]
          ▼
       Codex 完成并输出「同步摘要 + 自评」→ 有效性门禁 → Antigravity 核查真实 git 状态与未跟踪文件打分
          ├── 异常/越界/阻塞 ──► blocked + 写 .ai/review.md (ESCALATED)
          ├── 0 未决 P0/P1 且 min(双评分) ≥ 95 ──► CONSENSUS_PASS（.ai/review.md + done）
          └── 未达标 ──► 追加「## 返工反馈」→ codex exec resume 同线程修复复审（最多 3 轮，停滞熔断）
```

---

## 核心特性

- **真正零依赖、全透明**：整个仓库仅 12 个纯文本文件，0 行 Python / PowerShell 脚本，原生命令一眼可见。
- **双向自动同步 + 95% 一致性收敛**：无论哪边完成非极小改动，都会自动同步摘要至工单并由另一方基于真实 `git status` / `git diff <base_head>` / 未跟踪文件（非 Git 仓设为 `base_head: "N/A"` 并直读目标文件）独立按 100 分制审阅，循环收敛直至 `0 未决 P0/P1 且 min(双方评分) ≥ 95`（极小单点快改与常规拆单默认跳过）。
- **确定性决策树（防死循环、防玄学打分、防审美互撕）**：
  - 统一 5 维度 100 分制 + `P0/P1` 一票否决；无 `P0/P1` 但 `< 95` 分时必须给出可执行的提分 `P2` 项。
  - 统一停滞指标：`consensus_metric(k) = min(执行方自评, 审阅方评分)`，按「有效性门禁 → 通过门禁 → 3 轮上限 → 停滞/重复分歧熔断（仅 `k ≥ 2`）→ 返工复审」严格顺序判定；熔断必写 `ESCALATED` 到 `.ai/review.md`。
  - 领域裁决权分离：前端视觉/审美由 Antigravity 拍板，Codex 不对纯审美发 `P0/P1` 阻断；工程/算法以实测证据为准。
  - **增量复审 & 逐轮留痕**：第 2 轮起只复核未关闭项与本轮改动，产物按 `-r1`/`-r2`/`-r3` 独立落盘不覆盖。
- **目标澄清 + 动手前确认门禁**：若目标或验收范围不明确，先通过**多轮聚焦提问**（每轮 2～4 个关键问题、带推荐选项）缩小到可验收范围；清晰后再一次确认目标、非目标、分工与推理档位，确认后自动走完派发与双向收敛循环。
- **4 档推理分层 & 返工升档**：每次派发显式传 `-c model_reasoning_effort=low|medium|high|ultra`（默认 `medium`），返工可动态升档。
- **中文零乱码 & 防非交互阻塞**：工单文件名用 ASCII kebab-case、正文用中文，纯 ASCII 英文短句通过管道传给 `-`，彻底避开 Windows PowerShell 5.1 默认 `us-ascii` 管道乱码与非 TTY stdin 阻塞。
- **随时手动接管 & 老项目无损接入**：持久化 `codex_thread_id` / `review_thread_id`；`GEMINI.md` / `AGENTS.md` 用 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记区块追加与原地升级，工单模板平滑补充新字段。
- **对日常 Codex 对话 0 侵入，且支持可选 Codex 侧开启项目**：默认仅安装到 Antigravity 专属目录 `~/.gemini/config/skills/`（不污染 `~/.agents/skills/`）；如需从 Codex 桌面端/CLI 直接用 `$agy-codex-workflow` 初始化并开启项目，可按需额外联接到 `~/.codex/skills/`（内置防套娃守卫，且模板 `AGENTS.md` 仅在执行工单或受派审阅时生效）。

---

## 环境要求

- **Antigravity**（主 Agent）
- **Git**（强烈推荐；用于基线 diff 核查与 `--worktree` 并行隔离；非 Git 目录仅支持直接文件核查兜底）
- **OpenAI Codex CLI**（已在 `PATH` 中且完成登录，可通过 `codex --version` 与 `codex login status` 验证）

---

## 快速部署（推荐：复制提示词给 Antigravity）

直接把下面整段提示词发给 **Antigravity**，它会自动完成环境检查、拉取仓库、目录联接/软链安装与校验：

```text
请帮我部署并安装 agy-codex-workflow 工作流（仓库地址：https://github.com/807454213/agy-codex-workflow.git）：

1. 先检查本机环境：git --version、codex --version 与 codex login status。如果有缺失或未登录，先告诉我。
2. 将仓库 git clone 到一个持久化目录（不要放临时目录，因为安装使用目录联接/软链）：
   - Windows 默认：~/agy-codex-workflow（或 %USERPROFILE%\.local\share\agy-codex-workflow）
   - macOS / Linux 默认：~/.local/share/agy-codex-workflow
   （如果目录已存在该仓库，执行 git pull --ff-only 更新即可。）
3. 将仓库内的 skills/agy-codex-workflow 联接到 Antigravity 专属全局目录 ~/.gemini/config/skills/agy-codex-workflow（不要安装到 ~/.agents/skills/，以免影响日常 Codex 对话）：
   - Windows：若目标已存在旧联接点，先用 cmd /c rmdir 安全移除（严禁 Remove-Item -Recurse），再用 cmd /c mklink /J 创建免管理员 Junction。
   - macOS / Linux：使用 ln -sfn 创建符号链接。
4. 校验 ~/.gemini/config/skills/agy-codex-workflow/SKILL.md 可读，并确认 ~/.agents/skills/agy-codex-workflow 不存在。
5. 完成后告诉我安装路径，并提醒我新开一个 Antigravity 会话加载该 Skill。
```

<details>
<summary>English Quick-Deploy Prompt for Antigravity</summary>

```text
Please install the agy-codex-workflow skill from https://github.com/807454213/agy-codex-workflow.git:

1. Check prerequisites: `git --version`, `codex --version`, and `codex login status`. Report anything missing.
2. Clone the repo into a persistent folder (do not use `/tmp`, since junction/symlink install points to it), e.g. `~/.local/share/agy-codex-workflow` (or `git pull --ff-only` if already cloned).
3. Link `skills/agy-codex-workflow` into Antigravity's global skills directory `~/.gemini/config/skills/agy-codex-workflow` (leaving `~/.agents/skills/` untouched so regular Codex chats are unaffected):
   - Windows: remove any existing junction safely with `cmd /c rmdir` (never `Remove-Item -Recurse`), then link via `cmd /c mklink /J`.
   - macOS / Linux: link via `ln -sfn`.
4. Verify `~/.gemini/config/skills/agy-codex-workflow/SKILL.md` exists and `~/.agents/skills/agy-codex-workflow` does not exist.
5. Summarize the installed path and remind me to start a new Antigravity conversation to activate the skill.
```

</details>

**安装后如何开始用？**
- **从 Antigravity 开始**：新开一个 Antigravity 会话，进入任意项目工作区，直接说：
  > 「用 `agy-codex-workflow` 初始化当前项目，然后我们开始做：`<你的需求>`」
- **从 Codex 开启项目**（需先配置下方可选的 `~/.codex/skills/` 联接）：在 Codex 桌面端/CLI 打开项目目录，直接说：
  > 「`$agy-codex-workflow` 初始化并开启当前项目（我们的目标是：`<简要目标>`）」
  Codex 会自动初始化 `.ai/`、无损追加规则区块、探测技术栈预填 `.ai/brief.md`，并输出可直接复制给 Antigravity 的接力提示（附 `codex://threads/<uuid>` 桌面端可见联动指引）；随后切到 Antigravity 发起规划、前端设计与自动审阅闭环（Codex 侧严禁套娃调用 `codex exec`）。

---

## 手动安装 / 更新 / 安全卸载

### Windows（PowerShell，无需管理员权限）

```powershell
# 1. 克隆到持久化目录
$repo = "$env:USERPROFILE\.local\share\agy-codex-workflow"
git clone https://github.com/807454213/agy-codex-workflow.git $repo

# 2. 创建 Junction 联接到 Antigravity 专属全局目录
$skillsDir = "$env:USERPROFILE\.gemini\config\skills"
New-Item -ItemType Directory -Path $skillsDir -Force | Out-Null
cmd /c mklink /J "$skillsDir\agy-codex-workflow" "$repo\skills\agy-codex-workflow"

# 2b.（可选）同时联接到 Codex 专属目录，支持在 Codex 中用 $agy-codex-workflow 开启/初始化项目
$codexSkillsDir = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Path $codexSkillsDir -Force | Out-Null
cmd /c mklink /J "$codexSkillsDir\agy-codex-workflow" "$repo\skills\agy-codex-workflow"

# 3. 后续更新（联接模式下 pull 后自动全局生效）
git -C $repo pull --ff-only

# 4. 安全卸载（仅移除联接点，绝不删除源仓库；Windows PowerShell 5.1 严禁对 Junction 用 Remove-Item -Recurse）
cmd /c rmdir "$skillsDir\agy-codex-workflow"
# 如安装了可选 Codex 侧联接：
cmd /c rmdir "$codexSkillsDir\agy-codex-workflow"
```

### macOS / Linux

```bash
# 1. 克隆到持久化目录
REPO="$HOME/.local/share/agy-codex-workflow"
git clone https://github.com/807454213/agy-codex-workflow.git "$REPO"

# 2. 创建软链接到 Antigravity 专属全局目录
mkdir -p "$HOME/.gemini/config/skills"
ln -sfn "$REPO/skills/agy-codex-workflow" "$HOME/.gemini/config/skills/agy-codex-workflow"

# 2b.（可选）同时联接到 Codex 专属目录，支持在 Codex 中用 $agy-codex-workflow 开启/初始化项目
mkdir -p "$HOME/.codex/skills"
ln -sfn "$REPO/skills/agy-codex-workflow" "$HOME/.codex/skills/agy-codex-workflow"

# 3. 后续更新
git -C "$REPO" pull --ff-only

# 4. 安全卸载
rm "$HOME/.gemini/config/skills/agy-codex-workflow"
# 如安装了可选 Codex 侧联接：
rm -f "$HOME/.codex/skills/agy-codex-workflow"
```

---

## 双向 95% 审阅收敛协议

### 100 分评审维度与决策顺序

| 维度 | 满分 | 核查重点 |
|---|---|---|
| 需求契合度 | 30 | 是否完整覆盖目标、实施要求与验收标准 |
| 正确性与边界 | 25 | 逻辑正确性、空值/异常处理、安全与回归风险 |
| 范围与架构合规 | 15 | 是否遵守 `allowed_paths`、`forbidden_paths` 与已确认 ADR |
| 验证充分性 | 15 | `verify_commands` / 测试是否真实执行并如实汇报 |
| 工程与视觉质量 | 15 | 代码清晰可维护性，或前端布局/交互/视觉完成度 |

记第 `k` 轮（`k ∈ {1, 2, 3}`）的收敛指标为 **`consensus_metric(k) = min(执行方自评, 审阅方评分)`**，每轮结束后严格按顺序判定：
1. **有效性门禁**：CLI 非零退出、报告为空、上报 `blocked`/`needs_input`/越界请求或发生未授权改动 → 立即转 `blocked`，向 `.ai/review.md` 追加 `ESCALATED` 记录并上报用户。
2. **通过门禁**：**`0` 未决 `P0`/`P1`** 且 **`consensus_metric(k) ≥ 95`** → 自动签收（写 `CONSENSUS_PASS` 到 `.ai/review.md`，工单设 `done`）。
3. **轮次熔断**：`review_round ≥ 3` → 停下转 `blocked`、写 `ESCALATED` 交用户终裁（严格最多 3 轮）。
4. **停滞熔断（仅 `review_round ≥ 2`）**：`consensus_metric(k) ≤ consensus_metric(k-1)` 或同类分歧重复 → 提前转 `blocked`、写 `ESCALATED` 交用户终裁。
5. **返工复审**：落实所有未决 `P0`/`P1` 与提分 `P2` 项，进入第 `k + 1` 轮增量复审（产物使用 `-r2` / `-r3` 后缀避免覆盖）。

---

## 角色分工与推理档位

### 角色分工

| 任务类型 | 负责方（`owner`） | 双向 95% 审阅 | 说明 |
|---|---|---|---|
| 极小单点快改（typo / 1 行文案）与常规拆单 | Antigravity | 默认跳过 | 直接完成，省额度 |
| **前端页面设计与 UI/UX 实现** | Antigravity | **自动（Flow B：Codex 只读审阅）** | 视觉审美由 Antigravity 拍板，Codex 审交互/性能/a11y/代码缺陷 |
| **重要架构设计 / 新 ADR / 多行直接改动** | Antigravity | **自动（Flow B：Codex 只读审阅）** | 独立核查架构边界、风险与一致性 |
| 后端/核心业务、算法、多文件重构 | Codex | **自动（Flow A：Antigravity 独立审阅）** | 严格按工单 `allowed_paths` 编码与自测 |
| CLI/脚本、接口联调逻辑、测试套件 | Codex | **自动（Flow A：Antigravity 独立审阅）** | 除非工单明确授权，不擅自改动既有前端视觉样式 |

### 4 档推理选型（`-c model_reasoning_effort=...`）

| 档位 | 参数值 | 适用场景 |
|---|---|---|
| `fast` | `low` | 模板化改动、简单工具函数、常规单测、轻量快审 |
| `standard` *(默认)* | `medium` | 常规功能/接口开发、普通 Bug 修复、标准双向审阅 |
| `deep` | `high` | 跨多文件重构、并发/状态机、复杂联调或较难排查的问题 |
| `ultra` | `ultra` | 核心算法、极难定位的根因排查、高风险底层改动 |

> 返工 `resume` 时如初版档位未定位根因，可动态升一档（如 `medium` → `high`）。

---

## 原生 CLI 核心命令

> 注意：工单文件名请使用 **ASCII kebab-case**（如 `TASK-001-example.md`，标题与正文写中文），执行前替换所有 `<...>` 占位符，确保管道左侧为 100% 纯 ASCII 字符串以兼容 Windows PowerShell 5.1 默认 `us-ascii` `$OutputEncoding`。

### Flow A：Codex 执行 → 自动同步 → Antigravity 审阅收敛

```powershell
# 1. Round 1 派活（中文要求写入工单，纯 ASCII 英文短句通过管道传给 -）
"Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Respect allowed_paths/forbidden_paths, run verify_commands, and output a structured sync summary with: status (done/blocked/needs_input), 0-100 self-score across the 5 rubric dimensions, changed files, verification results, risks, and any out-of-scope requests." | codex exec -C . --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl

# 2. Round 2 未达 95% 时同线程返工续聊（意见先写入工单「## 返工反馈」；Round 3 用 -r3.*）
"Read the latest rework feedback section in .ai/tasks/TASK-001-example.md, fix all open P0/P1 and listed P2 items within allowed_paths, re-run verify_commands, and output an updated sync summary with your revised 0-100 self-score." | codex exec resume <codex_thread_id> --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-r2.md - > .ai/runs/TASK-001-r2.jsonl
```

### Flow B：Antigravity 执行 → 自动同步 → Codex 只读审阅收敛

```powershell
# 1. Round 1 只读独立审阅（Antigravity 先把改动与自评写入工单「## 同步摘要」；非 Git 目录设 base_head 为 N/A 并加 --skip-git-repo-check）
"Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short, git diff <base_head> (compare against .ai/runs/TASK-001-pre.patch if present; if base_head is N/A, inspect files listed in the sync summary directly), and read any untracked files listed in git status directly. Perform an independent read-only review using the 100-point rubric (Requirements 30, Correctness 25, Scope/ADR 15, Verification 15, Quality 15). Respect Antigravity's visual/UI aesthetic authority (only raise P0/P1 on real bugs, broken UX/a11y, perf, or scope/logic defects). If total score < 95 with 0 P0/P1, list concrete P2 items that lift the score to >= 95. Output: total score (0-100) with 5-dimension breakdown, numbered P0/P1/P2/nit findings with file:line, and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl

# 2. Round 2 同线程增量复审（先留存 .ai/runs/TASK-001-r1.diff，修复并更新「## 同步摘要」后调用；Round 3 用 -review-r3.*）
"Read the updated sync summary in .ai/tasks/TASK-001-example.md, inspect git status --short, compare current git diff <base_head> against .ai/runs/TASK-001-r1.diff (or inspect updated files directly if base_head is N/A), and read the files updated in this round. Perform an incremental read-only re-review ONLY on previously open items and newly changed lines (do not invent unrelated nits). Output updated 0-100 score, remaining open P0/P1/P2 items (with concrete score-lifting items if < 95), and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec resume <review_thread_id> -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r2.md - > .ai/runs/TASK-001-review-r2.jsonl
```

> macOS / Linux（bash / zsh）下把管道左侧改为 `printf '%s\n' "..." | codex exec ... -` 即可。另可用 `codex exec review --uncommitted -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=low -o .ai/runs/quick-review.md` 做无工单快速 diff 审查。

- **桌面端可见模式（在 Codex 桌面端实时可见协作过程）**：`codex exec` 新建的线程标记为 `source = 'exec'`，默认不会出现在 Codex 桌面端侧边栏；且桌面端打开的活跃线程被占用时，直接 `codex exec resume` 会报 `already has an active writer` 写锁冲突。如希望在桌面端侧边栏实时看到每轮派活或审阅过程：
  1. 先在 Codex 桌面端打开项目（`codex app .`）新建一条对话，并把 `codex://threads/<uuid>` 发给 Antigravity。
  2. Antigravity 使用官方 **`codex queue --thread <uuid> --resume --message "<纯 ASCII 短指令>"`** 实时投递给桌面端执行（桌面端立即显示并运行），随后从 `~/.codex/sessions/**/*<uuid>*.jsonl` 新增的 `task_complete` 事件读取回复。
  3. *说明*：`codex queue` 沿用该桌面端线程自身的模型、推理档位与沙箱配置（若需强制 OS 只读沙箱或按轮指定推理档位，仍使用默认 `codex exec` 后台模式）。
- **多任务并行隔离**：确保多个工单的 `allowed_paths` 严格无交集，在 `codex exec` 追加 `--worktree`；前后用 `git worktree list` 定位新 worktree，验收合并后用 `git worktree remove <path>` 清理。
- **手动接管与查看历史**：`codex exec` 生成的后台线程可在终端用 `codex resume --include-non-interactive --all <thread_id>` 交互式进入（或直接阅读 `.ai/runs/*.md`）；桌面端原生线程可直接打开 `codex://threads/<thread_id>`。手动改完后在 Antigravity 发一句「同步审阅 TASK-NNN」即可继续自动收敛闭环。

---

## 权限模式与安全说明

| 场景 | `codex exec` 参数 | `codex exec resume` 参数 | 说明 |
|---|---|---|---|
| 受信任的 Git 仓库 *(默认 `open`)* | `--dangerously-bypass-approvals-and-sandbox` | `--dangerously-bypass-approvals-and-sandbox` | 全开放、零审批中断；**仅用于受信任且有 Git 管理的仓库** |
| 敏感/生产仓库 *(推荐沙箱)* | `--approve-for-me` | `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` | 操作系统级工作区写沙箱 + 自动审批，事前防线更可靠 |
| 严格隔离写入 | `-s workspace-write` | `-c sandbox_mode=workspace-write` | 仅允许写入工作区 |
| 只读审阅（Flow B 固定） | `-s read-only -c approval_policy=never` | `-c sandbox_mode=read-only -c approval_policy=never` | 严格只读沙箱，零写入风险且不触发交互式审批拒绝 |

---

## 仓库结构

全仓库仅 **12 个纯文本文件**，零脚本、零构建步骤：

```text
agy-codex-workflow/
├── LICENSE                                # MIT 开源协议
├── README.md                              # 项目说明、一键部署提示词与命令速查
├── GEMINI.md / AGENTS.md                  # 本仓库自身维护规则
├── .gitignore
└── skills/
    └── agy-codex-workflow/                # 完全自包含、零脚本 Skill 包
        ├── SKILL.md                       # Antigravity 主 Agent 运行手册（v3.1）
        └── assets/
            └── project-template/          # 目标项目轻量模板
                ├── GEMINI.md              # 含 START/END 标记区块（v3.1.2）
                ├── AGENTS.md              # 含 START/END 标记区块 + 执行/审阅双角色规范
                └── .ai/
                    ├── brief.md           # 项目目标、约束与默认偏好
                    ├── decisions.md       # 架构决策记录（ADR）
                    ├── review.md          # 独立验收与一致率日志
                    └── tasks/
                        └── TASK-TEMPLATE.md
```

---

## 常见问题（FAQ）

**Q1：安装后会影响我在 Codex 桌面端 / IDE / CLI 里的日常对话吗？**
不会。默认只安装到 Antigravity 专属的 `~/.gemini/config/skills/`，不会写入 `~/.agents/skills/` 或 `~/.codex/config.toml`。即便额外启用了可选的 `~/.codex/skills/` 联接以支持在 Codex 侧用 `$agy-codex-workflow` 开启项目，Skill 描述也严格收紧为仅在显式点名或处理 `.ai/` 工单时触发，不会干扰普通问答与日常编码；已初始化仓库的 `AGENTS.md` 也仅在执行工单或受派审阅时生效。

**Q2：为什么 `codex exec` 跑出来的对话在 Codex 桌面端侧边栏看不到？如何让它在桌面端可见？**
`codex exec` 创建的会话在本地数据库中标记为非交互来源（`source = 'exec'`），Codex 桌面端侧边栏默认只展示交互式来源（如桌面端新建的 `vscode` 会话），因此会自动隐藏 `exec` 线程。
- **查看已有 `exec` 会话**：在终端运行 `codex resume --include-non-interactive --all <thread_id>`（不加 ID 可打开官方交互选择器），或直接阅读 `.ai/runs/` 下的 Markdown 报告。
- **让后续协作在桌面端侧边栏实时可见**：先在 Codex 桌面端添加并打开该项目（`codex app .`），新开一条对话并把 `codex://threads/<uuid>` 发给 Antigravity；之后 Antigravity 通过官方 **`codex queue --thread <uuid> --resume --message "..."`** 向这条活跃桌面端线程投递指令（避免直接 `codex exec resume` 触发 `already has an active writer` 写锁冲突），你在桌面端即可实时看到全过程并随时插话接管。

**Q3：如果我在 Codex 桌面端手动做完了修改，怎么触发自动同步审阅？**
Codex 桌面端独立聊天结束后无法在后台唤醒空闲的 Antigravity 窗口；回到 Antigravity 只需发一句「同步审阅 TASK-NNN」，Antigravity 就会自动核查 `git status` / `git diff` 并启动 95% 收敛循环。

**Q4：新开 Antigravity 会话后如果没有自动识别 `agy-codex-workflow` 怎么办？**
在 `~/.gemini/config/skills.json` 中显式注册目录即可：
```json
{
  "entries": [
    { "path": "~/.gemini/config/skills" }
  ]
}
```

**Q5：如果想用回之前的 Python 调度脚本版怎么办？**
本仓库通过 Git tag 完整保留了 v2 Python 版：
```bash
git checkout v2.0.0-py
```

---

## License

[MIT](LICENSE)
