"""Persist the actual native comparisons reviewed before canonical retention."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
DATA=Path('D:/SeaplaneVR-Authoring/new-island');OUT=ROOT/'docs/audits/new-island/2026-09-16-lagoon-shape-depth'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    assert not p.exists(),p
    p.write_text(json.dumps(v,indent=2)+'\n')
rows=[]
for stage,view,n,file,finding in [
 ('old','flank',1,'shore_flank.png','Initial texture streaming is coarse; use old flank2 for the matched comparison.'),
 ('old','wide',1,'whole_lagoon.png','Qualified shape with baseline atlas: broad pale shore and regular far wall remain.'),
 ('old','aerial',1,'whole_island.png','Qualified asymmetric outline and fuller approved crowns with baseline water.'),
 ('old','home',1,'home_water.png','Initial home textures unresolved; use warmed old home2.'),
 ('old','flank',2,'shore_flank.png','Resolved textures establish the fair matched flank baseline.'),
 ('new','flank',1,'shore_flank.png','Subtle depth/colour change; no new visible seam. Pale cliff-foot band remains.'),
 ('new','wide',1,'whole_lagoon.png','Similar balanced turquoise/teal. No new visible optical boundary; broad pale shore remains.'),
 ('new','aerial',1,'whole_island.png','Approved shape/canopy maintained. Matching physical depth, not a dramatic art change.'),
 ('new','home',1,'home_water.png','Resolved home view has consistent depth colour and reflection read.'),
 ('old','home',2,'home_water.png','Warmed baseline matches the new home view in water read, plane and resolved foliage. No observed regression.')]:
    run=f'aaa04-shape-depth-{stage}-{view}-{n}';p=DATA/'art-native'/run/file
    assert p.exists() and read(p.parent/'result.json')['result']=='CAPTURE_REQUESTED'
    dest=f'{stage}-{view}-{n}.png';shutil.copy2(p,OUT/dest)
    rows.append(dict(run=run,path=str(p),audit=dest,sha256=sha(p),viewed=True,finding=finding))
assert read(DATA/'art-native/aaa04-shape-depth-old-restore-1/result.json')['result']=='LAGOON_SHAPE_DEPTH_OLD_BINDING_RESTORED'
assert read(DATA/'art-native/aaa04-shape-depth-geometry-restore-1/result.json')['result']=='LAGOON_SHAPE_EXACT_WORLD_RESTORED'
assert read(DATA/'native/aaa04-shape-depth-editor-close-1/result.json')['result']=='CLEAN_EDITOR_CLOSE_REQUESTED'
closed=read(ROOT/'gates/mcp/aaa04-shape-depth-native-1/closed-readback.json');assert not closed['owners'] and not closed['listeners']
world=DATA/'art-native/aaa04-shape-depth-check-1/world.json.gz'
write(HERE/'visual-review.json',dict(decision='QUALIFIED_MATCHING_DEPTH_FOR_CANONICAL_INTEGRATION',images=rows,
 qualified_world=str(world),qualified_world_sha256=sha(world),
 source_sha256='971b0f2b849881e7445f0485278fb85164a300ea7d0b2946957dbe460bcdbe7e',
 prepared_sha256=sha(HERE/'prepared.json'),full_AAA_complete=False,retained=False,
 finding='Matching atlas is visually consistent with qualified shape and preserves the home-water read. Improvement is physical/optical coherence; the pale cliff-foot band, broad beach and repetitive far-wall detail remain open art work. Exact single-texture graph substitution, full-world normalization, roots, routes, jetty and home proofs accompany these actual views.',
 next_action='Retain the qualified terrain as V34, exact complete canopy as c25 and matching depth together, then save/reopen native scene.'))
(OUT/'README.md').write_text('''# Qualified lagoon depth integration

Ten actual native views compare the qualified asymmetric lagoon and fuller tree crowns
with the old and regenerated depth atlas. Matching flank, wide, aerial and warmed home
views show no new visible water defect. The colour change is subtle; the pale cliff-foot
band, broad beach and regular far wall remain unfinished art work.

Only the embedded bathymetry texture changes in a private copy of the existing water
graph. Shader settings, instance parameters and texture settings remain exact. Native
checks cover all822roots,7routes,jetty contacts and the preserved home scene.

The first flank/home images include initial texture streaming and remain archived. The
second old flank/home images supply the resolved comparisons. Both materials restore
correctly; then the complete canonical V33/c24 world is restored. Unreal15268 closes
normally with a native close receipt before the expected client HTTP disconnect.

Qualified for joint V34/c25 retention. This is not final AAA approval or package evidence.

![Matching lagoon depth](new-aerial-1.png)
![Matching home water](new-home-1.png)
![Warmed home baseline](old-home-2.png)
''')
state=ROOT/'docs/goals/GAME-STATE.md';s=state.read_text();start=s.index('**Current continuation /');end=s.index('**Previous continuation /',start)
s=s[:start]+'''**Current continuation / matching depth qualified; canonical retention underway.**
Ten actual native views qualify the matching atlas for the approved asymmetric lagoon
and fuller canopy. Water changes are subtle; no new visible defect in matched flank,
wide,aerial or warmed home views. Initial streamed flank/home retained with resolved
recaptures. Pale cliff-foot band,broad beach and regular far wall remain open art work.
LagoonShapeDepth_V1 has3explicitly saved packages; exact one-texture graph substitution
and unchanged settings/parameters. SHAPE2 and depth CHECK PASS:14mesh/703pose changes,
822roots,378contacts,7routes,16jettycontacts,529homeactors/1697homepackages.
Qualified combined world: art-native/aaa04-shape-depth-check-1/world.json.gz.
OLD then SHAPE2_RESTORE restore exact canonical V33/c24 world/map8d20a618...;
Unreal15268 closes normally(native receipt before expected HTTP disconnect). Fresh owners
and8000/9876listeners empty. No pending preview. Canonical source/selectors/map unchanged.
Next: preserve exact qualified shape source as terrainV34 and complete canopyc25, with
matching depth, then serial native import/qualified-shading check/apply/save/reopen.
Source/controller folders massing-v034,canopy-v025,aaa02-shape-retention-source-1 and
aaa02-shape-retention-native-1 created onD; production selectors remain V33/c24 until verified.
[Matching depth review](../audits/new-island/2026-09-16-lagoon-shape-depth/README.md).
Full NI-AAA stays active; no moving/performance/package/headset completion claim.

'''+s[end:];state.write_text(s)
print('MATCHING_DEPTH_QUALIFIED_AND_RESTORE_RECORDED')
