#!/usr/bin/env python3
"""Audit a P0.J1 Win64 archive and its BuildCookRun evidence.

The report separates a mechanically valid package from the wider G-BUILD
provenance gate. Cooked-but-untracked source packages are reported, never
silently waived; a root-map dependency audit is still needed to determine
which explicit map pulled each one into the archive.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from typing import Any


EXPECTED_MAPS = {
    "/Game/SeaplaneVR/Maps/L_Boot",
    "/Game/SeaplaneVR/Maps/L_VRTemplateBaseline",
    "/Game/SeaplaneVR/Maps/L_VRDiagnostics",
    "/Game/SeaplaneVR/Maps/L_IslandTraversal",
    "/Game/SeaplaneVR/Maps/L_FlightTest",
    "/Game/SeaplaneVR/Maps/L_WaterTest",
    "/Game/SeaplaneVR/Maps/L_IntegratedTest",
    "/Game/SeaplaneVR/Maps/L_Island",
    "/Game/SeaplaneVR/Maps/L_IslandJourney_V1",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def artifact(path: Path) -> dict[str, Any]:
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "mtime_utc_ns": path.stat().st_mtime_ns,
        "sha256": sha256(path),
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def config_maps(default_game: str) -> list[str]:
    return re.findall(r'^\+MapsToCook=\(FilePath="([^"]+)"\)\s*$', default_game, re.MULTILINE)


def log_maps(log_text: str) -> list[str]:
    match = re.search(r"^HasMapsToCook (.+)$", log_text, re.MULTILINE)
    return match.group(1).strip().split("+") if match else []


def tracked_content(repo: Path) -> set[str]:
    output = subprocess.check_output(
        ["git", "-C", str(repo), "ls-files", "-z", "--", "unreal/SeaplaneVR/Content"]
    )
    return {
        item.decode("utf-8", errors="surrogateescape").replace("\\", "/")
        for item in output.split(b"\0")
        if item
    }


def cooked_project_packages(
    repo: Path, response_path: Path, tracked: set[str]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    # Preserve the workspace's logical junction path. UAT writes that spelling into its
    # response file; Path.resolve() would rewrite it to the offload target and break binding.
    cooked_prefix = (
        repo / "unreal/SeaplaneVR/Saved/Cooked/Windows/SeaplaneVR/Content"
    ).absolute()
    prefix_text = str(cooked_prefix).replace("/", "\\").rstrip("\\") + "\\"
    rows: list[dict[str, Any]] = []
    for line in response_path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = re.match(r'^"([^"]+)"', line)
        if not match:
            continue
        cooked_text = match.group(1).replace("/", "\\")
        if not cooked_text.lower().startswith(prefix_text.lower()):
            continue
        if Path(cooked_text).suffix.lower() not in {".uasset", ".umap"}:
            continue
        package = cooked_text[len(prefix_text):].replace("\\", "/")
        source = f"unreal/SeaplaneVR/Content/{package}"
        rows.append(
            {
                "package": package,
                "source": source,
                "source_exists": (repo / source).is_file(),
                "tracked": source in tracked,
            }
        )
    rows.sort(key=lambda row: str(row["source"]).lower())
    return rows, [row for row in rows if not row["tracked"]]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build", required=True)
    parser.add_argument("--log", required=True)
    parser.add_argument("--response-file", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    repo = Path(__file__).absolute().parents[2]
    build = Path(args.build).absolute()
    log_path = Path(args.log).absolute()
    response_path = Path(args.response_file).absolute()
    output = Path(args.out).absolute()
    result: dict[str, Any] = {"schema_version": 1, "result": "FAIL", "ok": False}

    try:
        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        default_game_path = repo / "unreal/SeaplaneVR/Config/DefaultGame.ini"
        default_game = default_game_path.read_text(encoding="utf-8", errors="replace")
        source_maps = config_maps(default_game)
        cooked_maps = log_maps(log_text)
        tracked = tracked_content(repo)
        packages, untracked = cooked_project_packages(repo, response_path, tracked)

        files = sorted(path for path in build.rglob("*") if path.is_file())
        root_executable = build / "SeaplaneVR.exe"
        runtime_executable = build / "SeaplaneVR/Binaries/Win64/SeaplaneVR.exe"
        containers = sorted(
            path for path in files if path.suffix.lower() in {".pak", ".utoc", ".ucas"}
        )
        manifest_packages = {str(row["package"]) for row in packages}
        expected_map_files = {
            f"{name.removeprefix('/Game/')}.umap" for name in EXPECTED_MAPS
        }
        freshness_window_ns = 30 * 60 * 1_000_000_000
        timestamp_tolerance_ns = 2 * 1_000_000_000
        project_root = repo / "unreal/SeaplaneVR"
        plugins_root = project_root / "Plugins"
        plugin_source_paths = {
            path
            for path in plugins_root.rglob("*")
            if path.is_file()
            and (
                path.suffix.lower() == ".uplugin"
                or {"Source", "Config"}
                & set(path.relative_to(plugins_root).parts)
            )
        }
        source_input_paths = {
            project_root / "SeaplaneVR.uproject",
            *project_root.joinpath("Config").glob("*.ini"),
            *(path for path in project_root.joinpath("Source").rglob("*") if path.is_file()),
            *plugin_source_paths,
            *(repo / str(row["source"]) for row in packages if row["source_exists"]),
        }
        newest_source_path = max(source_input_paths, key=lambda path: path.stat().st_mtime_ns)
        manifest_path = build / "Manifest_UFSFiles_Win64.txt"
        package_output_paths = [
            response_path,
            manifest_path,
            root_executable,
            runtime_executable,
            *containers,
        ]
        log_mtime_ns = log_path.stat().st_mtime_ns
        freshness_rows = [
            {
                "path": str(path),
                "seconds_after_newest_source": round(
                    (path.stat().st_mtime_ns - newest_source_path.stat().st_mtime_ns)
                    / 1_000_000_000,
                    3,
                ),
                "seconds_before_log": round(
                    (log_mtime_ns - path.stat().st_mtime_ns) / 1_000_000_000, 3
                ),
            }
            for path in package_output_paths
            if path.is_file()
        ]

        forbidden = {
            "fatal": "Fatal error:",
            "assertion": "Assertion failed:",
            "automation_tool_failure": "AutomationTool exiting with ExitCode=1",
            "build_failed": "BUILD FAILED",
            "cook_failed": "Cook failed",
        }
        checks = {
            "build_directory_exists": build.is_dir(),
            "root_executable_exists": root_executable.is_file(),
            "runtime_executable_exists": runtime_executable.is_file(),
            "pak_utoc_ucas_exist": {path.suffix.lower() for path in containers}
            == {".pak", ".utoc", ".ucas"},
            "uat_build_successful": "BUILD SUCCESSFUL" in log_text,
            "uat_exit_zero": "AutomationTool exiting with ExitCode=0 (Success)" in log_text,
            "package_done_marker": "PACKAGE_WIN64_DONE Development" in log_text,
            "cook_reports_zero_errors": "Success - 0 error(s)" in log_text,
            "default_game_has_exact_required_maps": set(source_maps) == EXPECTED_MAPS
            and len(source_maps) == len(EXPECTED_MAPS),
            "cook_command_matches_config_maps": set(cooked_maps) == set(source_maps)
            and len(cooked_maps) == len(source_maps),
            "all_required_map_packages_in_manifest": expected_map_files <= manifest_packages,
            "all_current_source_inputs_exist": all(
                row["source_exists"] and (repo / str(row["source"])).is_file()
                for row in packages
            )
            and all(path.is_file() for path in source_input_paths),
            "package_outputs_follow_current_sources": len(freshness_rows)
            == len(package_output_paths)
            and all(
                path.stat().st_mtime_ns + timestamp_tolerance_ns
                >= newest_source_path.stat().st_mtime_ns
                for path in package_output_paths
            ),
            "package_outputs_precede_log": len(freshness_rows) == len(package_output_paths)
            and all(
                path.stat().st_mtime_ns <= log_mtime_ns + timestamp_tolerance_ns
                for path in package_output_paths
            ),
            "package_outputs_share_30m_window": len(freshness_rows)
            == len(package_output_paths)
            and log_mtime_ns
            - min(path.stat().st_mtime_ns for path in package_output_paths)
            <= freshness_window_ns,
            **{f"no_{name}": token not in log_text for name, token in forbidden.items()},
        }
        package_ok = all(checks.values())

        group_counts: dict[str, int] = {}
        for row in untracked:
            pieces = str(row["package"]).split("/")
            group = "/".join(pieces[:3])
            group_counts[group] = group_counts.get(group, 0) + 1

        warnings = sorted(
            {
                line.strip()
                for line in log_text.splitlines()
                if "Warning:" in line or line.startswith("Error [")
            }
        )
        result.update(
            {
                "result": "PASS" if package_ok else "FAIL",
                "ok": package_ok,
                "checks": checks,
                "build": {
                    "path": str(build),
                    "file_count": len(files),
                    "bytes": sum(path.stat().st_size for path in files),
                    "root_executable": artifact(root_executable) if root_executable.is_file() else None,
                    "runtime_executable": (
                        artifact(runtime_executable) if runtime_executable.is_file() else None
                    ),
                    "containers": [artifact(path) for path in containers],
                },
                "inputs": {
                    "package_log": artifact(log_path),
                    "iostore_response": artifact(response_path),
                    "default_game_ini": artifact(default_game_path),
                },
                "freshness": {
                    "window_seconds": freshness_window_ns // 1_000_000_000,
                    "timestamp_tolerance_seconds": timestamp_tolerance_ns // 1_000_000_000,
                    "source_input_count": len(source_input_paths),
                    "newest_source_input": artifact(newest_source_path),
                    "package_outputs": freshness_rows,
                },
                "maps": {"config": source_maps, "cook_command": cooked_maps},
                "cook": {
                    "project_package_count": len(packages),
                    "tracked_source_package_count": len(packages) - len(untracked),
                    "untracked_source_package_count": len(untracked),
                    "untracked_groups": dict(sorted(group_counts.items())),
                    "untracked_source_packages": untracked,
                },
                "g_build_provenance": {
                    "status": "PASS" if not untracked else "FAIL",
                    "reason": (
                        "all cooked project source packages are tracked"
                        if not untracked
                        else "cooked source includes untracked packages; root-map dependency audit required"
                    ),
                    "clean": not untracked,
                },
                "reviewed_log_diagnostics": warnings,
                "scope_note": (
                    "PASS means build/cook/stage/archive mechanics only. It does not prove packaged boot, "
                    "VR operation, or G-BUILD while cooked untracked source packages remain."
                ),
            }
        )
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"

    write_json(output, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
