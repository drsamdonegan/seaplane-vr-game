"""Publish only verified shelf delivery and a concrete continuation queue."""
from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-beach-profile';run=R/'gates/journey-package/runtime-beach-profile-review-2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'package-reverified.json')['result']=='CURRENT_ARCHIVE_SOURCE_COOK_REVERIFIED';assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(A/'preservation.json')['result']=='PROTECTED_SCOPE_VERIFIED';assert read(A/'evidence-manifest.json')['result']=='ALL_RETAINED_EVIDENCE_BYTES_VERIFIED'
owners=read(R/'gates/mcp/aaa11-beach-profile-package-1/owners-final.json');assert owners['owners']==[] and owners['listeners']==[]
m=read(H/'saved-manifest.json');metrics=read(run/'metrics.json');receipt=read(H/'package-reverified.json')['package_sha256'];gpu=[v['statistics']['GPUTime']['median'] for v in metrics['views']];rows=['| Packaged view | Median GPU | GPU p95 |','|---|---:|---:|']
for v in metrics['views']:
 g=v['statistics']['GPUTime'];rows.append(f"| {v['view']['name'].replace('_',' ')} | {g['median']:.4f} ms | {g['p95']:.4f} ms |")
table='\n'.join(rows)
report=f'''# Gentler beach shelf and matching water depth

2026-09-19, NI-D09 / NI-AAA. Retained progress from7811d106; full goal active.

The submerged sand now slopes more gently into the lagoon. A local optical-depth
update keeps the water consistent with that shelf. The accepted cliffs,1,162 plants,
camp, lighting, jetty motion, home island and controls are preserved. Matched native
camp, shore and overhead views show a softer continuous shore edge. The pale dry-sand
triangle, richer natural shore detail, distant reflection, foliage cards/cost and
close barrel facets remain open. Packaged camp/beach views also show a faint scalloped
band along shaded sand; its cause remains to be diagnosed. This is not final user visual approval.

![Packaged shoreline](packaged-shore_detail.png)

![Packaged beach and jetty](packaged-camp_arrival.png)

Compare matched [original shore](baseline-shore.png) and [new shelf](candidate-shore.png).
See [overhead](packaged-lagoon_overhead.png), [trees](packaged-canopy_detail.png),
[arch](packaged-arch_passage.png) and [fresh reopened camp](reopened-camp.png).

## Source and native checks

Source saved/reopened: DriftwoodCove_BeachProfile02.blend,
SHA`{m['source_sha256']}`.2,016 vertices rise at most1.065m;4,498 faces affected.
All rock/ground vertices and normals, dry/deep vertices, topology, UVs and materials
are exact. Mixed boundary triangles do move: near-dry samples up to0.1121m and
deep-boundary samples0.2425m. No source props overlap the changed dry edge. Main route
and berth through Y220 are exact. The wider berth envelope remains at least3.902m
deep; actual deck-width footprint at least 5.815m. See [profiles](shore-sections.png).

All 2,985,174 native triangle positions/UVs match source; protected native cliff/ground
normals are exact.1,325 complex-collision rays match within0.000061m; separate full-world
route sweeps/depth checks pass. The copied water changes only its local depth texture;
wave/colour/scatter logic, parameters, flags and home atlas are exact.3,517 encoded
texels change after filtering, confined to the revised beach. No physics-wave change.

Saved by process 24908, fresh reopen by process 21700: full 584 actor scene and accepted lighting/HISM/beach
fields verified. Map SHA`{m['map_sha256']}`; reflection BuiltData unchanged.8 versioned
assets and two world bindings change. Parent map and source remain available.

Four alternating600-frame editor camp captures switch geometry and atlas together.
GPU medians 11.6208/11.69075/11.6204/11.65415 ms,664 median draws. Small observed paired
differences are not statistical equivalence or stereo acceptance.

## Playable delivery

Both local PSVR2 launchers select
**D:/SeaplaneVR-Builds/new-island-beach-profile-2/archive/Windows**.
Prior beach-polish and water-polish archives remain intact. Package receipt SHA
`{receipt}`. Full source/cook/IoStore/archive verification passes after runtime review.
Seven paired camera views/seven600-frame CSVs have verified native poses and1600x900
resolution. Native exit0 and ordinary initial explorer/aircraft/ramp state pass.
The diagnostic camera moved; this is not a played flight/taxi or headset test.

{table}

Diagnostic capture/logging affect CPU/frame pacing; shore-detail CSV outliers remain
visible in the retained metrics and are not presented as performance acceptance.

Monoscopic D3D11/SM5 on RTX3070.271 protected inputs and the seven unrelated edits are
byte-exact; only the authorized map and two launcher selections changed. Build-generated
log edits were retained then restored to the original user bytes. No GPU owner or MCP
listener remains. [Evidence manifest](evidence-manifest.json) verifies every retained
file in the [raw archive](native-build-runtime-evidence.zip).

Initial source surveying caught an overbroad surface-preservation assertion; final
measurements explicitly record the boundary changes. A reused performance-status
request name was rejected locally before any MCP call. Native exit disconnected MCP
after clean exit; native close receipts, logs and absent processes prove completion.

Next diagnose the isolated dry-sand triangle in the actual material/mesh, then refine
wet-shore detail and water reflections. Preserve this shelf and accepted cliffs.
Foliage appearance/cost and the full played arrival remain on NI-AAA's queue.
'''
(A/'README.md').write_text(report,encoding='utf-8')
f=H/'AUTHORING.md';text=f.read_text();text+=f'\nDelivery verified: saved by process 24908/fresh process 21700, package receipt {receipt}, seven runtime camera pairs/CSVs and initial startup PASS. Both local launchers select new-island-beach-profile-2.271 protected inputs remain exact; the authorized map and two selectors changed. All owners closed. See the2026-09-19-beach-profile audit.\n';f.write_text(text)
f=R/'docs/goals/GAME-STATE.md';text=f.read_text(encoding='utf-8');a=text.index('**Live AAA-11');b=text.index('**Parent AAA-09',a)
block=f'''**Current AAA-11 / BeachProfile02 — from verified7811d106.** NI-AAA ACTIVE; PROGRESS.
[Current shelf/package review](../audits/new-island/2026-09-19-beach-profile/README.md).
Gentler submerged sand shelf and coherent local water-depth atlas retained after
three matched native pairs, fresh reopen and seven packaged camera pairs/CSVs.
Accepted cliffs/materials, all 1,162 plants, lighting, camp, jetty motion, home and
controls preserved. Pale sand triangle, natural wet-shore detail, distant arch
reflection, leaf-card appearance/cost and close barrel facets remain open.

Packaged shaded sand also shows a faint scalloped band; diagnose with the dry-sand
triangle instead of claiming finished natural shore detail.

Source beach-profile-v002/DriftwoodCove_BeachProfile02.blend SHA
{m['source_sha256']}. Saved/reopened6,448 objects; original BeachPolish source retained.
2,016 submerged vertices raised<=1.065m,4,498 faces affected,5,656 beach normal faces.
Dry/deep/rock/ground vertices, other normals, topology/UV/materials and6,447 other
objects exact. Do NOT claim all boundary surfaces exact: actual near-dry lift
<=0.1121m/deep boundary<=0.2425m; waterline edge-point-cloud bound0.659m.
26,145 paired BVH samples/3,135 section rays, no source prop overlap at changed dry edge.
Main route and berth through Y220 exact/minimum 6.543m; widerX+-8/Y195..226 depth
>=3.902m, maxbedlift0.1573m; deck-width footprint depth>=5.815m. Jetty unchanged.
Read AUTHORING.md and survey/atlas manifests before further geometry work.
Local atlas replaces 3,818 actual deformation pixels;3,517 encoded texels differ after
filter,59 newly dry samples encode0. Only this texture changes in copied WaterPolish02.

Native authority: beach-profile-v002/saved-manifest.json. Map SHA
{m['map_sha256']}; BuiltData148e438f... unchanged.8 versioned BeachProfile_V2Trial assets,
only terrain and destination optical-water bindings changed. Native2,985,174triangles
match source exactly; protected native rock/ground positions/normals/UVs exact.
1,325 complex collision casts maxerror0.000061m; static full-world routes/depths PASS.
Saved by process 24908 and fresh process 21700 full 584 actor scene/extras PASS, then clean close.
Four alternating600-frame editor GPU 11.6208/11.69075/11.6204/11.65415 ms,664 draws.

Both local PSVR2 launchers select **D:/SeaplaneVR-Builds/new-island-beach-profile-2/archive/Windows**.
Package receipt SHA`{receipt}`. Native build/runtime exit0; source/cook/IoStore/archive
reverified after seven paired camera views/600-frame CSVs. Native poses/resolution
verified; initial explorer/aircraft/ramp contract PASS. GPU medians{min(gpu):.4f}–{max(gpu):.4f}ms,
1600x900monoD3D11/SM5RTX3070. Not played flight/taxi, stereo or native90Hz acceptance.
271 protected inputs and seven unrelated edits exact; authorized map/two selectors
changed. Prior map/source/builds retained. All owners/callbacks/listeners closed.
Controls aaa11-beach-profile-source-1/native-1/reopen-1/package-1; aaa11-beach2-* raw
evidence archived and hash-verified. Initial boundary-surface assertion failed and
was replaced with explicit measurements. A duplicate status filename was rejected
locally before MCP. Clean editor exits disconnected transport; no retry was needed.
Legacy beach-profile-v001 material-role study remains untouched and unretained.

**Exact next action:** inspect the isolated pale dry-sand triangle in fresh actual
Unreal shore_detail view and identify whether its source normals/material/shadow
cause it; do not regrade or replace the accepted cliffs. Then develop natural wet
sand/underwater shore detail and WP-01 distant arch reflection. WP-03 foliage cards
and measured cost, INT-03 close barrel facets remain. Do not repeat the completed
beach-normal/shelf comparisons. Preserve current source/atlas coherence, plant/camp/
jetty contacts and routes. Demonstrate normal flight, offshore landing, arch taxi
and jetty arrival later in the current package; no repeated offscreen v35 observer.
Full NI-AAA and user/stereo acceptance remain open.

**Parent AAA-10 / BeachPolish01 — verified7811d106.** Retained normal smoothing,
map1398ed52..., source3d910242..., original water treatment. The earlier archive
new-island-beach-polish-1 and full receipts remain in the
[beach-polish audit](../audits/new-island/2026-09-19-beach-polish/README.md).

''';f.write_text(text[:a]+block+text[b:],encoding='utf-8')
f=R/'docs/goals/NEW-ISLAND-PROMPT.md';text=f.read_text(encoding='utf-8');a=text.index('584-actor scene is the production Journey map.');b=text.index('Follow AAA-01..AAA-08',a)
block='''584-actor scene is the production Journey map. Current BeachProfile02 adds a gentler
submerged shelf and matching destination depth atlas, retaining WaterPolish02 logic
and accepted cliff geometry/materials. Read beach-profile-v002/AUTHORING.md and
saved-manifest.json. Blender source: DriftwoodCove_BeachProfile02.blend. All old
sources/builds remain. Both launchers select new-island-beach-profile-2 after fresh
save/reopen, full source/cook/archive verification and seven packaged camera pairs/CSVs.
No final visual/headset/played-route approval is implied.

Next inspect the isolated pale dry-sand triangle in actual shore_detail view and
identify its source-normal/material/shadow cause before editing. Then develop
natural wet-shore/underwater detail and WP-01 distant arch reflection. WP-03 leaf
cards/measured cost and INT-03 barrel facets remain. Preserve current shelf/atlas
coherence, plants/camp/jetty and routes. Fixed dry/deep vertices do not mean exact
mixed-boundary surfaces; use retained measured survey and native-contact evidence.
Do not repeat the completed beach-normal/shelf study or restart cliff work.
Then demonstrate ordinary flight, offshore landing, arch taxi and jetty arrival.
Do not repeat the foreground-failed v35 observer unchanged offscreen. Keep NI-AAA active.

''';f.write_text(text[:a]+block+text[b:],encoding='utf-8');print(json.dumps(dict(result='SHELF_VERIFIED_DELIVERY_REPORT_WRITTEN',package_sha256=receipt)))
