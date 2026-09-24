"""Publish completed source/native/runtime receipts into the durable goal handoff."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-19-leaf-shade';run=R/'gates/journey-package/runtime-leaf-shade-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json');metrics=read(run/'metrics.json');evidence=read(A/'evidence-manifest.json');preservation=read(A/'preservation.json');assert saved['revision']=='02';assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED';assert read(run/'startup-contract.json')['result']=='PASS';assert read(H/'source-ao-02/recipe.json')['radius_below_tile_gap']
times={x['view']['name']:x['statistics']['GPUTime']['median'] for x in metrics['views']};timing=', '.join(f'{k} {v:.4f}ms' for k,v in times.items());viewed=sum(x['actual_viewed'] for x in evidence['images'])
block=f'''**Current AAA-19 / LeafShade01 revision 02, from verified 26570859.**
NI-AAA ACTIVE; PROGRESS: source-derived foliage shading and refreshed lagoon reflection.
[Native and packaged review](../audits/new-island/2026-09-19-leaf-shade/README.md).

Four mature-tree far-bough materials use one linear 2048px source AO atlas, scaling base
and subsurface colour by 0.35 + 0.65 * AO. Eighteen slots changed. The nine original nodes
per material, alpha / 0.6665 mip coverage, normals, roughness, near geometry, small plants,
all 21 groups / 1,162 instances and roots are exact. The final source radius of 0.075 is
below the original 0.09 atlas gap. The first 0.12-radius bake and first build are intermediate
evidence. Five backface-normal trials remain UNASSIGNED and rejected. Original source
geometry, UVs and normals verified; final AO source and recipe are in source-ao-02.

The local 1024px × 6 lagoon reflection was refreshed from the corrected foliage.
Current cube is LeafShade_V1Trial/T_LagoonReflection03, water MI_WaterLeafShade01.
Copied water graph and parameters are exact; only the cube reference differs. The generic
graph reader omits TextureObject texture pointers, so the scope proof reads that pointer
explicitly. Map SHA: {saved['map_sha256']}. Save PID {saved['save_pid']} and fresh editor PID
{saved['pid']} verified. BuiltData 148e438f... exact. All 584 actors and protected light,
beach and root fields verified. Read leaf-shade-v001/AUTHORING.md, saved-manifest.json
and scope-proof.json. Original ShoreFinish / CrownLOD geometry and accepted cliffs
retained; rollback preserved.

Initial source AO: 600-frame ABAB paired GPU deltas of -0.01135 / +0.00495ms at 824 draws;
no meaningful added cost measured. The correction changes texture samples only,
preserving the shader graph. Motion and stills are diagnostic mono evidence; see the
manifest for the exact inspected samples.

Both launchers select **{package['archive']}**; previous WaterBake archive retained.
Full source, cook and archive reverified; package SHA: {package['package_sha256']}.
Four packaged camera pairs with 600-frame CSVs and normal explorer / plane / lowered-ramp
startup pass. GPU medians: {timing}. This is 1600 × 900 D3D11/SM5 on RTX 3070, mono only.
{preservation['files_exact']} protected files exact. Three declared changes: map and two launcher
selectors. Seven unrelated edits exact. All owners and listeners closed. {len(evidence['entries'])}
raw evidence entries and {viewed} inspected native/package images retained. No C++, Blueprint,
control or collision changes. Played flight/taxi, headset 90Hz, final user visual review
and whole-goal acceptance remain open.

'''
next_action='''**Exact next action:** INT-03 natural beach/jetty contact detail, particularly visibly
faceted barrel ends and readable weathered wood at arrival distance. Inspect current
Blender source normals and native close views before a scoped source-driven improvement.
next-art-notes.md records the 24-sided source's flat-shading lead. Preserve
the jetty footprint, buoyancy/motion, docking clearance and island/aircraft dimensions.
Keep accepted cliffs, ShoreFinish sand/depth profile, current foliage placement/roots,
near geometry, 0.6665 coverage, CrownLOD and the corrected source AO. Do not repeat the
backface trial or the 0.12-radius atlas. The latter exceeded the 0.09 tile gap; final radius 0.075.
Compare final beach/jetty/water views to the references and keep gameplay spaces clear.
Refresh a new static lagoon cube if a retained scene appearance change requires it.
The smooth arch-water strip, canopy card/readability limits and full-rate motion still
need careful iteration. Do not restart rejected live-planar/global-normal studies.
Then demonstrate ordinary takeoff/flight/offshore landing/arch taxi/jetty arrival in the
current package; headset performance and user visual acceptance remain open.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
 p=R/'docs/goals'/name;text=p.read_text();assert '**Current AAA-19 /' not in text
 if '**AAA-19 work in progress' in text:
  a=text.index('**AAA-19 work in progress');b=text.index('**Current AAA-18 /',a);text=text[:a]+text[b:]
 marker='**Current AAA-18 /';assert text.count(marker)==1;text=text.replace(marker,'**Previous AAA-18 /',1);a=text.index('**Previous AAA-18 /');text=text[:a]+(block if name=='GAME-STATE.md' else block.replace('../audits/','docs/audits/'))+text[a:];a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:];p.write_text(text)
readme=f'''# LeafShade01 — deeper branch shading and matching water

The distant tree crowns now have subtle shading between overlapping leaves. The lagoon's
static reflection matches the corrected foliage. This is progress toward the references;
the whole AAA environment remains active and unaccepted.

![Current packaged canopy](packaged-canopy_detail.png)

The final AO bake uses the existing projected branch geometry and a 0.075 sampling radius,
below the 0.09 gap between source atlas tiles. The first 0.12-radius version could sample a
neighbouring tile and was corrected before delivery. Its original recipe's gutter claim
was incorrect; the original source/output/build are retained as intermediate evidence.
The backface-normal trial was also rejected. Five saved backface materials are unassigned.

Four copied mature-tree far materials / 18 slots use source AO at 0.65 strength; near leaves,
small plants, original alpha/normal/roughness and all geometry/roots remain unchanged.
The refreshed static cube uses the same lagoon-only water logic; no per-frame capture.
All 584 actors / 1,162 plants and protected light and beach fields verified after save and fresh open.

![Current packaged lagoon](packaged-water_detail.png)

[Packaged beach](packaged-beach_to_water.png), [overhead](packaged-lagoon_overhead.png),
[preservation](preservation.json), [raw evidence](evidence-manifest.json),
[initial motion comparison](motion.json) and [corrected final motion](leaf-final-candidate-motion.webp).
The final sequence retains 38 frames with samples 3 / 24 / 37 inspected. The exports preserve exact source pixels
and intervals; see the manifest for individually inspected samples. Sparse captures are
not a full-rate shimmer/pop or stereo pass.

Map `{saved['map_sha256']}`; save PID {saved['save_pid']}, fresh PID {saved['pid']}. Native source/asset
hashes and rollback are in the versioned leaf-shade-v001 authoring directory.
{preservation['files_exact']} prior protected files exact; only map and two launcher selectors
declared changes. Seven unrelated edits preserved. The archive contains {len(evidence['entries'])}
raw evidence entries; {viewed} native/package images were actually viewed.

Both launchers select `{package['archive']}`. Full source/cook/archive verification passes
after runtime review; package receipt SHA `{package['package_sha256']}`.
Four packaged camera pairs / 600-frame CSVs and normal startup pass. GPU medians: {timing}.
Initial editor AO ABAB changes: -0.01135 / +0.00495ms at 824 draws; the corrected AO uses the same
shader operations. These are mono RTX 3070 diagnostics; VR 90Hz and flown arrival remain unverified.

The canopy still needs reference-led visual iteration. Beach/jetty close detail and faceted
barrel ends are next. Static reflection misses moving actors, parallax is approximate,
and a smooth distant arch-water strip remains. No final user/gameplay/headset acceptance.
'''
(A/'README.md').write_text(readme);(H/'in-progress.md').write_text('AAA-19 revision02 delivered. Read GAME-STATE and AUTHORING.md for the current state. Commit verification receipt belongs to gates/mcp/aaa19-leaf-shade-checkpoint. All owners closed; NI-AAA remains ACTIVE.\n');print(json.dumps(dict(updated=True,archive=package['archive'],timings=times,viewed=viewed)))
