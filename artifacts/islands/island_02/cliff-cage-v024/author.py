"""Blender MCP: join the qualified relief over one shared cliff boundary."""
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
    evaluate=runpy.run_path(str(H/'evaluator.py'))['make'](q);refine=runpy.run_path(str(H/'refine.py'));closure=runpy.run_path(str(H/'shared-closure.py'))
    shared={};count=0;shared_changed=0
    for o in bpy.data.objects:
        if not o.name.startswith('SM_Island02_'):continue
        v=a(o.data.vertices,'co',3,np.float32);n=pending.get(o.name,v)
        for b,c in zip(v,n):
            key=b.tobytes()
            if key in shared:
                assert shared[key]==c.tobytes();count+=1;shared_changed+=int(key!=c.tobytes())
            else:shared[key]=c.tobytes()
    assert count==9269 and shared_changed>0
    rows=[];records=[]
    try:
        for index,name in enumerate(names):
            o=bpy.data.objects[name];m=o.data;v=old[name];n=pending[name]
            f=a(m.loops,'vertex_index',1,np.int32).reshape(-1,3);roles=a(m.polygons,'material_index',1,np.int32);smooth=a(m.polygons,'use_smooth',1,np.bool_);uv=a(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2)
            caps=closure['masks'](name,f);external=caps[index];internal=caps[1-index]
            assert np.array_equal(n[np.unique(f[external])],v[np.unique(f[external])])
            raw=runpy.run_path(str(H/'stable-chart.py'))['make'](name,q);top=np.zeros(len(v));ids=np.arange(33640);top[:33640]=v[(ids//232)*232+131,2]
            reuse=H/'precondition-reuse.json'
            if reuse.exists():
                proof=json.loads(reuse.read_text());assert proof['source_sha256']==q['source_sha256']
                for path,digest in proof['inputs'].items():assert sha(H/path)==digest,path
                cache=H/(name+'-precondition.npz');assert sha(cache)==proof['caches'][name]
                with np.load(cache) as stage:
                    assert np.array_equal(stage['original_vertices'],v) and np.array_equal(stage['original_faces'],f)
                    assert np.array_equal(stage['cap_mask'],caps[0]|caps[1])
                    d=json.loads(str(stage['metadata_json']));d.update({k:stage[k] for k in stage.files if k not in ('metadata_json','cap_mask','original_faces','original_vertices')})
                assert np.array_equal(d['vertices'][:len(v)],n)
                write(H/(name+'-cache-readback.json'),dict(result='EXACT_PRECONDITION_CACHE_REUSED',sha256=sha(cache),source_sha256=q['source_sha256'],inputs=proof['inputs']))
            else:
                d=refine['run'](v,n,f,uv,raw,top,q,evaluate,caps[0]|caps[1])
                d=runpy.run_path(str(H/'clip-creases.py'))['run'](d,q,evaluate,caps[0]|caps[1])
                write(H/(name+'-intersection-snaps.json'),json.loads((H/'intersection-snaps.json').read_text()))
                write(H/(name+'-junctions.json'),d['junction_conformance'])
                np.savez_compressed(H/(name+'-precondition.npz'),**{k:x for k,x in d.items() if isinstance(x,np.ndarray)},metadata_json=np.array(json.dumps({k:x for k,x in d.items() if not isinstance(x,np.ndarray)})),cap_mask=caps[0]|caps[1],original_faces=f,original_vertices=v)
            d=runpy.run_path(str(H/'condition.py'))['run'](d,q,caps[0]|caps[1],name)
            d=runpy.run_path(str(H/'local-retriangulation.py'))['run'](d,name)
            ref=d['reference_vertices'];nf=d['triangles'];parents=d['parents']
            cross=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);child=np.cross(ref[nf[:,1]]-ref[nf[:,0]],ref[nf[:,2]]-ref[nf[:,0]])
            winding=np.einsum('ij,ij->i',cross[parents],child)
            # Only retained faces need this old-parent winding check. The temporary
            # shared caps are fully discarded and independently rebuilt below.
            discarded_cap=internal[parents];bad=np.flatnonzero((winding<=0)&~discarded_cap)
            write(H/(name+'-parent-winding.json'),dict(retained_bad_faces=len(bad),discarded_internal_cap_nonpositive_faces=int(((winding<=0)&discarded_cap).sum()),all_nonpositive_retained_faces_reported=True))
            if len(bad):write(H/'winding-failure.json',dict(name=name,count=len(bad),faces=bad[:20].tolist(),parents=parents[bad[:20]].tolist(),triangles=nf[bad[:20]].tolist(),positions=ref[nf[bad[:20]]].tolist(),dot=winding[bad[:20]].tolist()))
            if len(bad):
                np.savez_compressed(H/'winding-stage.npz',**{k:x for k,x in d.items() if isinstance(x,np.ndarray)},original_faces=f,original_vertices=v,retained_bad_faces=bad)
            assert not len(bad)
            assert np.array_equal(d['vertices'][:len(v),2],v[:,2]) and np.array_equal(d['vertices'][:len(v)][v[:,2]<=3],v[v[:,2]<=3])
            assert np.array_equal(nf[external[parents]],f[external]),'External cap changed or subdivided'
            rows.append(dict(name=name,o=o,mesh=m,v=v,f=f,roles=roles,smooth=smooth,refined=d,shared_mask=internal,external_mask=external,sharp={tuple(sorted(e.vertices)):e.use_edge_sharp for e in m.edges}))
        matched=closure['run'](rows,q,evaluate)
        for row in rows:
            o=row['o'];m=row['mesh'];v=row['v'];d=row['refined'];final=row['final'];nv=final['vertices'];nf=final['triangles'];parent=final['parents'];nuv=final['uv'];nr=row['roles'][parent];ns=row['smooth'][parent];capcount=final['common_cap_face_count'];ns[-capcount:]=False
            cage=runpy.run_path(str(H/'evaluator.py'))['diagnostic'](q,final['reference_vertices'].astype(float),np.r_[d['top'],np.zeros(final['cap_added_vertices'])],np.concatenate([d['chart'],np.zeros((final['cap_added_vertices'],3))]));flat=np.all(cage['weight'][nf]>.999999,axis=1)&np.all(np.any(nv!=final['reference_vertices'],axis=1)[nf],axis=1);ns[flat]=False
            mesh=bpy.data.meshes.new(m.name+'_JoinedRelief');mesh.from_pydata(nv.tolist(),[],nf.tolist());mesh.update()
            for mat in m.materials:mesh.materials.append(mat)
            mesh.uv_layers.new(name=m.uv_layers.active.name).data.foreach_set('uv',nuv.ravel());mesh.polygons.foreach_set('material_index',nr);mesh.polygons.foreach_set('use_smooth',ns)
            changed=np.any(nv!=final['reference_vertices'],axis=1);edges=a(mesh.edges,'vertices',2,np.int32);interior=np.all(changed[edges],axis=1)
            bm=bmesh.new();bm.from_mesh(mesh);bm.normal_update();bm.edges.ensure_lookup_table();angle=np.array([e.calc_face_angle(0.0) for e in bm.edges]);closed=all(e.is_manifold and e.is_contiguous for e in bm.edges);volume=bm.calc_volume(signed=True);bmesh_minimum=min(t.calc_area() for t in bm.faces);bm.free()
            # BMFace.calc_area loses precision at world-sized offsets for one
            # microscopic triangle. Local-origin BMesh diagnosis confirms the
            # identical stored triangle is nonzero. Apply the UNCHANGED area
            # criterion directly to those serialized coordinates using edge
            # differences, which is translation invariant.
            stored=a(mesh.vertices,'co',3,np.float32).astype(float)
            assert np.array_equal(stored,nv.astype(np.float32).astype(float))
            areas=np.linalg.norm(np.cross(stored[nf[:,1]]-stored[nf[:,0]],stored[nf[:,2]]-stored[nf[:,0]]),axis=1)*.5;minimum=float(areas.min())
            write(H/(row['name']+'-solid-screen.json'),dict(closed=closed,volume_m3=volume,minimum_triangle_area_m2=minimum,legacy_global_bmesh_minimum_area_m2=bmesh_minimum,area_measured_from_serialized_edge_differences=True,passed=bool(closed and volume>0 and minimum>1e-10)))
            if not (closed and volume>0 and minimum>1e-10):
                np.savez_compressed(H/'final-stage.npz',vertices=nv,triangles=nf,reference_vertices=final['reference_vertices'],uv=nuv,parents=parent,common_cap_face_count=capcount)
            assert closed and volume>0 and minimum>1e-10
            flags=np.array([row['sharp'].get(tuple(sorted(e)),False) for e in edges],bool);flags[interior]=angle[interior]>=math.radians(q['crease_angle_degrees'])
            perimeter=set(tuple(sorted((int(x),int(y)))) for x,y in zip(final['common_cap_vertex_ids'][:final['cap_boundary_count']],np.roll(final['common_cap_vertex_ids'][:final['cap_boundary_count']],-1)))
            for i,e in enumerate(edges):
                if tuple(sorted(e)) in perimeter:flags[i]=True
            mesh.edges.foreach_set('use_edge_sharp',flags);mesh.update()
            normal=runpy.run_path(str(H/'apply-flat-normals.py'))['run'](mesh,nv,nf,ns,final['reference_vertices'],capcount);o.data=mesh
            if m.users==0:bpy.data.meshes.remove(m)
            np.savez_compressed(H/(row['name']+'.npz'),before_vertices=final['reference_vertices'],blender_vertices_m=nv,triangles=nf,before_triangles=row['f'],roles=nr,parent_faces=parent,stable_chart=np.concatenate([d['chart'],np.zeros((final['cap_added_vertices'],3))]),top_values=np.r_[d['top'],np.zeros(final['cap_added_vertices'])],original_vertex_count=len(v),uv=nuv,common_cap_vertex_ids=final['common_cap_vertex_ids'],common_cap_face_count=capcount,cap_boundary_count=final['cap_boundary_count'],corner_normals_blender=normal['corner_normals_blender'],explicit_flat_normal_faces=normal['explicit_flat_normal_faces'])
            records.append(dict(name=row['name'],changed=True,vertices=len(nv),triangles=len(nf),original_vertices=len(v),adaptive_added_vertices=d['added_vertices'],crease_vertices=d['crease_vertices'],crease_edges_conformed=True,conditioning=d['conditioning'],normal_correction=normal['report'],cap_added_vertices=final['cap_added_vertices'],changed_vertices=int(changed.sum()),maximum_displacement_m=float(np.linalg.norm(nv-final['reference_vertices'],axis=1).max()),closed=closed,volume_m3=volume,minimum_triangle_area_m2=minimum,refinement=d['records'],wall_refinement_no_new_uv_seams=True,external_cap_exact=True,original_z_exact=True,below3m_exact=True,common_cap_triangles=capcount))
        after=snapshot();assert all(before[n]==after[n] for n in before if n not in names);assert all(before[n]['matrix']==after[n]['matrix'] for n in before)
        bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True);bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
        assert not bpy.data.is_dirty and snapshot()==after and sha(source)==q['source_sha256']
        write(H/'source-before.json',before);write(H/'source-readback.json',after);write(H/'fragment-layout.json',cells)
        result=dict(result='JOINED_CLIFF_RELIEF_SOURCE_SAVED_REOPENED',pid=os.getpid(),source=str(target),source_sha256=sha(target),parent_sha256=q['source_sha256'],records=records,matched_closure=matched,objects=840,plants=822,unchanged_objects=838,all822_plants_exact=True,all840_poses_exact=True,shared_coarse_comparisons=count,shared_coarse_positions_changed=shared_changed,shared_coarse_positions_match=True,arch_and_shore_exact=True,retained=False,full_AAA_complete=False)
        write(H/'manifest.json',result);return result
    except Exception:
        write(H/'author-failure.json',dict(error=traceback.format_exc(),records=records));bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False);raise
