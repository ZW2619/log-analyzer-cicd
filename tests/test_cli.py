"""Tests for the log_analyzer CLI."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from log_analyzer.analyzer import LogFileError
from log_analyzer.cli import run

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_cli_prints_summary_counts(capsys):
    exit_code = run([str(FIXTURES_DIR / "sample.log")])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "INFO: 2" in captured.out
    assert "WARNING: 2" in captured.out
    assert "ERROR: 2" in captured.out


def test_cli_with_json_outputs_valid_json_counts(capsys):
    exit_code = run([str(FIXTURES_DIR / "sample.log"), "--json"])
    captured = capsys.readouterr()

    assert exit_code == 0

    data = json.loads(captured.out)

    assert data == {"INFO": 2, "WARNING": 2, "ERROR": 2}


def test_cli_with_level_filters_output(capsys):
    exit_code = run([str(FIXTURES_DIR / "sample.log"), "--level", "ERROR"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "ERROR 日志详情" in captured.out
    assert "Failed to connect to database" in captured.out
    assert "Disk usage" not in captured.out


def test_cli_on_empty_file_reports_zero_counts(tmp_path, capsys):
    empty_file = tmp_path / "empty.log"
    empty_file.write_text("", encoding="utf-8")

    exit_code = run([str(empty_file)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "INFO: 0" in captured.out
    assert "WARNING: 0" in captured.out
    assert "ERROR: 0" in captured.out


def test_cli_rejects_invalid_level_choice():
    with pytest.raises(SystemExit):
        run([str(FIXTURES_DIR / "sample.log"), "--level", "DEBUG"])


def test_cli_reports_friendly_error_when_file_missing(tmp_path, capsys):
    missing_file = tmp_path / "does_not_exist.log"

    exit_code = run([str(missing_file)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "错误" in captured.err
    assert str(missing_file) in captured.err


def test_cli_reports_friendly_error_when_path_is_directory(tmp_path, capsys):
    exit_code = run([str(tmp_path)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "错误" in captured.err
    assert "目录" in captured.err
    assert "Traceback" not in captured.err


def test_cli_reports_friendly_error_for_invalid_utf8(tmp_path, capsys):
    bad_file = tmp_path / "bad.log"
    bad_file.write_bytes(b"\xff\xfe garbage\n")

    exit_code = run([str(bad_file)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "错误" in captured.err
    assert "UTF-8" in captured.err
    assert "Traceback" not in captured.err


def test_cli_reports_friendly_error_when_permission_denied(
    tmp_path, capsys, monkeypatch
):
    log_file = tmp_path / "secret.log"
    log_file.write_text("INFO fine\n", encoding="utf-8")

    def fake_read_log_file(path):
        raise LogFileError(path, "没有读取权限")

    monkeypatch.setattr("log_analyzer.cli.read_log_file", fake_read_log_file)

    exit_code = run([str(log_file)])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert "错误" in captured.err
    assert "没有读取权限" in captured.err
    assert "Traceback" not in captured.err


def test_module_invocation_prints_summary_counts():
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [sys.executable, "-m", "log_analyzer", str(FIXTURES_DIR / "sample.log")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        check=False,
    )

    assert result.returncode == 0
    assert "INFO: 2" in result.stdout
    assert "WARNING: 2" in result.stdout
    assert "ERROR: 2" in result.stdout
