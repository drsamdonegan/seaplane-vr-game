"""Inspect a connected, nonfolded upper-rock domain, protecting actual support fans."""
from pathlib import Path
import json,runpy,bpy,numpy as np,time
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
    q=json.loads((H/'config.json').read_text());assert not bpy.data.is_dirty;start=time.monotonic();d=np.load(H/'crest-inspection.npz');v=d['vertices'];f=d['triangles'];a=d['angle_radians'];r=d['radius'];roles=d['material_indices'];u=a*66;chart=np.c_[u,v[:,2]];ac=np.degrees(a[f].mean(1));z=v[f,2].mean(1);rc=r[f].mean(1);t=chart[f].mean(1);area=cross(chart[f[:,1]]-chart[f[:,0]],chart[f[:,2]]-chart[f[:,0]])
    support=np.load(H/'root-support-faces.npz');rootids=np.unique(support['hit_face_ids']);rootids=rootids[rootids>=0];protected=np.unique(f[rootids]);bad_material_vertices=np.unique(f[~np.isin(roles,[0,2])]);excluded=np.union1d(protected,bad_material_vertices)
    # The domain lies above the qualified detailed wall. All root-support and
    # rock/soil boundary fans stay exact. This pass inspects only; it does not
    # mutate Blender or author a candidate.
    xyz=v[f];norm=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None]
    eligible=(roles==0)|((roles==2)&(rc<88)&(norm[:,2]<.92))
    chosen=(ac>194)&(ac<218)&(z>38)&(z<58)&(rc<107)&eligible&(area>1e-5)&d['first_sheet_0']&~np.isin(f,excluded).any(1)
    initial=int(chosen.sum());removed_forks=[]
    for step in range(50):
        sf=f[chosen];es=np.sort(np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]),1);edge,count=np.unique(es,axis=0,return_counts=True);boundary=edge[count==1];ids,deg=np.unique(boundary,return_counts=True);bad=ids[deg!=2]
        if not len(bad):break
        remove=chosen&np.isin(f,bad).any(1);chosen[remove]=False;removed_forks.append(int(remove.sum()))
    assert not len(bad),'Boundary repair did not converge'
    parent=np.arange(len(v))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for aa,bb,cc in f[chosen]:
        ra=root(aa)
        for x in (bb,cc):
            rx=root(x)
            if rx!=ra:parent[rx]=ra
    labels=np.array([root(t[0]) for t in f[chosen]]);ids,counts=np.unique(labels,return_counts=True);chosen[np.flatnonzero(chosen)[labels!=ids[np.argmax(counts)]]]=False;sf=f[chosen]
    edges=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);es=np.sort(edges,1);edge,ix,count=np.unique(es,axis=0,return_index=True,return_counts=True);border=edges[ix[count==1]];loops=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['rings'](border.tolist());loops=[np.array(l,np.int32) for l in loops];loops.sort(key=lambda l:abs(cross(chart[l],np.roll(chart[l],-1,axis=0)).sum()),reverse=True)
    segments=np.array([(aa,bb) for l in loops for aa,bb in zip(chart[l],np.roll(chart[l],-1,axis=0))]);aa=segments[:,0];bb=segments[:,1];ab=bb-aa;hits=[]
    for i in range(len(aa)):
        j=np.arange(i+1,len(aa));den=cross(ab[i],ab[j]);good=abs(den)>1e-10;j=j[good];den=den[good];tt=cross(aa[j]-aa[i],ab[j])/den;ss=cross(aa[j]-aa[i],ab[i])/den;hits.extend((i,int(k)) for k in j[(tt>1e-8)&(tt<1-1e-8)&(ss>1e-8)&(ss<1-1e-8)])
    np.savez_compressed(H/'selected-crest.npz',selected=chosen,boundary=np.concatenate(loops),ring_sizes=np.array([len(l) for l in loops],np.int32),chart=chart)
    out=dict(result='CREST_DOMAIN_INSPECTED',initial_faces=initial,selected_faces=int(chosen.sum()),removed_forks=removed_forks,connected_components=counts.tolist(),boundary_loops=[dict(vertices=len(l),signed_area=float(cross(chart[l],np.roll(chart[l],-1,axis=0)).sum()/2),bounds=[chart[l].min(0).tolist(),chart[l].max(0).tolist()]) for l in loops],proper_boundary_crossings=hits,selected_z_bounds=[float(v[np.unique(sf),2].min()),float(v[np.unique(sf),2].max())],root_support_faces_affected=int(np.isin(np.flatnonzero(chosen),rootids).sum()),source_mutated=False,elapsed=time.monotonic()-start)
    (H/'crest-domain.json').write_text(json.dumps(out,indent=2)+'\n');return out
