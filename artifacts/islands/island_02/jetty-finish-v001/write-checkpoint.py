"""Publish only completed delivery receipts into the durable goal handoff."""
from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
A=R/'docs/audits/new-island/2026-09-19-jetty-finish';run=R/'gates/journey-package/runtime-jetty-finish-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
saved=read(H/'saved-manifest.json');package=read(H/'package-reverified.json')
metrics=read(run/'metrics.json');evidence=read(A/'evidence-manifest.json');preservation=read(A/'preservation.json')
assert saved['result']=='JETTY_FINISH1_FRESH_EDITOR_VERIFIED'
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(run/'startup-contract.json')['result']=='PASS'
times={x['view']['name']:x['statistics']['GPUTime']['median'] for x in metrics['views']}
timing=', '.join(f'{k} {v:.4f}ms' for k,v in times.items())
viewed=sum(x['actual_viewed'] for x in evidence['images'])
block=f'''**Current AAA-20 / JettyFinish01, from verified 56c14197.**
NI-AAA ACTIVE; PROGRESS: curved barrel, rope and fender surfaces now shade smoothly.
[Native and packaged review](../audits/new-island/2026-09-19-jetty-finish/README.md).

The current floating jetty uses one new mesh in JettyFinish_V1Trial. Its 53,832 triangles
have identical positions and UVs to the original. Source positions, indices, UVs, roles
and object transforms are exact. Flat wood normals and planar end caps are retained;
imported curved normals match source within 0.31 degrees of packing precision. All six
material graphs and overrides are unchanged. Only the FloatingDeck mesh binding differs
in the 584-actor world observation; all 1,162 canopy instances and other recorded state
are preserved. Source: DriftwoodCove_JettyFinish.blend, SHA {saved['source_sha256']}.

Map SHA {saved['map_sha256']}; saved by PID {saved['save_pid']}, fresh-verified by PID
{saved['pid']}. BuiltData 148e438f... unchanged. Read jetty-finish-v001/AUTHORING.md,
saved-manifest.json, import-analysis.json and contact-resolution.json. Sixteen static
contacts and jetty pose/motion properties are preserved. Same-session original/candidate
physical probes match exactly. The initial None physical-material getter later resolved
to Engine DefaultPhysicalMaterial; only that proven alias is canonicalized, including
its serialized hit field. Save attempt 2 stopped before save because SetStaticMesh did
not dirty the map; explicit modification of the owned actor/component fixed this.

Six native stills and samples 3 / 24 / 43 from 46 moving-camera frames were inspected.
Camera/world restoration passed. The lossless animation retains original pixels and
timings. This is sparse mono evidence, not full-rate motion or physical bobbing proof.
Existing LeafShade foliage, beach and static lagoon reflection remain; no new cube bake.

Both launchers select **{package['archive']}**; the previous LeafShade archive is preserved.
Full source, cook and archive verification passes after the runtime review. Package SHA:
{package['package_sha256']}. Three packaged camera pairs with 600-frame CSVs and normal
explorer / aircraft / lowered-ramp startup pass. GPU medians: {timing}.
Measured at 1600 × 900, D3D11/SM5, RTX 3070, mono only; no headset claim.
{preservation['files_exact']} prior protected files exact; three declared changes are the map and
two launcher selectors. Seven unrelated edits preserved. All authoring/game owners and
listeners closed. Evidence retains {len(evidence['entries'])} raw entries, {len(evidence['images'])}
native/package images, of which {viewed} were actually inspected. No C++ or Blueprint changes.
Played arrival, full-rate motion, headset and final user visual acceptance remain open.

'''
next_action='''**Exact next action:** refine the beach's sand-to-pebble transition. Current native
views show isolated grey pebble clusters against uniform sand. Read jetty-finish-v001/
next-art-notes.md, inspect current ground-dressing HISM positions/materials and the current
ShoreFinish Blender source, then compare a source-authored revision with warmer limestone
variation, varied pebble sizes and less obvious patch boundaries. The historical scatter
recipe used older terrain; do not blindly rerun it. Keep the central walking route,
camp area, taxi space, beach grading, accepted cliffs and jetty dimensions/motion clear.
Preserve LeafShade source AO, canopy placements / roots, near geometry and CrownLOD.
The jetty flat-panel defect is resolved; do not repeat a general normal pass. Fine barrel
paint relief, canopy readability and the smooth arch-water strip remain later concerns.
Refresh the static lagoon cube after a substantive retained beach/scene appearance change.
Then demonstrate ordinary takeoff, flight, offshore landing, arch taxi and jetty arrival
in the current package. Final headset performance and user visual acceptance remain open.

'''
for name,end in [('GAME-STATE.md','**Parent AAA-10'),('NEW-ISLAND-PROMPT.md','Follow AAA-01')]:
    p=R/'docs/goals'/name;text=p.read_text();assert '**Current AAA-20 /' not in text
    if '**AAA-20 work in progress' in text:
        a=text.index('**AAA-20 work in progress');b=text.index('**Current AAA-19 /',a);text=text[:a]+text[b:]
    marker='**Current AAA-19 /';assert text.count(marker)==1
    text=text.replace(marker,'**Previous AAA-19 /',1);pos=text.index('**Previous AAA-19 /')
    text=text[:pos]+(block if name=='GAME-STATE.md' else block.replace('../audits/','docs/audits/'))+text[pos:]
    # Make the previous checkpoint's launcher statement explicitly historical.
    text=text.replace('Both launchers select **D:\\SeaplaneVR-Builds\\new-island-leaf-shade-2\\archive\\Windows**','Former AAA-19 launcher selection: **D:\\SeaplaneVR-Builds\\new-island-leaf-shade-2\\archive\\Windows**')
    a=text.index('**Exact next action:**');b=text.index(end,a);text=text[:a]+next_action+text[b:]
    p.write_text(text)
