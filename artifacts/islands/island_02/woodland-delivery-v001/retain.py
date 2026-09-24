"""Retain only actually inspected images; hash the complete run evidence."""
from pathlib import Path
import json,hashlib,shutil
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-woodland-delivery';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED'
A.mkdir(exist_ok=True);raw=[];viewed=[]
def retain(p,name):
    q=A/name;shutil.copyfile(p,q);viewed.append(dict(path=q.relative_to(R).as_posix(),sha256=sha(q),inspected=True))
for n in (0,12,13,14,24,25,26,38):retain(B/'aaa92-shrub-close-motion-1'/f'native-{n:03d}.png',f'editor-close-{n:03d}.png')
retain(B/'aaa92-aerial-1/aerial.png','editor-aerial.png');retain(B/'aaa92-fresh-waterline-1/waterline.png','editor-fresh-waterline.png')
folders=list(B.glob('aaa92-*'))+[R/'gates/mcp'/name for name in ('aaa92-woodland-native-1','aaa92-woodland-source-1','aaa92-woodland-package-1')]
for name in ('runtime-understorey-review-1','runtime-understorey-motion-1'):
    folder=R/'gates/journey-package'/name;folders.append(folder)
    assert read(folder/'visual-review.json')['result'] in ('PACKAGED_INTEGRATED_VISUALLY_REVIEWED','PACKAGED_MOTION_SAMPLES_REVIEWED')
    for image in (('aerial','waterline','shrubs_top') if 'review' in name else ('approach-000','approach-090','approach-179','close-000','close-090','close-179')):retain(folder/(image+'.png'),name+'-'+image+'.png')
    for file in ('result.json','visual-review.json','metrics.json','startup-contract.json','combat-startup.json','motion-metrics.json'):
        if (folder/file).exists():shutil.copyfile(folder/file,A/(name+'-'+file))
for folder in folders:
    for p in sorted(folder.rglob('*')):
        if p.is_file():raw.append(dict(path=str(p),size=p.stat().st_size,sha256=sha(p)))
write(H/'raw-evidence-manifest.json',raw);write(A/'viewed-images.json',viewed)
for name in ('production-manifest.json','fresh-production.json','promotion-recovery.json','route-check.json','visual-review.json','launcher-selection.json','ownership-released.json','preservation.json'):
    shutil.copyfile(H/name,A/name)
print(json.dumps(dict(raw_files=len(raw),inspected_images=len(viewed))))
