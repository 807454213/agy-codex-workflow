---
id: TASK-000
title: "简洁任务标题（文件名请用 ASCII kebab-case，如 TASK-001-health-api.md）"
status: todo
owner: ""
effort: medium
permission_mode: open
base_head: ""
codex_thread_id: ""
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
consensus_score: ""
updated_at: "{{TIMESTAMP}}"
---

# {{TASK_ID}}: {{TASK_TITLE}}

## 目标
- （填写目标与期望交付结果；`owner` 按任务填写 `antigravity` 或 `codex`）

## 实施要求
1. （具体步骤、接口契约、边界条件；引用相关 ADR 如 `.ai/decisions.md#ADR-001`）

## 非本次范围（Out of Scope）
- （明确不顺手改动的内容）

## 验收标准
- [ ] 满足上述全部实施要求
- [ ] 所有改动位于 `allowed_paths` 内且未触碰 `forbidden_paths`
- [ ] `verify_commands` 全部执行并通过
- [ ] 双向审阅达成 `0 未决 P0/P1 且 min(执行方自评, 审阅方评分) ≥ 95`

## 同步摘要
- **最新轮次**：-
- **本轮改动文件**：-
- **已跑验证**：-
- **执行方自评（0-100）**：-
- **风险 / 越界请求 / 备注**：-

## 审阅与收敛记录
| 轮次 | 执行方自评 | 审阅方评分 | 最低分（指标） | 未决 P0/P1 | 结论 | 报告文件 |
|---|---|---|---|---|---|---|
<!-- REVIEW_LOG_END -->

## 返工反馈
- （未达 95% 一致时由审阅方追加具体 `P0`/`P1` 与采纳/提分 `P2` 修改意见，随后由 `owner` 修复并触发增量复审）

## 交接备注
- **开工前预存改动基线**：（Git 仓开工前若 `git status --short` 非空，保存 `.ai/runs/<TASK-ID>-pre.patch` 并在此记录预存未跟踪文件；非 Git 目录设 `base_head: "N/A"`）
- （手动接管、Thread 链接或补充说明）
