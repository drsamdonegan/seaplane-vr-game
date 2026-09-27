"""Blender MCP: export reviewed four-wall source in explicit native centimetres."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H=Path(__file__).parent
SOURCE=H/'HomeLagoonBeach.blend'

def export(key):
    assert Path(bpy.data.filepath).resolve()==SOURCE.resolve() and not bpy.data.is_dirty
    source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    o=bpy.data.objects['HomeLagoon_'+key+'_03'];stage=H/key
    d=np.load(stage/'geometry.npz');verts=d['vertices'];faces=d['triangles']
    tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
    config=json.loads((H/'config.json').read_text());wall=next(w for w in config['walls'] if w['key']==key);lo,hi=wall['angle_cut_degrees'];rays=[]
    def native(p):return [p[0]*100,-9025-p[1]*100,p[2]*100]
    misses=[]
    for angle in np.linspace(lo+4,hi-4,6):
        a=math.radians(angle);direction=Vector((math.cos(a),math.sin(a),0))
        for z in [8,18,28]:
            origin=Vector((0,52.5,z));p,_,_,_=tree.ray_cast(origin,direction,250)
            if p is None:
                misses.append(dict(angle=float(angle),height=z));continue
            rays.append(dict(start_cm=native(origin),end_cm=native(origin+direction*250),expected_cm=native(p)))
    assert len(rays)>=12,(key,len(rays),misses)
    (stage/'ray-selection.json').write_text(json.dumps(dict(valid=len(rays),outside_surface=misses),indent=2))
    (stage/'contact-rays.json').write_text(json.dumps(rays,indent=2))
    for other in list(bpy.data.objects):
        if other!=o:bpy.data.objects.remove(other,do_unlink=True)
    o.data.vertices.foreach_set('co',(np.array([v.co[:] for v in o.data.vertices])*100).ravel());o.data.update()
    o.hide_set(False);o.hide_viewport=False;o.hide_render=False;o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    f=stage/(o.name+'.fbx')
    assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(f),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=False,apply_scale_options='FBX_SCALE_NONE',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    from io_scene_fbx import parse_fbx
    tree,_=parse_fbx.parse(str(f));objects=next(e for e in tree.elems if e.id==b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry');v=np.array(next(e for e in g.elems if e.id==b'Vertices').props[0]).reshape(-1,3)
    expected=np.array([v.co[:] for v in o.data.vertices]);assert np.abs(v-expected).max()<.01
    indices=np.array(next(e for e in g.elems if e.id==b'PolygonVertexIndex').props[0]);assert (indices<0).sum()==len(o.data.polygons)
    report=dict(result='RAW_CENTIMETRE_FBX_VERIFIED',key=key,file=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),source_sha256=source_hash,vertices=len(v),triangles=len(o.data.polygons),bounds_cm=[v.min(0).tolist(),v.max(0).tolist()],placement=dict(location_cm=[0,-9025,0],scale=[1,1,1]),production_ready=False)
    (stage/'export.json').write_text(json.dumps(report,indent=2));bpy.ops.wm.open_mainfile(filepath=str(SOURCE),load_ui=False,use_scripts=False)
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
    return report
