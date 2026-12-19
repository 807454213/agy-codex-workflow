<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 4.1.0 -->
# Peer Dual-Agent Rules — Antigravity (`agy-codex-workflow`)

> **生效条件**：仅当用户显式触发 `agy-codex-workflow`、当前正在处理 `.ai/tasks/` 工单或受邀进行独立审阅时生效；日常普通问答、代码探索与单 Agent 临时修改不受此协议约束。

Antigravity 与 Codex 是**对等双 Agent**（无固定主从与工种分工），完整命令、Git 边界表与恢复规范以 `agy-codex-workflow` Skill（`SKILL.md`）为唯一事实源。

## 核心原则

1. **按需分工 & 三档强度**：默认由当前模型直接完成；仅当用户指定或你在 Phase 0 提出推荐分工并获同意时拆分。按复杂度选档：**Quick**（极小快改直接过）/ **Standard**（默认：简短工单 + 验证 + 1 轮盲审）/ **Strict**（高风险/架构/复杂重构：完整对齐 + 最多 3 轮收敛）。目标模糊时先多轮聚焦提问（每轮 2～4 问）缩小可验收范围。
2. **证据优先的盲审机制**：首轮审阅前仅在工单 `## 同步摘要` 写客观事实（改动文件、验证结果、风险），**不写自评分避免锚定**；以「验收标准 + 真实验证 + `0 未决 P0/P1`」为主门禁、100 分制为辅助，第 2 轮起做增量复审，停滞按未解决缺陷集合是否缩小判定（最多 3 轮，熔断必写 `ESCALATED` 到 `.ai/review.md`）。主观风格偏好归本次 `owner` 决定。
3. **安全默认 & 权限边界**：默认执行沙箱为 **`workspace-write`**（`open` 仅限用户明确授权的隔离/受信任环境）；只读审阅强制 `-s read-only -c approval_policy=never`。区分业务 `allowed_paths` 与工作流元数据权限（当前工单允许更新摘要，`.ai/runs/` 忽略，`.ai/review.md` 仅签收/熔断时串行追加）。
4. **防递归护栏**：本端永不调用 `agy` CLI；每次调用 `codex exec` / `codex queue` 必须使用纯 ASCII 管道指令并在提示中禁止子回合再调用 `codex`/`agy` CLI；补丁统一用 `git diff --output=...`（避开 PowerShell 5.1 `>` UTF-16 坑）。
<!-- AGY-CODEX-WORKFLOW:END -->
