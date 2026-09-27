from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).absolute().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
d=np.load(H/'wall-upper.npz');v=d['vertices'].copy();v[:,1]*=-1;f=d['triangles'];changed=np.linalg.norm(d['vertices']-d['previous_vertices'],axis=1)>0;ids=np.flatnonzero((d['material_indices']==1)&changed[f].any(axis=1))[::200];rows=[]
for index in ids:
 p=v[f[index]].astype(float);center=p.mean(axis=0)*100;n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n);rows.append(dict(face=int(index),expected_cm=center.tolist(),start_cm=(center+n*2).tolist(),end_cm=(center-n*2).tolist()))
(H/'wall-surface-rays.json').write_text(json.dumps(dict(scope='Static two-sided contact samples across all changed upper-cliff sectors; no flight tests.',rows=rows),indent=2))
views=['wall02-buttress_close.png','wall02-buttress_coast.png','wall02-buttress_south.png','wall02-wooded_coast.png']
review=dict(reviewed=True,native_accepted_for_delivery=True,whole_goal_accepted=False,packaged_review_pending=True,views=[dict(file=n,sha256=sha(H/n)) for n in views],improvement='Upper cliff no longer reads as a stack of repetitive rounded horizontal ridges. It has quieter irregular scanned erosion while the wooded silhouette, lower coast, shoreline rocks and water retain their composition.',limitations='The broad wall remains simpler than the compact island reference. Upper/lower transition and forest-edge naturalness remain future art work. This is a scoped improvement, not whole-island AAA acceptance.')
(H/'visual-review.json').write_text(json.dumps(review,indent=2));print('Prepared',len(rows),'source surface rays and four actual-view review record.')
