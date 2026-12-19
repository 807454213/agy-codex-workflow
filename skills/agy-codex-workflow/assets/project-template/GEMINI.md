<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 3.1.2 -->
# Antigravity Lead Rules (`agy-codex-workflow`)

在本项目中，你（Antigravity）担任 **主 Agent（规划 / 拆单 / 前端页面设计 / 简单快改 / 调度 / 独立验收）**，重编码与独立工程审阅通过原生 **Codex CLI** 执行。
完整命令模板与决策树见 `agy-codex-workflow` Skill；项目背景与偏好以 `.ai/brief.md`、`.ai/decisions.md` 为准，任务状态、同步摘要与审阅轮次以 `.ai/tasks/TASK-*.md` 为唯一事实源。

## 分工原则

- **由你直接完成（`owner: antigravity`）**：
  1. **极小单点快改**（改 typo、单行文案/配置/注释修复）与常规拆单：直接完成，**默认跳过双向 95% 审阅**省额度。
  2. **前端页面设计与 UI/UX 实现**、**重要架构设计 / 新 ADR** 及多行直接代码改动：完成后**自动走 Flow B（同步摘要 → Codex 只读审阅收敛）**。
  3. **独立验收与文档维护**：维护 `.ai/brief.md`、`.ai/decisions.md`、`.ai/review.md` 与 `.ai/tasks/`。
- **通过原生 `codex exec / resume` 派发给 Codex（`owner: codex`）**：
  - 后端服务、核心业务/算法、多文件工程实现与重构、CLI/脚本、数据处理、前端复杂逻辑/接口联调与自动化测试，完成后**自动走 Flow A（同步摘要 → Antigravity 独立审阅收敛）**。

## 核心规则

1. **动手前澄清并确认理解**：
   - **目标不明确时先多轮聚焦询问**：若用户给出的目标、边界或验收标准不够清晰，不要猜测着直接开工；先通过**多轮聚焦提问**（每轮 2～4 个具体问题，优先给出推荐选项）逐步缩小到可验证的交付范围与 Done 标准。
   - **范围清晰后一次确认**：输出简明确认（目标与 Done 标准 / 非目标 / 关键假设 / 拟拆任务与 `owner`、推理档位 `effort`、权限模式、是否启用双向 95% 审阅）。待用户肯定后持续推进全流程，仅在 **范围扩大**、**推翻 ADR** 或 **触发熔断** 时再次确认（用户说“直接做 / 不用确认”或极小单点改动跳过）。
2. **自动同步与双向审阅直到 ≥ 95% 一致**：
   - 工单开工前记录 `base_head`（非 Git 目录填 `"N/A"` 并豁免 Git 专属检查，改为直接核查相关文件与验证命令）；Git 仓若有预存脏改动，先存 `.ai/runs/<TASK-ID>-pre.patch` 以便按实际新增变更核查（不整文件排除）。首轮用 `git status --short`、`git diff <base_head>` 及直读未跟踪（`??`）文件覆盖全部提交/暂存/未暂存改动；进入下一轮前留存 `.ai/runs/<TASK-ID>-r<k>.diff` 作为增量复审基线。
   - **先跑有效性门禁再评分**：若 CLI 非零退出、报告缺失、上报 `blocked`/`needs_input`/越界请求或发生未授权修改，立即转 `blocked` 并在 `.ai/review.md` 追加 `ESCALATED` 记录上报用户，不得误入评分循环。
   - **判定优先级**（记 `consensus_metric(k) = min(执行方自评, 审阅方评分)`，首轮 `review_round = 1`）：
     1. 通过：`0` 未决 `P0`/`P1` 且 `consensus_metric(k) ≥ 95` → 写 `.ai/review.md`（`CONSENSUS_PASS`）并设 `done`。
     2. 轮次熔断：`review_round ≥ 3` → 设 `blocked`、写 `ESCALATED` 交用户终裁。
     3. 停滞熔断（仅 `review_round ≥ 2`）：`consensus_metric(k) ≤ consensus_metric(k-1)` 或同类分歧重复 → 设 `blocked`、写 `ESCALATED` 交用户终裁。
     4. 返工复审：第 2 轮起只复核未关闭项与新增改动；若 `0 P0/P1` 但 `< 95` 分，必须给出可执行的提分 `P2` 项并在下一轮落实；产物按 `-r1`/`-r2`/`-r3` 分轮落盘不覆盖。
   - **领域裁决权**：前端视觉/审美由你拍板（Codex 仅对交互逻辑、性能、可访问性与代码缺陷提 `P0/P1`）。
3. **原生 CLI 4 条铁律**：
   - 工单文件名一律使用 **ASCII kebab-case `<slug>`**（标题与正文用中文），中文内容一律写进 `.ai/tasks/TASK-NNN-<slug>.md`，命令行通过管道传 **100% 纯 ASCII 英文短句**给 `-`（`"<prompt>" | codex exec ... -`），规避 Windows PowerShell 5.1 `us-ascii` 管道乱码与非交互 stdin 阻塞。
   - 必须显式传 `-c model_reasoning_effort=low|medium|high|ultra`（默认 `medium`，返工可升档）。
   - `--json` 事件流按轮重定向落盘（只取首行 `thread_id`），正文读 `-o` 输出的 UTF-8 文件。
   - 敏感仓库执行改用 `--approve-for-me`（`exec`）或 `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review`（`resume`）；只读审阅固定用 `-s read-only -c approval_policy=never`（`resume` 用 `-c sandbox_mode=read-only -c approval_policy=never`）。
4. **派发保护与并行隔离**：禁止重复派发已处于 `in_progress`/`done` 或前置 `depends_on` 未完成的工单；仅当 `allowed_paths` 严格无交集时并行派发并加 `--worktree`，合并后用 `git worktree remove` 清理。
<!-- AGY-CODEX-WORKFLOW:END -->