readme=f'''# JettyFinish01 — smoother barrel and rope surfaces

The barrel sides, bands, lashings and fenders now have rounded shading. The existing wood
texture, flat end caps, dimensions and docking layout are preserved.

![Current packaged jetty](packaged-jetty_close.png)

[Before](baseline-close-1-jetty_close.png), [current deck](packaged-jetty_deck.png),
[beach](packaged-beach_to_water.png), [moving side pass](jetty-candidate-motion.webp).

Source and native checks cover every triangle corner and UV: geometry differences are
zero across 53,832 triangles. Wood normals are exact; curved normals match the source
within 0.31 degrees of packing precision. All material graphs remain unchanged. Sixteen
static contacts, jetty anchor, shore-link endpoint and motion properties are preserved.
Original and candidate contact probes match in the same session. The trace's lazy default
physics-material resolution is documented in contact-resolution.json; no physical override
changed. This is a surface revision, with no added triangles or new shader operations.

Native save and a fresh editor verification pass. Map SHA `{saved['map_sha256']}`.
Both launchers select `{package['archive']}`. Full source/cook/archive verification passes;
package receipt SHA `{package['package_sha256']}`. Three packaged camera pairs, three
600-frame CSVs and normal startup pass. GPU medians: {timing}. These are mono RTX 3070
measurements, not headset performance or a flown arrival.

The moving review retains 46 original native frames and their timing; samples 3, 24 and
43 were inspected. It is sparse camera evidence, not a full-rate flicker/bobbing pass.
The [evidence manifest](evidence-manifest.json) lists {len(evidence['entries'])} raw entries and
{viewed} inspected images. [Preservation](preservation.json) verifies {preservation['files_exact']}
prior files unchanged, with only the map and two launcher selectors changing. The previous
playable archive and all seven unrelated working edits are preserved.

NI-AAA remains active. The next art pass addresses the beach's isolated grey pebble clusters
and uniform sand transition. Fine paint relief, the existing arch-water strip, full-rate
motion, played arrival, headset performance and final user visual approval remain open.
The existing static lagoon reflection is retained until a substantive scene refresh.
'''
(A/'README.md').write_text(readme)
(H/'in-progress.md').write_text('AAA-20 delivered. Read GAME-STATE and AUTHORING.md. All owners closed; NI-AAA active. Commit verification receipt: gates/mcp/aaa20-jetty-finish-checkpoint/checkpoint-head-verified.json.\n')
print(json.dumps(dict(updated=True,archive=package['archive'],timings=times,viewed=viewed)))
