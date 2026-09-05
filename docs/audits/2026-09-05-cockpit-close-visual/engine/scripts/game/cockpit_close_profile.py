"""Pinned five-part visual derivative; standard-library-only engine/host contract."""
from pathlib import Path
import hashlib
import json
import math

ROOT = Path(__file__).resolve().parents[2]
SOURCE_REL = "docs/audits/2026-09-05-cockpit-close-visual"
CANDIDATE_SHA = "5d785f3ab41a5b107eadebc6998794f102c92db1e0155a132b2ca0c2b9ccb544"
DEST = "/Game/SeaplaneVR/Aircraft/CockpitClose_V1"
PARTS = ("CockpitWell", "Panel", "Seat", "Stick", "Throttle")
ROLES = ("PanelPaint", "InteriorPaint", "Leather", "Steel", "Dial", "Markings", "Red", "GripRubber")
SCHEMA = "cockpit-close-import-v1"


def require(value, message):
    if not value:
        raise RuntimeError(message)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def relative(base, name):
    require(isinstance(name, str) and name and not Path(name).is_absolute(), "expected relative source path")
    path = (base / name).resolve()
    require(path.is_relative_to(base.resolve()) and path.is_file(), "source missing/outside pinned bundle: " + name)
    with path.open("rb") as stream:
        require(not stream.read(80).startswith(b"version https://git-lfs.github.com"), "unmaterialized LFS source: " + name)
    return path


def validate(root=ROOT):
    root = Path(root).resolve()
    source = root / SOURCE_REL
    pins = {}

    def pin(base, name, expected):
        path = relative(base, name)
        require(sha(path) == expected, "frozen cockpit source differs: " + name)
        pins[path.relative_to(root).as_posix()] = expected
        return path

    candidate = load(pin(source, "candidate.json", CANDIDATE_SHA))
    require(candidate["selected_cycle"] == 3 and candidate["status"] == "RETAINED_VISUAL_SOURCE_CANDIDATE"
            and candidate["acceptance_eligible"] is False, "wrong retained visual candidate")
    exports = load(pin(source, candidate["export_profile"], candidate["export_profile_sha256"]))
    verified = load(pin(source, candidate["export_verification"], candidate["export_verification_sha256"]))
    materials = load(pin(source, candidate["material_parameters"], candidate["material_parameters_sha256"]))["materials"]
    pin(source, candidate["source_profile"], candidate["source_profile_sha256"])
    pin(source, candidate["source_blend"], candidate["source_blend_sha256"])
    pin(source, "export_visual.py", exports["exporter_sha256"])
    require(exports["status"] == "EXPORTED_REOPENED_VISUAL_SOURCE_UNCHANGED"
            and exports["source_blend_sha256"] == candidate["source_blend_sha256"], "export source differs")
    require(verified["status"] == "PASS_PERSISTED_VISUAL_SOURCE_ONLY"
            and verified["exports_json_sha256"] == candidate["export_profile_sha256"], "source export verification differs")
    require(set(materials) == set(ROLES), "expected exact eight named PBR roles")
    for role, values in materials.items():
        require(len(values["color"]) == 3 and all(math.isfinite(x) and 0 <= x <= 1 for x in values["color"]), role + " color invalid")
        require(all(math.isfinite(values[k]) and 0 <= values[k] <= 1 for k in ("roughness", "metallic")), role + " PBR invalid")
    parts = {row["part"]: dict(row) for row in candidate["changed_parts"]}
    exported = {row["part"]: row for row in exports["exports"]}
    checked = {row["part"]: row for row in verified["parts"]}
    require(len(parts) == len(candidate["changed_parts"]) == len(exported) == len(checked) == 5
            and set(parts) == set(exported) == set(checked) == set(PARTS), "five canonical source identities required")
    for name, row in parts.items():
        require(all(row[k] == value for k, value in exported[name].items()), name + " export/candidate mismatch")
        require(row["model_geometry"] == name and row["model_transform"] == "identity"
                and row["geometry_space"] == "part-local centimetres, X forward Y left Z up"
                and row["lod_count"] == 1 and row["uv_channels"] == 0 and row["collision"] is None, name + " visual frame differs")
        pin(source / "cycle-3", row["file"], row["sha256"])
        pin(source / "cycle-3", row["expected_arrays"], row["expected_arrays_sha256"])
        origin = row["source_root_origin_cm"]
        require(row["unreal_root_origin_cm"] == [origin[0], -origin[1], origin[2]], name + " Y conversion differs")
        require(row["unreal_hull_origin_cm"] == [origin[0], -origin[1], origin[2] - 15.000000953674316], name + " Hull frame differs")
        require(set(row["used_material_slots"]) == set(row["material_triangle_counts"])
                and len(row["used_material_slots"]) == row["used_material_sections"]
                and sum(row["material_triangle_counts"].values()) == row["triangles"]
                and all(x > 0 for x in row["material_triangle_counts"].values()), name + " used sections differ")
        allowed = {"M_Cockpit_" + role for role in ROLES}
        require(set(row["material_slots"]) <= allowed and set(row["used_material_slots"]) <= set(row["material_slots"]), name + " unknown role")
        facts = checked[name]
        require(facts["triangles"] == row["triangles"] and facts["source_fbx_sha256"] == row["sha256"]
                and facts["used_material_sections"] == row["used_material_sections"] and facts["allfinite"], name + " source facts differ")
        minimum, maximum = facts["bounds_local_cm"]
        row["unreal_bounds_cm"] = [[minimum[0], -maximum[1], minimum[2]], [maximum[0], -minimum[1], maximum[2]]]
    require(parts["Throttle"]["unreal_hull_origin_cm"][1] == -45, "throttle already left: reject a second handedness shift")
    require(sum(r["triangles"] for r in parts.values()) == 28665
            and sum(r["used_material_sections"] for r in parts.values()) == 17, "five-part totals differ")
    return {"schema": SCHEMA, "destination": DEST, "source_pins": pins, "parts": parts, "materials": materials,
            "material_recipe": "exact-linear-base-metallic-roughness-v1; generated grain/bump pending",
            "component_placement": "not performed; choose explicit Unreal-root OR Hull-relative origin once"}


