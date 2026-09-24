from pathlib import Path
import json,hashlib,subprocess,copy
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('coastal-envelope-delivery-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):assert not p.exists();p.write_text(json.dumps(v,indent=2)+'\n')
b=read(P/'baseline.json');b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip();b['previous_goal_turn']='PROGRESS: corrected water delivered, final package and preserved geometry verified';b['saved']=read(P/'production-manifest.json')
for row in b['selectors']:
 p=Path(row['config']);row['sha256']=sha(p);row['packaged_build']=read(p)['packaged_build']
for p,d in b['unrelated'].items():assert sha(R/p)==d
pins=read(P/'protected-before.json')
for row in pins:
 if row['path']=='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap':row['sha256']=b['saved']['map_sha256']
write(H/'baseline.json',b);write(H/'protected-before.json',pins)
views=read(P/'extra-views.json');views.update(center=dict(position=[0,37,2.6],target=[0,220,12]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),west=dict(position=[-255,150,65],target=[-120,145,-3]),inner=dict(position=[0,140,3],target=[0,233,18]),toe=dict(position=[-175,175,25],target=[-120,175,-10]))
write(H/'views.json',views)
print(json.dumps(dict(parent=b['parent'],pins=len(pins),unrelated=len(b['unrelated']))))
