---
name: agy-codex-workflow
description: >-
  Zero-script dual-agent development workflow between Antigravity (lead
  architect, UI designer, dispatcher, reviewer) and OpenAI Codex (executor,
  independent reviewer, and optional project bootstrapper) over .ai/ task cards
  with >= 95% bidirectional review convergence. Activate ONLY when explicitly
  invoked ($agy-codex-workflow / agy-codex-workflow), initializing or upgrading
  .ai/ workflow files, running .ai/tasks/ cards, or executing mutual review
  loops. Do not activate for ordinary single-agent chats or unrelated coding.
---

# Antigravity + Codex Pure-CLI Workflow (v3.1)

Zero scripts, zero Python, zero dependencies. **Antigravity (Lead)** uses native tools + native `codex` CLI directly; `.ai/tasks/TASK-NNN-<ascii-slug>.md` is the **single source of truth** for task state, sync summaries, and review rounds.

## Role Split

- **Handle directly in Antigravity (`owner: antigravity`)**:
  - Tiny single-point quick edits (typos, 1-line copy/config/comment tweaks) and routine task planning — **skips mutual review by default**.
  - **Frontend page design & UI/UX implementation** (layout, visual hierarchy, color/typography, component styling, motion, responsive polish; pair with UI skills like `impeccable` when helpful) → **auto Flow B review**.
  - **Non-trivial architecture design / new ADRs** and direct multi-line code changes → **auto Flow B review**.
  - Independent acceptance of Codex tasks and maintenance of `.ai/brief.md`, `.ai/decisions.md`, `.ai/review.md`, and `.ai/tasks/`.
- **Dispatch to Codex (`owner: codex`)** → **auto Flow A review**:
  - Backend services, algorithms, data processing, CLI/scripts, multi-file feature implementation or refactors, complex frontend logic/API plumbing, and test suites.
  - Codex edits **only** `allowed_paths`, never touches `forbidden_paths`, never marks its own card `done`, and does not alter Antigravity's visual/UI design unless explicitly requested.

## Codex-Side Direct Usage (Bootstrap & Execute Inside Codex)

Follow this section **only when you ARE Codex** (invoked directly by the user via `$agy-codex-workflow` in Codex Desktop / IDE / CLI):

- **Hard Anti-Recursion Guard**: **NEVER** run `codex exec`, `codex exec resume`, `codex exec review`, or `codex queue` from inside Codex. Codex cannot dispatch Antigravity via CLI.
- **1. Bootstrap / Open a Project (开启或初始化项目)**:
  - Copy sibling templates from [assets/project-template/GEMINI.md](assets/project-template/GEMINI.md) (and sibling files under `assets/project-template/`) into the target repo following Lifecycle Step 1 (non-destructive marker-block append/upgrade for `GEMINI.md` and `AGENTS.md`, create `.ai/{brief,decisions,review}.md`, `.ai/tasks/TASK-TEMPLATE.md`, `.ai/runs/`, and ensure `.ai/runs/` is in `.gitignore`).
  - Inspect the repo (package manifests, build/test configs, existing README) and pre-fill `.ai/brief.md` with the detected project name, tech stack, and real build/test/lint commands (never overwrite an already-customized `.ai/brief.md` without asking).
  - If the user's goal while opening the project is still vague, ask 1–2 brief clarifying rounds (2–4 focused questions per round) to narrow verifiable goals/non-goals for `.ai/brief.md`, or explicitly list open questions for Antigravity's Phase 0 alignment.
  - Once an initial goal is clear, draft candidate `.ai/tasks/TASK-NNN-<ascii-slug>.md` stubs (`status: todo`, ASCII kebab-case filenames, labeling frontend UI / architecture tasks as `owner: antigravity` and backend/engineering tasks as `owner: codex`), **without** unilaterally accepting ADRs or editing frontend visual design.
  - Finish by outputting a **copy-ready Antigravity kickoff message** summarizing the repo path, initialized files, detected stack, and reminding the user to paste this Codex Desktop thread link (`codex://threads/<uuid>`) into Antigravity if they want Desktop-Visible Mode via `codex queue`.
