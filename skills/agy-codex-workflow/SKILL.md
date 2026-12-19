---
name: agy-codex-workflow
description: >-
  Zero-script peer dual-agent development workflow between Antigravity and
  OpenAI Codex with no fixed role split, symmetric bidirectional CLI execution
  (codex exec/queue and agy --print), three workflow intensity tiers
  (Quick/Standard/Strict), workspace-write default sandboxing, and blind
  evidence-first mutual review. Activate ONLY when explicitly invoked
  ($agy-codex-workflow / agy-codex-workflow), initializing or upgrading .ai/
  workflow files, executing .ai/tasks/ cards, or running mutual review loops.
  Do not activate for ordinary single-agent chats or unrelated coding.
---

# Antigravity ↔ Codex Peer Dual-Agent Workflow (v4.1)

Zero scripts, zero dependencies, single source of truth. **Antigravity** and **Codex** collaborate as **equal peers** with **no fixed Lead/Executor hierarchy and no fixed domain split**, and **both sides can invoke the other via native CLI** (`codex exec` / `agy --print`). `.ai/tasks/TASK-NNN-<ascii-slug>.md` is the sole state source for each task.

## 1. Peer Collaboration & 3 Workflow Tiers

- **Dynamic allocation (no default specialization)**: Whichever agent receives the request handles it directly. Split or delegate work **only** when (1) the user explicitly specifies a split, or (2) the active agent recommends a split during Phase 0 and the user agrees.
- **Anti-recursion guard (symmetric & mandatory)**:
  - **No self-calls**: Antigravity never runs `agy`; Codex never runs `codex`.
  - **No nested ping-pong (`A → B → A`)**: Any non-interactive child turn (`codex exec`, `codex queue`, or `agy --print`) MUST be a leaf turn — always include `"Do NOT invoke codex or agy CLI during this turn."` in the prompt.

### Intensity Tiers (`workflow_tier`)
| Tier | Typical Work | Workflow & Review |
|---|---|---|
| **Quick** | Typos, comments, 1-line copy/config tweaks | Execute directly; no card, skip mutual review |
| **Standard** *(default)* | Normal bugs, localized features, routine tasks | Concise card (compress Phase 0 if scope is clear), real verification, **1 round** blind independent review (rework only if open P0/P1 found, max 3 rounds) |
| **Strict** | Architecture/ADRs, complex multi-file refactors, high-risk/security changes | Full Phase 0 (+ multi-round questioning if vague), full card, blind review up to **3 rounds** convergence |

## 2. Scope vs Workflow Metadata Permissions

Separate **business file scope** from **workflow metadata** so normal status updates never conflict with `allowed_paths`:
- **Business scope**: Execution modifies only project files matching `allowed_paths` and never touches `forbidden_paths` (`.env*`, `**/.env*`, `GEMINI.md`, `AGENTS.md`, plus `.ai/brief.md` & `.ai/decisions.md` unless explicitly added to `allowed_paths` for a planning/ADR task).
- **Workflow metadata (exempt from business `allowed_paths` violation)**:
  - Current task card (`.ai/tasks/TASK-NNN-<ascii-slug>.md`): active executor/reviewer may update metadata, `## 同步摘要`, `## 审阅与收敛记录`, and `## 返工反馈`; **only final sign-off may set `status: done`**.
  - `.ai/runs/**`: gitignored runtime artifacts (ignored in scope checks).
  - `.ai/review.md`: append-only on `CONSENSUS_PASS` or `ESCALATED` (**append serially** after merging parallel tasks).

## 3. Evidence-First Blind Review & Convergence Protocol

