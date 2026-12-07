---
id: TASK-000
title: "Replace with concise task title"
status: todo
owner: codex
tier: standard
permission_mode: open
codex_thread_id: ""
worktree_path: ""
base_head: ""
depends_on: []
allowed_paths:
  - "src/**"
forbidden_paths: []
verify_commands: []
resume_count: 0
updated_at: "{{TIMESTAMP}}"
---

# {{TASK_ID}}: {{TASK_TITLE}}

## 目标
{{TASK_GOAL}}

## 实施要求
1. （具体步骤、接口契约、边界条件；引用相关 ADR 如 `.ai/decisions.md#ADR-001`）

## 非本次范围（Out of Scope）
- （明确不顺手改动的内容）

## 验收标准
- [ ] 满足上述全部实施要求
- [ ] 所有改动位于 `allowed_paths` 内且未触碰 `forbidden_paths`
- [ ] `verify_commands` 全部执行并通过

## 执行记录
| 时间 | 动作 | 退出码 | 结果 | 范围校验 | Thread | 报告 |
|---|---|---|---|---|---|---|
<!-- RUN_LOG_END -->

## 交接备注
- （手动接管或补充说明可追加在此处）
