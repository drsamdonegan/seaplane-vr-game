"""Reviewed L1 MCP import; no actors, runtime assembly or canonical evidence changes.

The explicit profile derives from the pinned, independently verified recovered FBX.
P0 helpers supply the exact Interchange pipeline and readback without running P0.
"""
from __future__ import annotations
import datetime
import importlib.util
import os
from pathlib import Path
import re
import traceback
import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, HERE / filename)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


common = module("seaplane_import_common", "import_s21.py")
contract = module("seaplane_aircraft_contract", "aircraft_import_profile.py")
PROFILE = HERE / "aircraft_profiles" / "s21_l1_recovered.json"
SOURCE = ROOT / "artifacts" / "aircraft" / contract.PROFILE_ID
DEST_DIR = ROOT / "unreal/SeaplaneVR/Content/SeaplaneVR/Aircraft/S21_L1"
EVIDENCE = Path(os.environ.get("SEAPLANE_AIRCRAFT_IMPORT_EVIDENCE", ROOT / "gates/aircraft_import_l1.json"))
common.DEST = contract.DESTINATION
common.DEST_DIR = str(DEST_DIR)
common.FBX = str(SOURCE / "S21_L1_cockpit_recovered.fbx")
RECOVERY = ROOT / "docs/audits/2026-09-05-l1-import/first-import-builder.json"
RECOVERY_SHA = "e44cd680b65e7784d4465c3b3aa49dfc135175b0c26c210ecbbffa62ae5744c1"


def canonical_meshes(meshes, profile):
    common.require(set(meshes) == set(profile["asset_names"].values()), "unexpected imported Geometry names")
    return {name: meshes[asset] for name, asset in profile["asset_names"].items()}


def recovery_proof(files, assets, source_hashes):
    """Recover only the exact saved packages from the retained first failed call."""
    common.require(contract.sha(RECOVERY) == RECOVERY_SHA, "first-import receipt bytes changed")
    old = contract.load(RECOVERY)
    common.require(old["error"] == "import produced no persisted package for AileronL"
                   and old["result"] == "FAIL" and old["pre_files"] == [] and old["registry_before"] == [],
                   "unexpected first-import failure")
    common.require(files == old["post_files"] and len(files) == len(assets) == 32,
                   "partial import packages changed; refusing recovery")
    for name in contract.PINS:
        relative = str((SOURCE / name).relative_to(ROOT))
        common.require(old["source_hashes"][relative] == source_hashes[relative], "recovery source identity changed")
    common.require(old["source_hashes"][str((HERE / "import_s21.py").relative_to(ROOT))]
                   == source_hashes[str((HERE / "import_s21.py").relative_to(ROOT))], "Interchange implementation changed")
    return {"receipt_sha256": RECOVERY_SHA, "exact_saved_packages": 32, "original_destination_empty": True}


def verify(meshes, assets, profile, metadata):
    require = common.require
    require(set(meshes) == set(profile["meshes"]), "expected exact 28 render meshes")
    material_assets = sorted(row["name"] for row in assets if row["class"] in ("Material", "MaterialInstanceConstant"))
    require(material_assets == profile["materials"], "expected exact four material assets")
    require(len(assets) == 32 and all(row["class"] in ("StaticMesh", "Material", "MaterialInstanceConstant") for row in assets), "unexpected destination assets/helpers")
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    require(editor is not None, "StaticMeshEditorSubsystem is required for section assignment readback")
    rows, assembled = {}, []
    for name, target in profile["meshes"].items():
        mesh = meshes[name]
        bounds = common.mesh_bounds(mesh)
        collision = common.collision_facts(mesh)
        sections = int(mesh.get_num_sections(0))
        slots = common.material_slots(mesh)
        roles = []
        for section in range(sections):
            slot = int(editor.get_lod_material_slot(mesh, 0, section))
            require(0 <= slot < len(slots), name + " invalid section material index")
            material = slots[slot]["material"]
            require(material is not None and material.rsplit(".", 1)[0].rsplit("/", 1)[0] == common.DEST,
                    name + " section references material outside L1 destination")
            roles.append(material.rsplit(".", 1)[-1])
        require(sections == target["sections"] and sorted(roles) == sorted(target["material_triangles"]), name + " section/material role mismatch")
        require(int(mesh.get_num_lods()) == 1, name + " unexpected LOD count")
        require(int(mesh.get_num_triangles(0)) == target["triangles"], name + " render triangle mismatch")
        require(not bool(mesh.get_editor_property("nanite_settings").get_editor_property("enabled")), name + " Nanite must remain disabled")
        require(common.object_path(mesh).split(".", 1)[0].rsplit("/", 1)[0] == common.DEST, name + " wrong package directory")
        require(common.import_sources(mesh) == [os.path.normcase(os.path.abspath(common.FBX))], name + " wrong imported FBX")
        common.validate_local_bound(name, bounds, target["local_bounds_cm"])
        expected_collision = int(target["collision"] is not None)
        require(collision["simple_count"] == expected_collision and collision["convex_count"] == expected_collision,
                name + " named UCX count mismatch")
        require("USE_COMPLEX_AS_SIMPLE" not in collision["complexity"].upper(), name + " complex-as-simple refused")
        if expected_collision:
            common.validate_local_bound(name + " named UCX", collision["convex_bounds"][0], target["collision"]["bounds_cm"])
            element = list(mesh.get_editor_property("body_setup").get_editor_property("agg_geom").get_editor_property("convex_elems"))[0]
            block = re.search(r"VertexData=\((.*?)\),IndexData=", str(element.export_text()))
            require(block is not None, name + " missing UCX vertex evidence")
            vertices = sorted([[float(v) for v in row] for row in re.findall(
                r"\(X=([-+0-9.eE]+),Y=([-+0-9.eE]+),Z=([-+0-9.eE]+)\)", block.group(1))])
            expected_vertices = target["collision"]["vertices_cm"]
            require(len(vertices) == len(expected_vertices) and all(
                abs(a - b) <= 0.5 for actual, expected in zip(vertices, expected_vertices) for a, b in zip(actual, expected)),
                name + " named UCX vertex geometry mismatch")
        require(common.object_path(mesh).rsplit(".", 1)[-1] == profile["asset_names"][name], name + " Geometry asset identity mismatch")
        if metadata is not None:
            require(common.mesh_has_current_metadata(mesh, metadata), name + " provenance mismatch")
        origin = profile["identities"][name]["world_origin_cm"]
        assembled += [[origin[i] + bounds[key][i] for i in range(3)] for key in ("min_cm", "max_cm")]
        rows[name] = {"bounds": bounds, "collision": collision, "material_slots": slots,
                      "section_roles": roles, "triangles": int(mesh.get_num_triangles(0))}
    total_bounds = contract.bounds(assembled)
    common.validate_local_bound("assembled", {"min_cm": total_bounds["min"], "max_cm": total_bounds["max"]}, profile["assembled_bounds_cm"])
    return {"static_mesh_count": len(rows), "render_triangles": sum(row["triangles"] for row in rows.values()),
            "meshes": rows, "assembled_bounds_cm": total_bounds,
            "checks": {"exact_inventory": True, "source_derived_local_bounds": True,
                       "source_triangle_counts": True, "section_material_roles": True,
                       "named_ucx_source_bounds": True, "current_metadata": metadata is not None},
            "limits": profile["limitations"] + ["Section triangle distribution and imported normal/tangent fidelity require further engine inspection."]}


