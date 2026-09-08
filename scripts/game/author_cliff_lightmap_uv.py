"""UV-only bake preparation derivative; invoke through Blender MCP."""
from pathlib import Path
import bpy, hashlib, json, numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'artifacts/environment/cliff-lightmap-uv-v2'
SOURCE = ROOT / 'artifacts/environment/lagoon-reshape-v1/LagoonReshape.blend'
NAME = 'SM_NAV_InteriorCliff_02_A'

def array(items, property, width, dtype=np.float32):
    a = np.empty(len(items) * width, dtype=dtype)
    items.foreach_get(property, a)
    return a.reshape(-1, width)

def snapshot(mesh):
    return dict(vertices=array(mesh.vertices, 'co', 3),
                loops=array(mesh.loops, 'vertex_index', 1, np.int32),
                normals=array(mesh.corner_normals, 'vector', 3),
                uv0=array(mesh.uv_layers[0].data, 'uv', 2),
                uv1=array(mesh.uv_layers[1].data, 'uv', 2),
                materials=array(mesh.polygons, 'material_index', 1, np.int32))

def metrics(mesh, uv):
    points = array(mesh.vertices, 'co', 3).astype(np.float64)
    triangles = array(mesh.loops, 'vertex_index', 1, np.int32).reshape(-1, 3)
    p = points[triangles]
    area = np.linalg.norm(np.cross(p[:,1]-p[:,0], p[:,2]-p[:,0]), axis=1) / 2
    q = uv.astype(np.float64).reshape(-1, 3, 2)
    x, y = q[:,1]-q[:,0], q[:,2]-q[:,0]
    ua = np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0])/2
    valid = area > 1e-10
    ratio = np.sqrt(ua[valid]/area[valid]); order=np.argsort(ratio)
    cumulative=np.cumsum(area[valid][order])
    p05=ratio[order][np.searchsorted(cumulative,cumulative[-1]*.05)]
    return dict(surface_area_m2=float(area.sum()), summed_uv_area=float(ua.sum()),
                minimum_density_at_2048=float(ratio.min()*2048), p05_density_at_2048=float(p05*2048),
                collapsed_faces=int(np.sum(valid & (ua <= 1e-14))),
                bounds=[uv.min(0).tolist(),uv.max(0).tolist()],
                overlap_and_padding_verified=False)

