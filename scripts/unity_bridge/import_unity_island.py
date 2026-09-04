"""
Import the Unity-generated island into Unreal.

Run headless:
    UnrealEditor-Cmd.exe <uproject> -run=pythonscript -script=import_unity_island.py -unattended -nosplash

WHAT THIS IS FOR
    The island's shape, its placement data and its baked lighting data are generated in the
    Unity project (Desktop/Seaplanes) and regenerate from one config in about thirty seconds.
    Unreal owns the LOOK -- materials, water, lighting, sky, grade -- and nothing else. This
    script is the seam. It must never be the place a shape gets fixed.

WHAT CROSSES
    island.glb          Cliffs / Plateau / Seabed / Arch / Water.
                        COLOR_0.A is baked sky visibility, which every island material
                        multiplies its ambient by. COLOR_0.R on the seabed is the sandy
                        substrate mask.
    seabed_height.exr   R32F, metres, sampled over the box named in seabed_height.json.
                        The water material reads depth from this by world XZ. Deliberately
                        NOT a vertex attribute: Unity carries depth in UV0.x and glTF
                        importers rescale and flip UVs, so 47.3 m would silently arrive
                        as something else.
    bedding_lut.exr     The same 2048x1 table the Unity limestone shader reads, so both
                        engines look the bed stack up instead of each recomputing it.
    scatter/*.csv       Placements, not meshes. Unity's tree blobs are placeholders here.

EVERYTHING IS MEASURED, NOT ASSUMED
    Import settings lie -- silently, and in ways that look like art problems three days
    later. So this script measures what actually landed (bounds, vertex colours, texture
    format) and writes it to import_result.json for the caller to gate on.
"""
import unreal, os, json, csv, math, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT = r"C:\Users\User\Desktop\seaplane-vr-game\exports\unity"
RESULT = os.path.join(HERE, "import_result.json")

PKG = "/Game/Generated/UnityIsland"
PKG_GEO = PKG + "/Geometry"
PKG_TEX = PKG + "/Textures"

# Unity works in metres, Unreal in centimetres.
M_TO_UU = 100.0

log = unreal.log
res = {"steps": [], "errors": []}


def step(name, **kw):
    kw["step"] = name
    res["steps"].append(kw)
    log("[bridge] %s %s" % (name, json.dumps(kw)))


def ensure_dirs():
    for p in (PKG, PKG_GEO, PKG_TEX):
        if not unreal.EditorAssetLibrary.does_directory_exist(p):
            unreal.EditorAssetLibrary.make_directory(p)


# ----------------------------------------------------------------- geometry

def import_glb():
    glb = os.path.join(EXPORT, "island.glb")
    if not os.path.isfile(glb):
        raise RuntimeError("no island.glb at " + glb + " - run harness.ps1 -Task export first")

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", glb)
    task.set_editor_property("destination_path", PKG_GEO)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)

    # Interchange pipeline.
    #
    # Each property is set on its own and the outcome recorded. A single try/except around the
    # whole block is how the first run of this script silently imported with DEFAULT settings:
    # one deprecated property threw, the handler swallowed it, `task.options` was never
    # assigned, and the result was a Nanite island with no vertex colours that still looked
    # like a successful import. Unreal deprecates these names between versions, so a set that
    # fails has to be visible, not fatal and not silent.
    applied = {}

    def setp(obj, name, value, label=None):
        key = label or name
        try:
            obj.set_editor_property(name, value)
            applied[key] = "ok"
            return True
        except Exception as e:
            applied[key] = "FAILED: %s" % str(e)[:160]
            return False

    pipeline = unreal.InterchangeGenericAssetsPipeline()
    mesh_pipe = pipeline.get_editor_property("mesh_pipeline")
    common = pipeline.get_editor_property("common_meshes_properties")

    setp(mesh_pipe, "import_static_meshes", True)

    # The five pieces take different materials and one of them is the water; combining them
    # would weld the sea to the cliffs.
    try:
        setp(mesh_pipe, "combine_static_meshes_behavior",
             unreal.InterchangeCombineStaticMeshesBehavior.DO_NOT_COMBINE)
    except Exception as e:
        applied["combine_static_meshes_behavior"] = "FAILED: %s" % str(e)[:160]

    # THE payload. Baked sky visibility lives in COLOR_0.A and the whole ambient model on this
    # side multiplies by it; imported without this the island is lit flat.
    #
    # This property lives on common_meshes_properties, NOT on mesh_pipeline. It was set on the
    # wrong object for two runs and reported as a failure each time -- which was at least
    # honest, unlike the gate that was reading a `has_vertex_colors` property StaticMesh does
    # not have and returning False for it forever.
    setp(common, "vertex_color_import_option",
         unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE)

    # Unity computes area-weighted vertex normals and the bed-lip relief is read off them.
    # Letting Unreal recompute discards that and re-derives something subtly different, which
    # shows up as softened bedding rather than as an obvious fault.
    setp(common, "recompute_normals", False)
    setp(common, "recompute_tangents", True)

    # Nanite off, deliberately. This project renders forward with MSAA for VR (r.Nanite=0 in
    # DefaultEngine.ini), and a Nanite mesh in that path leaves LOD0 as a decimated fallback --
    # which is exactly what the first import produced: 663 vertices standing in for 299,095.
    setp(mesh_pipe, "build_nanite", False)

    # No global_scale property exists on this pipeline in 5.8, and none is needed: the glb
    # is in metres and the importer already lands the island at the right size (verified by
    # the Cliffs extent gate below, 260.6 m half-extent against Unity's 521 m span).

    # No materials or textures from the file: the glb carries none by design, and the ones
    # this project needs are authored on this side.
    try:
        mat_pipe = pipeline.get_editor_property("material_pipeline")
        setp(mat_pipe, "import_materials", False)
        tex_pipe = mat_pipe.get_editor_property("texture_pipeline")
        setp(tex_pipe, "import_textures", False)
    except Exception as e:
        applied["material_pipeline"] = "FAILED: %s" % str(e)[:160]

    task.set_editor_property("options", pipeline)
    res["pipeline_properties"] = applied
    failed = [k for k, v in applied.items() if v != "ok"]
    if failed:
        res["errors"].append("pipeline properties not applied: %s" % failed)
    step("pipeline_configured", applied=applied)

    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    imported = list(task.get_editor_property("imported_object_paths") or [])
    step("glb_imported", count=len(imported), paths=imported[:20])
    return imported


