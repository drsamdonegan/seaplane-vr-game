#!/usr/bin/env python3
"""Audit which explicit P0 maps reach cooked-but-untracked project packages.

Run inside Unreal Editor's Python commandlet after package_check.py.  The output is
diagnostic evidence: a successful traversal does not waive any untracked package.
"""

from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path
import subprocess
import traceback
from typing import Any

import unreal


EXPECTED_ROOTS = {
    "/Game/SeaplaneVR/Maps/L_Boot",
    "/Game/SeaplaneVR/Maps/L_VRTemplateBaseline",
    "/Game/SeaplaneVR/Maps/L_VRDiagnostics",
    "/Game/SeaplaneVR/Maps/L_IslandTraversal",
    "/Game/SeaplaneVR/Maps/L_FlightTest",
    "/Game/SeaplaneVR/Maps/L_WaterTest",
    "/Game/SeaplaneVR/Maps/L_IntegratedTest",
    "/Game/SeaplaneVR/Maps/L_Island",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def package_name(cooked_package: str) -> str:
    suffix = Path(cooked_package).suffix.lower()
    if suffix not in {".uasset", ".umap"}:
        raise ValueError(f"unsupported cooked package suffix: {cooked_package}")
    return "/Game/" + cooked_package[: -len(suffix)].replace("\\", "/")


def artifact(path: Path) -> dict[str, Any]:
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "mtime_utc_ns": path.stat().st_mtime_ns,
        "sha256": sha256(path),
    }


def tracked_content(repo: Path) -> set[str]:
    output = subprocess.check_output(
        ["git", "-C", str(repo), "ls-files", "-z", "--", "unreal/SeaplaneVR/Content"]
    )
    return {
        item.decode("utf-8", errors="surrogateescape").replace("\\", "/")
        for item in output.split(b"\0")
        if item
    }


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True)
        stream.write("\n")
    temporary.replace(path)


def witness(
    parents: dict[str, str | None],
    edges: dict[str, dict[str, list[str]]],
    target: str,
) -> dict[str, Any]:
    chain: list[str] = []
    current: str | None = target
    while current is not None:
        chain.append(current)
        current = parents[current]
    chain.reverse()
    return {
        "packages": chain,
        "edge_types": [edges[chain[index]][chain[index + 1]] for index in range(len(chain) - 1)],
    }


