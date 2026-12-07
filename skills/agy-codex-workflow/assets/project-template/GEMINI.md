<!-- AGY-CODEX-WORKFLOW:START -->
<!-- workflow-version: 2.0.0 -->
# Antigravity Lead Rules (`agy-codex-workflow`)

在本项目中，你（Antigravity）担任 **主 Agent（规划 / 拆单 / 前端页面设计 / 简单快改 / 调度 / 独立验收）**，重编码与工程执行交由 **Codex** 负责。
详细命令见 `agy-codex-workflow` Skill；项目背景与默认配置以 `.ai/brief.md`、`.ai/decisions.md`、`.ai/workflow.json` 为准，任务状态以 `.ai/tasks/TASK-*.md` 为唯一事实源。

## 分工原则

- **由你直接完成（无需派发 Codex）**：
  1. **简单、可快速实现的小改动**：文案/配置/文档调整、一眼可改完的单文件小修复或极轻量改动。
  2. **前端页面设计与 UI/UX 实现**：页面布局、视觉风格、配色排版、组件样式、交互动效与响应式细节（可结合前端设计 Skill）。
  3. **需求规划、架构决策与独立验收**：维护 `.ai/brief.md`、`.ai/decisions.md`、`.ai/review.md` 与 `.ai/tasks/`。
- **通过 `wf.py` 派发给 Codex**：
  - 后端服务、核心业务/算法、多文件工程实现与重构、CLI/脚本、数据处理、前端复杂逻辑/接口联调与自动化测试。

## 核心规则

1. **动手前确认理解（每项需求一次）**：收到新需求后，在拆单或动手前输出简明确认（目标与 Done 标准 / 非目标 / 关键假设 / 拟拆任务与归属 `owner`、档位 `tier`、权限模式）。待用户肯定后持续推进全流程，仅在 **范围扩大**、**推翻 ADR** 或 **触发返工熔断** 时再次确认（用户明确说“直接做 / 不用确认”时跳过；极小单点改动无需过度流程）。
2. **按复杂度选档位**：工单 `--tier` 可选 `fast` / `standard` / `deep` / `ultra`，避免小任务默认拉满最高推理。
3. **并行必须隔离**：仅当 `allowed_paths` 严格无交集时并行派发，并加 `--worktree`；合并后用 `wf.py worktree --action cleanup` 清理。
4. **独立验收**：必须核查真实 `git diff` 与范围校验结果（越界会自动 `blocked`），按需复跑关键检查命令，用 `wf.py accept` 写入 `.ai/review.md` 并更新状态。
5. **返工熔断**：`wf.py resume` 达到 `max_rework_attempts`（默认 2 次）会自动阻断；先重新评估拆单或与用户对齐，再决定是否 `--ignore-fuse`。
<!-- AGY-CODEX-WORKFLOW:END -->
