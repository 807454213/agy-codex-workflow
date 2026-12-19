# Architecture Decision Records (ADR)

> 已确认（Accepted）的架构决策对双方均生效，任一方不得擅自推翻；如发现缺陷请在交付或审阅摘要中提出，经用户同意后再修订。

---

## ADR-000: 采用 Antigravity ↔ Codex 对等双向纯 CLI 协作工作流
- **日期**: {{DATE}}
- **状态**: Accepted
- **背景**: 需要在零脚本、低摩擦的前提下实现跨模型灵活分工与可信的独立代码审阅。
- **决策**: 采用 `agy-codex-workflow`（v4.1）：无固定主从与工种分工、三档流程强度（`Quick`/`Standard`/`Strict`）、默认 `workspace-write` 沙箱、证据优先的盲审与双向对称原生 CLI（`codex exec` ↔ `agy --print`）。完整执行规范以 `SKILL.md` 为唯一事实源；任务状态落在 `.ai/tasks/TASK-NNN-<ascii-slug>.md`，运行日志落在 `.ai/runs/`（已忽略）。
