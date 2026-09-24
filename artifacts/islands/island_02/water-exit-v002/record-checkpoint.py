from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-21-water-optics'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
p=read(H/'preservation.json');e=read(A/'evidence-manifest.json')
assert p['protected']==310 and p['trial_packages']==40 and len(e['viewed_images'])==52
block=f'''**AAA60 local-water prototype checkpoint — PROGRESS; NI-AAA active.**
Parent1f86a9e9b86450765e3790d770f6e12d0cf3865a. Previous goal turn PROGRESS: restored
the diagnostic preview and verified the delivered half-length jetty; no new jetty edit.
Source0 / diagnostic controls14 / art candidates6. Latest AtlasOptics06 is saved but
UNASSIGNED, not approved for delivery. Read water-exit-v002/AUTHORING.md and
[review](../audits/new-island/2026-09-21-water-optics/README.md).
Depth/opacity/emission probes expose the same outline as the hidden-water scene.
Consistent local bathymetric depth plus complete long-path extinction removes the
straight-sided exit panel in inspected prototype views. Neither change alone suffices.
05 limits correction to lagoon/passage and preserves exterior shore detail;06 lowers
excess body scattering. However, the lagoon still loses depth/clarity compared with
the original, and motion shows an abrupt mouth transition. Do not ship this tradeoff.
NI-V60-TRANSITION-01: retained atlas centre samples jump from11.60m at localY60m to
45m atY55m;45m is the uncovered fallback (coverage false atY50/55, true atY60/65),
NOT a new measurement of actual native geometry. Inspect source/native bed next.
NI-V60-CLARITY-01: recover the original bowl depth/shading while fixing the exit panel.
40trial packages compiled/saved; fresh editor18088 verified every graph and parent.
Owners20244/24268/18088 restored and closed.593actor records,310protected files,
31external files and2selectors exact. Production map58157ad9… andBuiltData148e438f…
unchanged; AAA58 playable package still selected, including AAA54 rickety jetty.
{e['static_captures']}static captures /202moving frames retained;52images actually inspected;
{len(e['entries'])}raw records archived. Moving samples are editor cameras, not played trips.
No new performance, package, headset or user visual acceptance.
Scoped proof: gates/mcp/aaa60-water-optics-checkpoint/checkpoint-head-verified.json.

**Next:** Inspect the actual source/native seabed across the outer arch mouth near
island-localY55–60m and compare with atlas coverage. If the floor truly ends there,
author a versioned natural submerged apron/grade through official Blender MCP, retaining
accepted cliffs and sufficient taxi depth, then import/verify geometry and regenerate
the bounded optical atlas from it. If geometry exists but coverage is wrong, repair
the atlas derivation instead. Use the original water and AtlasOptics06 as comparisons;
do not repeat the20controls or promote06's flatter opaque lagoon. Resolve exit/mouth
continuity with clear near water, moving exit/approach and matched home/shore/aerial views,
then save/reopen, measure and package the best coherent result. Continue canopy and
seabed detail plus the full integrated/played/user review; NI-AAA remains ACTIVE.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text(encoding='utf-8')
a=t.index('**AAA60 work-in-progress continuation');z=t.index('**20 September combat delivered:**',a);t=t[:a]+t[z:]
a=t.index('**Next:** Continue NI-V57-EXIT-01 with a minimal combined');z=t.index('**Delivered AAA52',a);t=t[:a]+block+t[z:]
t=t.replace('Updated 2026-09-20. **User accepts the island and jetty as intact. Priority: NI-AAA; AAA59 exit-water diagnosis checkpoint; AAA58 remains delivered.**','Updated 2026-09-21. **User accepts the island and jetty as intact. Priority: NI-AAA; AAA60 water prototype and seabed transition investigation; AAA58 remains delivered.**')
state.write_text(t,encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.\n\n'+block+'Use official Blender MCP / serial Unreal MCP, one GPU owner. Preserve unrelated work and the accepted 18.5m rickety jetty. Do not halve it again.\n',encoding='utf-8')
(H/'AUTHORING.md').write_text('''# AAA60 — local water optics prototypes

'''+block+'''## Reproducible state
Latest material: /Game/SeaplaneVR/Islands/Island02/WaterExit_V2Trial/MI_Exit_AtlasOptics06.
Graph signature5401a2fb4adb195685962b05f5b7a0eca72249218586267ba6d0114a7be64719.
Parent M_Exit_AtlasOptics06. It is unassigned. Production remains Exterior04Live.
Source directory and native trial packages are D-backed junctions. Do not rerun setup.py.
All20graphs/parents/properties were verified in a fresh editor; no map was saved.
Shader edits came through official serial MCP; no C++/Blueprint changes.

