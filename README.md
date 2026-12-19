# agy-codex-workflow

> **Antigravity ↔ OpenAI Codex** 对等双向纯 CLI 协作工作流（v4.1）。
> **无固定主从与工种分工、零脚本零依赖、默认 `workspace-write` 沙箱、三档强度（`Quick / Standard / Strict`）、证据优先的独立盲审，以及对称双向原生 CLI（`codex exec` ↔ `agy --print`）**。

## 项目介绍

**`agy-codex-workflow`** 是一套面向日常工程开发的**跨模型对等双 Agent 协作协议与共用 Skill**。Antigravity 与 OpenAI Codex 地位完全对等，两端均可独立开启项目、直接编码，并互相通过原生 CLI 发起只读盲审或按需分工：

- **默认由当前模型直接干活**：你在哪个模型里提需求，默认就由它直接推进，不制造多余转派。
- **按需动态分工**：仅当你**显式指定分工**，或模型在 Phase 0 提出**推荐分工并获你同意**时，才按任务拆分 `owner`。
- **三档流程强度**：告别「一刀切」——微改直接做（`Quick`），日常需求默认 1 轮盲审（`Standard`），架构/重构/高风险走完整确认与最多 3 轮收敛（`Strict`）。
- **真正双向对称 CLI**：不仅 Antigravity 能调 `codex exec / resume / queue`，Codex 也能直接调 `agy --print / --conversation`（双端均内置严格防递归护栏）。

