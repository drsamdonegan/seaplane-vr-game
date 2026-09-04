"""Report island mesh LODs/section sizes and the available foliage meshes,
so cliff scattering can sample the real visible surface."""
import unreal, os, json

SP = os.environ.get("SEAPLANE_ART_DIR", os.path.dirname(os.path.abspath(__file__)))
out = {}

ISLAND = "/Game/Generated/Island/Geometry/Reference/SM_Island_T3_Reference_Nanite_UV"
sm = unreal.EditorAssetLibrary.load_asset(ISLAND)
if sm:
    d = {"name": sm.get_name()}
    try:
        d["lods"] = sm.get_num_lods()
    except Exception as e:
        d["lods"] = "ERR " + str(e)[:40]
    for lod in range(int(d["lods"]) if isinstance(d["lods"], int) else 1):
        try:
            d["tris_lod%d" % lod] = sm.get_num_triangles(lod)
            d["verts_lod%d" % lod] = sm.get_num_vertices(lod)
            d["sections_lod%d" % lod] = sm.get_num_sections(lod)
        except Exception as e:
            d["tris_lod%d" % lod] = "ERR " + str(e)[:40]
    try:
        ns = sm.get_editor_property("nanite_settings")
        d["nanite_enabled"] = str(ns.enabled)
    except Exception:
        pass
    out["island"] = d

# can we pull triangles out in python at all?
try:
    v, t, n, uv, tan = unreal.ProceduralMeshLibrary.get_section_from_static_mesh(sm, 0, 0)
    out["section0"] = {"verts": len(v), "tris": len(t) // 3}
except Exception as e:
    out["section0"] = "ERR " + str(e)[:120]

ar = unreal.AssetRegistryHelpers.get_asset_registry()
fol = {}
for a in ar.get_assets_by_path("/Game/Generated/Island/Foliage", recursive=True):
    cls = str(a.asset_class_path.asset_name)
    if cls != "StaticMesh":
        continue
    m = unreal.EditorAssetLibrary.load_asset(str(a.package_name))
    if not m:
        continue
    b = m.get_bounds().box_extent
    fol[str(a.asset_name)] = {"path": str(a.package_name),
                              "extent_m": [round(b.x / 100, 2), round(b.y / 100, 2), round(b.z / 100, 2)]}
out["foliage_meshes"] = fol
out["foliage_count"] = len(fol)

open(os.path.join(SP, "out", "probe_geo.json"), "w").write(json.dumps(out, indent=1))
unreal.SystemLibrary.quit_editor()
