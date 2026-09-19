"""Preserve jetty geometry and UVs; shade manufactured curved surfaces continuously."""
from pathlib import Path
import hashlib, json, math
import bpy, numpy as np

H=Path(__file__).parent
P=H.with_name('jetty-v001')
ORIGINAL=P/'DriftwoodCove_BarrelJetty.blend'
FINAL=H/'DriftwoodCove_JettyFinish.blend'

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def arrays(mesh):
    vertices=np.array([v.co[:] for v in mesh.vertices],np.float32)
    faces=np.array([p.vertices[:] for p in mesh.polygons],np.int32)
    uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data],np.float32)
    roles=np.array([p.material_index for p in mesh.polygons],np.int32)
    return vertices,faces,uv,roles

def fingerprint(obj):
    values=arrays(obj.data)
    return dict(vertices=len(values[0]),triangles=len(values[1]),
        geometry_uv_sha256=hashlib.sha256(b''.join(x.tobytes() for x in values)).hexdigest(),
        transform=[list(row) for row in obj.matrix_world],materials=[m.name for m in obj.data.materials])

def inspect():
    assert not bpy.data.filepath and not bpy.data.is_dirty
    original=sha(ORIGINAL)
    bpy.ops.wm.open_mainfile(filepath=str(ORIGINAL),use_scripts=False,load_ui=False)
    rows={}
    for obj in bpy.context.scene.objects:
        assert obj.type=='MESH'
        row=fingerprint(obj)
        row['smooth_faces']=sum(p.use_smooth for p in obj.data.polygons)
        row['role_faces']={m.name:sum(p.material_index==i for p in obj.data.polygons) for i,m in enumerate(obj.data.materials)}
        rows[obj.name]=row
    assert set(rows)=={'SM_Island02_FloatingJetty','SM_Island02_ShoreLink'}
    result=dict(result='JETTY_FINISH_SOURCE_INSPECTED',original_sha256=original,meshes=rows)
    (H/'source-inspection.json').write_text(json.dumps(result,indent=2))
    return result

def components(mesh):
    neighbours=[[] for _ in mesh.vertices]
    for e in mesh.edges:
        a,b=e.vertices;neighbours[a].append(b);neighbours[b].append(a)
    labels=np.full(len(mesh.vertices),-1,np.int32)
    groups=[]
    for start in range(len(labels)):
        if labels[start]>=0:continue
        group=len(groups);stack=[start];labels[start]=group;members=[]
        while stack:
            a=stack.pop();members.append(a)
            for b in neighbours[a]:
                if labels[b]<0:labels[b]=group;stack.append(b)
        groups.append(members)
    return labels,groups

def author():
    assert Path(bpy.data.filepath).resolve()==ORIGINAL.resolve() and not bpy.data.is_dirty
    before=json.loads((H/'source-inspection.json').read_text())
    assert sha(ORIGINAL)==before['original_sha256'] and not FINAL.exists()
    obj=bpy.data.objects['SM_Island02_FloatingJetty'];mesh=obj.data
    assert fingerprint(obj)=={k:v for k,v in before['meshes'][obj.name].items() if k not in ['smooth_faces','role_faces']}
    labels,groups=components(mesh);vertices=arrays(mesh)[0]
    axes={}
    for index,group in enumerate(groups):
        v=vertices[group];q=v-v.mean(axis=0)
        _,singular,basis=np.linalg.svd(q,full_matrices=False)
        if len(singular)>1 and singular[1]<singular[0]*.2:axes[index]=basis[0]
    counts={};flat_caps={};unchanged_wood=0
    for p in mesh.polygons:
        role=mesh.materials[p.material_index].name.removeprefix('Island02Jetty_')
        if role=='wood':
            assert not p.use_smooth;unchanged_wood+=1;continue
        if role in ['blue_barrel','pale_barrel']:
            smooth=abs(p.normal.y)<.9999
        elif role=='rubber':
            smooth=abs(p.normal.z)<.9999
        elif role=='rust':
            smooth=True
        elif role=='rope':
            axis=axes.get(int(labels[p.vertices[0]]))
            smooth=axis is None or abs(float(np.dot(p.normal,axis)))<.9999
        else:raise ValueError(role)
        p.use_smooth=smooth
        (counts if smooth else flat_caps)[role]=(counts if smooth else flat_caps).get(role,0)+1
    mesh.update()
    for obj in bpy.context.scene.objects:
        expected={k:v for k,v in before['meshes'][obj.name].items() if k not in ['smooth_faces','role_faces']}
        assert fingerprint(obj)==expected,'Only smoothing may change'
    recipe=dict(operation='Smooth curved drum, band, rope and fender faces; preserve planar end caps and flat wood',
        original=str(ORIGINAL),original_sha256=before['original_sha256'],smooth_faces=counts,
        flat_cap_faces=flat_caps,wood_faces_unchanged=unchanged_wood,
        positions_indices_uvs_material_roles_object_transforms_exact=True,
        dimensions_collision_envelopes_unchanged=True,whole_goal_accepted=False)
    (H/'recipe.json').write_text(json.dumps(recipe,indent=2))
    bpy.ops.wm.save_as_mainfile(filepath=str(FINAL))
    obj=bpy.data.objects['SM_Island02_FloatingJetty'];mesh=obj.data
    coords,tri,uv,roles=arrays(mesh)
    normals=np.array([n.vector[:] for n in mesh.corner_normals],np.float32)
    np.savez_compressed(H/(obj.name+'.npz'),blender_vertices_m=coords,unreal_vertices_cm=coords*np.array([100,-100,100],np.float32),triangles=tri,uv=uv,material_indices=roles,corner_normals=normals)
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();bpy.context.scene.unit_settings.scale_length=.01
    fbx=H/(obj.name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,
        apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,
        mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,
        axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    bpy.ops.wm.open_mainfile(filepath=str(FINAL),use_scripts=False,load_ui=False)
    result=verify_saved()
    result.update(source=str(FINAL),source_sha256=sha(FINAL),fbx_sha256=sha(fbx),arrays_sha256=sha(H/'SM_Island02_FloatingJetty.npz'))
    (H/'source-manifest.json').write_text(json.dumps(result,indent=2))
    return result

def verify_saved():
    assert Path(bpy.data.filepath).resolve()==FINAL.resolve() and not bpy.data.is_dirty
    before=json.loads((H/'source-inspection.json').read_text());recipe=json.loads((H/'recipe.json').read_text())
    assert sha(ORIGINAL)==before['original_sha256']
    rows={}
    for obj in bpy.context.scene.objects:
        expected={k:v for k,v in before['meshes'][obj.name].items() if k not in ['smooth_faces','role_faces']}
        assert fingerprint(obj)==expected
        rows[obj.name]=fingerprint(obj)
    mesh=bpy.data.objects['SM_Island02_FloatingJetty'].data
    assert sum(p.use_smooth for p in mesh.polygons)==sum(recipe['smooth_faces'].values())
    assert not any(p.use_smooth for p in bpy.data.objects['SM_Island02_ShoreLink'].data.polygons)
    return dict(result='JETTY_FINISH_SOURCE_SAVED_VERIFIED',meshes=rows,smooth_faces=recipe['smooth_faces'],flat_caps=recipe['flat_cap_faces'],scope='Source geometry, UVs, roles, transforms and original file exact. Surface normal revision only; native comparison still required.')
