from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('both-shore-natural-v001')
assert hashlib.sha256((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap').read_bytes()).hexdigest()==json.loads((P/'saved-manifest.json').read_text())['map_sha256']
for name in ['native-batch.py','capture.py']:
 (H/name).write_text((P/name).read_text().replace('aaa217','aaa218').replace('BOTH_SHORE1_','HOME_LOW1_'))
views=json.loads((P/'views.json').read_text())
views.update(home_low_oblique=dict(position_cm=[-6800,-15700,320],target_cm=[-4300,-17150,80]),home_low_above=dict(position_cm=[-5300,-15100,1300],target_cm=[-4900,-16800,-100]))
(H/'views.json').write_text(json.dumps(views,indent=2))
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_text();needle='def main(N,mode,run_id):\n';assert s.count(needle)==1 and 'HOME_LOW1_' not in s
s=s.replace(needle,needle+"    if mode.startswith('HOME_LOW1_'):\n        spec=i.spec_from_file_location('_home_low_shore',N.ROOT/'artifacts/islands/island_02/home-low-shore-v001/native.py');m=i.module_from_spec(spec);spec.loader.exec_module(m)\n        return m.main(N,mode.removeprefix('HOME_LOW1_'),run_id)\n")
p.write_text(s)
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');index=s.index('**AAA217 DELIVERED')
block='''**AAA218 IN PROGRESS — natural larger-island low cliff shoreline.**
Previous goal turn PROGRESS: H217 delivered and committed6d5d8f335.
H218=artifacts/islands/island_02/home-low-shore-v001 (D-backed).
Fresh owner survey: no editor/Blender/game/build processes before launch.
H217 remains the saved map and selected delivery. No flight tests.
Original photo2 and compact photo6 reinspected: irregular wave-worn limestone
feet, continuous rocky/sandy banks, no thin angular exposed skirt.
Current task: inspect Rear03's lower shelf and adjoining surfaces, then author a
source profile correction preserving upper strata and matching affected contacts.
Temporary HOME_LOW1 dispatcher installed; dispatcher-before.py owns rollback.
H218/editor-owner.json owns the native session. One GPU owner; serial Unreal MCP.
Next: fresh native survey and three held shoreline views. NI-AAA ACTIVE/incomplete.

'''
p.write_text(s[:index]+block+s[index:],encoding='utf-8')
print('H218 ready for native inspection')