- **Blind Review Rule (Anti-Anchoring)**: Before Round 1 independent review, the executor records **only objective facts** in `## 同步摘要` (changed files, real verification outputs, known risks, out-of-scope requests). **Never** write an executor self-score or "95% target" anchor into the card before the reviewer finishes Round 1.
- **Primary Acceptance Gate (Evidence-First)**: A task passes when **all Acceptance Criteria are met + real `verify_commands` pass + `Open P0 == 0` AND `Open P1 == 0`** (and any blocking `P2` items are resolved or settled with concrete rationale).
- **Auxiliary 100-Point Score**: Reviewers still output a 5-dimension breakdown (Requirements 30 / Correctness & Edge Cases 25 / Scope & ADR 15 / Verification 15 / Engineering & UX Quality 15; `>= 95` is a quality benchmark, **not** a mandate to invent fake `P2` items when `0 P0/P1` and all criteria are already satisfied).
- **Severity & Subjective Style Authority**: `P0` (blocker: security/data loss/broken build/forbidden edit), `P1` (must-fix: bug/missing requirement/failing test/major a11y or UX break), `P2` (actionable improvement), `nit` (preference). The active `owner` holds default authority over purely subjective style/naming/visual preferences.

### Deterministic 5-Step Decision Order (after Round `k`, `review_round = 1` on Round 1)
1. **Validity Gate**: CLI exit ≠ 0 (and recovery check finds no completed result), missing/empty report, executor returned `blocked`/`needs_input`/`out_of_scope_requests`, or unauthorized business edit → `status: blocked` + append `ESCALATED` to `.ai/review.md`.
2. **Pass Gate**: Acceptance criteria met + real checks pass + `Open P0 == 0` & `Open P1 == 0` (& blocking `P2` settled) → `CONSENSUS_PASS`, append `.ai/review.md`, set `status: done`.
3. **Max-Rounds Fuse**: `review_round >= 3` → `status: blocked` + append `ESCALATED` to `.ai/review.md`, escalate to user.
4. **Defect-Set Stagnation Fuse (`review_round >= 2` only)**: Compare unresolved defect sets (`Open P0/P1` + disputed `P2`). If Round `k` did **not** shrink the unresolved defect set or repeats the same dispute → `status: blocked` + append `ESCALATED` to `.ai/review.md`, escalate to user.
5. **Rework & Incremental Re-Review (Round `k + 1`)**: Fix open `P0/P1` + accepted `P2`, save Round `k` diff snapshot via `git diff --output=...`, increment `review_round`, and run incremental re-review on **only previously open items + newly changed lines**.

## 4. Lifecycle (Symmetric for Either Starting Agent)

### Phase 0: Goal Clarification & Alignment
- **Multi-Round Scope Narrowing (vague goals)**: Do NOT guess. Ask 2–4 focused questions per round (offering recommended defaults) until user outcome, boundaries, and verifiable Done criteria are clear.
- **Confirmation**: For `Strict` tasks (or any ambiguous `Standard` task), confirm Goal & Done criteria, Non-goals, Key assumptions, and Tier + optional recommended split. Once confirmed, run execution + review continuously; pause again only on scope expansion, ADR reversal, or fuse escalation (skip when user says "直接做 / 不用确认").

### Phase 1: Project Onboarding & Upgrade (From Either Agent)
Copy templates from [assets/project-template/GEMINI.md](assets/project-template/GEMINI.md) (and sibling files under `assets/project-template/`) into the target repo:
- **New repo**: Create `GEMINI.md`, `AGENTS.md`, `.ai/{brief,decisions,review}.md`, `.ai/tasks/TASK-TEMPLATE.md`, `.ai/runs/`, add `.ai/runs/` to `.gitignore`, and pre-fill `.ai/brief.md` with detected tech stack & real check commands.
- **Legacy repo / upgrade to `4.1.0`**: Create missing files; if `GEMINI.md`/`AGENTS.md` exists without `<!-- AGY-CODEX-WORKFLOW:START -->`, append the marker block preserving existing rules; if markers exist, replace **only** `START`..`END`. Refresh `TASK-TEMPLATE.md` (preserving custom sections) and add missing fields non-destructively to open cards. Never overwrite `.ai/{brief,decisions,review}.md`.

