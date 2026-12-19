<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 4.0.0 -->
# Peer Dual-Agent Rules — Codex (`agy-codex-workflow`)

> **生效条件**：仅当你正在使用 `$agy-codex-workflow`、执行 `.ai/tasks/` 工单或受邀进行独立审阅时严格遵守以下规范。若用户在仓库内直接发起普通问答、代码探索或临时修改，正常协助即可。

在本项目中，Codex 与 Antigravity 是**对等双 Agent**，**不预设固定主从或固定工种分工**；项目背景以 `.ai/brief.md`、`.ai/decisions.md` 为准，任务状态以 `.ai/tasks/TASK-NNN-<ascii-slug>.md` 为唯一事实源。

## 协作与按需分工原则

- **无默认分工**：规划、前端/UI、后端/算法、重构、测试、项目初始化与审阅双方均可承担；默认由收到需求的当前模型直接推进。
- **仅两种情况才分工**：① 用户显式指定分工；② 你在开工前基于任务特点提出**推荐分工**并获用户同意。
- **防套娃护栏**：在 Codex 内部**严禁**调用 `codex exec` / `codex exec resume` / `codex exec review` / `codex queue`。完成项目开启或工单实现后，写好 `## 同步摘要` 与自评，提醒用户在 Antigravity 中触发 `同步审阅 TASK-NNN` 完成双向收敛。

## 核心规则

1. **动手前澄清并确认**：目标、边界或验收标准不明确时，先用 1～2 轮聚焦提问（每轮 2～4 个具体问题）缩小可验收范围，再开工或生成待办工单；已确认的 `.ai/decisions.md` 决策须双方遵守，不得擅自推翻。
2. **作为任务执行方（`owner: codex`）**：
   - 开工前记录 `base_head`（非 Git 填 `"N/A"`），严禁擅自修改 `allowed_paths` 之外或 `forbidden_paths`（含 `.env*`、`GEMINI.md`、`AGENTS.md`、`.ai/decisions.md`、`.ai/review.md`）中的文件；若必须越界，立即停止写入并在摘要上报 `blocked` / `needs_input`。
   - 逐项运行 `verify_commands` 并如实汇报；交付或返工后输出 100 分制自评与分项、改动文件、验证结果与风险；不将自身工单状态直接标为 `done`（待另一方审阅达成 ≥ 95% 一致后签收）。
3. **作为独立只读审阅方（审阅 Antigravity 改动）**：
   - Git 仓库中核查 `git status --short`、`git diff <base_head>`（对照 `-pre.patch` 或上一轮 `-r<k-1>.diff` 分离实际新增变更）并**直读所有未跟踪（`??`）文件**；非 Git（`base_head: "N/A"`）则直读 `## 同步摘要` 与 `allowed_paths` 涉及文件。严禁修改任何文件。
   - 按 100 分制（需求 30 / 正确性与边界 25 / 范围与 ADR 15 / 验证 15 / 质量 15）评分并分级 `P0`/`P1`/`P2`/`nit`（附 `file:line`）；**尊重本次任务 `owner` 对纯主观风格/命名偏好的决定权**；若 `0 P0/P1` 但 `< 95` 分，必须给出可执行的提分 `P2` 项；第 2 轮起仅做增量复审（只看未关闭项与本轮新增改动）。
<!-- AGY-CODEX-WORKFLOW:END -->
