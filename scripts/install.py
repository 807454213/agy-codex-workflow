#!/usr/bin/env python3
"""Install, inspect, or uninstall agy-codex-workflow (defaults to Antigravity-only ~/.gemini/config/skills)."""
from __future__ import annotations

import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

SKILL_NAME = "agy-codex-workflow"
REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE = REPO_ROOT / "skills" / SKILL_NAME
DEFAULT_TARGET_DIR = Path.home() / ".gemini" / "config" / "skills"


def is_reparse_or_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    isj = getattr(os.path, "isjunction", None)
    if isj and isj(path):
        return True
    try:
        st = os.lstat(path)
        return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
    except OSError:
        return False


def path_exists_raw(path: Path) -> bool:
    try:
        os.lstat(path)
        return True
    except OSError:
        return False


def remove_safely(path: Path) -> None:
    if not path_exists_raw(path):
        return
    if is_reparse_or_link(path):
        # Removes ONLY the junction/symlink reparse point; never recurses into SOURCE.
        if path.is_dir():
            os.rmdir(path)
        else:
            path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()


def kind_of(path: Path) -> str:
    if not path_exists_raw(path):
        return "not_installed"
    if is_reparse_or_link(path):
        return "junction_or_symlink"
    return "copied_directory" if path.is_dir() else "file"


def main() -> int:
    p = argparse.ArgumentParser(description=f"Install {SKILL_NAME} skill")
    p.add_argument("--target", default=str(DEFAULT_TARGET_DIR), help="Target skills root (default: ~/.gemini/config/skills)")
    p.add_argument("--mode", choices=("junction", "copy"), default="junction")
    p.add_argument("--status", action="store_true")
    p.add_argument("--uninstall", action="store_true")
    p.add_argument("--force", action="store_true")
    ns = p.parse_args()

    if not (SOURCE / "SKILL.md").is_file():
        print(f"ERROR: Source skill missing at {SOURCE}", file=sys.stderr)
        return 1

    target_dir = Path(ns.target).expanduser().resolve()
    dest = target_dir / SKILL_NAME
    kind = kind_of(dest)

    if ns.status:
        print(f"Skill  : {SKILL_NAME}")
        print(f"Source : {SOURCE}")
        print(f"Target : {dest}")
        print(f"State  : {kind}")
        if kind == "junction_or_symlink":
            try:
                print(f"Points : {os.path.realpath(dest)}")
            except OSError:
                pass
        return 0

    if ns.uninstall:
        if kind == "not_installed":
            print(f"Not installed: {dest}")
            return 0
        remove_safely(dest)
        print(f"Uninstalled ({kind}): {dest}  [source untouched]")
        return 0

    if kind != "not_installed":
        if not ns.force:
            print(f"ERROR: Already exists ({kind}): {dest}. Pass --force or --uninstall.", file=sys.stderr)
            return 1
        remove_safely(dest)

    target_dir.mkdir(parents=True, exist_ok=True)
    if ns.mode == "junction":
        if os.name == "nt":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(dest), str(SOURCE)], check=True, capture_output=True)
        else:
            dest.symlink_to(SOURCE, target_is_directory=True)
        print(f"Installed via junction/symlink: {dest} -> {SOURCE}")
    else:
        shutil.copytree(SOURCE, dest)
        print(f"Installed via copy: {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
