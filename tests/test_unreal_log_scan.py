from __future__ import annotations

import importlib.util
import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "unreal/SeaplaneVR/BuildScripts/ScanUnrealLog.py"
SPEC = importlib.util.spec_from_file_location("seaplane_unreal_log_scan", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class UnrealLogScanTests(unittest.TestCase):
    def test_clean_launch_passes(self) -> None:
        findings = MODULE.scan_text(
            "LogInit: Display: Running engine\n"
            "LogSeaplaneXR: Display: Runtime ready\n"
            "LogExit: Exiting.\n"
        )
        self.assertEqual([], findings)

    def test_project_warning_fails(self) -> None:
        findings = MODULE.scan_text(
            "LogSeaplaneFlight: Warning: non-finite force rejected\n"
        )
        self.assertEqual("project_warning_or_error", findings[0].rule)

    def test_ensure_and_missing_content_fail(self) -> None:
        findings = MODULE.scan_text(
            "Ensure condition failed: Bridge != nullptr\n"
            "LogLinker: Error: Failed to load package /Game/Missing\n"
        )
        self.assertEqual(["assert", "missing_content"], [item.rule for item in findings])

    def test_generic_engine_warning_requires_manual_review_but_does_not_false_fail(self) -> None:
        findings = MODULE.scan_text(
            "LogTemp: Warning: third-party diagnostic chatter\n"
        )
        self.assertEqual([], findings)

    def test_explicit_reviewed_allow_expression_suppresses_a_line(self) -> None:
        findings = MODULE.scan_text(
            "LogSeaplaneXR: Warning: REVIEWED-123 expected synthetic warning\n",
            allow_patterns=(re.compile(r"REVIEWED-123"),),
        )
        self.assertEqual([], findings)


if __name__ == "__main__":
    unittest.main()
