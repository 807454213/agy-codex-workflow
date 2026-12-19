# agy-codex-workflow

> **Antigravity ↔ OpenAI Codex** 对等双 Agent 纯 CLI 极简协作工作流（v4.0）。
> **无固定主从、无固定工种分工**（仅在你指定或模型推荐并获同意时拆分）、**零脚本、零 Python、零第三方依赖**、跨平台（Windows / macOS / Linux），**支持任意一方做完后自动同步并由另一方独立审阅收敛至 ≥ 95% 一致，复用本地 `codex` 登录态且对日常对话 0 侵入**。

## 项目介绍

**`agy-codex-workflow`** 是一套面向日常工程开发的**跨模型对等双 Agent 协作协议与共用 Skill**。Antigravity 与 OpenAI Codex 作为**对等协作者**，不再硬性绑定谁做规划、谁做前端或谁做后端：

- **默认由当前模型直接干活**：你在哪个模型里下发需求，默认就由它直接推进，不制造多余的来回派单。
- **按需动态分工**：仅当你**显式指定分工**（如“前端你来、后端交给 Codex”或“这个模块派给 Codex 并行做”），或模型在开工前提出**推荐分工并经你同意**时，才按任务拆分 `owner`。
- **默认互为独立审阅方**：无论哪一边完成非极小改动，都通过 `.ai/` 同步摘要，由另一边基于真实 `git diff` 按 100 分制独立审阅，循环收敛直至 `0 未决 P0/P1 且 min(双方评分) ≥ 95`（极小单点快改默认跳过省额度）。

### 为什么做成 v4 纯 CLI 对等极简版？

在同时使用多个 AI 编程工具时，常见 4 个痛点：
1. **硬编码角色分工太僵硬**：固定“A 只写前端、B 只写后端”反而会限制灵活度；很多任务直接由当前模型一气呵成更快，真正需要的是**随时可按需分工 + 跨模型交叉把关**。
2. **手动跨客户端交接容易丢上下文**：人工来回复制背景、改动与测试结果既繁琐又容易遗漏边界。
3. **重型脚本/框架维护负担高**：外围包装上千行编排代码后，一旦 `codex-cli` 参数升级就要反复修脚手架，开源用户也不愿先审计大段脚本再授权运行。
4. **缺少边界、成本与收敛控制**：目标模糊直接盲干容易返工；无量化门槛的来回审阅又容易陷入死循环或风格互撕。

`agy-codex-workflow` v4 彻底去掉了编排脚本与固定主从限制，只保留 **「项目内轻量 `.ai/` 任务工单 + `SKILL.md` 规范的原生 `codex` CLI / `codex queue` 命令 + 双向 100 分制 95% 收敛协议」**：中文内容写进 ASCII 文件名的工单，命令行仅传 100% 纯 ASCII 英文短句，1 分钟即可读懂全部源码。

