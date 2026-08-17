"""Command-line interface for the log analyzer."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from log_analyzer.analyzer import (
    LOG_LEVELS,
    LogFileError,
    LogFileNotFoundError,
    count_by_level,
    filter_by_level,
    read_log_file,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="log-analyzer",
        description="Analyze a log file and report counts per level (INFO/WARNING/ERROR).",
    )
    parser.add_argument("file", type=Path, help="待分析的日志文件路径")
    parser.add_argument(
        "--level",
        choices=LOG_LEVELS,
        help="仅输出指定级别的日志行",
    )
    return parser


def run(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        entries = read_log_file(args.file)
    except (LogFileNotFoundError, LogFileError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    counts = count_by_level(entries)
    print("日志统计:")
    for level in LOG_LEVELS:
        print(f"  {level}: {counts[level]}")

    if args.level:
        print(f"\n{args.level} 日志详情:")
        for entry in filter_by_level(entries, args.level):
            print(f"  {entry.raw_line}")

    return 0


def main() -> None:
    sys.exit(run())


if __name__ == "__main__":
    main()
