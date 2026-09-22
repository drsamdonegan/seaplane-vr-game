from pathlib import Path
H=Path(__file__).parent;R=H.parents[3]
text='''**AAA129 — BeachRemesh01 PROMOTED; playable delivery IN PROGRESS. NI-AAA ACTIVE.**
Previous AAA128 PROGRESS, checkpoint3b8703ce. H129=beach-remesh-integration-v001;
immutable source H128=beach-remesh-v001 (dbe13ab8 / FBXbf13aafa).
Conforming refined shore integrated,3,028,866triangles; transfer positions/UV exact,
normals within0.3891degrees, render colours within1/255.200stone Z changes verified.
Current atlas8917geometry/8561encoded pixels updated, unchanged raw pixels exact.
One preexisting dry pixel incorrectly had12.505m depth; now correctly zero.
Six matched actual Unreal stills: smoother beach and broader sand bed, wellseated
stones. Water greener than former cyan remains palette review item; retain revision.
Native shore41frames and cliff40frames (~13s each) captured; sampled frames reviewed,
flowing reflected cliff caustics intact. GIFs retained. Camera/settings/world restored.
Editor static berth4644sweeps clear,2positive controls hit. Sampled pitch/roll/heave,
conservative root box along two cubic berth paths; not an actual taxi/flight test.
Mono fixed-shore ABAB600frames/phase:9.776375->9.890225ms GPU (+1.1645%); not VR.
Saved/reloaded exact625world then fresh editor24552 verified9package hashes and water
graph. Map5b02bed4f13ec22e45cdefd120e39b7acb6dc59967b04e1a928cdab78d9d5550;
BuiltData148e438f exact. Rollback JourneyBeforeBeachRemesh.umap.rollback holdsAAA122.
Unreal12716 and fresh24552 closed; no editor/Blender owner or MCP listeners.
Nine new native assets offloaded exactly to D-backed junctions due full system disk.
After build569pins/31external/19unrelated/all prior checkpoints passed; build logs restored.
Run1 preflight failed before native build (Engine subfolder, installation root required).
Fresh new-island-beach-remesh-2 BUILT and full source/cook/archive checked;652current
dependencies pass. Archive D:/SeaplaneVR-Builds/new-island-beach-remesh-2/archive/Windows.
Runtime review15648 active in gates/journey-package/runtime-beach-remesh-review-1;
four diagnostic views shore_close/shore_profile/shore_float/wall_right,300s deadline.
NEXT inspect runtime completion/pixels, run startup/metrics and reverify-package.py,
then select-build.py and verify-selection.py. Both launchers STILL camp-detail-1.
Checkpoint helper gates/mcp/aaa129-beach-remesh-checkpoint/record.py prepared, not run.
No C++/Blueprint changes. Physical played journey/headset/final AAA acceptance open.
'''
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA129 —');b=s.index('**AAA128 —',a);p.write_text(s[:a]+text+'\n'+s[b:],encoding='utf-8',newline='\n')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE first.\n\n'+text,encoding='utf-8',newline='\n')
