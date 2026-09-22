from pathlib import Path
import json,subprocess
R=Path.cwd();H=R/'artifacts/islands/island_02/camp-detail-v003';P=H.with_name('integrated-review-v001')
b=json.loads((P/'baseline.json').read_text());b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
launch=(P/'launch-owned.ps1').read_text().replace('aaa121-integrated','aaa122-camp-detail').replace('aaa120-arch-normal-native-1','aaa121-integrated-native-1');(H/'launch-owned.ps1').write_text(launch)
views=json.loads((P/'views.json').read_text());views.update(json.loads((H.with_name('camp-geometry-v002')/'views.json').read_text()));(H/'views.json').write_text(json.dumps(views,indent=2)+'\n')
script=(H.with_name('camp-geometry-v002')/'verify-native.py').read_text().replace("[('TENT','SM_CoveCamp_Tent02'),('BEDROLL','SM_CoveCamp_Bedroll04')]","[('TENT','SM_CoveCamp_Tent03')]").replace('CAMP02_GEOMETRY_UV_PASS','CAMP03_GEOMETRY_UV_PASS');(H/'verify-native.py').write_text(script)
router=R/'scripts/game/new_island_rock_patch_native.py';s=router.read_bytes();needle=b"    if mode.startswith('INTEGRATED_REVIEW1_'):";assert s.count(needle)==1 or b'CAMP_DETAIL3_' in s;s=s.replace(needle,b"    if mode.startswith('CAMP_DETAIL3_'):\n        sub='camp-detail-v003';mode=mode.removeprefix('CAMP_DETAIL3_')\n    elif mode.startswith('INTEGRATED_REVIEW1_'):");router.write_bytes(s)
text='''**AAA122 — IN PROGRESS: tent construction and weathered canvas.**
Previous turn AAA121 PROGRESS: five actual integrated views identified simplified
camp cloth as a remaining visible gap; delivered caustics confirmed and preserved.
Parent b5966713. H122=artifacts/islands/island_02/camp-detail-v003.
Blender15896 inspected pinned CampGeometry04, authored Tent03 with four reinforced
guy patches/eyelets and one sewn repair. Original tent vertices/faces/UVs retained;
bedroll and crate exact. Source ef73d399, FBX bbc28f20,31664tri vs27068; saved/reopened,
exported and Blender closed. Native import, material finish, actual comparison,
cost/contact and production delivery still pending. Production625world/map115 and
both horizon-water-1 launchers unchanged. No final AAA or played/headset acceptance.
Next: launch serial Unreal aaa122-camp-detail-native-1, inspect current camp bindings,
import Tent03, verify triangle/UV fidelity, build bounded weathered canvas and judge
actual close/shore views. Keep a study if useful; do not promote without validation.
'''
state=R/'docs/goals/GAME-STATE.md';s=state.read_text(encoding='utf-8');pos=s.index('**AAA121 —');state.write_text(s[:pos]+text+'\n'+s[pos:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
