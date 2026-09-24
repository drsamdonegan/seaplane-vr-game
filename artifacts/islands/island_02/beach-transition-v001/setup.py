from pathlib import Path
import json,subprocess
R=Path.cwd();H=R/'artifacts/islands/island_02/beach-transition-v001';P=H.with_name('camp-detail-v003')
b=json.loads((P/'baseline.json').read_text());b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),saved=json.loads((P/'production-manifest.json').read_text()),selectors=json.loads((P/'launcher-selection.json').read_text())['selectors']);(H/'baseline.json').write_text(json.dumps(b,indent=2)+'\n')
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_bytes();needle=b"    if mode.startswith('CAMP_DETAIL3_'):";assert s.count(needle)==1;s=s.replace(needle,b"    if mode.startswith('BEACH_TRANSITION1_'):\n        sub='beach-transition-v001';mode=mode.removeprefix('BEACH_TRANSITION1_')\n    elif mode.startswith('CAMP_DETAIL3_'):");p.write_bytes(s)
p=H/'views.json';v=json.loads(p.read_text());v.update(shore_close=dict(position=[15,228,1.7],target=[20,222,0]),shore_profile=dict(position=[28,222,2.4],target=[0,225,.1]),jetty_bank=dict(position=[-4,231,3.3],target=[0,217,-.3]));p.write_text(json.dumps(v,indent=2)+'\n')
text='''**AAA123 — IN PROGRESS: beach-to-water transition diagnosis.**
Previous AAA122 PROGRESS delivered the tent construction/canvas revision in the
verified current camp-detail-1 package; checkpoint0e60f4c7. All owners released.
H123=artifacts/islands/island_02/beach-transition-v001. Inspect the remaining hard
shoreline bank near the jetty, separate geometry from water/material contrast and
compare current profiles with earlier AAA51 protected jetty/turning regions.
Do not repeat the submerged arch-corner micro-tuning branch. First verify current
AAA122625world, capture shore close/profile views, then query actual terrain heights.
Choose any new grading only from that evidence; preserve accepted cliffs/camp/home
and navigable/jetty envelopes, with affected water depth/contact validation required.
Native launch pending aaa123-beach-transition-native-1. Current map f5742161 and
both camp-detail-1 launchers unchanged. NI-AAA ACTIVE; no final/user/headset acceptance.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');i=s.index('**AAA122 —');p.write_text(s[:i]+text+'\n'+s[i:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