### Phase 2: Task Card & Git / Worktree Baselines
Create `.ai/tasks/TASK-NNN-<ascii-slug>.md` using **ASCII kebab-case `<ascii-slug>`** (keep `title:` and body in Chinese).

| Scenario | Pre-Start Baseline | Round 1 Inspection | Round `k >= 2` Snapshot & Inspection |
|---|---|---|---|
| **Normal Git repo** | `base_head` = `git rev-parse HEAD`; if dirty, save **`git diff --output=.ai/runs/<ID>-pre.patch HEAD`** (native UTF-8) + list pre-existing untracked files (`git status --short -uall`) with byte sizes in `## 交接备注` | `git status --short -uall`, `git diff <base_head>` (compare vs `-pre.patch`), + read all `??` untracked files directly | Save **`git diff --output=.ai/runs/<ID>-r<k-1>.diff <base_head>`** before Round `k` fixes; compare current diff vs `-r<k-1>.diff` + read updated files |
| **Empty Git repo** *(no commits yet)* | `base_head: "EMPTY_REPO"` | `git status --short -uall` + direct read of all task files | Direct read of files updated in Round `k` |
| **Non-Git folder** | `base_head: "N/A"` *(pass `--skip-git-repo-check` to Codex)* | Direct read of files in `## 同步摘要` & `allowed_paths` + `verify_commands` | Same; note non-Git evidence in `.ai/review.md` |
| **Parallel `--worktree`** | Commit `.ai/tasks/` & rules first (new worktree only sees committed files!) or pass main-repo path via `--add-dir`; ensure disjoint `allowed_paths` | `git -C <wt> status --short -uall` & `git -C <wt> diff <base_head>` | Merge back, `git worktree remove <wt>`, append `.ai/review.md` **serially** |

## 5. Symmetric Bidirectional CLI Recipes

### Safe Default Permissions (`workspace-write`) & Effort Fallback
- **Execution default (`workspace-write`)**: Codex uses `--approve-for-me` (`exec`) / `-c sandbox_mode=workspace-write -c approvals_reviewer=auto_review` (`resume`); Antigravity uses `--sandbox --mode accept-edits`.
- **Read-only blind review (mandatory sandbox)**: Codex uses `-s read-only -c approval_policy=never` (`exec`) / `-c sandbox_mode=read-only -c approval_policy=never` (`resume`); Antigravity uses `--sandbox --mode plan`.
- **`open` mode (explicit opt-in ONLY)**: `--dangerously-bypass-approvals-and-sandbox` (Codex) or `--dangerously-skip-permissions` (`agy`) is used **only** when the user explicitly authorizes it in an isolated/trusted environment.
- **Effort tiers**: Codex `low|medium|high|ultra` (if a model rejects `ultra`, fall back to `high` or omit `-c model_reasoning_effort`); `agy` `low|medium|high|xhigh|max` (default `medium`, escalate on rework). Verify `codex --version` / `agy --version` if a flag is unsupported.

### Cross-Platform & Recovery Guardrails
1. **100% pure-ASCII CLI prompts**: Put Chinese details in `.ai/tasks/TASK-NNN-<ascii-slug>.md`; pipe pure-ASCII English into `codex exec ... -` (prevents PS 5.1 `us-ascii` mangling and non-TTY stdin hang) and attach pure-ASCII English via `--print="..."` on `agy` (`--print` is a string option, not a switch!). Replace all `<...>` placeholders before running.
2. **UTF-8 safe outputs**: Never use PowerShell 5.1 `>` for `.diff`/`.patch` files (PS 5.1 `>` writes UTF-16 LE BOM); always use `git diff --output=...`. For Codex `--json`, read clean UTF-8 output from `-o <file>`, and extract `thread_id` by searching `.jsonl` for `"thread.started"` (do not hardcode line 1). For `agy --output-format json`, parse stdout directly as JSON (`conversation_id`, `status`, `response`).
3. **Timeout & hang recovery**: Always run long CLI turns asynchronously with a timeout (`--print-timeout 600s` on `agy`; background timeout on `codex`). If `codex exec` hangs after finishing (e.g., lingering MCP handles), check `-o <file>` and search `.jsonl` for `"turn.completed"` before retrying so completed work is never lost. For stale `in_progress` cards or expired threads, verify `git status --short -uall`, reset status, or start a fresh thread referencing the updated card.

