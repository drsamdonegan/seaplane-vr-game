"""Run through Blender MCP: preserve the source; lift only four underside vertices per role."""
import hashlib
import json
from pathlib import Path
import bpy
import numpy as np
from mathutils import Matrix

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/navigation/island-nav-900x30-runtime-v1/Island_Navigable_Runtime.blend'
SOURCE_SHA='2aabed0fb74245bd38cca73bbb3821cd17098b7b9e6f2938d9d299b79124de56'
OUT=ROOT/'artifacts/navigation/gangway-clearance-v1/cycle-2'
NAMES=['SM_NAV_Dock_BoardingStep_Proposed','COLQ_SM_NAV_Dock_BoardingStep_Proposed','COLV_SM_NAV_Dock_BoardingStep_Proposed']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def preserved_objects():
    rows={}
    for obj in bpy.data.objects:
        if obj.name in NAMES: continue
        state={'type':obj.type,'matrix':[list(r) for r in obj.matrix_world],
               'parent':obj.parent.name if obj.parent else None}
        if obj.type=='MESH':
            state.update(vertices=[list(v.co) for v in obj.data.vertices],faces=[list(p.vertices) for p in obj.data.polygons],
                uv=[[[float(v) for v in corner.uv] for corner in layer.data] for layer in obj.data.uv_layers],
                materials=[m.name if m else None for m in obj.data.materials])
        rows[obj.name]=hashlib.sha256(json.dumps(state,sort_keys=True).encode()).hexdigest()
    return rows

def main():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath)==SOURCE
    assert sha(SOURCE)==SOURCE_SHA and len(bpy.data.objects)==188
    untouched=preserved_objects()
    OUT.mkdir(exist_ok=False)
    scene=bpy.context.scene
    assert scene.unit_settings.scale_length==1
    rows={}
    for name in NAMES:
        original=bpy.data.objects[name]
        before=np.array([list(v.co) for v in original.data.vertices],dtype=np.float32)
        assert before.shape==(8,3) and np.allclose(before[[0,2,4,6],2],-.4,atol=2e-7)
        assert np.allclose(before[[1,3,5,7],2],-.2,atol=2e-7)
        obj=original
        for index in [0,2,4,6]: obj.data.vertices[index].co.z+=.04
        obj.data.update();obj.data.calc_loop_triangles()
        after=np.array([list(v.co) for v in obj.data.vertices],dtype=np.float32)
        assert np.array_equal(after[:,:2],before[:,:2]) and np.array_equal(after[[1,3,5,7]],before[[1,3,5,7]])
        assert [list(p.vertices) for p in original.data.polygons]==[list(p.vertices) for p in obj.data.polygons]
        arrays={'verts':after,'faces':np.array([list(t.vertices) for t in obj.data.loop_triangles],dtype=np.int32),
                'loop_vertices':np.array([v.vertex_index for v in obj.data.loops],dtype=np.int32)}
        for i,layer in enumerate(obj.data.uv_layers):
            arrays['uv'+str(i)]=np.array([list(v.uv) for v in layer.data],dtype=np.float32)
            assert np.array_equal(arrays['uv'+str(i)],np.array([list(v.uv) for v in original.data.uv_layers[i].data],dtype=np.float32))
        normals=np.array([list(obj.data.corner_normals[i].vector) for t in obj.data.loop_triangles for i in t.loops],dtype=np.float32)
        np.savez_compressed(OUT/(name+'.npz'),**arrays)
        np.save(OUT/(name+'-normals.npy'),normals)
        ue=after*np.array([100,-100,100],dtype=np.float32)
        rows[name]={'before_vertices_m':before.tolist(),'after_vertices_m':after.tolist(),
            'matrix_world':[list(r) for r in obj.matrix_world], 'material_slots':[m.name for m in obj.data.materials],
            'uv_channels':len(obj.data.uv_layers),'role':'render' if name==NAMES[0] else 'collision',
            'lods':[{'level':0,'triangles':12,'screen_size':1.0,'bounds_unreal_cm':[ue.min(0).tolist(),ue.max(0).tolist()]}]}
    # libraries.write crashed Blender 5.2 while collecting scene dependencies in
    # cycle1. Save a separate complete copy through the supported mainfile path.
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'GangwayClearance.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'GangwayClearance.blend'))
    assert len(bpy.data.objects)==188
    assert preserved_objects()==untouched
    for name in NAMES:
        bpy.ops.wm.open_mainfile(filepath=str(OUT/'GangwayClearance.blend'))
        obj=bpy.data.objects[name]
        for v in obj.data.vertices: v.co*=100
        obj.matrix_world=Matrix.Identity(4)
        bpy.context.scene.unit_settings.scale_length=.01
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},
            global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,
            mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,
            axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
    assert not bpy.data.is_dirty and sha(SOURCE)==SOURCE_SHA and len(bpy.data.objects)==188
    report={'status':'EXPORTED_SOURCE_PRESERVED','source_sha256':SOURCE_SHA,'author_sha256':sha(__file__),
            'assets':rows,'preserved_185_objects':untouched,'sha256':{p.name:sha(p) for p in OUT.iterdir() if p.is_file()},
            'change':'Only underside vertices +0.04m; top, XY, hinge, topology and UVs unchanged'}
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return {'status':report['status'],'manifest':str(OUT/'manifest.json'),'sha256':sha(OUT/'manifest.json')}