- **2. Execute / Sync a Task Card**:
  - Strictly obey `AGENTS.md` (`allowed_paths`, `forbidden_paths`, run `verify_commands`, update `## 同步摘要` + 100-point self-score, never set `status: done`).
  - Once complete, tell the user to run `"同步审阅 TASK-NNN"` in Antigravity so Antigravity performs independent review and drives the `>= 95%` convergence loop.

## Bidirectional Auto-Sync & 95% Consensus Protocol

Applies automatically to all **non-trivial work on either side** (scoped Codex tasks, Antigravity's frontend UI, non-trivial architecture/ADRs, and multi-line code edits). Skip only for tiny single-point quick edits or routine task splitting unless the user requests review.

### 100-Point Rubric & Severity Grades
| Dimension | Max | Criteria |
|---|---|---|
| 需求契合度 (Requirements Fit) | 30 | Meets goals, acceptance criteria, and scope completely |
| 正确性与边界 (Correctness & Edge Cases) | 25 | Logic soundness, error/null handling, security, no regressions |
| 范围与架构合规 (Scope & ADR Compliance) | 15 | Respects `allowed_paths`, `forbidden_paths`, and accepted ADRs |
| 验证充分性 (Verification) | 15 | Real `verify_commands` / checks executed and reported truthfully |
| 工程与视觉质量 (Engineering / UI Quality) | 15 | Maintainability, clarity, or frontend visual/UX quality |

- **Severity grades**: `P0` (blocker: security/data loss/broken build/forbidden edit), `P1` (must-fix: bug/missing requirement/failing test/major a11y or UX break), `P2` (actionable improvement; **mandatory whenever score < 95 with 0 P0/P1** so rework has concrete score-lifting targets), `nit` (style preference).
- **Domain authority (prevent style ping-pong)**:
  - Frontend visual/aesthetic style belongs to **Antigravity** (Codex may raise `P0`/`P1` on broken interactivity, layout bugs, performance, a11y, or code defects, **not** pure aesthetic preferences).
  - Backend/algorithm/perf details defer to real test/benchmark evidence from **Codex**.
  - Architecture ADRs belong to **Antigravity + User**.

### Deterministic Convergence & Fuse Decision Tree
Define **`consensus_metric(k) = min(exec_score_k, rev_score_k)`** for Round `k` (`k ∈ {1, 2, 3}`). Initialize `review_round = 1` on Round 1; evaluate strictly in this order after every completed review round:

1. **Run & Output Validity Gate (before scoring)**: If CLI exit code ≠ 0, `-o` report is missing/empty/unparseable, executor reports `blocked`/`needs_input`/`out_of_scope_requests`, or real diff shows unauthorized `forbidden_paths` / out-of-scope edits → **halt immediately** (`status: blocked`), append an `ESCALATED` entry to `.ai/review.md`, and report to the user.
2. **Pass Gate (`>= 95%`)**: If `Open P0 == 0` AND `Open P1 == 0` AND `consensus_metric(k) >= 95` → **auto-accept (`CONSENSUS_PASS`)**: append record to `.ai/review.md`, set `status: done` and `consensus_score: "<exec>/<rev>"`.
3. **Max-Rounds Fuse**: If `review_round >= 3` → **halt immediately** (`status: blocked`), append `ESCALATED` entry (scores + unresolved items) to `.ai/review.md`, and escalate to the user. *(Strictly caps automatic reviews at 3 rounds.)*
4. **Stagnation / Repeat-Dispute Fuse (`review_round >= 2` only)**: If `consensus_metric(k) <= consensus_metric(k - 1)` OR the exact same unresolved dispute repeats across rounds → **halt immediately** (`status: blocked`), append `ESCALATED` entry to `.ai/review.md`, and escalate to the user. *(Round 1 has no prior score and skips this check.)*
5. **Rework & Next Round**: Increment `review_round` to `k + 1`, address **all open `P0`/`P1` AND all score-blocking/accepted `P2` items** (or document concrete technical/visual rationale for any disputed `P2`), then run Round `k + 1` **incremental re-review** (inspecting only previously open items + newly changed files/lines).

## Lifecycle

### 0. Pre-Flight Alignment Gate (Clarify Ambiguous Goals + Confirm Once)

- **Multi-Round Scope Narrowing (when goals are unclear)**: If the user's goal, boundaries, or acceptance criteria are vague/underspecified, **do NOT guess and rush into planning or execution**. Run focused **multi-round questioning** (2–4 concrete questions per round, preferring clear options with a recommended default) to narrow down:
  - Concrete user outcome & verifiable Done criteria (what must work and how to test it)
  - Hard boundaries & non-goals (what stays out of scope)
  - Critical constraints, trade-offs, or UX/architecture preferences
- **Final Alignment Check**: Once the verifiable scope is clear (or immediately if the initial requirement is already unambiguous), present a concise 4-point check:
  1. **目标与完成标准（Done）**
  2. **非目标（Out of Scope）**
  3. **关键假设与待决点**
  4. **拟拆任务预览**（标注 `owner`、`allowed_paths`、推理档位 `effort`、权限模式、是否启用双向 95% 审阅）

Wait for affirmative confirmation (skip if user says "直接做 / 不用确认" or for tiny single-point fixes). Once confirmed, run the full dispatch + mutual review loop continuously; pause again only on **scope expansion**, **ADR reversal**, or **fuse escalation**.

### 1. Initialize or Upgrade a Project

Copy templates from [assets/project-template/GEMINI.md](assets/project-template/GEMINI.md) (and sibling files in `assets/project-template/`) into the target repo:
- **New repo**: Create `GEMINI.md`, `AGENTS.md`, `.ai/brief.md`, `.ai/decisions.md`, `.ai/review.md`, `.ai/tasks/TASK-TEMPLATE.md`, `.ai/runs/`, and add `.ai/runs/` to `.gitignore`.
- **Legacy repo / upgrade to `3.1.0`**:
  - `GEMINI.md` / `AGENTS.md`: missing → create; exists without `<!-- AGY-CODEX-WORKFLOW:START -->` → **append** marker block preserving existing rules; exists with markers → replace **only** the `START`..`END` block.
  - Never overwrite `.ai/brief.md`, `.ai/decisions.md`, or `.ai/review.md`. Refresh `.ai/tasks/TASK-TEMPLATE.md` (preserving custom project sections if any); for existing open cards, non-destructively add missing `3.1.0` frontmatter keys (`base_head`, `review_thread_id`, `review_round`, `consensus_score`) and sections (`## 同步摘要`, `## 审阅与收敛记录`).

### 2. Create Scoped Task Card & Record Git Baseline

Create `.ai/tasks/TASK-NNN-<ascii-slug>.md` from `TASK-TEMPLATE.md`. **Always use ASCII kebab-case for `<ascii-slug>`** (keep Markdown `title:` and body in Chinese) so piped CLI paths remain 100% pure ASCII under Windows PowerShell 5.1's default `us-ascii` `$OutputEncoding`.
Before editing or dispatching, record `base_head` (`git rev-parse HEAD`, or `"N/A"` in a non-Git folder). If `git status --short` is non-empty beforehand, save `git diff HEAD > .ai/runs/<TASK-ID>-pre.patch` and list pre-existing untracked files under `## 交接备注` so pre-existing hunks are separated without excluding the entire file if edited again.

**Reasoning effort** (`-c model_reasoning_effort=...`, always pass explicitly):
- `low` (`fast`): boilerplate, simple utilities, routine tests, light reviews.
- `medium` (`standard`, default): typical features, ordinary fixes, standard mutual reviews.
- `high` (`deep`): cross-file refactors, concurrency/state machines, complex integration, tricky bugs.
- `ultra` (`ultra`): core algorithms, hard root-cause investigations, high-risk low-level changes.
- **Dynamic escalation**: bump `effort` up one level on `resume` if the lower effort missed the root cause.

### 3. Native CLI Execution & Mutual Review Loops

**4 Ironclad Pure-CLI Guardrails:**
1. **Chinese in task files, 100% ASCII English piped into `-`**: Put all requirements, sync summaries, and feedback in `.ai/tasks/TASK-NNN-<ascii-slug>.md`; pipe a short pure-ASCII English prompt into `-` (`"Read ..." | codex exec ... -` in PowerShell, `printf '%s\n' "Read ..." | codex exec ... -` in bash/zsh), replacing all `<...>` placeholders before running. Avoids PowerShell 5.1 `us-ascii` pipe mangling **and prevents hanging on `Reading additional input from stdin...` in non-TTY shells**.
2. **Always pass `-c model_reasoning_effort=<level>`** (bare value, no inner quotes).
3. **Redirect `--json` per round (`-r<k>.jsonl`), read `-o` per round (`-r<k>.md`)**: Always suffix artifacts with round number `r1`/`r2`/`r3` so later rounds never overwrite earlier evidence. Read clean UTF-8 results from `-o`, and extract `thread_id` from line 1 of `.jsonl` (`(Get-Content <jsonl> -TotalCount 1 | ConvertFrom-Json).thread_id`).
4. **OS sandbox on sensitive repos**: Default execution mode is `open` (`--dangerously-bypass-approvals-and-sandbox`, trusted Git repos only). For sensitive/prod repos, replace with `--approve-for-me` (`exec`) or `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` (`resume`). Read-only Codex reviews always use `-s read-only -c approval_policy=never` (or `-c sandbox_mode=read-only -c approval_policy=never` on `resume`).

**Git Inspection Baseline Rule (used in both flows):**
- **Round 1 full diff (Git repo)**: Inspect `git status --short`, **`git diff <base_head>`** (single argument compares `<base_head>` to current working tree, covering committed + staged + unstaged tracked edits in one view), **AND read every untracked (`??`) file directly**. Compare against `.ai/runs/<TASK-ID>-pre.patch` (if present) so pre-existing dirty hunks are separated without blindly excluding a file modified again during the task. Before starting Round 2 fixes, save `.ai/runs/<TASK-ID>-r1.diff` (`git diff <base_head> > .ai/runs/<TASK-ID>-r1.diff`).
- **Round `k` (`k >= 2`) incremental inspection (Git repo)**: Inspect `git status --short`, compare current `git diff <base_head>` against the prior round's saved snapshot `.ai/runs/<TASK-ID>-r<k-1>.diff` to isolate newly changed hunks, **AND directly read every file updated during Round `k`**. Save `.ai/runs/<TASK-ID>-r<k>.diff` if continuing to Round `k + 1`.
- **Non-Git fallback (`base_head: "N/A"`)**: Git is strongly recommended. When running outside a Git repo with `--skip-git-repo-check`, set `base_head: "N/A"`, waive Git-only checks (`git status`/`git diff`/`--worktree`), verify by directly reading all files listed in `## 同步摘要` and `allowed_paths` plus running `verify_commands`, and explicitly note the non-Git verification evidence in `.ai/review.md`.

Run long Codex commands asynchronously with a notification timeout (e.g. `600s`) instead of polling.

#### Flow A: Codex Executes → Auto-Sync → Antigravity Reviews (max 3 rounds)

1. **Pre-flight guard**: Verify `owner: codex`, all `depends_on` cards are `done`, card is **not** already `in_progress` or `done` (prevent duplicate dispatch / overwriting `codex_thread_id`), `.ai/runs/` exists, and `base_head` is recorded (`git rev-parse HEAD`, or `"N/A"` if non-Git with `--skip-git-repo-check`). Set `status: in_progress` and `review_round: 1`.
2. **Dispatch (`codex exec`, Round 1)**:
   ```powershell
   "Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Respect allowed_paths/forbidden_paths, run verify_commands, and output a structured sync summary with: status (done/blocked/needs_input), 0-100 self-score across the 5 rubric dimensions, changed files, verification results, risks, and any out-of-scope requests." | codex exec -C . --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl
   ```
   *(Disjoint parallel tasks: add `--worktree`, compare `git worktree list` before/after, merge, and remove via `git worktree remove <wt>`.)*
3. **Validate, auto-sync & review Round `k`**:
   - Save `thread_id` to `codex_thread_id` (on Round 1) and read `.ai/runs/TASK-001-r<k>.md`.
   - Apply **Decision Tree Step 1 (Validity Gate)**: if exit code ≠ 0, report missing, Codex returned `blocked`/`needs_input`/`out_of_scope_requests`, or real Git inspection shows unauthorized/forbidden edits → halt (`status: blocked` + `ESCALATED` in `.ai/review.md`).
   - Otherwise set `status: in_review`, sync Codex's summary into `## 同步摘要`, perform full (Round 1) or incremental (Round `k >= 2`) Git inspection + critical verification checks, compute Antigravity's 100-point score + itemized `P0/P1/P2/nit` (if score `< 95` with `0 P0/P1`, list actionable `P2` items needed to reach `>= 95`), and append Round `k` to `## 审阅与收敛记录`.
4. **Evaluate Decision Tree Steps 2–5**:
   - **Pass / Fuse** → update `.ai/review.md` (`CONSENSUS_PASS` or `ESCALATED`) and card `status` (`done` or `blocked`).
   - **Rework (Round `k + 1`)** → save `.ai/runs/<TASK-ID>-r<k>.diff` (in Git repos), append open `P0/P1` + accepted/score-blocking `P2` items under `## 返工反馈`, set `review_round: k + 1`, increment `resume_count`, set `status: in_progress`, and run **same-thread rework (`codex exec resume`)** from the project/worktree root:
     ```powershell
     "Read the latest rework feedback section in .ai/tasks/TASK-001-example.md, fix all open P0/P1 and listed P2 items within allowed_paths, re-run verify_commands, and output an updated sync summary with your revised 0-100 self-score." | codex exec resume <codex_thread_id> --dangerously-bypass-approvals-and-sandbox -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-r2.md - > .ai/runs/TASK-001-r2.jsonl
     ```
     *(Use `-r3.md` / `-r3.jsonl` on Round 3.)* Then repeat Steps 3–4.

#### Flow B: Antigravity Executes → Auto-Sync → Codex Reviews (max 3 rounds)

1. **Pre-flight & sync**: Record `base_head` (`git rev-parse HEAD`, or `"N/A"` if non-Git) and `.ai/runs/<TASK-ID>-pre.patch` (if dirty) **before** starting implementation. After completing non-trivial Antigravity work (frontend UI, architecture/ADR, or direct code), update the card (`owner: antigravity`, `status: in_review`, `review_round: 1` — **keep the pre-work `base_head`; never recompute or overwrite `base_head` after editing/committing**), write `## 同步摘要` (changed files, key choices, checks run, Antigravity 0–100 self-score), and ensure `.ai/runs/` exists.
2. **Round 1 independent read-only Codex review**:
   ```powershell
   "Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short, git diff <base_head> (compare against .ai/runs/TASK-001-pre.patch if present; if base_head is N/A, inspect files listed in the sync summary directly), and read any untracked files listed in git status directly. Perform an independent read-only review using the 100-point rubric (Requirements 30, Correctness 25, Scope/ADR 15, Verification 15, Quality 15). Respect Antigravity's visual/UI aesthetic authority (only raise P0/P1 on real bugs, broken UX/a11y, perf, or scope/logic defects). If total score < 95 with 0 P0/P1, list concrete P2 items that lift the score to >= 95. Output: total score (0-100) with 5-dimension breakdown, numbered P0/P1/P2/nit findings with file:line, and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl
   ```
   Save `thread_id` into `review_thread_id` *(add `--skip-git-repo-check` when `base_head` is `"N/A"`)*.
3. **Collect & record Round `k` report**:
   - Check exit code and read `.ai/runs/TASK-001-review-r<k>.md`; apply **Validity Gate** (if non-zero exit or empty/unparseable output → `status: blocked` + `ESCALATED` in `.ai/review.md`).
   - Parse Codex's score and open `P0/P1/P2` items, and append Round `k` row to `## 审阅与收敛记录`.
4. **Evaluate Decision Tree Steps 2–5**:
   - **Pass / Fuse** → update `.ai/review.md` (`CONSENSUS_PASS` or `ESCALATED`) and card `status` (`done` or `blocked`).
   - **Fix & incremental re-review (Round `k + 1`)** → save `.ai/runs/<TASK-ID>-r<k>.diff` (in Git repos), Antigravity fixes all valid `P0/P1` and accepted/score-blocking `P2` items (recording concrete technical/visual rationale for any disputed `P2`/`nit`), updates `## 同步摘要` with changed files and revised self-score, sets `review_round: k + 1`, and runs **same-thread incremental re-review** (using `-review-r2.*` for Round 2, `-review-r3.*` for Round 3):
     ```powershell
     "Read the updated sync summary in .ai/tasks/TASK-001-example.md, inspect git status --short, compare current git diff <base_head> against .ai/runs/TASK-001-r1.diff (or inspect updated files directly if base_head is N/A), and read the files updated in this round. Perform an incremental read-only re-review ONLY on previously open items and newly changed lines (do not invent unrelated nits). Output updated 0-100 score, remaining open P0/P1/P2 items (with concrete score-lifting items if < 95), and verdict (CONSENSUS_PASS or CHANGES_REQUESTED)." | codex exec resume <review_thread_id> -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r2.md - > .ai/runs/TASK-001-review-r2.jsonl
     ```
     Then repeat Steps 3–4.

#### Desktop-Visible Mode, Quick Diff Review & Manual Takeover
- **Desktop-Visible Mode (live collaboration inside Codex Desktop)**: Threads created by `codex exec` are tagged `source = 'exec'` and hidden from the Codex Desktop sidebar by default. If the user wants every turn visible live inside Codex Desktop:
  1. User opens the project in Codex Desktop (`codex app .`), starts a thread, and shares `codex://threads/<uuid>` (save `<uuid>` in `codex_thread_id` / `review_thread_id`).
  2. **Do NOT use `codex exec resume <uuid>` while Codex Desktop holds the thread open** (it fails with `thread-store conflict: already has an active writer`). Instead, deliver pure-ASCII English instructions via the official **`codex queue`** command (record the current `task_complete` count in `~/.codex/sessions/**/*<uuid>*.jsonl` beforehand):
     ```powershell
     codex queue --thread <uuid> --resume --message "Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Follow allowed_paths, run verify_commands, and reply with the structured sync summary."
     ```
  3. Because `codex queue` returns immediately (`rc=0`) while Codex Desktop executes asynchronously in the UI, read Codex's reply once a new `event_msg` with `payload.type == "task_complete"` appears in `~/.codex/sessions/**/*<uuid>*.jsonl` (or from `.ai/runs/TASK-001-r<k>.md` if the prompt asked Codex to write it).
  4. *Note*: `codex queue` inherits the Desktop thread's own model, reasoning effort, and sandbox settings (it cannot pass per-turn `-s read-only` or `-c model_reasoning_effort=...`). For Flow B reviews over `codex queue`, include `"Do not edit any files."` in the message and verify `git status --short` stays clean afterward; if strict OS read-only sandboxing or per-turn effort overrides are required, use the default `codex exec` flow.
- **Quick standalone diff review** without a task card: `codex exec review --uncommitted -c sandbox_mode=read-only -c approval_policy=never -c model_reasoning_effort=low -o .ai/runs/quick-review.md`
- **Manual takeover / inspect non-interactive threads**: For `codex exec` threads, open in CLI via `codex resume --include-non-interactive --all <thread_id>` (or read `.ai/runs/*.md`); for Desktop-origin threads, open `codex://threads/<thread_id>` directly. If the user finishes manually in Codex Desktop/IDE, trigger Flow A Step 3 as soon as the user says "同步审阅 TASK-NNN".