> 历史版本留档：需回看旧版固定主从纯 CLI 可切 [`v3.1.2`](https://github.com/807454213/agy-codex-workflow/tree/v3.1.2)，需回看早期 Python 调度脚本版可切 [`v2.0.0-py`](https://github.com/807454213/agy-codex-workflow/tree/v2.0.0-py)。

### 适用场景

- 同时使用 **Antigravity** 与 **OpenAI Codex（ChatGPT 订阅或 API）** 的个人开发者或小团队。
- 希望两个模型**自由灵活切换、按需分工，并自动互相审阅把关至 ≥ 95% 一致**。
- 既有全新项目（从 Antigravity 或 Codex 任一端初始化），也有老仓库（标记区块无损追加规则，不覆盖原有 `GEMINI.md` / `AGENTS.md`）。

### 对等协作与双向 95% 收敛流程图

```text
用户提出需求（Antigravity 或 Codex 任一端均可发起）
   │
   ▼
Phase 0：目标不明确则多轮聚焦提问收敛 → 一次性确认理解与可选分工建议
   │
   ├── 极小快改（typo / 1 行文案）──► 当前模型直接完成（默认跳过双向审阅省额度）
   │
   ├── 由 Antigravity 执行（Flow B）
   │      │  开工前记录 base_head → 完成改动 → 写工单「## 同步摘要」与自评（review_round = 1）
   │      ▼
   │   自动调只读 Codex（codex exec -s read-only，或桌面端可见模式 codex queue）独立审阅
   │      ├── 异常/输出无效 ──► blocked + 写 .ai/review.md (ESCALATED)
   │      ├── 0 未决 P0/P1 且 min(双评分) ≥ 95 ──► CONSENSUS_PASS（.ai/review.md + done）
   │      └── 未达标 ──► 修复 P0/P1 与提分 P2 → 同线程增量复审（最多 3 轮，停滞熔断）
   │
   └── 由 Codex 执行（Flow A：Antigravity 派发，或在 Codex 内直接完成）
          │  开工前记录 base_head → 写 .ai/tasks/TASK-NNN-<ascii-slug>.md → 执行并输出同步摘要与自评
          ▼
       Antigravity 独立核查真实 git diff / 未跟踪文件并打分（Codex 侧直做完后在 Antigravity 喊「同步审阅 TASK-NNN」）
          ├── 异常/越界/阻塞 ──► blocked + 写 .ai/review.md (ESCALATED)
          ├── 0 未决 P0/P1 且 min(双评分) ≥ 95 ──► CONSENSUS_PASS（.ai/review.md + done）
          └── 未达标 ──► 追加「## 返工反馈」→ codex exec resume / codex queue 同线程修复复审（最多 3 轮，停滞熔断）
```

---

## 核心特性

- **无固定主从、无固定工种分工**：Antigravity 与 Codex 地位对等，默认由当前收到需求的模型直接完成；仅在你显式指定或模型推荐并获同意时拆分任务。
- **真正零依赖、全透明**：整个仓库仅 12 个纯文本文件，0 行 Python / PowerShell 脚本，原生命令一眼可见。
- **目标澄清 + 动手前确认门禁**：目标或验收标准不明确时，先通过**多轮聚焦提问**（每轮 2～4 个关键问题、带推荐选项）缩小到可验收范围；清晰后再一次确认并自动推进全流程。
- **双向自动同步 + 95% 一致性收敛**：无论哪边完成非极小改动，都会同步摘要至工单并由另一方基于真实 `git status` / `git diff <base_head>` / 未跟踪文件（非 Git 仓设为 `base_head: "N/A"` 并直读目标文件）独立按 100 分制审阅，循环收敛直至 `0 未决 P0/P1 且 min(双方评分) ≥ 95`（极小单点快改默认跳过）。
- **确定性决策树（防死循环、防玄学打分、防风格互撕）**：
  - 统一 5 维度 100 分制 + `P0/P1` 一票否决；无 `P0/P1` 但 `< 95` 分时必须给出可执行的提分 `P2` 项。
  - 统一停滞指标：`consensus_metric(k) = min(执行方自评, 审阅方评分)`，按「有效性门禁 → 通过门禁 → 3 轮上限 → 停滞/重复分歧熔断（仅 `k ≥ 2`）→ 返工复审」严格顺序判定；熔断必写 `ESCALATED` 到 `.ai/review.md`。
  - **主观风格裁决权归本次 `owner`**：谁负责实现该任务，谁对纯主观风格/命名偏好有默认决定权；审阅方只对真实缺陷、需求偏差、边界/安全/性能/可访问性、ADR 冲突或越界提 `P0`/`P1`。
  - **增量复审 & 逐轮留痕**：第 2 轮起只复核未关闭项与本轮改动，产物按 `-r1`/`-r2`/`-r3` 独立落盘不覆盖。
- **4 档推理分层 & 桌面端实时可见**：调用 Codex CLI 显式传 `-c model_reasoning_effort=low|medium|high|ultra`（返工可升档）；支持 `codex queue` 实时投递到 Codex 桌面端可见线程。
- **中文零乱码 & 老项目无损升级**：工单文件名用 ASCII kebab-case、正文用中文，管道传 100% 纯 ASCII 英文短句给 `-`；`GEMINI.md` / `AGENTS.md` 通过 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记区块无损追加与升级。
- **对日常对话 0 侵入，两端均可开启项目**：默认联接到 `~/.gemini/config/skills/`，按需可选联接到 `~/.codex/skills/`（支持在 Codex 用 `$agy-codex-workflow` 初始化项目，内置防套娃守卫，且不污染 `~/.agents/skills/`）。

---

## 环境要求

- **Antigravity**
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
3. 将仓库内的 skills/agy-codex-workflow 联接到 Antigravity 专属全局目录 ~/.gemini/config/skills/agy-codex-workflow（不要安装到 ~/.agents/skills/）；如果我希望在 Codex 里也能用 $agy-codex-workflow 开启项目，同时联接到 ~/.codex/skills/agy-codex-workflow：
   - Windows：若目标已存在旧联接点，先用 cmd /c rmdir 安全移除（严禁 Remove-Item -Recurse），再用 cmd /c mklink /J 创建免管理员 Junction。
   - macOS / Linux：使用 ln -sfn 创建符号链接。
4. 校验安装目录中的 SKILL.md 可读，并确认 ~/.agents/skills/agy-codex-workflow 不存在。
5. 完成后告诉我安装路径，并提醒我新开会话加载该 Skill。
```

<details>
<summary>English Quick-Deploy Prompt for Antigravity</summary>

```text
Please install the agy-codex-workflow skill from https://github.com/807454213/agy-codex-workflow.git:

1. Check prerequisites: `git --version`, `codex --version`, and `codex login status`. Report anything missing.
2. Clone the repo into a persistent folder (do not use `/tmp`, since junction/symlink install points to it), e.g. `~/.local/share/agy-codex-workflow` (or `git pull --ff-only` if already cloned).
3. Link `skills/agy-codex-workflow` into `~/.gemini/config/skills/agy-codex-workflow` (and optionally `~/.codex/skills/agy-codex-workflow` if I also want to bootstrap projects from Codex; leave `~/.agents/skills/` untouched):
   - Windows: remove any existing junction safely with `cmd /c rmdir` (never `Remove-Item -Recurse`), then link via `cmd /c mklink /J`.
   - macOS / Linux: link via `ln -sfn`.
4. Verify `SKILL.md` is readable in the installed path(s) and `~/.agents/skills/agy-codex-workflow` does not exist.
5. Summarize the installed path(s) and remind me to start a new conversation to activate the skill.
```

</details>

**安装后如何开始用？**
- **从 Antigravity 开始**：新开一个 Antigravity 会话，进入任意项目工作区，直接说：
  > 「用 `agy-codex-workflow` 初始化当前项目，然后我们开始做：`<你的需求>`」
- **从 Codex 开启项目**（需先配置下方可选的 `~/.codex/skills/` 联接）：在 Codex 桌面端/CLI 打开项目目录，直接说：
  > 「`$agy-codex-workflow` 初始化并开启当前项目（我们的目标是：`<简要目标>`）」
  Codex 会初始化 `.ai/`、无损追加对等规则区块、探测技术栈预填 `.ai/brief.md`，并输出可直接复制给 Antigravity 的接力提示（附 `codex://threads/<uuid>` 桌面端可见联动指引）；在 Codex 侧直接做完某项工单后，在 Antigravity 发一句「同步审阅 `TASK-NNN`」即可完成交叉审阅（Codex 侧严禁套娃调用 `codex exec`）。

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

## 动态分工与双向 95% 审阅收敛协议

### 动态分工规则（无固定绑定）

| 情形 | 执行方（`owner`） | 审阅方 | 说明 |
|---|---|---|---|
| 默认（未指定分工） | 当前收到需求的模型 | 另一方模型 | 不强制转派，干完非极小改动后互审 |
| 用户显式指定分工 | 按用户指定（`antigravity` / `codex`） | 另一方模型 | 如“这步交给 Codex”或“两边并行拆分” |
| 模型推荐分工 | 经用户同意的推荐方案 | 另一方模型 | 仅在 Phase 0 提出，用户同意后才生效 |
| 极小单点快改（typo / 1 行文案） | 当前模型 | 默认跳过 | 直接完成，省时间与额度 |

### 100 分评审维度与决策顺序

| 维度 | 满分 | 核查重点 |
|---|---|---|
| 需求契合度 | 30 | 是否完整覆盖目标、实施要求与验收标准 |
| 正确性与边界 | 25 | 逻辑正确性、空值/异常处理、安全与回归风险 |
| 范围与架构合规 | 15 | 是否遵守 `allowed_paths`、`forbidden_paths` 与已确认 ADR |
| 验证充分性 | 15 | `verify_commands` / 测试是否真实执行并如实汇报 |
| 工程与体验质量 | 15 | 代码清晰可维护性，或界面/交互体验完成度 |

记第 `k` 轮（`k ∈ {1, 2, 3}`）的收敛指标为 **`consensus_metric(k) = min(执行方自评, 审阅方评分)`**，每轮结束后严格按顺序判定：
1. **有效性门禁**：CLI 非零退出、报告为空、上报 `blocked`/`needs_input`/越界请求或发生未授权改动 → 立即转 `blocked`，向 `.ai/review.md` 追加 `ESCALATED` 记录并上报用户。
2. **通过门禁**：**`0` 未决 `P0`/`P1`** 且 **`consensus_metric(k) ≥ 95`** → 自动签收（写 `CONSENSUS_PASS` 到 `.ai/review.md`，工单设 `done`）。
3. **轮次熔断**：`review_round ≥ 3` → 停下转 `blocked`、写 `ESCALATED` 交用户终裁（严格最多 3 轮）。
4. **停滞熔断（仅 `review_round ≥ 2`）**：`consensus_metric(k) ≤ consensus_metric(k-1)` 或同类分歧重复 → 提前转 `blocked`、写 `ESCALATED` 交用户终裁。
5. **返工复审**：落实所有未决 `P0`/`P1` 与提分 `P2` 项，进入第 `k + 1` 轮增量复审（产物使用 `-r2` / `-r3` 后缀避免覆盖）。

### Codex CLI 4 档推理选型（`-c model_reasoning_effort=...`）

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
# 1. Round 1 派活（中文要求写入工单，纯 ASCII 英文短句通过管道传给 -；若 Codex 已在桌面端直做完成，跳过此步直接审阅）
"Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Respect allowed_paths/forbidden_paths, run verify_commands, and output a structured sync summary with: status (done/blocked/needs_input), 0-100 self-score across the 5 rubric dimensions, changed files, verification results, risks, and any out-of-scope requests." | codex exec -C . --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl

# 2. Round 2 未达 95% 时同线程返工续聊（意见先写入工单「## 返工反馈」；Round 3 用 -r3.*）
"Read the latest rework feedback section in .ai/tasks/TASK-001-example.md, fix all open P0/P1 and listed P2 items within allowed_paths, re-run verify_commands, and output an updated sync summary with your revised 0-100 self-score." | codex exec resume <codex_thread_id> --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-r2.md - > .ai/runs/TASK-001-r2.jsonl
```

### Flow B：Antigravity 执行 → 自动同步 → Codex 只读审阅收敛

```powershell
# 1. Round 1 只读独立审阅（Antigravity 开工前记录 base_head，完工后写入工单「## 同步摘要」；非 Git 设 base_head 为 N/A 并加 --skip-git-repo-check）
"Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short, git diff <base_head> (compare against .ai/runs/TASK-001-pre.patch if present; if base_head is N/A, inspect files listed in the sync summary directly), and read any untracked files listed in git status directly. Perform an independent read-only review using the 100-point rubric (Requirements 30, Correctness 25, Scope/ADR 15, Verification 15, Quality 15). Respect the task owner's purely subjective style preferences (only raise P0/P1 on real bugs, requirement gaps, broken UX/a11y, perf, ADR conflicts, or scope/logic defects). If total score < 95 with 0 P0/P1, list concrete P2 items that lift the score to >= 95. Output: total score (0-100) with 5-dimension breakdown, numbered P0/P1/P2/nit findings with file:line, and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl

# 2. Round 2 同线程增量复审（先留存 .ai/runs/TASK-001-r1.diff，修复并更新「## 同步摘要」后调用；Round 3 用 -review-r3.*）
"Read the updated sync summary in .ai/tasks/TASK-001-example.md, inspect git status --short, compare current git diff <base_head> against .ai/runs/TASK-001-r1.diff (or inspect updated files directly if base_head is N/A), and read the files updated in this round. Perform an incremental read-only re-review ONLY on previously open items and newly changed lines (do not invent unrelated nits). Output updated 0-100 score, remaining open P0/P1/P2 items (with concrete score-lifting items if < 95), and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec resume <review_thread_id> -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r2.md - > .ai/runs/TASK-001-review-r2.jsonl
```

> macOS / Linux（bash / zsh）下把管道左侧改为 `printf '%s\n' "..." | codex exec ... -` 即可。另可用 `codex exec review --uncommitted -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=low -o .ai/runs/quick-review.md` 做无工单快速 diff 审查。

- **桌面端可见模式（在 Codex 桌面端实时可见协作过程）**：`codex exec` 新建的线程标记为 `source = 'exec'`，默认不会出现在 Codex 桌面端侧边栏；且桌面端打开的活跃线程被占用时，直接 `codex exec resume` 会报 `already has an active writer` 写锁冲突。如希望在桌面端侧边栏实时看到每轮派活或审阅过程：
  1. 先在 Codex 桌面端打开项目（`codex app .`）新建一条对话，并把 `codex://threads/<uuid>` 发给 Antigravity。
  2. Antigravity 使用官方 **`codex queue --thread <uuid> --resume --message "<纯 ASCII 短指令>"`** 实时投递给桌面端执行（桌面端立即显示并运行），随后从 `~/.codex/sessions/**/*<uuid>*.jsonl` 新增的 `task_complete` 事件读取回复。
  3. *说明*：`codex queue` 沿用该桌面端线程自身的模型、推理档位与沙箱配置（若需强制 OS 只读沙箱或按轮指定推理档位，仍使用默认 `codex exec` 后台模式）。
- **多任务并行隔离**：确保多个工单的 `allowed_paths` 严格无交集，在 `codex exec` 追加 `--worktree`；前后用 `git worktree list` 定位新 worktree，验收合并后用 `git worktree remove <path>` 清理。
- **手动接管与查看历史**：`codex exec` 生成的后台线程可在终端用 `codex resume --include-non-interactive --all <thread_id>` 交互式进入（或直接阅读 `.ai/runs/*.md`）；桌面端原生线程可直接打开 `codex://threads/<thread_id>`。在 Codex 侧做完后，在 Antigravity 发一句「同步审阅 `TASK-NNN`」即可继续自动收敛闭环。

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
    └── agy-codex-workflow/                # 完全自包含、零脚本共用 Skill 包
        ├── SKILL.md                       # 对等双 Agent 运行手册（v4.0）
        └── assets/
            └── project-template/          # 目标项目轻量模板
                ├── GEMINI.md              # 对等规则（Antigravity 入口，v4.0.0）
                ├── AGENTS.md              # 对等规则（Codex 入口，v4.0.0）
                └── .ai/
                    ├── brief.md           # 项目目标、约束与协作偏好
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

**Q3：如果我在 Codex 桌面端做完了修改，怎么触发 Antigravity 审阅？**
Codex 目前无法通过命令行唤醒空闲的 Antigravity 窗口；回到 Antigravity 只需发一句「同步审阅 `TASK-NNN`」，Antigravity 就会自动核查 `git status` / `git diff` 并启动 ≥ 95% 收敛循环。

**Q4：新开 Antigravity 会话后如果没有自动识别 `agy-codex-workflow` 怎么办？**
在 `~/.gemini/config/skills.json` 中显式注册目录即可：
```json
{
  "entries": [
    { "path": "~/.gemini/config/skills" }
  ]
}
```

**Q5：如果想回退到早期版本（固定主从纯 CLI 或 Python 调度版）怎么办？**
本仓库通过 Git tag 完整保留了历史版本：
```bash
git checkout v3.1.2      # 固定主从纯 CLI 版
git checkout v2.0.0-py   # Python 调度脚本版
```

---

## License

[MIT](LICENSE)