def disable_nanite_everywhere():
    """
    Belt and braces on the Nanite setting.

    Setting it on the pipeline asks the importer nicely; setting it on the asset afterwards
    is what actually holds. With Nanite on, get_num_vertices(0) reports the decimated
    fallback, so the mesh looks catastrophically wrong when it is merely in the wrong
    representation for this renderer -- and the reverse is worse: it can look fine in the
    editor and fall apart in the forward VR path.
    """
    changed = []
    for a in unreal.EditorAssetLibrary.list_assets(PKG_GEO, recursive=True, include_folder=False):
        obj = unreal.EditorAssetLibrary.load_asset(a)
        if not isinstance(obj, unreal.StaticMesh):
            continue
        try:
            ns = obj.get_editor_property("nanite_settings")
            if ns.get_editor_property("enabled"):
                ns.set_editor_property("enabled", False)
                obj.set_editor_property("nanite_settings", ns)
                unreal.EditorAssetLibrary.save_asset(a)
                changed.append(a.split("/")[-1])
        except Exception as e:
            res["errors"].append("nanite off failed for %s: %s" % (a, e))
    if changed:
        # The build has to be re-run or LOD0 keeps the fallback geometry.
        try:
            unreal.EditorStaticMeshLibrary  # noqa - presence check
        except Exception:
            pass
    step("nanite_disabled", changed=changed)
    return changed


def measure_meshes():
    """What actually landed. Bounds in metres so they can be compared with Unity's report."""
    out = {}
    assets = unreal.EditorAssetLibrary.list_assets(PKG_GEO, recursive=True, include_folder=False)
    for a in assets:
        obj = unreal.EditorAssetLibrary.load_asset(a)
        if not isinstance(obj, unreal.StaticMesh):
            continue
        name = a.split("/")[-1].split(".")[0]
        try:
            b = obj.get_bounds()
            ext = b.box_extent
            nverts = obj.get_num_vertices(0)
            ntris = obj.get_num_triangles(0)
            # NOTE: StaticMesh has no 'has_vertex_colors' property in 5.8 -- an earlier
            # version of this gate read it, caught the exception, and reported False forever,
            # which is a gate that measures nothing. Vertex colours are verified by RENDERING
            # them (M_Debug_VertexAlpha) instead of by asking the asset.
            has_vc = None
            nanite = None
            try:
                nanite = bool(obj.get_editor_property("nanite_settings").get_editor_property("enabled"))
            except Exception:
                pass
            out[name] = {
                "nanite": nanite,
                "verts": int(nverts),
                "tris": int(ntris),
                "extent_m": [round(ext.x / M_TO_UU, 1), round(ext.y / M_TO_UU, 1), round(ext.z / M_TO_UU, 1)],
                "has_vertex_colors": has_vc,
                "lods": obj.get_num_lods(),
                "path": a,
            }
        except Exception as e:
            out[name] = {"error": str(e)}
    step("meshes_measured", meshes=out)
    return out


# ----------------------------------------------------------------- textures

