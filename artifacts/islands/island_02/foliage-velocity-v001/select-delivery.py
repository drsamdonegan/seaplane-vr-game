"""Hash the complete new archive, then select it in the existing launchers."""
from pathlib import Path
import hashlib,json,os
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (H/'launcher-selection.json').exists()
assert read(H/'delivery-runtime.json')['result']=='DELIVERED_DEFAULT_SETTING_STARTUP_AND_VIEWS_VERIFIED'
assert read(H/'delivery-visual-review.json')['reviewed']
assert read(H/'island-cook-verification.json')['result']=='CONFIG_ONLY_COOK_DEPENDENCIES_VERIFIED'
p=R/'gates/journey-package/build-new-island-velocity-1/package.json';package=read(p);assert package['result']=='PASS'
for row in package['package_files']+[package['snapshot'],package['build_process'],package['cook_response'],package['staged_inventory']]+package['logs']:
 assert sha(Path(row['path']))==row['sha256'],row['path']
original=read(H/'package-plan.json')['protected'];config=read(H/'delivery-config.json')
for path,digest in original.items():
 assert sha(Path(path))==(config['after_sha256'] if path==config['config'] else digest),path
for row in read(H/'unrelated-before.json')+read(H/'external-before.json'):assert sha(R/row['path'])==row['sha256'],row['path']
proof=dict(result='FINAL_ARCHIVE_AND_CONFIG_VERIFIED',package_sha256=sha(p),archive=package['archive'],
    archive_files=len(package['package_files']),config_sha256=config['after_sha256'],
    scope='Full source/cook/stage inventory already checked by build finalizer; complete archive and focused preserved files rehashed after runtime. No redundant15GB source scan.')
(H/'package-reverified.json').write_text(json.dumps(proof,indent=2)+'\n')
rows=[]
for name in ['C:/Users/User/Desktop/seaplane-vr-game/tools/psvr2/.local/machine.json','C:/Users/User/Desktop/seaplane-vr-playtest/tools/psvr2/.local/machine.json']:
 path=Path(name);assert sha(path)==original[str(path)]
 current=read(path);assert Path(current['packaged_build']).is_dir()
 rows.append(dict(config=str(path),before_text=path.read_text(encoding='utf-8-sig'),before_sha256=sha(path),previous_package=current['packaged_build'],selected_package=package['archive']))
for row in rows:
 path=Path(row['config']);current=read(path);current['packaged_build']=package['archive']
 tmp=path.with_suffix('.json.aaa191.tmp');tmp.write_text(json.dumps(current,indent=2)+'\n');assert read(tmp)==current
 os.replace(tmp,path);row['after_sha256']=sha(path)
(H/'launcher-selection.json').write_text(json.dumps(dict(result='VELOCITY_BUILD_SELECTED_IN_BOTH_LAUNCHERS',
    package_sha256=sha(p),selectors=rows,scope='Current softer cliff light and home refresh plus tested13%home-GPU saving. Original sky-seam-1 archive retained. FullAAA, playedroute and headset acceptance remain open.'),indent=2)+'\n')
print(package['archive'])
