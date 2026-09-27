"""Bounded final identity checks; full archive integrity is the build receipt's job."""
from pathlib import Path
import hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json')
map_path='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
assert sha(R/map_path)==saved['map_sha256']==delivery['map_sha256']
for p,digest in saved['packages'].items():assert sha(R/p)==digest,p
for p,digest in saved['source_files'].items():assert sha(H/p)==digest,p
originals=read(H/'original-assets.json')
for p,digest in originals.items():assert sha(R/p)==digest,p
for name in ['source-storage-preservation.json','forest-storage-preservation.json']:
 record=read(H/name);assert record['result']=='ALL_ORIGINAL_PATH_BYTES_PRESERVED'
 for row in record['files']:
  assert sha(Path(record['source'])/row['name']).upper()==row['sha256']
  assert sha(Path(record['target'])/row['name']).upper()==row['sha256']
protected={p:d for p,d in read(H/'before.json')['files'].items() if p!=map_path and p!='tools/psvr2/.local/machine.json'}
assert len(protected)==20 # Nineteen unrelated files and the temporary dispatcher.
for p,digest in protected.items():assert sha(R/p)==digest,p
for row in delivery['selectors']:
    p=Path(row['file']);assert sha(p)==row['sha256'] and read(p)==row['after'],p
package=R/'gates/journey-package/build-water-naturalness-1/package.json'
assert sha(package)==delivery['package_sha256'] and read(package)['result']=='PASS'
review=read(H/'visual-review.json')
assert review['reviewed'] and not review['packaged_review_pending'] and len(review['packaged_views_reviewed'])==6
assert review['timed_sequence_review']['reviewed'] and len(review['timed_sequence_review']['sampled_frames'])==9
for row in review['timed_sequence_review']['sampled_frames']:assert sha(H/row['file'])==row['sha256']
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
runtime=R/'gates/journey-package/runtime-aaa210-scenery-1'
assert read(runtime/'result.json')['exit_code']==0
active=subprocess.run(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],capture_output=True,text=True,check=True).stdout.strip()
assert active=='0',active
report=dict(result='SCOPED_DELIVERY_CLOSED',map_sha256=saved['map_sha256'],native_assets=saved['packages'],source_files=saved['source_files'],protected_files=len(protected),package_sha256=delivery['package_sha256'],selectors=[dict(file=r['file'],sha256=r['sha256']) for r in delivery['selectors']],runtime_exit_code=0,packaged_views_reviewed=6,native_processes=0,flight_tests=False,whole_goal_accepted=False)
(H/'closure-audit.json').write_text(json.dumps(report,indent=2)+'\n')
print('Closure PASS: source/map/native assets, 20 protected files, package/selectors and six reviewed views.')
