# agy-codex-workflow

> **Antigravity（主 Agent）+ OpenAI Codex CLI（执行 Agent）** 双 Agent 混合协作工作流（v2）。
> 纯 Python 3.10+ 标准库、零第三方依赖、跨平台（Windows / macOS / Linux）、技术栈无关，**直接复用本地 `codex` CLI 登录态（ChatGPT 订阅或 API Key），且对日常 Codex 对话 0 侵入**。

## 项目介绍

**`agy-codex-workflow`** 是一套面向日常工程开发的**跨模型双 Agent 协作框架与 Antigravity Skill**。它把 **Antigravity** 与 **OpenAI Codex CLI** 按各自优势明确分工：

- **Antigravity 做主控与审美担当**：负责需求对齐、架构规划、任务拆解、**前端页面与 UI/UX 设计**、**简单快改**，以及最终基于真实 `git diff` 的独立验收。
- **Codex CLI 做重型工程执行**：负责后端服务、核心逻辑与算法、多文件重构、CLI/脚本工具、接口联调与自动化测试，严格在工单允许的文件白名单内施工。

### 为什么做这个项目？

在实际同时使用多个 AI 编程工具时，常见 4 个痛点：
1. **单模型通吃效率低**：让偏工程的模型画前端 UI 往往审美一般；让主对话直接改大段多文件代码又容易拉长上下文、增加跑偏风险。
2. **纯手动跨客户端交接繁琐**：每次在两个工具之间复制背景、需求、改了哪些文件、跑了哪些测试，很容易丢上下文或互相覆盖改动。
3. **缺少硬边界与成本控制**：开放权限下模型可能顺手改到不该动的文件（如 `.env`、规则文件、其他模块），且小改动也默认拉满最高推理强度，既慢又费额度。
4. **重型编排框架门槛高**：额外配 API Key、MCP Bridge 或复杂服务既增加费用，又容易污染日常对话环境。

`agy-codex-workflow` 用 **「项目内轻量 `.ai/` 文件协议 + 单个纯 Python 调度脚本 `wf.py`」** 解决上述问题：安装一次即可复用在所有项目上，既支持 Antigravity 自动调用 `codex exec / resume / review`（含 `--worktree` 并行隔离），也随时支持你在 Codex 桌面端 / IDE / CLI 中按 `thread_id` 无缝手动接管。

### 适用场景

- 同时使用 **Antigravity** 与 **OpenAI Codex（ChatGPT 订阅或 API）** 的个人开发者或小团队。
- 希望把 **规划 / 前端视觉 / 验收** 与 **重编码 / 重构 / 测试** 解耦，形成可审计、可回溯、可跨项目复用的通用开发流。
- 既有全新项目（一键初始化），也有老仓库（标记区块无损追加规则，不覆盖原有 `GEMINI.md` / `AGENTS.md`）。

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
          │  python wf.py new / dispatch [--worktree]
          ▼
       Codex CLI（codex exec / resume / review）
          │  结构化 JSON 交付 + 持久化 thread_id（随时可手动接管）
          ▼
       wf.py 事后范围守卫（Git delta + .gitignore 忽略的 .env* 哈希 + worktree HEAD diff）
          │  越界即自动 blocked (exit 2)
          ▼
       Antigravity 独立核查 git diff & 复跑关键验证 ──► wf.py accept (pass / reject)
