# AIWorkflow Repository Rules (Antigravity)

本仓库是 `agy-codex-workflow`（v4 对等双向纯 CLI 极简版）的**唯一源仓库**。

- 保持**零脚本、零第三方依赖**：核心只维护 [SKILL.md](skills/agy-codex-workflow/SKILL.md)（唯一完整协议）与 `skills/agy-codex-workflow/assets/project-template/` 下的轻量纯文本模板（所有文件统一 UTF-8 无 BOM）。
- `skills/agy-codex-workflow/` 必须保持**完全自包含**，通过目录联接（Windows Junction）或软链安装到 `~/.gemini/config/skills/agy-codex-workflow` 与可选的 `~/.codex/skills/agy-codex-workflow`，严禁触碰 `~/.agents/skills/`。
- 保持**无固定主从与无固定工种分工**的设计原则，严禁重新写死“主 Agent / 执行 Agent”或固定前端/后端归属。
- 卸载 Windows Junction 严禁使用 `Remove-Item -Recurse` 或 `shutil.rmtree`（必须用 `cmd /c rmdir` 或仅删联接点 API）。
- 修改模板 `GEMINI.md` / `AGENTS.md` 时保留 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记并同步递增 `workflow-version`。
- 推送 GitHub 前确保无个人本机路径、密钥或临时文件残留；简单小改动直接完成，较大改动先确认理解再推进。
