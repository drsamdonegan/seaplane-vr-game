from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('jetty-surface-v001')
facts='''# AAA54 / NI-D10 — shortened rickety jetty

User: much more haphazard, rickety, broken-looking boards; about half overall length.
Implemented source1/native1. Overall nominal37m→18.5m, deck26→13m/link11→5.5m.
Anchor island-local[0,225,0]; shore hinge remains[0,237,1.02]. Barrels24→12 full-size;
fenders14→8.58deck/24link boards have jagged ends, edge splits, staggered lengths,
independent shear, small height offsets and tilt. Central90cm sample lines have max6cm
sampled gaps and<4cm total deck top variation. Solid manifold source; no invisible filler.
Source6cdd6166cd707cb97e63b621221bd9574bbafdbfdab4eb1d8602fd7ef897f8e8.
DriftwoodCove_RicketyJetty02.blend saved/reopened/exported via official Blender MCP17936.
30,736 imported triangles, positions/UVs exact; max corner-normal delta.307degrees.
Native4844 saved; fresh13644 reopened and verified; both closed. Only jetty actor transform,
dependent component transforms and2mesh bindings differ from retained Surface03 world.
Retain woodSurface01/barrelsSurface03; source uses accepted curved-normal rules.
Map9e17b375e9a8bb47fac76df86b4db3fc4cbafb8c570a6a5d74cab9d15c27b583.
264protected/31external hashes exact; other592actors exact; home/cliffs/trees/beach/water/combat preserved.
64static contacts maxerror.0000276cm; shore endpointerror<.000001cm;
hinge11.005cm above ground; north barrelbottom163.80cm above ground.
70depth rays retained in prior jetty-surface stage. Actual PIE13.0056s/64samples,
4.99794cm bob range; water valid and64contacts per sample passed with endpoints synced.
Actual deck/shore/fresh shore images and motion003/018/033of36frames inspected.
Queued overview1 was superseded before capture wrote a file; not claimed as evidence.
No C++/Blueprint changes. No played character walk, actual seaplane berth or headset claim.

Operational notes: background Blender timers do not execute the delayed quit; server stop
through official MCP released17936. First native launch refused overlapping owner correctly.
First source walk analysis included exposed support-beam tops in gap heights; corrected
classification to authored board upper faces, preserving maxgap8cm/height6.5cm gates.
Missing optional CaptureViewport defaults failed without mutation; high-res stills used.
Package attempt1 ran under WindowsPowerShell5 and failed on missing IsPathFullyQualified
before source snapshot/child launch. Empty failed build directories preserved. Attempt2
uses PowerShell7 and separate new-island-rickety-jetty-2 archive; package in progress.
All large sources/native/content/control/runtime/build outputs D-backed via junctions.

Next: complete package2, verify cook/archive/current source, launch3diagnostic views,
inspect pixels/600frame timings/startup, select both launchers, retain evidence and narrowcommit.
Full NI-AAA stays ACTIVE. Supporting camp cloth, water/foliage integration, played/user review remain.
'''
(H/'AUTHORING.md').write_text(facts)
with (P/'AUTHORING.md').open('a') as f:f.write('\n## Superseding AAA54 / NI-D10\nFresh11912 verified saved Surface03 and barrel view, then closed. The user requested half-length broken decking before packaging; AAA54/jetty-shape-v002 retains these materials and delivers the combined change. AAA53 has no separate playable package. Read the AAA54 AUTHORING and current GAME-STATE.\n')
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**AAA54 in progress');z=t.index('**Delivered AAA52',a)
block='''**AAA54 in progress / NI-D10 — shorter rickety jetty saved/reopened; package2 running.**
Read jetty-shape-v002/AUTHORING.md. User request overrides earlier frozen jetty dimensions.
Nominal37m→18.5m; deck13m/link5.5m;82irregular split planks,12full-size barrels.
Source6cdd6166... saved/reopened. Source1/native1;30,736triangles exact/UVexact.
Native4844/fresh13644 verified and closed. Map9e17b375e9a8bb47fac76df86b4db3fc4cbafb8c570a6a5d74cab9d15c27b583.
264protected/31external exact; only jetty transforms/2mesh references changed.
64staticcontacts and13.0056s/64sample floating-motion checks passed; height range4.99794cm.
Deck/shore/fresh shore and3of36motionframes viewed. Retained AAA53 material work included.
Current package target D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows.
Package1 setup failed under WindowsPowerShell5 before any child launch;2usesPowerShell7.
See gates/mcp/aaa54-jetty-shape-package-1/build.ps1 and build-new-island-rickety-jetty-2.
Next verify package, run runtime-rickety-jetty-review-1 (already prepared), inspect3views,
verify startup/metrics/cook, selectlaunchers, retain evidence and scopedcommit. Launcher stillAAA52.
Full NI-AAA ACTIVE. No played character/berth/headset claim. Campcloth stillopen.

'''
t=t[:a]+block+t[z:];t=t.replace('**Next:** Progress the supporting jetty/camp finish from this delivered scene.','**Historical next after AAA52 (superseded by NI-D10 above):** Progress the supporting jetty/camp finish from this delivered scene.')
state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md, top NEW-ISLAND block in GAME-STATE and jetty-shape-v002/AUTHORING.md.\n\n'+block+'\nUse official Blender MCP/serial Unreal MCP, one GPU owner. Check live process/build receipts before any launch. Preserve unrelated combat work. Full NI-AAA is active.\n')
(H/'visual-review.json').write_text(json.dumps(dict(decision='retain_working_revision',source_cycles=1,native_cycles=1,actually_viewed=['aaa54-deck-1/deck.png','aaa54-shore-1/shore.png','aaa54-fresh-shore-1/shore.png','aaa54-shape-motion-1/native-003.png','aaa54-shape-motion-1/native-018.png','aaa54-shape-motion-1/native-033.png'],findings='Ragged broken ends and uneven plank alignment read at board and full-jetty distances. Shorter shore attachment continuous; curved barrels retained.',limitations='Motion sample review only; no full-clip, actual walking/berth or headset approval.',whole_goal_accepted=False),indent=2))
print('Live state and source/verification record persisted')
