"""Inspect Nanite settings on the island mesh and find the fallback-density control.

With r.Nanite=0 (forced by the VR forward renderer) only the Nanite *fallback* mesh
renders, so its triangle budget is what determines visible cliff detail.
"""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
out = {}

for path in ("/Game/Generated/Island/Geometry/Reference/SM_Island_T3_Reference_Nanite_UV",
             "/Game/Generated/Island/Geometry/Reference/SM_Island_T3_Reference_Nanite",
             "/Game/Generated/Island/Geometry/Reference/SM_Island_T3_Seabed"):
    sm = unreal.EditorAssetLibrary.load_asset(path)
    if not sm:
        out[path] = "MISSING"
        continue
    d = {"tris": sm.get_num_triangles(0), "verts": sm.get_num_vertices(0)}
    try:
        ns = sm.get_editor_property("nanite_settings")
        props = {}
        for p in ("enabled", "position_precision", "normal_precision", "tangent_precision",
                  "target_minimum_residency_in_kb", "keep_percent_triangles",
                  "trim_relative_error", "fallback_target", "fallback_percent_triangles",
                  "fallback_relative_error", "max_edge_length_factor",
                  "generate_fallback_mesh", "display_data"):
            try:
                props[p] = str(ns.get_editor_property(p))
            except Exception:
                pass
        d["nanite"] = props
    except Exception as e:
        d["nanite"] = "ERR " + str(e)[:80]
    # what does the source import look like?
    try:
        ai = sm.get_editor_property("asset_import_data")
        d["source"] = str(ai.get_first_filename()) if ai else None
    except Exception:
        pass
    out[path.split("/")[-1]] = d

open(os.path.join(SP, "out", "nanite_probe.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()
