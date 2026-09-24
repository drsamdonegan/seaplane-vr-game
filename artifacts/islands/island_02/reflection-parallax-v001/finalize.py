"""Retain the observed isolation result without promoting diagnostic materials."""
from pathlib import Path
import json,hashlib,zipfile,subprocess
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert read(H/'close.json')['result']=='SHORE_EDGE_CANONICAL_RESTORED_CLOSED'
assert read(H/'visibility-close.json')['result']=='SHORE_EDGE_CANONICAL_RESTORED_CLOSED'
assert read(H/'parallax-visual-review.json')['result']=='NINE_PARALLAX_ORIGINALS_VISUALLY_REVIEWED'
findings={
 ('Original','inside'):'The bright quadrilateral with straight edges repeats in the fresh editor.',
 ('Original','down'):'The delivered rounded corner and underwater blend remain intact.',
 ('WaterHidden','inside'):'With both GEN_Sea and GEN_DeepOcean hidden, sky is visible through the submerged entrance opening. Its straight projected bottom and right edges align visually with the water artifact. Terrain material tint and caustics remain active, so this is not a neutral material or collision proof.',
 ('WaterHidden','down'):'Exposed underwater support and bed show the rounded join. Surface reflection is absent; terrain depth tint and caustics remain.',
 ('ApronHidden','inside'):'The water rectangle remains when only the separate EntranceApron01 component is hidden. Removing that extension is not a fix.',
 ('ApronHidden','down'):'The main corner remains, with a thin pale line newly visible toward the left after hiding the apron. Restore this diagnostic; do not remove the apron.'}
rows=read(H/'visibility-comparisons.json')['finals'];assert len(rows)==6
for row in rows:
 p=H/('visibility-'+row['variant']+'-'+row['view']+'.png');assert sha(p)==row['sha256'];row['finding']=findings[(row['variant'],row['view'])]
(H/'visibility-visual-review.json').write_text(json.dumps(dict(result='SIX_VISIBILITY_ORIGINALS_VISUALLY_REVIEWED',opened_frames=rows,
 conclusion='The submerged arch aperture/depth change is visible beneath the water; local cubemap/parallax and the separate apron are not sole causes. Exact responsible water depth/opacity/radiance term remains unisolated.',
 scope='Native stationary diagnostic views only; unlocked wave/light phase. Do not infer neutral geometry, physical refraction, moving or final visual acceptance.',whole_goal_accepted=False),indent=2)+'\n')
b=read(H/'baseline.json');s=b['saved']
for path,digest in b['pins'].items():assert sha(R/path)==digest,path
for row in b['selectors']:assert sha(Path(row['config']))==row['after_sha256']
assert sha(Path(s['source']['source']))==s['source']['sha256']
assert sha(Path(s['package']))==s['package_sha256'];package=read(Path(s['package']))
for row in package['package_files']:assert sha(Path(row['path']))==row['sha256']
candidates={}
for name in ('NoLagoonReflection01','Unprojected01'):
 q=read(H/(name+'.json'));assert q['compile_errors']==[] and q['production_accepted'] is False
 assert list(q['changes'])==['MaterialExpressionCustom_27']
 for path,digest in q['packages'].items():assert sha(R/path)==digest,path
 candidates.update(q['packages'])
native=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Islands/Island02/ReflectionParallax_V1Trial'
assert {p.relative_to(R).as_posix() for p in native.glob('*.uasset')}==set(candidates)
allowed=set(b['pins'])|{'.gitattributes','docs/goals/GAME-STATE.md','docs/goals/NEW-ISLAND-PROMPT.md','scripts/game/new_island_rock_patch_native.py'}
changed=set(subprocess.check_output(['git','diff','--name-only'],cwd=R).decode().splitlines());assert changed<=allowed,changed-allowed
preserve=dict(result='PARALLAX_DIAGNOSTICS_PRODUCTION_PRESERVED',pins=len(b['pins']),selectors=2,archive_files=len(package['package_files']),map_sha256=s['map_sha256'],source_sha256=s['source']['sha256'],package_sha256=s['package_sha256'],new_unassigned_packages=candidates,whole_goal_accepted=False)
(H/'preservation.json').write_text(json.dumps(preserve,indent=2)+'\n')
files=[]
for root in sorted((R/'gates/mcp').glob('aaa171-reflection-parallax-native-*')):
 for p in root.rglob('*'):
  if p.is_file():files.append((p,'editor/'+root.name+'/'+p.relative_to(root).as_posix()))
for root in sorted(Path('D:/SeaplaneVR-Authoring/new-island/art-native').glob('aaa171-*')):
 for p in root.rglob('*'):
  if p.is_file():files.append((p,'native/'+root.name+'/'+p.relative_to(root).as_posix()))
archive=H/'native-evidence.zip';assert not archive.exists();records=[]
with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p,name in files:
  digest=sha(p);z.write(p,name);assert sha(p)==digest;records.append(dict(path=name,sha256=digest,bytes=p.stat().st_size))