def main():
    evidence = {"schema_version": 1, "profile_id": contract.PROFILE_ID, "ok": False,
                "result": "FAIL", "acceptance_eligible": False, "destination": common.DEST,
                "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        profile = contract.validated_profile(SOURCE, PROFILE)
        sources = [Path(__file__), HERE / "import_s21.py", HERE / "aircraft_import_profile.py", HERE / "aircraft_fbx_names.py", PROFILE, RECOVERY]
        source_hashes = {str(path.relative_to(ROOT)): contract.sha(path) for path in sources}
        source_hashes.update({str((SOURCE / name).relative_to(ROOT)): contract.sha(SOURCE / name) for name in contract.PINS})
        metadata = {"SeaplaneVR.ImportSchema": contract.PROFILE_ID,
                    "SeaplaneVR.ImportContractSha256": contract.sha(PROFILE),
                    "SeaplaneVR.SourceFbxSha256": contract.sha(common.FBX),
                    "SeaplaneVR.SourceReportSha256": contract.sha(SOURCE / profile["sidecar"]),
                    "SeaplaneVR.ImporterInputsSha256": __import__("hashlib").sha256(contract.encoded(source_hashes)).hexdigest()}
        before_files = common.file_inventory()
        meshes_before, assets_before = common.asset_inventory()
        evidence.update(source_hashes=source_hashes, pre_files=before_files, registry_before=assets_before,
                        engine_version=str(unreal.SystemLibrary.get_engine_version()))
        current = set(meshes_before) == set(profile["asset_names"].values()) and all(common.mesh_has_current_metadata(m, metadata) for m in meshes_before.values())
        if not current:
            if assets_before:
                proof = recovery_proof(before_files, assets_before, source_hashes)
                meshes, assets = meshes_before, assets_before
                evidence.update(action="recover_exact_first_import", recovery_proof=proof)
            else:
                feature = common.enable_interchange_fbx()
                override, pipeline = common.get_fbx_pipeline()
                paths = common.import_fbx(override)
                evidence.update(action="imported", feature_flag=feature, pipeline=pipeline, imported_paths=paths)
                meshes, assets = common.asset_inventory()
                proof = common.prove_import_replacement(sorted(profile["asset_names"].values()), before_files, common.file_inventory(), paths)
                evidence.update(replacement_proof=proof)
            # Full source/geometry/collision readback precedes every provenance save.
            evidence["before_metadata_verification"] = verify(canonical_meshes(meshes, profile), assets, profile, None)
            common.require(source_hashes == {relative: contract.sha(ROOT / relative) for relative in source_hashes}, "input bytes changed before provenance save")
            if assets_before:
                common.require(common.file_inventory() == before_files, "partial packages changed before provenance save")
            common.stamp_mesh_metadata(meshes, metadata)
        else:
            meshes, assets = meshes_before, assets_before
            evidence.update(action="noop")
        result = verify(canonical_meshes(meshes, profile), assets, profile, metadata)
        contract.validated_profile(SOURCE, PROFILE)
        common.require(source_hashes == {relative: contract.sha(ROOT / relative) for relative in source_hashes}, "input bytes changed during import")
        post_files = common.file_inventory()
        common.require(bool(post_files), "no persisted L1 packages")
        if current:
            common.require(post_files == before_files, "L1 no-op changed saved asset bytes")
        evidence.update(ok=True, result="PASS", verification=result, post_files=post_files,
                        idempotent_noop=current, registry_assets=assets)
    except Exception as error:
        evidence.update(error=str(error), traceback=traceback.format_exc(), post_files=common.file_inventory())
        raise
    finally:
        common.write_json(str(EVIDENCE), evidence)
        print("S21_L1_IMPORT_%s evidence=%s" % (evidence["result"], EVIDENCE))


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
