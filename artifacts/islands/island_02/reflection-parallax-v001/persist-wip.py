from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
block='''**AAA171 WIP - isolate the rectangular arch reflection.**
H171=artifacts/islands/island_02/reflection-parallax-v001; parent ee2d3eb5.
Previous goal turn PROGRESS: H170 playable delivery complete. This turn inspects
the current water's ellipsoid-parallax cubemap sampling against two focused controls.
Native editor18080 owns gate aaa171-reflection-parallax-native-1; no other native owner.
After ready run H171/capture.py with .runtime_logs/blender-mcp-venv/Scripts/python.exe.
Harness discovers/describes tools, inspects canonical625world/WaterFacet graph,
creates two saved unassigned diagnostics, captures Original/NoLagoonReflection01/
Unprojected01 at inside/frame20/down, restores/reloads and closes in finally.
All Unreal calls serial. Do not rerun preparation/launch or restart on observation timeout.
NoLagoonReflection removes only the cubemap radiance; Unprojected removes ellipsoid
position correction. Direct sun, depth, waves, opacity, exterior reflection unchanged.
Controls are NOT art candidates. Open all9final originals and record what changes.
Next action must follow evidence; do not repeat geometry or water-refraction diagnosis.
H170 remains authority: map7566bdb0/BuiltData148e438f, source9d67657d,
mesh997982fc/3LODs, shader71e2f717 and30packages. Both launchers select
D:/SeaplaneVR-Builds/new-island-arch-continuity-1/archive/Windows (receipt9a99724e).
Prior19unrelated/31external, selected packages/source/selectors verified at H171 start.
Full NI-AAA ACTIVE; beach, reflection appearance, user review, played/stereo remain.
Heavy outputs D-backed. Follow continuation.json and actual process/output evidence.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA170 -');b=s.index('**AAA164',a);p.write_text(s[:a]+block+'\n\n'+s[b:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
(H/'continuation.json').write_text(json.dumps(dict(stage='Native18080 starting; diagnostic harness prepared, not yet run',previous_turn='progress',native_pid=18080,gate='gates/mcp/aaa171-reflection-parallax-native-1',canonical='arch-delivery-v001',next='Confirm8000 then run capture.py once; inspect all9 finals. Preserve active handle on any timeout.',goal_status='active'),indent=2)+'\n')
