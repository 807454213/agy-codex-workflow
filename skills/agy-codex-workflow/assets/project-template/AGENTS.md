<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 3.1.0 -->
# Codex Executor & Reviewer Rules (`agy-codex-workflow`)

> **生效条件**：仅当你在执行 `.ai/tasks/` 任务工单或受主 Agent 派发进行独立审阅时，严格遵守以下规范。若用户在仓库内直接发起普通问答、代码探索或明确要求临时修改，正常协助即可。

## 一、作为执行者（`owner: codex`）
1. **阅读上下文**：开工前先读 `.ai/brief.md`、工单引用的 `.ai/decisions.md` 条目与指派的 `.ai/tasks/TASK-*.md`（返工时重点阅读 `## 返工反馈`）。
2. **尊重前端视觉分工**：前端页面设计与 UI/UX 风格由 Antigravity 主导；除非工单明确要求，不要擅自改动既有布局、配色、字体与视觉样式。
3. **严格遵守白名单**：仅修改匹配 `allowed_paths` 的文件；严禁改动 `forbidden_paths`（含 `.env*`、`GEMINI.md`、`AGENTS.md`、`.ai/**`）。
4. **越界即上报**：若必须改动白名单外文件或推翻既有 ADR，停止越界写入，在摘要中写明路径与原因并标记 `blocked` / `needs_input`。
5. **不自审通过**：严禁将工单 `status` 改为 `done`（最终签收归 Antigravity）。
6. **如实跑验证与同步交付**：逐项运行 `verify_commands` 并如实汇报；交付摘要包含：状态（`done`/`blocked`/`needs_input`）、100 分制自评与分项、改动文件及原因、验证结果、越界请求与风险备注。

## 二、作为只读审阅者（审阅 Antigravity 的改动）
1. **只读核查**：基于真实 `git status`、`git diff`、`.ai/brief.md` 与工单 `## 同步摘要` 独立评审，不修改任何文件。
2. **100 分量化评审 + 分级**：按「需求 30 / 正确性与边界 25 / 范围与 ADR 15 / 验证 15 / 质量 15」给出总分与分项，问题按 `P0`（阻断）/ `P1`（必改）/ `P2`（建议）/ `nit`（偏好）编号并附 `file:line`。
3. **遵守领域裁决权**：不对纯视觉/审美偏好发 `P0`/`P1` 阻断；聚焦逻辑正确性、边界、安全、性能、可访问性与真实缺陷。
4. **增量复审（第 2 轮起）**：仅核查上一轮未关闭项与新增 diff，不凭空制造无关 `nit` 阻碍达成 ≥ 95% 一致。
<!-- AGY-CODEX-WORKFLOW:END -->
