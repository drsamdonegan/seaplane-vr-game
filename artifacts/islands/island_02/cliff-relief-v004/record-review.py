"""Archive nine actual native views and the controlled normal/sampling evidence."""
from pathlib import Path
import json,hashlib,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-cliff-beds'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
normal=read(BASE/'aaa03-relief4-compare-normals-1/result.json')
assert normal['result']=='NATIVE_NORMAL_CONTROL_VERIFIED'
for v in (3,4):assert read(BASE/f'aaa03-relief{v}-check-1/result.json')['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
images=[]
for label,version,stage in [('baseline',3,'before'),('creased',3,'after'),('smooth',4,'after')]:
    for view,file in [('detail','relief_detail.png'),('flank','shore_flank.png'),('wide','whole_lagoon.png')]:
        run=f'aaa03-relief{version}-{stage}-{view}-1';path=BASE/run/file
        receipt=read(path.parent/'result.json');assert receipt['result']=='CAPTURE_REQUESTED'
        assert path.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        image=dict(label=label+'-'+view,run=run,sha256=sha(path),camera=receipt['view_definition'],viewed=True)
        images.append(image);shutil.copy2(path,OUT/(image['label']+'.png'))
for view in ('detail','flank','wide'):
    cameras=[x['camera'] for x in images if x['label'].endswith('-'+view)];assert all(x==cameras[0] for x in cameras)
sampling=read(H/'sampling-diagnosis.json')
assert max(r['maximum_control_error_m'] for r in sampling['records'])<.00003
findings=[
    'V3 creates stronger horizontal ledges and deeper shadow bands than V2, visible in the whole lagoon. This is a better depth direction but remains a two-section study.',
    'The creased V3 close view has serrated triangular marks below ledges, broad rectangular faces and unresolved section/low-wall transition bands.',
    'V4 retains bit-exact V3 native oriented geometry and UVs, changing 27299 corner normals in rock sections only. The softer image therefore isolates interpolation effects.',
    'V4 reduces hard triangular shading, but rounds the ledges and retains uneven scalloped edges. Neither normal policy alone yields the reference fractured limestone.',
    'The current triangulation under-resolves parts of the prescribed relief. 488 inspected edges deviate over 25 cm at the midpoint; maximum 0.62841 m. The numerical evaluator reproduces all31409 changed vertices within7.85 micrometres.',
    'All approved vegetation, shore, arch, jetty and home remain unchanged. No wider-wall propagation or production retention is justified yet.'
]
next_action=('Continue AAA-03 from original V35/c26 with V3 bedding as a depth study. Prototype conforming adaptive edge refinement or bedding-aligned tessellation on the same two sections, driven by the saved midpoint-error diagnostics; retain finite ledge thickness and planar fracture faces. Keep all unchanged cap perimeters and original plants/shore exact. Verify manifoldness, winding, UV continuity, finite intersections and source/native contacts after topology changes, then compare the same detail/flank/wide views and measure any retained cost. Do not repeat the V2/V3/V4 smoothing-parameter loop. Solve curved shared closures before seamless whole-wall propagation.')
r=dict(decision='REVISE_TO_RESOLVE_LEDGE_TESSELLATION',retained=False,full_AAA_complete=False,
    v3_source_sha256=read(H.with_name('cliff-relief-v003')/'manifest.json')['source_sha256'],
    v4_source_sha256=read(H/'manifest.json')['source_sha256'],images=images,findings=findings,
    normal_control=normal,sampling=sampling,next_action=next_action,
    limits='Nine matched native stills viewed. Numerical midpoint diagnostic is not a complete error bound. Finite crossing checks exclude shared-neighbour and coplanar containment cases. No moving, performance, gameplay, package or user visual acceptance.')
assert not (OUT/'visual-review.json').exists()
for path in (H/'visual-review.json',H.with_name('cliff-relief-v003')/'visual-review.json',OUT/'visual-review.json'):
    path.write_text(json.dumps(r,indent=2)+'\n')
(OUT/'README.md').write_text('''# Cliff beds: stronger depth, unresolved edge tessellation

Two new trials preserve the full approved island scene. V3 gives the wall deeper,
more readable limestone beds, but sharp triangular teeth remain along the ledges.
V4 uses the exact same geometry with smooth revised interior normals. It softens the
teeth while rounding the stone, so it is not a complete correction. Neither trial is
retained in the production map. Canonical terrain V35 and canopy c26 remain unchanged.

| Canonical V35 | V3: deeper beds, selective creases | V4: same shape, smooth interior |
|---|---|---|
| ![Before](baseline-detail.png) | ![Creased](creased-detail.png) | ![Smooth](smooth-detail.png) |
| ![Before flank](baseline-flank.png) | ![Creased flank](creased-flank.png) | ![Smooth flank](smooth-flank.png) |
| ![Before wide](baseline-wide.png) | ![Creased wide](creased-wide.png) | ![Smooth wide](smooth-wide.png) |

These are nine actual Unreal captures, all inspected. Camera definitions, scene
materials and lights are unchanged; water animation differs. References re-viewed:
compact photo 6 and original photo 2. Their fractured ledges and irregular planar
faces remain the target, rather than either smooth plaster or serrated shelves.

## What the controlled comparison establishes

The imported V3 and V4 meshes have identical oriented positions, triangle counts and
material UVs. Exactly 27,299 triangle-corner normals change, all in rock sections.
V4 therefore isolates a shading change on the same physical shape. Smooth shading
reduces the hard teeth but does not produce the desired weathered fracture edges.

A read-only diagnostic compares linear edge midpoints with the prescribed relief
field. Of 93,209 revised inner edges, 4,569 deviate over 10 cm and 488 over 25 cm;
the maximum is 0.62841 m. The same evaluator reproduces all 31,409 authored changed
vertices within 7.85 micrometres. This identifies under-resolved relief between
vertices, not a global error bound or a claim that tessellation explains every defect.

## Checks and preservation

Both complete 840-object sources saved and reopened through Blender MCP. Each changes
only sectors 04/05, with 31,409 moved vertices and maximum displacement 2.53550 m.
All 822 plants, 840 poses, 9,269 shared positions, every Z coordinate and terrain
below 3 m remain exact. Both meshes stay closed with positive volume; finite crossing
checks report none. Roots pass. V4 positions/topology/material roles equal V3 exactly.

Each native preview passes source/native geometry checks, 48 source contact traces,
seven route sweeps, all 822 root checks, jetty checks and protected-home checks
(529 actors / 1,697 packages). Each world differs only by its two mesh references.
Six unbound packages per trial are retained for reproducibility. Full canonical
world/map restoration and clean editor shutdown are required by checkpoint.py.

No motion, performance, full journey, headset, playable-package or user acceptance
is claimed for these trials. The wider environment remains unfinished.

## Next art action

'''+next_action+'\n')
print(json.dumps(dict(decision=r['decision'],viewed_images=len(images),normal_corners_changed=sum(x['changed_corner_normals'] for x in normal['meshes']),retained=False)))
