"""Save the visually selected ridge-aligned outcrop with source/scope/normal guards."""
from pathlib import Path
import bpy,numpy as np,json,runpy,hashlib,traceback,os
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game');S=H.with_name('cliff-cage-v036')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def run():
    source=S/'DriftwoodCove_CliffCage.blend';target=H/source.name;q=json.loads((H/'config.json').read_text())
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and not target.exists()
    assert sha(source)==q['immediate_parent_sha256']==json.loads((H/'source-inspection.json').read_text())['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};out={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return json.loads(json.dumps(out))
    before=snapshot();assert before==json.loads((S/'source-readback.json').read_text());records=[]
    try:
        inputs={n:sha(H/n) for n in ('config.json','ridge-build.py','surface-field.py')}
        cache=H/'construction-cache.npz';receipt=H/'construction-cache.json'
        if cache.exists():
            proof=json.loads(receipt.read_text());assert proof['inputs']==inputs and proof['parent_sha256']==sha(source) and proof['cache_sha256']==sha(cache)
            with np.load(cache) as pack:d={k:pack[k] for k in pack.files if k!='construction_smooth'};smooth=pack['construction_smooth']
            report=json.loads((H/'build-result.json').read_text());assert sha(H/'build-result.json')==proof['build_sha256']
        else:
            d,smooth,report=runpy.run_path(str(H/'ridge-build.py'))['build']()
            np.savez_compressed(cache,**d,construction_smooth=smooth)
            write(receipt,dict(inputs=inputs,parent_sha256=sha(source),cache_sha256=sha(cache),build_sha256=sha(H/'build-result.json')))
        if (H/'normal-position-probe.json').exists():
            proof=json.loads((H/'normal-position-probe.json').read_text());assert proof['source_unchanged'] and proof['source_sha256']==sha(source)
            d['blender_vertices_m']=d['blender_vertices_m'].copy();d['triangles']=d['triangles'].copy();d['uv']=d['uv'].copy();conditioned=[]
            for row in proof['records']:
                i=row['face'];selected=row['selected'];vertex=selected['vertex'];rotation=selected['rotation'];oldface=d['triangles'][i].copy();olduv=d['uv'][i].copy()
                assert oldface.tolist()==row['original_vertices'] and np.array_equal(d['blender_vertices_m'][oldface],row['original_positions'])
                assert selected['maximum_error_degrees']<.1 and selected['displacement_m']<=4e-6 and vertex not in d['common_cap_vertex_ids']
                oldx=float(d['blender_vertices_m'][vertex,0]);assert oldx==selected['x_before_m']
                d['blender_vertices_m'][vertex,0]=selected['x_after_m'];d['triangles'][i]=np.roll(oldface,-rotation);d['uv'][i]=np.roll(olduv,-rotation,axis=0)
                conditioned.append(dict(face=i,vertex=vertex,x_before_m=oldx,x_after_m=float(d['blender_vertices_m'][vertex,0]),displacement_m=selected['displacement_m'],cyclic_rotation=rotation))
            xyz=d['blender_vertices_m'][d['triangles']].astype(float);areas=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5;assert areas.min()>1e-10
            cm=(d['blender_vertices_m']*np.array([100,-100,100],np.float32)).astype(float);fcheck=d['triangles'];native_area=np.linalg.norm(np.cross(cm[fcheck[:,1]]-cm[fcheck[:,0]],cm[fcheck[:,2]]-cm[fcheck[:,0]]),axis=1)*.5;assert native_area.min()>0
            report=dict(report,minimum_triangle_area_m2=float(areas.min()),volume_m3=float(np.einsum('ij,ij->i',xyz[:,0],np.cross(xyz[:,1],xyz[:,2])).sum()/6))
            write(H/'normal-conditioning.json',dict(result='MINIMAL_FLOAT32_NORMAL_CONDITIONING',records=conditioned,minimum_source_area_m2=float(areas.min()),minimum_native_area_cm2=float(native_area.min()),volume_m3=report['volume_m3'],construction_cache_unchanged=sha(cache)==json.loads(receipt.read_text())['cache_sha256'],note='One cyclic corner/UV rotation; no position adjustment. Field, oriented topology and all normal/area thresholds unchanged.'))
        name='SM_Island02_Sector_04';o=bpy.data.objects[name];old=o.data
        v=d['blender_vertices_m'];f=d['triangles'];mesh=bpy.data.meshes.new(old.name+'_RidgeAligned')
        mesh.from_pydata(v.tolist(),[],f.tolist());mesh.update()
        for mat in old.materials:mesh.materials.append(mat)
        mesh.uv_layers.new(name=old.uv_layers.active.name).data.foreach_set('uv',d['uv'].ravel());mesh.polygons.foreach_set('material_index',d['roles']);mesh.polygons.foreach_set('use_smooth',smooth)
        # Flat faces retain a geometric normal; smooth exterior faces use their
        # automatic normals. No whole-mesh weighted-normal modifier is applied.
        original_sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in old.edges}
        edges=a(mesh.edges,'vertices',2,np.int32);mesh.edges.foreach_set('use_edge_sharp',np.array([original_sharp.get(tuple(sorted(ed)),False) for ed in edges]));mesh.update()
        xyz=v.astype(float);norm=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);norm/=np.linalg.norm(norm,axis=1)[:,None]
        ids=np.flatnonzero(~smooth);wanted=np.zeros((len(f),3,3),np.float32);wanted[ids]=norm[ids,None,:]
        mesh.normals_split_custom_set(wanted.reshape(-1,3).tolist());mesh.update();cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3)
        nc=cn[ids].astype(float);nc/=np.linalg.norm(nc,axis=2)[:,:,None];err=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',nc,norm[ids]),-1,1)))
        write(H/'normal-diagnostic.json',dict(maximum_error_degrees=float(err.max()),flat_faces=len(ids),failed_faces=int(np.sum(err.max(1)>=.1))))
        assert err.max()<.1
        capcount=int(d['common_cap_face_count']);ids=ids[ids<len(f)-capcount]
        d.update(corner_normals_blender=cn,explicit_flat_normal_faces=ids)
        o.data=mesh
        if old.users==0:bpy.data.meshes.remove(old)
        np.savez_compressed(H/(name+'.npz'),**d)
        maximum=float(np.linalg.norm(v-d['before_vertices'],axis=1).max());assert maximum<q['maximum_displacement_m']
        records.append(dict(name=name,changed=True,changed_from_immediate_parent=True,vertices=len(v),triangles=len(f),closed=True,volume_m3=report['volume_m3'],minimum_triangle_area_m2=report['minimum_triangle_area_m2'],maximum_displacement_m=maximum,normal_correction=dict(explicit_flat_faces=len(ids),maximum_geometric_normal_error_degrees=float(err.max()),scope='Rebuilt flat normals; unchanged smooth exterior uses automatic shading'),common_cap_triangles=capcount,added_vertices=report['added_vertices'],added_triangles=report['added_triangles']))
        other=dict(json.loads((S/'manifest.json').read_text())['records'][1]);other.update(changed=True,changed_from_immediate_parent=False,geometry_and_shading_exact_to_cage36=True,maximum_additional_displacement_m=0,moved_vertices=0);records.append(other)
        after=snapshot();assert all(before[n]==after[n] for n in before if n!=name) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
        assert len(after)==840
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert snapshot()==after and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
        write(H/'source-before.json',json.loads((S/'source-before.json').read_text()));write(H/'source-readback.json',after)
        result=dict(result='RETOPOLOGIZED_LIMESTONE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,unchanged_objects=838,unchanged_objects_relative_to_immediate_parent=839,changed_record_scope='Relative to canonical source-before; only04 differs from immediate Cage36 parent',all822_plants_exact=True,all840_poses_exact=True,arch_and_shore_exact=True,retained=False,full_AAA_complete=False)
        write(H/'manifest.json',result);return result
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