def prepare(smart=False):
    global OUT
    if smart:
        OUT=ROOT/'artifacts/environment/cliff-lightmap-uv-v3'
    assert not OUT.exists(), 'Preserve existing derivative'
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), use_scripts=False, load_ui=False)
    o=bpy.data.objects[NAME]; m=o.data
    assert len(m.polygons)==75451 and all(len(p.vertices)==3 for p in m.polygons)
    assert len(m.uv_layers)==2 and not o.modifiers
    original=snapshot(m); source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    before=metrics(m,original['uv1'])
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=o
    layer=m.uv_layers.new(name='UV2LightmapPacked', do_init=False)
    layer.data.foreach_set('uv', original['uv1'].ravel())
    m.uv_layers.active_index=2
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    if smart:
        bpy.ops.uv.smart_project(angle_limit=np.deg2rad(35), island_margin=8/2048,
                                 area_weight=0, correct_aspect=True, scale_to_bounds=False)
    else:
        bpy.ops.uv.average_islands_scale()
    packed = bpy.ops.uv.pack_islands('EXEC_DEFAULT', rotate=True, rotate_method='ANY', scale=True,
                           merge_overlap=False, margin_method='FRACTION', margin=8/2048,
                           shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    assert packed == {'FINISHED'}
    # Edit mode rebuilds Mesh data; reacquire the UV layer instead of retaining stale RNA.
    layer=m.uv_layers['UV2LightmapPacked']
    uv=array(layer.data,'uv',2)
    uv=uv*(1-4/2048)+2/2048
    layer.data.foreach_set('uv',uv.ravel())
    m.uv_layers.active_index=0;m.uv_layers[0].active_render=True
    after=snapshot(m)
    assert all(np.array_equal(original[k],after[k]) for k in original), 'Non-lightmap data changed'
    OUT.mkdir(parents=True)
    np.savez_compressed(OUT/'comparison.npz',**original,uv2=uv)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffLightmapUV.blend'))
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
    report=dict(status='DERIVATIVE_SAVED_REQUIRES_VALIDATION',mesh=NAME,
                source_sha256=source_hash,method='smart35' if smart else 'existing_charts',before=before,after=metrics(m,uv),
                preserved_exact=list(original),production_changed=False,bake_attempted=False,
                candidate_sha256=hashlib.sha256((OUT/'CliffLightmapUV.blend').read_bytes()).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def repair_overlaps():
    source=ROOT/'artifacts/environment/cliff-lightmap-uv-v3'
    out=ROOT/'artifacts/environment/cliff-lightmap-uv-v4'
    assert not out.exists(), 'Preserve prior repair'
    verification=json.loads((ROOT/'gates/cliff-lightmap-uv/smart35/layout-verification.json').read_text())
    assert verification['source_sha256']==hashlib.sha256((source/'comparison.npz').read_bytes()).hexdigest()
    faces=sorted({i for pair in verification['layouts']['uv2']['all_overlap_pairs'] for i in pair})
    assert faces
    bpy.ops.wm.open_mainfile(filepath=str(source/'CliffLightmapUV.blend'),use_scripts=False,load_ui=False)
    o=bpy.data.objects[NAME];m=o.data;before=snapshot(m)
    uv=array(m.uv_layers[2].data,'uv',2).reshape(-1,3,2)
    # Isolate both sides of every measured overlap; each triangle retains its planar metric.
    for index,face in enumerate(faces):uv[face]+=np.array((10+index*.1,10),dtype=np.float32)
    m.uv_layers[2].data.foreach_set('uv',uv.ravel());m.uv_layers.active_index=2
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    packed=bpy.ops.uv.pack_islands('EXEC_DEFAULT',rotate=True,rotate_method='ANY',scale=True,merge_overlap=False,
                                 margin_method='FRACTION',margin=8/2048,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT');assert packed=={'FINISHED'}
    layer=m.uv_layers[2];uv=array(layer.data,'uv',2)*(1-4/2048)+2/2048;layer.data.foreach_set('uv',uv.ravel())
    m.uv_layers.active_index=0;m.uv_layers[0].active_render=True
    assert all(np.array_equal(before[k],v) for k,v in snapshot(m).items())
    out.mkdir(parents=True);np.savez_compressed(out/'comparison.npz',**before,uv2=uv)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffLightmapUV.blend'))
    report=dict(status='REPAIRED_REQUIRES_FULL_VALIDATION',isolated_faces=faces,after=metrics(m,uv),
                preserved_exact=list(before),production_changed=False,bake_attempted=False,
                candidate_sha256=hashlib.sha256((out/'CliffLightmapUV.blend').read_bytes()).hexdigest())
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def export():
    out=ROOT/'artifacts/environment/cliff-lightmap-uv-v4';file=out/'export-v2'/(NAME+'.fbx')
    assert not file.exists()
    verification=json.loads((ROOT/'gates/cliff-lightmap-uv/repaired/layout-verification.json').read_text())
    padding=json.loads((ROOT/'gates/cliff-lightmap-uv/padding.json').read_text())
    digest=hashlib.sha256((out/'comparison.npz').read_bytes()).hexdigest()
    assert verification['source_sha256']==padding['source_sha256']==digest
    assert verification['layouts']['uv2']['overlapping_pairs']==0 and padding['status']=='PASS'
    assert verification['layouts']['uv2']['minimum_area_density_at_4096']/2>=4
    bpy.ops.wm.open_mainfile(filepath=str(out/'CliffLightmapUV.blend'),use_scripts=False,load_ui=False)
    o=bpy.data.objects[NAME];m=o.data;original=np.load(out/'comparison.npz')
    checks={k:bool(np.array_equal(original[k],v)) for k,v in snapshot(m).items()}
    checks['uv2']=bool(np.array_equal(original['uv2'],array(m.uv_layers[2].data,'uv',2)))
    assert all(checks.values())
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
    m.vertices.foreach_set('co',(original['vertices']*100).ravel());m.update()
    # Uniform unit conversion does not need a second quantizing custom-normal assignment.
    bpy.context.scene.unit_settings.scale_length=.01
    file.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',
        use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,
        bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    bpy.ops.wm.open_mainfile(filepath=str(out/'CliffLightmapUV.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    result=dict(status='FRESH_SOURCE_AND_EXPORT_PASS',checks=checks,dirty=False,
                source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),fbx=str(file.relative_to(ROOT)),fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                native_imported=False,lod_scope='LOD0 only; lower LOD lightmap channels and lighting must be prepared before production adoption')
    (out/'export.json').write_text(json.dumps(result,indent=2)+'\n');return result
