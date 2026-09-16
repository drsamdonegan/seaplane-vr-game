"""Preserve actual native V5/V6 comparisons and the decision after visual review."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-weathered-bedding'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
images=[]
for version in (5,6):
    assert read(BASE/f'aaa03-relief{version}-check-1/result.json')['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
    for stage in ('before','after'):
        for view,file in [('detail','relief_detail.png'),('flank','shore_flank.png'),('wide','whole_lagoon.png')]:
            run=f'aaa03-relief{version}-{stage}-{view}-1';path=BASE/run/file;receipt=read(path.parent/'result.json')
            assert receipt['result']=='CAPTURE_REQUESTED' and path.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
            label=f'v{version}-{stage}-{view}';images.append(dict(label=label,run=run,sha256=sha(path),camera=receipt['view_definition'],viewed=True))
            shutil.copy2(path,OUT/(label+'.png'))
for view in ('detail','flank','wide'):
    cameras=[x['camera'] for x in images if x['label'].endswith('-'+view)];assert all(x==cameras[0] for x in cameras)
sources={}
for version in (5,6):
    folder=H.with_name(f'cliff-relief-v{version:03d}');m=read(folder/'manifest.json');assert sha(Path(m['source']))==m['source_sha256']
    sources[str(version)]=dict(sha256=m['source_sha256'],triangles=sum(x['triangles'] for x in m['records']),added_vertices=sum(x['added_vertices'] for x in m['records']),
        final_maximum_sample_error_m=max(x['refinement'][-1]['maximum_sample_error_m'] for x in m['records']))
findings=[
    'V5 preserves V3 coarse positions and depth field but refines under-resolved edges. Compared with the prior V3 close view, most conspicuous triangular teeth disappear. Adaptive refinement is a useful method, not an accepted final surface.',
    'With the teeth reduced, V5 exposes long rectangular slab fronts and equally legible dark horizontal/vertical gaps. The detail and wide views read as large masonry rather than weathered limestone.',
    'V6 varies bed thickness and fragment length, bends shared bedding at three scales, leans/wanders joints and chips edges while keeping planar fronts. The actual detail view is less ruler-straight than V5.',
    'V6 still divides the wall into a dense, highly legible stack of blocks. Its bent rows read as corrugated/staggered courses, and the wide view makes this pattern conspicuous. Edge noise alone does not fix the field model.',
    'The untouched low-wall transition and section-boundary fades remain visible. Neither trial has seamless whole-wall continuity. Texture relief/material colour were deliberately unchanged and still need wider integration.',
    'All 822 approved replacement plants, all840 poses, arch, shore, jetty and protected home remain unchanged. No cost/motion qualification or production retention is justified for either pattern yet.'
]
next_action=('Continue AAA-03 from canonical V35/c26 with the proven stable chart and conforming refinement. Replace the field made from a minimum of rectangular slab cells; do not run another normal-smoothing or cell-noise parameter variation. Prototype a few larger fractured rock masses with discontinuous bedding and selective joints, leaving connected rock between ledges rather than making every course a full-width dark groove. Compare the same native close/flank/wide views to compact reference6 and original2 before wider propagation. Preserve exact plants, cap perimeters and low shore during this pilot; verify closed winding/UV continuity/finite intersections/roots and exported native contacts. Once a surface is visually worth retaining, measure the added geometry cost and inspect motion, then solve curved shared closures and eliminate the boundary fades before whole-wall rollout.')
r=dict(decision='REVISE_RECTANGULAR_CELL_FIELD',retained=False,full_AAA_complete=False,sources=sources,images=images,findings=findings,next_action=next_action,
    limits='Twelve actual matched mono native stills viewed, plus priorV3 detail and compactreference6. Water animation differs; cameras/materials/lights are fixed. Quarter/mid/three-quarter edge errors are sampled diagnostics, not global error bounds or a2cm pass. Finite crossing checks exclude shared-neighbour and coplanar containment cases. No moving/performance/gameplay/headset/package/user-visual acceptance for these trials.')
assert not (OUT/'visual-review.json').exists()
for path in (H/'visual-review.json',H.with_name('cliff-relief-v005')/'visual-review.json',OUT/'visual-review.json'):path.write_text(json.dumps(r,indent=2)+'\n')
(OUT/'README.md').write_text('''# Resolved ledge edges, unresolved masonry pattern

V5 demonstrates that conforming mesh refinement removes most of the prominent
triangular teeth in the previous ledges. V6 then makes those ledges less straight
and uniform. Both still read as stacked masonry, so neither is retained in the
production map. Canonical V35 terrain and the complete c26 approved canopy remain.

| Canonical V35 (fresh V6 baseline) | V5 adaptive edges | V6 weathered bedding |
|---|---|---|
| ![Before](v6-before-detail.png) | ![V5](v5-after-detail.png) | ![V6](v6-after-detail.png) |
| ![Before flank](v6-before-flank.png) | ![V5 flank](v5-after-flank.png) | ![V6 flank](v6-after-flank.png) |
| ![Before wide](v6-before-wide.png) | ![V5 wide](v5-after-wide.png) | ![V6 wide](v6-after-wide.png) |

All twelve captures, including each trial's own three fresh baseline images, were
inspected. The camera definitions match exactly; materials and lighting are fixed.
Water animation varies. Compact reference photo6 and the prior V3 close view were
also inspected. Saved camera definitions and hashes are in visual-review.json.

## What changed and what it establishes

V5 uses the exact original V3 vertices, relief field and 42-degree crease rule. It
adds 61,799 vertices /123,598 triangles through conforming edge bisection. Sampled
edge error falls from a maximum0.62841m to0.08397m. Better edges reveal the long,
rectangular slab pattern as the next dominant defect. This was hidden by jagged
sampling in the earlier mesh; changing normals alone did not resolve it.

V6 retains that refinement method while varying layer thickness, fragment length,
bedding, joints and edge chips. It adds110,412vertices /220,824triangles, for356,536
triangles across the two meshes. Final maximum sampled error is0.088946m. The field
is still assembled from rectangular slab cells; the visible block grid persists
even with uneven boundaries. A different geological structure is needed, rather
than another noise-amplitude or normal-smoothing pass.

The threshold used to select edge splits was2cm, with three bounded rounds and an
80,000-added-vertex cap per mesh. Some final samples exceed2cm; neither trial passes
a2cm global accuracy bound. The extra triangles are not performance-qualified.

## Checks and preserved scene

Both complete840-object Blender sources saved and reopened. Only sectors04/05
change. All822approved plants, all840poses,9269shared-position comparisons, cap
perimeters, originalZ and low shore remain exact. Both solids have consistent
winding and positive volume. UV interpolation introduces no new seam locations;
existing seam edges subdivide. Root checks pass. Finite crossing checks detect no
nonadjacent intersections, with the exclusions recorded in their reports.

Each Unreal trial passes exact source/native geometry and role checks,47source
contact rays,7route sweeps,822plant roots,jetty and protected home checks
(529actors/1697packages). Only two mesh references differ in each preview. Six
saved but unbound trial packages per version are kept for reproduction. Archive
checkpoint requires full world/map restoration, unchanged previous package bytes
and clean editor shutdown. No new playable package is produced.

## Next action

'''+next_action+'\n\nFull NI-AAA remains active. These checks do not constitute final art, moving, gameplay, performance, headset or user acceptance.\n')
print(json.dumps(dict(decision=r['decision'],actual_viewed_images=len(images),sources=sources,retained=False)))
