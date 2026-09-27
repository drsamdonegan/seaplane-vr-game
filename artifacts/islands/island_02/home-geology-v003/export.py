"""Blender MCP: explicit centimetre geometry for raw Interchange import."""
from pathlib import Path
import bpy,numpy as np,json,hashlib
H=Path(__file__).parent
def main():
    source=H/'HomeEastGeology.blend';assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    o=bpy.data.objects['SM_HomeEastGeology01'];o.name='SM_HomeEastGeology03'
    for other in list(bpy.data.objects):
        if other!=o:bpy.data.objects.remove(other,do_unlink=True)
    o.data.vertices.foreach_set('co',(np.array([v.co[:] for v in o.data.vertices])*100).ravel());o.data.update()
    o.hide_set(False);o.hide_viewport=False;o.hide_render=False;o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    bpy.ops.wm.save_as_mainfile(filepath=str(H/'HomeEastExportCentimetres.blend'),compress=True)
    f=H/'SM_HomeEastGeology03.fbx'
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    from io_scene_fbx import parse_fbx
    tree,_=parse_fbx.parse(str(f));objects=next(e for e in tree.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');v=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3)
    expected=np.array([v.co[:] for v in o.data.vertices]);assert np.abs(v-expected).max()<.01
    indices=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (indices<0).sum()==len(o.data.polygons)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
    report=dict(result='RAW_CENTIMETRE_FBX_VERIFIED',file=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),source_sha256=source_hash,raw_vertex_units='centimetres',vertices=len(v),triangles=len(o.data.polygons),bounds_cm=[v.min(0).tolist(),v.max(0).tolist()],placement=dict(location_cm=[0,-9025,0],scale=[1,1,1]),collision_ready=False,boundary_integration=True,visual_acceptance=False)
    (H/'export.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);return report
