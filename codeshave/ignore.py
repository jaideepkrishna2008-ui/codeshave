"""
Gitignore and CodeShave ignore rule matching with zero external dependencies.
"""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import List, Optional, Set, Tuple

DEFAULT_EXCLUDES: Set[str] = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "build",
    "dist",
    "node_modules",
    "target",
    "bin",
    "obj",
    ".next",
    ".nuxt",
    ".output",
    "coverage",
    ".turbo",
}


class IgnoreMatcher:
    """Evaluates default excludes, .gitignore, and .codeshaveignore rules."""

    def __init__(
        self,
        root_dir: Path,
        extra_excludes: Optional[Set[str]] = None,
        use_gitignore: bool = True,
    ):
        self.root_dir = root_dir.resolve()
        self.excludes: Set[str] = set(DEFAULT_EXCLUDES)
        if extra_excludes:
            self.excludes.update(extra_excludes)

        # List of (is_negated, is_dir_only, is_anchored, pattern)
        self.rules: List[Tuple[bool, bool, bool, str]] = []
        if use_gitignore and self.root_dir.is_dir():
            for ignore_name in (".gitignore", ".codeshaveignore"):
                ignore_file = self.root_dir / ignore_name
                if ignore_file.is_file():
                    self._load_rules(ignore_file)

    def _load_rules(self, ignore_file: Path) -> None:
        try:
            lines = ignore_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            return

        for raw in lines:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue

            is_negated = line.startswith("!")
            if is_negated:
                line = line[1:].strip()
            if not line:
                continue

            is_dir_only = line.endswith("/")
            if is_dir_only:
                line = line.rstrip("/")

            is_anchored = line.startswith("/")
            if is_anchored:
                line = line.lstrip("/")

            if line:
                self.rules.append((is_negated, is_dir_only, is_anchored, line))

    @staticmethod
    def _matches_rule(rel_posix: str, parts: Tuple[str, ...], is_dir_only: bool, is_anchored: bool, pat: str) -> bool:
        if pat.startswith("**/"):
            pat = pat[3:]
            is_anchored = False

        if is_dir_only:
            # Matches any parent directory component or path prefix
            if is_anchored:
                return rel_posix == pat or rel_posix.startswith(pat + "/")
            return any(fnmatch.fnmatchcase(part, pat) for part in parts[:-1]) or fnmatch.fnmatchcase(rel_posix, pat)

        if is_anchored or "/" in pat:
            return fnmatch.fnmatchcase(rel_posix, pat) or fnmatch.fnmatchcase(rel_posix, pat + "/*")

        # Basename or any path segment match
        return fnmatch.fnmatchcase(parts[-1], pat) or any(fnmatch.fnmatchcase(p, pat) for p in parts[:-1])

    def is_ignored(self, file_path: Path) -> bool:
        """Returns True if file_path should be excluded."""
        try:
            rel = file_path.resolve().relative_to(self.root_dir)
        except Exception:
            rel = file_path

        parts = rel.parts
        if set(parts).intersection(self.excludes):
            return True

        if not self.rules:
            return False

        rel_posix = rel.as_posix()
        ignored = False
        for is_negated, is_dir_only, is_anchored, pat in self.rules:
            if self._matches_rule(rel_posix, parts, is_dir_only, is_anchored, pat):
                ignored = not is_negated
        return ignored
