from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[]
for key in ['coast','upper']:
 d=np.load(H/('wall-'+key+'.npz'));v=d['vertices'].copy();v[:,1]*=-1;f=d['triangles'];changed=np.linalg.norm(d['vertices']-d['previous_vertices'],axis=1)>0;ids=np.flatnonzero(changed[f].any(axis=1))[::200]
 for index in ids:
  # Y reflection reverses triangle winding. Negate this cross product to retain
  # the authored outward face normal for Unreal's one-sided coastal collision.
  p=v[f[index]].astype(float);center=p.mean(axis=0)*100;n=-np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n);rows.append(dict(key=key,face=int(index),expected_cm=center.tolist(),start_cm=(center+n*2).tolist(),end_cm=(center-n*2).tolist()))
(H/'wall-surface-rays.json').write_text(json.dumps(dict(scope='Static exterior-to-interior contacts sampled across both changed cliff meshes and their traversal/safety bindings; no flight tests.',rows=rows),indent=2))
views=['wall02-buttress_close.png','wall02-buttress_coast.png','wall02-buttress_south.png','wall02-wooded_coast.png']
review=dict(reviewed=True,native_accepted_for_delivery=True,whole_goal_accepted=False,packaged_review_pending=True,views=[dict(file=n,sha256=sha(H/n)) for n in views],improvement='Matched close/coast comparison shows the long dark groove at the upper/lower cliff join is substantially softened. Eroded strata now continue through the join. South and wooded coast views retain the planted silhouette and shoreline.',limitations='Some short dark crevices remain, and the upper face still reads smoother than the lower rock. Forest-edge trunk band and broader geological variation remain art work. This is a scoped improvement, not whole-island AAA acceptance.')
(H/'visual-review.json').write_text(json.dumps(review,indent=2));print('Prepared',len(rows),'surface rays and four actual-view review record.')
