"""Blender MCP: reuse repaired solid; Boolean only a surface free of local folds."""
import importlib.util
from pathlib import Path
import bpy,json
BASE=Path('C:/Users/User/Desktop/seaplane-vr-game/artifacts/islands/island_02/rock-patch-v004/solid-repair-author.py')
s=importlib.util.spec_from_file_location('rock_solid_base_v4',BASE)
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
m.OUT=m.ROOT/'artifacts/islands/island_02/rock-patch-v005'
m.CONFIG=dict(m.CONFIG,revision='rock-patch-v005',difference_self_intersection=False,
    union_solver='MANIFOLD',local_source='artifacts/islands/island_02/rock-patch-v004/remeshed-patch.blend',
    local_source_sha256='d44b2ee7edfa4fc08ccaac7efc0ee7abb1b3fe2c6583e2753a6af2f612bcbc72')

def boolean(obj,operand,operation):
    m.active(obj);mod=obj.modifiers.new('BoundedRock_'+operation,'BOOLEAN')
    mod.object=operand;mod.operation=operation;mod.solver='MANIFOLD' if operation=='UNION' else 'EXACT'
    mod.use_self=False;mod.use_hole_tolerant=True
    bpy.ops.object.modifier_apply(modifier=mod.name)

def begin():
    parent=m.ROOT/m.CONFIG['parent_scene']
    assert m.sha(parent)==m.CONFIG['parent_sha256'] and Path(bpy.data.filepath).resolve()==parent.resolve()
    assert len(bpy.data.objects)==840 and not bpy.data.is_dirty
    m.write('solid-config.json',m.CONFIG)
    local_source=m.ROOT/m.CONFIG['local_source']
    assert m.sha(local_source)==m.CONFIG['local_source_sha256']
    with bpy.data.libraries.load(str(local_source),link=False) as (available,loaded):
        assert available.objects==['REPAIR_LOCAL'];loaded.objects=['REPAIR_LOCAL']
    local=loaded.objects[0];bpy.context.scene.collection.objects.link(local)
    obj=bpy.data.objects[m.CONFIG['target']]
    local.data.materials.clear()
    for material in obj.data.materials:local.data.materials.append(material)
    inset=m.box('REPAIR_INSET',m.CONFIG['overlap_m'])
    boolean(obj,inset,'DIFFERENCE');bpy.data.objects.remove(inset,do_unlink=True)
    check=m.topology(obj);m.write('difference-topology.json',check)
    assert check['nonmanifold_edges']==0 and check['inconsistent_edges']==0,check
    return {'result':'LOCAL_OUTSIDE_DIFFERENCE_VALID','topology':check,'local_source_sha256':m.sha(local_source)}

def finish():
    # The validated outside shell already contains the inset opening.
    assert len(bpy.data.objects)==841
    obj=bpy.data.objects[m.CONFIG['target']];local=bpy.data.objects['REPAIR_LOCAL']
    boolean(obj,local,'UNION');bpy.data.objects.remove(local,do_unlink=True)
    import bmesh,numpy as np
    bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free();obj.data.update()
    check=m.topology(obj);m.write('union-topology.json',check)
    assert check['nonmanifold_edges']==0 and check['inconsistent_edges']==0 and check['volume_m3']>0,check
    v=np.array([tuple(x.co) for x in obj.data.vertices],np.float32);f=np.array([tuple(x.vertices) for x in obj.data.polygons],np.int32)
    np.savez_compressed(m.OUT/'joined-surface.npz',blender_vertices_m=v,triangles=f)
    source=m.OUT/'DriftwoodCove_RockPatch.blend';bpy.context.scene['NI_AAA_ROCK_PATCH']='Local solid pilot; geometry, roots and visual reviews pending.'
    bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    check_mesh=bpy.data.objects[m.CONFIG['target']].data
    assert np.array_equal(v,np.array([tuple(x.co) for x in check_mesh.vertices],np.float32))
    assert np.array_equal(f,np.array([tuple(x.vertices) for x in check_mesh.polygons],np.int32))
    return m.write('manifest.json',{'result':'ROCK_PATCH_LOCAL_SOLID_SOURCE_PILOT','source_sha256':m.sha(source),
        'author_sha256':m.sha(Path(__file__)),'base_author_sha256':m.sha(BASE),'config_sha256':m.sha(m.OUT/'solid-config.json'),
        'objects':len(bpy.data.objects),'topology':check,'triangles':len(f),'source_readback_exact':True,'retention_ready':False})
