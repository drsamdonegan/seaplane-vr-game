from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('both-shore-natural-v001')
for name in ['prepare-runtime.py','finish-delivery.py','select-delivery.py','audit-closure.py','restore-build-logs.ps1','launch-runtime.ps1','stage-scoped.py']:
 s=(P/name).read_text().replace('aaa217','aaa218').replace('both-shore-natural-v001','home-low-shore-v001').replace('build-shore-natural-1','build-home-low-shore-1').replace('runtime-aaa217','runtime-aaa218')
 if name=='select-delivery.py':s=s.replace("'home-rim-geology-1'","'shore-natural-1'")
 if name=='audit-closure.py':s=s.replace("assert not saved['stone_source_pending'] and saved['stone_source_recipe_verified'];assert read(H/'contacts-final.json')['failed']==0","assert read(H/'contacts-final.json')['result']=='LOW_SHORE_STATIC_CONTACTS_PASS';assert read(H/'native-fidelity.json')['result']=='LOW_SHORE_RENDER_SOURCE_FIDELITY_PASS'")
 if name=='prepare-runtime.py':
  s=s.replace("['home_shore_wide','home_aerial','small_aerial','small_beach','small_shore_above','small_jetty_side']","['home_shore_wide','home_low_above','home_water','home_aerial','small_aerial','small_beach']").replace('after the natural submerged bank, matching water depth and grounded stones','after the larger island lower cliff profile correction')
 (H/name).write_text(s)
before=json.loads((P/'before.json').read_text());mp='unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';before['files'][mp]=json.loads((P/'saved-manifest.json').read_text())['map_sha256'];before['previous_goal_turn']='PROGRESS: delivered H217, commit 6d5d8f335'
for p,d in before['files'].items():
 actual=(H/'dispatcher-before.py') if p=='scripts/game/new_island_rock_patch_native.py' else R/p
 assert hashlib.sha256(actual.read_bytes()).hexdigest()==d,p
(H/'before.json').write_text(json.dumps(before,indent=2));views=json.loads((H/'views.json').read_text());views['home_low_oblique']=dict(position_cm=[-3500,-15000,220],target_cm=[-5400,-16800,-20]);(H/'views.json').write_text(json.dumps(views,indent=2))
print('Delivery recipes ready; saved native acceptance remains required')
