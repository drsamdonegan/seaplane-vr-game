"""Persist only verified delivery and the next concrete art queue."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-polish';run=R/'gates/journey-package/runtime-beach-polish-review-1';build=R/'gates/journey-package/build-new-island-beach-polish-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED';assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(A/'preservation.json')['result']=='PROTECTED_SCOPE_VERIFIED';assert read(A/'evidence-manifest.json')['result']=='ALL_RETAINED_EVIDENCE_BYTES_VERIFIED'
owners=read(R/'gates/mcp/aaa10-beach-polish-package-1/owners-final.json');assert owners['owners']==[] and owners['listeners']==[]
metrics=read(run/'metrics.json');receipt=hashlib.sha256((build/'package.json').read_bytes()).hexdigest();gpu=[v['statistics']['GPUTime']['median'] for v in metrics['views']]
rows=['| Packaged view | Median GPU | GPU p95 |','|---|---:|---:|']
for v in metrics['views']:
 g=v['statistics']['GPUTime'];rows.append(f"| {v['view']['name'].replace('_',' ')} | {g['median']:.4f} ms | {g['p95']:.4f} ms |")
table='\n'.join(rows)
f=A/'README.md';text=f.read_text(encoding='utf-8');a=text.index('The saved native revision is verified.');b=text.index('Normal flown arrival',a)
delivery=f'''Both existing local PSVR2 launchers now select the verified archive
**D:/SeaplaneVR-Builds/new-island-beach-polish-1/archive/Windows**.
Build/cook/archive checks and the post-run full-source recheck pass. Package
receipt SHA256:`{receipt}`. The previous new-island-water-polish-1 archive and
all earlier working builds remain intact.

![Packaged beach and camp](packaged-camp_arrival.png)

![Packaged beach detail](packaged-beach_detail.png)

See [shore](packaged-shore_detail.png), [lagoon](packaged-beach_to_water.png),
[overhead](packaged-lagoon_overhead.png), [canopy](packaged-canopy_detail.png)
and [arch](packaged-arch_passage.png). Compare the matched editor
[original edge](baseline-detail.png) and [smoother edge](candidate-detail.png).
The [fresh reopened camp](reopened-camp.png) verifies the saved appearance.

The game exited0 after seven paired camera views and seven complete600-frame
CSVs. Native camera positions/directions and1600x900 resolution are verified.
Normal initial startup confirms one explorer, one independent aircraft and
boarding-ramp state0. Only the diagnostic spectator moved; this is not a played route.

{table}

Monoscopic D3D11/SM5 on RTX3070; not a native90Hz or headset acceptance result.
265 protected files and all seven unrelated edits are byte-exact. Only the two
authorized launcher package selections changed. Build-generated log edits were
retained as evidence and restored to their original user bytes. All editor,
Blender, build and game owners are closed; no MCP listener remains.

[Saved manifest](saved-manifest.json), [fidelity](native-fidelity-review.json),
[metrics](packaged-metrics.json), [cook dependencies](island-cook-verification.json),
[source/archive recheck](package-reverified.json), [startup](packaged-startup-contract.json),
[preservation](preservation.json), [launcher selection](launcher-selection.json)
and [raw evidence](native-build-runtime-evidence.zip) retain the results.
The evidence manifest verifies every archived entry and copied image by SHA256.

''';f.write_text(text[:a]+delivery+text[b:],encoding='utf-8')
f=H/'AUTHORING.md';text=f.read_text(encoding='utf-8');text=text.replace('The current\npublic build remains **new-island-water-polish-1** until a new candidate is\nvisually qualified, saved, reopened, packaged and verified.','The retained\nrevision is saved, reopened and delivered as **new-island-beach-polish-1**.\nThe prior water-polish archive remains intact.');text+='\nDelivery: fresh20752, seven packaged camera pairs/600-frame CSVs, native exit0,\nstartup and full source/cook/archive checks PASS. Both launchers select the\nnew independent archive. See the2026-09-19-beach-polish audit.\n';f.write_text(text,encoding='utf-8')
f=R/'docs/goals/GAME-STATE.md';text=f.read_text(encoding='utf-8');a=text.index('**Live AAA-10');b=text.index('**Parent AAA-08',a)
block=f'''**Current AAA-10 / BeachPolish01 — from verified37df165d.** NI-AAA ACTIVE; PROGRESS.
[Current beach/package review](../audits/new-island/2026-09-19-beach-polish/README.md).
Beach-only normal smoothing removes the angular shading beside the jetty. Every
vertex/triangle/material/UV is preserved; native rock/ground normals are exact.
The physical steep shore bank and isolated pale sand triangle remain open.
All1,162 plants, water, lights, camp, jetty and other actor/component fields are exact.
No C++/Blueprint/control changes. Static routes/depth probes PASS, not played arrival.

Current source: beach-polish-v001/DriftwoodCove_BeachPolish.blend,
SHA3d910242afd728a59340abe3aabd75f9feb82004a210b8c53d6b94a3ce87c6f8,
saved/reopened6,448 objects. Original CoveIntegration source retained unchanged.
Sand/seabed normals previously inherited an8-degree cliff clamp;29,299 eligible
faces considered,13,778 corners change>0.1degree, max35-degree normal/face deviation.
All2,985,174 native triangle positions/UVs exact; source normal quantization<0.390degree.
3,135 shore casts/11sections retained. Read AUTHORING.md before reshaping the beach.

Native authority: beach-polish-v001/saved-manifest.json; canonical Journey map
1398ed52c13075b857f70f06cbb7751453a4333ab4ad1dc64df4d120c15c08fe.
BuiltData remains148e438ff455bf0e38e27abe7cba44cdf4364ba0e2d22675b210fd6b03b11589.
Native mesh BeachPolish_V1Trial/SM_Island02_BeachPolish01 SHA13eff376...;
four original accepted slot materials. Only one terrain binding changed.
Same-path save21244 and fresh20752 reopen verified the full584-actor scene and
light/beach/HISM custom-data/LOD/velocity fields. Five new versioned assets saved.
Prior map rollback JourneyBeforeBeachPolish.umap.rollback SHA349adbd4... retained.

Both existing local PSVR2 launchers select:
**D:/SeaplaneVR-Builds/new-island-beach-polish-1/archive/Windows**.
Package receipt SHA`{receipt}`. Native build exit0; current source/cook/IoStore/
stage/archive reverified after runtime review. runtime-beach-polish-review-1:
seven camera pairs/seven600-frame CSVs, poses/resolution verified, native exit0;
normal initial explorer/aircraft/ramp-state contract PASS. Monoscopic1600x900
D3D11/SM5 RTX3070 GPU median range{min(gpu):.4f}–{max(gpu):.4f}ms.
Four matched editor pairs and fresh-reopened camp reviewed. ABAB editor camp GPU
11.6561/11.74325/11.6664/11.6854ms; paired+0.08715/+0.019ms,661median draws.
No statistical-equivalence, played-flight, stereo or native90Hz claim.

All owners/callbacks closed; no8000/9876 listeners. Controls
aaa10-beach-polish-source-1/native-1/reopen-1/package-1; raw evidence aaa10-beach1-*.
265 protected files and seven unrelated tracked edits exact; two authorized local
launcher paths changed. The close HTTP disconnects followed successful native exit;
an early reopen list request preceded server readiness, then fresh list/describe passed.
Prior water-polish/reflections/integrated archives retained. Raw bytes verified in audit ZIP.

**Exact next action:** review the current packaged visuals with the user. WP-02 now means
the physical steep sand bank, isolated pale triangle and natural wet-shore/underwater
detail; the inherited faceted-normal defect is addressed. Inspect measured shore sections
before changing geometry. Beach slots1/3 belong to BeachPolish01 in source object
SM_Island02_Continuous69 / native Island02_Continuous69_Diagnostic. Preserve all accepted
cliff/ground vertices and normals, plant/camp/jetty contacts and route depths. Do not
replace the cliff to repair the beach or repeat the completed normal study.
WP-01 flat distant arch reflection/sea-to-lagoon transition, WP-03 leaf-card appearance
and measured basepass/shadow cost, INT-03 close barrel facets remain. Then demonstrate
normal flight, offshore landing, arch taxi and jetty arrival. Do not repeat the failed
offscreen v35 foreground observer unchanged. Full NI-AAA and user/stereo acceptance open.

**Parent AAA-09 / WaterPolish02 — verified37df165d.** Saved local water treatment,
fresh native reopen, eight packaged views/CSVs and both former launcher updates passed.
Map349adbd4..., source CoveIntegration b750560d...,1,162plants/584actors.
Its materials, physical water and reflection BuiltData are retained by AAA-10.
The earlier archive remains new-island-water-polish-1.44 actual moving-editor frames
were sparse monoscopic evidence, not a played taxi. Full receipts and original failure
history: [water audit](../audits/new-island/2026-09-19-water-polish/README.md).

''';f.write_text(text[:a]+block+text[b:],encoding='utf-8')
f=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=f.read_text(encoding='utf-8');a=text.index('584-actor scene is the production Journey map.');b=text.index('Follow AAA-01..AAA-08',a)
block='''584-actor scene is the production Journey map. WaterPolish02 retains softer teal
shading and less regular ripples. Current BeachPolish01 removes the inherited faceted
sand shading. Every terrain vertex/triangle/UV and accepted native cliff/ground normal
is exact. Read beach-polish-v001/AUTHORING.md and saved-manifest.json. The current
Blender source is DriftwoodCove_BeachPolish.blend; CoveIntegration is the preserved parent.
Both local PSVR2 launchers select new-island-beach-polish-1 after save/fresh reopen,
full package/source/cook verification, seven packaged views/600-frame CSVs and normal
startup. Prior archives remain. No final visual/headset/played-route approval is implied.

Next review the current packaged result with the user. Address WP-02 physical shore
slope, isolated pale sand triangle and wet-shore/underwater detail using the retained
3,135-cast survey; do not repeat the normal study. Preserve cliff/ground vertices,
shading, plant/camp/jetty contacts and route depths. WP-01 flat distant arch reflection,
WP-03 leaf-card appearance and measured basepass/shadow cost, INT-03 barrel facets remain.
Then demonstrate normal flight, offshore landing, arch taxi and jetty arrival. Sparse
editor motion and diagnostic cameras are not played-route or stereo acceptance.
Do not repeat the foreground-failed v35 observer unchanged offscreen or reduce global
quality/tree density without measurement. Keep the full NI-AAA goal active.

''';f.write_text(text[:a]+block+text[b:],encoding='utf-8')
print(json.dumps(dict(result='VERIFIED_PROGRESS_REPORT_WRITTEN',package_sha256=receipt,gpu_range_ms=[min(gpu),max(gpu)])))
