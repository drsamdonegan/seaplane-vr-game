"""Blender MCP: retain the preceding LOD's trunk in the most distant coastal tree."""
from pathlib import Path
import hashlib, json
import bpy,bmesh,numpy as np
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    old=ROOT/'artifacts/environment/coastal-tree-v1';out=ROOT/'artifacts/environment/coastal-tree-v2'
    assert Path(bpy.data.filepath).resolve()==(old/'CoastalTree.blend').resolve() and not bpy.data.is_dirty
    assert not out.exists(),'Keep earlier source';out.mkdir(parents=True)
    lod=bpy.data.objects['SM_CoastalTree_01_LOD3'];trunk=bpy.data.objects['SM_CoastalTree_01_LOD2'].copy()
    assert set(f.material_index for f in lod.data.polygons)=={1,2},'Inspected missing trunk changed'
    trunk.data=trunk.data.copy();bpy.context.scene.collection.objects.link(trunk)
    bm=bmesh.new();bm.from_mesh(trunk.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index!=0],context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(trunk.data);bm.free()
    bpy.ops.object.select_all(action='DESELECT');lod.select_set(True);trunk.select_set(True);bpy.context.view_layer.objects.active=lod;bpy.ops.object.join()
    lod.name=lod.data.name='SM_CoastalTree_01_LOD3';lod.data.calc_loop_triangles()
    assert set(f.material_index for f in lod.data.polygons)=={0,1,2}
    r=json.loads((old/'manifest.json').read_text(encoding='utf-8'))
    row=r['lods'][3];xyz=np.asarray([tuple(v.co) for v in lod.data.vertices])*[100,-100,100]
    row.update(triangles=len(lod.data.loop_triangles),wood_triangles=sum(len(f.vertices)-2 for f in lod.data.polygons if f.material_index!=1),bounds_unreal_cm=[xyz.min(0).tolist(),xyz.max(0).tolist()])
    root=bpy.data.objects['SM_CoastalTree_01'].data
    f=min((f for f in root.polygons if f.material_index==0 and f.area>.005),key=lambda f:abs(f.center.z-1)+.1*(f.center.x*f.center.x+f.center.y*f.center.y))
    r['positive_trunk_local_unreal_cm']=(np.asarray(tuple(f.center))*[100,-100,100]).tolist()
    r['positive_trunk_normal_unreal']=(np.asarray(tuple(f.normal))*[1,-1,1]).tolist()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CoastalTree.blend'))
    for level in range(3):
        name=r['lods'][level]['name']+'.fbx';(out/name).write_bytes((old/name).read_bytes())
    bpy.ops.object.select_all(action='DESELECT');lod.select_set(True);bpy.context.view_layer.objects.active=lod
    for v in lod.data.vertices:v.co*=100
    bpy.context.scene.unit_settings.scale_length=.01
    bpy.ops.export_scene.fbx(filepath=str(out/(lod.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    r['repair']='LOD3 keeps the LOD2 trunk; original LOD0/1/2 FBX bytes unchanged'
    r['previous_manifest_sha256']=sha(old/'manifest.json');r['files']={p.name:sha(p) for p in out.iterdir() if p.is_file()}
    (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
    bpy.ops.wm.open_mainfile(filepath=str(out/'CoastalTree.blend'),use_scripts=False)
    return r
