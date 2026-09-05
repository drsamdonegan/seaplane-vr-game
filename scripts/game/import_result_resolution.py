"""Resolve only the UObject references returned by one current import task.

This module has no Unreal dependency. The caller supplies the StaticMesh class and keeps
the returned object references out of its JSON report. Asset inventories and diagnostic
``imported_object_paths`` are deliberately not inputs to the resolver.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import json


class ImportResultResolutionError(RuntimeError):
    def __init__(self, facts: dict):
        self.facts = facts
        super().__init__("imported mesh resolution failed: " + json.dumps(facts, sort_keys=True))


def resolve_import_task(task, destination: str, source_stem: str,
                        expected_names: list[str], static_mesh_type: type) -> tuple[dict, dict]:
    """Return (expected-name -> (full-path, current-object), JSON-only facts), or fail.

    One known source prefix may be removed, exactly once. Distinct aliases are ambiguous;
    repeated references to the same full UObject path are not distinct candidates. Every
    returned static mesh must be a direct child of this task's destination, even when a
    complete valid set is also returned. Non-mesh objects are recorded, never selected.
    """
    if (not destination.startswith("/") or destination.endswith("/") or
            any(part in {"", ".", ".."} for part in destination.split("/")[1:]) or
            any(char in destination for char in ".:\\")):
        raise ValueError("invalid import destination: " + destination)
    if not source_stem or any(char in source_stem for char in "/.:\\"):
        raise ValueError("invalid source stem: " + source_stem)
    if (not expected_names or any(not isinstance(name, str) or not name or
            any(char in name for char in "/.:\\") for name in expected_names)):
        raise ValueError("expected mesh names must be nonempty object names")
    if len(expected_names) != len(set(expected_names)):
        raise ValueError("expected mesh names must be unique")

    expected = sorted(expected_names)
    facts = {
        "provenance": "AssetImportTask.get_objects",
        "destination": destination,
        "source_stem": source_stem,
        "expected_names": expected,
        "returned_object_count": None,
        "returned_objects": [],
        "duplicate_object_paths": [],
        "static_mesh_count": 0,
        "resolved": {},
        "missing": expected.copy(),
        "ambiguous": [],
        "unexpected": [],
        "out_of_destination": [],
        "invalid_returned_objects": [],
        "alias_conflicts": [],
    }
    try:
        # No compatibility or inventory fallback: a failed/empty current result fails.
        objects = list(task.get_objects() or [])
    except Exception as exc:
        facts["get_objects_error"] = type(exc).__name__ + ": " + str(exc)
        raise ImportResultResolutionError(facts) from exc
    facts["returned_object_count"] = len(objects)

    by_path = {}
    counts = Counter()
    for index, obj in enumerate(objects):
        try:
            path = str(obj.get_path_name())
            name = str(obj.get_name())
            is_mesh = isinstance(obj, static_mesh_type)
            row = {"path": path, "name": name,
                   "class": type(obj).__name__, "static_mesh": is_mesh}
        except Exception as exc:
            facts["invalid_returned_objects"].append(
                {"index": index, "error": type(exc).__name__ + ": " + str(exc)})
            continue
        counts[path] += 1
        if path in by_path:
            # UObject paths are identities; conflicting descriptors must never be collapsed.
            if by_path[path][0] != row:
                facts["invalid_returned_objects"].append(
                    {"path": path, "error": "conflicting descriptors for one UObject path"})
            continue
        by_path[path] = (row, obj)

    facts["returned_objects"] = [by_path[path][0] for path in sorted(by_path)]
    facts["duplicate_object_paths"] = [
        {"path": path, "occurrences": count} for path, count in sorted(counts.items()) if count > 1]
    candidates = defaultdict(list)
    expected_set = set(expected)
    prefix = source_stem + "_"
    for path, (row, obj) in sorted(by_path.items()):
        if not row["static_mesh"]:
            continue
        facts["static_mesh_count"] += 1
        name = row["name"]
        package, dot, object_name = path.partition(".")
        parent, slash, package_name = package.rpartition("/")
        if (not dot or not slash or object_name != name or package_name != name or
                any(char in name for char in "/.:\\") or not name):
            facts["invalid_returned_objects"].append(
                {"path": path, "name": name, "error": "not a top-level static mesh object path"})
            continue
        if parent != destination:
            facts["out_of_destination"].append({"path": path, "package_parent": parent})
            continue
        aliases = {name}
        if name.startswith(prefix):
            aliases.add(name[len(prefix):])
        matches = sorted(aliases & expected_set)
        if not matches:
            facts["unexpected"].append({"path": path, "name": name})
        elif len(matches) > 1:
            facts["alias_conflicts"].append({"path": path, "expected_names": matches})
        else:
            candidates[matches[0]].append((path, obj))

    resolved = {}
    for name in expected:
        matches = candidates[name]
        if len(matches) == 1:
            resolved[name] = matches[0]
        elif len(matches) > 1:
            facts["ambiguous"].append({"name": name, "paths": [path for path, _ in matches]})
    facts["missing"] = [name for name in expected if not candidates[name]]
    facts["resolved"] = {name: path for name, (path, _) in resolved.items()}
    if (not facts["static_mesh_count"] or any(facts[key] for key in (
            "missing", "ambiguous", "unexpected", "out_of_destination",
            "invalid_returned_objects", "alias_conflicts"))):
        raise ImportResultResolutionError(facts)
    return resolved, facts
