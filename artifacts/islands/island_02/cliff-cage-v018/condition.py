"""Collapse short inserted edges with closed-manifold link and orientation guards."""
from pathlib import Path
import numpy as np,runpy,json
H=Path(__file__).parent

def run(d,q,cap_mask,name):
    p=q['conditioning'];v=d['vertices'].astype(float);ref=d['reference_vertices'].astype(float);f=d['triangles'].copy();uv=d['uv'].copy();parents=d['parents'];original=int(d['original_vertex_count'])
    seam_fn=runpy.run_path(str(H/'refine.py'))['uv_seams'];old_seams=seam_fn(f,uv);protected=set(np.unique(f[cap_mask[parents]]).tolist())
    for edge in old_seams:protected.update(edge)
    changed=np.any(v!=ref,axis=1);protected.update(np.flatnonzero(~changed).tolist())
    alive=np.ones(len(f),bool);incident=[set() for _ in v]
    for face,tri in enumerate(f):
        for vertex in tri:incident[int(vertex)].add(face)
    def neighbours(vertex):
        return {int(n) for i in incident[vertex] for n in f[i] if n!=vertex}
    collapsed=[];rejected={};uv_shift=0.;removed=set()
    for iteration in range(8):
        ff=f[alive];edges=np.unique(np.sort(np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1),axis=0);length=np.linalg.norm(v[edges[:,0]]-v[edges[:,1]],axis=1);order=np.flatnonzero(length<p['maximum_edge_m'])
        # Spend the unchanged repair budget on actual invalid faces first. Merely
        # shortest-first exhausted it on valid slivers while leaving zero-area
        # triangles whose short edge was slightly longer. All acceptance/link/
        # orientation/UV/position constraints below remain identical.
        areas=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)*.5
        invalid=np.array([any(areas[k]<=p['minimum_area_m2'] for k in incident[int(edges[i,0])]&incident[int(edges[i,1])]) for i in order])
        order=order[np.lexsort((length[order],~invalid))];count=0
        for index in order:
            if len(collapsed)>=p['maximum_collapses_per_mesh']:break
            a,b=map(int,edges[index]);reason=None
            if a in removed or b in removed:continue
            if a in protected and b in protected:reason='both_protected_boundary_or_uv_vertices'
            elif a<original and b<original:reason='both_original_vertices'
            else:
                keep,drop=(a,b) if a in protected else (b,a) if b in protected else ((a,b) if a<b else (b,a))
                if drop<original:reason='original_drop'
                else:
                    edge_faces=incident[a]&incident[b]
                    opposite={int(x) for i in edge_faces for x in f[i] if x not in (a,b)}
                    if len(edge_faces)!=2 or len(opposite)!=2 or neighbours(a)&neighbours(b)!=opposite:reason='link_condition'
                    else:
                        affected=sorted(incident[drop]-edge_faces);old=f[affected];new=old.copy();new[new==drop]=keep
                        nc=np.cross(v[new[:,1]]-v[new[:,0]],v[new[:,2]]-v[new[:,0]]);oc=np.cross(v[old[:,1]]-v[old[:,0]],v[old[:,2]]-v[old[:,0]])
                        rn=np.cross(ref[new[:,1]]-ref[new[:,0]],ref[new[:,2]]-ref[new[:,0]]);ro=np.cross(ref[old[:,1]]-ref[old[:,0]],ref[old[:,2]]-ref[old[:,0]])
                        if np.any(np.einsum('ij,ij->i',nc,oc)<=0) or np.any(np.einsum('ij,ij->i',rn,ro)<=0) or np.any(np.linalg.norm(nc,axis=1)*.5<=p['minimum_area_m2']):reason='orientation_or_area'
                        else:
                            # Only the removable endpoint must be off seams/caps. A
                            # protected endpoint can remain exactly where it is.
                            # Use this nonseam edge's UV side, not the other side of
                            # an unrelated seam incident to the retained endpoint.
                            assert drop not in protected
                            keep_values=np.array([uv[i,k] for i in edge_faces for k,n in enumerate(f[i]) if n==keep]);assert np.max(np.ptp(keep_values,axis=0))<=p['uv_continuity_tolerance']
                            keep_uv=keep_values[0]
                            for face in sorted(incident[drop]):
                                old_tri=f[face].copy()
                                for vertex in old_tri:incident[int(vertex)].discard(face)
                                if face in edge_faces:alive[face]=False;continue
                                at=np.flatnonzero(f[face]==drop);uv_shift=max(uv_shift,float(np.max(abs(uv[face,at]-keep_uv))));f[face,at]=keep;uv[face,at]=keep_uv
                                for vertex in f[face]:incident[int(vertex)].add(face)
                            removed.add(drop);collapsed.append(dict(keep=keep,drop=drop,length_m=float(length[index]),removed_faces=sorted(edge_faces),affected_faces=len(affected)));count+=1
                            assert len(collapsed)<=p['maximum_collapses_per_mesh']
            if reason:rejected[reason]=rejected.get(reason,0)+1
        if not count or len(collapsed)>=p['maximum_collapses_per_mesh']:break
    result=dict(d);result['triangles']=f[alive];result['uv']=uv[alive];result['parents']=parents[alive]
    after_seams=seam_fn(result['triangles'],result['uv']);assert after_seams==old_seams,'Conditioning changed UV seam set'
    assert np.array_equal(result['vertices'],d['vertices']) and np.array_equal(result['reference_vertices'],d['reference_vertices'])
    ff=result['triangles'];area=np.linalg.norm(np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]]),axis=1)*.5
    report=dict(result='INSERTED_CREASE_EDGE_CONDITIONING',collapses=len(collapsed),triangles_removed=int((~alive).sum()),maximum_edge_m=max([r['length_m'] for r in collapsed],default=0),maximum_uv_change=float(uv_shift),all_existing_positions_exact=True,original_vertices_removed=0,protected_cap_vertices_unchanged=True,uv_seam_set_exact=True,uv_seams_before=len(old_seams),uv_seams_after=len(after_seams),minimum_area_m2=float(area.min()),faces_below1e7_square_metres=int((area<1e-7).sum()),rejected=rejected,operations=collapsed)
    report['collapse_budget_reached']=len(collapsed)==p['maximum_collapses_per_mesh']
    (H/(name+'-conditioning.json')).write_text(json.dumps(report,indent=2)+'\n');result['conditioning']={k:x for k,x in report.items() if k!='operations'}
    return result
