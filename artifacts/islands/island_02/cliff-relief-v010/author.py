"""Blender MCP: refine under-resolved ledges in two connected cliff solids."""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,runpy,os,traceback,math
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')

def run():
    q=json.loads((H/'config.json').read_text());source=ROOT/q['source'];target=H/q['candidate']
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert sha(source)==q['source_sha256'] and not target.exists()
    assert json.loads((H/'source-inspection.json').read_text())['source_sha256']==q['source_sha256']
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));a=G['array']
    def snapshot():
        cache={};result={}
        for o in bpy.data.objects:
            key=o.data.as_pointer()
            if key not in cache:cache[key]=G['signature'](o)
            result[o.name]=dict(cache[key],matrix=[list(r) for r in o.matrix_world])
        return result
    before=snapshot();assert len(before)==840
    names=[f'SM_Island02_Sector_{i:02d}' for i in q['sectors']];old={n:a(bpy.data.objects[n].data.vertices,'co',3,np.float32) for n in names}
    deform,cells=runpy.run_path(str(H/'field.py'))['make'](old,q);pending={n:deform(n,v) for n,v in old.items()}
    evaluate=runpy.run_path(str(H/'evaluator.py'))['make'](q);refine=runpy.run_path(str(H/'refine.py'))
    shared={};count=0
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        v=a(o.data.vertices,'co',3,np.float32);n=pending.get(o.name,v)
        for b,c in zip(v,n):
            key=b.tobytes()
            if key in shared:assert shared[key]==c.tobytes();count+=1
            else:shared[key]=c.tobytes()
    assert count==9269
    closure=runpy.run_path(str(H/'closure.py'));plans={n:closure['plan'](bpy.data.objects[n],old[n],pending[n]) for n in names}
    records=[]
    try:
        for name in names:
            o=bpy.data.objects[name];v=old[name];n=pending[name];m=o.data;plan=plans[name]
            assert not any(r['rebuilt'] for r in plan['records'])
            f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=a(m.polygons,'material_index',1,np.int32);smooth=a(m.polygons,'use_smooth',1,np.bool_)
            uv=a(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
            sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in m.edges}
            assert np.array_equal(f,plan['faces']), 'Only adaptive refinement changes topology'
            raw=np.load(H.with_name('massing-v033')/(name+'.npz'))['blender_vertices_m'];top=np.zeros(len(v));ids=np.arange(33640);top[:33640]=v[(ids//232)*232+131,2]
            refined=refine['run'](v,n,f,uv,raw,top,q,evaluate);nv=refined['vertices'];nf=refined['triangles'];parent=refined['parents'];nuv=refined['uv'];nr=roles[parent]
            # Every original cap perimeter stays untouched and unsplit.
            actual_edges={tuple(e) for e in np.unique(np.sort(np.concatenate([nf[:,[0,1]],nf[:,[1,2]],nf[:,[2,0]]]),axis=1),axis=0)}
            assert plan['perimeters']<=actual_edges
            cap_vertices=np.unique(np.array(list(plan['perimeters'])));assert np.array_equal(nv[cap_vertices],v[cap_vertices])
            assert np.array_equal(nv[:len(v),2],v[:,2]) and np.array_equal(nv[:len(v)][v[:,2]<=3],v[v[:,2]<=3])
            # Child triangles preserve each original face's winding in the un-deformed chart.
            ref=refined['reference_vertices'];reference_cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
            child_cross=np.cross(ref[nf[:,1]]-ref[nf[:,0]],ref[nf[:,2]]-ref[nf[:,0]])
            assert np.all(np.einsum('ij,ij->i',reference_cross[parent],child_cross)>0)
            mesh=bpy.data.meshes.new(m.name+'_AdaptiveRelief');mesh.from_pydata(nv.tolist(),[],nf.tolist());mesh.update()
            for mat in m.materials:mesh.materials.append(mat)
            mesh.uv_layers.new(name=m.uv_layers.active.name).data.foreach_set('uv',nuv.ravel());mesh.polygons.foreach_set('material_index',nr);mesh.polygons.foreach_set('use_smooth',smooth[parent])
            changed=np.any(nv!=ref,axis=1);edges=a(mesh.edges,'vertices',2,np.int32);interior=np.all(changed[edges],axis=1)
            bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update();bm.edges.ensure_lookup_table();angle=np.array([e.calc_face_angle(0.0) for e in bm.edges]);bm.free()
            flags=np.array([sharp.get(tuple(sorted(e)),False) for e in edges],bool);flags[interior]=angle[interior]>=math.radians(q['crease_angle_degrees'])
            for i,e in enumerate(edges):
                if tuple(sorted(e)) in plan['perimeters']:flags[i]=sharp[tuple(sorted(e))]
            mesh.edges.foreach_set('use_edge_sharp',flags);mesh.update();o.data=mesh
            if m.users==0:bpy.data.meshes.remove(m)
            bm=bmesh.new();bm.from_mesh(mesh);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);area=min(x.calc_area() for x in bm.faces);bm.free()
            assert closed and volume>0 and area>1e-10
            assert refine['uv_seams'](a(mesh.loops,'vertex_index',1,np.int32).reshape(-1,3),a(mesh.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2))==refine['uv_seams'](nf,nuv)
            np.savez_compressed(H/(name+'.npz'),before_vertices=ref,blender_vertices_m=nv,triangles=nf,before_triangles=f,roles=nr,parent_faces=parent,original_vertex_count=len(v),uv=nuv,chart_vertices=refined['chart'],top_heights=refined['top'])
            records.append(dict(name=name,changed=True,vertices=len(nv),triangles=len(nf),original_vertices=len(v),original_triangles=len(f),added_vertices=refined['added_vertices'],original_coarse_vertices_exact=True,
                changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(nv-ref,axis=1).max()),closed=closed,volume_m3=volume,minimum_triangle_area_m2=area,refinement=refined['records'],original_uv_seams=refined['original_uv_seams'],final_uv_seams=refined['final_uv_seams'],no_new_uv_seams=True,
                revised_interior_crease_count=int((flags&interior).sum()),closure=plan['records'],cap_perimeters_exact=True,original_z_exact=True,below3m_exact=True))
        after=snapshot();assert all(before[n]==after[n] for n in before if n not in names);assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['source_sha256']
        write(H/'source-before.json',before);write(H/'source-readback.json',after);write(H/'fragment-layout.json',cells)
        result=dict(result='CLIFF_RELIEF_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],records=records,objects=840,plants=822,unchanged_objects=838,
            all822_plants_exact=True,all840_poses_exact=True,shared_position_comparisons=count,arch_and_shore_exact=True,retained=False,author_sha256=sha(Path(__file__)),config_sha256=sha(H/'config.json'),field_sha256=sha(H/'field.py'),refine_sha256=sha(H/'refine.py'))
        write(H/'manifest.json',result);return result
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
