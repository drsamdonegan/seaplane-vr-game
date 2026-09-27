from pathlib import Path
import json
H=Path(__file__).parent;R=H.parents[3]
proof=json.loads((H/'survey-analysis.json').read_text());assert proof['result']=='EDITOR_AND_PIE_PLANT_DATA_MATCH'
p=R/'docs/goals/GAME-STATE.md';s=p.read_text(encoding='utf-8');a=s.index('**AAA219 ACTIVE');b=s.index('**AAA218 DELIVERED',a)
block='''**AAA219 DIAGNOSIS — home-bank plant visibility; audio owns native slot.**
Previous goal turn PROGRESS: H218 delivered and committed a9efb7d23.
H219=artifacts/islands/island_02/home-bank-plants-v001 (D-backed).
Fresh editor and in-editor simulation inspected the three HomeArt_Canopy small-tree
groups (12 plants). All poses/counts/bounds agree exactly; 72 spatial queries pass,
maximum editor bounds error below 0.001cm. Cull distances 140–220m; PIE density and
view-distance scales 1. Cooked instance/render data is not yet qualified.
Five shaded bank trees appear in the editor but not the prior packaged shore view.
Do not add duplicates. Original photo 2 reinspected; sparse coherent ledge growth
is the target. Two fresh native views captured, shore-wide personally reviewed.
Editor22332 CLOSED0 with read-only close receipt. Map hash unchanged from H218;
no asset/scene edits or flight tests. Serial MCP transport ended during normal QUIT.
Audio task's build-engine-audio-worn-1 is independently active; live process/log
evidence in audio-slot-observation.json. Keep all native owners closed until its
ENGINE-AUDIO-REVIEW block releases the slot. Preserve all its source/config/assets.
Temporary BANK_PLANTS1 dispatcher retained at its request until release; exact
rollback is dispatcher-before.py. Do not rerun setup.py or restore dispatcher yet.
Next: after audio release, inspect live owners and run launch-runtime-controls.ps1:
four unsaved packaged comparisons (baseline/occlusion/LOD/rebuilt foliage). Review
actual images before choosing a fix. H219/README.md owns the exact continuation.
Upper-bank contour/wall transition work remains in H218/NEXT-ART.md. H218 remains
the environment delivery; preserve any newer audio launcher selection. NI-AAA open.

'''
p.write_text(s[:a]+block+s[b:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';s=p.read_text(encoding='utf-8');ix=s.index('H218 home-low-shore-v001')
front='''H219 home-bank-plants-v001 is an unfinished plant-visibility diagnosis. Read its
README.md and the top GAME-STATE. Native editor 22332 closed normally; 12 plants
retain exact editor/PIE data and bounds. Cooked render behavior remains unresolved.
Audio owns the native slot until ENGINE-AUDIO-REVIEW releases it; no editor,
Blender, package or scenery runtime launches before then. Do not restore the
temporary dispatcher during its build. Four packaged controls are prepared but
unrun. No art/asset changes or flight tests in H219 yet. Do not rerun setup.py.

'''
assert 'H219 home-bank-plants-v001' not in s;p.write_text(s[:ix]+front+s[ix:],encoding='utf-8')
print('H219 evidence, closed owner and exact next action persisted.')
