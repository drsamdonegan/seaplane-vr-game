"""Survey a connected original-parent patch without changing the Blender scene."""
from pathlib import Path
import numpy as np,bpy,json,hashlib,runpy
H=Path(__file__).parent;S=H.with_name('cliff-cage-v036')
def run():
    q=json.loads((H/'config.json').read_text());source=S/q['candidate'];assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==source.resolve() and hashlib.sha256(source.read_bytes()).hexdigest()==q['immediate_parent_sha256']
    with np.load(S/'SM_Island02_Sector_04.npz') as pack:d={k:pack[k] for k in pack.files}
    v=d['blender_vertices_m'];f=d['triangles'];oldf=d['before_triangles'];orig=int(d['original_vertex_count']);inner=np.zeros(orig,bool);inner[np.arange(33640).reshape(145,232)[:,3:132].ravel()]=True
    caps=runpy.run_path(str(H/'shared-closure.py'))['masks']('SM_Island02_Sector_04',oldf);protected=np.unique(oldf[caps[0]|caps[1]])
    p=q['retopology'];y=-v[:orig,1];z=v[:orig,2];eligible=inner&(y>=p['selection_y_m'][0])&(y<=p['selection_y_m'][1])&(z>=p['selection_z_m'][0])&(z<=p['selection_z_m'][1]);eligible[protected]=False
    selected_parents=np.flatnonzero(np.all(eligible[oldf],axis=1)&~(caps[0]|caps[1]));mask=np.isin(d['parent_faces'],selected_parents);mask[-int(d['common_cap_face_count']):]=False
    patch=f[mask];edges=np.sort(np.concatenate([patch[:,[0,1]],patch[:,[1,2]],patch[:,[2,0]]]),axis=1);uniq,count=np.unique(edges,axis=0,return_counts=True);boundary=uniq[count==1]
    adjacency={}
    for a,b in boundary:adjacency.setdefault(int(a),[]).append(int(b));adjacency.setdefault(int(b),[]).append(int(a))
    bad={k:val for k,val in adjacency.items() if len(val)!=2};assert not bad,dict(bad_degrees=list(bad.items())[:10])
    unseen=set(adjacency);loops=[]
    while unseen:
        first=min(unseen);loop=[first];previous=-1;current=first
        while True:
            nxt=next(x for x in adjacency[current] if x!=previous)
            if nxt==first:break
            assert nxt not in loop;loop.append(nxt);previous,current=current,nxt
        unseen-=set(loop);loops.append(loop)
    xy=np.c_[-v[:,1],v[:,2]].astype(float);rows=[]
    for loop in loops:
        points=xy[loop];area=.5*np.sum(points[:,0]*np.roll(points[:,1],-1)-points[:,1]*np.roll(points[:,0],-1));length=np.linalg.norm(points-np.roll(points,-1,axis=0),axis=1)
        if area<0:loop.reverse()
        rows.append(dict(vertices=len(loop),area_m2=float(abs(area)),minimum_boundary_edge_m=float(length.min()),bounds=[points.min(0).tolist(),points.max(0).tolist()]))
    order=np.argsort([-r['area_m2'] for r in rows]);rows=[rows[i] for i in order];loops=[loops[i] for i in order]
    tri=xy[patch];signed=(tri[:,1,0]-tri[:,0,0])*(tri[:,2,1]-tri[:,0,1])-(tri[:,1,1]-tri[:,0,1])*(tri[:,2,0]-tri[:,0,0])
    used=np.bincount(f.ravel(),minlength=len(v));counts=np.bincount(patch.ravel(),minlength=len(v));interior=np.setdiff1d(np.unique(patch),np.unique(boundary));removable=interior[(counts[interior]==used[interior])&(interior>=orig)]
    np.savez_compressed(H/'boundary-survey.npz',selected_parents=selected_parents,selected_faces=mask,boundary_edges=boundary,loop=np.array(loops[0],np.int32),retirable_vertices=removable)
    r=dict(result='RETOPOLOGY_BOUNDARY_SURVEY',source_sha256=q['immediate_parent_sha256'],source_unchanged=True,selected_parents=len(selected_parents),selected_faces=int(mask.sum()),loops=rows,negative_projected_faces=int((signed< -1e-12).sum()),near_zero_projected_faces=int((abs(signed)<=1e-12).sum()),retirable_nonoriginal_vertices=len(removable),materials=np.unique(d['roles'][mask]).tolist(),protected_cap_vertices=len(protected),note='Read-only topology survey. Only a single simple boundary can be replaced without additional hole handling; final source/native acceptance is still required.')
    (H/'boundary-survey.json').write_text(json.dumps(r,indent=2)+'\n');return r
