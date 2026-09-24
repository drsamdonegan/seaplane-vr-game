"""Whole-triangle berth bounds and matched source profiles for refined grade."""
from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;p=np.load(H/'grade-patch.npz');f=p['faces'];xy=p['original_vertices'][f,:2].astype(float);a=xy[:,1]-xy[:,0];b=xy[:,2]-xy[:,0];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];rows=[];missing=[]
for x in [-25,-15,0,15,25]:
    for y in [180,185,190,194,197,199,201,203,205,208,213,218,223,228,233]:
        q=np.array([x,-y])-xy[:,0];u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/det;v=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/det;inside=np.flatnonzero((u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7))
        if not len(inside):missing.append([x,y]);continue
        values={}
        for name,key in [('before','original_vertices'),('after','vertices')]:
            z=p[key][f[inside],2];height=z[:,0]*(1-u[inside]-v[inside])+z[:,1]*u[inside]+z[:,2]*v[inside];idx=inside[height.argmax()];t=p[key][f[idx]].astype(float);n=np.cross(t[1]-t[0],t[2]-t[0]);values[name]=dict(z=float(height.max()),slope=float(np.degrees(np.arctan2(np.linalg.norm(n[:2]),abs(n[2])))))
        rows.append(dict(x=x,y=y,**values))
(H/'deep-profiles.json').write_text(json.dumps(dict(result='SOURCE_PROFILE_COMPARISON',samples=rows,missing_outside_selected_sediment=missing,scope='Barycentric top sediment surface profiles; not native pixel-ray or gameplay proof.'),indent=2)+'\n')
d=np.load(H/'proposal.npz');old=np.load(H/'terrain-before.npz');verts=d['vertices'];faces=d['faces'];cut=int(d['unchanged_face_count']);parents=d['parents'];n=len(old['vertices'])
assert np.array_equal(verts[:n,:2],old['vertices'][:,:2]);assert np.all(verts[:n,2]<=old['vertices'][:,2]);assert np.array_equal(faces[:cut],old['faces'][parents[:cut]])
assert np.array_equal(d['materials'],old['materials'][parents]);assert np.array_equal(verts[np.unique(faces[:cut])],old['vertices'][np.unique(faces[:cut])])
assert np.all(p['vertices'][:,2]<=p['original_vertices'][:,2]);assert np.array_equal(p['vertices'][:,:2],p['original_vertices'][:,:2])
r=json.loads((H.with_name('beach-remesh-v001')/'berth-design.json').read_text())['protected_sediment_rectangle_m'];sed=np.isin(d['materials'],[1,3]);t=verts[faces[sed]];x=t[:,:,0];y=-t[:,:,1];cross=(x.min(1)<=r[1][0])&(x.max(1)>=r[0][0])&(y.min(1)<=r[1][1])&(y.max(1)>=r[0][1]);z=float(t[cross,:,2].max());assert z<=-3.001+1e-6
check=dict(result='BROAD_GRADE_GEOMETRY_INVARIANTS_PASS',protected_berth_ceiling_m=z,whole_sediment_triangles_checked=int(cross.sum()),outside_faces_exact=cut,parent_xy_materials_preserved=True,no_raised_vertices=True,dry_vertices_exact=bool(np.array_equal(verts[:n][old['vertices'][:,2]>=-.25],old['vertices'][old['vertices'][:,2]>=-.25])),added_vertices=len(verts)-n,proposal_sha256=hashlib.sha256((H/'proposal.npz').read_bytes()).hexdigest(),whole_goal_accepted=False)
assert check['dry_vertices_exact']
(H/'invariants.json').write_text(json.dumps(check,indent=2)+'\n');print(json.dumps(check))
for row in rows:
    if row['x']==-25 and row['y'] in [199,203,208,213,218]:print(json.dumps(row))
