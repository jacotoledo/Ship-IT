#!/usr/bin/env python3
"""Detect the operating system and the console.

Run this file before scripts/spec.py. Other scripts call apply().
Do not read this file unless a command fails.
"""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Mapping
from pathlib import Path, PureWindowsPath


def os_label(platform_name: str) -> str:
    if platform_name.startswith("linux"):
        return "linux"
    if platform_name == "darwin":
        return "darwin"
    if platform_name in {"win32", "cygwin"}:
        return "windows"
    return platform_name or "unknown"


def shell_name(label: str, environ: Mapping[str, str]) -> str:
    if label == "windows":
        # Path() on Linux does not split a Windows COMSPEC.
        name = PureWindowsPath(environ.get("COMSPEC", "")).name
        return name.lower() or "cmd.exe"
    name = Path(environ.get("SHELL", "")).name
    return name or "sh"


def build_facts(
    *,
    platform_name: str,
    environ: Mapping[str, str],
    executable: str,
    encoding: str,
    is_tty: bool,
    path_sep: str,
    skill_root: Path,
) -> dict[str, str]:
    label = os_label(platform_name)
    return {
        "SHIP_OS": label,
        "SHIP_PYTHON": executable,
        "SHIP_CONSOLE": "tty" if is_tty else "pipe",
        "SHIP_ENCODING": encoding or "utf-8",
        "SHIP_FILE_NEWLINE": "lf",
        "SHIP_CONSOLE_NEWLINE": "crlf" if label == "windows" else "lf",
        "SHIP_PATH_SEP": path_sep,
        "SHIP_SHELL": shell_name(label, environ),
        "SHIP_SKILL_ROOT": str(skill_root),
    }


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def _force_utf8() -> str:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            continue
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    return encoding.lower()


def detect() -> dict[str, str]:
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    return build_facts(
        platform_name=sys.platform,
        environ=os.environ,
        executable=sys.executable,
        encoding=encoding.lower(),
        is_tty=bool(sys.stdout.isatty()),
        path_sep=os.sep,
        skill_root=skill_root(),
    )


def apply() -> dict[str, str]:
    """Set the ship-it variables for this process and use UTF-8 on the console."""
    facts = detect()
    facts["SHIP_ENCODING"] = _force_utf8()
    for key, value in facts.items():
        os.environ[key] = value
    return facts


def main() -> None:
    facts = apply()
    print(json.dumps(facts, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
