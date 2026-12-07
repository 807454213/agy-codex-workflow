# Architecture Decision Records (ADR)

> 由主 Agent（Antigravity）维护。已确认（Accepted）的决策对双方生效，Codex 不得擅自推翻；如发现缺陷请在 `risks_and_notes` 中提出。

---

## ADR-000: 采用 Antigravity + Codex 双 Agent 混合协作工作流
- **日期**: {{DATE}}
- **状态**: Accepted
- **决策**: Antigravity 负责规划、拆单、前端页面设计与 UI/UX、简单快改及独立验收；Codex 负责后端/核心编码、多文件重构与测试验证；任务状态以 `.ai/tasks/TASK-*.md` 为唯一事实源，运行日志落在 `.ai/runs/`（已忽略）。
