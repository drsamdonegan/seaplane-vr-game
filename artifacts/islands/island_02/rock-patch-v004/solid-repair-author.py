"""Blender MCP pilot: resolve folded scan fitting within a bounded rock volume."""
from pathlib import Path
import hashlib,json,math
import bpy,bmesh,numpy as np
from mathutils import Matrix,Vector
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/rock-patch-v004'
CONFIG={
    'feature_id':'island_02','revision':'rock-patch-v004',
    'parent_scene':'artifacts/islands/island_02/rock-patch-v003/DriftwoodCove_RockPatch.blend',
    'parent_sha256':'f80488e408b17c0da2ee156d4920a729e4c6951f21cbba61427e42e97aee9de7',
    'target':'SM_Island02_Sector_08','centre_xy_m':[0,161.16],
    'angle_deg':99.875,'clip_min_tangent_radial_z_m':[-11.2,76,12],
    'clip_max_tangent_radial_z_m':[11.2,94,36],
    'overlap_m':0.24,'voxel_size_m':0.08,'adaptivity':0.0,
    'uv_tile_m':8,'retention_ready':False,
    'intent':'Local solid remesh only; resolve fitter crossings before native comparison.'
}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2)+'\n')
    return value
def frame():
    a=math.radians(CONFIG['angle_deg'])
    return np.array([[-math.sin(a),-math.cos(a),0],[math.cos(a),-math.sin(a),0],[0,0,1]])
def box(name,margin=0):
    lo=np.array(CONFIG['clip_min_tangent_radial_z_m'])+margin
    hi=np.array(CONFIG['clip_max_tangent_radial_z_m'])-margin
    centre=(lo+hi)/2;size=hi-lo
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj=bpy.context.object;obj.name=name
    transform=Matrix(frame().T).to_4x4()
    transform.translation=Vector(centre@frame()+[0,-161.16,0])
    obj.matrix_world=transform;obj.scale=Vector(size)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return obj
def active(obj):
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
def boolean(obj,operand,operation):
    active(obj);mod=obj.modifiers.new('BoundedRock_'+operation,'BOOLEAN')
    mod.object=operand;mod.operation=operation;mod.solver='EXACT';mod.use_self=True;mod.use_hole_tolerant=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
def topology(obj):
    bm=bmesh.new();bm.from_mesh(obj.data)
    r={'vertices':len(bm.verts),'faces':len(bm.faces),'edges':len(bm.edges),
       'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),
       'inconsistent_edges':sum(not e.is_contiguous for e in bm.edges),
       'volume_m3':bm.calc_volume(signed=True)}
    bm.free();return r
def begin():
    assert OUT.resolve().drive.upper()=='D:'
    parent=ROOT/CONFIG['parent_scene']
    assert sha(parent)==CONFIG['parent_sha256'] and not bpy.data.is_dirty
    assert Path(bpy.data.filepath).resolve()==parent.resolve() and len(bpy.data.objects)==840
    assert not (OUT/'DriftwoodCove_RockPatch.blend').exists()
    obj=bpy.data.objects[CONFIG['target']];assert not obj.modifiers
    assert obj.matrix_world==Matrix.Identity(4)
    write('solid-config.json',CONFIG)
    local=obj.copy();local.data=obj.data.copy();local.name='REPAIR_LOCAL';bpy.context.scene.collection.objects.link(local)
    clip=box('REPAIR_CLIP')
    boolean(local,clip,'INTERSECT')
    write('clip-topology.json',topology(local))
    active(local);mod=local.modifiers.new('LocalFineVolume','REMESH')
    mod.mode='VOXEL';mod.voxel_size=CONFIG['voxel_size_m'];mod.adaptivity=CONFIG['adaptivity'];mod.use_smooth_shade=True
    bpy.ops.object.modifier_apply(modifier=mod.name)
    check=topology(local);write('remesh-topology.json',check)
    assert check['nonmanifold_edges']==0 and check['inconsistent_edges']==0 and check['volume_m3']>0,check
    bpy.data.objects.remove(clip,do_unlink=True)
    # This complete bounded volume is rock. The unchanged sector retains its
    # original material slots and UVs through Boolean difference and union.
    local.data.polygons.foreach_set('material_index',np.zeros(len(local.data.polygons),np.int32))
    local.data.polygons.foreach_set('use_smooth',np.ones(len(local.data.polygons),bool))
    uv=local.data.uv_layers.get('UVMap') or local.data.uv_layers.new(name='UVMap')
    v=np.array([tuple(x.co) for x in local.data.vertices]);chart=(v-[0,-161.16,0])@frame().T
    loops=np.array([x.vertex_index for x in local.data.loops])
    uv.data.foreach_set('uv',(chart[loops][:,[0,2]]/CONFIG['uv_tile_m']).astype(np.float32).ravel())
    local.data.update()
    return write('begin-result.json',{'result':'LOCAL_SOLID_PREPARED','topology':check,
        'objects':len(bpy.data.objects),'dirty':bpy.data.is_dirty,'next':'finish() joins the retained sector outside the inset clip box'})

def finish():
    # Background MCP mutations do not reliably set Blender's UI dirty bit.
    assert len(bpy.data.objects)==841 and Path(bpy.data.filepath).resolve()==(ROOT/CONFIG['parent_scene']).resolve()
    obj=bpy.data.objects[CONFIG['target']];local=bpy.data.objects['REPAIR_LOCAL']
    inset=box('REPAIR_INSET',CONFIG['overlap_m'])
    boolean(obj,inset,'DIFFERENCE');write('difference-topology.json',topology(obj))
    bpy.data.objects.remove(inset,do_unlink=True)
    boolean(obj,local,'UNION');bpy.data.objects.remove(local,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free();obj.data.update()
    check=topology(obj);write('union-topology.json',check)
    assert check['nonmanifold_edges']==0 and check['inconsistent_edges']==0 and check['volume_m3']>0,check
    assert len(bpy.data.objects)==840
    v=np.array([tuple(x.co) for x in obj.data.vertices],np.float32)
    f=np.array([tuple(x.vertices) for x in obj.data.polygons],np.int32)
    np.savez_compressed(OUT/'joined-surface.npz',blender_vertices_m=v,triangles=f)
    bpy.context.scene['NI_AAA_ROCK_PATCH']='Bounded solid remesh source pilot; native and visual qualification pending.'
    source=OUT/'DriftwoodCove_RockPatch.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(source),compress=True)
    bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    saved=bpy.data.objects[CONFIG['target']].data
    assert np.array_equal(v,np.array([tuple(x.co) for x in saved.vertices],np.float32))
    assert np.array_equal(f,np.array([tuple(x.vertices) for x in saved.polygons],np.int32))
    return write('manifest.json',{'result':'ROCK_PATCH_LOCAL_SOLID_SOURCE_PILOT',
        'source_sha256':sha(source),'author_sha256':sha(Path(__file__)),
        'config_sha256':sha(OUT/'solid-config.json'),'objects':840,'target':CONFIG['target'],
        'topology':check,'triangles':len(f),'source_readback_exact':True,'retention_ready':False,
        'scope':'Voxel reconstruction at 0.08m is bounded to the declared volume. Topological closure is not intersection or visual acceptance.'})
