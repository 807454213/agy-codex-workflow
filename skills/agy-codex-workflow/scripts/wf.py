#!/usr/bin/env python3
"""Single-file CLI orchestrator for agy-codex-workflow (v2, stdlib only)."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_ROOT = SKILL_ROOT / "assets" / "project-template"
RESULT_SCHEMA = SKILL_ROOT / "schemas" / "codex-result.schema.json"
VALID_MODES = ("open", "auto-approve", "workspace", "read-only")
VALID_OWNERS = ("codex", "antigravity")
SKIP_WALK_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__",
    ".pytest_cache", ".mypy_cache", "dist", "build", "target", ".next",
}
DEFAULT_FORBIDDEN = [
    ".env*", "**/.env*", "GEMINI.md", "AGENTS.md",
    ".ai/brief.md", ".ai/plan.md", ".ai/review.md",
    ".ai/decisions.md", ".ai/workflow.json", ".ai/tasks/**",
]
DEFAULT_TIERS = {
    "fast": {"model": "", "reasoning_effort": "low"},
    "standard": {"model": "", "reasoning_effort": "medium"},
    "deep": {"model": "", "reasoning_effort": "high"},
    "ultra": {"model": "", "reasoning_effort": "ultra"},
}
UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")
START_MARKER = "<!-- AGY-CODEX-WORKFLOW:START -->"
END_MARKER = "<!-- AGY-CODEX-WORKFLOW:END -->"
UNQUOTED_KEYS = {"id", "status", "owner", "tier", "permission_mode", "resume_count"}


def iso_now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def file_ts() -> str:
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(content)


def rel_posix(root: Path, target: Path) -> str:
    try:
        return target.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return target.resolve().as_posix()


def resolve_in(root: Path, p: str) -> Path:
    path = Path(p)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def md_cell(text: str) -> str:
    return re.sub(r"\s+", " ", str(text)).strip().replace("|", r"\|")


def slugify(text: str) -> str:
    # Keep Unicode letters/digits (including Chinese) so task filenames stay readable.
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f\s]+', "-", text.strip())
    cleaned = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", cleaned, flags=re.UNICODE)
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-.")
    return (cleaned[:48].rstrip("-.") or "task").lower()


def load_config(root: Path) -> dict[str, Any]:
    cfg: dict[str, Any] = {
        "exists": False,
        "workflow_version": "2.0.0",
        "project_name": root.name,
        "default_permission_mode": "open",
        "review_permission_mode": "read-only",
        "default_tier": "standard",
        "tiers": {k: dict(v) for k, v in DEFAULT_TIERS.items()},
        "default_worktree": False,
        "default_timeout_seconds": 600,
        "max_rework_attempts": 2,
        "inline_brief_max_bytes": 4096,
        "default_forbidden_paths": list(DEFAULT_FORBIDDEN),
        "default_verify_commands": [],
    }
    p = root / ".ai" / "workflow.json"
    if not p.is_file():
        return cfg
    raw = read_text(p).strip()
    if not raw:
        return cfg
    data = json.loads(raw)
    cfg["exists"] = True
    for key in (
        "workflow_version", "project_name", "default_tier",
        "default_worktree", "default_timeout_seconds",
        "max_rework_attempts", "inline_brief_max_bytes",
    ):
        if key in data and data[key] is not None:
            cfg[key] = data[key]
    for key in ("default_permission_mode", "review_permission_mode"):
        if data.get(key) in VALID_MODES:
            cfg[key] = data[key]
    if isinstance(data.get("tiers"), dict):
        merged = {k: dict(v) for k, v in DEFAULT_TIERS.items()}
        for tk, tv in data["tiers"].items():
            if isinstance(tv, dict):
                merged[str(tk)] = {
                    "model": str(tv.get("model", "") or ""),
                    "reasoning_effort": str(tv.get("reasoning_effort", "") or ""),
                }
        cfg["tiers"] = merged
    for key in ("default_forbidden_paths", "default_verify_commands"):
        if isinstance(data.get(key), list):
            cfg[key] = [str(x).strip() for x in data[key] if str(x).strip()]
    return cfg


def dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        s = item.strip()
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


# ---- Frontmatter (flat scalars + string lists, JSON-safe quoting) ----

def _parse_scalar(raw: str) -> str:
    s = raw.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        try:
            v = json.loads(s)
            return v if isinstance(v, str) else str(v)
        except json.JSONDecodeError:
            return s[1:-1]
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    return s


def _parse_inline_list(raw: str) -> list[str]:
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, list):
            return [str(x) for x in parsed if str(x).strip()]
    except json.JSONDecodeError:
        pass
    inner = raw[1:-1].strip()
    if not inner:
        return []
    return [_parse_scalar(p) for p in inner.split(",") if _parse_scalar(p)]


def _format_scalar(key: str, val: Any) -> str:
    if isinstance(val, int) and not isinstance(val, bool):
        return f"{key}: {val}"
    s = "" if val is None else str(val)
    if key in UNQUOTED_KEYS and re.match(r"^[A-Za-z0-9_.-]+$", s):
        return f"{key}: {s}"
    return f"{key}: {json.dumps(s, ensure_ascii=False)}"


def _format_list(key: str, items: list[str]) -> str:
    clean = [x.strip() for x in items if x and x.strip()]
    if not clean:
        return f"{key}: []"
    return "\n".join([f"{key}:"] + [f"  - {json.dumps(x, ensure_ascii=False)}" for x in clean])


def read_card(path: Path) -> tuple[dict[str, Any], str, str]:
    raw = read_text(path)
    m = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)(.*)\Z", raw, re.DOTALL)
    if not m:
        raise ValueError(f"Task card missing YAML frontmatter (--- ... ---): {path}")
    meta: dict[str, Any] = {}
    cur_list: str | None = None
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        lm = re.match(r"^\s+-\s*(.*)$", line)
        if lm and cur_list is not None:
            meta[cur_list].append(_parse_scalar(lm.group(1)))
            continue
        km = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not km:
            continue
        k, v = km.group(1), km.group(2).strip()
        if v == "":
            meta[k] = []
            cur_list = k
        elif v.startswith("[") and v.endswith("]"):
            meta[k] = _parse_inline_list(v)
            cur_list = None
        else:
            sv = _parse_scalar(v)
            meta[k] = int(sv) if (k == "resume_count" and sv.isdigit()) else sv
            cur_list = None
    return meta, m.group(2), raw


def update_card_frontmatter(path: Path, updates: dict[str, Any]) -> None:
    raw = read_text(path)
    nl = "\r\n" if "\r\n" in raw else "\n"
    m = re.match(r"\A---\r?\n(.*?)\r?\n---(\r?\n|\Z)(.*)\Z", raw, re.DOTALL)
    if not m:
        raise ValueError(f"Task card missing YAML frontmatter: {path}")
    lines = m.group(1).splitlines()
    for k, v in updates.items():
        rendered = _format_scalar(k, v)
        for i, line in enumerate(lines):
            if re.match(rf"^{re.escape(k)}:\s*", line):
                lines[i] = rendered
                break
        else:
            lines.append(rendered)
    write_text(path, f"---{nl}{nl.join(lines)}{nl}---{m.group(2)}{m.group(3)}")


def append_run_log(path: Path, action: str, exit_code: int, res_status: str, scope: str, tid: str, report: str) -> None:
    raw = read_text(path)
    nl = "\r\n" if "\r\n" in raw else "\n"
    ts = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    t_cell = f"`{tid[:8]}`" if tid else "-"
    r_cell = f"`{md_cell(report)}`" if report else "-"
    row = f"| {ts} | {action} | {exit_code} | `{md_cell(res_status)}` | {md_cell(scope)} | {t_cell} | {r_cell} |"
    marker = "<!-- RUN_LOG_END -->"
    if marker in raw:
        write_text(path, raw.replace(marker, f"{row}{nl}{marker}", 1))
    else:
        write_text(path, f"{raw.rstrip()}{nl}{nl}{row}{nl}{marker}{nl}")


def meta_list(meta: dict[str, Any], key: str) -> list[str]:
    v = meta.get(key)
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    return [str(v).strip()] if v and str(v).strip() else []


def all_cards(root: Path) -> dict[str, tuple[Path, dict[str, Any]]]:
    tdir = root / ".ai" / "tasks"
    out: dict[str, tuple[Path, dict[str, Any]]] = {}
    if not tdir.is_dir():
        return out
    for f in sorted(tdir.glob("*.md")):
        if f.name == "TASK-TEMPLATE.md":
            continue
        try:
            meta, _, _ = read_card(f)
            tid = str(meta.get("id") or f.stem).upper()
            out[tid] = (f, meta)
        except ValueError:
            continue
    return out


# ---- Glob & Scope Checking ----

def glob_to_regex(pattern: str) -> re.Pattern[str]:
    p = pattern.strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    p = p.lstrip("/")
    if p.endswith("/"):
        p += "**"
    out, i, n = ["^"], 0, len(p)
    while i < n:
        c = p[i]
        if c == "*":
            if i + 1 < n and p[i + 1] == "*":
                if i + 2 < n and p[i + 2] == "/":
                    out.append("(?:.*/)?")
                    i += 3
                else:
                    out.append(".*")
                    i += 2
            else:
                out.append("[^/]*")
                i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(c))
            i += 1
    out.append("$")
    flags = re.IGNORECASE if os.name == "nt" else 0
    return re.compile("".join(out), flags)


def match_any(rel: str, regexes: list[re.Pattern[str]]) -> bool:
    norm = rel.strip().replace("\\", "/").lstrip("/")
    while norm.startswith("./"):
        norm = norm[2:]
    return any(r.match(norm) for r in regexes)


def check_scope(changed: list[str], allowed: list[str], forbidden: list[str]) -> dict[str, Any]:
    run_re = [glob_to_regex(".ai/runs/**")]
    forb_re = [glob_to_regex(p) for p in forbidden if p.strip()]
    allow_re = [glob_to_regex(p) for p in allowed if p.strip()]
    ok, outside, forb_hits, ignored = [], [], [], []
    for f in sorted(set(x.replace("\\", "/").lstrip("/") for x in changed if x.strip())):
        if match_any(f, run_re):
            ignored.append(f)
        elif match_any(f, forb_re):
            forb_hits.append(f)
        elif not allow_re or match_any(f, allow_re):
            ok.append(f)
        else:
            outside.append(f)
    passed = not forb_hits and not outside
    label = f"OK ({len(ok)} file(s))" if passed else f"VIOLATION (forbidden={len(forb_hits)}, outside={len(outside)})"
    return {
        "passed": passed,
        "label": label,
        "allowed": ok,
        "outside_allowed": outside,
        "forbidden": forb_hits,
        "ignored": ignored,
    }


# ---- Git & Filesystem Snapshots (includes gitignored forbidden files) ----

def run_git(cwd: Path, args: list[str]) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=cwd, capture_output=True)


def is_git_repo(cwd: Path) -> bool:
    if not shutil.which("git"):
        return False
    r = run_git(cwd, ["rev-parse", "--is-inside-work-tree"])
    return r.returncode == 0 and r.stdout.decode("utf-8", "replace").strip() == "true"


def git_head(cwd: Path) -> str:
    r = run_git(cwd, ["rev-parse", "--verify", "HEAD"])
    return r.stdout.decode("utf-8", "replace").strip() if r.returncode == 0 else ""


def list_worktrees(cwd: Path) -> set[str]:
    r = run_git(cwd, ["worktree", "list", "--porcelain"])
    if r.returncode != 0:
        return set()
    wts: set[str] = set()
    for line in r.stdout.decode("utf-8", "replace").splitlines():
        if line.startswith("worktree "):
            wts.add(str(Path(line[9:].strip()).resolve()))
    return wts


def sha256_marker(path: Path) -> str:
    if path.is_file():
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    return "<DIR>" if path.is_dir() else "<MISSING>"


def git_status_map(cwd: Path) -> dict[str, str]:
    r = run_git(cwd, ["status", "--porcelain=v1", "-uall", "-z"])
    files: dict[str, str] = {}
    if r.returncode != 0 or not r.stdout:
        return files
    tokens = r.stdout.decode("utf-8", "replace").split("\x00")
    i = 0
    while i < len(tokens):
        entry = tokens[i]
        i += 1
        if len(entry) < 4:
            continue
        xy, rp = entry[:2], entry[3:].replace("\\", "/")
        if ("R" in xy or "C" in xy) and i < len(tokens):
            old = tokens[i].replace("\\", "/")
            i += 1
            if old:
                files[old] = f"RENAMED_FROM|{xy}"
        files[rp] = f"{xy}|{sha256_marker(cwd / rp)}"
    return files


def forbidden_fs_map(cwd: Path, patterns: list[str]) -> dict[str, str]:
    """Hash files matching forbidden_paths even if ignored by .gitignore (e.g. .env)."""
    regs = [glob_to_regex(p) for p in patterns if p.strip()]
    out: dict[str, str] = {}
    if not regs or not cwd.is_dir():
        return out
    for dirpath, dirnames, filenames in os.walk(cwd, followlinks=False):
        rel_dir = Path(dirpath).relative_to(cwd).as_posix()
        dirnames[:] = [
            d for d in dirnames
            if d not in SKIP_WALK_DIRS and not (rel_dir == ".ai" and d == "runs")
        ]
        for fn in filenames:
            rp = fn if rel_dir == "." else f"{rel_dir}/{fn}"
            if match_any(rp, regs):
                out[rp] = sha256_marker(Path(dirpath) / fn)
    return out


def take_snapshot(cwd: Path, forbidden: list[str]) -> dict[str, Any]:
    if not is_git_repo(cwd):
        return {"is_git": False, "head": "", "status": {}, "forbidden": forbidden_fs_map(cwd, forbidden)}
    return {
        "is_git": True,
        "head": git_head(cwd),
        "status": git_status_map(cwd),
        "forbidden": forbidden_fs_map(cwd, forbidden),
    }


def snapshot_delta(cwd: Path, before: dict[str, Any], after: dict[str, Any]) -> list[str]:
    changed: set[str] = set()
    if before["is_git"] and after["is_git"]:
        bh, ah = before["head"], after["head"]
        if bh and ah and bh != ah:
            r = run_git(cwd, ["diff", "--name-only", bh, ah])
            changed.update(x.strip().replace("\\", "/") for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip())
        elif not bh and ah:
            r = run_git(cwd, ["ls-tree", "-r", "--name-only", ah])
            changed.update(x.strip().replace("\\", "/") for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip())
    for bucket in ("status", "forbidden"):
        bm, am = before[bucket], after[bucket]
        for k in set(bm) | set(am):
            if bm.get(k) != am.get(k):
                changed.add(k)
    return sorted(changed)


def worktree_delta(wt: Path, base_head: str, forbidden: list[str]) -> list[str]:
    changed: set[str] = set(git_status_map(wt).keys())
    wt_head = git_head(wt)
    if base_head and wt_head and base_head != wt_head:
        r = run_git(wt, ["diff", "--name-only", base_head, wt_head])
        changed.update(x.strip().replace("\\", "/") for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip())
    elif not base_head and wt_head:
        r = run_git(wt, ["ls-tree", "-r", "--name-only", wt_head])
        changed.update(x.strip().replace("\\", "/") for x in r.stdout.decode("utf-8", "replace").splitlines() if x.strip())
    for rp in forbidden_fs_map(wt, forbidden):
        # Flag gitignored forbidden files created inside the fresh worktree (e.g. .env).
        if run_git(wt, ["check-ignore", "-q", rp]).returncode == 0:
            changed.add(rp)
    return sorted(changed)


# ---- Codex Execution & Event Metadata ----

def perm_args(subcmd: str, mode: str) -> list[str]:
    if mode == "open":
        return ["--dangerously-bypass-approvals-and-sandbox"]
    if mode == "auto-approve":
        if subcmd == "exec":
            return ["--approve-for-me"]
        return ["-c", 'sandbox_mode="read-only"' if subcmd == "review" else 'sandbox_mode="workspace-write"']
    if mode == "workspace":
        return ["-s", "workspace-write"] if subcmd == "exec" else ["-c", 'sandbox_mode="workspace-write"']
    return ["-s", "read-only"] if subcmd == "exec" else ["-c", 'sandbox_mode="read-only"']


def resolve_tier_model(cfg: dict[str, Any], tier: str, model_cli: str, effort_cli: str) -> tuple[str, str]:
    tinfo = cfg["tiers"].get(tier, {}) if tier else {}
    return model_cli or tinfo.get("model", ""), effort_cli or tinfo.get("reasoning_effort", "")


def run_codex(
    args: list[str], cwd: Path, events_path: Path, stderr_path: Path,
    stdin_text: str | None, timeout: int,
) -> tuple[int, bool, float]:
    exe = shutil.which("codex")
    if not exe:
        raise FileNotFoundError("codex CLI not found in PATH. Install Codex CLI and run 'codex login'.")
    events_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.monotonic()
    timed_out = False
    with open(events_path, "wb") as fout, open(stderr_path, "wb") as ferr:
        proc = subprocess.Popen(
            [exe, *args], cwd=cwd, stdin=subprocess.PIPE, stdout=fout, stderr=ferr,
        )
        data = stdin_text.encode("utf-8") if stdin_text else b""
        try:
            proc.communicate(input=data, timeout=timeout if timeout > 0 else None)
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            timed_out = True
            if os.name == "nt":
                subprocess.run(["taskkill.exe", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
            else:
                proc.kill()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            rc = 124
    return rc, timed_out, round(time.monotonic() - t0, 2)


def _cwd_from_rollout(thread_id: str) -> str:
    sroot = Path.home() / ".codex" / "sessions"
    if not thread_id or not sroot.is_dir():
        return ""
    matches = sorted(sroot.rglob(f"rollout-*-{thread_id}.jsonl"), reverse=True)
    if not matches:
        return ""
    try:
        with open(matches[0], "r", encoding="utf-8", errors="replace") as f:
            first = json.loads(f.readline())
        pl = first.get("payload")
        if isinstance(pl, dict) and pl.get("cwd"):
            return str(pl["cwd"])
    except (OSError, json.JSONDecodeError):
        pass
    return ""


def parse_events_meta(events_path: Path, root: Path, before_wts: set[str] | None = None) -> tuple[str, str]:
    tid, wt = "", ""
    root_norm = os.path.normcase(str(root.resolve()))
    if events_path.is_file():
        for line in events_path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = line.strip()
            if not s.startswith("{"):
                continue
            try:
                obj = json.loads(s)
            except json.JSONDecodeError:
                continue
            if not tid:
                cands = [obj.get("thread_id"), obj.get("session_id")]
                if isinstance(obj.get("thread"), dict):
                    cands.append(obj["thread"].get("id"))
                if obj.get("type") == "session_meta" and isinstance(obj.get("payload"), dict):
                    cands.append(obj["payload"].get("id"))
                for c in cands:
                    if isinstance(c, str) and UUID_RE.match(c):
                        tid = c
                        break
            if not wt:
                cwds = [obj.get("worktree_path"), obj.get("cwd")]
                if isinstance(obj.get("payload"), dict):
                    cwds.append(obj["payload"].get("cwd"))
                for cw in cwds:
                    if isinstance(cw, str) and Path(cw).is_dir():
                        norm = str(Path(cw).resolve())
                        if os.path.normcase(norm) != root_norm:
                            wt = norm
                            break
    if not wt and tid:
        rcwd = _cwd_from_rollout(tid)
        if rcwd and Path(rcwd).is_dir():
            norm = str(Path(rcwd).resolve())
            if os.path.normcase(norm) != root_norm:
                wt = norm
    if not wt and before_wts is not None and is_git_repo(root):
        added = list_worktrees(root) - before_wts
        if len(added) == 1:
            wt = next(iter(added))
    return tid, wt


def parse_result_json(path: Path) -> tuple[dict[str, Any] | None, str]:
    if not path.is_file():
        return None, "error"
    raw = path.read_text(encoding="utf-8", errors="replace").strip()
    if not raw:
        return None, "error"
    try:
        obj = json.loads(raw)
        if isinstance(obj, dict) and "status" in obj:
            return obj, str(obj["status"])
        return obj if isinstance(obj, dict) else None, "invalid_json"
    except json.JSONDecodeError:
        return None, "invalid_json"


def merge_marker_block(dest: Path, tpl: str, update_block: bool, force: bool) -> str:
    pat = re.compile(rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}", re.DOTALL)
    tm = pat.search(tpl)
    block = tm.group(0).strip() if tm else tpl.strip()
    if not dest.is_file():
        write_text(dest, tpl)
        return "created"
    if force:
        write_text(dest, tpl)
        return "overwritten"
    existing = read_text(dest)
    nl = "\r\n" if "\r\n" in existing else "\n"
    norm_block = re.sub(r"\r?\n", nl, block)
    em = pat.search(existing)
    if em:
        if not update_block:
            return "skipped"
        if em.group(0) == norm_block:
            return "unchanged"
        write_text(dest, existing[:em.start()] + norm_block + existing[em.end():])
        return "block-updated"
    trimmed = existing.rstrip("\r\n")
    write_text(dest, f"{trimmed}{nl}{nl}{norm_block}{nl}" if trimmed else f"{norm_block}{nl}")
    return "block-appended"


# ---- Subcommands ----

def cmd_init(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    name = ns.name or root.name
    date_s, ts_s = dt.datetime.now().strftime("%Y-%m-%d"), iso_now()
    stats: dict[str, list[str]] = {k: [] for k in ("created", "block-appended", "block-updated", "overwritten", "unchanged", "skipped")}
    for tf in sorted(p for p in TEMPLATE_ROOT.rglob("*") if p.is_file()):
        rel = tf.relative_to(TEMPLATE_ROOT).as_posix()
        is_rule = rel in ("GEMINI.md", "AGENTS.md")
        is_tpl = rel == ".ai/tasks/TASK-TEMPLATE.md"
        if ns.update_rules and not is_rule and not (ns.update_template and is_tpl):
            continue
        txt = read_text(tf)
        if rel == ".ai/workflow.json":
            txt = txt.replace("{{PROJECT_NAME}}", json.dumps(name, ensure_ascii=False)[1:-1])
            txt = txt.replace("{{PERMISSION_MODE}}", ns.mode)
        else:
            txt = txt.replace("{{PROJECT_NAME}}", name).replace("{{PERMISSION_MODE}}", ns.mode)
        txt = txt.replace("{{DATE}}", date_s).replace("{{TIMESTAMP}}", ts_s)
        dest = root / rel
        if is_rule:
            stats[merge_marker_block(dest, txt, ns.update_rules, ns.force)].append(rel)
            continue
        if dest.is_file() and not (ns.force or (ns.update_template and is_tpl)):
            stats["skipped"].append(rel)
            continue
        existed = dest.is_file()
        write_text(dest, txt)
        stats["overwritten" if existed else "created"].append(rel)

    gi_note = "not modified"
    if not ns.update_rules:
        (root / ".ai" / "runs").mkdir(parents=True, exist_ok=True)
        if not ns.skip_gitignore:
            gi = root / ".gitignore"
            if gi.is_file():
                gt = read_text(gi)
                lines = {ln.strip() for ln in gt.splitlines()}
                if ".ai/runs/" not in lines and ".ai/runs" not in lines:
                    nl = "\r\n" if "\r\n" in gt else "\n"
                    sep = "" if (not gt or gt.endswith("\n")) else nl
                    write_text(gi, f"{gt}{sep}# agy-codex-workflow logs{nl}.ai/runs/{nl}")
                    gi_note = "appended '.ai/runs/'"
                else:
                    gi_note = "already contains '.ai/runs/'"
            else:
                write_text(gi, "# agy-codex-workflow logs\n.ai/runs/\n")
                gi_note = "created with '.ai/runs/'"
        else:
            gi_note = "skipped"

    print(f"{'Updated rules' if ns.update_rules else 'Initialized agy-codex-workflow'} in: {root}")
    for k, vals in stats.items():
        if vals:
            print(f"  {k:<15}: {len(vals)} ({', '.join(vals)})")
    if not ns.update_rules:
        print(f"  .gitignore     : {gi_note}")
    return 0


def cmd_new(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    cfg = load_config(root)
    tdir = root / ".ai" / "tasks"
    tdir.mkdir(parents=True, exist_ok=True)
    if ns.id:
        tid = ns.id.strip().upper()
    else:
        nums = [int(m.group(1)) for f in tdir.glob("TASK-*.md") if (m := re.match(r"^TASK-(\d+)", f.name))]
        tid = f"TASK-{(max(nums, default=0) + 1):03d}"
    slug = slugify(ns.slug or ns.title)
    dest = tdir / f"{tid}-{slug}.md"
    if dest.is_file() and not ns.force:
        print(f"ERROR: Task card exists: {dest} (use --force to overwrite)", file=sys.stderr)
        return 1
    mode = ns.mode or cfg["default_permission_mode"]
    tier = ns.tier if ns.tier is not None else cfg["default_tier"]
    verify = ns.verify if ns.verify is not None else cfg["default_verify_commands"]
    allowed = ns.allowed if ns.allowed is not None else ["src/**"]
    forbidden = ns.forbidden or []
    deps = [d.strip().upper() for d in (ns.depends_on or []) if d.strip()]

    tpl = tdir / "TASK-TEMPLATE.md"
    if not tpl.is_file():
        tpl = TEMPLATE_ROOT / ".ai" / "tasks" / "TASK-TEMPLATE.md"
    body = ""
    if tpl.is_file():
        _, body, _ = read_card(tpl)
    else:
        body = "# {{TASK_ID}}: {{TASK_TITLE}}\n\n## 目标\n{{TASK_GOAL}}\n\n## 执行记录\n| 时间 | 动作 | 退出码 | 结果 | 范围校验 | Thread | 报告 |\n|---|---|---|---|---|---|---|\n<!-- RUN_LOG_END -->\n"
    goal_text = f"- {ns.goal}" if ns.goal else "- （填写目标与预期结果）"
    body = body.replace("{{TASK_ID}}", tid).replace("{{TASK_TITLE}}", ns.title).replace("{{TASK_GOAL}}", goal_text)
    fm = "\n".join([
        "---",
        f"id: {tid}",
        _format_scalar("title", ns.title),
        "status: todo",
        f"owner: {ns.owner}",
        _format_scalar("tier", tier),
        f"permission_mode: {mode}",
        'codex_thread_id: ""',
        'worktree_path: ""',
        'base_head: ""',
        _format_list("depends_on", deps),
        _format_list("allowed_paths", allowed),
        _format_list("forbidden_paths", forbidden),
        _format_list("verify_commands", verify),
        "resume_count: 0",
        _format_scalar("updated_at", iso_now()),
        "---",
    ])
    write_text(dest, f"{fm}\n\n{body.strip()}\n")
    print(f"Created: {rel_posix(root, dest)}  (owner={ns.owner}, tier={tier or '<config>'}, mode={mode})")
    return 0


def _build_dispatch_prompt(
    root: Path, cfg: dict[str, Any], tid: str, task_rel: str, card_raw: str,
    allowed: list[str], forbidden: list[str], verify: list[str], extra: str,
) -> str:
    brief = root / ".ai" / "brief.md"
    max_b = int(cfg.get("inline_brief_max_bytes", 4096))
    if brief.is_file() and brief.stat().st_size <= max_b:
        brief_sec = f"## Project Brief (inlined from .ai/brief.md — no need to re-read)\n{read_text(brief).strip()}\n"
    elif brief.is_file():
        brief_sec = "## Project Brief\nRead `.ai/brief.md` as needed (too large to inline).\n"
    else:
        brief_sec = ""
    dec_note = "Read `.ai/decisions.md` only for ADRs referenced by the task card." if (root / ".ai" / "decisions.md").is_file() else ""
    bullets = lambda xs, fb: "\n".join(f"- `{x}`" for x in xs) if xs else f"- {fb}"
    extra_sec = f"\n## Additional Lead Instruction\n{extra.strip()}\n" if extra.strip() else ""
    return (
        f"You are **Codex** (Executor Agent). Antigravity is Lead Agent owning planning, frontend visual/UI design, and acceptance.\n\n"
        f"## Hard Rules\n"
        f"1. Edit ONLY files matching `allowed_paths`.\n"
        f"2. NEVER touch `forbidden_paths` (includes `.env*`, `GEMINI.md`, `AGENTS.md`, `.ai/**`).\n"
        f"3. Do NOT alter existing frontend layout/visual/UI styling unless the task card explicitly requires it.\n"
        f"4. If an edit outside `allowed_paths` or ADR reversal is needed, stop and list it in `out_of_scope_requests` with `status: \"blocked\"` or `\"needs_input\"`.\n"
        f"5. Run all `verify_commands` truthfully; never fabricate passing checks.\n"
        f"6. Final response MUST match `--output-schema` (`task_id: \"{tid}\"`). `status: \"done\"` means ready for Antigravity review.\n"
        f"{('7. ' + dec_note + chr(10)) if dec_note else ''}\n"
        f"## Contract (`{tid}` | `{task_rel}`)\n"
        f"### allowed_paths\n{bullets(allowed, '(none — keep minimal)')}\n"
        f"### forbidden_paths\n{bullets(forbidden, '(none)')}\n"
        f"### verify_commands\n{bullets(verify, '(none — run relevant sanity check)')}\n"
        f"{extra_sec}\n{brief_sec}\n## Task Card (`{task_rel}`)\n{card_raw.strip()}\n"
    )


def cmd_dispatch(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    cfg = load_config(root)
    task_abs = resolve_in(root, ns.task)
    task_rel = rel_posix(root, task_abs)
    meta, _, card_raw = read_card(task_abs)
    tid = str(meta.get("id") or task_abs.stem).upper()
    owner = str(meta.get("owner") or "codex").lower()
    status = str(meta.get("status") or "todo").lower()
    existing_tid = str(meta.get("codex_thread_id") or "").strip()
    deps = [d.upper() for d in meta_list(meta, "depends_on")]

    if not ns.force and not ns.dry_run:
        if owner == "antigravity":
            print(f"GUARD: {tid} has owner=antigravity (handle directly; pass --force to dispatch Codex).", file=sys.stderr)
            return 3
        if status in ("in_progress", "done"):
            print(f"GUARD: {tid} is already '{status}' (pass --force to override).", file=sys.stderr)
            return 3
        if existing_tid and status in ("changes_requested", "blocked", "in_review"):
            print(f"GUARD: {tid} already bound to thread {existing_tid} (status={status}). Use 'wf.py resume' or pass --force for a fresh thread.", file=sys.stderr)
            return 3
        cards = all_cards(root)
        unmet = [d for d in deps if d not in cards or str(cards[d][1].get("status", "")).lower() != "done"]
        if unmet:
            print(f"GUARD: {tid} has unfinished depends_on: {', '.join(unmet)} (pass --force to override).", file=sys.stderr)
            return 3

    mode = ns.mode or (str(meta.get("permission_mode")) if meta.get("permission_mode") in VALID_MODES else cfg["default_permission_mode"])
    tier = ns.tier if ns.tier is not None else str(meta.get("tier") if "tier" in meta else cfg["default_tier"])
    model, effort = resolve_tier_model(cfg, tier, ns.model or "", ns.effort or "")
    use_wt = ns.worktree if ns.worktree is not None else bool(cfg["default_worktree"])
    timeout = ns.timeout if ns.timeout is not None else int(cfg["default_timeout_seconds"])
    allowed = meta_list(meta, "allowed_paths")
    forbidden = dedupe(list(cfg["default_forbidden_paths"]) + meta_list(meta, "forbidden_paths"))
    verify = meta_list(meta, "verify_commands")

    git_ok = is_git_repo(root)
    if use_wt and not git_ok:
        print("ERROR: --worktree requires a Git repository.", file=sys.stderr)
        return 1

    run_dir = root / ".ai" / "runs" / tid
    prefix = run_dir / f"{file_ts()}-dispatch"
    prompt_p, events_p, stderr_p, result_p, meta_p = (
        Path(f"{prefix}.prompt.md"), Path(f"{prefix}.events.jsonl"),
        Path(f"{prefix}.stderr.log"), Path(f"{prefix}.result.json"), Path(f"{prefix}.meta.json"),
    )
    prompt = _build_dispatch_prompt(root, cfg, tid, task_rel, card_raw, allowed, forbidden, verify, ns.extra or "")
    write_text(prompt_p, prompt)

    args = ["exec", "-C", str(root), "--json", "-o", str(result_p), "--output-schema", str(RESULT_SCHEMA), *perm_args("exec", mode)]
    if model:
        args += ["-m", model]
    if effort:
        args += ["-c", f"model_reasoning_effort={json.dumps(effort)}"]
    if use_wt:
        args.append("--worktree")
    if ns.skip_git_check or not git_ok:
        args.append("--skip-git-repo-check")
    for d in ns.add_dir or []:
        args += ["--add-dir", str(resolve_in(root, d))]
    for img in ns.image or []:
        args += ["-i", str(resolve_in(root, img))]
    args.append("-")

    if ns.dry_run:
        print(f"[DRY RUN] {tid} | mode={mode} | tier={tier or '<config>'} | model={model or '<default>'} | effort={effort or '<default>'} | worktree={use_wt} | timeout={timeout}s")
        print(f"  Prompt : {rel_posix(root, prompt_p)}")
        print(f"  Cmd    : codex {' '.join(args)}")
        return 0

    base_head = git_head(root) if git_ok else ""
    before_wts = list_worktrees(root) if use_wt else set()
    update_card_frontmatter(task_abs, {"status": "in_progress", "permission_mode": mode, "tier": tier, "base_head": base_head, "updated_at": iso_now()})
    before = take_snapshot(root, forbidden)

    print(f"Dispatching {tid} [mode={mode}, tier={tier or '<cfg>'}, effort={effort or '<cfg>'}, wt={use_wt}, timeout={timeout}s]...")
    rc, timed_out, dur = run_codex(args, root, events_p, stderr_p, prompt, timeout)
    thread_id, wt_path = parse_events_meta(events_p, root, before_wts if use_wt else None)
    parsed, res_status = parse_result_json(result_p)

    if use_wt:
        if wt_path and is_git_repo(Path(wt_path)):
            delta = worktree_delta(Path(wt_path), base_head, forbidden)
            scope = check_scope(delta, allowed, forbidden)
        else:
            delta = []
            scope = {"passed": False, "label": "UNVERIFIED (worktree path not found)", "allowed": [], "outside_allowed": [], "forbidden": [], "ignored": []}
    elif before["is_git"]:
        delta = snapshot_delta(root, before, take_snapshot(root, forbidden))
        scope = check_scope(delta, allowed, forbidden)
    else:
        delta = snapshot_delta(root, before, take_snapshot(root, forbidden))
        scope = check_scope(delta, allowed, forbidden) if delta else {"passed": True, "label": "SKIPPED (non-git)", "allowed": [], "outside_allowed": [], "forbidden": [], "ignored": []}

    next_status = "in_review" if (rc == 0 and res_status == "done" and scope["passed"]) else "blocked"
    fm_upd: dict[str, Any] = {"status": next_status, "updated_at": iso_now()}
    if thread_id:
        fm_upd["codex_thread_id"] = thread_id
    if wt_path:
        fm_upd["worktree_path"] = wt_path
    update_card_frontmatter(task_abs, fm_upd)
    rep_rel = rel_posix(root, result_p if result_p.is_file() else events_p)
    append_run_log(task_abs, "dispatch", rc, res_status, scope["label"], thread_id, rep_rel)

    write_text(meta_p, json.dumps({
        "action": "dispatch", "task_id": tid, "task_file": task_rel, "timestamp": iso_now(),
        "permission_mode": mode, "tier": tier, "model": model, "reasoning_effort": effort,
        "worktree": use_wt, "worktree_path": wt_path, "base_head": base_head,
        "codex_thread_id": thread_id, "exit_code": rc, "timed_out": timed_out,
        "duration_seconds": dur, "result_status": res_status, "card_status": next_status,
        "delta_files": delta, "scope_check": scope,
        "artifacts": {
            "prompt": rel_posix(root, prompt_p), "events": rel_posix(root, events_p),
            "stderr": rel_posix(root, stderr_p), "result": rel_posix(root, result_p),
        },
    }, ensure_ascii=False, indent=2) + "\n")

    print(f"=== Dispatch Done: {tid} ===")
    print(f"  Exit={rc} (timedOut={timed_out}, {dur}s) | Codex={res_status} -> Card={next_status}")
    print(f"  Scope={scope['label']}")
    if scope["forbidden"]:
        print(f"  [!] FORBIDDEN   : {', '.join(scope['forbidden'])}")
    if scope["outside_allowed"]:
        print(f"  [!] OUT-OF-SCOPE: {', '.join(scope['outside_allowed'])}")
    if thread_id:
        print(f"  Thread={thread_id}  |  codex resume {thread_id}  |  codex://threads/{thread_id}")
    if wt_path:
        print(f"  Worktree={wt_path}")
    if parsed and parsed.get("summary"):
        print(f"  Summary={parsed['summary']}")
    print(f"  Result={rep_rel}")
    if rc != 0:
        return rc
    return 0 if scope["passed"] else 2


def cmd_resume(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    cfg = load_config(root)
    feedback = read_text(resolve_in(root, ns.feedback_file)) if ns.feedback_file else (ns.feedback or "")
    if not feedback.strip():
        print("ERROR: Provide --feedback or --feedback-file.", file=sys.stderr)
        return 1
    task_abs = resolve_in(root, ns.task)
    task_rel = rel_posix(root, task_abs)
    meta, _, _ = read_card(task_abs)
    tid = str(meta.get("id") or task_abs.stem).upper()
    title = str(meta.get("title") or tid)
    resumes = int(meta.get("resume_count") or 0)
    max_rework = int(cfg["max_rework_attempts"])
    if max_rework > 0 and resumes >= max_rework and not ns.ignore_fuse and not ns.dry_run:
        print(
            f"FUSE TRIPPED: {tid} already has {resumes} resume(s) (max_rework_attempts={max_rework}). "
            f"Re-align with the user / re-scope, or pass --ignore-fuse to proceed.",
            file=sys.stderr,
        )
        return 3
    thread_id = "" if ns.last else (ns.thread_id or str(meta.get("codex_thread_id") or "").strip())
    if not ns.last and not thread_id:
        print(f"ERROR: No codex_thread_id in {task_rel}. Run dispatch first or pass --thread-id / --last.", file=sys.stderr)
        return 1

    mode = ns.mode or (str(meta.get("permission_mode")) if meta.get("permission_mode") in VALID_MODES else cfg["default_permission_mode"])
    tier = ns.tier if ns.tier is not None else str(meta.get("tier") if "tier" in meta else cfg["default_tier"])
    model, effort = resolve_tier_model(cfg, tier, ns.model or "", ns.effort or "")
    timeout = ns.timeout if ns.timeout is not None else int(cfg["default_timeout_seconds"])
    allowed = meta_list(meta, "allowed_paths")
    forbidden = dedupe(list(cfg["default_forbidden_paths"]) + meta_list(meta, "forbidden_paths"))
    verify = meta_list(meta, "verify_commands")

    wt_meta = str(meta.get("worktree_path") or "").strip()
    exec_cwd = Path(wt_meta).resolve() if (not ns.use_project_root and wt_meta and Path(wt_meta).is_dir()) else root
    git_ok = is_git_repo(exec_cwd)

    prefix = root / ".ai" / "runs" / tid / f"{file_ts()}-resume"
    prompt_p, events_p, stderr_p, result_p, meta_p = (
        Path(f"{prefix}.prompt.md"), Path(f"{prefix}.events.jsonl"),
        Path(f"{prefix}.stderr.log"), Path(f"{prefix}.result.json"), Path(f"{prefix}.meta.json"),
    )
    bullets = lambda xs, fb: "\n".join(f"- `{x}`" for x in xs) if xs else f"- {fb}"
    prompt = (
        f"Antigravity (Lead Agent) is resuming `{tid}` ({title}) with feedback:\n\n"
        f"## Requested Changes\n{feedback.strip()}\n\n"
        f"## Scope Reminder\n"
        f"### allowed_paths\n{bullets(allowed, '(none)')}\n"
        f"### forbidden_paths\n{bullets(forbidden, '(none)')}\n"
        f"### verify_commands\n{bullets(verify, '(none)')}\n\n"
        f"Keep edits strictly inside `allowed_paths`, do not touch `forbidden_paths`, re-run relevant checks, "
        f"and return JSON matching `--output-schema` (`task_id: \"{tid}\"`).\n"
    )
    write_text(prompt_p, prompt)

    args = ["exec", "resume", "--json", "-o", str(result_p), "--output-schema", str(RESULT_SCHEMA), *perm_args("resume", mode)]
    if ns.all_sessions:
        args.append("--all")
    if model:
        args += ["-m", model]
    if effort:
        args += ["-c", f"model_reasoning_effort={json.dumps(effort)}"]
    if ns.skip_git_check or not git_ok:
        args.append("--skip-git-repo-check")
    for img in ns.image or []:
        args += ["-i", str(resolve_in(root, img))]
    args += (["--last", "-"] if ns.last else [thread_id, "-"])

    if ns.dry_run:
        print(f"[DRY RUN] resume {tid} #{resumes + 1}/{max_rework} | cwd={exec_cwd} | mode={mode} | effort={effort or '<default>'}")
        print(f"  Prompt : {rel_posix(root, prompt_p)}")
        print(f"  Cmd    : codex {' '.join(args)}")
        return 0

    attempt = resumes + 1
    update_card_frontmatter(task_abs, {"status": "in_progress", "resume_count": attempt, "permission_mode": mode, "tier": tier, "updated_at": iso_now()})
    before = take_snapshot(exec_cwd, forbidden)

    print(f"Resuming {tid} (#{attempt}, thread={thread_id or '--last'}, cwd={exec_cwd})...")
    rc, timed_out, dur = run_codex(args, exec_cwd, events_p, stderr_p, prompt, timeout)
    ev_tid, _ = parse_events_meta(events_p, root)
    resolved_tid = ev_tid or thread_id
    parsed, res_status = parse_result_json(result_p)

    delta = snapshot_delta(exec_cwd, before, take_snapshot(exec_cwd, forbidden))
    scope = check_scope(delta, allowed, forbidden) if (before["is_git"] or delta) else {"passed": True, "label": "SKIPPED (non-git)", "allowed": [], "outside_allowed": [], "forbidden": [], "ignored": []}
    next_status = "in_review" if (rc == 0 and res_status == "done" and scope["passed"]) else "blocked"
    fm_upd: dict[str, Any] = {"status": next_status, "updated_at": iso_now()}
    if resolved_tid:
        fm_upd["codex_thread_id"] = resolved_tid
    update_card_frontmatter(task_abs, fm_upd)
    rep_rel = rel_posix(root, result_p if result_p.is_file() else events_p)
    append_run_log(task_abs, "resume", rc, res_status, scope["label"], resolved_tid, rep_rel)

    write_text(meta_p, json.dumps({
        "action": "resume", "resume_attempt": attempt, "task_id": tid, "task_file": task_rel,
        "timestamp": iso_now(), "working_dir": str(exec_cwd), "permission_mode": mode,
        "tier": tier, "model": model, "reasoning_effort": effort, "codex_thread_id": resolved_tid,
        "exit_code": rc, "timed_out": timed_out, "duration_seconds": dur,
        "result_status": res_status, "card_status": next_status,
        "delta_files": delta, "scope_check": scope,
        "artifacts": {
            "prompt": rel_posix(root, prompt_p), "events": rel_posix(root, events_p),
            "stderr": rel_posix(root, stderr_p), "result": rel_posix(root, result_p),
        },
    }, ensure_ascii=False, indent=2) + "\n")

    print(f"=== Resume Done: {tid} (#{attempt}) ===")
    print(f"  Exit={rc} (timedOut={timed_out}, {dur}s) | Codex={res_status} -> Card={next_status}")
    print(f"  Scope={scope['label']}")
    if scope["forbidden"]:
        print(f"  [!] FORBIDDEN   : {', '.join(scope['forbidden'])}")
    if scope["outside_allowed"]:
        print(f"  [!] OUT-OF-SCOPE: {', '.join(scope['outside_allowed'])}")
    if parsed and parsed.get("summary"):
        print(f"  Summary={parsed['summary']}")
    print(f"  Result={rep_rel}")
    if rc != 0:
        return rc
    return 0 if scope["passed"] else 2


def cmd_review(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    cfg = load_config(root)
    mode = ns.mode or cfg["review_permission_mode"]
    tier = ns.tier if ns.tier is not None else cfg["default_tier"]
    model, effort = resolve_tier_model(cfg, tier, ns.model or "", ns.effort or "")
    timeout = ns.timeout if ns.timeout is not None else int(cfg["default_timeout_seconds"])
    prompt = read_text(resolve_in(root, ns.prompt_file)) if ns.prompt_file else (ns.prompt or "")
    bucket = ns.task_id.strip().upper() if ns.task_id else "reviews"
    prefix = root / ".ai" / "runs" / bucket / f"{file_ts()}-review"
    events_p, stderr_p, result_p = Path(f"{prefix}.events.jsonl"), Path(f"{prefix}.stderr.log"), Path(f"{prefix}.md")

    args = ["exec", "review", "--json", "-o", str(result_p), *perm_args("review", mode)]
    if ns.schema:
        args += ["--output-schema", str(resolve_in(root, ns.schema))]
    if ns.base:
        args += ["--base", ns.base]
    elif ns.commit:
        args += ["--commit", ns.commit]
    elif ns.uncommitted or not prompt.strip():
        args.append("--uncommitted")
    if ns.title:
        args += ["--title", ns.title]
    if model:
        args += ["-m", model]
    if effort:
        args += ["-c", f"model_reasoning_effort={json.dumps(effort)}"]
    if ns.skip_git_check or not is_git_repo(root):
        args.append("--skip-git-repo-check")
    stdin_text = None
    if prompt.strip():
        stdin_text = prompt
        args.append("-")

    if ns.dry_run:
        print(f"[DRY RUN] review ({bucket}) | mode={mode} | effort={effort or '<default>'}")
        print(f"  Cmd : codex {' '.join(args)}")
        return 0

    print(f"Running Codex review [{bucket}, mode={mode}, effort={effort or '<cfg>'}]...")
    rc, timed_out, dur = run_codex(args, root, events_p, stderr_p, stdin_text, timeout)
    tid, _ = parse_events_meta(events_p, root)
    print(f"=== Review Done: exit={rc} (timedOut={timed_out}, {dur}s) | thread={tid or '-'} ===")
    print(f"  Report: {rel_posix(root, result_p)}")
    return rc


def cmd_accept(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    task_abs = resolve_in(root, ns.task)
    meta, _, _ = read_card(task_abs)
    tid = str(meta.get("id") or task_abs.stem).upper()
    title = str(meta.get("title") or tid)
    thread_id = str(meta.get("codex_thread_id") or "")
    new_status = "done" if ns.verdict == "pass" else "changes_requested"
    update_card_frontmatter(task_abs, {"status": new_status, "updated_at": iso_now()})

    rev_p = root / ".ai" / "review.md"
    existing = read_text(rev_p).rstrip() if rev_p.is_file() else "# Independent Review Log\n\n---"
    ts = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    label = "PASS" if ns.verdict == "pass" else "CHANGES_REQUESTED"
    entry = [
        f"### [{ts}] {tid} ({title}) — {label}",
        f"- **Owner**: `{meta.get('owner', 'codex')}`" + (f" | **Thread**: `{thread_id}`" if thread_id else ""),
    ]
    if ns.checks:
        entry.append(f"- **Checks**: {ns.checks}")
    if ns.note:
        entry.append(f"- **Note**: {ns.note}")
    write_text(rev_p, f"{existing}\n\n" + "\n".join(entry) + "\n")
    print(f"{tid} -> status={new_status} (logged to .ai/review.md)")
    return 0


def cmd_status(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    cfg = load_config(root)
    rows: list[dict[str, Any]] = []
    for tid, (fpath, meta) in all_cards(root).items():
        rdir = root / ".ai" / "runs" / tid
        last_scope, last_run = "-", "-"
        if rdir.is_dir():
            metas = sorted(rdir.glob("*.meta.json"), reverse=True)
            if metas:
                try:
                    mo = json.loads(read_text(metas[0]))
                    last_run = f"{mo.get('action', 'run')}(exit={mo.get('exit_code', '?')})"
                    sc = mo.get("scope_check")
                    if isinstance(sc, dict) and sc.get("label"):
                        last_scope = str(sc["label"])
                except (OSError, json.JSONDecodeError):
                    last_run = metas[0].name
        ctid = str(meta.get("codex_thread_id") or "")
        rows.append({
            "id": tid,
            "title": str(meta.get("title") or ""),
            "owner": str(meta.get("owner") or "codex"),
            "status": str(meta.get("status") or "todo"),
            "tier": str(meta.get("tier") or cfg["default_tier"] or "-"),
            "mode": str(meta.get("permission_mode") or cfg["default_permission_mode"]),
            "depends_on": meta_list(meta, "depends_on"),
            "resumes": int(meta.get("resume_count") or 0),
            "codex_thread_id": ctid,
            "worktree_path": str(meta.get("worktree_path") or ""),
            "last_run": last_run,
            "last_scope": last_scope,
            "task_file": rel_posix(root, fpath),
            "takeover_cli": f"codex resume {ctid}" if ctid else "",
            "takeover_uri": f"codex://threads/{ctid}" if ctid else "",
        })

    if ns.as_json:
        print(json.dumps({"project": cfg["project_name"], "root": str(root), "tasks": rows}, ensure_ascii=False, indent=2))
        return 0
    if ns.markdown:
        print("| ID | Owner | Status | Tier | Deps | Resumes | Thread | Scope | Title |")
        print("|---|---|---|---|---|---:|---|---|---|")
        for r in rows:
            deps = ",".join(r["depends_on"]) or "-"
            th = f"`{r['codex_thread_id'][:8]}`" if r["codex_thread_id"] else "-"
            print(f"| {r['id']} | {r['owner']} | `{r['status']}` | `{r['tier']}` | {deps} | {r['resumes']} | {th} | {md_cell(r['last_scope'])} | {md_cell(r['title'])} |")
        return 0

    print(f"=== {cfg['project_name']} ({root}) ===")
    print(f"Defaults: mode={cfg['default_permission_mode']}, tier={cfg['default_tier'] or '<cfg>'}, timeout={cfg['default_timeout_seconds']}s, fuse={cfg['max_rework_attempts']}")
    if not rows:
        print("No task cards under .ai/tasks/.")
        return 0
    for r in rows:
        deps = f" deps={','.join(r['depends_on'])}" if r["depends_on"] else ""
        th = f" thread={r['codex_thread_id'][:8]}" if r["codex_thread_id"] else ""
        print(f"  {r['id']} [{r['status']:<17}] owner={r['owner']:<11} tier={r['tier']:<8} r={r['resumes']}{deps}{th} | {r['last_scope']} | {r['title']}")
    bound = [r for r in rows if r["codex_thread_id"]]
    if bound:
        print("\nManual Takeover:")
        for r in bound:
            print(f"  {r['id']}: {r['takeover_cli']}  |  {r['takeover_uri']}")
            if r["worktree_path"]:
                print(f"           worktree: {r['worktree_path']}")
    return 0


def cmd_worktree(ns: argparse.Namespace) -> int:
    root = Path(ns.root).resolve()
    if not is_git_repo(root):
        print("ERROR: Not a Git repository.", file=sys.stderr)
        return 1
    if ns.action == "list":
        print(run_git(root, ["worktree", "list"]).stdout.decode("utf-8", "replace").rstrip())
        for tid, (_, meta) in all_cards(root).items():
            if meta.get("worktree_path"):
                print(f"  {tid} [{meta.get('status')}] -> {meta['worktree_path']}")
        return 0
    if not ns.task:
        print("ERROR: --task is required for diff/cleanup.", file=sys.stderr)
        return 1
    task_abs = resolve_in(root, ns.task)
    meta, _, _ = read_card(task_abs)
    wt_s = str(meta.get("worktree_path") or "").strip()
    if not wt_s:
        print(f"No worktree_path recorded in {rel_posix(root, task_abs)}.")
        return 0
    wt = Path(wt_s).resolve()
    if os.path.normcase(str(wt)) == os.path.normcase(str(root)):
        print("ERROR: Refusing to operate on primary repository root.", file=sys.stderr)
        return 1
    if ns.action == "diff":
        if not wt.is_dir():
            print(f"Worktree directory missing: {wt}", file=sys.stderr)
            return 1
        bh = str(meta.get("base_head") or "")
        wh = git_head(wt)
        if bh and wh and bh != wh:
            print(f"--- Committed diff ({bh[:8]}..{wh[:8]}) ---")
            print(run_git(wt, ["diff", "--stat", bh, wh]).stdout.decode("utf-8", "replace").rstrip())
        print("--- Working tree status ---")
        print(run_git(wt, ["status", "--short"]).stdout.decode("utf-8", "replace").rstrip() or "(clean)")
        return 0
    # cleanup
    args = ["worktree", "remove", *(["--force"] if ns.force else []), str(wt)]
    if wt.is_dir():
        r = run_git(root, args)
        if r.returncode != 0:
            print(r.stderr.decode("utf-8", "replace").strip(), file=sys.stderr)
            return r.returncode
    else:
        run_git(root, ["worktree", "prune"])
    update_card_frontmatter(task_abs, {"worktree_path": "", "updated_at": iso_now()})
    print(f"Cleaned worktree: {wt}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="wf.py", description="agy-codex-workflow v2 orchestrator")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="Initialize or upgrade .ai/ and GEMINI.md/AGENTS.md")
    s.add_argument("--root", default=".")
    s.add_argument("--name", default="")
    s.add_argument("--mode", choices=VALID_MODES, default="open")
    s.add_argument("--update-rules", action="store_true")
    s.add_argument("--update-template", action="store_true")
    s.add_argument("--force", action="store_true")
    s.add_argument("--skip-gitignore", action="store_true")
    s.set_defaults(fn=cmd_init)

    s = sub.add_parser("new", help="Create a scoped task card")
    s.add_argument("--root", default=".")
    s.add_argument("--title", required=True)
    s.add_argument("--owner", choices=VALID_OWNERS, default="codex")
    s.add_argument("--id", default="")
    s.add_argument("--slug", default="")
    s.add_argument("--tier", default=None)
    s.add_argument("--mode", choices=VALID_MODES, default=None)
    s.add_argument("--depends-on", nargs="*", default=[])
    s.add_argument("--allowed", nargs="*", default=None)
    s.add_argument("--forbidden", nargs="*", default=[])
    s.add_argument("--verify", nargs="*", default=None)
    s.add_argument("--goal", default="")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("dispatch", help="Dispatch task card via codex exec")
    s.add_argument("--root", default=".")
    s.add_argument("--task", required=True)
    s.add_argument("--mode", choices=VALID_MODES, default=None)
    s.add_argument("--tier", default=None)
    s.add_argument("--model", default="")
    s.add_argument("--effort", default="")
    s.add_argument("--add-dir", nargs="*", default=[])
    s.add_argument("--image", nargs="*", default=[])
    s.add_argument("--worktree", action=argparse.BooleanOptionalAction, default=None)
    s.add_argument("--skip-git-check", action="store_true")
    s.add_argument("--extra", default="")
    s.add_argument("--timeout", type=int, default=None)
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_dispatch)

    s = sub.add_parser("resume", help="Resume bound Codex thread with review feedback")
    s.add_argument("--root", default=".")
    s.add_argument("--task", required=True)
    s.add_argument("--feedback", default="")
    s.add_argument("--feedback-file", default="")
    s.add_argument("--thread-id", default="")
    s.add_argument("--last", action="store_true")
    s.add_argument("--all-sessions", action="store_true")
    s.add_argument("--mode", choices=VALID_MODES, default=None)
    s.add_argument("--tier", default=None)
    s.add_argument("--model", default="")
    s.add_argument("--effort", default="")
    s.add_argument("--image", nargs="*", default=[])
    s.add_argument("--use-project-root", action="store_true")
    s.add_argument("--skip-git-check", action="store_true")
    s.add_argument("--timeout", type=int, default=None)
    s.add_argument("--ignore-fuse", action="store_true")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_resume)

    s = sub.add_parser("review", help="Run read-only second-opinion codex exec review")
    s.add_argument("--root", default=".")
    s.add_argument("--uncommitted", action="store_true")
    s.add_argument("--base", default="")
    s.add_argument("--commit", default="")
    s.add_argument("--title", default="")
    s.add_argument("--task-id", default="")
    s.add_argument("--prompt", default="")
    s.add_argument("--prompt-file", default="")
    s.add_argument("--mode", choices=VALID_MODES, default=None)
    s.add_argument("--tier", default=None)
    s.add_argument("--model", default="")
    s.add_argument("--effort", default="")
    s.add_argument("--schema", default="")
    s.add_argument("--skip-git-check", action="store_true")
    s.add_argument("--timeout", type=int, default=None)
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_review)

    s = sub.add_parser("accept", help="Record acceptance verdict in .ai/review.md and update card status")
    s.add_argument("--root", default=".")
    s.add_argument("--task", required=True)
    s.add_argument("--verdict", choices=("pass", "reject"), required=True)
    s.add_argument("--note", default="")
    s.add_argument("--checks", default="")
    s.set_defaults(fn=cmd_accept)

    s = sub.add_parser("status", help="Show dynamic task board from .ai/tasks/*.md")
    s.add_argument("--root", default=".")
    s.add_argument("--markdown", action="store_true")
    s.add_argument("--json", dest="as_json", action="store_true")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("worktree", help="List, diff, or remove task-managed Git worktrees")
    s.add_argument("--root", default=".")
    s.add_argument("--action", choices=("list", "diff", "cleanup"), default="list")
    s.add_argument("--task", default="")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_worktree)
    return p


def main(argv: list[str] | None = None) -> int:
    ns = build_parser().parse_args(argv)
    return int(ns.fn(ns))


if __name__ == "__main__":
    sys.exit(main())