def identity(profile):
    # Stable authored assets identity. Execution code/DLL hashes belong to receipts,
    # so a rebuild alone cannot demand destruction of unchanged derivative assets.
    return hashlib.sha256(json.dumps(profile, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def verify_summary(row, facts):
    """Native summary acceptance only; never substitutes for corner correspondence."""
    name = row["part"]
    require(facts["path"] == DEST + "/" + name + "." + name, name + " path/model differs")
    require(facts["lods"] == 1 and facts["triangles"] == row["triangles"], name + " triangles/LODs differ")
    require(facts["uv_channels"] in (0, 1) and not facts["nanite"], name + " UV/Nanite differs")
    require(facts["simple_count"] == 0 and "USE_COMPLEX_AS_SIMPLE" not in facts["complexity"].upper(), name + " gained collision")
    require(len(facts["bounds_cm"]) == 2, name + " bounds missing")
    for actual, expected in zip(facts["bounds_cm"], row["unreal_bounds_cm"]):
        require(len(actual) == 3 and all(math.isfinite(a) for a in actual)
                and max(abs(a-b) for a,b in zip(actual, expected)) <= .02, name + " local axes/units/bounds differ")
    names = [slot["slot_name"] for slot in facts["slots"]]
    require(len(names) == len(set(names)) and set(row["used_material_slots"]) <= set(names) <= set(row["material_slots"]), name + " unknown/missing slot")
    for slot in facts["slots"]:
        require(slot["material"] == DEST + "/" + slot["slot_name"] + "." + slot["slot_name"], name + " material binding differs")
    sections = facts["sections"]
    require(len(sections) == row["used_material_sections"] and [r["index"] for r in sections] == list(range(len(sections))), name + " section inventory differs")
    require(all(r["collision"] is False for r in sections), name + " section collision enabled")
    require(sorted(r["slot_name"] for r in sections) == sorted(row["used_material_slots"]), name + " used section role identities differ")
    return True
