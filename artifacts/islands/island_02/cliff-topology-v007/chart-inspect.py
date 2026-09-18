from pathlib import Path
import numpy as np,json,runpy,bpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
    assert not bpy.data.is_dirty;d=np.load(H/'inspection.npz');v=d['vertices'];f=d['triangles'];chart=d['chart'];chosen=d['selected'].copy();sf=f[chosen];parent=np.arange(len(v))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for a,b,c in sf:
        ra=root(a)
        for p in (b,c):
            rp=root(p)
            if rp!=ra:parent[rp]=ra
    labels=np.array([root(t[0]) for t in sf]);ids,counts=np.unique(labels,return_counts=True);primary=ids[np.argmax(counts)];excluded=int(np.sum(labels!=primary));chosen[np.flatnonzero(chosen)[labels!=primary]]=False;sf=f[chosen]
    edges=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);es=np.sort(edges,axis=1);un,ix,count=np.unique(es,axis=0,return_index=True,return_counts=True);border=edges[ix[count==1]];loops=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['rings'](border.tolist())
    loops=[np.array(l,np.int32) for l in loops];loops.sort(key=lambda l:abs(cross(chart[l],np.roll(chart[l],-1,axis=0)).sum()),reverse=True)
    segments=[]
    for l in loops:
        p=chart[l];segments.extend(zip(p,np.roll(p,-1,axis=0)))
    segments=np.array(segments);a=segments[:,0];b=segments[:,1];ab=b-a;hits=[]
    for i in range(len(a)):
        j=np.arange(i+1,len(a));den=cross(ab[i],ab[j]);okay=abs(den)>1e-10;j=j[okay];den=den[okay];t=cross(a[j]-a[i],ab[j])/den;u=cross(a[j]-a[i],ab[i])/den;hits.extend((i,int(k)) for k in j[(t>1e-8)&(t<1-1e-8)&(u>1e-8)&(u<1-1e-8)])
    area=cross(chart[sf[:,1]]-chart[sf[:,0]],chart[sf[:,2]]-chart[sf[:,0]]);np.savez_compressed(H/'selected-patch.npz',selected=chosen,boundary=np.concatenate(loops),ring_sizes=np.array([len(l) for l in loops],np.int32))
    report=dict(result='INTEGRATION_DOMAIN_INSPECTED',selected_faces=int(chosen.sum()),connected_components=[int(x) for x in counts],excluded_disconnected_faces=excluded,boundary_vertices=sum(map(len,loops)),boundary_loops=[dict(vertices=len(l),signed_area=float(cross(chart[l],np.roll(chart[l],-1,axis=0)).sum()/2),bounds=[chart[l].min(0).tolist(),chart[l].max(0).tolist()]) for l in loops],boundary_proper_crossings=hits,positive_projected_faces=int((area>0).sum()),negative_projected_faces=int((area<0).sum()),boundary_min_edge_length_m=float(np.linalg.norm(ab,axis=1).min()),source_mutated=False)
    (H/'chart-inspection.json').write_text(json.dumps(report,indent=2)+'\n');return report
