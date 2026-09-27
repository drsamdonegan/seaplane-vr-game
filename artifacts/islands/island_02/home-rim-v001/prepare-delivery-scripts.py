"""Adapt the reviewed prior delivery helpers to this bounded wooded-rim increment."""
from pathlib import Path
import json,hashlib
H=Path(__file__).parent;P=H.with_name('home-lagoon-unify-v001');R=H.parents[3]
p=H/'native.py';t=p.read_text();old=(P/'native.py').read_text()
assert "elif mode=='REFLECTION_INSPECT'" not in t, 'One-time preparation already applied; preserve completed native script'
start=old.index(" elif mode=='REFLECTION_INSPECT':");end=old.index(" elif mode.startswith('POSE_'):",start)
extra=old[start:end]
extra=extra.replace('HomeShoreFoot_V1','HomeLagoonUnited_V1')
for stem in ['HomeLagoon','HomeWater']:
 extra=extra.replace(stem+'05',stem+'06').replace(stem+'04',stem+'05')
extra=extra.replace('OfflineCapture207','OfflineCapture208').replace("s.get('cleaned')","s.get('roots_applied') and s.get('water')")
extra=extra.replace('UNITED_HOME_CLIFFS_AND_CLEAN_APPROACH_SAVED_REOPENED','HOME_WOODED_RIM_SAVED_REOPENED').replace('HomeLagoonUnited.blend','HomeWoodedRim.blend').replace('SAVED_UNITED_CLIFF_SESSION_CLOSED','SAVED_HOME_RIM_SESSION_CLOSED')
t=t.replace(" elif mode.startswith('POSE_'):",extra+" elif mode.startswith('POSE_'):")
t=t.replace(" a=copy.deepcopy(w)"," a=copy.deepcopy(w)\n if s.get('capture_actor'):a['actors'].pop(s['capture_actor'].get_path_name())")
water=old[old.index(" if s.get('water'):"):old.index(' if stable(a)!=stable')]
t=t.replace(' if stable(a)!=stable',water+' if stable(a)!=stable')
t=t.replace('root_translations=len',"material_bindings=4 if s.get('applied') else 0,water_material_bindings=1 if s.get('water') else 0,root_translations=len")
p.write_text(t)
for name in ['prepare-runtime.py','launch-runtime.ps1','finish-delivery.py','select-delivery.py','audit-closure.py','record-packaged-review.py','stage-scoped.py']:
 t=(P/name).read_text().replace('home-lagoon-united-1','home-rim-beauty-1').replace('aaa207','aaa208').replace('HomeLagoonUnited_V1','HomeRim_V1').replace('HomeWater05','HomeWater06').replace('HomeLagoon05','HomeLagoon06')
 t=t.replace("'home_beach_wall'","'home_upper'").replace('coherent home lagoon limestone and clear timber approach','natural home upper cliff and wooded rim').replace('HOME_LAGOON_UNITY_REVIEWED','HOME_WOODED_RIM_REVIEWED')
 if name=='select-delivery.py':t=t.replace('home-shore-beauty-1','home-lagoon-united-1')
 (H/name).write_text(t)
# Preserve all four original reflection assets as well as the six original meshes.
p=H/'original-assets.json';assets=json.loads(p.read_text());previous=json.loads((P/'saved-manifest.json').read_text())
for name,digest in previous['packages'].items():
 if any(x in name for x in ['HomeWater05','HomeLagoon05']):assets[name]=digest
p.write_text(json.dumps(assets,indent=2)+'\n')
p=H/'visual-review.json';v=json.loads(p.read_text());v['result']='SOURCE_AND_NATIVE_WOODED_RIM_REVIEWED'
v['findings'][-1]='Fifty roots translated onto the same ledges; native static contact checks pass for both matching backings (2010 rays).'
v['native_findings']=['Settled upper view shows pale stratified rock through the formerly smooth central recess; surrounding woodland remains green with visible branching.', 'Settled aerial resolves initial texture warmup: pale cliffs, dense green woodland and turquoise shoreline are retained.', 'The separate thin Pier02B fin remains unchanged and is the next silhouette priority. Source ownership is recorded in crest-attribution.json.']
v['native_views']=[dict(file=n,sha256=hashlib.sha256((H/n).read_bytes()).hexdigest()) for n in ['settled-home_upper.png','settled-home_aerial.png','candidate-home_water.png']]
p.write_text(json.dumps(v,indent=2)+'\n')
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('Editor23832 and Blender17280 CLOSED');b=t.index('\n**AAA207 DELIVERED',a)
t=t[:a]+'''Editor23832 and Blender17280 CLOSED (clean source proof). Current editor8792,
waiter63481. Six native meshes imported; R3–R6 each have five distance levels.
Six mesh/four material bindings and50root translations applied in memory.
2010 static contact rays PASS, max0.001895cm; no flight tests. Settled native upper
and aerial views actually reviewed: layered limestone replaces the smooth recess,
woodland stays green; initial dark textures resolved after warmup. Thin Pier02B
crest is separate unchanged geometry, next silhouette priority. See visual-review.
Next: refresh reflection, explicitly save/reopen, package and review both islands.
H207 remains selected until that succeeds. Goal incomplete.
''' +t[b:];p.write_text(t,encoding='utf-8')
print('Native persistence/reflection modes and delivery helpers prepared.')
