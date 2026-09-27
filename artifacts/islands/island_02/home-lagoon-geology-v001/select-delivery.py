from pathlib import Path
import hashlib,json,os
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'runtime-verification.json')['result']=='PACKAGED_SCENERY_CAPTURED'
review=read(H/'visual-review.json')
assert review['reviewed'] and not review['packaged_review_pending']
assert len(review['packaged_views_reviewed'])==6
assert read(H/'cook-verification.json')['result']=='CURRENT_SCENERY_COOKED'
p=R/'gates/journey-package/build-home-lagoon-beauty-2/package.json';package=read(p);assert package['result']=='PASS'
# Build finalization already compared every staged/archive byte. Runtime used an
# external user directory and made no archive edits; do not repeat that full scan.
for row in [package['build_process'],package['cook_response'],package['staged_inventory']]:
 assert sha(Path(row['path']))==row['sha256'],row['path']
manifest=read(H/'saved-manifest.json')
assert sha(R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==manifest['map_sha256']
for path,digest in manifest['packages'].items():assert sha(R/path)==digest
for path,digest in read(H/'before.json')['files'].items():
 if path.endswith('.umap'):continue
 assert sha(R/path)==digest,path
rows=[]
for task in ['seaplane-vr-game','seaplane-vr-playtest']:
 path=Path('C:/Users/User/Desktop')/task/'tools/psvr2/.local/machine.json';current=read(path)
 assert Path(current['packaged_build']).name=='Windows' and 'home-limestone-beauty-1' in current['packaged_build']
 rows.append(dict(file=str(path),before=current,after=dict(current,packaged_build=package['archive'])))
for row in rows:
 path=Path(row['file']);tmp=path.with_suffix('.json.aaa201.tmp');tmp.write_text(json.dumps(row['after'],indent=2)+'\n');os.replace(tmp,path);row['sha256']=sha(path)
(H/'delivery.json').write_text(json.dumps(dict(result='BOTH_ISLANDS_ART_BUILD_SELECTED',package_sha256=sha(p),archive=package['archive'],selectors=rows,map_sha256=manifest['map_sha256'],whole_goal_accepted=False),indent=2))
print(package['archive'])
