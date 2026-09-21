from pathlib import Path
import json,hashlib,subprocess
H=Path(__file__).parent;P=H.with_name('woodland-delivery-v001');R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
b=read(P/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),saved=read(P/'production-manifest.json'),previous_turn='PROGRESS: Understorey02 integrated and delivered in a verified package',previous_goal_turn='PROGRESS: AAA92 woodland delivered')
b['selectors']=[]
for row in read(P/'launcher-selection.json')['selectors']:
    p=Path(row['config']);digest=hashlib.sha256(p.read_bytes()).hexdigest();assert digest==row['after_sha256'];b['selectors'].append(dict(config=str(p),sha256=digest,text=p.read_text(encoding='utf-8-sig')))
assert not (H/'baseline.json').exists();(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
(H/'views.json').write_text(json.dumps(dict(waterline=dict(position=[0,145,1.4],target=[0,238,28]),shore=dict(position=[5,211,2],target=[-13,233,.4]),aerial=dict(position=[0,345,125],target=[0,165,20]),entrance=dict(position=[0,-28,2.6],target=[0,115,7]),home=dict(position=[0,0,0],target=[0,1,0])),indent=2))
perf=(H.with_name('woodland-review-v001')/'perf.py').read_text();perf=perf.replace('WOODLAND_REVIEW1','LAGOON_SURFACE1').replace('ABAB toggles only the 420 shrub instances in three existing groups; accepted materials remain exact. All other groups and appearance settings remain unchanged.','ABAB switches only the shared sea between the accepted and lagoon-surface study materials. Physical waves and all other actors remain unchanged.');(H/'perf.py').write_text(perf)
