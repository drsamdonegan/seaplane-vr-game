"""Preserve raw attempts and every actually inspected image without claiming unseen frames."""
from pathlib import Path
import json,zipfile,hashlib,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');A=R/'docs/audits/new-island/2026-09-20-lagoon-readability'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
baseline=R/'gates/journey-package/runtime-aaa44-integrated-1';runtime=R/'gates/journey-package/runtime-lagoon-readability-review-1';assert read(runtime/'visual-review.json')['result']=='PACKAGED_LAGOON_READABILITY_VISUALLY_REVIEWED'
viewed=[baseline/(n+'.png') for n in ('whole_island','lagoon_overhead','entrance_taxi','beach_to_water','canopy_detail')]
pairs=[('native-entrance-1','entrance_taxi'),('native-shelf-1','shelf_detail'),('frozen-entrance-1','entrance_taxi'),('extinction-entrance-1','entrance_taxi'),('frozen-entrance-2','entrance_taxi'),('frozen-overhead-1','lagoon_overhead'),('extinction-overhead-1','lagoon_overhead'),('extinction-back-1','beach_to_water'),('frozen-back-1','beach_to_water'),('frozen-shelf-1','shelf_detail'),('extinction-shelf-1','shelf_detail'),('extinction-home-1','home_water'),('frozen-home-1','home_water'),('live-entrance-1','entrance_taxi'),('fresh-entrance-1','entrance_taxi')]
viewed += [B/('aaa44-'+folder)/(name+'.png') for folder,name in pairs]
viewed += [B/'aaa44-live-motion-1'/('native-'+n+'.png') for n in ('003','022','039')]
viewed += [Path(row['path']) for row in read(runtime/'visual-review.json')['actually_viewed']]
rows=[]
for p in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);rows.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True,excluded_from_comparison='frozen-entrance-1' in str(p)))
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa44-*'))]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa44-*')) if not p.name.endswith('checkpoint')]+[('runtime/'+p.name,p) for p in (baseline,runtime)]+[('package/build-new-island-lagoon-readability-1',R/'gates/journey-package/build-new-island-lagoon-readability-1')]
entries=[];archive=A/'raw-evidence.zip';assert not archive.exists()
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries)==len(set(z.namelist())) and z.testzip() is None
r=dict(result='AAA44_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=rows,whole_goal_accepted=False);(A/'evidence-manifest.json').write_text(json.dumps(r,indent=2)+'\n');print(len(entries),'raw entries;',len(rows),'actually viewed images')
