from pathlib import Path
import hashlib,json,subprocess
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
saved=read(H/'saved-manifest.json');delivery=read(H/'delivery.json');assert not saved['stone_source_pending'] and saved['stone_source_recipe_verified'];assert read(H/'contacts-final.json')['failed']==0
mp='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';assert sha(R/mp)==saved['map_sha256']==delivery['map_sha256']
for p,d in saved['packages'].items():assert sha(R/p)==d,p
for p,d in saved['source_blends'].items():assert sha(H/p)==d,p
for p,d in read(H/'original-assets.json').items():assert sha(R/p)==d,p
protected={p:d for p,d in read(H/'before.json')['files'].items() if p!=mp};assert len(protected)==20
for p,d in protected.items():assert sha(R/p)==d,p
for row in delivery['selectors']:assert sha(Path(row['file']))==row['sha256'] and read(Path(row['file']))==row['after']
package=R/'gates/journey-package/build-shore-natural-1/package.json';assert sha(package)==delivery['package_sha256'] and read(package)['result']=='PASS';review=read(H/'visual-review.json');assert review['reviewed'] and not review['packaged_review_pending'] and len(review['packaged_views_reviewed'])==6
for row in review['packaged_views_reviewed']:assert sha(H/row['file'])==row['sha256']
assert read(R/'gates/journey-package/runtime-aaa217-scenery-1/result.json')['exit_code']==0
active=subprocess.run(['powershell','-NoProfile','-Command',"@(Get-Process -Name 'UnrealEditor*','SeaplaneVR*','blender' -ErrorAction SilentlyContinue).Count"],capture_output=True,text=True,check=True).stdout.strip();assert active=='0',active
r=dict(result='SCOPED_DELIVERY_CLOSED',map_sha256=saved['map_sha256'],native_assets=saved['packages'],source_blends=saved['source_blends'],protected_files=len(protected),package_sha256=delivery['package_sha256'],selectors=[dict(file=x['file'],sha256=x['sha256']) for x in delivery['selectors']],runtime_exit_code=0,packaged_views_reviewed=6,native_processes=0,flight_tests=False,whole_goal_accepted=False);(H/'closure-audit.json').write_text(json.dumps(r,indent=2));print('Closure PASS: source, native map/assets, protected files, package and launchers.')
