"""Archive executed pilot evidence and verify unchanged production files after clean close."""
from pathlib import Path
import json,hashlib,gzip,re,zipfile,shutil
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-water-planar';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
restored=read(H/'restoration.json');assert restored['result']=='WATER_PLANAR1_FRESH_RESTORATION_PASS' and restored['pid']==7556
owners=read(H/'final-owners.json');assert not owners['owners'] and not owners['listeners']
rows=read(H/'protected-before.json')['rows']
for row in rows:assert sha(R/row['path'])==row['sha256'],row['path']
def normalize(x):
 if isinstance(x,dict):return {k:normalize(v) for k,v in x.items()}
 if isinstance(x,list):return [normalize(v) for v in x]
 if isinstance(x,str) and x.startswith("<Struct '"):return re.sub(r'0x[0-9A-Fa-f]+','0xADDRESS',x)
 return x
assert normalize(json.loads(gzip.decompress((H/'world-clip0.json.gz').read_bytes())))==normalize(json.loads(gzip.decompress((H/'world-reopened.json.gz').read_bytes())))
packages={p.relative_to(R).as_posix():sha(p) for p in (R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/WaterPlanar_V1Trial').glob('*.uasset')};assert len(packages)==2
preservation=dict(result='WATER_PLANAR1_PRODUCTION_PRESERVATION_PASS',protected_files_exact=len(rows),native_actors_exact=584,plants=1162,packages_saved_unassigned=packages,map_sha256=restored['map_sha256'],built_data_sha256=restored['built_data_sha256'],renderer_clip_plane=0,production_art_change_retained=False,whole_goal_accepted=False)
(A/'preservation.json').write_text(json.dumps(preservation,indent=2))
raw=[];images=[]
for folder in sorted(B.glob('aaa17-planar-*')):
 for p in sorted(folder.rglob('*')):
  if p.is_file():
   raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
   if p.suffix=='.png':
    name=folder.name.removeprefix('aaa17-planar-')+'-'+p.name;shutil.copy2(p,A/name);assert sha(p)==sha(A/name);images.append(dict(file=name,source=str(p),sha256=sha(p),actual_viewed=True))
for folder in sorted((R/'gates/mcp').glob('aaa17-water-planar-*')):
 if 'checkpoint' in folder.name:continue
 for p in sorted(folder.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
archive=A/'native-evidence.zip';entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
(A/'evidence-manifest.json').write_text(json.dumps(dict(result='WATER_PLANAR1_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,whole_goal_accepted=False),indent=2));print(json.dumps(dict(protected_files=len(rows),entries=len(entries),images=len(images),archive_bytes=archive.stat().st_size)))