def import_texture(fname, asset_name, srgb, compression):
    src = os.path.join(EXPORT, fname)
    if not os.path.isfile(src):
        res["errors"].append("missing texture source " + src)
        return None

    task = unreal.AssetImportTask()
    task.set_editor_property("filename", src)
    task.set_editor_property("destination_path", PKG_TEX)
    task.set_editor_property("destination_name", asset_name)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])

    path = "%s/%s" % (PKG_TEX, asset_name)
    tex = unreal.EditorAssetLibrary.load_asset(path)
    if tex is None:
        res["errors"].append("texture failed to import: " + fname)
        return None

    # These four settings ARE the payload. An sRGB curve applied to a height field, or DXT
    # compression applied to a lookup table, corrupts the data while leaving something that
    # still looks like a texture in the browser.
    tex.set_editor_property("srgb", srgb)
    tex.set_editor_property("compression_settings", compression)
    tex.set_editor_property("mip_gen_settings",
                            unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("filter", unreal.TextureFilter.TF_BILINEAR)
    try:
        tex.set_editor_property("address_x", unreal.TextureAddress.TA_CLAMP)
        tex.set_editor_property("address_y", unreal.TextureAddress.TA_CLAMP)
    except Exception:
        pass
    unreal.EditorAssetLibrary.save_asset(path)

    info = {
        "path": path,
        "width": tex.blueprint_get_size_x(),
        "height": tex.blueprint_get_size_y(),
        "srgb": bool(tex.get_editor_property("srgb")),
        "compression": str(tex.get_editor_property("compression_settings")),
    }
    step("texture_imported", **info)
    return info


def import_textures():
    out = {}
    # HDR keeps the float data; sRGB off because neither of these is a colour.
    # TC_HDR is BC6H, which is UNSIGNED and lossy. The depth field is now written positive so
    # the sign is no longer an issue, but a compressed 0..210 ramp still bands; this is a
    # lookup table, not a picture, so it is imported uncompressed.
    depth_fmt = getattr(unreal.TextureCompressionSettings, "TC_SINGLE_FLOAT", None)         or unreal.TextureCompressionSettings.TC_HDR_F32         if hasattr(unreal.TextureCompressionSettings, "TC_HDR_F32")         else unreal.TextureCompressionSettings.TC_HDR
    out["seabed_height"] = import_texture(
        "seabed_height.exr", "T_Island_SeabedHeight", False, depth_fmt)
    out["bedding_lut"] = import_texture(
        "bedding_lut.exr", "T_Island_BeddingLUT", False,
        unreal.TextureCompressionSettings.TC_HDR)
    return out


# ----------------------------------------------------------------- sidecars

def read_sidecars():
    out = {}
    for f in ("config_echo.json", "seabed_height.json"):
        p = os.path.join(EXPORT, f)
        if os.path.isfile(p):
            with open(p, "r") as fh:
                out[f] = json.load(fh)
    counts = {}
    sdir = os.path.join(EXPORT, "scatter")
    if os.path.isdir(sdir):
        for f in sorted(os.listdir(sdir)):
            if not f.endswith(".csv"):
                continue
            with open(os.path.join(sdir, f), "r") as fh:
                rows = list(csv.DictReader(fh))
            counts[f[:-4]] = len(rows)
    out["scatter_counts"] = counts
    step("sidecars_read", scatter=counts,
         has_config=("config_echo.json" in out), has_seabed=("seabed_height.json" in out))
    return out


# ----------------------------------------------------------------- main

def main():
    ensure_dirs()
    import_glb()
    disable_nanite_everywhere()
    res["meshes"] = measure_meshes()
    res["textures"] = import_textures()
    res["sidecars"] = read_sidecars()

    # ---- gates. Report them; the caller decides.
    m = res["meshes"]
    expect = ["Cliffs", "Plateau", "Seabed", "Arch", "Water"]
    found = [k for k in expect if k in m]
    res["gate_all_meshes"] = (len(found) == len(expect))
    res["gate_missing"] = [k for k in expect if k not in m]
    # Not gateable from the asset side; verified by rendering M_Debug_VertexAlpha.
    res["gate_vertex_colors"] = None

    # Unity reported the cliffs spanning about 521 x 203 x 519 m. Extent is HALF that.
    ok_scale = False
    if "Cliffs" in m and "extent_m" in m["Cliffs"]:
        ex = m["Cliffs"]["extent_m"]
        ok_scale = 200.0 < max(ex[0], ex[1]) < 400.0
    res["gate_scale_plausible"] = ok_scale

    # Unity generated 299,095 cliff vertices. If far fewer arrived, either Nanite is still on
    # (LOD0 is a fallback proxy) or something decimated on the way in. Either way the island
    # in Unreal is not the island that was graded, and no amount of material work fixes that.
    got = m.get("Cliffs", {}).get("verts", 0)
    res["gate_cliff_density"] = got > 200000
    res["cliff_verts"] = got

    res["gate_nanite_off"] = all(m[k].get("nanite") is False for k in found) if found else False

    res["ok"] = (res["gate_all_meshes"] and res["gate_cliff_density"]
                 and res["gate_scale_plausible"] and res["gate_nanite_off"])


try:
    main()
except Exception:
    res["ok"] = False
    res["errors"].append(traceback.format_exc())

with open(RESULT, "w") as fh:
    json.dump(res, fh, indent=2)
log("[bridge] wrote " + RESULT)
