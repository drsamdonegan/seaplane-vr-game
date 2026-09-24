from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-water-exit'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'preservation.json')['result']=='WATER_EXIT_DIAGNOSTIC_PRESERVATION_PASS'
e=read(A/'evidence-manifest.json');assert e['controls']==10 and len(e['viewed_images'])==20
block=f'''**AAA59 diagnostic checkpoint — exit-water outline unresolved; NI-AAA active.**
Parent38c18a43960cf99d32a7e222206c802fbaaf0a24. Previous turn PROGRESS (AAA58 delivery).
This pass narrows diagnosis but has no acceptable art candidate: source0/art0/controls10.
Read water-exit-v001/AUTHORING.md and [review](../audits/new-island/2026-09-20-water-exit/README.md).
InteriorOff, Unprojected, ColumnOptics, EngineOff, RefractionOff, OpaqueOptics,
DepthConstant, ExteriorOff, RawDepthConstant and EmissionFlat all leave a hard outline.
Some change its colour or reflection content. None establishes the root cause or a fix.
20trial packages explicitly saved, compiled without errors and verified unassigned.
22native static captures,71baseline exit-motion frames;20images actually inspected
(14scene stills,5motion samples,1native cube thumbnail). {len(e['entries'])}raw records archived.
The outline expands as the camera nears the arch; later open-water samples lack it.
Initial near Original cliff textures were less resolved; compare gross outline only.
Per-pixel fog True, SSR False; unsupported fog property names recorded, not mutated.
Native15736 restored original scene/camera/settings and closed; all owners released.
All593actor records,290protected files,31external files and both launchers exact.
Map58157ad960fdcead825f272b142d1b39846a27d980a5f27c23448c9664aaf3e5;
BuiltData148e438f… unchanged. AAA58 playable build remains selected, including the
AAA54 half-length rickety jetty. No repackaging, played/headset/performance or art acceptance.
Scoped proof: gates/mcp/aaa59-water-exit-checkpoint/checkpoint-head-verified.json.

**Next:** Continue NI-V57-EXIT-01 with a minimal combined unlit/constant-emission/
full-opacity diagnostic on a new copy. The flat-emission-only control retained other
outputs and is not a fully isolated surface. Use a paired view with the arch visible
to distinguish material-output interaction from renderer/fog/compositing effects.
Inspect supported properties before changes. Do not repeat the10failed controls or
blindly refresh the cube. After locating the cause, make one bounded local fix and
review exit/approach motion plus home/inner views before normal delivery gates.
Preserve the exterior improvement and accepted cliffs/jetty. Then NI-V56-CANOPY-01
and NI-V56-BED-01; full played/performance/user visual criteria remain open. NI-AAA ACTIVE.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text(encoding='utf-8');a=t.index('**Next:** Diagnose NI-V57-EXIT-01 using the delivered Exterior04Live baseline:');z=t.index('**Delivered AAA52',a);t=t[:a]+block+t[z:];t=t.replace('Priority: NI-AAA; AAA58 entrance water delivered; NI-AAA active.','Priority: NI-AAA; AAA59 exit-water diagnosis checkpoint; AAA58 remains delivered.');state.write_text(t,encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.\n\n'+block+'Use official Blender MCP / serial Unreal MCP, one GPU owner. Preserve unrelated work; do not mark the full goal complete.\n',encoding='utf-8')
(A/'README.md').write_text('''# Exit-water diagnostic checkpoint

The current playable island and shorter rickety jetty are unchanged. This pass examined
NI-V57-EXIT-01, a conspicuous hard-edged water patch seen looking out through the arch.
Ten isolated material controls did not remove its outline. No replacement was promoted.

![Delivered baseline](aaa59-controlpairs-original-exit-exit.png)
![Interior reflection disabled](aaa59-controlpairs-interioroff-exit-exit.png)
![Constant emission control](aaa59-controlpairs-emissionflat-exit-exit.png)

The controls distinguish changed colour/content from the persistent boundary; they do
not establish a root cause. Constant emission alone leaves lighting, opacity and other
outputs active. A combined unlit/full-opacity control is the next discriminating test.

![Closer moving view](aaa59-original-exit-motion-1-native-008.png)
![Through the opening](aaa59-original-exit-motion-1-native-015.png)

71native motion frames retained; five sampled frames inspected. These are editor camera
views, not a played seaplane trip. The archive retains all22static captures and receipts;
only14static images, five motion frames and the cube thumbnail were visually inspected.
The original near static capture has less-resolved cliff texture than warmed later
captures; the gross water outline, not cliff sharpness, is the diagnostic comparison.

The editor was restored and closed. All593actor records,290protected files,31external
files and both launchers remain exact.20diagnostic packages remain saved but unassigned.
No map save, package replacement, geometry/collision change or new performance claim.

See the evidence manifest for hashes and the source AUTHORING.md for all controls,
failed commands, scope proofs, ownership, current package and exact continuation.
NI-AAA and the exit-water defect remain open.
''',encoding='utf-8')
print(json.dumps(dict(result='AAA59_STATE_RECORDED',records=len(e['entries']),viewed=len(e['viewed_images']))))
