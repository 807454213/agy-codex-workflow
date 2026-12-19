---
name: agy-codex-workflow
description: >-
  Zero-script dual-agent development workflow where Antigravity acts as lead
  architect, UI designer, dispatcher, and reviewer while OpenAI Codex CLI
  executes coding and independent read-only reviews via native codex exec and
  resume commands over .ai/ task cards, automatically syncing and running
  bidirectional review rounds until both sides reach >= 95% consensus. Activate
  when initializing .ai/ collaboration files, drafting scoped task cards,
  dispatching or resuming Codex CLI runs, or running mutual review loops.
---

# Antigravity + Codex Pure-CLI Workflow (v3.1)

Zero scripts, zero Python, zero dependencies. **Antigravity (Lead)** uses native tools + native `codex` CLI directly; `.ai/tasks/TASK-NNN-*.md` is the **single source of truth** for task state, sync summaries, and review rounds.

## Role Split

- **Handle directly in Antigravity (`owner: antigravity`)**:
  - Tiny quick edits (typos, 1-line copy/config/comment tweaks — **skips mutual review by default** to save tokens).
  - **Frontend page design & UI/UX implementation** (layout, visual hierarchy, color/typography, component styling, motion, responsive polish; pair with UI skills like `impeccable` when helpful).
  - Planning, `.ai/brief.md`, `.ai/decisions.md`, task cards, and independent review/acceptance.
- **Dispatch to Codex (`owner: codex`)**:
  - Backend services, algorithms, data processing, CLI/scripts, multi-file feature implementation or refactors, complex frontend logic/API plumbing, and test suites.
  - Codex edits **only** `allowed_paths`, never touches `forbidden_paths`, never marks its own card `done`, and does not alter Antigravity's visual/UI design unless explicitly requested.

## Bidirectional Auto-Sync & 95% Consensus Protocol

