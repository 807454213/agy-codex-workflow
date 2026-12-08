# AIWorkflow Repository Rules (Antigravity)

本仓库是 `agy-codex-workflow`（v3 纯 CLI 极简版）的**唯一源仓库**。

- 保持**零脚本、零第三方依赖**：核心只维护 [SKILL.md](skills/agy-codex-workflow/SKILL.md) 与 `skills/agy-codex-workflow/assets/project-template/` 下的纯文本模板（所有文件统一 UTF-8 无 BOM）。
- `skills/agy-codex-workflow/` 必须保持**完全自包含**，通过目录联接（Windows Junction）或软链安装到 `~/.gemini/config/skills/agy-codex-workflow`，不触碰 `~/.agents/skills/`。
- 修改模板 `GEMINI.md` / `AGENTS.md` 时保留 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记并递增 `workflow-version`。
- 推送 GitHub 前确保无个人本机路径、密钥或临时文件残留。
- 简单小改动或前端页面设计直接完成；较大改动先确认理解再推进。
