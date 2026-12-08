# agy-codex-workflow

> **Antigravity（主 Agent）+ OpenAI Codex CLI（执行 Agent）** 纯 CLI 极简双 Agent 协作工作流（v3）。
> **零脚本、零 Python、零第三方依赖**、跨平台（Windows / macOS / Linux）、技术栈无关，**直接复用本地 `codex` CLI 登录态（ChatGPT 订阅或 API Key），且对日常 Codex 对话 0 侵入**。

## 项目介绍

**`agy-codex-workflow`** 是一套面向日常工程开发的**跨模型双 Agent 协作协议与 Antigravity Skill**。它把 **Antigravity** 与 **OpenAI Codex CLI** 按各自优势明确分工：

- **Antigravity 做主控与审美担当**：负责需求对齐、架构规划、任务拆解、**前端页面与 UI/UX 设计**、**简单快改**，以及最终基于真实 `git diff` 的独立验收。
- **Codex CLI 做重型工程执行**：负责后端服务、核心逻辑与算法、多文件重构、CLI/脚本工具、接口联调与自动化测试，严格在工单允许的文件白名单内施工。

### 为什么做成纯 CLI 极简版？

在同时使用多个 AI 编程工具时，常见 4 个痛点：
1. **单模型通吃效率低**：让偏工程的模型画前端 UI 往往审美一般；让主对话直接改大段多文件代码又容易拉长上下文、增加跑偏风险。
2. **纯手动跨客户端交接繁琐**：在两个客户端之间反复复制背景、改动与测试结果容易丢上下文或互相覆盖。
3. **重型脚本/框架维护负担高**：外围包装上千行编排代码后，一旦 `codex-cli` 参数升级就要反复修脚手架，开源用户也不愿先审计大段脚本再授权运行。
4. **缺少边界与成本控制**：开放权限下模型可能改到不该动的文件，小改动也容易默认拉满最高推理强度。

`agy-codex-workflow` v3 彻底去掉了所有编排脚本，只保留 **「项目内轻量 `.ai/` 任务工单 + `SKILL.md` 规范的 3 条原生 `codex` CLI 命令」**：Antigravity 直接读写 Markdown 工单、调用原生 `codex exec / resume / review`、核查真实 `git diff`；中文需求写进工单、命令行只传纯英文短句，天然跨平台且 1 分钟即可看懂全部源码。

