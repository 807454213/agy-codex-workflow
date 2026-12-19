# Architecture Decision Records (ADR)

> 由主 Agent（Antigravity）维护。已确认（Accepted）的决策对双方生效，Codex 不得擅自推翻；如发现缺陷请在交付或审阅摘要的「风险与备注」中提出。

---

## ADR-000: 采用 Antigravity + Codex 纯 CLI 双向审阅协作工作流
- **日期**: {{DATE}}
- **状态**: Accepted
- **决策**: Antigravity 负责规划、拆单、前端页面设计与 UI/UX、极小快改及验收；Codex 通过原生 `codex exec / resume` 负责后端/核心编码、多文件重构、测试与独立只读审阅。非极小改动完成后自动同步摘要并执行双向 100 分制审阅，直到 `0 未决 P0/P1 且 min(执行方自评, 审阅方评分) ≥ 95`（最多 3 轮，第 2 轮起停滞提前熔断）。任务状态以 `.ai/tasks/TASK-NNN-<ascii-slug>.md` 为唯一事实源，运行日志落在 `.ai/runs/`（已加入 `.gitignore`）。
