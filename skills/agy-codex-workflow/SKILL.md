---
name: agy-codex-workflow
description: >-
  Zero-script dual-agent development workflow where Antigravity acts as lead
  architect, UI designer, dispatcher, and independent reviewer while OpenAI
  Codex CLI executes coding tasks via native codex exec, resume, and review
  commands over lightweight .ai/ task cards. Activate when initializing .ai/
  collaboration files, drafting scoped task cards, dispatching or resuming
  Codex CLI runs, or reviewing Codex diffs.
---

# Antigravity + Codex Pure-CLI Workflow (v3)

Zero scripts, zero Python, zero dependencies. **Antigravity (Lead)** uses native tools + native `codex` CLI directly; `.ai/tasks/TASK-NNN-*.md` is the **single source of truth** for task state.

## Role Split

- **Handle directly in Antigravity (no Codex dispatch)**:
  - Simple, quick edits (copy/config/docs, trivial fixes, tiny single-file tweaks).
  - **Frontend page design & UI/UX implementation** (layout, visual hierarchy, color/typography, component styling, motion, responsive polish; pair with UI skills like `impeccable` when helpful).
  - Planning, `.ai/brief.md`, `.ai/decisions.md`, task cards, and independent review/acceptance.
- **Dispatch to Codex (`owner: codex`)**:
  - Backend services, algorithms, data processing, CLI/scripts, multi-file feature implementation or refactors, complex frontend logic/API plumbing, and test suites.
  - Codex modifies **only** `allowed_paths`, never touches `forbidden_paths`, never marks its own card `done`, and does not alter Antigravity's visual/UI design unless explicitly requested.

## Lifecycle

### 0. Pre-Flight Alignment Gate (Once Per Requirement)

Before writing non-trivial code or dispatching Codex for a new requirement, present a concise check:
1. **目标与完成标准（Done）**
2. **非目标（Out of Scope）**
3. **关键假设与待决点**
4. **拟拆任务预览**（标注 `owner` 为 Antigravity 直做或 Codex 派发、`allowed_paths`、推理档位 `effort`、权限模式）

Wait for affirmative user confirmation (skip when the user says "直接做 / 不用确认" or for tiny one-off fixes). Once confirmed, run the whole cycle continuously without re-asking per subtask; pause again only on **scope expansion**, **ADR reversal**, or **rework fuse** (`2` failed rework attempts on the same root cause).

### 1. Initialize or Upgrade a Project

Copy templates from [assets/project-template/](assets/project-template/GEMINI.md) (sibling files in the same directory) into the target repository:
- Create `.ai/brief.md`, `.ai/decisions.md`, `.ai/review.md`, `.ai/tasks/TASK-TEMPLATE.md`, and `.ai/runs/` (never overwrite existing project files unless asked).
- Ensure `.ai/runs/` is listed in `.gitignore`.
- For `GEMINI.md` and `AGENTS.md` (safe for legacy repos):
  - Missing → write template directly.
  - Exists without `<!-- AGY-CODEX-WORKFLOW:START -->` → **append** the marker block to the end, preserving all existing project rules.
  - Exists with markers → when upgrading, replace **only** the `START`..`END` block.

### 2. Create Scoped Task Card(s)

Create `.ai/tasks/TASK-NNN-<slug>.md` from `TASK-TEMPLATE.md` (supports Chinese or English slug). Fill in `owner`, `effort`, `permission_mode`, `depends_on`, `allowed_paths`, `forbidden_paths`, `verify_commands`, requirements, and acceptance criteria.