Applies automatically to all **non-trivial work on either side** (scoped Codex tasks AND Antigravity's frontend UI, architecture, or multi-line code changes). Skip only for tiny single-point quick edits unless the user explicitly asks for mutual review.

### 100-Point Rubric & Pass Gate
| Dimension | Max | Criteria |
|---|---|---|
| 需求契合度 (Requirements Fit) | 30 | Meets goals, acceptance criteria, and scope completely |
| 正确性与边界 (Correctness & Edge Cases) | 25 | Logic soundness, error/null handling, security, no regressions |
| 范围与架构合规 (Scope & ADR Compliance) | 15 | Respects `allowed_paths`, `forbidden_paths`, and accepted ADRs |
| 验证充分性 (Verification) | 15 | Real `verify_commands` / checks executed and reported truthfully |
| 工程与视觉质量 (Engineering / UI Quality) | 15 | Maintainability, clarity, or frontend visual/UX quality |

- **Severity grades**: `P0` (blocker: security/data loss/broken build/forbidden edit), `P1` (must-fix: bug/missing requirement/failing test/major a11y or UX break), `P2` (worthwhile suggestion), `nit` (style preference).
- **Consensus pass gate (`>= 95%`)**: **`Open P0 == 0` AND `Open P1 == 0`**, **AND** **Executor self-score `>= 95` AND Reviewer independent score `>= 95`** (remaining `P2`/`nit` items either accepted or explicitly resolved with rationale).
- **Domain authority (prevent style ping-pong)**:
  - Frontend visual/aesthetic style belongs to **Antigravity** (Codex may raise `P0`/`P1` on broken interactivity, layout bugs, performance, a11y, or code defects, **not** pure aesthetic preferences).
  - Backend/algorithm/perf details defer to real test/benchmark evidence from **Codex**.
  - Architecture ADRs belong to **Antigravity + User**.
- **Incremental re-review (Round 2+)**: Reviewers evaluate **only previously open items + the new incremental diff**, never inventing fresh `nit`s to block convergence.
- **Hard convergence fuse**: Maximum **3 automatic rounds** (`review_round <= 3`). If Round `N` (`N >= 2`) shows **no score improvement** (`score_N <= score_{N-1}`) or repeats the same dispute, **halt immediately** (`status: blocked`) and present both sides' scores + concrete disagreements to the user for arbitration.

## Lifecycle

### 0. Pre-Flight Alignment Gate (Once Per Requirement)

Before non-trivial work on a new requirement, present a concise check:
1. **目标与完成标准（Done）**
2. **非目标（Out of Scope）**
3. **关键假设与待决点**
4. **拟拆任务预览**（标注 `owner`、`allowed_paths`、推理档位 `effort`、权限模式、是否触发双向 95% 审阅）

Wait for affirmative confirmation (skip if user says "直接做 / 不用确认" or for tiny single-point fixes). Once confirmed, run the full dispatch + mutual review convergence loop continuously; pause again only on **scope expansion**, **ADR reversal**, or **convergence fuse tripped**.

### 1. Initialize or Upgrade a Project

Copy templates from [assets/project-template/GEMINI.md](assets/project-template/GEMINI.md) (and sibling files in `assets/project-template/`) into the target repo:
- Create `.ai/brief.md`, `.ai/decisions.md`, `.ai/review.md`, `.ai/tasks/TASK-TEMPLATE.md`, and `.ai/runs/` (never overwrite existing project files unless asked). Ensure `.ai/runs/` is in `.gitignore`.
- For `GEMINI.md` and `AGENTS.md`: missing → create; exists without `<!-- AGY-CODEX-WORKFLOW:START -->` → **append** marker block preserving existing rules; exists with markers → on upgrade, replace **only** the `START`..`END` block.

### 2. Create Scoped Task Card

Create `.ai/tasks/TASK-NNN-<slug>.md` from `TASK-TEMPLATE.md`. Fill `owner`, `effort`, `permission_mode`, `depends_on`, `allowed_paths`, `forbidden_paths`, `verify_commands`, requirements, and acceptance criteria.

**Reasoning effort** (`-c model_reasoning_effort=...`, always pass explicitly):
- `low` (`fast`): boilerplate, simple utilities, routine tests, light reviews.
- `medium` (`standard`, default): typical features, ordinary fixes, standard mutual reviews.
- `high` (`deep`): cross-file refactors, concurrency/state machines, complex integration, tricky bugs.
- `ultra` (`ultra`): core algorithms, hard root-cause investigations, high-risk low-level changes.
- **Dynamic escalation**: bump `effort` up one level on `resume` if the lower effort missed the root cause.

### 3. Native CLI Execution & Mutual Review Loops

**4 Ironclad Pure-CLI Guardrails:**
1. **Chinese in task files, short ASCII English piped into `-`**: Put all requirements, sync summaries, and rework feedback in `.ai/tasks/TASK-NNN-<slug>.md`; pipe a short ASCII English instruction into `-` (`"Read ..." | codex exec ... -` in PowerShell, `printf '%s\n' "Read ..." | codex exec ... -` in bash/zsh). Prevents both PowerShell 5.1 UTF-8/quoting bugs **and hanging forever on `Reading additional input from stdin...` in non-TTY agent shells**.
2. **Always pass `-c model_reasoning_effort=<level>`** (bare value, no inner quotes).
3. **Redirect `--json` to a file, read `-o` for output**: Read clean UTF-8 results from `-o <file>`, and extract `thread_id` from line 1 of the `.jsonl` log (`(Get-Content <jsonl> -TotalCount 1 | ConvertFrom-Json).thread_id`).
4. **OS sandbox on sensitive repos**: Default execution mode is `open` (`--dangerously-bypass-approvals-and-sandbox`, trusted Git repos only). For sensitive/prod repos, replace with `--approve-for-me` (`exec`) or `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` (`resume`). Read-only Codex reviews always use `-s read-only -c approval_policy=never` (or `-c sandbox_mode=read-only -c approval_policy=never` on `resume`).

Run long Codex commands asynchronously with a notification timeout (e.g. `600s`) instead of polling.

#### Flow A: Codex Executes → Auto-Sync → Antigravity Reviews (up to 3 rounds)

1. Verify `owner: codex`, `depends_on` are `done`, `.ai/runs/` exists, and set `status: in_progress`.
2. **Dispatch (`codex exec`)**:
   ```powershell
   "Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-<slug>.md. Respect allowed_paths/forbidden_paths, run verify_commands, and output a structured sync summary with: status, self-score (0-100 across the 5 rubric dimensions), changed files, verification results, risks, and any out-of-scope requests." | codex exec -C . --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl
   ```
   *(Non-Git: add `--skip-git-repo-check`. Disjoint parallel tasks: add `--worktree`, compare `git worktree list` before/after, merge, and clean up via `git worktree remove <wt>`.)*
3. **Auto-sync & independent review**: Persist `thread_id` in `codex_thread_id`, sync Codex's summary into `## 同步摘要`, inspect real `git status --short` + `git diff` (check scope compliance), independently re-run critical checks, score (0–100) + list `P0/P1/P2/nit`, and log Round `k` in `## 审阅与收敛记录`.
4. **Converge or rework**:
   - If `Open P0/P1 == 0` AND both scores `>= 95` → write `.ai/review.md`, set `status: done` and `consensus_score`.
   - Else if `review_round < 3` and score is improving → append concrete `P0/P1` (and accepted `P2`) items under `## 返工反馈`, increment `review_round` & `resume_count`, and run **same-thread rework (`codex exec resume`)** from the project/worktree root:
     ```powershell
     "Read the latest rework feedback section in .ai/tasks/TASK-001-<slug>.md, fix all open P0/P1 issues within allowed_paths, re-run verify_commands, and output an updated sync summary with your revised 0-100 self-score." | codex exec resume <codex_thread_id> --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-r2.md - > .ai/runs/TASK-001-r2.jsonl
     ```
     Then repeat Step 3 (evaluating **only** previously open items + new diff).
   - Else → trip fuse (`status: blocked`) and escalate unresolved disagreements to the user.

#### Flow B: Antigravity Executes → Auto-Sync → Codex Reviews (up to 3 rounds)

1. After finishing non-trivial Antigravity work (frontend UI, architecture, or direct code), create/update the task card (`owner: antigravity`, `status: in_review`) and write `## 同步摘要` (changed files, key design choices, checks run, Antigravity self-score 0–100).
2. **Round 1 independent Codex read-only review**:
   ```powershell
   "Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-<slug>.md, and inspect real git status and git diff. Perform an independent read-only review using the 100-point rubric (Requirements 30, Correctness 25, Scope/ADR 15, Verification 15, Quality 15). Respect Antigravity's visual/UI aesthetic authority (only raise P0/P1 on real bugs, broken UX/a11y, perf, or scope/logic defects). Output: total score (0-100) with dimension breakdown, numbered P0/P1/P2/nit findings with file:line, and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl
   ```
   Save `thread_id` into `review_thread_id`, read `-o .ai/runs/TASK-001-review-r1.md`, and log Round `1` in `## 审阅与收敛记录`.
3. **Converge or fix & re-review**:
   - If `Open P0/P1 == 0` AND both scores `>= 95` → write `.ai/review.md`, set `status: done` and `consensus_score`.
   - Else if `review_round < 3` and score is improving → Antigravity fixes valid `P0/P1` items (and records rationale for any rejected `P2`/`nit`), updates `## 同步摘要` with revised self-score, increments `review_round`, and triggers **incremental re-review on the same review thread**:
     ```powershell
     "Read the updated sync summary in .ai/tasks/TASK-001-<slug>.md and inspect the new git diff. Perform an incremental read-only re-review ONLY on previously open items and newly changed lines (do not invent unrelated nits). Output updated 0-100 score, remaining open P0/P1/P2 items, and verdict." | codex exec resume <review_thread_id> -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r2.md - > .ai/runs/TASK-001-review-r2.jsonl
     ```
     Then repeat Step 3.
   - Else → trip fuse (`status: blocked`) and escalate unresolved disagreements to the user.

#### Optional Quick Diff Review & Manual Takeover
- Quick standalone diff review without a task card: `codex exec review --uncommitted -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=low -o .ai/runs/quick-review.md`
- Manual takeover anytime: `codex resume <codex_thread_id>` or `codex://threads/<codex_thread_id>`. If the user finishes manually in Codex Desktop/IDE, trigger Flow A Step 3 as soon as the user says "同步审阅 TASK-NNN".
