---
id: TASK-000
title: "简洁任务标题（文件名请用 ASCII kebab-case，如 TASK-001-health-api.md）"
workflow_tier: standard
status: todo
owner: ""
effort: medium
permission_mode: workspace-write
base_head: ""
codex_thread_id: ""
agy_conversation_id: ""
review_thread_id: ""
worktree_path: ""
depends_on: []
allowed_paths:
  - "src/**"
forbidden_paths:
  - ".env*"
  - "**/.env*"
  - "GEMINI.md"
  - "AGENTS.md"
  - ".ai/decisions.md"
  - ".ai/review.md"
verify_commands: []
review_round: 0
resume_count: 0
review_score: ""
updated_at: "{{TIMESTAMP}}"
---

# {{TASK_ID}}: {{TASK_TITLE}}

## 目标
- （填写目标与期望交付结果；`owner` 按任务填 `antigravity` 或 `codex`）

## 实施要求
1. （具体步骤、接口契约、边界条件；引用相关 ADR 如 `.ai/decisions.md#ADR-001`）

## 非本次范围（Out of Scope）
- （明确不顺手改动的内容）

## 验收标准
- [ ] 满足上述全部实施要求
- [ ] 业务改动位于 `allowed_paths` 内且未触碰 `forbidden_paths`（当前工单同步摘要与 `.ai/runs/` 属工作流元数据）
- [ ] `verify_commands` 全部真实执行并通过
- [ ] 独立盲审满足 `0 未决 P0/P1` 且阻塞项已关闭

## 同步摘要
<!-- 盲审防锚定：首轮独立审阅完成前，仅填写客观事实，禁止写入执行方自评分 -->
- **最新轮次**：-
- **本轮改动文件**：-
- **已跑验证与真实输出**：-
- **风险 / 越界请求 / 备注**：-

## 审阅与收敛记录
| 轮次 | 审阅方 | 未决 P0/P1 | 未决阻塞 P2 | 辅助评分 | 结论 | 报告文件 |
|---|---|---|---|---|---|---|
<!-- REVIEW_LOG_END -->

## 返工反馈
- （未通过时由审阅方追加具体 `P0`/`P1` 与采纳的 `P2` 修改意见，随后由 `owner` 修复并触发增量复审）

## 交接备注
- **开工基线**：（Normal Git 记录 `base_head` 与 `.ai/runs/<ID>-pre.patch` 及预存未跟踪文件+大小；空仓填 `EMPTY_REPO`；非 Git 填 `N/A`）
- （手动接管、会话链接或补充说明）