with zipfile.ZipFile(archive) as z:
 for row in records:
  with z.open(row['path']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
(H/'native-evidence-manifest.json').write_text(json.dumps(dict(result='EVERY_ARCHIVE_MEMBER_VERIFIED',archive_sha256=sha(archive),files=records),indent=2)+'\n')
review='''# AAA171: the rectangular patch is not a parallax-only defect

The current H170 map and WaterFacet01 graph were inspected in two fresh native sessions. Both were restored/reloaded exactly and closed normally. Fifteen original2038x788 images were opened: nine reflection controls and six visibility controls. All60 warmup/final camera positions, rotations and90-degree FOV were verified. Water and caustic phase were not locked; these are visual isolation comparisons, not numerical difference tests or motion/performance acceptance.

Removing only the local lagoon cubemap changes the bright rectangle to a dark rectangle, preserving its straight outline. Sampling the uncorrected reflection ray changes the reflection pattern but preserves that outline. Neither diagnostic is a fix; both remain saved and unassigned. Direct sunlight, exterior reflection, water normals, opacity and depth inputs remained unchanged in these controls. Four new packages compiled without errors.

Hiding the water surface and deep-ocean plane exposes sky through the submerged entrance opening. Its projected straight lower/right edges visibly match the problematic region. Hiding only EntranceApron01 leaves the rectangle and introduces a thin line in the steep view, so removing that mesh is also not a fix. All visibility changes were temporary and restored. The water-hidden comparison retains terrain depth tint and caustics; it is not neutral geometry proof.

The defect is associated with how water renders across the foreground arch opening and distant underwater background. Its exact shader source is not yet isolated. Current Custom22 opacity uses straight SceneDepth path through Actual=Custom0, while Custom33 computes a Snell-refracted path only for volume radiance; Custom3 also contains a historical refracted-path calculation whose final selection uses actual depth. These are concrete next inspection points, not proof that rewiring them is correct. Read the closed AAA133/147/149/152 lessons before changing optics. Do not rebake/tune the cubemap or reshape accepted cliff geometry to hide this artifact.

Next: isolate opacity and entrance volume-radiance contributions at the inside view, then produce one localized transmission candidate with coherent depth handling. Retain clear near-shore water, accepted cliff detail/caustics, arch navigation, home water and the H170 underwater join. Moving and broader views follow only once the responsible term is established.

All production map/source/selected package hashes,19 unrelated files,31 external files and both launcher selectors are preserved. Current playable archive remains new-island-arch-continuity-1; no map save, cook or launcher change in this study. Full NI-AAA stays active; beach appearance, user review, played route and stereo remain open.
'''
(H/'REVIEW.md').write_text(review,encoding='utf-8')
block=f'''**AAA171 - rectangular water patch isolated beyond cubemap/parallax; transmission NEXT.**
H171=artifacts/islands/island_02/reflection-parallax-v001; parent ee2d3eb5. PROGRESS.
Fresh native18080/7712 verified current625world and WaterFacet01 graph/texture fields.
Two Custom27-only diagnostic materials compiled0errors, saved UNASSIGNED (4packages).
Nine Original/NoLagoonReflection/Unprojected and six Original/WaterHidden/ApronHidden
finals opened; all60 warmup/final poses/rotations/FOV verified. Read REVIEW.md.
Rectangle retains its hard outline with no lagoon cubemap and no parallax correction.
Water-hidden view exposes the same projected submerged aperture boundary; apron-hidden
does not fix it and reveals a thin line. Never promote the controls or remove the apron.
Exact water term still unisolated. Custom22 opacity Actual=Custom0 straight SceneDepth;
Custom33 Snell path affects volume only; Custom3 historical optical code returnsactual.
NEXT bounded opacity versus entrance-volume isolation, then one coherent localized
transmission candidate. Read closedAAA133/147/149/152 before changing optical policy.
Do not repeat cubemap/parallax tuning or reshape accepted cliffs to conceal the edge.
Both editors restored/reloaded625world and closed normally; client close warnings
followed native success. All {len(records)} raw members archived/rehashed; no owners remain.
H170 canonical map7566bdb0/BuiltData148e438f/source9d67657d/mesh997982fc/3LODs/
shader71e2f717 and30packages exact, plus19unrelated/31external/2selectors/51payload.
Both launchers still select D:/SeaplaneVR-Builds/new-island-arch-continuity-1/archive/Windows;
package9a99724e. No production change/cook. Saved source authority remains H170.
Full NI-AAA ACTIVE: reflection/transmission, beach, user review, played route, stereo.
'''
p=R/'docs/goals/GAME-STATE.md';t=p.read_text(encoding='utf-8');a=t.index('**AAA171 WIP');e=t.index('**AAA164',a);p.write_text(t[:a]+block+'\n\n'+t[e:],encoding='utf-8')
(R/'docs/goals/NEW-ISLAND-PROMPT.md').write_text('# Resume NI-AAA\nRead CLAUDE.md, goal and GAME-STATE.\n\n'+block,encoding='utf-8')
state=dict(stage='Fifteen diagnostic originals reviewed; canonical restored and all owners closed',previous_goal_turn='progress',this_goal_turn='progress',native_pid=None,canonical='arch-delivery-v001',next='Isolate opacity versus entrance volume across the submerged aperture/depth transition; no cubemap tuning. Read REVIEW.md and closed optical lessons.',evidence_members=len(records),goal_status='active',whole_goal_accepted=False)
for name in ('continuation.json','STATE.json'):(H/name).write_text(json.dumps(state,indent=2)+'\n')
print(json.dumps(dict(result=preserve['result'],evidence_members=len(records),finals=15)))
