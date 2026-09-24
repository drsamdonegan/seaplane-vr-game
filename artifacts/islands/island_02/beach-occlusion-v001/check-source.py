"""Read-only texture registration and protected-file evidence."""
from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('shore-contact-v002')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=read(P/'protected-before.json');saved=read(P/'saved-manifest.json')
for p,digest in saved['new_packages'].items():rows.append(dict(path='unreal/SeaplaneVR/Content/'+p,sha256=digest,category='exact'))
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
assert len(rows)==199
(H/'protected-before.json').write_text(json.dumps(rows,indent=2)+'\n')
s=read(H/'source-manifest.json');assert s['device']=='CUDA' and s['result']=='BEACH_CONTACT_OCCLUSION_BAKED'
for key,digest in [('source','sha256'),('parent','parent_sha256'),('texture','texture_sha256')]:assert sha(Path(s[key]))==s[digest]
for p,digest in saved['tree_derivatives'].items():assert sha(Path(p))==digest
a=np.asarray(Image.open(s['texture']).convert('L'))/255.;height,width=a.shape
poses=read(H/'stone-poses.json');xy=np.array([[r['matrix'][0][3],-r['matrix'][1][3]] for r in poses.values()]);uv=np.column_stack(((xy[:,0]+46)/90,(252-xy[:,1])/46));assert ((uv>0)&(uv<1)).all()
px=np.clip((uv[:,0]*width).astype(int),0,width-1);py=np.clip((uv[:,1]*height).astype(int),0,height-1);v=a[py,px];mirrored=a[height-1-py,px]
r=dict(result='CONTACT_SOURCE_REGISTRATION_VERIFIED',protected_files=len(rows),stones=len(v),mean_at_stone_centres=float(v.mean()),mean_at_wrong_vertical_flip=float(mirrored.mean()),centres_below_99=int((v<.99).sum()),centre_min=float(v.min()),source=s,full_master_and_tree_derivatives_exact=True)
assert v.mean()<mirrored.mean()-.15 and (v<.99).sum()>1500,r
(H/'source-registration.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='source'}))