```

---

## 核心特性

- **清晰且务实的分工**：Antigravity 负责需求确认、规划拆单、**前端页面与 UI/UX 设计**、**简单快改**和独立验收；Codex 负责后端、算法、多文件重构、CLI/脚本、接口联调与测试。
- **动手前一次性确认门禁**：每项需求开工前确认一次目标、非目标、假设、分工与推理档位；确认后连续推进，仅在范围扩大、推翻 ADR 或触发返工熔断时再打断。
- **推理档位分层 & 返工升档**：内置 `fast / standard / deep / ultra` 档位与默认 `600s` 超时，避免小改动默认拉满最高推理或卡死。
- **单一事实源，无并行竞态**：所有状态仅保存在 `.ai/tasks/TASK-NNN-*.md` frontmatter，看板由 `wf.py status` 动态生成；并行任务配合 `--worktree` 隔离，互不冲突。
- **硬性守卫机制**：
  - 派发前拦截 `owner=antigravity`、未完成 `depends_on`、重复派发（退出码 `3`）。
  - 返工熔断达到 `max_rework_attempts`（默认 `2`）时**真正中断**（退出码 `3`，需 `--ignore-fuse` 放行）。
  - 越界修改（含被 `.gitignore` 忽略的 `.env*`、`GEMINI.md`、`AGENTS.md`、`.ai/tasks/**`）强制转 `blocked`（退出码 `2`）。
- **随时手动接管**：每次派发自动记录 `codex_thread_id`，`wf.py status` 输出 `codex resume <id>` 与 `codex://threads/<id>`；加 `--dry-run` 可只生成 Prompt 手动粘贴到 Codex 桌面端/IDE。
- **老项目无损接入 & 可升级**：`GEMINI.md` / `AGENTS.md` 通过 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记区块追加，支持 `--update-rules` 原地刷新。
- **对日常 Codex 对话 0 影响**：默认安装到 Antigravity 专属全局目录 `~/.gemini/config/skills/`（不污染 `~/.agents/skills/`），且模板 `AGENTS.md` 仅在执行 `.ai/tasks/` 工单时启用边界约束。

---

## 环境要求

- **Antigravity**（主 Agent）
- **Python 3.10+**（仅使用标准库，无需 `pip install`）
- **Git**（用于范围校验、diff 与 `--worktree` 并行隔离）
- **OpenAI Codex CLI**（已在 `PATH` 中且完成登录，可通过 `codex --version` 与 `codex login status` 验证）

---

## 快速部署（推荐：复制提示词给 Antigravity）

直接把下面整段提示词发给 **Antigravity**，它会自动完成检查、拉取仓库、软链/联接安装与校验：

```text
请帮我部署并安装 agy-codex-workflow 工作流（仓库地址：https://github.com/807454213/agy-codex-workflow.git）：

1. 先检查本机环境：python --version（需 >= 3.10）、git --version、codex --version 与 codex login status。如果有缺失或未登录，先告诉我。
2. 将仓库 git clone 到一个持久化目录（不要放临时目录，因为安装默认使用目录联接/软链）：
   - Windows 默认：~/agy-codex-workflow（或 %USERPROFILE%\.local\share\agy-codex-workflow）
   - macOS / Linux 默认：~/.local/share/agy-codex-workflow
   （如果目录已存在该仓库，执行 git pull --ff-only 更新即可。）
3. 在仓库目录运行 python scripts/install.py，将 Skill 安装到 Antigravity 专属全局目录 ~/.gemini/config/skills/agy-codex-workflow（不要安装到 ~/.agents/skills/，以免影响日常 Codex 对话）。
4. 运行 python scripts/install.py --status 以及 python -B "<安装路径>/scripts/wf.py" --help 验证安装成功，并确认 ~/.agents/skills/agy-codex-workflow 不存在。
5. 完成后告诉我安装路径，并提醒我新开一个 Antigravity 会话加载该 Skill（同时简要说明如何在某个项目里用 wf.py init 启用）。
```

<details>
<summary>English Quick-Deploy Prompt for Antigravity</summary>

```text
Please install the agy-codex-workflow skill from https://github.com/807454213/agy-codex-workflow.git:

1. Check prerequisites: `python --version` (>= 3.10), `git --version`, `codex --version`, and `codex login status`. Report anything missing.
2. Clone the repo into a persistent folder (do not use `/tmp`, since junction/symlink install points to it), e.g. `~/.local/share/agy-codex-workflow` (or `git pull --ff-only` if already cloned).
3. Run `python scripts/install.py` to install into Antigravity's global directory `~/.gemini/config/skills/agy-codex-workflow` (leaving `~/.agents/skills/` untouched so regular Codex chats are unaffected).
4. Verify with `python scripts/install.py --status` and `python -B ~/.gemini/config/skills/agy-codex-workflow/scripts/wf.py --help`.
5. Summarize the installed path and remind me to start a new Antigravity conversation to activate the skill.
```

</details>

**安装后如何开始用？** 新开一个 Antigravity 会话，进入任意项目工作区，直接说：
> 「用 `agy-codex-workflow` 初始化当前项目，然后我们开始做：`<你的需求>`」

---

## 手动安装 / 更新 / 卸载

```powershell
# 1. 克隆到持久化目录（Windows 示例；macOS/Linux 可换为 ~/.local/share/agy-codex-workflow）
git clone https://github.com/807454213/agy-codex-workflow.git "$HOME/.local/share/agy-codex-workflow"
cd "$HOME/.local/share/agy-codex-workflow"

# 2. 安装（Windows 默认创建免管理员 Junction 联接；macOS/Linux 创建符号链接）
python scripts/install.py

# 如需独立拷贝而非联接：
python scripts/install.py --mode copy

# 3. 查看状态
python scripts/install.py --status

# 4. 后续更新（Junction/软链模式下 pull 后自动全局生效）
git pull --ff-only

# 5. 安全卸载（仅移除联接点，绝不删除源仓库文件）
python scripts/install.py --uninstall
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
| 独立代码审查与最终验收 | Antigravity | 基于真实 `git diff` 与关键测试命令，`wf.py accept` 放行或打回 |

### 推理档位（可在 `.ai/workflow.json` 自定义）

默认由 Antigravity 在开工确认阶段按复杂度选定，优先级：**命令行 `--effort` / `--tier` > 工单 `tier` > `.ai/workflow.json` 的 `default_tier` > `~/.codex/config.toml`**。

| 档位（`tier`） | `reasoning_effort` | 适用场景 |
|---|---|---|
| `fast` | `low` | 模板化改动、简单工具函数、常规单测、轻量只读二审 |
| `standard` *(默认)* | `medium` | 常规功能/接口开发、普通 Bug 修复、单模块任务 |
| `deep` | `high` | 跨多文件重构、并发/状态机、复杂联调或较难排查的问题 |
| `ultra` | `ultra` | 核心算法、极难定位的根因排查、高风险底层改动 |
| `""` *(留空)* | *(继承配置)* | 不覆盖 `-c model_reasoning_effort`，直接使用 `~/.codex/config.toml` |

> 返工 `resume` 时支持动态升档（例如初版 `standard` 未彻底解决，打回时加 `--tier deep`）。

---

## 命令速查

记 `<SKILL>` = `~/.gemini/config/skills/agy-codex-workflow`（所有脚本集中于此，不会复制进业务仓库）：

```powershell
# 1. 初始化项目（敏感仓库推荐加 --mode auto-approve 或 --mode workspace）
python "<SKILL>/scripts/wf.py" init --root "."
python "<SKILL>/scripts/wf.py" init --root "." --update-rules      # 仅原地升级规则标记区块

# 2. 新建任务工单（支持中文文件名）
python "<SKILL>/scripts/wf.py" new --root "." `
  --title "新增健康检查接口" `
  --allowed "src/api/**" "tests/api/**" `
  --verify "pytest tests/api/test_health.py" `
  --tier standard `
  --goal "暴露 GET /health 并返回服务状态"

# 记录由 Antigravity 直做的前端/设计任务（dispatch 会自动拦截防误派）
python "<SKILL>/scripts/wf.py" new --root "." --title "重设计设置页 UI" --owner antigravity --allowed "src/ui/**"

# 3. 派发给 Codex
python "<SKILL>/scripts/wf.py" dispatch --root "." --task ".ai/tasks/TASK-001-新增健康检查接口.md"
python "<SKILL>/scripts/wf.py" dispatch --root "." --task ".ai/tasks/TASK-001-新增健康检查接口.md" --worktree  # 并行隔离
python "<SKILL>/scripts/wf.py" dispatch --root "." --task ".ai/tasks/TASK-001-新增健康检查接口.md" --dry-run   # 仅导出 Prompt

# 4. 可选只读二审（Codex fresh context）
python "<SKILL>/scripts/wf.py" review --root "." --task-id TASK-001 --uncommitted --tier fast

# 5. 独立验收 & 同线程返工续聊
python "<SKILL>/scripts/wf.py" accept --root "." --task "<card>" --verdict pass --note "diff 与单测均通过"
python "<SKILL>/scripts/wf.py" accept --root "." --task "<card>" --verdict reject --note "修复空值处理"
python "<SKILL>/scripts/wf.py" resume --root "." --task "<card>" --feedback "修复 src/api/health.py:24 空值处理并补回归测试" --tier deep

# 6. 动态看板 & Worktree 管理
python "<SKILL>/scripts/wf.py" status --root "."                   # 支持 --markdown / --json
python "<SKILL>/scripts/wf.py" worktree --root "." --action list
python "<SKILL>/scripts/wf.py" worktree --root "." --task "<card>" --action diff
python "<SKILL>/scripts/wf.py" worktree --root "." --task "<card>" --action cleanup
```

---

## 权限模式与安全说明

| `--mode` | `dispatch` (`codex exec`) | `resume` (`codex exec resume`) | 说明 |
|---|---|---|---|
| `open` *(默认)* | `--dangerously-bypass-approvals-and-sandbox` | `--dangerously-bypass-approvals-and-sandbox` | 全开放、零审批；**仅建议用于受信任且有 Git 管理的仓库** |
| `auto-approve` | `--approve-for-me` | `-c sandbox_mode="workspace-write"` | 工作区沙箱 + 自动审批（注：`exec resume` 无 `--approve-for-me` 参数） |
| `workspace` | `-s workspace-write` | `-c sandbox_mode="workspace-write"` | 限制仅可写入工作区 |
| `read-only` *(review 默认)* | `-s read-only` | `-c sandbox_mode="read-only"` | 只读检查 |

> 敏感或生产仓库初始化时，建议执行 `wf.py init --root "." --mode auto-approve`（或 `workspace`），写入 `.ai/workflow.json` 作为该项目默认值。

### 退出码约定（`dispatch` / `resume`）
- `0`：Codex 正常退出且范围校验通过（`result.status == "done"` 转 `in_review`，否则转 `blocked` 等待上报处理）。
- `2`：检测到越界修改（命中 `forbidden_paths` 或 `outside_allowed`，含 `.gitignore` 忽略的 `.env*`）或 worktree 未能核验，强制转 `blocked`。
- `3`：前置守卫拦截（`owner=antigravity`、前置 `depends_on` 未 `done`、重复派发）或返工熔断触发（传 `--ignore-fuse` 放行）。
- `124`：执行超时（默认 `600s`，`--timeout 0` 不限时）。

---

## 仓库结构

```text
agy-codex-workflow/
├── LICENSE                                # MIT 开源协议
├── README.md                              # 说明文档与一键部署提示词
├── GEMINI.md / AGENTS.md                  # 本仓库自身维护规则
├── scripts/
│   └── install.py                         # 安装 / 状态查看 / 安全卸载脚本
└── skills/
    └── agy-codex-workflow/                # 完全自包含 Skill 包
        ├── SKILL.md                       # Antigravity 主 Agent 运行手册
        ├── schemas/
        │   └── codex-result.schema.json   # OpenAI strict JSON Schema
        ├── scripts/
        │   └── wf.py                      # 唯一调度 CLI（纯 Python 标准库）
        └── assets/
            └── project-template/          # 目标项目轻量模板
                ├── GEMINI.md
                ├── AGENTS.md
                └── .ai/
                    ├── workflow.json
                    ├── brief.md
                    ├── decisions.md
                    ├── review.md
                    └── tasks/TASK-TEMPLATE.md
```

---

## 常见问题（FAQ）

**Q1：安装后会影响我在 Codex 桌面端 / IDE / CLI 里的日常对话吗？**
不会。默认安装路径是 Antigravity 专属的 `~/.gemini/config/skills/`，不会写入 `~/.agents/skills/` 或 `~/.codex/config.toml`。即便在已执行 `wf.py init` 的仓库里直接打开 Codex，模板 `AGENTS.md` 也明确声明仅在执行 `.ai/tasks/` 工单时启用边界约束。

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
`.ai/runs/` 存放每次运行的完整 Prompt、JSONL 事件流、stderr 日志和结果 JSON，体积较大且偏临时审计；`wf.py init` 会自动将其追加到 `.gitignore`。建议保留 `.ai/*.md`、`.ai/workflow.json` 和 `.ai/tasks/*.md` 在 Git 中跟踪。

---

## License

[MIT](LICENSE)
