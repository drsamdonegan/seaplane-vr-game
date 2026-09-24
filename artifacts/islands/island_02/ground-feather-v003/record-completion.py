"""Record two reviewed reopened captures and retained focused audit."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent;BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-wooded-ground'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
retained=read(HERE/'retention.json');audit=read(BASE/'aaa05-ground-retain-audit-1/result.json');assert audit['result']=='GROUND_SURFACE_V9_AUDIT_PASS' and audit['map_sha256']==retained['map_sha256']
images=[]
for label,run,name in [('reopened-aerial','aaa05-ground-retain-reopened-aerial-1','whole_island'),('reopened-close','aaa05-ground-retain-reopened-close-1','rim_close')]:
    p=BASE/run/(name+'.png');shutil.copy2(p,OUT/(label+'.png'));images.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),viewed=True,assessment='Retained composition and ground coverage match qualified preview; remaining cliff/shore defects are unchanged.'))
(HERE/'reopened-review.json').write_text(json.dumps(dict(result='REOPENED_GROUND_V9_VISUAL_REVIEW',images=images,retention=retained),indent=2)+'\n')
shutil.copy2(BASE/'aaa05-ground-retain-audit-1/result.json',HERE/'retention-audit.json')
p=OUT/'README.md';p.write_text(p.read_text()+f'''
## Retained result

SurfaceV9 saved/reopened and audited. Map SHA256:
`{retained['map_sha256']}`.
[Reopened aerial](reopened-aerial.png) and [reopened close](reopened-close.png) preserve
the qualified appearance. All822plants remain exact. Native105terrain/arch contacts,
19depth samples,7clear route sweeps,jetty,canopy,water and home preservation pass.
Only corresponding destination material paths changed; the terrain and gameplay
geometry remain identical. Sevennewnativepackages were saved (threeboundary,two
coverage,twoSurfaceV9instances), plus the map. No C++/Blueprint changes.

Blender16052 and Unreal15356 closed normally. The Unreal close receipt was written
before its expected transport disconnect; fresh owner/listener inventory is empty.
Public launcher still selects lagoon-ripples1-1. No new playable package is claimed.
''')
print(json.dumps(dict(result='RETAINED_REVIEW_RECORDED',images=len(images),map_sha256=retained['map_sha256'])))
