# AIWorkflow Repository Rules (Antigravity)

本仓库是 `agy-codex-workflow`（v2）的**唯一源仓库**。

- `skills/agy-codex-workflow/` 必须保持**完全自包含**，通过 `scripts/install.py` 以 Junction 联接到 `~/.gemini/config/skills/agy-codex-workflow`。
- `scripts/wf.py` 与 `scripts/install.py` 仅使用 **Python 3.10+ 标准库**，禁止引入第三方依赖；所有文件读写统一 UTF-8 无 BOM。
- 修改 `schemas/*.schema.json` 时必须遵守 OpenAI strict JSON Schema 约束（每个 `object` 含 `additionalProperties: false` 且 `required` 覆盖全部属性）。
- 修改模板 `GEMINI.md` / `AGENTS.md` 时保留 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记并递增 `workflow-version`。
- 简单小改动或前端页面设计直接完成；较大改动先确认理解再推进。
