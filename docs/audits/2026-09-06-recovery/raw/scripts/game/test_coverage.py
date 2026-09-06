#!/usr/bin/env python3
"""Compose fail-closed, identity-based Unreal automation coverage evidence.

The Unreal reports say whether tests passed.  The schema-3 launcher composites say
whether each report was produced by the requested editor/client invocation and is
still bound to the current harness, project, binaries, source, and map.  This tool
checks both layers and deliberately keeps these two questions separate. The five
additional required current client campaigns are reported separately by run_gates;
this automated composite is not complete Journey or 35-test coverage:

* ``evidence_complete`` / ``coverage_result``: did the 30 automated named tests run in the
  required context with current, exact evidence?
* ``product_result``: did those tests pass?  A current failing Flight.Smoke report
  is complete coverage and a truthful product failure.

Exit code 0 means coverage evidence is complete, even when ``product_result`` is
FAIL.  Exit code 1 means coverage is incomplete/stale.  Configuration errors use
exit code 2.  The aggregate is written on both PASS and FAIL so the gate runner can
print every named result.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from typing import Any, Iterable
import uuid


EVIDENCE_SCHEMA_VERSION = 3
MANIFEST_SCHEMA_VERSION = 1
SUITE_NAME = "SeaplaneVR.P1.A1.RequiredAutomation"
BUILD_PROVENANCE_SCHEMA_VERSION = 1
BUILD_INPUT_SNAPSHOT_SCHEMA_VERSION = 1
BUILD_INPUT_SNAPSHOT_PATH = "gates/test_build_inputs.pending.json"

UE_AUTOMATION_STATES = frozenset({"NotRun", "InProcess", "Fail", "Success", "Skipped"})
COVERAGE_COMPLETE_AUTOMATION_STATES = frozenset({"Fail", "Success"})

BUILD_HARNESS_PATHS = {
    "build_harness": "unreal/SeaplaneVR/BuildScripts/BuildEditor.ps1",
    "build_common": "unreal/SeaplaneVR/BuildScripts/Common.ps1",
    "engine_api_audit": "unreal/SeaplaneVR/BuildScripts/AuditEngineAPI.ps1",
}

BUILD_PRODUCT_KEYS = (
    "runtime_module",
    "diagnostics_module",
    "gauntlet_module",
    "test_module",
    "project_modules_manifest",
    "gauntlet_modules_manifest",
    "editor_build_receipt",
)

BUILD_SOURCE_GROUP_KEYS = (
    "runtime_source",
    "diagnostics_source",
    "test_source",
    "gauntlet_source",
)

EDITOR_TESTS: tuple[tuple[str, str], ...] = (
    ("SeaplaneVR.Audit.UsedMaterialsBridge", "audit"),
    ("SeaplaneVR.Content.RequiredMaps", "scaffold"),
    ("SeaplaneVR.Diagnostics.NullModes.ConfigContract", "null_modes"),
    ("SeaplaneVR.Diagnostics.NullModes.HashContract", "null_modes"),
    ("SeaplaneVR.Diagnostics.NullModes.ScopeContract", "null_modes"),
    ("SeaplaneVR.Input.Pass0Contract", "input"),
    ("SeaplaneVR.Journey.AnalogReleaseContract", "journey_seat"),
    ("SeaplaneVR.Journey.GangwayMath", "journey_gangway"),
    ("SeaplaneVR.Journey.MooringBinding", "journey_binding"),
    ("SeaplaneVR.Journey.MooringPolicy", "journey_mooring"),
    ("SeaplaneVR.Journey.PresentationMath", "journey_presentation"),
    ("SeaplaneVR.Journey.RecoveryCollision", "journey_recovery"),
    ("SeaplaneVR.Journey.SeatTransformContract", "journey_seat"),
    ("SeaplaneVR.Journey.TeleportCollision", "journey_teleport"),
    ("SeaplaneVR.Journey.TeleportTracking", "journey_teleport"),
    ("SeaplaneVR.Physics.AdapterExecution", "physics_adapter"),
    ("SeaplaneVR.Physics.CommandBridge.Epoch", "physics_bridge"),
    ("SeaplaneVR.Physics.CommandBridge.Queue", "physics_bridge"),
    ("SeaplaneVR.Physics.CommandBridge.ResetBarrier", "physics_bridge"),
    ("SeaplaneVR.Physics.CommandBridge.Retirement", "physics_bridge"),
    ("SeaplaneVR.Physics.CommandBridge.Validity", "physics_bridge"),
    ("SeaplaneVR.Physics.FlightComponent", "physics_flight"),
    ("SeaplaneVR.Physics.TorqueComImpulse", "physics_adapter"),
    ("SeaplaneVR.Smoke.ModuleLoad", "scaffold"),
    ("SeaplaneVR.Smoke.RendererBaseline", "scaffold"),
    ("SeaplaneVR.Smoke.XRPluginPolicy", "scaffold"),
    ("SeaplaneVR.Water.FlatProvider", "water"),
)

EDITOR_SOURCE_PATHS = {
    "audit": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Audit/SeaplaneAuditLibrary.cpp",
    "input": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Input/InputContractTest.cpp",
    "journey_binding": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneMooringBindingTest.cpp",
    "journey_gangway": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneGangwayMathTest.cpp",
    "journey_mooring": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneMooringPolicyTest.cpp",
    "journey_presentation": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplanePresentationMathTest.cpp",
    "journey_recovery": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneRecoveryTest.cpp",
    "journey_seat": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneSeatMathTest.cpp",
    "journey_teleport": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Journey/SeaplaneTeleportTest.cpp",
    "null_modes": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Diagnostics/NullModeTest.cpp",
    "physics_adapter": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneChaosAdapterSpikeTest.cpp",
    "physics_bridge": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneCommandBridgeTest.cpp",
    "physics_flight": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneFlightRuntimeTest.cpp",
    "scaffold": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/SeaplaneVRTests.cpp",
    "water": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Water/WaterProviderTest.cpp",
}

CLIENT_TESTS: tuple[dict[str, str], ...] = (
    {
        "key": "flight_smoke",
        "name": "SeaplaneVR.Flight.Smoke",
        "source": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Flight/FlightSmokeTest.cpp",
        "evidence": "gates/client_tests/flight_smoke.json",
        "report": "unreal/SeaplaneVR/Saved/AutomationReports/client_tests/flight_smoke/index.json",
        "log": "scripts/game/logs/client_tests/flight_smoke.stdout.log",
        "stderr_log": "scripts/game/logs/client_tests/flight_smoke.stderr.log",
        "trajectory": "gates/client_tests/flight_smoke.trajectory.csv",
    },
    {
        "key": "input_pass0_replay",
        "name": "SeaplaneVR.Input.Pass0Replay",
        "source": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Input/InputContractTest.cpp",
        "evidence": "gates/client_tests/input_pass0_replay.json",
        "report": "unreal/SeaplaneVR/Saved/AutomationReports/client_tests/input_pass0_replay/index.json",
        "log": "scripts/game/logs/client_tests/input_pass0_replay.stdout.log",
        "stderr_log": "scripts/game/logs/client_tests/input_pass0_replay.stderr.log",
    },
    {
        "key": "smoke_chaos_lifetime",
        "name": "SeaplaneVR.Smoke.ChaosLifetime",
        "source": "unreal/SeaplaneVR/Source/SeaplaneVRTests/Private/Physics/SeaplaneChaosRegressionTest.cpp",
        "evidence": "gates/client_tests/smoke_chaos_lifetime.json",
        "report": "unreal/SeaplaneVR/Saved/AutomationReports/client_tests/smoke_chaos_lifetime/index.json",
        "log": "scripts/game/logs/client_tests/smoke_chaos_lifetime.stdout.log",
        "stderr_log": "scripts/game/logs/client_tests/smoke_chaos_lifetime.stderr.log",
    },
)

EDITOR_PATHS = {
    "evidence": "gates/editor_tests/editor.json",
    "report": "unreal/SeaplaneVR/Saved/AutomationReports/editor_tests/editor/index.json",
    "log": "scripts/game/logs/editor_tests/editor.stdout.log",
    "stderr_log": "scripts/game/logs/editor_tests/editor.stderr.log",
}

COMMON_INPUT_PATHS = {
    "required_tests": ("game", "scripts/game/required_tests.json"),
    "environment": ("game", "scripts/game/env.json"),
    "snapshot_harness": ("game", "scripts/game/test_evidence_common.ps1"),
    "build_provenance": ("game", "gates/test_build_provenance.json"),
    "project": ("game", "unreal/SeaplaneVR/SeaplaneVR.uproject"),
    "runtime_module": (
        "game",
        "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVR.dll",
    ),
    "diagnostics_module": (
        "game",
        "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVROpenXRDiagnostics.dll",
    ),
    "gauntlet_module": (
        "game",
        "unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Binaries/Win64/UnrealEditor-SeaplaneVRGauntlet.dll",
    ),
    "gauntlet_descriptor": (
        "game",
        "unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/SeaplaneVRGauntlet.uplugin",
    ),
    "project_modules_manifest": (
        "game",
        "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor.modules",
    ),
    "gauntlet_modules_manifest": (
        "game",
        "unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Binaries/Win64/UnrealEditor.modules",
    ),
    "test_module": (
        "game",
        "unreal/SeaplaneVR/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll",
    ),
    "game_target_source": (
        "game",
        "unreal/SeaplaneVR/Source/SeaplaneVR.Target.cs",
    ),
    "editor_target_source": (
        "game",
        "unreal/SeaplaneVR/Source/SeaplaneVREditor.Target.cs",
    ),
    "editor_build_receipt": (
        "game",
        "unreal/SeaplaneVR/Binaries/Win64/SeaplaneVREditor.target",
    ),
}

BOUND_INPUT_ROOTS: tuple[dict[str, Any], ...] = (
    {
        "key": "runtime_source",
        "root": "game",
        "path": "unreal/SeaplaneVR/Source/SeaplaneVR",
        "extensions": (".h", ".cpp", ".cs"),
    },
    {
        "key": "diagnostics_source",
        "root": "game",
        "path": "unreal/SeaplaneVR/Source/SeaplaneVROpenXRDiagnostics",
        "extensions": (".h", ".cpp", ".cs"),
    },
    {
        "key": "test_source",
        "root": "game",
        "path": "unreal/SeaplaneVR/Source/SeaplaneVRTests",
        "extensions": (".h", ".cpp", ".cs"),
    },
    {
        "key": "project_config",
        "root": "game",
        "path": "unreal/SeaplaneVR/Config",
        "extensions": (".ini",),
    },
    {
        "key": "gauntlet_source",
        "root": "game",
        "path": "unreal/SeaplaneVR/Plugins/SeaplaneVRGauntlet/Source/SeaplaneVRGauntlet",
        "extensions": (".h", ".cpp", ".cs"),
    },
    {
        "key": "project_content",
        "root": "game",
        "path": "unreal/SeaplaneVR/Content",
        "extensions": (".uasset", ".umap"),
    },
)

SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
REPORT_TIME_FORMAT = "%Y.%m.%d-%H.%M.%S"


class CoverageConfigError(ValueError):
    """The versioned required-test manifest is malformed or weakened."""


def _json_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise CoverageConfigError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8-sig") as stream:
            return json.load(stream, object_pairs_hook=_json_no_duplicates)
    except CoverageConfigError:
        raise
    except Exception as exc:
        raise CoverageConfigError(f"cannot read JSON {path}: {exc}") from exc


def _is_int(value: Any) -> bool:
    return type(value) is int


def _normal_relative(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise CoverageConfigError(f"{label} must be a non-empty relative path")
    normalized = value.replace("\\", "/")
    candidate = Path(normalized)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise CoverageConfigError(f"{label} escapes its declared root: {value}")
    return candidate.as_posix()


def _validate_path_spec(
    spec: Any,
    label: str,
    expected_root: str | None = None,
    expected_path: str | None = None,
) -> None:
    if not isinstance(spec, dict):
        raise CoverageConfigError(f"{label} must be a path object")
    root = spec.get("root")
    if root not in {"game", "engine"}:
        raise CoverageConfigError(f"{label}.root must be game or engine")
    path = _normal_relative(spec.get("path"), f"{label}.path")
    if expected_root is not None and root != expected_root:
        raise CoverageConfigError(
            f"{label}.root is {root!r}, expected {expected_root!r}"
        )
    if expected_path is not None and path != expected_path:
        raise CoverageConfigError(
            f"{label}.path is {path!r}, expected {expected_path!r}"
        )


def validate_manifest(manifest: Any) -> dict[str, Any]:
    if not isinstance(manifest, dict):
        raise CoverageConfigError("required-tests manifest must be an object")
    if not _is_int(manifest.get("schema_version")) or manifest["schema_version"] != MANIFEST_SCHEMA_VERSION:
        raise CoverageConfigError("required-tests schema_version must be integer 1")
    if not _is_int(manifest.get("evidence_schema_version")) or manifest["evidence_schema_version"] != EVIDENCE_SCHEMA_VERSION:
        raise CoverageConfigError("required-tests evidence_schema_version must be integer 3")
    if manifest.get("suite") != SUITE_NAME:
        raise CoverageConfigError(f"required-tests suite must be {SUITE_NAME}")
    tolerance = manifest.get("freshness_tolerance_seconds")
    if isinstance(tolerance, bool) or not isinstance(tolerance, (int, float)) or not (0 <= tolerance <= 5):
        raise CoverageConfigError("freshness_tolerance_seconds must be between 0 and 5")

    common = manifest.get("common_inputs")
    if not isinstance(common, dict) or set(common) != set(COMMON_INPUT_PATHS):
        raise CoverageConfigError(
            "common_inputs must contain exactly: "
            + ", ".join(sorted(COMMON_INPUT_PATHS))
        )
    for key, (root, path) in COMMON_INPUT_PATHS.items():
        _validate_path_spec(common[key], f"common_inputs.{key}", root, path)

    bound_roots = manifest.get("bound_input_roots")
    if not isinstance(bound_roots, list) or len(bound_roots) != len(BOUND_INPUT_ROOTS):
        raise CoverageConfigError("bound_input_roots must contain exactly six entries")
    for index, (actual, expected) in enumerate(zip(bound_roots, BOUND_INPUT_ROOTS)):
        label = f"bound_input_roots[{index}]"
        if not isinstance(actual, dict) or set(actual) != {"key", "root", "path", "extensions"}:
            raise CoverageConfigError(f"{label} fields are not exact")
        if actual.get("key") != expected["key"]:
            raise CoverageConfigError(
                f"{label}.key is {actual.get('key')!r}, expected {expected['key']!r}"
            )
        _validate_path_spec(actual, label, expected["root"], expected["path"])
        extensions = actual.get("extensions")
        if not isinstance(extensions, list) or tuple(extensions) != expected["extensions"]:
            raise CoverageConfigError(
                f"{label}.extensions is {extensions!r}, expected {list(expected['extensions'])!r}"
            )

    editor = manifest.get("editor")
    if not isinstance(editor, dict):
        raise CoverageConfigError("editor entry is missing")
    expected_editor_scalars = {
        "key": "editor",
        "context": "editor",
        "filter": "SeaplaneVR",
        "map": None,
        "allow_unexpected_tests": False,
        **EDITOR_PATHS,
    }
    for key, expected in expected_editor_scalars.items():
        actual = editor.get(key)
        if key in EDITOR_PATHS:
            actual = _normal_relative(actual, f"editor.{key}")
        if actual != expected:
            raise CoverageConfigError(
                f"editor.{key} is {actual!r}, expected {expected!r}"
            )
    _validate_path_spec(
        editor.get("harness"),
        "editor.harness",
        "game",
        "scripts/game/run_editor_tests.ps1",
    )
    _validate_path_spec(
        editor.get("editor"),
        "editor.editor",
        "engine",
        "Binaries/Win64/UnrealEditor-Cmd.exe",
    )

    sources = editor.get("test_sources")
    if not isinstance(sources, list) or len(sources) != len(EDITOR_SOURCE_PATHS):
        raise CoverageConfigError(
            f"editor.test_sources must contain exactly {len(EDITOR_SOURCE_PATHS)} entries"
        )
    source_by_key: dict[str, dict[str, Any]] = {}
    for index, source in enumerate(sources):
        if not isinstance(source, dict) or not isinstance(source.get("key"), str):
            raise CoverageConfigError(f"editor.test_sources[{index}] has no key")
        key = source["key"]
        if key in source_by_key:
            raise CoverageConfigError(f"duplicate editor source key: {key}")
        source_by_key[key] = source
    if set(source_by_key) != set(EDITOR_SOURCE_PATHS):
        raise CoverageConfigError("editor source-key inventory is not exact")
    for key, path in EDITOR_SOURCE_PATHS.items():
        _validate_path_spec(source_by_key[key], f"editor.test_sources.{key}", "game", path)

    tests = editor.get("tests")
    if not isinstance(tests, list):
        raise CoverageConfigError("editor.tests must be an array")
    actual_editor_tests = tuple(
        (row.get("name"), row.get("source_key")) if isinstance(row, dict) else (None, None)
        for row in tests
    )
    if actual_editor_tests != EDITOR_TESTS:
        raise CoverageConfigError("editor test identity/source inventory is not exact")

    clients = manifest.get("clients")
    if not isinstance(clients, list) or len(clients) != len(CLIENT_TESTS):
        raise CoverageConfigError("clients must contain exactly three entries")
    client_by_key: dict[str, dict[str, Any]] = {}
    for index, client in enumerate(clients):
        if not isinstance(client, dict) or not isinstance(client.get("key"), str):
            raise CoverageConfigError(f"clients[{index}] has no key")
        key = client["key"]
        if key in client_by_key:
            raise CoverageConfigError(f"duplicate client key: {key}")
        client_by_key[key] = client
    if set(client_by_key) != {row["key"] for row in CLIENT_TESTS}:
        raise CoverageConfigError("client-key inventory is not exact")

    for expected in CLIENT_TESTS:
        client = client_by_key[expected["key"]]
        scalar_expectations = {
            "context": "client",
            "filter": expected["name"],
            "map": "/Game/SeaplaneVR/Maps/L_FlightTest",
            "evidence": expected["evidence"],
            "report": expected["report"],
            "log": expected["log"],
            "stderr_log": expected["stderr_log"],
        }
        if "trajectory" in expected:
            scalar_expectations["trajectory"] = expected["trajectory"]
        elif "trajectory" in client:
            raise CoverageConfigError(
                f"client {expected['key']} must not claim a trajectory"
            )
        for key, wanted in scalar_expectations.items():
            actual = client.get(key)
            if key in {"evidence", "report", "log", "stderr_log", "trajectory"}:
                actual = _normal_relative(actual, f"clients.{expected['key']}.{key}")
            if actual != wanted:
                raise CoverageConfigError(
                    f"clients.{expected['key']}.{key} is {actual!r}, expected {wanted!r}"
                )
        _validate_path_spec(
            client.get("harness"),
            f"clients.{expected['key']}.harness",
            "game",
            "scripts/game/run_flight_test.ps1",
        )
        _validate_path_spec(
            client.get("editor"),
            f"clients.{expected['key']}.editor",
            "engine",
            "Binaries/Win64/UnrealEditor.exe",
        )
        _validate_path_spec(
            client.get("test_source"),
            f"clients.{expected['key']}.test_source",
            "game",
            expected["source"],
        )
        _validate_path_spec(
            client.get("map_asset"),
            f"clients.{expected['key']}.map_asset",
            "game",
            "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_FlightTest.umap",
        )

    output_paths: list[str] = []
    for key in EDITOR_PATHS:
        output_paths.append(editor[key])
    for expected in CLIENT_TESTS:
        client = client_by_key[expected["key"]]
        for key in ("evidence", "report", "log", "stderr_log"):
            output_paths.append(client[key])
        if "trajectory" in client:
            output_paths.append(client["trajectory"])
    if len(output_paths) != len(set(output_paths)):
        raise CoverageConfigError("every report/composite/log/trajectory path must be unique")

    return manifest


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def artifact(path: Path) -> dict[str, Any]:
    stat = path.stat()
    return {
        "path": str(path.resolve()),
        "bytes": stat.st_size,
        "sha256": sha256(path),
    }


def _same_path(left: Path, right: Path) -> bool:
    return os.path.normcase(str(left.resolve(strict=False))) == os.path.normcase(
        str(right.resolve(strict=False))
    )


def _game_path(game_root: Path, relative: str) -> Path:
    normalized = _normal_relative(relative, "repository path")
    # Keep the lexical checkout path. This workspace deliberately offloads large Unreal
    # subtrees through directory junctions; resolving a child can therefore change C: to D:
    # even though the manifest path is safely beneath the checkout. Validate containment before
    # following reparse points, while _same_path still resolves both sides for identity checks.
    lexical_root = Path(os.path.abspath(game_root))
    result = Path(os.path.abspath(lexical_root / Path(normalized)))
    try:
        result.relative_to(lexical_root)
    except ValueError as exc:
        raise CoverageConfigError(f"path escapes game root: {relative}") from exc
    return result


def _load_engine_root(game_root: Path, manifest: dict[str, Any]) -> Path:
    environment_spec = manifest["common_inputs"]["environment"]
    environment_path = _game_path(game_root, environment_spec["path"])
    environment = load_json(environment_path)
    if not isinstance(environment, dict) or not isinstance(environment.get("ue"), str):
        raise CoverageConfigError(f"{environment_path} has no string ue path")
    engine_candidate = Path(environment["ue"]).expanduser()
    if not engine_candidate.is_absolute():
        raise CoverageConfigError("env.json ue path is not absolute")
    engine_root = engine_candidate.resolve(strict=False)
    return engine_root


def _resolve_spec(
    game_root: Path,
    engine_root: Path,
    spec: dict[str, Any],
) -> Path:
    if spec["root"] == "game":
        return _game_path(game_root, spec["path"])
    return (engine_root / Path(spec["path"])).resolve(strict=False)


def _enumerate_bound_input_groups(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
) -> dict[str, list[Path]]:
    """Return each exact current source/config/content inventory in stable order."""
    paths: dict[str, Path] = {}
    groups: dict[str, list[Path]] = {}
    for index, spec in enumerate(manifest["bound_input_roots"]):
        root = _resolve_spec(game_root, engine_root, spec)
        if not root.is_dir():
            raise CoverageConfigError(
                f"bound input root is missing or not a directory: {root}"
            )
        extensions = {value.lower() for value in spec["extensions"]}
        matches = [
            path
            for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in extensions
        ]
        if not matches:
            raise CoverageConfigError(
                f"bound_input_roots[{index}] ({spec['key']}) has no matching files"
            )
        ordered_matches = sorted(
            matches, key=lambda value: os.path.normcase(str(value.resolve(strict=False)))
        )
        groups[spec["key"]] = ordered_matches
        for path in ordered_matches:
            identity = os.path.normcase(str(path.resolve(strict=False)))
            if identity in paths:
                raise CoverageConfigError(
                    f"bound input roots overlap at {path}"
                )
            paths[identity] = path
    return groups


def _enumerate_bound_input_paths(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
) -> list[Path]:
    groups = _enumerate_bound_input_groups(game_root, engine_root, manifest)
    paths = [path for group in groups.values() for path in group]
    return sorted(paths, key=lambda value: os.path.normcase(str(value.resolve(strict=False))))


def _parse_iso_utc(value: Any, label: str, errors: list[str]) -> datetime | None:
    if not isinstance(value, str) or not value:
        errors.append(f"{label} is missing")
        return None
    candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError:
        errors.append(f"{label} is not ISO-8601: {value!r}")
        return None
    if parsed.tzinfo is None:
        errors.append(f"{label} has no UTC offset")
        return None
    return parsed.astimezone(timezone.utc)


def _parse_report_time(value: Any, label: str, errors: list[str]) -> datetime | None:
    if not isinstance(value, str):
        errors.append(f"{label} is missing")
        return None
    try:
        return datetime.strptime(value, REPORT_TIME_FORMAT).replace(tzinfo=timezone.utc)
    except ValueError:
        errors.append(f"{label} does not match {REPORT_TIME_FORMAT}: {value!r}")
        return None


def _validate_artifact_row(
    row: Any,
    expected_path: Path,
    label: str,
    errors: list[str],
    fresh_after_ns: int | None = None,
) -> dict[str, Any] | None:
    if not isinstance(row, dict):
        errors.append(f"{label} hash row is missing")
        return None
    expected_fields = {"path", "sha256", "bytes"}
    if set(row) != expected_fields:
        errors.append(
            f"{label} fields are not exact; expected={sorted(expected_fields)}, actual={sorted(row)}"
        )
    recorded_path = row.get("path")
    if not isinstance(recorded_path, str) or not recorded_path:
        errors.append(f"{label}.path is missing")
    elif not _same_path(Path(recorded_path), expected_path):
        errors.append(
            f"{label}.path is {recorded_path!r}, expected {str(expected_path)!r}"
        )
    if not expected_path.is_file():
        errors.append(f"{label} file is missing: {expected_path}")
        return None
    current = artifact(expected_path)
    recorded_sha = row.get("sha256")
    if not isinstance(recorded_sha, str) or not SHA256_RE.fullmatch(recorded_sha):
        errors.append(f"{label}.sha256 is missing or malformed")
    elif recorded_sha.lower() != current["sha256"]:
        errors.append(f"{label} sha256 is stale")
    if not _is_int(row.get("bytes")) or row.get("bytes") != current["bytes"]:
        errors.append(f"{label}.bytes is stale or malformed")
    if fresh_after_ns is not None and expected_path.stat().st_mtime_ns < fresh_after_ns:
        errors.append(f"{label} predates this launch attempt")
    return current


def _required_input_paths(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
    entry: dict[str, Any],
) -> tuple[dict[str, Path], list[Path], list[Path]]:
    singular = {
        key: _resolve_spec(game_root, engine_root, spec)
        for key, spec in manifest["common_inputs"].items()
    }
    singular["harness"] = _resolve_spec(game_root, engine_root, entry["harness"])
    singular["editor"] = _resolve_spec(game_root, engine_root, entry["editor"])
    sources: list[Path] = []
    if entry["context"] == "editor":
        sources = [
            _resolve_spec(game_root, engine_root, source)
            for source in entry["test_sources"]
        ]
    else:
        singular["test_source"] = _resolve_spec(
            game_root, engine_root, entry["test_source"]
        )
        singular["map_asset"] = _resolve_spec(
            game_root, engine_root, entry["map_asset"]
        )
    bound_inputs = _enumerate_bound_input_paths(game_root, engine_root, manifest)
    return singular, sources, bound_inputs


def _validate_artifact_rows(
    value: Any,
    expected_paths: list[Path],
    label: str,
    errors: list[str],
) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        errors.append(f"{label} must be an array")
        return []
    row_by_path: dict[str, Any] = {}
    for index, row in enumerate(value):
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            errors.append(f"{label}[{index}] has no path")
            continue
        normalized = os.path.normcase(str(Path(row["path"]).resolve(strict=False)))
        if normalized in row_by_path:
            errors.append(f"duplicate {label} row: {row['path']}")
            continue
        row_by_path[normalized] = row
    expected_normalized = {
        os.path.normcase(str(path.resolve(strict=False))): path for path in expected_paths
    }
    if set(row_by_path) != set(expected_normalized):
        missing = sorted(str(expected_normalized[key]) for key in set(expected_normalized) - set(row_by_path))
        unexpected = sorted(
            str(row_by_path[key].get("path")) for key in set(row_by_path) - set(expected_normalized)
        )
        errors.append(
            f"{label} path inventory is not exact; missing={missing}, unexpected={unexpected}"
        )
    current_rows: list[dict[str, Any]] = []
    for normalized, path in expected_normalized.items():
        current = _validate_artifact_row(
            row_by_path.get(normalized),
            path,
            f"{label}[{path.name}]",
            errors,
        )
        if current is not None:
            current_rows.append(current)
    return current_rows


def _build_source_paths(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
) -> list[Path]:
    groups = _enumerate_bound_input_groups(game_root, engine_root, manifest)
    paths = [path for key in BUILD_SOURCE_GROUP_KEYS for path in groups[key]]
    paths.extend(
        [
            _resolve_spec(
                game_root,
                engine_root,
                manifest["common_inputs"][key],
            )
            for key in (
                "game_target_source",
                "editor_target_source",
                "gauntlet_descriptor",
            )
        ]
    )
    return sorted(
        paths, key=lambda value: os.path.normcase(str(value.resolve(strict=False)))
    )


def _build_provenance_static_paths(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
) -> dict[str, Path]:
    return {
        "required_tests": _resolve_spec(
            game_root, engine_root, manifest["common_inputs"]["required_tests"]
        ),
        "project": _resolve_spec(
            game_root, engine_root, manifest["common_inputs"]["project"]
        ),
        **{
            key: _game_path(game_root, relative)
            for key, relative in BUILD_HARNESS_PATHS.items()
        },
    }


def _validate_build_input_rows(
    value: Any,
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
    label: str,
    errors: list[str],
) -> None:
    static_paths = _build_provenance_static_paths(game_root, engine_root, manifest)
    expected_fields = set(static_paths) | {"source_inventory"}
    if not isinstance(value, dict) or set(value) != expected_fields:
        errors.append(f"{label} key inventory is not exact")
        return
    for key, path in static_paths.items():
        _validate_artifact_row(value.get(key), path, f"{label}.{key}", errors)
    _validate_artifact_rows(
        value.get("source_inventory"),
        _build_source_paths(game_root, engine_root, manifest),
        f"{label}.source_inventory",
        errors,
    )


def _current_build_input_rows(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
) -> dict[str, Any]:
    static_paths = _build_provenance_static_paths(game_root, engine_root, manifest)
    source_paths = _build_source_paths(game_root, engine_root, manifest)
    missing = [
        path for path in [*static_paths.values(), *source_paths] if not path.is_file()
    ]
    if missing:
        raise CoverageConfigError(
            "cannot snapshot build inputs; missing files: "
            + ", ".join(str(path) for path in missing)
        )
    return {
        **{key: artifact(path) for key, path in static_paths.items()},
        "source_inventory": [artifact(path) for path in source_paths],
    }


def _load_canonical_build_context(
    game_root: Path,
    manifest_path: Path,
) -> tuple[dict[str, Any], Path]:
    manifest = validate_manifest(load_json(manifest_path))
    engine_root = _load_engine_root(game_root, manifest)
    canonical_manifest = _resolve_spec(
        game_root, engine_root, manifest["common_inputs"]["required_tests"]
    )
    if not _same_path(manifest_path, canonical_manifest):
        raise CoverageConfigError(
            f"manifest must be loaded from its canonical path: {canonical_manifest}"
        )
    return manifest, engine_root


def validate_build_input_snapshot(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
    snapshot_path: Path,
    errors: list[str],
) -> dict[str, Any] | None:
    canonical_snapshot = _game_path(game_root, BUILD_INPUT_SNAPSHOT_PATH)
    if not _same_path(snapshot_path, canonical_snapshot):
        errors.append(
            f"pre-build input snapshot path is not canonical: {snapshot_path}"
        )
        return None
    if not snapshot_path.is_file():
        errors.append(f"pre-build input snapshot is missing: {snapshot_path}")
        return None
    try:
        snapshot = load_json(snapshot_path)
    except CoverageConfigError as exc:
        errors.append(str(exc))
        return None
    expected_top_fields = {"schema_version", "suite", "generated_utc", "inputs"}
    if not isinstance(snapshot, dict) or set(snapshot) != expected_top_fields:
        errors.append("pre-build input snapshot top-level fields are not exact")
        return snapshot if isinstance(snapshot, dict) else None
    if (
        not _is_int(snapshot.get("schema_version"))
        or snapshot["schema_version"] != BUILD_INPUT_SNAPSHOT_SCHEMA_VERSION
    ):
        errors.append("pre-build input snapshot schema_version must be integer 1")
    if snapshot.get("suite") != SUITE_NAME:
        errors.append("pre-build input snapshot suite is not exact")
    _parse_iso_utc(
        snapshot.get("generated_utc"),
        "prebuild_snapshot.generated_utc",
        errors,
    )
    _validate_build_input_rows(
        snapshot.get("inputs"),
        game_root,
        engine_root,
        manifest,
        "prebuild_snapshot.inputs",
        errors,
    )
    return snapshot


def write_build_input_snapshot(
    game_root: Path,
    manifest_path: Path,
    snapshot_path: Path | None = None,
) -> Path:
    manifest, engine_root = _load_canonical_build_context(game_root, manifest_path)
    canonical_snapshot = _game_path(game_root, BUILD_INPUT_SNAPSHOT_PATH)
    target = snapshot_path.resolve(strict=False) if snapshot_path else canonical_snapshot
    if not _same_path(target, canonical_snapshot):
        raise CoverageConfigError(
            f"pre-build input snapshot path must be canonical: {canonical_snapshot}"
        )
    target.unlink(missing_ok=True)
    payload = {
        "schema_version": BUILD_INPUT_SNAPSHOT_SCHEMA_VERSION,
        "suite": SUITE_NAME,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "inputs": _current_build_input_rows(game_root, engine_root, manifest),
    }
    write_json(target, payload)
    verification_errors: list[str] = []
    validate_build_input_snapshot(
        game_root, engine_root, manifest, target, verification_errors
    )
    if verification_errors:
        target.unlink(missing_ok=True)
        raise CoverageConfigError(
            "new pre-build input snapshot failed self-verification: "
            + "; ".join(verification_errors)
        )
    return target


def validate_build_provenance(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
    errors: list[str],
) -> dict[str, Any] | None:
    stamp_path = _resolve_spec(
        game_root, engine_root, manifest["common_inputs"]["build_provenance"]
    )
    if not stamp_path.is_file():
        errors.append(f"build provenance is missing: {stamp_path}")
        return None
    try:
        stamp = load_json(stamp_path)
    except CoverageConfigError as exc:
        errors.append(str(exc))
        return None
    expected_top_fields = {
        "schema_version",
        "suite",
        "result",
        "generated_utc",
        "inputs",
        "products",
    }
    if not isinstance(stamp, dict) or set(stamp) != expected_top_fields:
        errors.append("build provenance top-level fields are not exact")
        return stamp if isinstance(stamp, dict) else None
    if (
        not _is_int(stamp.get("schema_version"))
        or stamp["schema_version"] != BUILD_PROVENANCE_SCHEMA_VERSION
    ):
        errors.append("build provenance schema_version must be integer 1")
    if stamp.get("suite") != SUITE_NAME or stamp.get("result") != "PASS":
        errors.append("build provenance suite/result is not the exact PASS contract")
    _parse_iso_utc(stamp.get("generated_utc"), "build_provenance.generated_utc", errors)

    _validate_build_input_rows(
        stamp.get("inputs"),
        game_root,
        engine_root,
        manifest,
        "build_provenance.inputs",
        errors,
    )

    products = stamp.get("products")
    if not isinstance(products, dict) or set(products) != set(BUILD_PRODUCT_KEYS):
        errors.append("build provenance product-key inventory is not exact")
    else:
        for key in BUILD_PRODUCT_KEYS:
            path = _resolve_spec(
                game_root, engine_root, manifest["common_inputs"][key]
            )
            _validate_artifact_row(
                products.get(key), path, f"build_provenance.products.{key}", errors
            )
    return stamp


def write_build_provenance(
    game_root: Path,
    manifest_path: Path,
    prebuild_snapshot_path: Path,
) -> Path:
    manifest, engine_root = _load_canonical_build_context(game_root, manifest_path)
    stamp_path = _resolve_spec(
        game_root, engine_root, manifest["common_inputs"]["build_provenance"]
    )
    # A failed post-build check must never leave an older trusted stamp behind.
    stamp_path.unlink(missing_ok=True)
    snapshot_errors: list[str] = []
    snapshot = validate_build_input_snapshot(
        game_root,
        engine_root,
        manifest,
        prebuild_snapshot_path,
        snapshot_errors,
    )
    if snapshot_errors or snapshot is None:
        raise CoverageConfigError(
            "build inputs changed after the pre-build snapshot: "
            + "; ".join(snapshot_errors or ["snapshot is unavailable"])
        )
    product_paths = {
        key: _resolve_spec(game_root, engine_root, manifest["common_inputs"][key])
        for key in BUILD_PRODUCT_KEYS
    }
    missing = [path for path in product_paths.values() if not path.is_file()]
    if missing:
        raise CoverageConfigError(
            "cannot stamp build provenance; missing files: "
            + ", ".join(str(path) for path in missing)
        )
    payload = {
        "schema_version": BUILD_PROVENANCE_SCHEMA_VERSION,
        "suite": SUITE_NAME,
        "result": "PASS",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        # Preserve the exact pre-build rows. Never replace them with a post-build snapshot.
        "inputs": snapshot["inputs"],
        "products": {key: artifact(path) for key, path in product_paths.items()},
    }
    # Recheck after hashing products, closing the build-to-stamp mutation window.
    snapshot_errors = []
    validate_build_input_snapshot(
        game_root,
        engine_root,
        manifest,
        prebuild_snapshot_path,
        snapshot_errors,
    )
    if snapshot_errors:
        raise CoverageConfigError(
            "build inputs changed while stamping products: "
            + "; ".join(snapshot_errors)
        )
    write_json(stamp_path, payload)
    verification_errors: list[str] = []
    validate_build_provenance(game_root, engine_root, manifest, verification_errors)
    if verification_errors:
        stamp_path.unlink(missing_ok=True)
        raise CoverageConfigError(
            "new build provenance failed self-verification: "
            + "; ".join(verification_errors)
        )
    return stamp_path


def _validate_inputs(
    inputs: Any,
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
    entry: dict[str, Any],
    errors: list[str],
) -> dict[str, Any]:
    singular, source_paths, bound_input_paths = _required_input_paths(
        game_root, engine_root, manifest, entry
    )
    expected_keys = set(singular)
    expected_keys.add("bound_inputs")
    if source_paths:
        expected_keys.add("test_sources")
    if not isinstance(inputs, dict):
        errors.append("inputs object is missing")
        return {"singular": {}, "test_sources": [], "bound_inputs": []}
    if set(inputs) != expected_keys:
        missing = sorted(expected_keys - set(inputs))
        unexpected = sorted(set(inputs) - expected_keys)
        errors.append(
            f"input-key inventory is not exact; missing={missing}, unexpected={unexpected}"
        )
    current_singular: dict[str, Any] = {}
    for key, path in singular.items():
        current = _validate_artifact_row(
            inputs.get(key), path, f"inputs.{key}", errors
        )
        if current is not None:
            current_singular[key] = current

    current_sources: list[dict[str, Any]] = []
    if source_paths:
        current_sources = _validate_artifact_rows(
            inputs.get("test_sources"), source_paths, "inputs.test_sources", errors
        )
    current_bound_inputs = _validate_artifact_rows(
        inputs.get("bound_inputs"), bound_input_paths, "inputs.bound_inputs", errors
    )

    groups = _enumerate_bound_input_groups(game_root, engine_root, manifest)
    source_dependencies = {
        "runtime_module": groups["runtime_source"],
        "diagnostics_module": groups["diagnostics_source"],
        "gauntlet_module": groups["gauntlet_source"] + [singular["gauntlet_descriptor"]],
        # The test module privately depends on both project runtime modules.
        "test_module": (
            groups["runtime_source"]
            + groups["diagnostics_source"]
            + groups["test_source"]
        ),
        "project_modules_manifest": (
            groups["runtime_source"]
            + groups["diagnostics_source"]
            + groups["test_source"]
            + [singular["game_target_source"], singular["editor_target_source"]]
        ),
        "gauntlet_modules_manifest": (
            groups["gauntlet_source"] + [singular["gauntlet_descriptor"]]
        ),
        "editor_build_receipt": (
            groups["runtime_source"]
            + groups["diagnostics_source"]
            + groups["test_source"]
            + groups["gauntlet_source"]
            + [singular["game_target_source"], singular["editor_target_source"]]
            + [singular["gauntlet_descriptor"]]
        ),
    }
    for output_key, dependencies in source_dependencies.items():
        output_path = singular[output_key]
        newest_dependency_ns = max(path.stat().st_mtime_ns for path in dependencies)
        if (
            output_key not in current_singular
            or output_path.stat().st_mtime_ns < newest_dependency_ns
        ):
            errors.append(
                f"inputs.{output_key} predates one or more compiled-source dependencies"
            )

    receipt_path = singular["editor_build_receipt"]
    if receipt_path.is_file():
        try:
            receipt = load_json(receipt_path)
            for key, expected in {
                "TargetName": "SeaplaneVREditor",
                "Platform": "Win64",
                "Configuration": "Development",
                "TargetType": "Editor",
                "IsTestTarget": False,
            }.items():
                if not isinstance(receipt, dict) or receipt.get(key) != expected:
                    errors.append(
                        f"editor build receipt {key} is {receipt.get(key) if isinstance(receipt, dict) else None!r}, expected {expected!r}"
                    )
            products = receipt.get("BuildProducts") if isinstance(receipt, dict) else None
            if not isinstance(products, list):
                errors.append("editor build receipt BuildProducts is missing")
            else:
                required_products = {
                    "$(ProjectDir)/Binaries/Win64/UnrealEditor-SeaplaneVR.dll": "DynamicLibrary",
                    "$(ProjectDir)/Binaries/Win64/UnrealEditor-SeaplaneVROpenXRDiagnostics.dll": "DynamicLibrary",
                    "$(ProjectDir)/Binaries/Win64/UnrealEditor-SeaplaneVRTests.dll": "DynamicLibrary",
                    "$(ProjectDir)/Plugins/SeaplaneVRGauntlet/Binaries/Win64/UnrealEditor-SeaplaneVRGauntlet.dll": "DynamicLibrary",
                    "$(ProjectDir)/Binaries/Win64/UnrealEditor.modules": "RequiredResource",
                    "$(ProjectDir)/Plugins/SeaplaneVRGauntlet/Binaries/Win64/UnrealEditor.modules": "RequiredResource",
                }
                for product, product_type in sorted(required_products.items()):
                    matches = [
                        row
                        for row in products
                        if isinstance(row, dict)
                        and row.get("Path") == product
                        and row.get("Type") == product_type
                    ]
                    if len(matches) != 1:
                        errors.append(
                            f"editor build receipt must contain exactly one {product_type} build product for {product}"
                        )
        except CoverageConfigError as exc:
            errors.append(str(exc))

    modules_specs = {
        "project_modules_manifest": {
            "SeaplaneVR": "UnrealEditor-SeaplaneVR.dll",
            "SeaplaneVROpenXRDiagnostics": "UnrealEditor-SeaplaneVROpenXRDiagnostics.dll",
            "SeaplaneVRTests": "UnrealEditor-SeaplaneVRTests.dll",
        },
        "gauntlet_modules_manifest": {
            "SeaplaneVRGauntlet": "UnrealEditor-SeaplaneVRGauntlet.dll",
        },
    }
    loaded_module_manifests: dict[str, dict[str, Any]] = {}
    for manifest_key, expected_modules in modules_specs.items():
        path = singular[manifest_key]
        try:
            payload = load_json(path)
            if not isinstance(payload, dict) or set(payload) != {"BuildId", "Modules"}:
                errors.append(f"inputs.{manifest_key} fields are not exact")
                continue
            if not isinstance(payload.get("BuildId"), str) or not payload["BuildId"]:
                errors.append(f"inputs.{manifest_key}.BuildId is missing")
            if payload.get("Modules") != expected_modules:
                errors.append(f"inputs.{manifest_key}.Modules mapping is not exact")
            loaded_module_manifests[manifest_key] = payload
        except CoverageConfigError as exc:
            errors.append(str(exc))
    if len(loaded_module_manifests) == 2:
        if (
            loaded_module_manifests["project_modules_manifest"]["BuildId"]
            != loaded_module_manifests["gauntlet_modules_manifest"]["BuildId"]
        ):
            errors.append("project and Gauntlet module manifests have different BuildId values")

    provenance_errors: list[str] = []
    validate_build_provenance(game_root, engine_root, manifest, provenance_errors)
    errors.extend(f"build provenance: {error}" for error in provenance_errors)
    return {
        "singular": current_singular,
        "test_sources": current_sources,
        "bound_inputs": current_bound_inputs,
    }


def _test_rows(
    value: Any,
    name_field: str,
    label: str,
    errors: list[str],
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    if not isinstance(value, list):
        errors.append(f"{label} must be an array")
        return {}, []
    rows: dict[str, dict[str, Any]] = {}
    duplicates: list[str] = []
    for index, row in enumerate(value):
        if not isinstance(row, dict):
            errors.append(f"{label}[{index}] is not an object")
            continue
        name = row.get(name_field)
        if not isinstance(name, str) or not name:
            errors.append(f"{label}[{index}].{name_field} is missing")
            continue
        if name in rows:
            duplicates.append(name)
            continue
        state = row.get("state")
        warnings = row.get("warnings")
        row_errors = row.get("errors")
        if not isinstance(state, str) or state not in UE_AUTOMATION_STATES:
            errors.append(
                f"{label}[{index}].state is not a recognized Unreal automation state: {state!r}"
            )
        if not _is_int(warnings) or warnings < 0:
            errors.append(f"{label}[{index}].warnings is not a nonnegative integer")
        if not _is_int(row_errors) or row_errors < 0:
            errors.append(f"{label}[{index}].errors is not a nonnegative integer")
        rows[name] = {
            "name": name,
            "state": state,
            "warnings": warnings,
            "errors": row_errors,
        }
    if duplicates:
        errors.append(f"{label} has duplicate identities: {sorted(set(duplicates))}")
    return rows, duplicates


def _validate_report(
    report: Any,
    expected_names: tuple[str, ...],
    started: datetime | None,
    completed: datetime | None,
    tolerance_seconds: float,
    errors: list[str],
) -> dict[str, dict[str, Any]]:
    if not isinstance(report, dict):
        errors.append("report index is not an object")
        return {}
    rows, _ = _test_rows(report.get("tests"), "fullTestPath", "report.tests", errors)
    actual_names = set(rows)
    required_names = set(expected_names)
    if actual_names != required_names:
        errors.append(
            "report test identity inventory is not exact; "
            f"missing={sorted(required_names - actual_names)}, "
            f"unexpected={sorted(actual_names - required_names)}"
        )
    incomplete_states = sorted(
        {
            row["state"]
            for row in rows.values()
            if row["state"] not in COVERAGE_COMPLETE_AUTOMATION_STATES
        }
    )
    if incomplete_states:
        errors.append(
            f"report contains non-complete automation states: {incomplete_states}"
        )

    counters: dict[str, int] = {}
    for key in ("succeeded", "succeededWithWarnings", "failed", "notRun", "inProcess"):
        value = report.get(key)
        if not _is_int(value) or value < 0:
            errors.append(f"report.{key} is not a nonnegative integer")
        else:
            counters[key] = value
    if len(counters) == 5:
        skipped = sum(1 for row in rows.values() if row["state"] == "Skipped")
        if sum(counters.values()) + skipped != len(rows):
            errors.append("report summary counters do not equal the test inventory")
        if counters["notRun"] != 0 or counters["inProcess"] != 0:
            errors.append("report is incomplete (notRun/inProcess is nonzero)")
        succeeded = sum(
            1
            for row in rows.values()
            if row["state"] == "Success" and row["warnings"] == 0
        )
        succeeded_with_warnings = sum(
            1
            for row in rows.values()
            if row["state"] == "Success" and row["warnings"] > 0
        )
        not_run = sum(1 for row in rows.values() if row["state"] == "NotRun")
        in_process = sum(
            1 for row in rows.values() if row["state"] == "InProcess"
        )
        failed = sum(1 for row in rows.values() if row["state"] == "Fail")
        expected_counters = {
            "succeeded": succeeded,
            "succeededWithWarnings": succeeded_with_warnings,
            "failed": failed,
            "notRun": not_run,
            "inProcess": in_process,
        }
        if counters != expected_counters:
            errors.append(
                f"report summary counters disagree with test rows: {counters} != {expected_counters}"
            )

    report_time = _parse_report_time(
        report.get("reportCreatedOn"), "report.reportCreatedOn", errors
    )
    if report_time is not None and started is not None and completed is not None:
        tolerance = tolerance_seconds
        if report_time.timestamp() < started.timestamp() - tolerance:
            errors.append("report.reportCreatedOn predates this launch attempt")
        if report_time.timestamp() > completed.timestamp() + tolerance:
            errors.append("report.reportCreatedOn postdates attempt completion")
    return rows


def _validate_projection(
    evidence_tests: Any,
    report_rows: dict[str, dict[str, Any]],
    expected_names: tuple[str, ...],
    errors: list[str],
) -> None:
    projected, _ = _test_rows(evidence_tests, "path", "evidence.tests", errors)
    if set(projected) != set(expected_names):
        errors.append("evidence.tests identity inventory is not exact")
    if set(projected) != set(report_rows):
        errors.append("evidence.tests does not match report.tests")
    for name in set(projected) & set(report_rows):
        if projected[name] != report_rows[name]:
            errors.append(f"evidence.tests row differs from report for {name}")


def _entry_summary(
    game_root: Path,
    engine_root: Path,
    manifest: dict[str, Any],
    entry: dict[str, Any],
) -> dict[str, Any]:
    key = entry["key"]
    context = entry["context"]
    expected_names = (
        tuple(name for name, _ in EDITOR_TESTS)
        if context == "editor"
        else (entry["filter"],)
    )
    evidence_path = _game_path(game_root, entry["evidence"])
    errors: list[str] = []
    report_rows: dict[str, dict[str, Any]] = {}
    actual_result = "UNVERIFIED"
    product_artifacts_ready = True
    process_exit_code: int | None = None
    evidence: Any = None

    if not evidence_path.is_file():
        errors.append(f"evidence composite is missing: {evidence_path}")
    else:
        try:
            evidence = load_json(evidence_path)
        except CoverageConfigError as exc:
            errors.append(str(exc))

    if isinstance(evidence, dict):
        if not _is_int(evidence.get("schema_version")) or evidence["schema_version"] != EVIDENCE_SCHEMA_VERSION:
            errors.append("evidence.schema_version must be integer 3")
        if evidence.get("composite") is not True:
            errors.append("evidence.composite must be Boolean true")
        if evidence.get("evidence_complete") is not True:
            errors.append("evidence.evidence_complete must be Boolean true")
        if evidence.get("inputs_unchanged") is not True:
            errors.append("evidence.inputs_unchanged must be Boolean true")

        attempt = evidence.get("attempt")
        started: datetime | None = None
        completed: datetime | None = None
        if not isinstance(attempt, dict):
            errors.append("attempt object is missing")
        else:
            for field, expected in {
                "context": context,
                "filter": entry["filter"],
                "key": key,
                "map": entry.get("map"),
            }.items():
                if attempt.get(field) != expected:
                    errors.append(
                        f"attempt.{field} is {attempt.get(field)!r}, expected {expected!r}"
                    )
            nonce = attempt.get("nonce")
            try:
                uuid.UUID(str(nonce))
            except (ValueError, TypeError, AttributeError):
                errors.append("attempt.nonce is not a UUID")
            started = _parse_iso_utc(attempt.get("started_utc"), "attempt.started_utc", errors)
            completed = _parse_iso_utc(
                attempt.get("completed_utc"), "attempt.completed_utc", errors
            )
            if started is not None and completed is not None and completed < started:
                errors.append("attempt completion precedes its start")

        process = evidence.get("process")
        if not isinstance(process, dict):
            errors.append("process object is missing")
        else:
            if process.get("started") is not True:
                errors.append("child process did not start")
            if not _is_int(process.get("exit_code")):
                errors.append("child process exit_code is missing")
            else:
                process_exit_code = process["exit_code"]
            if process.get("timed_out") is not False:
                errors.append("child process timed out")
            if process.get("launch_error") not in {None, ""}:
                errors.append(f"child process launch error: {process['launch_error']}")

        current_inputs = _validate_inputs(
            evidence.get("inputs"),
            game_root,
            engine_root,
            manifest,
            entry,
            errors,
        )

        tolerance_seconds = float(manifest["freshness_tolerance_seconds"])
        fresh_after_ns = None
        if started is not None:
            fresh_after_ns = int(
                (started.timestamp() - tolerance_seconds) * 1_000_000_000
            )
        current_outputs: dict[str, Any] = {}
        for output_key in ("report", "log", "stderr_log"):
            path = _game_path(game_root, entry[output_key])
            current = _validate_artifact_row(
                evidence.get(output_key),
                path,
                output_key,
                errors,
                fresh_after_ns,
            )
            if current is not None:
                current_outputs[output_key] = current
        if "trajectory" in entry:
            path = _game_path(game_root, entry["trajectory"])
            trajectory_row = evidence.get("trajectory")
            if trajectory_row is None and not path.is_file():
                # A terminal Flight.Smoke failure can legitimately precede CSV emission.
                # That is a product-artifact failure, not proof that the named test did not run.
                product_artifacts_ready = False
            else:
                current = _validate_artifact_row(
                    trajectory_row,
                    path,
                    "trajectory",
                    errors,
                    fresh_after_ns,
                )
                if current is not None:
                    current_outputs["trajectory"] = current

        report_path = _game_path(game_root, entry["report"])
        if report_path.is_file():
            try:
                report = load_json(report_path)
                report_rows = _validate_report(
                    report,
                    expected_names,
                    started,
                    completed,
                    tolerance_seconds,
                    errors,
                )
            except CoverageConfigError as exc:
                errors.append(str(exc))
        _validate_projection(
            evidence.get("tests"), report_rows, expected_names, errors
        )

        if process_exit_code not in {None, 0} and report_rows:
            report_has_product_failure = any(
                row["state"] != "Success" or row["errors"] != 0
                for row in report_rows.values()
            )
            if not report_has_product_failure:
                errors.append(
                    f"child process exited nonzero ({process_exit_code}) despite an all-pass report"
                )

        if report_rows and set(report_rows) == set(expected_names):
            product_pass = all(
                row["state"] == "Success" and row["errors"] == 0
                for row in report_rows.values()
            ) and product_artifacts_ready
            actual_result = "PASS" if product_pass else "FAIL"
            if evidence.get("result") != actual_result:
                errors.append(
                    f"evidence.result is {evidence.get('result')!r}, expected {actual_result}"
                )
            if evidence.get("ok") is not product_pass:
                errors.append(
                    f"evidence.ok must be Boolean {str(product_pass).lower()}"
                )
    else:
        current_inputs = {"singular": {}, "test_sources": [], "bound_inputs": []}
        current_outputs = {}

    rows: list[dict[str, Any]] = []
    for name in expected_names:
        row = report_rows.get(name)
        rows.append(
            {
                "name": name,
                "state": row["state"] if row else "UNVERIFIED",
                "warnings": row["warnings"] if row else None,
                "errors": row["errors"] if row else None,
                "result": (
                    "PASS"
                    if row and row["state"] == "Success" and row["errors"] == 0
                    and product_artifacts_ready
                    else "FAIL" if row else "UNVERIFIED"
                ),
            }
        )

    evidence_complete = not errors
    return {
        "key": key,
        "context": context,
        "filter": entry["filter"],
        "map": entry.get("map"),
        "evidence_path": str(evidence_path),
        "evidence_complete": evidence_complete,
        "coverage_result": "PASS" if evidence_complete else "FAIL",
        "product_result": actual_result if evidence_complete else "UNVERIFIED",
        "tests": rows,
        "inputs": current_inputs,
        "outputs": current_outputs,
        "errors": errors,
    }


def compose_coverage(
    game_root: Path,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    game_root = game_root.resolve()
    if manifest_path is None:
        manifest_path = game_root / "scripts/game/required_tests.json"
    manifest_path = manifest_path.resolve()
    manifest = validate_manifest(load_json(manifest_path))
    expected_manifest_path = _resolve_spec(
        game_root,
        game_root,
        manifest["common_inputs"]["required_tests"],
    )
    if not _same_path(manifest_path, expected_manifest_path):
        raise CoverageConfigError(
            f"manifest must be loaded from its canonical path: {expected_manifest_path}"
        )
    engine_root = _load_engine_root(game_root, manifest)

    entries = [manifest["editor"], *manifest["clients"]]
    summaries = [
        _entry_summary(game_root, engine_root, manifest, entry) for entry in entries
    ]
    evidence_complete = all(summary["evidence_complete"] for summary in summaries)
    test_rows: list[dict[str, Any]] = []
    for summary in summaries:
        for row in summary["tests"]:
            test_rows.append(
                {
                    "name": row["name"],
                    "context": summary["context"],
                    "key": summary["key"],
                    "state": row["state"],
                    "warnings": row["warnings"],
                    "errors": row["errors"],
                    "result": row["result"],
                }
            )

    if evidence_complete:
        product_result = (
            "PASS" if all(row["result"] == "PASS" for row in test_rows) else "FAIL"
        )
    else:
        product_result = "UNVERIFIED"
    coverage_errors = [
        f"{summary['key']}: {error}"
        for summary in summaries
        for error in summary["errors"]
    ]
    return {
        "schema_version": EVIDENCE_SCHEMA_VERSION,
        "composite": True,
        "suite": SUITE_NAME,
        "coverage_scope": "27_editor_plus_3_legacy_clients",
        "separate_required_current_client_campaigns": 5,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "manifest": artifact(manifest_path),
        "engine_root": str(engine_root),
        "required_test_count": len(EDITOR_TESTS) + len(CLIENT_TESTS),
        "evidence_complete": evidence_complete,
        "coverage_result": "PASS" if evidence_complete else "FAIL",
        "product_result": product_result,
        "result": product_result,
        "ok": product_result == "PASS",
        "tests": test_rows,
        "runs": summaries,
        "errors": coverage_errors,
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    os.replace(temporary, path)


def _print_summary(payload: dict[str, Any], output: Path) -> None:
    print(
        "TEST_COVERAGE "
        f"coverage={payload['coverage_result']} "
        f"product={payload['product_result']} "
        f"required={payload['required_test_count']} scope=automated_only "
        "separate_required_current_client_campaigns=5"
    )
    for row in payload["tests"]:
        print(
            f"  {row['context']:<6} {row['state']:<12} "
            f"{row['name']} ({row['key']})"
        )
    for error in payload["errors"]:
        print(f"  COVERAGE_ERROR {error}")
    print(f"TEST_COVERAGE_EVIDENCE {output} {sha256(output)}")


def main(argv: Iterable[str] | None = None) -> int:
    default_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", type=Path, default=default_root)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--prebuild-snapshot", type=Path)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write-build-input-snapshot", action="store_true")
    action.add_argument("--write-build-provenance", action="store_true")
    action.add_argument("--validate-build-provenance", action="store_true")
    args = parser.parse_args(list(argv) if argv is not None else None)

    game_root = args.game_root.resolve()
    manifest_path = (
        args.manifest.resolve()
        if args.manifest
        else game_root / "scripts/game/required_tests.json"
    )
    output = (
        args.out.resolve()
        if args.out
        else game_root / "gates/test_coverage.json"
    )
    prebuild_snapshot_path = (
        args.prebuild_snapshot.resolve()
        if args.prebuild_snapshot
        else game_root / BUILD_INPUT_SNAPSHOT_PATH
    )
    if args.write_build_input_snapshot:
        try:
            snapshot_path = write_build_input_snapshot(
                game_root, manifest_path, prebuild_snapshot_path
            )
        except CoverageConfigError as exc:
            print(f"TEST_BUILD_INPUT_SNAPSHOT_ERROR {exc}", file=sys.stderr)
            return 2
        print(
            f"TEST_BUILD_INPUT_SNAPSHOT PASS {snapshot_path} {sha256(snapshot_path)}"
        )
        return 0
    if args.write_build_provenance:
        if args.prebuild_snapshot is None:
            print(
                "TEST_BUILD_PROVENANCE_ERROR --prebuild-snapshot is required when writing build provenance",
                file=sys.stderr,
            )
            return 2
        try:
            stamp_path = write_build_provenance(
                game_root, manifest_path, prebuild_snapshot_path
            )
        except CoverageConfigError as exc:
            print(f"TEST_BUILD_PROVENANCE_ERROR {exc}", file=sys.stderr)
            return 2
        print(f"TEST_BUILD_PROVENANCE PASS {stamp_path} {sha256(stamp_path)}")
        return 0
    if args.validate_build_provenance:
        try:
            manifest = validate_manifest(load_json(manifest_path))
            engine_root = _load_engine_root(game_root, manifest)
            canonical_manifest = _resolve_spec(
                game_root,
                engine_root,
                manifest["common_inputs"]["required_tests"],
            )
            if not _same_path(manifest_path, canonical_manifest):
                raise CoverageConfigError(
                    f"manifest must be loaded from its canonical path: {canonical_manifest}"
                )
            provenance_errors: list[str] = []
            stamp = validate_build_provenance(
                game_root, engine_root, manifest, provenance_errors
            )
        except CoverageConfigError as exc:
            print(f"TEST_BUILD_PROVENANCE_ERROR {exc}", file=sys.stderr)
            return 2
        if provenance_errors or stamp is None:
            for error in provenance_errors:
                print(f"TEST_BUILD_PROVENANCE_ERROR {error}", file=sys.stderr)
            return 1
        stamp_path = _resolve_spec(
            game_root,
            engine_root,
            manifest["common_inputs"]["build_provenance"],
        )
        print(f"TEST_BUILD_PROVENANCE PASS {stamp_path} {sha256(stamp_path)}")
        return 0
    try:
        payload = compose_coverage(game_root, manifest_path)
    except CoverageConfigError as exc:
        print(f"TEST_COVERAGE_CONFIG_ERROR {exc}", file=sys.stderr)
        return 2
    write_json(output, payload)
    _print_summary(payload, output)
    return 0 if payload["evidence_complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
