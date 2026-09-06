#!/usr/bin/env python3
"""Editor-free positive and negative controls for test_coverage.py."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import os
import re
import shutil
import tempfile
from typing import Any, Callable
import uuid

import test_coverage as coverage


SCRIPT_DIR = Path(__file__).resolve().parent
CANONICAL_MANIFEST = SCRIPT_DIR / "required_tests.json"


def write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def report_for(
    names: list[str],
    report_time: datetime,
    failed: set[str] | None = None,
) -> dict[str, Any]:
    failed = failed or set()
    rows: list[dict[str, Any]] = []
    for name in names:
        is_failed = name in failed
        warnings = 1 if name == "SeaplaneVR.Input.Pass0Replay" and not is_failed else 0
        rows.append(
            {
                "testDisplayName": name.rsplit(".", 1)[-1],
                "fullTestPath": name,
                "state": "Fail" if is_failed else "Success",
                "duration": 0.01,
                "dateTime": report_time.strftime(coverage.REPORT_TIME_FORMAT),
                "entries": [],
                "warnings": warnings,
                "errors": 1 if is_failed else 0,
                "artifacts": [],
            }
        )
    succeeded = sum(
        1 for row in rows if row["state"] == "Success" and row["warnings"] == 0
    )
    succeeded_with_warnings = sum(
        1 for row in rows if row["state"] == "Success" and row["warnings"] > 0
    )
    failed_count = sum(1 for row in rows if row["state"] == "Fail")
    return {
        "devices": [],
        "reportCreatedOn": report_time.strftime(coverage.REPORT_TIME_FORMAT),
        "succeeded": succeeded,
        "succeededWithWarnings": succeeded_with_warnings,
        "failed": failed_count,
        "notRun": 0,
        "inProcess": 0,
        "totalDuration": sum(row["duration"] for row in rows),
        "tests": rows,
    }


def projected_tests(report: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "path": row["fullTestPath"],
            "state": row["state"],
            "warnings": row["warnings"],
            "errors": row["errors"],
        }
        for row in report["tests"]
    ]


class Fixture:
    def __init__(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="seaplane-test-coverage-")
        self.root = Path(self.temporary.name).resolve()
        self.manifest_path = self.root / "scripts/game/required_tests.json"
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(CANONICAL_MANIFEST, self.manifest_path)
        self.manifest = coverage.validate_manifest(coverage.load_json(self.manifest_path))
        self.engine_root = self.root / "fake-engine/Engine"
        self.now = datetime.now(timezone.utc).replace(microsecond=0)
        self.started = self.now - timedelta(seconds=5)
        self.completed = self.now + timedelta(seconds=1)
        self.entries = {
            self.manifest["editor"]["key"]: self.manifest["editor"],
            **{row["key"]: row for row in self.manifest["clients"]},
        }
        self._create_static_inputs()
        self._create_all_evidence()

    def close(self) -> None:
        self.temporary.cleanup()

    def __enter__(self) -> "Fixture":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def game_path(self, relative: str) -> Path:
        return self.root / Path(relative)

    def _create_static_inputs(self) -> None:
        environment = self.root / "scripts/game/env.json"
        write_json(
            environment,
            {
                "ue": str(self.engine_root),
                "proj": str(
                    self.root / "unreal/SeaplaneVR/SeaplaneVR.uproject"
                ),
                "python": "python",
            },
        )
        paths: set[Path] = {self.manifest_path, environment}
        for relative in coverage.BUILD_HARNESS_PATHS.values():
            paths.add(self.root / Path(relative))
        for spec in self.manifest["common_inputs"].values():
            paths.add(
                coverage._resolve_spec(
                    self.root, self.engine_root, spec
                )
            )
        for entry in self.entries.values():
            paths.add(
                coverage._resolve_spec(
                    self.root, self.engine_root, entry["harness"]
                )
            )
            paths.add(
                coverage._resolve_spec(
                    self.root, self.engine_root, entry["editor"]
                )
            )
            if entry["context"] == "editor":
                for source in entry["test_sources"]:
                    paths.add(
                        coverage._resolve_spec(
                            self.root, self.engine_root, source
                        )
                    )
            else:
                paths.add(
                    coverage._resolve_spec(
                        self.root, self.engine_root, entry["test_source"]
                    )
                )
                paths.add(
                    coverage._resolve_spec(
                        self.root, self.engine_root, entry["map_asset"]
                    )
                )
        for path in sorted(paths, key=str):
            if path in {self.manifest_path, environment}:
                continue
            write_text(path, f"fixture input: {path.name}\n")
        for spec in self.manifest["bound_input_roots"]:
            root = coverage._resolve_spec(self.root, self.engine_root, spec)
            extension = spec["extensions"][0]
            write_text(root / f"Fixture{extension}", f"bound fixture for {spec['key']}\n")
            if spec["key"] == "project_content":
                write_text(root / "SeaplaneVR/Input/FixtureInput.uasset", "fixture input asset\n")

        self.build_input_snapshot_path = self.game_path(
            coverage.BUILD_INPUT_SNAPSHOT_PATH
        )
        coverage.write_build_input_snapshot(
            self.root, self.manifest_path, self.build_input_snapshot_path
        )

        receipt_path = coverage._resolve_spec(
            self.root,
            self.engine_root,
            self.manifest["common_inputs"]["editor_build_receipt"],
        )
        write_json(
            receipt_path,
            {
                "TargetName": "SeaplaneVREditor",
                "Platform": "Win64",
                "Configuration": "Development",
                "TargetType": "Editor",
                "IsTestTarget": False,
                "BuildProducts": [
                    {
                        "Path": f"$(ProjectDir)/{relative}",
                        "Type": product_type,
                    }
                    for relative, product_type in (
                        ("Binaries/Win64/UnrealEditor-SeaplaneVR.dll", "DynamicLibrary"),
                        ("Binaries/Win64/UnrealEditor-SeaplaneVROpenXRDiagnostics.dll", "DynamicLibrary"),
                        ("Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll", "DynamicLibrary"),
                        ("Plugins/SeaplaneVRGauntlet/Binaries/Win64/UnrealEditor-SeaplaneVRGauntlet.dll", "DynamicLibrary"),
                        ("Binaries/Win64/UnrealEditor.modules", "RequiredResource"),
                        ("Plugins/SeaplaneVRGauntlet/Binaries/Win64/UnrealEditor.modules", "RequiredResource"),
                    )
                ],
            },
        )
        write_json(
            coverage._resolve_spec(
                self.root,
                self.engine_root,
                self.manifest["common_inputs"]["project_modules_manifest"],
            ),
            {
                "BuildId": "fixture-build-id",
                "Modules": {
                    "SeaplaneVR": "UnrealEditor-SeaplaneVR.dll",
                    "SeaplaneVROpenXRDiagnostics": "UnrealEditor-SeaplaneVROpenXRDiagnostics.dll",
                    "SeaplaneVRTests": "UnrealEditor-SeaplaneVRTests.dll",
                },
            },
        )
        write_json(
            coverage._resolve_spec(
                self.root,
                self.engine_root,
                self.manifest["common_inputs"]["gauntlet_modules_manifest"],
            ),
            {
                "BuildId": "fixture-build-id",
                "Modules": {
                    "SeaplaneVRGauntlet": "UnrealEditor-SeaplaneVRGauntlet.dll",
                },
            },
        )
        # Compiled outputs and the receipt are deliberately newer than their fixture sources.
        for key in (
            "runtime_module",
            "diagnostics_module",
            "gauntlet_module",
            "test_module",
            "editor_build_receipt",
        ):
            path = coverage._resolve_spec(
                self.root, self.engine_root, self.manifest["common_inputs"][key]
            )
            path.touch()
        coverage.write_build_provenance(
            self.root, self.manifest_path, self.build_input_snapshot_path
        )

    def _create_all_evidence(self) -> None:
        editor_names = [name for name, _ in coverage.EDITOR_TESTS]
        self.rewrite_entry("editor", editor_names)
        for expected in coverage.CLIENT_TESTS:
            self.rewrite_entry(expected["key"], [expected["name"]])

    def rewrite_entry(
        self,
        key: str,
        names: list[str],
        failed: set[str] | None = None,
    ) -> None:
        entry = self.entries[key]
        report = report_for(names, self.now, failed)
        report_path = self.game_path(entry["report"])
        log_path = self.game_path(entry["log"])
        stderr_path = self.game_path(entry["stderr_log"])
        write_json(report_path, report)
        write_text(log_path, f"synthetic complete launch for {key}\n")
        write_text(stderr_path, "")
        if "trajectory" in entry:
            write_text(
                self.game_path(entry["trajectory"]),
                "t,speed_mps,alt_m\n0.0,0.0,0.0\n",
            )

        singular, source_paths, bound_input_paths = coverage._required_input_paths(
            self.root, self.engine_root, self.manifest, entry
        )
        inputs: dict[str, Any] = {
            name: coverage.artifact(path) for name, path in singular.items()
        }
        if source_paths:
            inputs["test_sources"] = [
                coverage.artifact(path) for path in source_paths
            ]
        inputs["bound_inputs"] = [
            coverage.artifact(path) for path in bound_input_paths
        ]
        product_pass = all(
            row["state"] == "Success" and row["errors"] == 0
            for row in report["tests"]
        )
        evidence: dict[str, Any] = {
            "schema_version": coverage.EVIDENCE_SCHEMA_VERSION,
            "composite": True,
            "evidence_complete": True,
            "inputs_unchanged": True,
            "result": "PASS" if product_pass else "FAIL",
            "ok": product_pass,
            "attempt": {
                "nonce": str(uuid.uuid4()),
                "started_utc": self.started.isoformat(),
                "completed_utc": self.completed.isoformat(),
                "context": entry["context"],
                "filter": entry["filter"],
                "key": key,
                "map": entry.get("map"),
            },
            "process": {
                "started": True,
                "exit_code": 0,
                "timed_out": False,
                "launch_error": None,
            },
            "inputs": inputs,
            "report": coverage.artifact(report_path),
            "log": coverage.artifact(log_path),
            "stderr_log": coverage.artifact(stderr_path),
            "tests": projected_tests(report),
        }
        if "trajectory" in entry:
            evidence["trajectory"] = coverage.artifact(
                self.game_path(entry["trajectory"])
            )
        write_json(self.game_path(entry["evidence"]), evidence)

    def evidence(self, key: str) -> dict[str, Any]:
        return coverage.load_json(self.game_path(self.entries[key]["evidence"]))

    def write_evidence(self, key: str, value: dict[str, Any]) -> None:
        write_json(self.game_path(self.entries[key]["evidence"]), value)

    def compose(self) -> dict[str, Any]:
        return coverage.compose_coverage(self.root, self.manifest_path)


def assert_case(
    name: str,
    mutate: Callable[[Fixture], None] | None,
    evidence_complete: bool,
    product_result: str,
    error_fragment: str | None = None,
) -> None:
    with Fixture() as fixture:
        if mutate is not None:
            mutate(fixture)
        result = fixture.compose()
        assert result["evidence_complete"] is evidence_complete, result
        assert result["coverage_result"] == (
            "PASS" if evidence_complete else "FAIL"
        ), result
        assert result["product_result"] == product_result, result
        assert len(result["tests"]) == 30, result
        assert sum(row["context"] == "editor" for row in result["tests"]) == 27, result
        assert sum(row["context"] == "client" for row in result["tests"]) == 3, result
        assert {
            "SeaplaneVR.Diagnostics.NullModes.ConfigContract",
            "SeaplaneVR.Diagnostics.NullModes.HashContract",
            "SeaplaneVR.Diagnostics.NullModes.ScopeContract",
        } <= {row["name"] for row in result["tests"] if row["context"] == "editor"}, result
        if error_fragment is not None:
            joined = "\n".join(result["errors"])
            assert error_fragment in joined, joined
    print(f"PASS {name}")


def omit_flight(fixture: Fixture) -> None:
    fixture.game_path(
        fixture.entries["flight_smoke"]["evidence"]
    ).unlink()


def zero_editor_inventory(fixture: Fixture) -> None:
    fixture.rewrite_entry("editor", [])


def partial_editor_inventory(fixture: Fixture) -> None:
    names = [name for name, _ in coverage.EDITOR_TESTS
             if name != "SeaplaneVR.Diagnostics.NullModes.ConfigContract"]
    fixture.rewrite_entry("editor", names)


def replay_as_flight(fixture: Fixture) -> None:
    fixture.rewrite_entry(
        "flight_smoke", ["SeaplaneVR.Input.Pass0Replay"]
    )


def stale_index(fixture: Fixture) -> None:
    report = fixture.game_path(fixture.entries["editor"]["report"])
    with report.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("\n")


def failed_child_launch(fixture: Fixture) -> None:
    value = fixture.evidence("input_pass0_replay")
    value["evidence_complete"] = False
    value["process"] = {
        "started": False,
        "exit_code": None,
        "timed_out": False,
        "launch_error": "synthetic launch failure",
    }
    fixture.write_evidence("input_pass0_replay", value)


def unrelated_green_substitution(fixture: Fixture) -> None:
    names = [name for name, _ in coverage.EDITOR_TESTS][:-1]
    names.extend(
        [
            "SeaplaneVR.Unrelated.GreenOne",
            "SeaplaneVR.Unrelated.GreenTwo",
        ]
    )
    fixture.rewrite_entry("editor", names)


def stale_test_source(fixture: Fixture) -> None:
    source = coverage._resolve_spec(
        fixture.root,
        fixture.engine_root,
        fixture.entries["flight_smoke"]["test_source"],
    )
    with source.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("changed after evidence\n")


def current_failing_flight(fixture: Fixture) -> None:
    fixture.rewrite_entry(
        "flight_smoke",
        ["SeaplaneVR.Flight.Smoke"],
        {"SeaplaneVR.Flight.Smoke"},
    )
    value = fixture.evidence("flight_smoke")
    value["process"]["exit_code"] = 255
    fixture.write_evidence("flight_smoke", value)


def rewrite_flight_report_state(
    fixture: Fixture,
    state: str,
    counters: dict[str, int],
) -> None:
    entry = fixture.entries["flight_smoke"]
    report_path = fixture.game_path(entry["report"])
    report = coverage.load_json(report_path)
    report["tests"][0]["state"] = state
    report["tests"][0]["warnings"] = 0
    report["tests"][0]["errors"] = 1 if state not in {"Success", "Skipped"} else 0
    for key, value in counters.items():
        report[key] = value
    write_json(report_path, report)
    evidence = fixture.evidence("flight_smoke")
    evidence["report"] = coverage.artifact(report_path)
    evidence["tests"] = projected_tests(report)
    product_pass = state == "Success"
    evidence["result"] = "PASS" if product_pass else "FAIL"
    evidence["ok"] = product_pass
    evidence["process"]["exit_code"] = 0 if product_pass else 255
    fixture.write_evidence("flight_smoke", evidence)


def unknown_terminal_state(fixture: Fixture) -> None:
    rewrite_flight_report_state(
        fixture,
        "BogusTerminal",
        {
            "succeeded": 0,
            "succeededWithWarnings": 0,
            "failed": 1,
            "notRun": 0,
            "inProcess": 0,
        },
    )


def skipped_flight(fixture: Fixture) -> None:
    # UE deliberately includes Skipped in none of the five summary buckets.
    rewrite_flight_report_state(
        fixture,
        "Skipped",
        {
            "succeeded": 0,
            "succeededWithWarnings": 0,
            "failed": 0,
            "notRun": 0,
            "inProcess": 0,
        },
    )


def forged_in_process_counter(fixture: Fixture) -> None:
    entry = fixture.entries["flight_smoke"]
    report_path = fixture.game_path(entry["report"])
    report = coverage.load_json(report_path)
    report["succeeded"] = 0
    report["inProcess"] = 1
    write_json(report_path, report)
    evidence = fixture.evidence("flight_smoke")
    evidence["report"] = coverage.artifact(report_path)
    fixture.write_evidence("flight_smoke", evidence)


def assert_build_input_mutation_rejected() -> None:
    with Fixture() as fixture:
        coverage.write_build_input_snapshot(
            fixture.root,
            fixture.manifest_path,
            fixture.build_input_snapshot_path,
        )
        source = bound_root(fixture, "runtime_source") / "Fixture.h"
        original_times = (source.stat().st_atime_ns, source.stat().st_mtime_ns)
        with source.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write("changed after compiler consumed the old bytes\n")
        os.utime(source, ns=original_times)
        try:
            coverage.write_build_provenance(
                fixture.root,
                fixture.manifest_path,
                fixture.build_input_snapshot_path,
            )
        except coverage.CoverageConfigError as exc:
            assert "prebuild_snapshot.inputs.source_inventory[Fixture.h] sha256 is stale" in str(exc), exc
        else:
            raise AssertionError("post-build writer accepted mutated build input")
        stamp_path = coverage._resolve_spec(
            fixture.root,
            fixture.engine_root,
            fixture.manifest["common_inputs"]["build_provenance"],
        )
        assert not stamp_path.exists(), "failed stamp attempt left trusted provenance behind"


def bound_root(fixture: Fixture, key: str) -> Path:
    spec = next(row for row in fixture.manifest["bound_input_roots"] if row["key"] == key)
    return coverage._resolve_spec(fixture.root, fixture.engine_root, spec)


def changed_runtime_source(fixture: Fixture) -> None:
    source = bound_root(fixture, "runtime_source") / "Fixture.h"
    with source.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("changed runtime source after evidence\n")


def changed_config(fixture: Fixture) -> None:
    config = bound_root(fixture, "project_config") / "Fixture.ini"
    with config.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("changed config after evidence\n")


def changed_input_asset(fixture: Fixture) -> None:
    asset = bound_root(fixture, "project_content") / "SeaplaneVR/Input/FixtureInput.uasset"
    with asset.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("changed input asset after evidence\n")


def changed_map_asset(fixture: Fixture) -> None:
    map_path = fixture.game_path(
        "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_FlightTest.umap"
    )
    with map_path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("changed map after evidence\n")


def stale_compiled_runtime(fixture: Fixture) -> None:
    source = bound_root(fixture, "runtime_source") / "Fixture.h"
    original_times = (source.stat().st_atime_ns, source.stat().st_mtime_ns)
    with source.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write("source changed before launch snapshot\n")
    # Reproduce a backup/restore tool that changes bytes while preserving the old timestamp.
    os.utime(source, ns=original_times)
    fixture._create_all_evidence()


def new_bound_file(fixture: Fixture) -> None:
    write_text(bound_root(fixture, "runtime_source") / "AddedAfterEvidence.cpp", "new source\n")


def mutation_during_run_flag(fixture: Fixture) -> None:
    value = fixture.evidence("editor")
    value["inputs_unchanged"] = False
    fixture.write_evidence("editor", value)


def unexpected_artifact_field(fixture: Fixture) -> None:
    value = fixture.evidence("editor")
    value["inputs"]["runtime_module"]["mtime_utc"] = fixture.now.isoformat()
    fixture.write_evidence("editor", value)


def failed_flight_without_trajectory(fixture: Fixture) -> None:
    current_failing_flight(fixture)
    path = fixture.game_path(fixture.entries["flight_smoke"]["trajectory"])
    path.unlink()
    value = fixture.evidence("flight_smoke")
    value["trajectory"] = None
    fixture.write_evidence("flight_smoke", value)


def assert_host_inventories(overrides: dict[str, str] | None = None) -> None:
    """Keep independent PowerShell preflights aligned with the canonical exact identities."""
    editor_names = tuple(name for name, _ in coverage.EDITOR_TESTS)
    all_names = editor_names + tuple(row["name"] for row in coverage.CLIENT_TESTS)
    texts = {}
    for filename, variable, expected in (
        ("run_test_coverage.ps1", "expectedEditorTests", editor_names),
        ("run_editor_tests.ps1", "expectedTests", editor_names),
        ("run_gates.ps1", "expectedTests", all_names),
    ):
        text = (overrides or {}).get(filename, (SCRIPT_DIR / filename).read_text(encoding="utf-8-sig"))
        texts[filename] = text
        block = re.search(r"\$" + variable + r"\s*=\s*@\((.*?)\r?\n\)", text, re.S)
        assert block, f"{filename}: missing exact inventory array"
        assert tuple(re.findall(r'"(SeaplaneVR\.[^"\r\n]+)"', block[1])) == expected, filename
    counts = dict(re.findall(r"@\(\$manifest\.(editor\.tests|clients)\)\.Count\s+-ne\s+(\d+)", texts["run_test_coverage.ps1"]))
    assert counts == {"editor.tests": "27", "clients": "3"}, counts
    assert re.search(r"\$coverageArtifact\.required_test_count\s+-ne\s+30\b", texts["run_gates.ps1"])
    assert re.search(r"\$coverageArtifact\.separate_required_current_client_campaigns\s+-ne\s+5\b", texts["run_gates.ps1"])
    source_block = re.search(r"\$editorSources\s*=\s*@\((.*?)\r?\n\)", texts["run_editor_tests.ps1"], re.S)
    assert source_block, "editor launcher source inventory is missing"
    source_paths = re.findall(r'Join-Path \$gameRoot "([^"]+)"', source_block[1])
    assert sorted(source_paths) == sorted(coverage.EDITOR_SOURCE_PATHS.values()), "editor launcher source inventory differs"


def main() -> int:
    assert_host_inventories()
    old_preflight = (SCRIPT_DIR / "run_test_coverage.ps1").read_text(encoding="utf-8-sig").replace(
        "@($manifest.editor.tests).Count -ne 27", "@($manifest.editor.tests).Count -ne 7")
    try:
        assert_host_inventories({"run_test_coverage.ps1": old_preflight})
    except AssertionError:
        pass
    else:
        raise AssertionError("obsolete seven-editor launcher preflight was accepted")
    editor_launcher = (SCRIPT_DIR / "run_editor_tests.ps1").read_text(encoding="utf-8-sig")
    missing_recovery = '\n'.join(line for line in editor_launcher.splitlines() if 'SeaplaneRecoveryTest.cpp' not in line)
    try:
        assert_host_inventories({"run_editor_tests.ps1": missing_recovery})
    except AssertionError:
        pass
    else:
        raise AssertionError("missing recovery source binding was accepted")
    print("PASS host identities/source inventories and obsolete-count/missing-recovery rejection")
    cases = [
        ("complete all-pass inventory", None, True, "PASS", None),
        (
            "complete evidence preserves failing flight",
            current_failing_flight,
            True,
            "FAIL",
            None,
        ),
        (
            "unknown automation state cannot masquerade as terminal failure",
            unknown_terminal_state,
            False,
            "UNVERIFIED",
            "state is not a recognized Unreal automation state: 'BogusTerminal'",
        ),
        (
            "skipped test is not executed coverage",
            skipped_flight,
            False,
            "UNVERIFIED",
            "report contains non-complete automation states: ['Skipped']",
        ),
        (
            "forged inProcess summary counter is rejected",
            forged_in_process_counter,
            False,
            "UNVERIFIED",
            "report is incomplete (notRun/inProcess is nonzero)",
        ),
        (
            "omitted Flight.Smoke evidence",
            omit_flight,
            False,
            "UNVERIFIED",
            "flight_smoke: evidence composite is missing",
        ),
        (
            "zero editor tests",
            zero_editor_inventory,
            False,
            "UNVERIFIED",
            "report test identity inventory is not exact",
        ),
        (
            "partial editor inventory",
            partial_editor_inventory,
            False,
            "UNVERIFIED",
            "report test identity inventory is not exact",
        ),
        (
            "replay cannot stand in for flight",
            replay_as_flight,
            False,
            "UNVERIFIED",
            "unexpected=['SeaplaneVR.Input.Pass0Replay']",
        ),
        (
            "stale report index",
            stale_index,
            False,
            "UNVERIFIED",
            "report sha256 is stale",
        ),
        (
            "failed child launch",
            failed_child_launch,
            False,
            "UNVERIFIED",
            "child process did not start",
        ),
        (
            "unrelated green tests do not fill a gap",
            unrelated_green_substitution,
            False,
            "UNVERIFIED",
            "SeaplaneVR.Unrelated.GreenOne",
        ),
        (
            "changed current test source",
            stale_test_source,
            False,
            "UNVERIFIED",
            "inputs.test_source sha256 is stale",
        ),
        (
            "changed bound runtime source",
            changed_runtime_source,
            False,
            "UNVERIFIED",
            "inputs.bound_inputs[Fixture.h] sha256 is stale",
        ),
        (
            "changed bound config",
            changed_config,
            False,
            "UNVERIFIED",
            "inputs.bound_inputs[Fixture.ini] sha256 is stale",
        ),
        (
            "changed bound input asset",
            changed_input_asset,
            False,
            "UNVERIFIED",
            "inputs.bound_inputs[FixtureInput.uasset] sha256 is stale",
        ),
        (
            "changed bound map asset",
            changed_map_asset,
            False,
            "UNVERIFIED",
            "inputs.bound_inputs[L_FlightTest.umap] sha256 is stale",
        ),
        (
            "preserved source mtime cannot bypass build provenance",
            stale_compiled_runtime,
            False,
            "UNVERIFIED",
            "build provenance: build_provenance.inputs.source_inventory[Fixture.h] sha256 is stale",
        ),
        (
            "new bound file invalidates old evidence",
            new_bound_file,
            False,
            "UNVERIFIED",
            "inputs.bound_inputs path inventory is not exact",
        ),
        (
            "mutation during launch is explicit",
            mutation_during_run_flag,
            False,
            "UNVERIFIED",
            "evidence.inputs_unchanged must be Boolean true",
        ),
        (
            "artifact row schema rejects producer drift",
            unexpected_artifact_field,
            False,
            "UNVERIFIED",
            "inputs.runtime_module fields are not exact",
        ),
        (
            "terminal failing flight may omit trajectory",
            failed_flight_without_trajectory,
            True,
            "FAIL",
            None,
        ),
    ]
    failures: list[str] = []
    try:
        assert_build_input_mutation_rejected()
        print("PASS build mutation between snapshot and stamp is rejected")
    except Exception as exc:
        failures.append(f"build mutation between snapshot and stamp is rejected: {exc}")
        print(f"FAIL build mutation between snapshot and stamp is rejected: {exc}")
    for name, mutate, evidence_complete, product_result, fragment in cases:
        try:
            assert_case(
                name,
                mutate,
                evidence_complete,
                product_result,
                fragment,
            )
        except Exception as exc:
            failures.append(f"{name}: {exc}")
            print(f"FAIL {name}: {exc}")
    if failures:
        print(
            f"TEST_COVERAGE_SELFTEST FAIL "
            f"{len(cases) + 1 - len(failures)}/{len(cases) + 1}"
        )
        return 1
    print(f"TEST_COVERAGE_SELFTEST PASS {len(cases) + 1}/{len(cases) + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
