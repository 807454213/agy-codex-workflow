# AIWorkflow Repository Rules (Codex)

本仓库是 `agy-codex-workflow`（v3 纯 CLI 极简版）的源仓库。

- 保持零脚本、纯文本 UTF-8 无 BOM 规范；禁止引入多余脚本或外部依赖。
- 卸载 Windows Junction 严禁使用 `Remove-Item -Recurse` 或 `shutil.rmtree`（必须用 `cmd /c rmdir` 或仅删联接点 API）。
- 修改模板 `GEMINI.md` / `AGENTS.md` 时保留 `<!-- AGY-CODEX-WORKFLOW:START/END -->` 标记并同步 `workflow-version`。
- 公开文件内禁止写入本机绝对路径或隐私信息。
