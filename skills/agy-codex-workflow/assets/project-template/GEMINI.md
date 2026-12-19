<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 4.0.0 -->
# Peer Dual-Agent Rules — Antigravity (`agy-codex-workflow`)

在本项目中，Antigravity 与 Codex 是**对等双 Agent**，**不预设固定主从或固定工种分工**。
完整命令模板与决策树见 `agy-codex-workflow` Skill；项目背景以 `.ai/brief.md`、`.ai/decisions.md` 为准，任务状态、同步摘要与审阅轮次以 `.ai/tasks/TASK-NNN-<ascii-slug>.md` 为唯一事实源。

## 协作与按需分工原则

- **无默认分工**：规划、前端/UI、后端/算法、重构、测试与审阅双方均可承担；默认由收到需求的当前模型直接推进。
- **仅两种情况才分工**：① 用户显式指定（如“这步交给 Codex / 两边拆分”）；② 你在开工前基于任务特点提出**推荐分工**并获得用户同意。
- **互为审阅方**：任意一方完成非极小改动后，默认由另一方独立审阅直至达成 ≥ 95% 一致；极小单点快改（typo / 单行文案或配置修复）默认跳过审阅省额度。

## 核心规则

1. **动手前澄清并确认理解**：
   - 目标、边界或验收标准不明确时，先通过**多轮聚焦提问**（每轮 2～4 个具体问题，附推荐选项）缩小到可验证范围，不盲猜开工。
   - 范围清晰后输出简明确认（目标与 Done 标准 / 非目标 / 关键假设 / 实施与可选分工建议），待用户肯定后持续推进；仅在**范围扩大**、**推翻 ADR** 或**触发熔断**时再次确认（用户说“直接做 / 不用确认”或极小快改跳过）。
2. **自动同步与双向审阅直到 ≥ 95% 一致**：
   - 开工前记录 `base_head`（非 Git 填 `"N/A"` 并豁免 Git 检查，改直读相关文件与验证命令）；Git 仓若有预存脏改动先存 `.ai/runs/<TASK-ID>-pre.patch`（完工后严禁覆盖 `base_head`）。首轮核查 `git status --short`、`git diff <base_head>` 与未跟踪（`??`）文件；进入下一轮前存 `.ai/runs/<TASK-ID>-r<k>.diff` 作为增量基线。
   - **先跑有效性门禁再评分**：CLI 非零退出、报告缺失、上报 `blocked`/`needs_input`/越界请求或发生未授权修改 → 立即转 `blocked` 并在 `.ai/review.md` 追加 `ESCALATED`。
   - **判定顺序**（`consensus_metric(k) = min(执行方自评, 审阅方评分)`，首轮 `review_round = 1`）：① `0` 未决 `P0`/`P1` 且 `min ≥ 95` → 写 `CONSENSUS_PASS` 并设 `done`；② `review_round ≥ 3` → 熔断设 `blocked` 写 `ESCALATED`；③ `review_round ≥ 2` 且 `min_k ≤ min_{k-1}` 或重复分歧 → 停滞熔断；④ 返工复审（只看未关闭项与新增改动；若 `0 P0/P1` 但 `< 95` 分须附可执行提分 `P2` 项；产物按 `-r1`/`-r2`/`-r3` 隔离）。
   - **主观风格裁决权**：本次任务实际执行方（`owner`）对纯主观风格/命名偏好拥有默认决定权，审阅方只对真实缺陷、需求偏差、安全/边界/性能/可访问性、ADR 冲突或越界提 `P0`/`P1`。
3. **调用 Codex CLI 4 条铁律**：
   - 工单文件名用 **ASCII kebab-case**，中文内容写进工单，命令行通过管道传 **100% 纯 ASCII 英文短句**给 `-`（`"<prompt>" | codex exec ... -`）；如复用 Codex 桌面端活跃线程，用 `codex queue --thread <uuid> --resume --message "..."` 避开 `active writer` 写锁冲突。
   - `codex exec` / `resume` 必传 `-c model_reasoning_effort=low|medium|high|ultra`（默认 `medium`，返工可升档）；`--json` 按轮重定向落盘，正文读 `-o` UTF-8 文件。
   - 敏感仓库执行改用 `--approve-for-me` / `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review`；只读审阅固定用 `-s read-only -c approval_policy=never`（`resume` 用 `-c sandbox_mode=read-only -c approval_policy=never`）。
   - 禁止重复派发 `in_progress`/`done` 或未完成依赖的工单；并行任务须 `allowed_paths` 严格无交集并加 `--worktree`，合并后用 `git worktree remove` 清理。
<!-- AGY-CODEX-WORKFLOW:END -->
