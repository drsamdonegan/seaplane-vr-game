"""Refine measured curved/steep edges of source008's clean chart, with a conforming mesh."""
from pathlib import Path
import bpy,numpy as np,json,runpy,time
H=Path(__file__).parent
def run():
    q=json.loads((H/'config.json').read_text());S=H.parent/q['parent_source'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==S.resolve() and not (H/'candidate.npz').exists();started=time.monotonic()
    G=runpy.run_path(str(H.with_name('massing-v035')/'author-qualified-source.py'));arr=G['array'];m=bpy.data.objects[q['object']].data
    v=arr(m.vertices,'co',3,np.float32);f=arr(m.loops,'vertex_index',1,np.int32).reshape(-1,3);uv=arr(m.uv_layers.active.data,'uv',2,np.float32).reshape(-1,3,2);nn=arr(m.corner_normals,'vector',3,np.float32).reshape(-1,3,3);roles=arr(m.polygons,'material_index',1,np.int32)
    old=np.load(S.parent/'candidate.npz');d=np.load(H/'clean-chart.npz');p=d['points'].copy();tri=d['triangles'].copy();mapping=d['parent_vertex_ids'].copy();pv=v[mapping].astype(float);noriginal=len(p);original_patch_ids=np.flatnonzero(old['affected_faces']);parents=original_patch_ids.copy();spec=q['adaptive_edges'];surface=runpy.run_path(str(H/'surface-field.py'))['Surface']()
    # Establish that the evaluator reproduces the retained geometry before using
    # it for new points. Original vertices remain bit-identical in the candidate.
    ix=np.arange(0,len(p),19);ix=ix[surface.distance_to_boundary(p[ix])>.1];check=surface.evaluate(p[ix]);sampler_error=np.linalg.norm(check-pv[ix],axis=1);assert sampler_error.max()<3e-5,float(sampler_error.max())
    rounds=[]
    for iteration in range(spec['rounds']):
        all_edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]);edges,inverse,count=np.unique(np.sort(all_edges,1),axis=0,return_inverse=True,return_counts=True);face_edges=inverse.reshape(3,-1).T;mid=p[edges].mean(1);a=np.degrees(mid[:,0]/66);pl=np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1);length=np.linalg.norm(pv[edges[:,1]]-pv[edges[:,0]],axis=1)
        lo,hi=spec['angle_degrees'];zl,zh=spec['height_m'];eligible=(count==2)&(a>lo)&(a<hi)&(mid[:,1]>zl)&(mid[:,1]<zh)&(pl>spec['minimum_parent_chart_edge_m']);ids=np.flatnonzero(eligible);samples=surface.evaluate(mid[ids]);error=np.linalg.norm(samples-pv[edges[ids]].mean(1),axis=1)
        chosen=(error>spec['midpoint_error_m'])|(length[ids]>spec['surface_edge_limit_m']);picked=ids[chosen];new_xyz=samples[chosen];newids=np.arange(len(p),len(p)+len(picked),dtype=np.int32);split_map=np.full(len(edges),-1,np.int32);split_map[picked]=newids
        rounds.append(dict(iteration=iteration+1,eligible_edges=len(ids),split_edges=len(picked),maximum_sampled_midpoint_error_m=float(error.max()),over_midpoint_error=int((error>spec['midpoint_error_m']).sum()),over_surface_limit=int((length[ids]>spec['surface_edge_limit_m']).sum())))
        if not len(picked):break
        p=np.concatenate([p,mid[picked]]);pv=np.concatenate([pv,new_xyz]);splits=split_map[face_edges];out=[];out_parent=[]
        for t,s,parent in zip(tri,splits,parents):
            n=int((s>=0).sum())
            if n==0:out.append(t.tolist());out_parent.append(int(parent));continue
            if n==1:
                k=int(np.flatnonzero(s>=0)[0]);a,b,c=np.roll(t,-k);ab=s[k];parts=[[a,ab,c],[ab,b,c]]
            elif n==2:
                k=int(np.flatnonzero(s<0)[0]);a,b,c=np.roll(t,-k);bc=s[(k+1)%3];ca=s[(k+2)%3];parts=[[c,ca,bc]]
                if np.linalg.norm(pv[a]-pv[bc])<=np.linalg.norm(pv[b]-pv[ca]):parts.extend([[a,b,bc],[a,bc,ca]])
                else:parts.extend([[a,b,ca],[b,bc,ca]])
            else:
                a,b,c=t;ab,bc,ca=s;parts=[[a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]]
            out.extend(parts);out_parent.extend([-1]*len(parts))
        tri=np.array(out,np.int32);parents=np.array(out_parent,np.int32)
        signed=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]]);assert signed.min()>1e-10
        (H/'prototype-progress.json').write_text(json.dumps(dict(stage='adaptive_split',rounds=rounds,triangles=len(tri),elapsed=time.monotonic()-started),indent=2)+'\n')
    vv=np.concatenate([v,pv[noriginal:].astype(np.float32)]);mapping=np.r_[mapping,np.arange(len(v),len(vv),dtype=np.int32)];outside=~old['affected_faces'];ff=np.concatenate([f[outside],mapping[tri]]);pids=np.r_[np.flatnonzero(outside),parents];affected=pids<0
    newuv=(p[tri]/q['uv_tile_m']).astype(np.float32);newnn=np.zeros((len(tri),3,3),np.float32);keep=parents>=0;newuv[keep]=uv[parents[keep]];newnn[keep]=nn[parents[keep]]
    alluv=np.concatenate([uv[outside],newuv]);allnn=np.concatenate([nn[outside],newnn]);allroles=np.r_[roles[outside],np.zeros(len(tri),np.int32)]
    assert np.array_equal(vv[:len(v)],v) and np.array_equal(vv[ff[~affected]],v[f[pids[~affected]]]) and np.array_equal(alluv[~affected],uv[pids[~affected]]) and np.array_equal(allnn[~affected],nn[pids[~affected]])
    removed=np.setdiff1d(np.arange(len(f)),pids[pids>=0]);old_support=np.load(H/'root-support-faces.npz')['hit_face_ids'];assert not np.intersect1d(removed,old_support).size,'No original plant support face may be replaced'
    seam_parent_ids=d['parent_vertex_ids'][np.unique(d['edges'][d['edge_count']==1])]
    np.savez_compressed(H/'candidate.npz',vertices=vv,triangles=ff,material_indices=allroles,corner_uv=alluv,normals=allnn,affected_faces=affected,parent_face_ids=pids,parent_vertex_ids=np.r_[np.arange(len(v)),np.full(len(vv)-len(v),-1,np.int32)],parameter_points=p,parameter_triangles=tri,parameter_vertex_ids=mapping,parameter_face_ids=np.arange(int(outside.sum()),len(ff)),seam_parent_vertex_ids=seam_parent_ids)
    r=dict(result='ADAPTIVE_CLEAN_CHART_CANDIDATE',source_saved=False,native_accepted=False,source8_vertices_bit_exact=len(v),outside_faces_positions_uv_normals_exact=int((~affected).sum()),removed_faces=len(removed),new_faces=int(affected.sum()),new_vertices=len(vv)-len(v),vertices=len(vv),triangles=len(ff),triangle_increase=len(ff)-len(f),sampler_maximum_reproduction_error_m=float(sampler_error.max()),sampler_test_vertices=len(ix),minimum_projected_area_m2=float(signed.min()/2),rounds=rounds,method='Conforming selective edge splits with new positions evaluated on the unchanged original source008 rock field. No vertex smoothing, no relief-amplitude change, no normal-gate relaxation, and all original008vertices stay exact.',elapsed=time.monotonic()-started)
    (H/'geometry-review.json').write_text(json.dumps(r,indent=2)+'\n');return r