> 完整执行细则、Git/Worktree 边界表与异常恢复规范以 [SKILL.md](skills/agy-codex-workflow/SKILL.md) 为**唯一事实源**。
> 历史版本留档：[`v4.0.0`](https://github.com/807454213/agy-codex-workflow/tree/v4.0.0)（初版对等）、[`v3.1.2`](https://github.com/807454213/agy-codex-workflow/tree/v3.1.2)（固定主从纯 CLI）、[`v2.0.0-py`](https://github.com/807454213/agy-codex-workflow/tree/v2.0.0-py)（Python 脚本版）。

### 协作流程图

```text
用户提出需求（Antigravity 或 Codex 任一端均可发起）
   │
   ▼
Phase 0：目标模糊则多轮聚焦提问收敛 → 选定强度档位 & 可选分工建议
   │
   ├── Quick（typo / 1 行文案配置）──► 当前模型直接完成，不建工单、跳过审阅
   │
   ├── Standard（日常默认：Bug / 局部功能）
   │      └── 简短工单 + 真实校验 + 写客观同步摘要（不含自评分）→ 另一方 1 轮盲审（有 P0/P1 才返工）
   │
   └── Strict（架构 / ADR / 多文件重构 / 高风险）
          ├── 记录 base_head（空仓 EMPTY_REPO / 非 Git N/A）+ git diff --output=... pre.patch
          ▼
       执行方完成并写客观「## 同步摘要」（盲审防锚定：首轮隐藏自评分）
          ▼
       另一方原生 CLI 只读盲审（codex exec -s read-only  或  agy --sandbox --mode plan --print）
          ├── 异常/越界/阻塞 ──► blocked + 写 .ai/review.md (ESCALATED)
          ├── 验收标准通过 + 真实校验通过 + 0 未决 P0/P1 ──► CONSENSUS_PASS（.ai/review.md + done）
          └── 未通过 ──► 存 -r<k>.diff → 修复并同线程增量复审（最多 3 轮；未决缺陷集合不缩则熔断）
```

---

## 核心特性

- **无固定主从与工种分工**：Antigravity 与 Codex 对等协作，按需动态指定或推荐分工；纯主观风格偏好由当前任务 `owner` 拍板。
- **真正零依赖、单一事实源**：全仓 12 个纯文本文件、0 脚本；唯一完整协议在 [SKILL.md](skills/agy-codex-workflow/SKILL.md)，项目模板 `GEMINI.md` / `AGENTS.md` 均精简至 ~18 行且**双端自带对称的「生效条件」**，对日常单 Agent 对话 0 侵入。
- **三档强度（Quick / Standard / Strict）**：日常开发走 `Standard`（轻量高效），复杂/高风险走 `Strict`（严谨收敛），极小改动走 `Quick`（零仪式感）。
- **安全默认权限（`workspace-write`）**：默认在工作区沙箱内执行，只读审阅强制只读沙箱；全开放模式（`open`）改为显式 opt-in，仅限用户授权的隔离/受信任环境。
- **证据优先的独立盲审**：首轮审阅隐藏执行方自评消除锚定偏差；以「验收标准 + 真实验证 + `0 未决 P0/P1`」为主门禁、100 分制为辅助，停滞判定直接比对未解决缺陷集合是否缩小。
- **对称双向原生 CLI**：同时支持 `Antigravity → codex exec/resume/queue` 与 `Codex → agy --print/--conversation`，覆盖 Windows PowerShell 5.1 与 macOS/Linux Bash/zsh，补丁统一用 `git diff --output=...` 避开 PS 5.1 UTF-16 编码坑。
- **清晰区分业务 scope 与工作流元数据**：更新当前工单摘要与 `.ai/runs/` 日志不会误触 `allowed_paths` 越界；支持空仓库、非 Git 兜底、并行 `--worktree` 与 CLI 超时挂起回收。

---

## 环境要求

- **Antigravity**（及 `agy` CLI，用于 Codex 侧反向调用，可用 `agy --version` 验证）
- **OpenAI Codex CLI**（已在 `PATH` 中且完成登录，可用 `codex --version` 与 `codex login status` 验证）
- **Git**（强烈推荐；用于基线 diff 核查与 `--worktree` 并行隔离；空仓与非 Git 目录有内置兜底）

---

## 快速部署（推荐：复制提示词给 Antigravity）

直接把下面整段提示词发给 **Antigravity**，它会自动完成环境检查、拉取仓库、目录联接/软链安装与校验：

```text
请帮我部署并安装 agy-codex-workflow 工作流（仓库地址：https://github.com/807454213/agy-codex-workflow.git）：

1. 先检查本机环境：git --version、codex --version、codex login status 与 agy --version。如果有缺失或未登录，先告诉我。
2. 将仓库 git clone 到一个持久化目录（不要放临时目录，因为安装使用目录联接/软链）：
   - Windows 默认：~/agy-codex-workflow（或 %USERPROFILE%\.local\share\agy-codex-workflow）
   - macOS / Linux 默认：~/.local/share/agy-codex-workflow
   （如果目录已存在该仓库，执行 git pull --ff-only 更新即可。）
3. 将仓库内的 skills/agy-codex-workflow 联接到 Antigravity 专属全局目录 ~/.gemini/config/skills/agy-codex-workflow（不要安装到 ~/.agents/skills/）；如需同时在 Codex 中用 $agy-codex-workflow 开启项目或反向调用 agy，也联接到 ~/.codex/skills/agy-codex-workflow：
   - Windows：若目标已存在旧联接点，先用 cmd /c rmdir 安全移除（严禁 Remove-Item -Recurse），再用 cmd /c mklink /J 创建免管理员 Junction。
   - macOS / Linux：使用 ln -sfn 创建符号链接。
4. 校验安装目录中的 SKILL.md 可读，并确认 ~/.agents/skills/agy-codex-workflow 不存在。
5. 完成后告诉我安装路径，并提醒我新开会话加载该 Skill。
```

<details>
<summary>English Quick-Deploy Prompt for Antigravity</summary>

```text
Please install the agy-codex-workflow skill from https://github.com/807454213/agy-codex-workflow.git:

1. Check prerequisites: `git --version`, `codex --version`, `codex login status`, and `agy --version`. Report anything missing.
2. Clone the repo into a persistent folder (do not use `/tmp`, since junction/symlink install points to it), e.g. `~/.local/share/agy-codex-workflow` (or `git pull --ff-only` if already cloned).
3. Link `skills/agy-codex-workflow` into `~/.gemini/config/skills/agy-codex-workflow` (and optionally `~/.codex/skills/agy-codex-workflow` for Codex-side project bootstrap and `agy --print` mutual review; leave `~/.agents/skills/` untouched):
   - Windows: remove any existing junction safely with `cmd /c rmdir` (never `Remove-Item -Recurse`), then link via `cmd /c mklink /J`.
   - macOS / Linux: link via `ln -sfn`.
4. Verify `SKILL.md` is readable in the installed path(s) and `~/.agents/skills/agy-codex-workflow` does not exist.
5. Summarize the installed path(s) and remind me to start a new conversation to activate the skill.
```

</details>

**安装后如何开始用？**
- **从 Antigravity 开始**：新开会话进入项目，直接说「用 `agy-codex-workflow` 初始化当前项目，然后做：`<你的需求>`」。
- **从 Codex 开始**（需配置 `~/.codex/skills/` 联接）：新开会话进入项目，直接说「`$agy-codex-workflow` 初始化并开启当前项目（目标：`<你的需求>`）」。

---

## 手动安装 / 更新 / 安全卸载

### Windows（PowerShell，无需管理员权限）

```powershell
# 1. 克隆到持久化目录
$repo = "$env:USERPROFILE\.local\share\agy-codex-workflow"
git clone https://github.com/807454213/agy-codex-workflow.git $repo

# 2. 创建 Junction 联接到 Antigravity 专属目录
$skillsDir = "$env:USERPROFILE\.gemini\config\skills"
New-Item -ItemType Directory -Path $skillsDir -Force | Out-Null
cmd /c mklink /J "$skillsDir\agy-codex-workflow" "$repo\skills\agy-codex-workflow"

# 2b.（推荐启用双端对称）同时联接到 Codex 专属目录
$codexSkillsDir = "$env:USERPROFILE\.codex\skills"
New-Item -ItemType Directory -Path $codexSkillsDir -Force | Out-Null
cmd /c mklink /J "$codexSkillsDir\agy-codex-workflow" "$repo\skills\agy-codex-workflow"

# 3. 后续更新（联接模式下 pull 后自动双端生效）
git -C $repo pull --ff-only

# 4. 安全卸载（仅移除联接点，严禁在 PS 5.1 对 Junction 使用 Remove-Item -Recurse）
cmd /c rmdir "$skillsDir\agy-codex-workflow"
cmd /c rmdir "$codexSkillsDir\agy-codex-workflow"
```

### macOS / Linux

```bash
# 1. 克隆到持久化目录
REPO="$HOME/.local/share/agy-codex-workflow"
git clone https://github.com/807454213/agy-codex-workflow.git "$REPO"

# 2. 创建软链接到 Antigravity 与 Codex 专属目录
mkdir -p "$HOME/.gemini/config/skills" "$HOME/.codex/skills"
ln -sfn "$REPO/skills/agy-codex-workflow" "$HOME/.gemini/config/skills/agy-codex-workflow"
ln -sfn "$REPO/skills/agy-codex-workflow" "$HOME/.codex/skills/agy-codex-workflow"

# 3. 后续更新
git -C "$REPO" pull --ff-only

# 4. 安全卸载
rm -f "$HOME/.gemini/config/skills/agy-codex-workflow" "$HOME/.codex/skills/agy-codex-workflow"
```

---

## 三档强度与安全权限速查

### 三档工作流强度

| 档位 | 适用场景 | 流程与审阅 |
|---|---|---|
| **Quick** | typo、注释、单行文案或配置修复 | 直接改完，不建工单、跳过审阅 |
| **Standard** *(默认)* | 普通 Bug、局部功能、常规任务 | 简短工单（目标清晰可精简 Phase 0）+ 真实验证 + **1 轮**独立盲审（有 `P0`/`P1` 再返工） |
| **Strict** | 架构/ADR、复杂多文件重构、高风险/安全变更 | 完整 Phase 0（模糊目标多轮提问）+ 完整工单 + 盲审最多 **3 轮**收敛与缺陷集合停滞熔断 |

### 权限模式对照（默认 `workspace-write`）

| 场景 | Codex CLI | Antigravity (`agy` CLI) | 说明 |
|---|---|---|---|
| **默认执行** (`workspace-write`) | `--approve-for-me` / `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` | `--sandbox --mode accept-edits` | 操作系统级工作区写沙箱，兼顾安全与效率 |
| **只读盲审** (`read-only`) | `-s read-only -c approval_policy=never` / `-c sandbox_mode=read-only -c approval_policy=never` | `--sandbox --mode plan` | 强制只读沙箱，零写入风险 |
| **全开放** (`open`，显式授权) | `--dangerously-bypass-approvals-and-sandbox` | `--dangerously-skip-permissions` | **仅限用户明确授权且已有外部隔离的环境** |

---

## 双向原生 CLI 命令速查

> 完整命令（含续聊、增量 diff 快照、挂起恢复与 `codex queue` 桌面端可见模式）见 [SKILL.md](skills/agy-codex-workflow/SKILL.md#5-symmetric-bidirectional-cli-recipes)。工单文件名一律用 **ASCII kebab-case**，补丁一律用 `git diff --output=...`（原生 UTF-8，避开 PS 5.1 `>` UTF-16 坑）。

### 方向 1：Antigravity 调用 Codex（`codex exec`）

**Windows PowerShell：**
```powershell
# 执行任务（默认 workspace-write）
"Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Follow business allowed_paths/forbidden_paths, run verify_commands, update the card sync summary with objective facts ONLY (no self-score), and do NOT invoke codex or agy CLI during this turn." | codex exec -C . --approve-for-me -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl

# 只读独立盲审
"Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head>, and read untracked files directly. Perform an independent blind read-only review with numbered P0/P1/P2/nit findings (file:line), auxiliary 0-100 score, and verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl
```

**macOS / Linux（Bash / zsh）：**
```bash
printf '%s\n' "Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Follow business allowed_paths/forbidden_paths, run verify_commands, update the card sync summary with objective facts ONLY (no self-score), and do NOT invoke codex or agy CLI during this turn." | codex exec -C . --approve-for-me -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl
```

### 方向 2：Codex 调用 Antigravity（`agy --print` / `--conversation`）

**Windows PowerShell：**
```powershell
# 只读独立盲审（--print 需附带字符串，不可当开关；返回含 conversation_id 与 response 的 JSON）
$res = (agy --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read GEMINI.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head>, and read untracked files directly. Perform an independent blind read-only review with numbered P0/P1/P2/nit findings (file:line), auxiliary 0-100 score, and verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." 2>$null) -join "`n" | ConvertFrom-Json

# 同会话增量复审（Round 2+）
$res2 = (agy --conversation $res.conversation_id --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read the updated sync summary in .ai/tasks/TASK-001-example.md, compare git diff <base_head> against .ai/runs/TASK-001-r1.diff, and re-review ONLY previously open items and newly changed lines. Do NOT edit files or invoke codex/agy CLI." 2>$null) -join "`n" | ConvertFrom-Json
```

**macOS / Linux（Bash / zsh）：**
```bash
agy --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read GEMINI.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head>, and read untracked files directly. Perform an independent blind read-only review with numbered P0/P1/P2/nit findings (file:line), auxiliary 0-100 score, and verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." > .ai/runs/TASK-001-agy-review-r1.json
```

---

## 仓库结构

全仓库仅 **12 个纯文本文件**，零脚本、零构建步骤：

```text
agy-codex-workflow/
├── LICENSE                                # MIT 开源协议
├── README.md                              # 使用手册、一键部署提示词与速查
├── GEMINI.md / AGENTS.md                  # 本仓库统一维护规则
├── .gitignore
└── skills/
    └── agy-codex-workflow/                # 完全自包含、零脚本共用 Skill 包
        ├── SKILL.md                       # 唯一完整协作协议（v4.1）
        └── assets/
            └── project-template/          # 目标项目轻量模板
                ├── GEMINI.md              # ~18 行精简入口 + 生效条件（v4.1.0）
                ├── AGENTS.md              # ~18 行精简入口 + 生效条件（v4.1.0）
                └── .ai/
                    ├── brief.md           # 项目背景与可配置偏好
                    ├── decisions.md       # 架构决策记录（ADR）
                    ├── review.md          # 独立审阅与熔断日志
                    └── tasks/
                        └── TASK-TEMPLATE.md
```

---

## 常见问题（FAQ）

**Q1：安装后会影响日常普通单 Agent 对话吗？**
不会。Skill 安装在 `~/.gemini/config/skills/` 与可选 `~/.codex/skills/`（不碰 `~/.agents/skills/`），描述仅在显式触发或处理 `.ai/` 工单时激活；模板 `GEMINI.md` 与 `AGENTS.md` 均以明确的「生效条件」开头，普通问答与临时单 Agent 修改不受约束。

**Q2：为什么 `codex exec` 跑出来的对话在 Codex 桌面端侧边栏看不到？如何实时可见？**
`codex exec` 线程标记为 `source = 'exec'`，默认被桌面端隐藏。
- 查看历史 `exec` 会话：`codex resume --include-non-interactive --all <thread_id>` 或直接读 `.ai/runs/*.md`。
- 实时可见模式（可选）：在 Codex 桌面端打开项目（`codex app .`）新建线程并提供 `codex://threads/<uuid>`，Antigravity 使用 `codex queue --thread <uuid> --resume --message "[TASK-001-R1] ..."` 投递（注：`queue` 沿用桌面端权限且投递成功不等于执行完成，严格只读审阅仍推荐 `codex exec -s read-only`，详见 [SKILL.md](skills/agy-codex-workflow/SKILL.md)）。

**Q3：如果 `codex exec` 运行久了看似卡住怎么办？**
后台 MCP 进程句柄有时会在模型写完结果后延迟退出。先检查 `-o .ai/runs/<TASK-ID>-r<k>.md` 与 `.jsonl` 中是否已出现 `"turn.completed"`，若已有完整产出可直接终止残留进程并回收结果，无需重跑。

**Q4：新开 Antigravity 会话后如果没有自动识别 `agy-codex-workflow` 怎么办？**
在 `~/.gemini/config/skills.json` 中显式注册目录即可：
```json
{
  "entries": [
    { "path": "~/.gemini/config/skills" }
  ]
}
```

**Q5：如何回退到早期历史版本？**
```bash
git checkout v4.0.0      # 初版对等双 Agent（open 默认）
git checkout v3.1.2      # 固定主从纯 CLI 版
git checkout v2.0.0-py   # Python 调度脚本版
```

---

## License

[MIT](LICENSE)