**Reasoning effort selection** (Antigravity picks during Phase 0; always pass explicitly so small tasks don't inherit `ultra` from `~/.codex/config.toml`):
- `low` (`fast`): boilerplate, simple utilities, routine unit tests, light read-only reviews.
- `medium` (`standard`, default): typical feature/endpoint work, ordinary bug fixes, single-module edits.
- `high` (`deep`): cross-file refactors, concurrency/state machines, complex API integration, tricky debugging.
- `ultra` (`ultra`): core algorithms, hard root-cause investigations, high-risk low-level changes.
- **Dynamic escalation**: when rejecting via `resume`, bump `effort` up one level if the lower effort missed the root cause.

### 3. Dispatch & Rework via Native `codex` CLI

**4 Ironclad Pure-CLI Guardrails:**
1. **Chinese in task files, short ASCII English piped into `-`**: Write all detailed requirements and rework feedback into `.ai/tasks/TASK-NNN-<slug>.md`; pipe a short ASCII English instruction via stdin into `-` (`"Read ..." | codex exec ... -` in PowerShell, or `printf '%s\n' "Read ..." | codex exec ... -` in bash/zsh). Piping into `-` both avoids Windows PowerShell 5.1 UTF-8/quoting bugs **and prevents `codex exec` from hanging forever on `Reading additional input from stdin...` inside non-TTY agent shells**.
2. **Always pass `-c model_reasoning_effort=<level>`** (bare value without inner quotes works cleanly across PowerShell 5.1, pwsh, bash, and zsh).
3. **Redirect `--json` to a log file, read `-o` for output**: Never let raw `--json` events flood stdout/context. Read the clean UTF-8 summary from `-o <file>`, and extract `thread_id` from line 1 of `.ai/runs/<TASK-ID>.jsonl` (`(Get-Content <jsonl> -TotalCount 1 | ConvertFrom-Json).thread_id`).
4. **Use OS sandbox on sensitive repos**: Default is `open` (`--dangerously-bypass-approvals-and-sandbox`, trusted Git repos only). For sensitive/production repos or `.env`-critical work, replace it with `--approve-for-me` (on `exec`) or `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` (on `resume`).

**Pre-flight check before running**: verify `owner: codex`, all `depends_on` cards are `done`, card is not already `in_progress`/`done`, `.ai/runs/` exists, and set card `status: in_progress`. Run Codex commands asynchronously with a reasonable notification timeout (e.g. `600s`) instead of polling.

**Command 1 — Dispatch (`codex exec`):**
```powershell
"Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-<slug>.md. Respect allowed_paths/forbidden_paths, run verify_commands, and report changed files, check results, risks, and any out-of-scope requests." | codex exec -C . --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-last.md - > .ai/runs/TASK-001.jsonl
```
- **Non-Git folder**: add `--skip-git-repo-check`.
- **Parallel tasks**: only when `allowed_paths` are strictly disjoint; add `--worktree`. Record `git worktree list` before/after to identify the new worktree path, inspect `git -C <wt> diff` / `git -C <wt> status`, merge changes back, and clean up with `git worktree remove <wt>`.
- **Manual handoff**: skip the CLI command and let the user run the task card directly in Codex Desktop/IDE.

After exit: extract `thread_id` (UUID from `thread.started` on line 1 of `.ai/runs/TASK-001.jsonl`), save it in card frontmatter `codex_thread_id`, and transition `status` to `in_review` (or `blocked` if Codex failed/escalated). Always give the user `codex resume <thread_id>` / `codex://threads/<thread_id>` if manual takeover is needed.

**Command 2 — Rework on Same Thread (`codex exec resume`):**
Append actionable feedback under `## 返工反馈` in the task card, increment `resume_count` (**halt and re-align with user if `resume_count >= 2` on the same root cause**), set `status: in_progress`, and run from the project (or worktree) root:
```powershell
"Read the latest rework feedback section in .ai/tasks/TASK-001-<slug>.md, fix the issues within allowed_paths, re-run verify_commands, and summarize results." | codex exec resume <thread_id> --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-resume-1.md - > .ai/runs/TASK-001-resume-1.jsonl
```
*(Note: `codex exec resume` does not take `-C` or `--approve-for-me`; run in the target working directory and use `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` when sandboxing.)*

**Command 3 — Optional Read-Only Second Review (`codex exec review`):**
```powershell
codex exec review --uncommitted -c sandbox_mode=read-only -c model_reasoning_effort=low -o .ai/runs/TASK-001-review.md
```
*(Use `--base <branch>` or `--commit <sha>` for branch/commit reviews.)*

### 4. Independent Review & Acceptance

1. Read `.ai/runs/TASK-001-last.md` (or latest resume report).
2. Inspect real `git status --short` and `git diff` — never trust self-reports alone. Verify every changed path fits `allowed_paths` and avoids `forbidden_paths` (if out-of-scope edits occurred, set `status: blocked` and revert or resolve with the user).
3. Independently re-run critical verification commands when warranted.
4. Append the verdict (`PASS` or `CHANGES_REQUESTED`) to `.ai/review.md` and update card `status` to `done` or `changes_requested`.
