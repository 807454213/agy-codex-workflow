---
name: agy-codex-workflow
description: >-
  Antigravity-lead, Codex-executor dual-agent development workflow using .ai/
  task cards and a single pure-Python CLI (scripts/wf.py wrapping codex exec,
  resume, review). Activate only when setting up or running .ai/ task cards,
  dispatching or resuming Codex execution, accepting/rejecting task diffs, or
  checking workflow status.
---

# Antigravity + Codex Dual-Agent Workflow (v2)

**Antigravity (Lead)** owns requirements, architecture, task splitting, **frontend page/UI design**, **quick small edits**, dispatch, and independent acceptance.
**Codex (Executor)** owns backend/core logic, multi-file engineering, complex state/API plumbing, CLI/scripts, refactoring, and automated tests inside `allowed_paths`.
`.ai/tasks/TASK-NNN-*.md` frontmatter is the **single source of truth** (no duplicated status board in `plan.md`).

All commands invoke `<SKILL_DIR>/scripts/wf.py` via `python` with `--root <repo>` (defaults to `.`).

## Role Split & Direct-Execution Rules

- **Handle directly in Antigravity (no Codex dispatch needed)**:
  - Simple, quick edits (copy/config/docs, trivial bug fixes, tiny single-file tweaks).
  - **Frontend page design & UI/UX implementation** (visual hierarchy, layout, color/typography, component styling, motion, responsive polish; pair with UI design skills like `impeccable` when helpful).
  - Planning, `.ai/brief.md`, `.ai/decisions.md`, task cards, and independent review/acceptance.
- **Dispatch to Codex (`owner: codex`)**:
  - Backend services, algorithms, data processing, CLI/automation scripts, multi-file feature implementation or refactors, complex frontend business logic/API integration, and test suites.
  - Codex edits **only** `allowed_paths`, never touches `forbidden_paths` (including `GEMINI.md`, `AGENTS.md`, `.env*`, `.ai/**`), never marks its own card `done`, and does not alter Antigravity's visual/UI design unless explicitly requested in the card.

## Lifecycle

### 0. Pre-Flight Alignment Gate (Once Per Requirement)
Before writing non-trivial code or dispatching Codex for a new requirement, present a brief check:
1. **目标与完成标准（Done）**
2. **非目标（Out of Scope）**
3. **关键假设与待决点**
4. **拟拆任务预览**（标注 `owner` 为 Antigravity 直做还是 Codex 派发、文件白名单、推理档位 `tier`、权限模式）

Wait for user confirmation (skip only when the user says "直接做 / 不用确认"). Very tiny one-off fixes do not require ceremony. Once confirmed, run the whole cycle continuously without re-asking per subtask; pause again only on **scope expansion**, **ADR reversal**, or **rework fuse tripped** (`max_rework_attempts`, default `2`).

### 1. Initialize or Upgrade a Project
```powershell
python "<SKILL_DIR>/scripts/wf.py" init --root "."
```
- Safe for legacy repos: wraps rules in `<!-- AGY-CODEX-WORKFLOW:START/END -->` and appends without overwriting existing `GEMINI.md` / `AGENTS.md`.
- Options: `--mode open|auto-approve|workspace|read-only`, `--update-rules`, `--update-template`, `--skip-gitignore`.

### 2. Create Scoped Task Card(s)
```powershell
python "<SKILL_DIR>/scripts/wf.py" new --root "." `
  --title "新增健康检查接口" `
  --owner codex `
  --allowed "src/api/**" "tests/api/**" `
  --verify "pytest tests/api/test_health.py" `
  --tier standard `
  --goal "暴露 GET /health 并返回服务状态"
```
- Config precedence: **CLI flags > task card frontmatter > `.ai/workflow.json` > defaults**.
- Card `forbidden_paths` are always **unioned** with `default_forbidden_paths`.
- Use `--owner antigravity` when tracking frontend UI design or lead tasks alongside Codex tasks (`dispatch` refuses `owner: antigravity` unless `--force`).
- Reasoning tiers in `.ai/workflow.json` (Antigravity picks per task during Phase 0 and lists them for user approval; set `""` to inherit `~/.codex/config.toml`):
  - `fast` (`low`): boilerplate/mechanical edits, simple utilities, routine unit tests, light second-opinion reviews.
  - `standard` (`medium`, default): typical feature/endpoint work, ordinary bug fixes, single-module tasks.
  - `deep` (`high`): cross-file refactors, concurrency/state machines, complex API integration, tricky debugging.
  - `ultra` (`ultra`): core algorithms, hard root-cause investigations, high-risk low-level changes.
  - **Dynamic escalation**: when rejecting via `resume`, bump `--tier` up one level if the lower tier missed the root cause.
