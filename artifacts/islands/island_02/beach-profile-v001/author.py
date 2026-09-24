"""Blender MCP: reinterpret measured steep flank banks as limestone faces."""
from pathlib import Path
import bpy,numpy as np,json,hashlib,runpy,math,os
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');OUT=Path(__file__).parent
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
    q=json.loads((OUT/'config.json').read_text());source=ROOT/q['parent'];target=OUT/q['candidate']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['parent_sha256'] and not target.exists()
    G=runpy.run_path(str(ROOT/'artifacts/islands/island_02/massing-v030/author-qualified-source.py'));array=G['array']
    def immutable(o):
        m=o.data;h=hashlib.sha256()
        for collection,attribute,width,dtype in [(m.vertices,'co',3,np.float32),(m.loops,'vertex_index',1,np.int32),(m.polygons,'loop_start',1,np.int32),(m.polygons,'loop_total',1,np.int32),(m.polygons,'use_smooth',1,np.bool_),(m.corner_normals,'vector',3,np.float32)]:h.update(array(collection,attribute,width,dtype).tobytes())
        for layer in m.uv_layers:h.update(layer.name.encode());h.update(array(layer.data,'uv',2,np.float32).tobytes())
        sharp=m.attributes.get('sharp_edge')
        if sharp:h.update(array(sharp.data,'value',1,np.bool_).tobytes())
        return dict(geometry_uv_normals_sha256=h.hexdigest(),matrix=[list(r) for r in o.matrix_world],materials=[x.name for x in m.materials])
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=(G['signature'](o),immutable(o))
            a,b=cache[key];result[o.name]=dict(signature=a,immutable=dict(b,matrix=[list(r) for r in o.matrix_world]))
        return result
    before=snapshot();assert len(before)==840 and sum(n.startswith('Island02_Tree_') for n in before)==822
    changes=[];face_arrays={}
    for sector in range(16):
        o=bpy.data.objects[f'SM_Island02_Sector_{sector:02d}'];m=o.data;v=array(m.vertices,'co',3,np.float32)
        assert np.array_equal(v,np.load(ROOT/'artifacts/islands/island_02/massing-v030'/(o.name+'.npz'))['blender_vertices_m'])
        assert all(len(p.vertices)==3 for p in m.polygons)
        faces=array(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=array(m.polygons,'material_index',1,np.int32)
        slots=[x.name for x in m.materials];old=slots.index(q['source_role']);new=slots.index(q['target_role'])
        z=v[faces,2];normals=array(m.polygons,'normal',3,np.float32)
        selected=(roles==old)&(z.min(1)>=q['dry_bank_min_z_m'])&(z.max(1)<=q['dry_bank_max_z_m'])&(normals[:,2]>0)&(normals[:,2]<math.cos(math.radians(q['minimum_bank_slope_degrees'])))
        ids=np.flatnonzero(selected)
        if not len(ids):continue
        modified=roles.copy();modified[ids]=new;m.polygons.foreach_set('material_index',modified);m.update()
        assert set(modified)==set(roles) and np.array_equal(modified[~selected],roles[~selected])
        face_arrays[o.name+'_before']=roles;face_arrays[o.name+'_after']=modified
        changes.append(dict(name=o.name,faces=len(ids),face_indices=ids.tolist(),old_role=old,new_role=new,geometry_unchanged=True))
    assert len(changes)==12 and all(not any(r['name'].endswith('_%02d'%i) for r in changes) for i in (6,7,8,9))
    after=snapshot()
    for name,row in before.items():
        assert row['immutable']==after[name]['immutable'],name
        if name not in {x['name'] for x in changes}:assert row==after[name],name
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['parent_sha256']
    np.savez_compressed(OUT/'face-roles.npz',**face_arrays)
    report=dict(result='ROCKY_SHORE_SOURCE_SAVED_REOPENED',pid=os.getpid(),source_sha256=sha(target),parent_sha256=q['parent_sha256'],config_sha256=sha(OUT/'config.json'),changes=changes,changed_faces=sum(x['faces'] for x in changes),all840_geometries_uvs_normals_poses_exact=True,all822_plants_exact=True,all_submerged_roles_exact=True,retained=False)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(OUT/'source-readback.json').write_text(json.dumps(after,indent=2)+'\n')
    return {k:v for k,v in report.items() if k!='changes'}
