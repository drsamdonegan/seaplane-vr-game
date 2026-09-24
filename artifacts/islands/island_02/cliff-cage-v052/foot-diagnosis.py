"""Read-only diagnosis of source-child orientation and remaining crossing locality."""
from pathlib import Path
import json,numpy as np,sys
H=Path(__file__).parent
def det(p):return (p[:,1,1]-p[:,0,1])*(p[:,2,2]-p[:,0,2])-(p[:,1,2]-p[:,0,2])*(p[:,2,1]-p[:,0,1])
variant=sys.argv[1];assert variant in ['foot','foot-v2'];report=json.loads((H/(variant+'-collision-geometry.json')).read_text());records=[]
for row in report['records']:
 name=row['name'];old=np.load(H.with_name('cliff-cage-v051')/(name+'.npz'));ov=old['blender_vertices_m'];of=old['triangles'];original=det(ov[of].astype(float));variants=[]
 for suffix in ['-','-final-']:
  s=np.load(H/(variant+suffix+name+'.npz'));f=s['triangles'];p=s['source_faces'];reference=s['reference_vertices'];sign=det(reference[f].astype(float));bad=(abs(original[p])>1e-12)&(sign*original[p]<=0)
  variants.append(dict(stage=suffix,reference_child_yz_flips=int(bad.sum()),source54_flips=int((bad&(p==54)).sum())))
 v=s['vertices'];pairs=np.array(row['proper_intersections'],np.int32).reshape(-1,2);ids=np.unique(pairs);points=v[f[ids]].mean(1) if len(ids) else None;u,n=np.unique(p[ids],return_counts=True);order=np.argsort(n)[-20:];cap=int(s['source_cap_start'])
 records.append(dict(name=name,refinement_stages=variants,proper_intersections=len(pairs),same_source_face_pairs=int((p[pairs[:,0]]==p[pairs[:,1]]).sum()),cap_involved_pairs=int(np.any(p[pairs]>=cap,axis=1).sum()),crossing_centres_bounds_blender_m=[points.min(0).tolist(),points.max(0).tolist()] if points is not None else None,source_face_counts=[[int(a),int(b)] for a,b in zip(u[order],n[order])],source51_face54_vertices=ov[of[54]].tolist(),source51_face54_yz_determinant=float(original[54])))
out=H/(variant+'-diagnosis.json');assert not out.exists();out.write_text(json.dumps(dict(result='FOOT52_FINITE_PRECISION_DIAGNOSIS',variant=variant,records=records),indent=2)+'\n');print(json.dumps(records,indent=2))
