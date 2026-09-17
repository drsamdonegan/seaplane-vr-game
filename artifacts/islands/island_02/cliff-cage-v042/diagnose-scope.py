"""Read saved failed candidate; classify intersections and changed root support."""
from pathlib import Path
import json,numpy as np
H=Path(__file__).parent;S=H.with_name('cliff-cage-v038')
def run():
 report=json.loads((H/'geometry-review.json').read_text());records=[]
 for row in report['records']:
  name=row['name'];d=np.load(H/(name+'.npz'));v=d['blender_vertices_m'];f=d['triangles'];capstart=len(f)-int(d['common_cap_face_count']);pairs=np.asarray(row['proper_intersections'],int);groups={}
  for pair in pairs:
   label='cap-cap' if np.all(pair>=capstart) else 'wall-cap' if np.any(pair>=capstart) else 'wall-wall'
   groups.setdefault(label,[]).append(pair)
  details=[]
  for label,items in groups.items():
   items=np.asarray(items);points=v[f[np.unique(items)]];centres=points.mean(1);sizes=np.linalg.norm(points[:,[1,2,0]]-points,axis=2).max(1)
   details.append(dict(kind=label,pairs=len(items),distinct_faces=len(np.unique(items)),xyz_min_m=points.reshape(-1,3).min(0).tolist(),xyz_max_m=points.reshape(-1,3).max(0).tolist(),edge_length_percentiles_m=np.percentile(sizes,[0,50,95,100]).tolist(),representative_pairs=items[:8].tolist()))
  records.append(dict(name=name,groups=details))
 root_failure=json.loads((H/'source-root-failure.json').read_text());plants=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];oldroots=json.loads((S/'source-scope-root-review.json').read_text())['roots'];rootrows=[]
 for row in root_failure['failed_roots']:
  p=next(p for p in plants if p['id']==row['id']);old=next(p for p in oldroots if p['id']==row['id']);rootrows.append(dict(id=row['id'],location=p['location_m'],approved_ground_z_m=p['ground_z_m'],before38=old,after42=row,ground_height_change_m=row['hit'][0]-p['ground_z_m']))
 out=dict(result='UNQUALIFIED_CANDIDATE_SCOPE_DIAGNOSIS',source_sha256=report['source_sha256'],intersections=records,roots=rootrows,note='A closed oriented triangle mesh can still self-intersect. No guard is relaxed and this candidate is not eligible for native import.');(H/'scope-diagnosis.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
