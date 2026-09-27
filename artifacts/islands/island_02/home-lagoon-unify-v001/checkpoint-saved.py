"""Record actually reviewed saved scenery and release the temporary dispatch route."""
from pathlib import Path
import hashlib,json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
dispatcher=R/'scripts/game/new_island_rock_patch_native.py'
assert sha(H/'dispatcher.before.py')==read(H/'before.json')['files'][dispatcher.relative_to(R).as_posix()]
dispatcher.write_bytes((H/'dispatcher.before.py').read_bytes())
p=H/'native.py';t=p.read_text();assert 'OWNER=20752;' in t
t=t.replace('OWNER=20752;','OWNER=None;').replace('all_other_fields_exact=True)','water_material_bindings=1 if s.get(\'water\') else 0,all_other_fields_exact=True)')
p.write_text(t)
# The native verifier already checks and normalizes this material; report it too.
p=H/'saved-manifest.json';s=read(p);assert read(H/'water-binding.json')['new'].endswith('MI_HomeWater05.MI_HomeWater05')
s['world_delta']['water_material_bindings']=1
s['report_annotation']='One water material was checked in native verify; its previously omitted count is reported here. Original SAVE tool receipt retained.'
p.write_text(json.dumps(s,indent=2)+'\n')
p=H/'visual-review.json';v=read(p)
v.update(result='SAVED_NATIVE_SCENERY_REVIEWED',native_views_reviewed=[dict(file=f,sha256=sha(H/f)) for f in ['candidate-home_water.png','candidate-home_beach_wall.png','candidate-home_tuft_wide.png','candidate-home_aerial.png','water-home_water.png','water-small_beach.png','water-small_aerial.png','persisted-home_water.png','persisted-home_apron.png']],findings=[
 'Paired clay and actual native home lagoon views show continuous stratified limestone through former smooth central/right vertical strips.',
 'The broad smooth upper recess near the wooded notch and inherited thin crest remain; some slanted strata through the joins still look less natural than the reference.',
 'Saved close approach view confirms all visible timber is clear of the pebbles formerly intersecting it; surrounding pale beach, sparse grass and rock dressing remain.',
 'The updated home reflection is rendered with the current cliffs and vegetation; its material compiles without errors.',
 'Compact island native beach and aerial retain the accepted cosy cove, short jetty, layered cliffs, wooded rim, arch and turquoise shallows.',
 'Saved images are reviewed; packaged scenery still pending. No motion, performance or full AAA approval.'
])
p.write_text(json.dumps(v,indent=2)+'\n')
note=f'''**AAA207 SAVED — coherent home lagoon cliff joins and clear timber approach.**
Previous turn PROGRESS:7e0cfb9095c805125699e9770ec13eb0ff8560f3.
H207=artifacts/islands/island_02/home-lagoon-unify-v001 (D-backed).
Five visible walls plus shared backing use one continuous limestone treatment at
3262 shared boundary points and smooth join/upper areas; low shore <=2.5m retained.
Source saved/reopened SHA {s['source_blends']['HomeLagoonUnited.blend']}.
Two local stability pockets protect thin faces; backing seated behind render.
1511 source comparisons show no NEW backing protrusions over4cm; existing differences
are not claimed eliminated. East's two float-collapsed facets restored by one0.1mm
source correction. Six native meshes imported exact; five distance levels per wall.
Map saved/reopened exact677actors:14mesh bindings,47overlapping pebbles removed
from timber approach and one refreshed water material. All other world fields exact.
1802 static contacts PASS max0.003237cm. No flight tests or aircraft inputs.
Home reflection refreshed1024cube; shader errors[]. Ten new native assets saved.
Map SHA {s['map_sha256']}.
Clay, candidate, water and two persisted native views actually reviewed. Main join
strips now stratified; broad upper recess/crest forms still need composition work.
Editor20752/session60552 exited0. Earlier source/editor owners also CLOSED.
Temporary dispatcher restored exact; native.py OWNER=None.
Next: package home-lagoon-united-1, review six actual packaged views on both islands,
restore unrelated build logs, select delivery, close audit and scoped commit.
H206 remains selected until H207 package closes. NI-AAA ACTIVE/incomplete.

'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');i=t.index('**AAA207 ACTIVE');j=t.index('**AAA206 DELIVERED',i);p.write_text(t[:i]+note+t[j:],encoding='utf-8')
p=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=p.read_text(encoding='utf-8').replace('H207 home-lagoon-unify-v001 is ACTIVE.','H207 home-lagoon-unify-v001 is SAVED; package scenery review is next.');p.write_text(t,encoding='utf-8')
p=H/'REVIEW.md';t=p.read_text().replace('Pending: native distance levels, integration, timber overlap cleanup, real material\nviews, current water reflection, explicit saves, packaged review and delivery.','Six meshes imported with exact triangle counts, five levels per visible wall.\n1802 static contact checks pass. Fourteen mesh bindings,47pebble removals from\ntimber footprints and one water binding are the only saved world changes.\nFresh1024cube reflection compiles without errors; ten native assets saved.\nNative candidate, water and persisted views reviewed. The close timber apron is\nclear, surrounding dressing retained. Broad upper recesses and the thin crest remain.\nPackaged scenery review pending.');p.write_text(t)
print('Saved native review recorded; dispatcher restored; editor ownership released.')