### Direction 1: Antigravity → Codex (`codex exec` / `resume`)

**PowerShell (Windows):**
```powershell
# Execute task (default workspace-write; use -r2/-r3 on rework)
"Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Follow business allowed_paths/forbidden_paths, run verify_commands, update the card sync summary with objective facts ONLY (no self-score), and do NOT invoke codex or agy CLI during this turn." | codex exec -C . --approve-for-me -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl
# Extract thread_id (handles PS 5.1 UTF-16 redirection safely):
$tid = (Get-Content .ai/runs/TASK-001-r1.jsonl | Select-String '"thread.started"' | Select-Object -First 1 | ForEach-Object { ($_.Line | ConvertFrom-Json).thread_id })

# Rework on same thread (Round 2+)
"Read the latest rework feedback in .ai/tasks/TASK-001-example.md, fix open P0/P1 and accepted P2 items, re-run verify_commands, update the sync summary, and do NOT invoke codex or agy CLI." | codex exec resume $tid -c sandbox_mode=workspace-write -c approvals_reviewer=auto_review -c model_reasoning_effort=high --json -o .ai/runs/TASK-001-r2.md - > .ai/runs/TASK-001-r2.jsonl

# Blind read-only review (Round 1; Round 2+ uses: codex exec resume $rtid -c sandbox_mode=read-only -c approval_policy=never ...)
"Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head> (compare vs .ai/runs/TASK-001-pre.patch if present; direct file read if base_head is N/A or EMPTY_REPO), and read untracked files directly. Perform an independent blind read-only review: verify acceptance criteria and checks first, list numbered P0/P1/P2/nit findings with file:line, give auxiliary 5-dimension 0-100 score, respect owner subjective style authority, verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl
```

**Bash / zsh (macOS / Linux):**
```bash
# Execute task (default workspace-write)
printf '%s\n' "Read AGENTS.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md. Follow business allowed_paths/forbidden_paths, run verify_commands, update the card sync summary with objective facts ONLY (no self-score), and do NOT invoke codex or agy CLI during this turn." | codex exec -C . --approve-for-me -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-r1.md - > .ai/runs/TASK-001-r1.jsonl
TID=$(grep -m1 '"thread.started"' .ai/runs/TASK-001-r1.jsonl | python3 -c 'import sys,json; print(json.load(sys.stdin)["thread_id"])')

# Blind read-only review (Round 1; Round 2+ resumes $RTID with -c sandbox_mode=read-only -c approval_policy=never)
printf '%s\n' "Read AGENTS.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head>, and read untracked files directly. Perform a blind read-only review with numbered P0/P1/P2/nit findings (file:line), auxiliary 0-100 breakdown, and verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." | codex exec -C . -s read-only -c approval_policy=never -c model_reasoning_effort=medium --json -o .ai/runs/TASK-001-review-r1.md - > .ai/runs/TASK-001-review-r1.jsonl
```

### Direction 2: Codex → Antigravity (`agy --print` / `--conversation`)

> Distinguishes starting/resuming a CLI-managed Antigravity conversation (`agy --print` / `--conversation <id>`) from waking an open desktop UI window.

