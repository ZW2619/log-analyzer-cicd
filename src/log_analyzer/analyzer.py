"""Core log parsing and analysis logic."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

LOG_LEVELS = ("INFO", "WARNING", "ERROR")

_LOG_LINE_RE = re.compile(r"\b(INFO|WARNING|ERROR)\b")


class LogFileNotFoundError(Exception):
    """Raised when the given log file path does not exist."""

    def __init__(self, path: Path):
        self.path = path
        super().__init__(f"日志文件不存在: {path}")


class LogFileError(Exception):
    """Raised when the log file exists but cannot be read as a log file.

    Covers cases such as the path being a directory, the file not being
    valid UTF-8 text, or the file lacking read permissions.
    """

    def __init__(self, path: Path, reason: str):
        self.path = path
        self.reason = reason
        super().__init__(f"无法读取日志文件 {path}: {reason}")


@dataclass(frozen=True)
class LogEntry:
    level: str
    raw_line: str


def parse_log_line(line: str) -> LogEntry | None:
    """Parse a single log line, returning None if it has no recognizable level."""
    match = _LOG_LINE_RE.search(line)
    if match is None:
        return None
    return LogEntry(level=match.group(1), raw_line=line.rstrip("\n"))


def read_log_file(path: Path) -> list[LogEntry]:
    """Read a log file and return all recognizable log entries.

    Lines that don't match a known level are silently skipped.
    """
    if not path.exists():
        raise LogFileNotFoundError(path)
    if not path.is_file():
        raise LogFileError(path, "路径不是一个普通文件（可能是目录）")

    entries: list[LogEntry] = []
    try:
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                entry = parse_log_line(line)
                if entry is not None:
                    entries.append(entry)
    except UnicodeDecodeError as exc:
        raise LogFileError(path, "文件不是有效的 UTF-8 文本") from exc
    except PermissionError as exc:
        raise LogFileError(path, "没有读取权限") from exc
    return entries


def count_by_level(entries: list[LogEntry]) -> dict[str, int]:
    """Count entries per log level, including levels with zero occurrences."""
    counts = {level: 0 for level in LOG_LEVELS}
    for entry in entries:
        counts[entry.level] += 1
    return counts


def filter_by_level(entries: list[LogEntry], level: str) -> list[LogEntry]:
    """Return only the entries matching the given level."""
    return [entry for entry in entries if entry.level == level]
