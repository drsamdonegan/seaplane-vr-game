"""Stable authored fixture identity; execution provenance remains per-run evidence."""
from pathlib import Path
import hashlib
import json

ARCHIVE = "docs/audits/2026-09-05-journey-client-fixture/failed-create-5"
MANIFEST_SHA = "8d5e5edc7e4c354839b25856e98572e91864f48c322ef6309d59fd7448228ff5"
BUILDER_SHA = "e9914ea7f0177a4fb53782d1efebc70eba8f529c469cb30f6338e974cd42cee9"
MAP_REL = "unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_JourneyClientFixture.umap"
DATA_REL = "unreal/SeaplaneVR/Content/SeaplaneVR/Fixtures/Journey/DA_JourneyFixtureAircraft.uasset"
MAP_SHA = "7cca609f9854889e6fc4ad0d5b3dd484674f8dd9b3bac2a7b8a772b1f24ab7f8"
DATA_SHA = "d4530e1e456abdb29bd7ca310c7543ba85f52968739b30ea4a92f4ce4a17e8a9"
LEGACY_PROFILE_SHA = "b2260ac34b2a4ca736cd99d995b31827ca7f3037d8355c101188f25f5c90d4b7"


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def authored(profile, defaults):
    expected = {"schema", "map", "blueprint", "units", "sea_level_cm", "runtime_profile", "runtime_profile_sha256", "visual_relative_cm",
                "anchors", "aircraft_world", "player_start_world", "traversal", "mooring", "supports", "clearance_receipt", "frozen_assets", "frozen_files"}
    margin = profile.get("player_start_clearance")
    if margin is not None:
        expected.add("player_start_clearance")
        require(set(margin) == {"schema","source_location_cm","runtime_offset_cm","editor_probe_sha256","client_spawn_acceptance"}
            and margin["schema"] == "fixture-spawn-clearance-v1" and margin["runtime_offset_cm"] == [0.,0.,2.]
            and margin["client_spawn_acceptance"] is False, "Unreviewed fixture spawn clearance")
        require(profile["player_start_world"]["location_cm"] == [a+b for a,b in zip(margin["source_location_cm"],margin["runtime_offset_cm"])],
            "Runtime spawn must equal source approach plus measured margin")
    require(set(profile) == expected, "Review changed derived-profile fields before defining authored identity")
    require(set(profile["mooring"]) == {"component_tag", "socket_name", "in_physics", "reload_receipt"}, "Unexpected mooring identity fields")
    require(profile["schema"] == "seaplane-journey-client-fixture-v2", "Wrong fixture identity schema")
    values = {key: profile[key] for key in ("map", "blueprint", "units", "sea_level_cm", "runtime_profile_sha256", "visual_relative_cm",
              "anchors", "aircraft_world", "player_start_world", "traversal", "frozen_assets")}
    values.update(schema="journey-fixture-authored-identity-v1", compiled_aircraft_defaults=defaults,
                  mooring={key: profile["mooring"][key] for key in ("component_tag", "socket_name", "in_physics")},
                  supports=sorted(profile["supports"], key=lambda row: row["name"]))
    if margin is not None:
        values.update(schema="journey-fixture-authored-identity-v2", player_start_clearance=margin)
    return values


def legacy_archive(root):
    """Read the exact saved full scene's failed reload evidence; never recover/delete."""
    root = Path(root)
    folder = root / ARCHIVE
    manifest_path = folder / "manifest.json"
    require(sha(manifest_path) == MANIFEST_SHA, "Saved fixture legacy archive manifest changed")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    require(manifest["status"] == "PARKED_RELOADED_MOORING_REFERENCE_NULL"
            and manifest["actual_creation_cycles"] == 3 and manifest["acceptance_eligible"] is False
            and len(manifest["payloads"]) == 7, "Wrong saved full-fixture archive")
    files, records = [manifest_path], {}
    for row in manifest["payloads"]:
        path = (folder / row["archive"]).resolve()
        require(path.is_relative_to(folder.resolve()) and row["source"] not in records, "Legacy archive path/source differs")
        require(path.stat().st_size == row["bytes"] and sha(path) == row["sha256"], "Legacy archive payload changed")
        files.append(path)
        records[row["source"]] = row
    key = "gates/mcp/p1j-client-fixture-create-5/builder.json"
    require(records[key]["sha256"] == BUILDER_SHA and records[MAP_REL]["sha256"] == MAP_SHA
            and records[DATA_REL]["sha256"] == DATA_SHA, "Legacy scene/builder byte identity differs")
    builder = json.loads((folder / records[key]["archive"]).read_text(encoding="utf-8-sig"))
    require(builder["schema"] == "journey-client-fixture-v2" and builder["result"] == "FAIL" and builder["ok"] is False
            and builder["action"] == "created" and builder["error"] == "Mooring source reference changed"
            and builder["profile_sha256"] == LEGACY_PROFILE_SHA
            and builder["mooring_assignment"]["immediate_pointer_and_socket_readback"] is True
            and builder["scene"]["support_count"] == 2, "Legacy failure did not retain the expected assembled scene")
    legacy_hash = hashlib.sha256(json.dumps(builder["derived_profile"], sort_keys=True, allow_nan=False).encode()).hexdigest()
    require(legacy_hash == LEGACY_PROFILE_SHA, "Legacy original full-binding digest differs")
    return builder, files


def verify_legacy(root, profile, defaults, identity_tags):
    require(identity_tags == ["journey-profile:" + LEGACY_PROFILE_SHA], "Unrecognized or ambiguous legacy fixture identity tag")
    builder, files = legacy_archive(root)
    require(sha(Path(root) / MAP_REL) == MAP_SHA and sha(Path(root) / DATA_REL) == DATA_SHA, "Legacy audit only permits the exact saved full fixture bytes")
    current = authored(profile, defaults)
    require(current == authored(builder["derived_profile"], builder["defaults"]), "Legacy authored geometry/assets/anchors/defaults differ from current expectations")
    return {"mode": "READ_ONLY_LEGACY_IDENTITY_RECOGNITION", "archive_manifest_sha256": MANIFEST_SHA,
            "legacy_execution_profile_sha256": LEGACY_PROFILE_SHA, "authored_identity_sha256": digest(current),
            "exact_saved_map_sha256": MAP_SHA, "exact_saved_data_sha256": DATA_SHA,
            "retagged_or_saved": False, "live_scene_checks_required": True}
