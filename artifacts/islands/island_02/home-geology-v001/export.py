from pathlib import Path
import bpy,json,hashlib,numpy as np
H=Path(__file__).parent
OUT=H/'uniform/bounded'

def main():
    assert Path(bpy.data.filepath).resolve()==(OUT/'HomeEastGeology.blend').resolve() and not bpy.data.is_dirty
    o=bpy.data.objects['SM_HomeEastGeology01'];m=o.data
    # The prior lighting charts belonged to nine separate assets. The new movable-
    # light scene uses existing dynamic lighting; keep UV0, discard obsolete charts.
    while len(m.uv_layers)>1:m.uv_layers.remove(m.uv_layers[-1])
    bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o
    for ob in bpy.data.objects:ob.hide_render=ob!=o
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'HomeEastExport.blend'),compress=True)
    f=OUT/'SM_HomeEastGeology01.fbx'
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    return verify()

def verify():
    assert Path(bpy.data.filepath).resolve()==(OUT/'HomeEastExport.blend').resolve() and not bpy.data.is_dirty
    m=bpy.data.objects['SM_HomeEastGeology01'].data;f=OUT/'SM_HomeEastGeology01.fbx'
    from io_scene_fbx import parse_fbx
    tree,version=parse_fbx.parse(str(f));objects=next(e for e in tree.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry')
    vertex=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3)
    globals_node=next(e for e in tree.elems if e.id==b'GlobalSettings');properties=next(e for e in globals_node.elems if e.id==b'Properties70')
    units=float(next(e for e in properties.elems if e.props[0]==b'UnitScaleFactor').props[-1]);assert units==100
    expected=np.array([v.co[:] for v in m.vertices])*100
    assert np.max(np.abs(vertex*units-expected))<.01
    faces=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert int(np.count_nonzero(faces<0))==len(m.polygons)
    result=dict(result='FBX_SOURCE_READBACK_PASS_PREVIEW_ONLY',file=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),unit_scale_cm=units,vertices=len(vertex),triangles=len(m.polygons),bounds_cm=[(vertex.min(0)*units).tolist(),(vertex.max(0)*units).tolist()],placement=dict(location_cm=[0,-9025,0],scale=[1,1,1]),collision_ready=False,visual_acceptance=False)
    (OUT/'export.json').write_text(json.dumps(result,indent=2));return result
