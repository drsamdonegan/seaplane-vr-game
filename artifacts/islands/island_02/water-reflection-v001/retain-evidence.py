"""Archive executed water controls; verify rejection leaves all pinned inputs exact."""
from pathlib import Path
import json,hashlib,gzip,zipfile,shutil,re
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-19-water-reflection'
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
C=R/'gates/mcp/aaa13-water-reflection-native-1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proof=json.loads((H/'restoration.json').read_text());assert proof['result']=='WATER_REFLECTION1_FRESH_BASELINE_RESTORATION_PASS'
protected=json.loads((C/'protected-before.json').read_text());rows=[]
for row in protected['rows']:
 p=R/row['path'];actual=sha(p);assert actual==row['sha256'],row['path'];rows.append(dict(row,verified_sha256=actual))
for row in json.loads((H.with_name('shore-finish-v001')/'saved-manifest.json').read_text())['new_packages'].items():
 p=R/'unreal/SeaplaneVR/Content'/row[0];assert sha(p)==row[1]
a=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));b=json.loads(gzip.decompress((H/'world-reopened.json.gz').read_bytes()));normalized=[]
for actor,row in a['actors'].items():
 for component,c in row['components'].items():
  left=c.get('lighting_settings',{}).get('light_color');right=b['actors'][actor]['components'][component].get('lighting_settings',{}).get('light_color')
  if left==right:continue
  # Observation serializes these two Color structs with process-specific addresses.
  pattern=r"<Struct 'Color' \(0x[0-9A-Fa-f]+\) (\{b: [0-9]+, g: [0-9]+, r: [0-9]+, a: [0-9]+\})>"
  l=re.fullmatch(pattern,left);r=re.fullmatch(pattern,right);assert l and r and l[1]==r[1]
  normalized.append(dict(component=component,original=left,fresh=right,identical_channels=l[1]));b['actors'][actor]['components'][component]['lighting_settings']['light_color']=left
assert len(normalized)==2 and a==b
(H/'fresh-world-serialization-review.json').write_text(json.dumps(dict(result='ONLY_TWO_COLOR_STRUCT_ADDRESSES_DIFFER',details=normalized,all_other_world_values_exact=True,native_rgba_verification='restoration.json VERIFY_REOPEN light fields'),indent=2)+'\n')
assert json.loads((H/'inspection.json').read_text())==json.loads((H/'inspection-reopened.json').read_text())
source=H.with_name('shore-finish-v001')/'DriftwoodCove_ShoreFinish01.blend'
assert sha(source)=='90f27c6cd901ce309cb46ff909b2a3337c49d741dcc56409474f16a3dfb2f63d'
(H/'preservation.json').write_text(json.dumps(dict(result='WATER_STUDY_PROTECTED_INPUTS_EXACT',rows=len(rows),head=protected['parent'],original_shore_source_exact=True,original_shore_assets_exact=True,production_art_change_retained=False),indent=2)+'\n')
dirs=sorted(B.glob('aaa13-water*'));raw=[];images=[]
for folder in dirs:
 for p in sorted(folder.rglob('*')):
  if not p.is_file():continue
  raw.append((p,'native/'+folder.name+'/'+p.relative_to(folder).as_posix()))
  if p.suffix=='.png':
   name=folder.name.removeprefix('aaa13-')+'-'+p.name;target=A/name;shutil.copy2(p,target);assert sha(p)==sha(target);images.append(dict(file=name,source=str(p),sha256=sha(p),actual_viewed=True))
for folder in [C,R/'gates/mcp/aaa13-water-reflection-reopen-1']:
 for p in sorted(folder.rglob('*')):
  if p.is_file():raw.append((p,'control/'+folder.name+'/'+p.relative_to(folder).as_posix()))
archive=A/'native-evidence.zip';entries=[]
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in raw:z.write(p,name);entries.append(dict(name=name,source=str(p),sha256=sha(p),bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in entries:assert hashlib.sha256(z.read(row['name'])).hexdigest()==row['sha256']
manifest=dict(result='WATER_STUDY_EVIDENCE_VERIFIED',archive=dict(file=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),entries=entries,images=images,production_art_change_retained=False)
(A/'evidence-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(result=manifest['result'],entries=len(entries),images=len(images),protected=len(rows),archive_bytes=archive.stat().st_size)))