## Diagnosis and revision history
FlatUnlit/FlatOpaque remove the outline; seven other early controls retain it. Raw depth,
column depth, opacity and emission probes share the hard boundary. Hidden water reveals
the underlying scene transition. It is not solely the reflection cube or refraction pass.
FlatOpaque first failed to compile because connected scene-depth inputs are illegal in
an opaque shader. RECOVER_FlatOpaque recorded the failed graph, cleared only the declared
output inputs, then compiled and saved. No failed attempt or control was discarded.

AtlasOptics01 feeds the existing measured bathymetry and local UV into Custom3, making
local vertical depth/path consistent across downstream nodes. It still shows transmitted
background edges. AtlasOpaque combines that with opacity1 and removes the sharp panel.
02 fades opacity fully over18–42m underwater path; a lower residual panel remains.
03 shortens extinction to8–18m but over-applies it to the exterior coast.
04 preserves scene-based shallow contact through a20–150cm blend, and suppresses long-path
extinction at shallow depths150–350cm. Exterior contact remains too thin.
05 restricts new optics to a soft interior ellipse plus arch corridor, retaining broad
exterior shoreline appearance.06 reduces volume scattering .85→.50 where new extinction
is complete. No new texture, reflection-cube or geometry edit. See native-pilot.py for
exact equations and graph proof. The prototype still flattens lagoon depth/readability.

Controls metadata now correctly declares FlatOpaque input removal and the four probe
E-input replacements. Original code/settings, graph outputs and textures are checked
against the saved parent, with only explicit per-revision exceptions.

## Evidence and next investigation
Raw archive and52actually viewed images are in the linked audit; full manifests distinguish
all78captures from actual inspection. Three moving captures:05exit71frames,06exit71,
06approach60. Only listed samples were inspected; no played/VR/performance claim.
The original and06aerial comparison establishes the depth/clarity regression; do not call
the latest material an accepted fix merely because the rectangle disappears.

Read-only atlas-centre-profile.json samples ShorelineForm01/depth-atlas.npz. Local centre
Y55m has45m fallback, Y60m11.603m depth. Coverage inspection found false at50/55 and true
at60/65. This narrows the next action but does not prove native bathymetry or license
invented shallow geometry. Measure actual source/native bed, then repair the missing
underwater transition or coverage as warranted. Do not reimport the full master with
old canopy proxies. Preserve accepted cliffs, jetty and vegetation derivative assets.

All three editor owners are closed; preservation.json verifies310pins,31external files,
2selectors,40saved trial packages and unchanged production map/BuiltData. Baseline parent
1f86a9e9b86450765e3790d770f6e12d0cf3865a. The next owner needs a new explicit launch receipt
and clean INSPECT. Do not replay PREPARE against existing named packages.
''',encoding='utf-8')
(A/'README.md').write_text('''# Local water optics — prototype, not shipped

The hard rectangular exit patch can be removed by combining consistent local depth
with complete long-path extinction. The latest prototype preserves the exterior coast
and reduces excess body scattering, but makes the lagoon flatter and more opaque.
It is retained unassigned for comparison; the playable build is unchanged.

![Original exit](aaa60-original-review-exit-exit.png)
![Latest prototype exit](aaa60-atlas06-review-exit-exit.png)

The remaining mouth transition has a concrete data lead: the current optical atlas
switches from11.60m depth to45m uncovered fallback between localY60m and55m. Actual source
and native geometry must be inspected before deciding whether to add a graded seabed
or correct missing atlas coverage. The45m value is not a new collision measurement.

![Original depth appearance](aaa60-original-shelf-aerial-aerial.png)
![Prototype needs depth refinement](aaa60-atlas06-review-aerial-aerial.png)
![Moving outward transition](aaa60-atlas06-exit-motion-1-native-015.png)
![Moving inward view](aaa60-atlas06-approach-motion-1-native-040.png)

14diagnostic controls and6art candidates/40packages saved and compiled. Fresh editor
18088 verified their persisted graphs and parents. All593actors restored;310protected
files,31external files and both launchers unchanged. All editor owners closed.
78static captures and202moving frames retained;52images actually inspected. The manifest
lists every raw record and actual inspected sample. Editor-camera motion does not prove
played arrival, performance or headset acceptance. Full NI-AAA remains active.
''',encoding='utf-8')
print(json.dumps(dict(result='AAA60_STATE_RECORDED',records=len(e['entries']),viewed=len(e['viewed_images']))))
