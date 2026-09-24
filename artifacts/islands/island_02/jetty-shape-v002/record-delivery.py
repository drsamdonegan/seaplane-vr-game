from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3];A=R/'docs/audits/new-island/2026-09-20-rickety-jetty'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert read(H/'launcher-selection.json')['result']=='CURRENT_REVIEW_BUILD_SELECTED'
assert read(H/'preservation.json')['result']=='JETTY_SHAPE_PRESERVATION_PASS'
package=read(H/'package-reverified.json');metrics=read(R/'gates/journey-package/runtime-rickety-jetty-review-1/metrics.json');evidence=read(A/'evidence-manifest.json')
times='; '.join(x['view']['name']+' '+str(round(x['statistics']['GPUTime']['median'],4))+' ms' for x in metrics['views'])
block=f'''**Delivered AAA54 / NI-D10 — half-length rickety jetty; retained AAA53 surface work included.**
User requested much more haphazard/broken wooden boards and about half the length.
Nominal overall37m→18.5m; deck26→13m/link11→5.5m.82jagged split/uneven boards,
12full-size barrels,8fenders; same fixed world shore hinge. Anchor island-local[0,225,0].
[Review/evidence](../audits/new-island/2026-09-20-rickety-jetty/README.md).
Read jetty-shape-v002/AUTHORING.md. Source1/native1,30,736triangles/UVs exact;
source6cdd6166cd707cb97e63b621221bd9574bbafdbfdab4eb1d8602fd7ef897f8e8.
Native4844/fresh13644 verified and closed.64static contacts and13.0056s/64sample actual
PIE floating motion passed;4.99794cm bob range, shore endpoints synchronized.
264protected/31external exact; only jetty transforms/2mesh references changed fromAAA53.
AAA53 wood/barrel materials retained, including scanned roughness and corrected normal basis.
Map9e17b375e9a8bb47fac76df86b4db3fc4cbafb8c570a6a5d74cab9d15c27b583.
BuiltData148e438f... unchanged. Home/cliffs/trees/beach/water/combat preserved; noC++/BPchange.
Both launchers select **D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows**.
Package SHA{package['package_sha256']}; source/cook/archive/startup verified.
Packaged600frame mono views: {times}.
{len(evidence['entries'])}raw records /{len(evidence['viewed_images'])}actually viewed images retained, including AAA53 rejected material attempts.
No played character walk, seaplane berth, headset or final user/AAA approval. NI-AAA ACTIVE.
Scoped proof: gates/mcp/aaa54-jetty-shape-checkpoint/checkpoint-head-verified.json.

**Next:** Retain the user's shorter/rickety jetty. Progress small-camp cloth and ground contact
from fresh native camp views; inspect existing geometry/materials first and version bounded changes.
Then continue coherent water/vegetation/shore review and final played/user review. Preserve the
accepted cliffs, compact arch, current source/native jetty motion and unrelated combat work.

'''
state=R/'docs/goals/GAME-STATE.md';t=state.read_text();a=t.index('**AAA54 in progress');z=t.index('**Delivered AAA52',a);t=t[:a]+block+t[z:];t=t.replace('Priority: NI-AAA; AAA52 softer leaf surfaces delivered; NI-AAA active.','Priority: NI-AAA; AAA54 shorter rickety jetty delivered; NI-AAA active.');state.write_text(t)
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and the top NEW-ISLAND block in GAME-STATE.\n\n'+block+'Use official Blender MCP/serial Unreal MCP, one GPU owner. Fresh inventory before launch. Preserve unrelated dirty work. Do not mark the full goal complete.\n')
with (H/'AUTHORING.md').open('a') as f:f.write('\n## Delivered\n'+block)
text=f'''# Shorter, rickety barrel jetty — AAA54 with AAA53 materials

Implemented the user's NI-D10 request: the jetty reaches roughly half as far from shore,
with genuinely cut and tilted plank geometry. The nominal span is37m→18.5m. Full-size
barrels remain; their count drops24→12. The fixed beach hinge remains in place.

![Packaged jetty](runtime-rickety-jetty-review-1-jetty_shore.png)

The82boards have staggered ends, edge splits, chipped silhouettes, independent shear and
small height differences. Source centreline samples across a90cm corridor found gaps no
larger than6cm; these are source surface measurements, not a played walking test.

Saved/reopened Blender source: `DriftwoodCove_RicketyJetty02.blend`, SHA6cdd6166cd707cb97e63b621221bd9574bbafdbfdab4eb1d8602fd7ef897f8e8.
Two native imports total30,736triangles, exact source positions/UVs, maxnormal delta.307°.
64static collision rays maxerror.0000276cm; near-shore barrel clearance163.8cm.
Actual PIE13.0056s/64samples:4.99794cm floating range, water valid, shore endpoints and
64contacts/sample synchronized. Fresh editor13644 reproduced the saved state.
264protected files and31unrelated/combat files remain exact. All other592actors unchanged.

AAA53 added scanned wood roughness and chipped/rusted barrel surfaces. Rusty Metal02 by
Rob Tuytel is CC0: https://polyhaven.com/a/rusty_metal_02 and https://polyhaven.com/license.
Surface01 barrels were rejected for excessive orange corrosion; Surface02 for a horizontal
normal-basis band; Surface03 retains the original paint palette and fixes that basis.
Geometry uses the accepted smooth barrel/rope normals. AAA53 had no separate package;
its retained materials ship in this combined build. See jetty-surface-v001/AUTHORING.md.

Both launchers now select D:/SeaplaneVR-Builds/new-island-rickety-jetty-2/archive/Windows.
Package SHA{package['package_sha256']}; full current source/cook/archive and player/aircraft/
gangway/rival startup verified. Three actual packaged views inspected;600frames/view:
{times}. These are1600x900mono timings, not stereo or90Hz acceptance.

Native deck/shore/fresh shore and3of36moving frames were viewed. PriorAAA53 images and
rejected attempts retained. Evidence manifest lists{len(evidence['entries'])}raw files and
{len(evidence['viewed_images'])}actually viewed images with hashes. Overview1's queued shot
was superseded before writing and is not claimed. Package1 failed at pre-launch shell setup;
package2 succeeded using PowerShell7. See AUTHORING for all operational retries.

No actual character walk, seaplane arrival/berth or headset run is claimed here.
NI-AAA remains active; camp cloth, integrated water/vegetation/shore and user review remain.
'''
(A/'README.md').write_text(text)
(R/'docs/audits/new-island/2026-09-20-jetty-surface/README.md').write_text('# AAA53 jetty surfaces\n\nRetained woodSurface01 and barrelSurface03; saved/reopened before NI-D10 changed jetty geometry. Delivered with AAA54. See [combined review and all raw evidence](../2026-09-20-rickety-jetty/README.md) and artifacts/islands/island_02/jetty-surface-v001/AUTHORING.md.\n')
print(times)
