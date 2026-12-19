# Project Brief

> 项目背景、技术栈与可配置偏好的唯一事实源；完整协作协议见 `agy-codex-workflow` Skill。

## 项目名称
{{PROJECT_NAME}}

## 目标（Goals）
- （填写本项目要解决的核心问题与最终交付物）

## 非目标（Non-Goals）
- （明确本期不做的内容，防止范围蔓延）

## 技术栈与运行环境
- 语言 / 框架：
- 包管理 / 构建工具：
- 运行平台：
- 关键依赖与环境变量：

## 项目级协作偏好（可按项目覆写）
- 分工策略：无固定分工（用户指定或模型在 Phase 0 推荐并获同意后拆分）
- 默认流程强度：`Standard`（可选 `Quick` / `Standard` / `Strict`）
- 默认执行权限：`workspace-write`（`open` 仅限明确授权的隔离/受信任环境）
- 默认推理档位：`medium`（按任务可选 `low` / `medium` / `high` / `ultra` 或 `agy` 对应档位）
- 全局保护路径：`.env*`、`**/.env*`、`GEMINI.md`、`AGENTS.md`、`.ai/decisions.md`、`.ai/review.md`（架构/规划工单可显式将 `.ai/decisions.md` 或 `.ai/brief.md` 加入 `allowed_paths`）

## 代码规范与全局约束
- 保持最小改动，不引入未讨论的重构或新依赖。
- 禁止在仓库中提交密钥、Token、`.env` 等敏感文件。
- （补充本项目特有的目录规范、命名规则、错误处理要求）

## 全局工程检查命令
```powershell
# 构建 / 类型检查
# 单元测试
# Lint / 格式化
```
