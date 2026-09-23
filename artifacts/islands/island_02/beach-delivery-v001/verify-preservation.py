from pathlib import Path
import json,hashlib,sys
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
b=read(H/'baseline.json');post='--post' in sys.argv;maprel='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
for p,d in b['pins'].items():
 if post and p==maprel:continue
 assert sha(R/p)==d,p
for p,d in b['unrelated'].items():assert sha(R/p)==d,p
for row in b['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
selection=read(H/'launcher-selection.json') if (H/'launcher-selection.json').exists() else None
for row in (selection['selectors'] if selection else b['selectors']):assert sha(Path(row['config']))==row['after_sha256']
old=b['saved'];assert sha(Path(old['source']['source']))==old['source']['sha256'];assert sha(Path(old['package']))==old['package_sha256'];pkg=read(Path(old['package']))
for row in pkg['package_files']:assert sha(Path(row['path']))==row['sha256'],row['path']
for path,digest in old['packages'].items():assert sha(R/path)==digest,path
for path,digest in read(H/'ShallowBlend01.json')['packages'].items():assert sha(R/path)==digest,path
if post:
 s=read(H/'production-manifest.json');assert sha(R/maprel)==s['map_sha256'];assert sha(H/'JourneyBeforeShallowBlend.umap.rollback')==old['map_sha256']
 for p,d in s['packages'].items():assert sha(R/p)==d,p
 assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED'
for directory in read(H/'storage-offload.json')['directories']:
 for row in directory['files']:assert sha(Path(directory['source'])/row['path'])==row['sha256'],row['path']
r=dict(result='INTEGRATED_PRESERVATION_PASS',pins=len(b['pins']),unrelated=len(b['unrelated']),external_files=len(b['external_files']),selectors=2,prior_payload_files=len(pkg['package_files']),postpromotion=post,selected_new_package=bool(selection),scope='Only terrain material slots1/3 and selected launch archive may change; exact old/new assets and unrelated work retained.',whole_goal_accepted=False)
(H/('preservation.json' if post else 'preservation-prepromotion.json')).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
