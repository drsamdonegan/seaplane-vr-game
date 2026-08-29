#!/usr/bin/env python3
"""Fail a gate on high-confidence Unreal/project log defects.

This scanner is intentionally conservative: it catches unambiguous failures and
all Seaplane project warnings/errors. It does not waive the G1 manual review of
engine/plugin warnings introduced by the selected machine and patch.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    file: str
    line: int
    rule: str
    text: str


RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("fatal", re.compile(r"\bfatal error\b|\bcritical error\b", re.IGNORECASE)),
    ("crash", re.compile(
        r"\bunhandled exception\b|\bthe application has crashed\b|"
        r"\bcrash report (?:generated|saved|submitted)\b",
        re.IGNORECASE,
    )),
    ("assert", re.compile(
        r"assertion failed|ensure condition failed|lowlevelfatalerror",
        re.IGNORECASE,
    )),
    ("blueprint", re.compile(
        r"blueprint (?:runtime )?error|compile of .+ failed|"
        r"blueprint compiler.+error",
        re.IGNORECASE,
    )),
    ("automation", re.compile(
        r"automation(?:test| test| controller)?.*(?:failed| error)|"
        r"test completed.+result=failed",
        re.IGNORECASE,
    )),
    ("missing_content", re.compile(
        r"failed to load (?:map|package)|can't find file for asset|"
        r"could not find (?:map|package)|missing package",
        re.IGNORECASE,
    )),
    ("project_warning_or_error", re.compile(
        r"\bLogSeaplane[A-Za-z0-9_]*:\s*(?:Warning|Error):",
        re.IGNORECASE,
    )),
)


def scan_text(
    text: str,
    *,
    file_name: str = "<memory>",
    allow_patterns: Iterable[re.Pattern[str]] = (),
) -> list[Finding]:
    findings: list[Finding] = []
    allows = tuple(allow_patterns)
    for line_number, line in enumerate(text.splitlines(), start=1):
        if any(pattern.search(line) for pattern in allows):
            continue
        for rule, pattern in RULES:
            if pattern.search(line):
                findings.append(Finding(
                    file=file_name,
                    line=line_number,
                    rule=rule,
                    text=line.strip()[:1000],
                ))
                break
    return findings


def scan_files(
    paths: Iterable[Path],
    *,
    allow_patterns: Iterable[re.Pattern[str]] = (),
) -> list[Finding]:
    findings: list[Finding] = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="replace")
        findings.extend(scan_text(
            text,
            file_name=str(path.resolve()),
            allow_patterns=allow_patterns,
        ))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("logs", nargs="+", type=Path)
    parser.add_argument(
        "--allow",
        action="append",
        default=[],
        help="Explicit regular expression for a reviewed line to ignore.",
    )
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()

    missing = [str(path) for path in args.logs if not path.is_file()]
    empty = [str(path) for path in args.logs if path.is_file() and path.stat().st_size == 0]
    if missing or empty:
        report = {
            "result": "INVALID_INPUT",
            "missing": missing,
            "empty": empty,
            "findings": [],
        }
        if args.json_out:
            args.json_out.parent.mkdir(parents=True, exist_ok=True)
            args.json_out.write_text(
                json.dumps(report, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        print(json.dumps(report, indent=2, sort_keys=True))
        return 2

    try:
        allows = tuple(re.compile(value) for value in args.allow)
    except re.error as error:
        parser.error(f"invalid --allow expression: {error}")

    findings = scan_files(args.logs, allow_patterns=allows)
    report = {
        "result": "FAIL" if findings else "PASS",
        "logs": [str(path.resolve()) for path in args.logs],
        "allow_patterns": args.allow,
        "findings": [asdict(finding) for finding in findings],
        "manual_full_warning_review_still_required": True,
    }
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(json.dumps(report, indent=2, sort_keys=True))
    if findings:
        return 1
    print("UNREAL_LOG_HIGH_CONFIDENCE_SCAN_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
