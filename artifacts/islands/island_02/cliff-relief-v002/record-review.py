"""Record the actual matched captures reviewed, including the unsuccessful art result."""
from pathlib import Path
import json,hashlib,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-cliff-relief'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(BASE/'aaa03-relief2-check-1/result.json')['result']=='CLIFF_RELIEF_CHECK_PASS_UNSAVED'
rows=[]
for label,run,file in [
 ('before-inner','aaa03-relief-before-inner-1','inner_wall.png'),
 ('before-flank','aaa03-relief-before-flank-1','shore_flank.png'),
 ('before-wide','aaa03-relief-before-wide-1','whole_lagoon.png'),
 ('neutral-inner','aaa03-relief-neutral-inner-1','inner_wall.png'),
 ('neutral-flank','aaa03-relief-neutral-flank-1','shore_flank.png'),
 ('neutral-wide','aaa03-relief-neutral-wide-1','whole_lagoon.png'),
 ('before-detail','aaa03-relief2-before-detail-1','relief_detail.png'),
 ('after-detail','aaa03-relief2-after-detail-1','relief_detail.png'),
 ('after-flank','aaa03-relief2-after-flank-1','shore_flank.png'),
 ('after-wide','aaa03-relief2-after-wide-1','whole_lagoon.png')]:
    p=BASE/run/file;receipt=read(p.parent/'result.json');assert receipt['result']=='CAPTURE_REQUESTED'
    assert p.read_bytes()[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
    rows.append(dict(label=label,run=run,image=str(p),sha256=sha(p),viewed=True,camera=receipt['view_definition']))
    shutil.copy2(p,OUT/(label+'.png'))
for label in ('detail','flank','wide'):
    assert next(r for r in rows if r['label']=='before-'+label)['camera']==next(r for r in rows if r['label']=='after-'+label)['camera']
r=dict(decision='REVISE_NOT_RETAIN_TOO_ROUNDED',retained=False,full_AAA_complete=False,source_sha256=read(H/'manifest.json')['source_sha256'],images=rows,
    findings=[
      'Neutral views retain the thin geometric blades; the problem is not solely material shading. White neutral material clips some bright areas.',
      'V2 removes many triangular protrusions in sectors04/05. The pre-composition chart also avoids V1 folded geometry.',
      'Matched detail and flank views show excessively smooth, shallow forms. Broad planar ledges and overhang shadows in the references are missing.',
      'The wide view exposes an inconsistent transition to untouched rough sections; the two-section pilot is not a complete environment correction.',
      'Preserved join bands and the low-wall transition remain visible limitations. The approved shore and vegetation are unchanged.'
    ],next_action='Continue from original V35/c26 using the stable pre-composition chart. Prototype stronger projecting beds with planar faces and varied thickness. Inspect normals/crease treatment in an isolated close comparison; do not merely restore all old sharp flags. Keep untouched cap perimeters for the local pilot, then solve shared closure tessellation before seamless whole-wall propagation. Compare the same three native views before retention.',
    limits='Ten stills viewed; no moving, performance, gameplay or user visual approval. The V1 crossing check failed; V2 source/native checks pass within their stated finite scope.')
assert not (H/'visual-review.json').exists();(H/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n');(OUT/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')
(OUT/'README.md').write_text('''# Cliff relief study: revise, do not retain

The existing thin rock fragments remain visible with a neutral material. This confirms
a geometry problem. A two-section trial removes the blades but rounds and flattens the
wall too much, losing the projecting ledges in the references. V2 is not accepted into
the production scene. V35/c26 remains the canonical island.

| Saved V35 | V2 trial, rejected for insufficient rock relief |
|---|---|
| ![Close wall before](before-detail.png) | ![Softer trial wall](after-detail.png) |
| ![Flank before](before-flank.png) | ![Flank trial](after-flank.png) |
| ![Whole lagoon before](before-wide.png) | ![Only two sections changed](after-wide.png) |

These are actual Unreal screenshots at identical camera definitions, with unchanged
materials and lights. Water animation differs. All ten images in visual-review.json
were inspected. This is still-image evidence, not moving or headset approval.

## Diagnosis and source checks

![Neutral flank showing the same geometric blades](neutral-flank.png)

The white neutral material clips some sunlit detail; use it only to distinguish shape
from texture. All17 temporary rock bindings were restored exactly after diagnosis.

Source inspection found7,560 and6,590 sharp inner edges in sectors04/05. The first
trial preserved the822 approved plants but produced three finite triangle crossings,
including contacts with the curved cap. It was rejected before export or native import.

V2 deforms in the original angular chart and reapplies the retained island-composition
warp. Cap perimeters stay exact for this pilot. It changes31,407 vertices with maximum
movement1.82959m; both meshes stay closed with positive volume. The finite crossing
check finds no crossings (shared-vertex neighbours and coplanar containment excluded).
All9,269 shared positions,840 object poses and822 plant assets/placements remain exact.
All822 root-support checks pass. The other16 terrain meshes, arch, shoreline below3m
and height coordinates remain unchanged.

Native import verifies both mesh coordinates and topology. The preview passes48 source
contact traces, seven route sweeps,822 root checks, jetty checks and protected-home checks
(529 actors/1697 packages). Only two mesh references change in the complete observed
world. Six versioned native packages were created for the unbound study.

## Next art action

Keep the stable deformation chart, but build stronger projecting beds, flatter fracture
faces and irregular overhangs. Diagnose crease normals without restoring every obsolete
sharp edge. First compare the same close/flank/wide views; then solve curved shared caps
before applying the treatment continuously around the lagoon. Do not retain this
rounded trial just because its technical checks pass.

The [live state](../../../goals/GAME-STATE.md) records exact restoration and ownership.
`raw.zip` preserves controllers, receipts, executed helpers, logs and original images.
The public playable build is unchanged and the full NI-AAA goal remains active.
''',encoding='utf-8')
print(json.dumps({k:v for k,v in r.items() if k in ('decision','retained','full_AAA_complete','source_sha256')}))