**PowerShell (Windows):**
```powershell
# Blind read-only review by Antigravity (Round 1; capture clean JSON & UTF-8 report)
$res = (agy --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read GEMINI.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head> (compare vs .ai/runs/TASK-001-pre.patch if present; direct file read if N/A or EMPTY_REPO), and read untracked files directly. Perform an independent blind read-only review: verify criteria and checks first, list numbered P0/P1/P2/nit findings with file:line, give auxiliary 5-dimension 0-100 score, respect owner subjective style authority, verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." 2>$null) -join "`n" | ConvertFrom-Json
$agyId = $res.conversation_id
[System.IO.File]::WriteAllText(".ai/runs/TASK-001-agy-review-r1.md", $res.response, (New-Object System.Text.UTF8Encoding($false)))

# Incremental re-review on same Antigravity conversation (Round 2+)
$res2 = (agy --conversation $agyId --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read the updated sync summary in .ai/tasks/TASK-001-example.md, compare git diff <base_head> against .ai/runs/TASK-001-r1.diff, and inspect updated files. Re-review ONLY previously open items and newly changed lines. Output updated findings, auxiliary 0-100 score, and verdict. Do NOT edit files or invoke codex/agy CLI." 2>$null) -join "`n" | ConvertFrom-Json

# Delegate execution to Antigravity (default workspace sandbox: --sandbox --mode accept-edits)
$execRes = (agy --sandbox --mode accept-edits --effort medium --print-timeout 600s --output-format json --print="Read GEMINI.md, .ai/brief.md, and execute .ai/tasks/TASK-001-example.md within allowed_paths. Run verify_commands, update the sync summary with objective facts ONLY (no self-score), and do NOT invoke codex or agy CLI." 2>$null) -join "`n" | ConvertFrom-Json
```

**Bash / zsh (macOS / Linux):**
```bash
# Blind read-only review by Antigravity (Round 1)
agy --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read GEMINI.md, .ai/brief.md, .ai/tasks/TASK-001-example.md, inspect git status --short -uall, git diff <base_head>, and read untracked files directly. Perform a blind read-only review with numbered P0/P1/P2/nit findings (file:line), auxiliary 0-100 breakdown, and verdict CONSENSUS_PASS or CHANGES_REQUESTED. Do NOT edit files or invoke codex/agy CLI." > .ai/runs/TASK-001-agy-review-r1.json

# Incremental re-review on same conversation (Round 2+)
agy --conversation "$AGY_ID" --sandbox --mode plan --effort medium --print-timeout 300s --output-format json --print="Read the updated sync summary in .ai/tasks/TASK-001-example.md, compare git diff <base_head> against .ai/runs/TASK-001-r1.diff, and re-review ONLY previously open items and newly changed lines. Do NOT edit files or invoke codex/agy CLI." > .ai/runs/TASK-001-agy-review-r2.json
```

### Optional Interactive Desktop-Visible Mode (`codex queue`) & Manual Takeover
- **Desktop-Visible Mode (`codex queue`, interactive opt-in)**: `codex exec` threads have `source = 'exec'` and stay hidden from Codex Desktop's sidebar. To see turns live in Codex Desktop, open the repo in Codex Desktop (`codex app .`), start a thread, and share `codex://threads/<uuid>`. Never run `codex exec resume <uuid>` while Desktop holds it open (`active writer` conflict); use `codex queue --thread <uuid> --resume --message "[TASK-001-R1] ... Do NOT invoke codex or agy CLI."`.
- **Queue reliability caveats**: `codex queue --resume` may exit `0` even if resume fails (delivery ≠ completion), and inherits Desktop sandbox settings (no OS read-only enforcement — use `codex exec -s read-only` for strict read-only review). Always include a unique round tag (`[TASK-001-R1]`), locate the latest rollout matching `*<uuid>*.jsonl` by mtime (handling paginated rollout filenames), advance a line cursor until the matching tag's response + `task_complete` appears, and fall back to manual user check on timeout.
- **Inspecting history**: CLI `codex resume --include-non-interactive --all <thread_id>` or `agy --conversation <agy_conversation_id>` (or read `.ai/runs/*.md`).
