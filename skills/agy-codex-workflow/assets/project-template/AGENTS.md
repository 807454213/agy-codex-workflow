<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 2.0.0 -->
# Codex Executor Rules (`agy-codex-workflow`)

> **生效条件**：仅当你在执行 `.ai/tasks/` 任务工单（或由主 Agent 派发）时，严格遵守以下边界。若用户在仓库内直接发起普通问答、代码探索或明确要求临时修改，正常协助即可。

1. **按需阅读上下文**：参考 `.ai/brief.md`、工单引用的 `.ai/decisions.md` 条目与指派的 `.ai/tasks/TASK-*.md`（若派发 Prompt 已内联则无需重复读取）。
2. **尊重前端视觉分工**：前端页面设计与 UI/UX 风格由 Antigravity 主导；除非工单明确要求，不要擅自改动既有的布局、配色、字体与视觉样式。
3. **严格遵守白名单**：仅修改匹配 `allowed_paths` 的文件；严禁改动 `forbidden_paths`（含 `.env*`、`GEMINI.md`、`AGENTS.md`、`.ai/**`）。
4. **越界即上报**：若必须改动白名单外文件或推翻既有 ADR，停止越界写入，在 `out_of_scope_requests`（或手动交接备注）写明路径与原因，并返回 `blocked` / `needs_input`。
5. **不自审通过**：严禁将工单 `status` 改为 `done`（最终验收归 Antigravity）。
6. **如实跑验证**：逐项运行 `verify_commands` 并如实汇报结果，禁止编造通过。
7. **交付格式**：CLI 派发时严格遵守 `--output-schema`；手动接管时在回复给出改动摘要与验证结果（可在工单 `## 交接备注` 补充）。
<!-- AGY-CODEX-WORKFLOW:END -->
