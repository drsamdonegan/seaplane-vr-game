from pathlib import Path
import json,hashlib
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
s=read(H/'production-manifest.json');assert not s['package_pending'];assert read(H/'launcher-selection.json')['result']=='CURRENT_INTEGRATED_BUILD_SELECTED';assert read(H/'preservation.json')['result']=='INTEGRATED_PRESERVATION_PASS';assert read(H/'runtime-motion-review.json')['result']=='PACKAGED_SHORE_MOTION_REVIEWED'
block='''**AAA145 - reviewed shoreline DELIVERED; NI-AAA ACTIVE.**
H145=artifacts/islands/island_02/shore-release-v001; read REVIEW.md.
PROGRESS: H144 qualified shoreline saved into production, exact625world verified
after save/reopen and fresh editor. Sourcebbca346d, new ShoreDistance3LODs,
matched water atlas, depth450 Beach/Volume materials and392stone Z shifts retained.
Mapcae475a6a22406ca873d0d556a062dd2e185a97454d3eb750df952c46cf1dae8;
24selected packages; BuiltData unchanged. Rollbackd4d8b1da and prior archive intact.
Native owners4060/23980 and runtime owners21304/1792 closed; no GPU owner left.
Buildnew-island-shore-release-2 PASS,0errors6warnings; full source/cook/archive
reverified,653required cooked dependencies, startup player/aircraft/ramp/rival pass.
Both launchers now select D:/SeaplaneVR-Builds/new-island-shore-release-2/archive/Windows.
Seven actual1600x900packaged views opened,600frames each. GPUmedian ms beach11.8436,
overhead10.6691,entrance9.8202,waterline10.156,offshore7.296,whole9.5074,home12.6582.
Waterline rawGPU119.6247/frame144.1361ms spike unexplained: no pacing/VR90Hz pass.
Packaged shore motion121camera steps,600CSVframes prove120actual poses;16screens
retained,000/040/080/120opened. Caustic patterns/reflections change; grading coherent
in sampled views. Middle shots have small profiler text. Not continuous played proof.
Shore transition contrast improved; bank contour still visible. Separate submerged
arch support edge NI-V56-BED-01 remains visible. No final user visual approval.
19unrelated/31external files exact; two selectors only intended external mutations.
First build attempt stopped before build on PowerShell5 API mismatch; retained,
retried unique run2 withpwsh7. No source/test exceptions or fake passes.
NEXT user review of this playable revision and remaining bounded art/performance
issues. Do not regenerate saved assets or repeat unchanged fingerprints/package
checks. Treat the bank contour and NI-V56-BED-01 separately; consult prior rejected
geometry trials before editing. Genuine played arrival/berth and stereo remain
unproven. Do not repeat AAA117 suspended PIE attempts without new evidence or
request the user's already-completed headset setup again. NI-AAA remains active.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA145');z=t.index('**AAA144',a);p.write_bytes((t[:a]+block+t[z:]).encode())
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_bytes(('# Resume NI-AAA\nRead CLAUDE.md, NEW-ISLAND-AAA-GOAL.md and GAME-STATE.\n\n'+block.rstrip()+'\n').encode())
review='''# AAA145 shoreline delivery

The already-reviewed H144 candidate is now saved and packaged. The exact625actor
world matches H144 after apply, save/reopen and a separate fresh editor load.
The active source is ShoreGrade01 bbca346d; active terrain is ShoreDistance_V1Trial
with3045530/1522764/761382triangles. Depth450 Beach/Volume instances and the matched
water atlas are assigned;392stone Z adjustments are retained. The18canopy groups,
home island, aircraft/controls, short rickety jetty, outer rocks and flowing cliff
caustics remain unchanged. No C++ or Blueprint graph edits were made.

The original map is JourneyBeforeShoreRelease.umap.rollback (d4d8b1da). New map
cae475a6 has24selected packages and unchanged BuiltData. The full source/cook/archive
audit passed;653direct/graph/collision/render dependencies are cooked. Both public
selectors use new-island-shore-release-2. Canopy-distance-1 remains available.

Seven packaged1600x900mono views were opened. The shelf colour is softer while the
deep lagoon remains blue/teal and shallow stones remain visible. This is not removal
of every underwater contour: the bank shoulder is still visible. The separate old
arch-support edge NI-V56-BED-01 is also visible. These limits remain explicit.
The packaged motion pass retained16frames;000/040/080/120 were opened. Reflections
and cliff-light patterns change across them, with coherent bank shape and jetty.
600CSVframes confirm120actual camera poses within0.01047cm of requested positions.
Middle motion screenshots retain small CsvProfiler text. This is sampled camera
motion, not continuous footage acceptance or a flown/boarded/headset journey.

Typical fixed-view GPU times remain close to previous matching separate runs;
see package-timing-comparison.json. A119.6247ms GPU/144.1361ms frame spike in the
waterline capture remains unexplained. No frame-pacing or VR90Hz pass is claimed.
Normal packaged startup includes one explorer, independent aircraft, lowered ramp
and24part airborne rival. Combat gameplay was not retested in this environment pass.

The first wrapper invocation used Windows PowerShell5 and stopped before any build
at IsPathFullyQualified. Its failure receipt is retained; the fresh run2 usedpwsh7.
Native build succeeded with0errors and6warnings: headless XR, MCP notice and4slow
cache reads. Both native editors and both runtime captures exited. All19unrelated
and31external files remain exact; both intended launcher changes are recorded.

NI-AAA remains active. The user's final visual review, genuine played arrival/berth
and stereo performance are still open. Continue from current evidence; do not repeat
completed shoreline generation/qualification or the unchanged suspended PIE loop.
'''
(H/'REVIEW.md').write_text(review,encoding='utf-8');print('GAME-STATE and resume prompt now describe delivered revision and exact remaining limits.')
