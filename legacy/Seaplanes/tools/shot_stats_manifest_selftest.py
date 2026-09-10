#!/usr/bin/env python3
"""Focused regression tests for shot_stats.py's fail-closed capture manifest."""

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

import shot_stats


def fingerprint(manifest):
    identity = manifest["content_identity"]
    lines = [f"bundle_id={identity['bundle_id']}"]
    lines.extend(
        f"{row['label']}={row['sha256'].upper()}"
        for row in sorted(identity["inputs"], key=lambda row: row["label"])
    )
    identity["sha256"] = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest().upper()


def make_fixture(shots_dir):
    game_root = shots_dir.parent.parent
    engine_root = game_root / "UE" / "Engine"
    names = [f"ue0{i + 1}-test" for i in range(3)]
    references = {name: f"reference-{index}.png" for index, name in enumerate(names)}
    labels = sorted(shot_stats.REQUIRED_CAPTURE_INPUTS) + [
        "config/DefaultEngine.ini", "content/Material.uasset",
        "content/SeaplaneVR/Maps/L_Island.umap"]
    labels += [f"shot_spec_SEQ_{i}" for i in range(3)]
    labels += [f"shot_sequence_SEQ_{i}" for i in range(3)]
    labels += [f"content/SeaplaneVR/Cinematics/SEQ_{i}.uasset" for i in range(3)]
    labels += [f"shot_reference_{name}" for name in names]

    core_paths = {
        "bundle_manifest": game_root / "artifacts" / "island" / "island-test" / "manifest.json",
        "capture_script": game_root / "scripts" / "game" / "capture_shots.ps1",
        "editor_exe": engine_root / "Binaries" / "Win64" / "UnrealEditor.exe",
        "engine_build_version": engine_root / "Build" / "Build.version",
        "engine_ini": game_root / "unreal" / "SeaplaneVR" / "Config" / "DefaultEngine.ini",
        "environment": game_root / "scripts" / "game" / "env.json",
        "game_tunables": game_root / "scripts" / "game" / "game_tunables.json",
        "island_map": game_root / "unreal" / "SeaplaneVR" / "Content" / "SeaplaneVR" / "Maps" / "L_Island.umap",
        "make_shot_specs": game_root / "scripts" / "game" / "make_shot_specs.py",
        "material_build_foliage": game_root / "tools" / "unreal_art" / "build_foliage.py",
        "material_build_rock": game_root / "tools" / "unreal_art" / "build_rock.py",
        "material_build_water": game_root / "tools" / "unreal_art" / "build_water2.py",
        "project": game_root / "unreal" / "SeaplaneVR" / "SeaplaneVR.uproject",
        "runtime_module": game_root / "unreal" / "SeaplaneVR" / "Binaries" / "Win64" / "UnrealEditor-SeaplaneVR.dll",
        "shot_stats": Path(shot_stats.SCRIPT_PATH),
        "shots": game_root / "scripts" / "game" / "shots.json",
        "water_mpc_builder": game_root / "scripts" / "game" / "make_water_mpc.py",
    }

    def path_for(label, index):
        if label in core_paths:
            return core_paths[label]
        if label.startswith("content/"):
            return (game_root / "unreal" / "SeaplaneVR" / "Content" /
                    Path(*label[len("content/"):].split("/")))
        if label.startswith("config/"):
            return game_root / "unreal" / "SeaplaneVR" / "Config" / "DefaultEngine.ini"
        if label.startswith("shot_spec_"):
            return game_root / "scripts" / "game" / "specs" / (label[len("shot_spec_"):] + ".json")
        if label.startswith("shot_sequence_"):
            return (game_root / "unreal" / "SeaplaneVR" / "Content" / "SeaplaneVR" /
                    "Cinematics" / (label[len("shot_sequence_"):] + ".uasset"))
        if label.startswith("shot_reference_"):
            name = label[len("shot_reference_"):]
            return Path(shot_stats.ROOT) / "docs" / "reference" / "ideal" / references[name]
        return game_root / f"input-{index}.bin"

    rows = []
    for index, label in enumerate(labels):
        path = path_for(label, index)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            if label == "bundle_manifest":
                value = json.dumps({"build_id": "island-test"})
            elif label == "shots":
                value = json.dumps({"shots": {
                    name: {"ref_file": references[name]} for name in names}})
            elif label == "environment":
                value = json.dumps({"ue": str(engine_root), "proj": str(core_paths["project"])})
            else:
                value = label
            path.write_text(value, encoding="utf-8")
        rows.append({
            "label": label,
            "path": str(path),
            "sha256": shot_stats._sha256(path),
            "mtime_utc": dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).isoformat(),
        })
    by_label = {row["label"]: row for row in rows}
    shots = {}
    for index, name in enumerate(names):
        path = shots_dir / f"{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"validator fixture" + bytes([index]))
        shots[name] = {
            "png_sha256": shot_stats._sha256(path),
            "sequence": f"SEQ_{index}",
            "sequence_sha256": by_label[f"shot_sequence_SEQ_{index}"]["sha256"],
            "reference_sha256": by_label[f"shot_reference_{name}"]["sha256"],
        }
    manifest = {
        "schema_version": 2,
        "status": "PASS",
        "completed_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=1)).isoformat(),
        "content_identity": {
            "bundle_id": "island-test",
            "sha256": "",
            "content_root": str(game_root / "unreal" / "SeaplaneVR" / "Content"),
            "content_file_count": 5,
            "config_root": str(game_root / "unreal" / "SeaplaneVR" / "Config"),
            "config_file_count": 1,
            "inputs": rows,
        },
        "shots": shots,
    }
    fingerprint(manifest)
    (shots_dir / "_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return manifest, by_label, names


class CaptureManifestTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.saved_root = shot_stats.ROOT
        self.saved_script_path = shot_stats.SCRIPT_PATH
        docs_root = Path(self.temp.name) / "Seaplanes"
        shot_stats.ROOT = str(docs_root)
        shot_stats.SCRIPT_PATH = str(docs_root / "tools" / "shot_stats.py")
        Path(shot_stats.SCRIPT_PATH).parent.mkdir(parents=True, exist_ok=True)
        Path(shot_stats.SCRIPT_PATH).write_text("fixture", encoding="utf-8")
        self.root = Path(self.temp.name) / "game" / "renders" / "game"
        self.manifest, self.bindings, self.names = make_fixture(self.root)

    def tearDown(self):
        shot_stats.ROOT = self.saved_root
        shot_stats.SCRIPT_PATH = self.saved_script_path
        self.temp.cleanup()

    def write_manifest(self):
        (self.root / "_manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")

    def assert_rejected(self, fragment):
        with self.assertRaisesRegex(ValueError, fragment):
            shot_stats.validate_capture_manifest(str(self.root))

    def test_current_manifest_passes(self):
        shot_stats.validate_capture_manifest(str(self.root))

    def test_missing_manifest_fails(self):
        (self.root / "_manifest.json").unlink()
        self.assert_rejected("missing")

    def test_malformed_manifest_fails(self):
        (self.root / "_manifest.json").write_text("{broken", encoding="utf-8")
        self.assert_rejected("cannot read")

    def test_changed_input_fails(self):
        Path(self.bindings["game_tunables"]["path"]).write_text("changed", encoding="utf-8")
        self.assert_rejected("input hash is stale")

    def test_binding_from_another_checkout_fails(self):
        row = self.bindings["game_tunables"]
        copied = Path(self.temp.name) / "other-checkout" / "game_tunables.json"
        copied.parent.mkdir(parents=True, exist_ok=True)
        copied.write_bytes(Path(row["path"]).read_bytes())
        row["path"] = str(copied)
        self.write_manifest()
        self.assert_rejected("outside the current checkout")

    def test_changed_output_fails(self):
        (self.root / f"{self.names[0]}.png").write_bytes(b"changed")
        self.assert_rejected("shot hash is stale")

    def test_added_content_sidecar_fails(self):
        content_root = Path(self.manifest["content_identity"]["content_root"])
        (content_root / "Material.ubulk").write_bytes(b"new sidecar")
        self.assert_rejected("Content inventory is stale")

    def test_added_config_file_fails(self):
        config_root = Path(self.manifest["content_identity"]["config_root"])
        (config_root / "Added.ini").write_text("[Added]", encoding="utf-8")
        self.assert_rejected("Config inventory is stale")

    def test_added_output_fails(self):
        (self.root / "unbound.png").write_bytes(b"unbound")
        self.assert_rejected("PNG inventory is stale")

    def test_substituted_shot_names_fail(self):
        old_name, new_name = self.names[0], "ue09-substitute"
        self.manifest["shots"][new_name] = self.manifest["shots"].pop(old_name)
        (self.root / f"{old_name}.png").rename(self.root / f"{new_name}.png")
        self.write_manifest()
        self.assert_rejected("shot keys disagree")

    def test_wrong_bundle_id_fails(self):
        self.manifest["content_identity"]["bundle_id"] = "wrong-island"
        fingerprint(self.manifest)
        self.write_manifest()
        self.assert_rejected("outside the current checkout|bundle build_id does not match")

    def test_postdated_input_fails(self):
        path = Path(self.bindings["game_tunables"]["path"])
        completed = dt.datetime.fromisoformat(self.manifest["completed_at"]).timestamp()
        os.utime(path, (completed + 10, completed + 10))
        self.assert_rejected("input postdates")

    def test_postdated_output_fails(self):
        path = self.root / f"{self.names[0]}.png"
        completed = dt.datetime.fromisoformat(self.manifest["completed_at"]).timestamp()
        os.utime(path, (completed + 10, completed + 10))
        self.assert_rejected("shot postdates")


if __name__ == "__main__":
    unittest.main(verbosity=2)
