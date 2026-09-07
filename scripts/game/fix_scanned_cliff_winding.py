"""Blender MCP correction: reverse reflected scan faces without moving any vertex."""
from pathlib import Path
import json,hashlib
import bpy,bmesh,numpy as np
from mathutils import Matrix

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    src=ROOT/'artifacts/environment/scanned-cliffs-v1';out=ROOT/'artifacts/environment/scanned-cliffs-v2'
    assert not out.exists() and not bpy.data.filepath and not bpy.data.is_dirty
    old=json.loads((src/'manifest.json').read_text(encoding='utf-8'))
    assert all(sha(src/name)==digest for name,digest in old['files'].items())
    bpy.ops.wm.open_mainfile(filepath=str(src/'ScannedLagoon.blend'),use_scripts=False)
    names=[a['name'] for a in old['assets']];assert {o.name for o in bpy.data.objects}==set(names)
    out.mkdir(parents=True);report=[]
    for name in names:
        obj=bpy.data.objects[name];mesh=obj.data;mesh.name=name
        before=np.asarray([tuple(v.co) for v in mesh.vertices]);mesh.calc_loop_triangles()
        oldtri=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32)
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update();mesh.calc_loop_triangles()
        after=np.asarray([tuple(v.co) for v in mesh.vertices]);tri=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32)
        assert np.array_equal(before,after) and np.array_equal(np.sort(oldtri,axis=1),np.sort(tri,axis=1))
        ue=after*[100,-100,100];np.savez_compressed(out/(name+'.npz'),vertices_unreal_cm=ue,triangles=tri)
        report.append({'name':name,'triangles':len(tri),'bounds_unreal_cm':[ue.min(0).tolist(),ue.max(0).tolist()],'vertices_unchanged':True,'triangle_membership_unchanged':True})
    blend=out/'ScannedLagoon.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for name in names:
        obj=bpy.data.objects[name];bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        for v in obj.data.vertices:v.co*=100
        obj.matrix_world=Matrix.Identity(4);bpy.context.scene.unit_settings.scale_length=.01
        assert 'FINISHED' in bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        for v in obj.data.vertices:v.co/=100
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False)
    assert not bpy.data.is_dirty and all(sha(src/name)==digest for name,digest in old['files'].items())
    result={'result':'BLENDER_SCANNED_CLIFFS_SAVED','assets':report,'placements':old['placements'],'source_directory':str(src),'source_manifest_sha256':sha(src/'manifest.json'),'recipe_sha256':sha(__file__),'files':{f.name:sha(f) for f in out.iterdir() if f.is_file()},'AAA_accepted':False}
    (out/'manifest.json').write_text(json.dumps(result,indent=2),encoding='utf-8');return result
