from pathlib import Path
import json,subprocess,shutil
H=Path(__file__).parent;P=H.with_name('shore-grade-native-v001');R=H.parents[3]
names=['candidate-native.py','water-native.py','export-manifest.json','source-manifest.json','atlas-manifest.json','native-fidelity-review.json','color-fidelity.json','stone-adjustments.json','stone-mapping.json','stone-before.json','group.json','water-inspection.json','water-manifest.json','candidate-packages.json']
for name in names:
 assert not (H/name).exists();shutil.copyfile(P/name,H/name)
b=json.loads((P/'baseline.json').read_text());b['parent']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();b['previous_turn']='PROGRESS: AAA142 verified native candidate and berth; left silhouette remains';(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
t=(P/'native-pilot.py').read_text().replace("KEY='_island02_shore_grade1'","KEY='_island02_shore_edge1'").replace('aaa142-shore-grade-native-1','aaa143-shore-edge-native-1')
t=t.replace("saved=read(canonical/'production-manifest.json')\n   for file", "saved=read(canonical/'production-manifest.json')\n   for file,digest in read(H/'candidate-packages.json')['packages'].items():\n    assert N.sha(N.ROOT/file)==digest\n    assert U.load_asset('/Game/'+file.split('/Content/')[1].removesuffix('.uasset'))\n   for file")
t=t.replace("if mode in ('IMPORT','DUMP_CANDIDATE','INSPECT_TRANSFER','DUMP_COLORS','PREPARE_WATER','APPLY','RESTORE','SCOPE_PROOF')", "if mode in ('INSPECT_TRANSFER','APPLY','RESTORE','SCOPE_PROOF')")
t=t.replace("elif mode=='HIDE_WATER':", "elif mode=='EDGE_CAMERA':\n    m=read(H.with_name('shore-grade-native-v001')/'aaa142-bank-motion-1--native-020.json');v=m['cameraLocation'];rot=m['cameraRotation'];ed.set_level_viewport_camera_info(U.Vector(v['x'],v['y'],v['z']),U.Rotator(pitch=rot['pitch'],yaw=rot['yaw'],roll=rot['roll']));level.editor_set_game_view(True);level.editor_invalidate_viewports();r.update(result='EXACT_SAVED_CAMERA_SELECTED',camera=m)\n   elif mode=='HIDE_WATER':")
(H/'native-pilot.py').write_text(t)
t=(P/'launch-owned.ps1').read_text().replace('aaa142-shore-grade-native','aaa143-shore-edge-native').replace('aaa140-shore-boundary-native-1','aaa142-shore-grade-native-1');(H/'launch-owned.ps1').write_text(t)
p=R/'scripts/game/new_island_rock_patch_native.py';t=p.read_bytes();old=b"    if mode.startswith('SHORE_GRADE1_'):";new=b"    if mode.startswith('SHORE_EDGE1_'):\r\n        sub='shore-edge-analysis-v001';mode=mode.removeprefix('SHORE_EDGE1_')\r\n    elif mode.startswith('SHORE_GRADE1_'):";assert t.count(old)==1;p.write_bytes(t.replace(old,new))
block='''**AAA143 — left shoreline edge correspondence IN PROGRESS; NI-AAA ACTIVE.**
H143=artifacts/islands/island_02/shore-edge-analysis-v001; parent6d146efb.
Previous turn PROGRESS: native candidate comparison/fidelity/berth retained.
Saved native camera90degreeFOV rays show an abrupt nearest-bed depth change beside
the visible left boundary, suggesting an occluding underwater shoulder rather than
a simple shader threshold. Refraction/other occluders not modeled yet. Fresh native
candidate reopen and exact camera with water-hidden control next; no promotion.
Owner launch aaa143-shore-edge-native-1, serial MCP. Restore canonical world and
close owner at end. Current canopy-distance-1 playable and goal scope preserved.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA142');p.write_bytes((t[:a]+block+t[a:]).encode());(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block).encode())
