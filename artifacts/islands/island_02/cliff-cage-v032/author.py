"""Apply one diagnosed source-float32 step; preserve all topology, art layout and other objects."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback
H=Path(__file__).parent;S=H.with_name('cliff-cage-v031')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def run():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];target=H/q['candidate']
    assert not target.exists() and Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
    assert json.loads((H/'source-inspection.json').read_text())['source_sha256']==sha(source)
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};out={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            out[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return json.loads(json.dumps(out))
    before=snapshot();assert before==json.loads((S/'source-readback.json').read_text())
    try:
        proof=json.loads((H/'import-loss-analysis.json').read_text());assert proof['source_sha256']==sha(source) and not proof['proposal']['applied']
        fix=proof['proposal'];name='SM_Island02_Sector_04';o=bpy.data.objects[name];mesh=o.data
        with np.load(S/(name+'.npz')) as pack:d={k:pack[k] for k in pack.files}
        v=d['blender_vertices_m'].copy();f=d['triangles'];i=fix['vertex'];old_v=v.copy()
        assert np.array_equal(v[i],fix['before']) and np.array_equal(a(mesh.vertices,'co',3,np.float32),v)
        v[i]=np.array(fix['after'],np.float32);assert np.count_nonzero(v!=old_v)==1 and abs(float(v[i,0])-float(old_v[i,0]))<2e-5
        assert np.array_equal(v[:,1:],old_v[:,1:]) and i not in d['common_cap_vertex_ids']
        mesh.vertices[i].co.x=float(v[i,0]);mesh.update()
        assert np.array_equal(a(mesh.vertices,'co',3,np.float32),v) and np.array_equal(a(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3),f)
        assert np.array_equal(a(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2),d['uv'])
        smooth=a(mesh.polygons,'use_smooth',1,np.bool_);xyz=v.astype(float);cross=np.cross(xyz[f[:,1]]-xyz[f[:,0]],xyz[f[:,2]]-xyz[f[:,0]]);length=np.linalg.norm(cross,axis=1);norm=cross/length[:,None];ids=np.flatnonzero(~smooth)
        assert length.min()*.5>1e-10
        wanted=np.zeros((len(f),3,3),np.float32);wanted[ids]=norm[ids,None,:];mesh.normals_split_custom_set(wanted.reshape(-1,3).tolist());mesh.update()
        cn=a(mesh.corner_normals,'vector',3,np.float32).reshape(-1,3,3);actual=cn[ids].astype(float);actual/=np.linalg.norm(actual,axis=2)[:,:,None]
        err=np.degrees(np.arccos(np.clip(np.einsum('ijk,ik->ij',actual,norm[ids]),-1,1)));write(H/'normal-diagnostic.json',dict(maximum_error_degrees=float(err.max()),failed_faces=int(np.sum(err.max(1)>=.1))))
        assert err.max()<.1
        cm=v*np.array([100,-100,100],np.float32);tri=cm[f].astype(float);native_area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)*.5;assert native_area.min()>0
        bm=bmesh.new();bm.from_mesh(mesh);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free();assert closed and volume>0
        d.update(blender_vertices_m=v,corner_normals_blender=cn);np.savez_compressed(H/(name+'.npz'),**d)
        after=snapshot();assert len(after)==840 and all(before[n]==after[n] for n in before if n!=name) and all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert snapshot()==after and not bpy.data.is_dirty and sha(source)==q['immediate_parent_sha256']
        records=json.loads((S/'manifest.json').read_text())['records'];records[0].update(minimum_triangle_area_m2=float(length.min()*.5),volume_m3=volume,maximum_additional_displacement_m=fix['displacement_m'],moved_vertices=1,added_vertices=0,added_triangles=0,normal_correction=dict(explicit_flat_faces=len(d['explicit_flat_normal_faces']),maximum_geometric_normal_error_degrees=float(err.max()),scope='Geometric flat normals rebuilt after one X precision step'))
        records[1].update(geometry_and_shading_exact_to_cage31=True,changed_from_immediate_parent=False)
        write(H/'source-before.json',json.loads((S/'source-before.json').read_text()));write(H/'source-readback.json',after)
        applied=dict(fix,applied=True,source_sha256=sha(target),immediate_parent_sha256=sha(source),topology_uv_other_positions_exact=True,minimum_native_triangle_area_cm2=float(native_area.min()),closed=closed,volume_m3=volume)
        write(H/'precision-correction.json',applied)
        result=dict(result='NATIVE_PRECISION_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],immediate_parent_source=str(source),immediate_parent_sha256=sha(source),records=records,objects=840,plants=822,unchanged_objects=838,unchanged_objects_relative_to_immediate_parent=839,all822_plants_exact=True,all840_poses_exact=True,arch_and_shore_exact=True,retained=False,full_AAA_complete=False)
        write(H/'manifest.json',result);return result
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc()));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