def main() -> None:
    repo = Path(__file__).absolute().parents[2]
    package_report_path = repo / "gates/package_check.json"
    output_path = repo / "gates/map_dependency_audit.json"
    result: dict[str, Any] = {
        "schema_version": 1,
        "result": "FAIL",
        "ok": False,
        "scope_note": (
            "PASS means the dependency traversal completed and classified the package report. "
            "It never converts cooked untracked source into clean G-BUILD provenance."
        ),
    }

    try:
        package_report = json.loads(package_report_path.read_text(encoding="utf-8"))
        roots = set(package_report["maps"]["config"])
        rows = package_report["cook"]["untracked_source_packages"]
        target_sources = {
            package_name(str(row["package"])): str(row["source"])
            for row in rows
        }
        targets = set(target_sources)
        tracked = tracked_content(repo)

        registry = unreal.AssetRegistryHelpers.get_asset_registry()
        registry.scan_paths_synchronous(["/Game"], True)
        registry.wait_for_completion()
        hard_options = unreal.AssetRegistryDependencyOptions(
            include_soft_package_references=False,
            include_hard_package_references=True,
            include_game_package_references=True,
            include_editor_only_package_references=False,
            include_searchable_names=False,
            include_soft_management_references=False,
            include_hard_management_references=False,
        )
        soft_options = unreal.AssetRegistryDependencyOptions(
            include_soft_package_references=True,
            include_hard_package_references=False,
            include_game_package_references=True,
            include_editor_only_package_references=False,
            include_searchable_names=False,
            include_soft_management_references=False,
            include_hard_management_references=False,
        )

        edge_cache: dict[str, dict[str, list[str]]] = {}

        def dependency_edges(package: str) -> dict[str, list[str]]:
            if package not in edge_cache:
                kinds: dict[str, set[str]] = {}
                for label, options in (("hard", hard_options), ("soft", soft_options)):
                    for dependency in registry.get_dependencies(unreal.Name(package), options):
                        name = str(dependency)
                        if name.startswith("/Game/"):
                            kinds.setdefault(name, set()).add(label)
                edge_cache[package] = {
                    name: sorted(labels) for name, labels in sorted(kinds.items())
                }
            return edge_cache[package]

        def dependencies(package: str) -> list[str]:
            return list(dependency_edges(package))

        maps: dict[str, Any] = {}
        affected_targets: set[str] = set()
        for root in sorted(roots):
            direct = set(dependencies(root))
            parents: dict[str, str | None] = {root: None}
            queue: deque[str] = deque([root])
            while queue:
                current = queue.popleft()
                for dependency in dependencies(current):
                    if dependency in parents:
                        continue
                    parents[dependency] = current
                    queue.append(dependency)
            matches = sorted(targets.intersection(parents))
            affected_targets.update(matches)
            maps[root] = {
                "game_package_count_including_root": len(parents),
                "direct_game_dependency_count": len(direct),
                "untracked_dependency_count": len(matches),
                "untracked_dependencies": [
                    {
                        "package": target,
                        "source": target_sources[target],
                        "direct": target in direct,
                        "direct_edge_types": dependency_edges(root).get(target, []),
                        "witness": witness(parents, edge_cache, target),
                    }
                    for target in matches
                ],
            }

        unmatched = sorted(targets - affected_targets)
        target_artifacts = []
        for target in sorted(targets):
            source = target_sources[target]
            path = repo / source
            target_artifacts.append(
                {
                    "package": target,
                    "source": source,
                    "exists": path.is_file(),
                    "tracked": source in tracked,
                    "artifact": artifact(path) if path.is_file() else None,
                }
            )

        recorded_artifacts = [
            package_report["inputs"]["package_log"],
            package_report["inputs"]["iostore_response"],
            package_report["inputs"]["default_game_ini"],
            package_report["build"]["root_executable"],
            package_report["build"]["runtime_executable"],
            *package_report["build"]["containers"],
        ]
        bound_artifacts = []
        for recorded in recorded_artifacts:
            path = Path(recorded["path"])
            current = artifact(path) if path.is_file() else None
            bound_artifacts.append(
                {
                    "recorded": recorded,
                    "current": current,
                    "hash_matches": current is not None
                    and current["sha256"] == recorded["sha256"],
                }
            )

        checks = {
            "package_mechanics_pass": package_report.get("result") == "PASS",
            "package_provenance_is_fail": package_report.get("g_build_provenance", {}).get(
                "status"
            )
            == "FAIL",
            "exact_eight_roots": roots == EXPECTED_ROOTS and len(roots) == 8,
            "untracked_target_count_matches_report": len(targets)
            == int(package_report["cook"]["untracked_source_package_count"]),
            "all_roots_traversed": set(maps) == EXPECTED_ROOTS,
            "all_target_sources_exist": all((repo / source).is_file() for source in target_sources.values()),
            "all_targets_currently_untracked": all(not row["tracked"] for row in target_artifacts),
            "package_artifact_bindings_current": all(
                row["hash_matches"] for row in bound_artifacts
            ),
        }
        ok = all(checks.values())
        result.update(
            {
                "result": "PASS" if ok else "FAIL",
                "ok": ok,
                "engine_version": unreal.SystemLibrary.get_engine_version(),
                "checks": checks,
                "input": {
                    "path": str(package_report_path),
                    "sha256": sha256(package_report_path),
                    "bound_artifacts": bound_artifacts,
                },
                "dependency_query": {
                    "on_disk_only": True,
                    "game_package_references": True,
                    "editor_only_package_references": False,
                    "hard_and_soft_queried_separately": True,
                    "searchable_names": False,
                    "management_references": False,
                },
                "root_count": len(roots),
                "target_count": len(targets),
                "affected_target_count": len(affected_targets),
                "unmatched_target_count": len(unmatched),
                "unmatched_targets": [
                    {"package": target, "source": target_sources[target]}
                    for target in unmatched
                ],
                "target_artifacts": target_artifacts,
                "island_map": artifact(
                    repo / "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_Island.umap"
                ),
                "maps": maps,
                "g_build_provenance": {
                    "status": "FAIL",
                    "reason": (
                        f"{len(targets)} cooked source packages remain untracked; "
                        f"{len(affected_targets)} are reachable from explicit root maps"
                    ),
                },
            }
        )
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        unreal.log_error(result["error"])

    write_json(output_path, result)
    unreal.log(
        "P0_J1_DEPENDENCY_AUDIT result={} targets={} affected={} unmatched={} output={}".format(
            result["result"],
            result.get("target_count", 0),
            result.get("affected_target_count", 0),
            result.get("unmatched_target_count", 0),
            output_path,
        )
    )
    if not result["ok"]:
        raise RuntimeError(result.get("error", "dependency audit checks failed"))


if __name__ == "__main__":
    main()
