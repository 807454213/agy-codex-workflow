---
id: TASK-000
title: "简洁任务标题"
status: todo
owner: codex
effort: medium
permission_mode: open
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
  - ".ai/**"
verify_commands: []
review_round: 0
resume_count: 0
consensus_score: ""
updated_at: "{{TIMESTAMP}}"
---

# {{TASK_ID}}: {{TASK_TITLE}}

## 目标
- （填写目标与期望交付结果）

## 实施要求
1. （具体步骤、接口契约、边界条件；引用相关 ADR 如 `.ai/decisions.md#ADR-001`）

## 非本次范围（Out of Scope）
- （明确不顺手改动的内容）

## 验收标准
- [ ] 满足上述全部实施要求
- [ ] 所有改动位于 `allowed_paths` 内且未触碰 `forbidden_paths`
- [ ] `verify_commands` 全部执行并通过
- [ ] 双向审阅达成 `0 未决 P0/P1 且双方评分 ≥ 95`

## 同步摘要
- **最新轮次**：-
- **改动文件**：-
- **已跑验证**：-
- **执行方自评（0-100）**：-
- **风险 / 越界请求 / 备注**：-

## 审阅与收敛记录
| 轮次 | 执行方自评 | 审阅方评分 | 未决 P0/P1 | 结论 | 报告文件 |
|---|---|---|---|---|---|
<!-- REVIEW_LOG_END -->

## 返工反馈
- （未达 95% 一致时追加具体 `P0/P1` 与采纳的 `P2` 修改意见，随后自动触发 `codex exec resume` 或由 Antigravity 修复后复审）

## 交接备注
- （手动接管、Thread 链接或补充说明）