> 如果你需要带 Python 自动 `.env` 哈希越界拦截与硬退出码的旧版脚本，仓库已保留标签 [`v2.0.0-py`](https://github.com/807454213/agy-codex-workflow/tree/v2.0.0-py) 供随时切回。

### 适用场景

- 同时使用 **Antigravity** 与 **OpenAI Codex（ChatGPT 订阅或 API）** 的个人开发者或小团队。
- 希望把 **规划 / 前端视觉 / 验收** 与 **重编码 / 重构 / 测试** 解耦，同时保持极低维护与学习成本。
- 既有全新项目（直接复制 `.ai/` 模板），也有老仓库（标记区块无损追加规则，不覆盖原有 `GEMINI.md` / `AGENTS.md`）。

### 协作流程图

```text
用户提出需求
   │
   ▼
Antigravity（主 Agent）── Phase 0 一次性确认理解 ──┐
   │                                              │
   ├── 简单快改 / 前端页面与 UI/UX ──► Antigravity 直接完成
   │
   └── 后端 / 核心逻辑 / 多文件重构 / 测试
          │  写 .ai/tasks/TASK-NNN.md + 调原生 codex exec [--worktree]
          ▼
       Codex CLI（codex exec / resume / review）
          │  -o 输出 UTF-8 交付摘要 + 记录 thread_id（随时可手动接管）
          ▼
       Antigravity 独立核查真实 git status / git diff & 复跑关键验证
          ├── 通过 ──► 写入 .ai/review.md，工单标 done
          └── 打回 ──► 追加「返工反馈」→ codex exec resume <thread_id>（可升档，最多 2 次熔断）
```

---

## 核心特性

- **真正零依赖、全透明**：整个仓库仅 12 个纯文本文件，0 行 Python / PowerShell 脚本，原生命令一眼可见。
- **清晰且务实的分工**：Antigravity 负责需求确认、规划拆单、**前端页面与 UI/UX 设计**、**简单快改**和独立验收；Codex 负责后端、算法、多文件重构、CLI/脚本、接口联调与测试。
- **动手前一次性确认门禁**：每项需求开工前确认一次目标、非目标、假设、分工与推理档位；确认后连续推进，仅在范围扩大、推翻 ADR 或触发返工熔断时再打断。
- **4 档推理分层 & 返工升档**：每次派发显式传 `-c model_reasoning_effort=low|medium|high|ultra`（默认 `medium`），避免小任务误吃 `config.toml` 的最高档位；返工可动态升档。
- **中文零乱码方案**：所有中文需求与返工意见均写入 `.ai/tasks/TASK-NNN-*.md`，命令行仅传简短纯英文指令，彻底绕开 Windows PowerShell 5.1 编码与引号转义坑。
- **随时手动接管**：记录 `codex_thread_id` 后，随时可用 `codex resume <thread_id>` 或 `codex://threads/<thread_id>` 切回 Codex 桌面端/IDE 继续。
- **老项目无损接入 & 可升级**：`GEMINI.md` / `AGENTS.md` 通过 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记区块追加，后续升级仅原地替换区块内容。
- **对日常 Codex 对话 0 影响**：安装到 Antigravity 专属全局目录 `~/.gemini/config/skills/`（不污染 `~/.agents/skills/`），且模板 `AGENTS.md` 仅在执行 `.ai/tasks/` 工单时启用边界约束。

---

## 环境要求

- **Antigravity**（主 Agent）
- **Git**（用于 diff 核查与 `--worktree` 并行隔离）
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

**安装后如何开始用？** 新开一个 Antigravity 会话，进入任意项目工作区，直接说：
> 「用 `agy-codex-workflow` 初始化当前项目，然后我们开始做：`<你的需求>`」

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

# 3. 后续更新（联接模式下 pull 后自动全局生效）
git -C $repo pull --ff-only

# 4. 安全卸载（仅移除联接点，绝不删除源仓库；Windows PowerShell 5.1 严禁对 Junction 用 Remove-Item -Recurse）
cmd /c rmdir "$skillsDir\agy-codex-workflow"
```

### macOS / Linux

```bash
# 1. 克隆到持久化目录
REPO="$HOME/.local/share/agy-codex-workflow"
git clone https://github.com/807454213/agy-codex-workflow.git "$REPO"

# 2. 创建软链接到 Antigravity 专属全局目录
mkdir -p "$HOME/.gemini/config/skills"
ln -sfn "$REPO/skills/agy-codex-workflow" "$HOME/.gemini/config/skills/agy-codex-workflow"

# 3. 后续更新
git -C "$REPO" pull --ff-only

# 4. 安全卸载
rm "$HOME/.gemini/config/skills/agy-codex-workflow"
```

---

## 角色分工与推理档位

### 角色分工

| 任务类型 | 负责方（`owner`） | 说明 |
|---|---|---|
| 需求确认、规划拆单、ADR 决策 | Antigravity | 维护 `.ai/brief.md`、`.ai/decisions.md`、`.ai/tasks/` |
| 简单、可快速完成的小改动 | Antigravity | 文案、配置、文档、一眼改完的单文件小修，无需派发 Codex |
| **前端页面设计与 UI/UX 实现** | Antigravity | 布局、配色排版、组件样式、交互动效与响应式细节 |
| 后端/核心业务、算法、多文件重构 | Codex | 严格按工单 `allowed_paths` 编码与自测 |
| CLI/脚本、接口联调逻辑、测试套件 | Codex | 除非工单明确授权，不擅自改动既有前端视觉样式 |
| 独立代码审查与最终验收 | Antigravity | 基于真实 `git status` / `git diff` 与关键测试命令，记录 `.ai/review.md` |

### 4 档推理选型（`-c model_reasoning_effort=...`）

默认由 Antigravity 在开工确认阶段按复杂度选定，每次调用显式传入：

| 档位 | 参数值 | 适用场景 |
|---|---|---|
| `fast` | `low` | 模板化改动、简单工具函数、常规单测、轻量只读二审 |
| `standard` *(默认)* | `medium` | 常规功能/接口开发、普通 Bug 修复、单模块任务 |
| `deep` | `high` | 跨多文件重构、并发/状态机、复杂联调或较难排查的问题 |
| `ultra` | `ultra` | 核心算法、极难定位的根因排查、高风险底层改动 |

> 返工 `resume` 时如初版档位未定位根因，可动态升一档（如 `medium` → `high`）。

---

## 3 条原生 CLI 核心命令

日常派活、返工与二审由 Antigravity 直接调用原生 `codex` CLI，无需任何包装脚本：

```powershell
# 1. 派活（中文要求先写入 .ai/tasks/TASK-001-<slug>.md；纯英文短句通过管道传给 -，防编码坑与非交互 stdin 阻塞）
"Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-<slug>.md. Respect allowed_paths/forbidden_paths, run verify_commands, and report changed files, check results, risks, and any out-of-scope requests." | codex exec -C . --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-last.md - > .ai/runs/TASK-001.jsonl

# 2. 同线程返工续聊（先将意见追加至工单「## 返工反馈」，thread_id 取自上面 .jsonl 首行 thread.started）
"Read the latest rework feedback section in .ai/tasks/TASK-001-<slug>.md, fix the issues within allowed_paths, re-run verify_commands, and summarize results." | codex exec resume <thread_id> --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-resume-1.md - > .ai/runs/TASK-001-resume-1.jsonl

# 3. 可选只读二审（Codex 独立上下文）
codex exec review --uncommitted -c sandbox_mode=read-only -c model_reasoning_effort=low -o .ai/runs/TASK-001-review.md
```

> macOS / Linux（bash / zsh）下把管道左侧改为 `printf '%s\n' "..." | codex exec ... -` 即可。

- **多任务并行隔离**：确保多个工单的 `allowed_paths` 严格无交集，在 `codex exec` 追加 `--worktree`；前后用 `git worktree list` 定位新 worktree，验收合并后用 `git worktree remove <path>` 清理。
- **非 Git 目录**：追加 `--skip-git-repo-check`。
- **手动接管**：随时可用 `codex resume <thread_id>` 或打开 `codex://threads/<thread_id>` 在 Codex 桌面端/IDE 中接手。

---

## 权限模式与安全说明

| 场景 | `codex exec` 参数 | `codex exec resume` 参数 | 说明 |
|---|---|---|---|
| 受信任的 Git 仓库 *(默认 `open`)* | `--dangerously-bypass-approvals-and-sandbox` | `--dangerously-bypass-approvals-and-sandbox` | 全开放、零审批中断；**仅用于受信任且有 Git 管理的仓库** |
| 敏感/生产仓库 *(推荐沙箱)* | `--approve-for-me` | `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` | 操作系统级工作区写沙箱 + 自动审批，事前防线更可靠 |
| 严格隔离写入 | `-s workspace-write` | `-c sandbox_mode=workspace-write` | 仅允许写入工作区 |
| 只读检查 / 二审 | `-s read-only` | `-c sandbox_mode=read-only` | 只读检查，禁止修改文件 |

> 可在目标项目的 `.ai/brief.md`「协作默认偏好」中注明该仓库默认使用 `auto-approve` 或 `workspace`，Antigravity 派单时会自动遵守。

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
        ├── SKILL.md                       # Antigravity 主 Agent 运行手册
        └── assets/
            └── project-template/          # 目标项目轻量模板
                ├── GEMINI.md              # 含 START/END 标记区块（v3.0.0）
                ├── AGENTS.md              # 含 START/END 标记区块 + 仅工单生效条件
                └── .ai/
                    ├── brief.md           # 项目目标、约束与默认偏好
                    ├── decisions.md       # 架构决策记录（ADR）
                    ├── review.md          # 独立验收日志
                    └── tasks/
                        └── TASK-TEMPLATE.md
```

---

## 常见问题（FAQ）

**Q1：安装后会影响我在 Codex 桌面端 / IDE / CLI 里的日常对话吗？**
不会。默认安装到 Antigravity 专属的 `~/.gemini/config/skills/`，不会写入 `~/.agents/skills/` 或 `~/.codex/config.toml`。即便在已初始化的仓库里直接打开 Codex，模板 `AGENTS.md` 也明确声明仅在执行 `.ai/tasks/` 工单时启用边界约束。

**Q2：新开 Antigravity 会话后如果没有自动识别 `agy-codex-workflow` 怎么办？**
在 `~/.gemini/config/skills.json` 中显式注册目录即可：
```json
{
  "entries": [
    { "path": "~/.gemini/config/skills" }
  ]
}
```

**Q3：为什么 `.ai/runs/` 不提交到 Git？**
`.ai/runs/` 存放每次运行的 `.jsonl` 事件流与 `-o` 交付摘要，偏临时审计日志，建议加入 `.gitignore`；`.ai/*.md` 与 `.ai/tasks/*.md` 则推荐随 Git 跟踪。

**Q4：如果想用回之前的 Python 调度脚本版怎么办？**
本仓库通过 Git tag 完整保留了 v2 Python 版：
```bash
git checkout v2.0.0-py
```

---

## License

[MIT](LICENSE)
