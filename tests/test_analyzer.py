"""Tests for log_analyzer.analyzer core logic."""

from __future__ import annotations

from pathlib import Path

import pytest

from log_analyzer.analyzer import (
    LogFileError,
    LogFileNotFoundError,
    count_by_level,
    filter_by_level,
    parse_log_line,
    read_log_file,
)

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_read_log_file_counts_all_levels():
    entries = read_log_file(FIXTURES_DIR / "sample.log")
    counts = count_by_level(entries)

    assert counts == {"INFO": 2, "WARNING": 2, "ERROR": 2}


def test_filter_by_level_returns_only_matching_entries():
    entries = read_log_file(FIXTURES_DIR / "sample.log")

    error_entries = filter_by_level(entries, "ERROR")

    assert len(error_entries) == 2
    assert all(entry.level == "ERROR" for entry in error_entries)
    assert "Failed to connect to database" in error_entries[0].raw_line


def test_read_log_file_on_empty_file_returns_no_entries(tmp_path):
    empty_file = tmp_path / "empty.log"
    empty_file.write_text("", encoding="utf-8")

    entries = read_log_file(empty_file)
    counts = count_by_level(entries)

    assert entries == []
    assert counts == {"INFO": 0, "WARNING": 0, "ERROR": 0}


def test_read_log_file_skips_invalid_lines(tmp_path):
    log_file = tmp_path / "invalid.log"
    log_file.write_text(
        "this line has no recognizable level\n"
        "2026-08-17 10:00:00 INFO valid line\n"
        "another garbage line ###\n",
        encoding="utf-8",
    )

    entries = read_log_file(log_file)

    assert len(entries) == 1
    assert entries[0].level == "INFO"


def test_parse_log_line_returns_none_for_unrecognized_line():
    assert parse_log_line("no level here at all") is None


def test_read_log_file_raises_friendly_error_when_missing(tmp_path):
    missing_file = tmp_path / "does_not_exist.log"

    with pytest.raises(LogFileNotFoundError) as exc_info:
        read_log_file(missing_file)

    assert str(missing_file) in str(exc_info.value)


def test_read_log_file_raises_error_when_path_is_directory(tmp_path):
    with pytest.raises(LogFileError) as exc_info:
        read_log_file(tmp_path)

    assert "目录" in str(exc_info.value)


def test_read_log_file_raises_error_for_invalid_utf8(tmp_path):
    bad_file = tmp_path / "bad.log"
    bad_file.write_bytes(b"\xff\xfe INFO invalid bytes\n")

    with pytest.raises(LogFileError) as exc_info:
        read_log_file(bad_file)

    assert "UTF-8" in str(exc_info.value)


def test_read_log_file_raises_error_when_permission_denied(tmp_path, monkeypatch):
    log_file = tmp_path / "secret.log"
    log_file.write_text("INFO fine\n", encoding="utf-8")

    def fake_open(self, *args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(Path, "open", fake_open)

    with pytest.raises(LogFileError) as exc_info:
        read_log_file(log_file)

    assert "没有读取权限" in str(exc_info.value)
