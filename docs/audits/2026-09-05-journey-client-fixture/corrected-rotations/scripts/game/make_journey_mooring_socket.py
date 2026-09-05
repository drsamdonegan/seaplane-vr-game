"""Fixed MCP recipe: a socket-only Hull derivative; never edit imported L1 assets.

Run through the registered Unreal MCP builder in the loaded project. APPLY creates
the absent derivative once; APPLY on an existing derivative and AUDIT are read-only.
An unexpected existing asset is refused, never repaired or overwritten. A later
fresh-editor AUDIT is required to prove reload; this script does not claim one.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import traceback

import unreal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROJECT = ROOT / "unreal/SeaplaneVR"
DEST = "/Game/SeaplaneVR/Aircraft/Journey/SM_S21_JourneyHull"
SOCKET_NAME = "MooringSocket"
MARKER = "SOCKET_Mooring"
SCHEMA = "journey-mooring-socket-v1"
MODE = os.environ.get("SEAPLANE_JOURNEY_MOORING_MODE", "APPLY").upper()
EVIDENCE = Path(os.environ.get("SEAPLANE_JOURNEY_MOORING_EVIDENCE",
                              ROOT / "gates/journey_mooring_socket.json"))


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False,
                                    separators=(",", ":")).encode()).hexdigest()


def load_importer():
    # Its __main__ guard does not run: only the reviewed readback helpers load.
    spec = importlib.util.spec_from_file_location("journey_socket_l1_readback", HERE / "import_s21_l1.py")
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def asset_file(package):
    require(package.startswith("/Game/") and "." not in package, "invalid fixed package")
    return PROJECT / "Content" / (package[len("/Game/"):] + ".uasset")


def dirty_packages():
    library = unreal.EditorLoadingAndSavingUtils
    return sorted(str(p.get_path_name()) for p in
                  list(library.get_dirty_content_packages()) + list(library.get_dirty_map_packages()))


def derive_socket(profile):
    require(profile["source_unit_cm"] == 1, "source is not centimetres")
    hull, marker = (profile["identities"][name] for name in ("Hull", MARKER))
    require(hull["type"] == "MESH" and marker["type"] == "EMPTY", "source identity kind changed")
    for identity in (hull, marker):
        require(identity["rotation_deg"] == [0, 0, 0] and identity["scale"] == [1, 1, 1],
                "socket derivation supports only validated rigid, unrotated source identities")
        require(all(math.isfinite(v) for v in identity["world_origin_cm"]), "nonfinite source origin")
    # The profile already applies source->Unreal handedness and accumulates parents.
    # Keep full saved precision: marker world minus Hull world is mesh-local cm.
    # Do not subtract the rounded metre sidecar, bake a pivot, or rescale the mesh.
    local = [marker["world_origin_cm"][i] - hull["world_origin_cm"][i] for i in range(3)]
    return {"name": SOCKET_NAME, "location_cm": local, "rotation_deg": [0.0, 0.0, 0.0],
            "scale": [1.0, 1.0, 1.0], "tag": SCHEMA}


def socket_rows(mesh):
    # StaticMesh.Sockets is protected in UE 5.8 Python. The reflected component
    # GetAllSocketNames -> StaticMeshComponent.QuerySupportedSockets path enumerates
    # every nonnull mesh socket, including duplicate names. This transient component
    # is never registered, spawned, attached or saved; it only holds a temporary mesh
    # reference. Do not substitute find_socket alone: that would miss extra sockets.
    probe = unreal.new_object(unreal.StaticMeshComponent)
    try:
        require(probe.set_static_mesh(mesh), "temporary socket inventory mesh assignment failed")
        names = [str(name) for name in probe.get_all_socket_names()]
    finally:
        probe.set_static_mesh(None)
    require(len(names) == len(set(names)), "duplicate mesh socket names")
    rows = []
    for name in names:
        socket = mesh.find_socket(unreal.Name(name))
        require(socket is not None and socket.get_outer() == mesh, "socket outer must be its mesh")
        loc = socket.get_editor_property("relative_location")
        rot = socket.get_editor_property("relative_rotation")
        scale = socket.get_editor_property("relative_scale")
        rows.append({"name": str(socket.get_editor_property("socket_name")),
                     "location_cm": [float(loc.x), float(loc.y), float(loc.z)],
                     "rotation_deg": [float(rot.pitch), float(rot.yaw), float(rot.roll)],
                     "scale": [float(scale.x), float(scale.y), float(scale.z)],
                     "tag": str(socket.get_editor_property("tag"))})
    return sorted(rows, key=lambda row: row["name"])


def mesh_readback(mesh, common):
    editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    require(editor is not None, "StaticMeshEditorSubsystem unavailable")
    sections = int(mesh.get_num_sections(0))
    aggregate = mesh.get_editor_property("body_setup").get_editor_property("agg_geom")
    # Export text includes every convex vertex/index and its transform; it avoids
    # UE 5.8's non-reflected KConvexElem.VertexData Python property.
    convex = [str(elem.export_text()) for elem in aggregate.get_editor_property("convex_elems")]
    return {"bounds": common.mesh_bounds(mesh), "triangles": int(mesh.get_num_triangles(0)),
            "lod_count": int(mesh.get_num_lods()), "sections": sections,
            "section_slots": [int(editor.get_lod_material_slot(mesh, 0, i)) for i in range(sections)],
            "materials": common.material_slots(mesh), "collision": common.collision_facts(mesh),
            "convex_serialized": convex, "import_sources": common.import_sources(mesh),
            "nanite": bool(mesh.get_editor_property("nanite_settings").get_editor_property("enabled"))}


def verify_derivative(mesh, source_readback, expected_socket, metadata, common):
    require(isinstance(mesh, unreal.StaticMesh), "derivative is not a StaticMesh")
    require(str(mesh.get_path_name()) == DEST + "." + DEST.rsplit("/", 1)[-1], "wrong derivative object")
    actual = mesh_readback(mesh, common)
    require(actual == source_readback, "derivative geometry/material/UCX/import readback changed")
    sockets = socket_rows(mesh)
    require(len(sockets) == 1, "derivative must contain exactly one authored socket")
    for key in ("name", "tag"):
        require(sockets[0][key] == expected_socket[key], "socket " + key + " differs")
    for key in ("location_cm", "rotation_deg", "scale"):
        require(all(math.isfinite(a) and abs(a - b) <= 0.00001
                    for a, b in zip(sockets[0][key], expected_socket[key])), "socket " + key + " differs")
    found = mesh.find_socket(unreal.Name(SOCKET_NAME))
    require(found is not None and found.get_outer() == mesh, "find_socket/outer readback failed")
    require(common.mesh_has_current_metadata(mesh, metadata), "existing derivative provenance differs")
    return {"mesh": actual, "sockets": sockets, "metadata": metadata}


def main():
    evidence = {"schema": SCHEMA, "result": "FAIL", "ok": False, "mode": MODE,
                "destination": DEST, "acceptance_eligible": False, "mutation_started": False,
                "socket_construction": "NewObject + AddSocket, not an importer. UE5.8 StaticMesh.cpp:10717 constructor initializes bSocketCreatedAtImport=false; this internal flag is not Python-readback evidence.",
                "limitations": ["Socket-only authoring; no Blueprint, actor or map edits.",
                    "Inherited solid Hull UCX is preserved; it is not an open cockpit traversal collider.",
                    "Fresh-editor reload AUDIT, live bow transform, boarding, departure, PSVR2 and visual quality remain unverified."]}
    common = None
    try:
        require(MODE in ("APPLY", "AUDIT"), "mode must be APPLY or AUDIT")
        require(Path(unreal.Paths.project_dir()).resolve() == PROJECT.resolve(), "wrong loaded project")
        level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        require(level is not None and not level.is_in_play_in_editor(), "PIE must be stopped")
        require(not dirty_packages(), "save or review dirty packages before socket authoring")
        importer = load_importer()
        common, contract = importer.common, importer.contract
        profile = contract.validated_profile(importer.SOURCE, importer.PROFILE)
        source_paths = [Path(__file__), HERE / "import_s21_l1.py", HERE / "import_s21.py",
                        HERE / "aircraft_import_profile.py", HERE / "aircraft_fbx_names.py", importer.PROFILE]
        source_paths += [importer.SOURCE / name for name in contract.PINS]
        sources = {str(path.relative_to(ROOT)): sha(path) for path in source_paths}
        original_files = common.file_inventory()
        require(len(original_files) == 32, "expected exact 32 persisted original L1 packages")
        meshes, assets = common.asset_inventory()
        logical = importer.canonical_meshes(meshes, profile)
        source_metadata = {"SeaplaneVR.ImportSchema": contract.PROFILE_ID,
            "SeaplaneVR.ImportContractSha256": sha(importer.PROFILE),
            "SeaplaneVR.SourceFbxSha256": sha(common.FBX),
            "SeaplaneVR.SourceReportSha256": sha(importer.SOURCE / profile["sidecar"])}
        original_readback = importer.verify(logical, assets, profile, source_metadata)
        require(all(socket_rows(mesh) == [] for mesh in logical.values()), "original L1 sockets unexpectedly present")
        hull = logical["Hull"]
        source_package = str(hull.get_path_name()).split(".", 1)[0]
        source_readback = mesh_readback(hull, common)
        expected_socket = derive_socket(profile)
        metadata = {"SeaplaneVR.JourneySocketSchema": SCHEMA,
            "SeaplaneVR.JourneySocketSourceAsset": str(hull.get_path_name()),
            "SeaplaneVR.JourneySocketSourcePackageSha256": sha(asset_file(source_package)),
            "SeaplaneVR.JourneySocketProfileSha256": sha(importer.PROFILE),
            "SeaplaneVR.JourneySocketInputsSha256": digest(sources),
            "SeaplaneVR.JourneySocketOriginalInventorySha256": digest(original_files),
            "SeaplaneVR.JourneySocketTransformSha256": digest(expected_socket)}
        protected_paths = [asset_file("/Game/SeaplaneVR/Aircraft/Journey/BP_S21_Journey"),
                           PROJECT / "Content/SeaplaneVR/Maps/L_Island.umap"]
        protected = {str(p.relative_to(ROOT)): sha(p) for p in protected_paths if p.is_file()}
        evidence.update(source_hashes=sources, source_asset=str(hull.get_path_name()),
                        original_files_before=original_files, source_mesh_readback=source_readback,
                        derived_socket=expected_socket, source_identities={name: profile["identities"][name]
                            for name in ("Hull", MARKER)}, protected_before=protected)
        require(not dirty_packages(), "source readback dirtied packages; refusing mutation")
        existed = unreal.EditorAssetLibrary.does_asset_exist(DEST)
        require(existed == asset_file(DEST).is_file(), "derivative registry/disk disagreement")
        derivative_before = sha(asset_file(DEST)) if existed else None
        if existed:
            mesh = unreal.EditorAssetLibrary.load_asset(DEST)
            evidence["action"] = "audit_existing_noop"
        else:
            require(MODE == "APPLY", "derivative absent in AUDIT mode")
            require(sources == {p: sha(ROOT / p) for p in sources}, "source changed before mutation")
            require(common.file_inventory() == original_files, "original packages changed before mutation")
            evidence["mutation_started"] = True
            mesh = unreal.EditorAssetLibrary.duplicate_asset(source_package, DEST)
            require(isinstance(mesh, unreal.StaticMesh), "Hull duplicate failed")
            require(mesh_readback(mesh, common) == source_readback and socket_rows(mesh) == [],
                    "duplicate changed the source mesh contract")
            socket = unreal.new_object(unreal.StaticMeshSocket, outer=mesh)
            socket.set_editor_property("socket_name", unreal.Name(SOCKET_NAME))
            socket.set_editor_property("relative_location", unreal.Vector(*expected_socket["location_cm"]))
            socket.set_editor_property("relative_rotation", unreal.Rotator())
            socket.set_editor_property("relative_scale", unreal.Vector(1.0, 1.0, 1.0))
            socket.set_editor_property("tag", SCHEMA)
            # bSocketCreatedAtImport is not exposed by this editor's Python property
            # mapping. Its native constructor initializes false (StaticMesh.cpp:10717);
            # AddSocket only adds the object. Do not invent a reflected flag readback.
            mesh.add_socket(socket)
            for key, value in metadata.items():
                unreal.EditorAssetLibrary.set_metadata_tag(mesh, key, value)
            verify_derivative(mesh, source_readback, expected_socket, metadata, common)
            require(bool(unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)), "derivative explicit save failed")
            evidence["action"] = "created_socket_derivative"
        evidence["verification"] = verify_derivative(mesh, source_readback, expected_socket, metadata, common)
        require(asset_file(DEST).is_file(), "no saved derivative package")
        require(sources == {p: sha(ROOT / p) for p in sources}, "source bytes changed during operation")
        require(protected == {p: sha(ROOT / p) for p in protected}, "visual Blueprint/production map bytes changed")
        after_meshes, after_assets = common.asset_inventory()
        after_logical = importer.canonical_meshes(after_meshes, profile)
        require(importer.verify(after_logical, after_assets, profile, source_metadata) == original_readback,
                "original loaded mesh readback changed")
        require(all(socket_rows(m) == [] for m in after_logical.values()), "original socket inventory changed")
        require(common.file_inventory() == original_files, "original 32 package bytes changed")
        require(not dirty_packages(), "unexpected dirty packages remain after operation")
        derivative_after = sha(asset_file(DEST))
        require(not existed or derivative_after == derivative_before, "existing derivative audit changed bytes")
        evidence.update(result="PASS", ok=True, original_files_after=common.file_inventory(),
                        derivative_sha256=derivative_after, protected_after=protected,
                        original_32_packages_unchanged=True, idempotent_noop=existed)
    except Exception as error:
        evidence.update(error=str(error), traceback=traceback.format_exc())
        raise
    finally:
        evidence["dirty_packages_after"] = dirty_packages()
        if common is not None:
            evidence["original_files_after"] = common.file_inventory()
        evidence["derivative_file_after_sha256"] = sha(asset_file(DEST)) if asset_file(DEST).is_file() else None
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        temporary = EVIDENCE.with_name(EVIDENCE.name + ".tmp")
        temporary.write_text(json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
        os.replace(temporary, EVIDENCE)
        print("JOURNEY_MOORING_SOCKET_%s evidence=%s" % (evidence["result"], EVIDENCE))


if __name__ in ("__main__", "__seaplane_mcp_builder__"):
    main()
