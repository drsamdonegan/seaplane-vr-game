from pathlib import Path
import numpy as np,json,runpy,bpy
H=Path(__file__).parent;R=Path('C:/Users/User/Desktop/seaplane-vr-game')
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def run():
    assert not bpy.data.is_dirty;d=np.load(H/'inspection.npz');v=d['vertices'];f=d['triangles'];chart=d['chart'];r=d['radius'];chosen=d['selected']&(r[f].mean(1)<85);sf=f[chosen]
    edges=np.concatenate([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]);es=np.sort(edges,axis=1);un,ix,count=np.unique(es,axis=0,return_index=True,return_counts=True);border=edges[ix[count==1]];rings=runpy.run_path(str(R/'scripts/game/author_new_island_rock_patch.py'))['rings'](border.tolist());assert len(rings)==1
    ring=np.array(rings[0],np.int32);p=chart[ring];signed=cross(p,np.roll(p,-1,axis=0)).sum()
    if signed<0:ring=ring[::-1];p=p[::-1]
    a=p;b=np.roll(p,-1,axis=0);ab=b-a;hits=[]
    for i in range(len(p)):
        j=np.arange(i+2,len(p));j=j[(j+1)%len(p)!=i];den=cross(ab[i],ab[j]);okay=abs(den)>1e-10;j=j[okay];den=den[okay];t=cross(a[j]-a[i],ab[j])/den;u=cross(a[j]-a[i],ab[i])/den;hits.extend((i,int(k)) for k in j[(t>1e-8)&(t<1-1e-8)&(u>1e-8)&(u<1-1e-8)])
    area=cross(chart[sf[:,1]]-chart[sf[:,0]],chart[sf[:,2]]-chart[sf[:,0]])
    np.savez_compressed(H/'selected-patch.npz',selected=chosen,boundary=ring)
    report=dict(result='INNER_PATCH_CHART_INSPECTED',selected_faces=int(chosen.sum()),boundary_vertices=len(ring),boundary_proper_crossings=hits,positive_projected_faces=int((area>0).sum()),negative_projected_faces=int((area<0).sum()),boundary_min_edge_length_m=float(np.linalg.norm(ab,axis=1).min()),bounds=[p.min(0).tolist(),p.max(0).tolist()],excluded_outer_faces=int(d['selected'].sum()-chosen.sum()),source_mutated=False)
    (H/'chart-inspection.json').write_text(json.dumps(report,indent=2)+'\n');return report
