"""File-path validation and formatting utilities."""

from __future__ import annotations

import os


def validate_file_path(path: str) -> str | None:
    """Return an error message if *path* is not a readable file, else ``None``."""
    if not path:
        return "No file path provided."
    if not os.path.exists(path):
        return f"File not found: {os.path.basename(path)}"
    if not os.path.isfile(path):
        return "Selected path is a directory, not a file."
    if not os.access(path, os.R_OK):
        return "Permission denied: cannot read the file."
    return None


def validate_path(path: str) -> str | None:
    """Return an error if *path* is not a readable file or directory."""
    if not path:
        return "No path provided."
    if not os.path.exists(path):
        return f"Path not found: {os.path.basename(path)}"
    if os.path.isfile(path) and not os.access(path, os.R_OK):
        return "Permission denied: cannot read the file."
    return None


def collect_files(path: str) -> list[str]:
    """Return a flat list of all files under *path* (recursive).

    If *path* is a single file, return ``[path]``.
    Hidden files (starting with '.') are skipped.
    """
    if os.path.isfile(path):
        return [path]
    results: list[str] = []
    for root, _dirs, files in os.walk(path):
        for fname in sorted(files):
            if fname.startswith("."):
                continue
            full = os.path.join(root, fname)
            if os.access(full, os.R_OK):
                results.append(full)
    return results


def format_file_size(size_bytes: int) -> str:
    """Return a human-readable file-size string (e.g. ``'12.3 MB'``)."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024  # type: ignore[assignment]
    return f"{size_bytes:.1f} PB"
