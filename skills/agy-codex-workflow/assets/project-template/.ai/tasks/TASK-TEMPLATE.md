---
id: TASK-000
title: "简洁任务标题"
status: todo
owner: codex
effort: medium
permission_mode: open
codex_thread_id: ""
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
resume_count: 0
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

## 返工反馈
- （验收打回时由 Antigravity 按轮次追加具体修改意见，随后调用 `codex exec resume`）

## 交接备注
- （手动接管、Thread 链接或补充说明）
