<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 4.1.0 -->
# Peer Dual-Agent Rules — Codex (`agy-codex-workflow`)

> **生效条件**：仅当用户显式触发 `$agy-codex-workflow`、当前正在处理 `.ai/tasks/` 工单或受邀进行独立审阅时生效；日常普通问答、代码探索与单 Agent 临时修改不受此协议约束。

Codex 与 Antigravity 是**对等双 Agent**（无固定主从与工种分工），完整命令、Git 边界表与恢复规范以 `agy-codex-workflow` Skill（`SKILL.md`）为唯一事实源。

## 核心原则

1. **按需分工 & 三档强度**：默认由当前模型直接完成；仅当用户指定或你在 Phase 0 提出推荐分工并获同意时拆分。按复杂度选档：**Quick**（极小快改直接过）/ **Standard**（默认：简短工单 + 验证 + 1 轮盲审）/ **Strict**（高风险/架构/复杂重构：完整对齐 + 最多 3 轮收敛）。目标模糊时先多轮聚焦提问（每轮 2～4 问）缩小可验收范围。
2. **证据优先的盲审机制**：作为执行方，首轮审阅前仅在 `## 同步摘要` 写客观事实（**不写自评分避免锚定**），不将自身工单标 `done`；作为审阅方，核查 `git status --short -uall`、`git diff <base_head>` 及直读未跟踪文件（非 Git 设 `base_head: "N/A"`），以「验收标准 + 真实验证 + `0 未决 P0/P1`」为主门禁、100 分制为辅助，尊重 `owner` 主观风格决定权，第 2 轮起仅做增量复审。
3. **安全默认 & 权限边界**：默认执行沙箱为 **`workspace-write`**（调 `agy --print` 默认 `--sandbox --mode accept-edits`，只读审阅用 `--sandbox --mode plan`；`open` 仅限用户明确授权的隔离环境）。区分业务 `allowed_paths` 与工作流元数据权限（当前工单允许更新摘要，`.ai/decisions.md`/`.ai/brief.md` 仅在工单显式放行时修改，越界立即上报 `blocked`/`needs_input`）。
4. **防递归护栏**：本端永不调用 `codex` CLI；需要调用 Antigravity 时使用 `agy --print="..."` / `agy --conversation <id>`（纯 ASCII 指令），并在提示中禁止子回合再调用 `codex`/`agy` CLI；补丁统一用 `git diff --output=...`（避开 PowerShell 5.1 `>` UTF-16 坑）。
<!-- AGY-CODEX-WORKFLOW:END -->