- Add `--depends-on TASK-001` when order matters (`dispatch` blocks until dependencies are `done`).

### 3. Dispatch to Codex (Auto or Manual)
```powershell
python "<SKILL_DIR>/scripts/wf.py" dispatch --root "." --task ".ai/tasks/TASK-001-新增健康检查接口.md"
```
- **Long-running note**: Codex tasks can take 1–10 min; run asynchronously in background with a notification timeout instead of polling. Default timeout is `600s` (`--timeout 0` disables).
- **Parallel tasks**: Ensure `allowed_paths` are strictly disjoint and pass `--worktree`. Inspect/clean later with `wf.py worktree`.
- **Manual handoff**: Add `--dry-run` to write `.ai/runs/<TASK-ID>/<ts>-dispatch.prompt.md` without launching `codex`.
- **Exit codes**:
  - `0` = Codex exited cleanly with valid scope (`in_review` if `result.status == "done"`, else `blocked` for clean escalation).
  - `2` = Scope violation (`forbidden`/`outside_allowed`) or unverified worktree (`blocked`).
  - `3` = Pre-flight guard (wrong owner, unfinished dependency, duplicate dispatch) or rework fuse tripped.
  - `124` = Process timeout; other non-zero = Codex CLI error.

### 4. Independent Review, Rework & Acceptance
1. Inspect `.ai/runs/<TASK-ID>/*-result.json`, `*-meta.json`, and **real `git diff` / `git status`**.
2. Optional fresh-context read-only Codex review:
   ```powershell
   python "<SKILL_DIR>/scripts/wf.py" review --root "." --task-id TASK-001 --uncommitted
   ```
3. Re-run critical verification commands independently when warranted.
4. Record verdict in `.ai/review.md` and update card status:
   - **Pass**: `python "<SKILL_DIR>/scripts/wf.py" accept --root "." --task "<card>" --verdict pass --note "diff 与单测均通过"`
   - **Reject & rework** (reuses same Codex thread):
     ```powershell
     python "<SKILL_DIR>/scripts/wf.py" accept --root "." --task "<card>" --verdict reject --note "修复空值处理并补回归测试"
     python "<SKILL_DIR>/scripts/wf.py" resume --root "." --task "<card>" --feedback "修复 src/api/health.py:24 空值处理并补单测"
     ```
     Exceeding `max_rework_attempts` **halts with exit code 3**; re-align with user or pass `--ignore-fuse`.

### 5. Status, Manual Takeover & Worktree Cleanup
```powershell
python "<SKILL_DIR>/scripts/wf.py" status --root "."              # add --markdown or --json
python "<SKILL_DIR>/scripts/wf.py" worktree --root "." --action list
python "<SKILL_DIR>/scripts/wf.py" worktree --root "." --task "<card>" --action diff
python "<SKILL_DIR>/scripts/wf.py" worktree --root "." --task "<card>" --action cleanup
```
`status` prints copy-ready `codex resume <thread_id>` and `codex://threads/<thread_id>` links for manual takeover.

## Permission Modes (`--mode`)
- `open` *(default for dispatch/resume)*: `--dangerously-bypass-approvals-and-sandbox` (trusted Git repos only; guarded by post-run delta & gitignored forbidden snapshot).
- `auto-approve`: `--approve-for-me` on `exec`; `-c sandbox_mode="workspace-write"` on `resume` (CLI lacks `--approve-for-me` on `resume`).
- `workspace`: workspace-write sandbox.
- `read-only` *(default for review)*: read-only inspection.

Schema: [schemas/codex-result.schema.json](schemas/codex-result.schema.json)
