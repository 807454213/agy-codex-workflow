# Architecture Decision Records (ADR)

> 已确认（Accepted）的架构决策对 Antigravity 与 Codex 双方均生效，任一方不得擅自推翻；如发现缺陷请在交付或审阅摘要的「风险与备注」中提出，经用户同意后再修订。

---

## ADR-000: 采用 Antigravity ↔ Codex 对等双 Agent 协作工作流
- **日期**: {{DATE}}
- **状态**: Accepted
- **决策**: Antigravity 与 Codex 作为对等双 Agent 协作，不预设固定主从或固定工种分工（默认由当前 Agent 直接推进，仅在用户指定或模型推荐并获同意时拆分任务）。非极小改动完成后自动同步摘要并由另一方按 100 分制独立审阅，直到 `0 未决 P0/P1 且 min(执行方自评, 审阅方评分) ≥ 95`（最多 3 轮，第 2 轮起停滞提前熔断）。任务状态以 `.ai/tasks/TASK-NNN-<ascii-slug>.md` 为唯一事实源，运行日志落在 `.ai/runs/`（已加入 `.gitignore`）。
