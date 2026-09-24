"""Record the actually viewed comparisons and the bounded visual decision."""
from pathlib import Path
import hashlib,json,shutil
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
DATA=Path('D:/SeaplaneVR-Authoring/new-island/art-native');OUT=ROOT/'docs/audits/new-island/2026-09-16-shoreline-cove'
def read(p):return json.loads(p.read_text())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,r):p.write_text(json.dumps(r,indent=2)+'\n')

checks={
 'inspect':'SHORE_COVE_INSPECTED','import':'SHORE_COVE_IMPORTED_UNBOUND',
 'check':'SHORE_COVE_CHECK_PASS_UNSAVED','depth-check':'SHORE_COVE_DEPTH_PREVIEW_CHECK_PASS',
 'material-check':'SHORE_COVE_MATERIAL_CHECK_PASS','material2-check':'SHORE_COVE_MATERIAL_CHECK_PASS',
 'material-restore':'SHORE_COVE_MATERIAL_RESTORED','material2-restore':'SHORE_COVE_MATERIAL_RESTORED',
 'depth-old':'SHORE_COVE_DEPTH_OLD_BINDING_RESTORED','restore':'SHORE_COVE_EXACT_WORLD_RESTORED'}
for key,result in checks.items():assert read(DATA/('aaa04-cove-'+key+'-1')/'result.json')['result']==result
source=read(H/'manifest.json');roots=read(H/'source-scope-root-review.json');geo=read(H/'geometry-review.json')
assert roots['source_sha256']==geo['source_sha256']==source['source_sha256']
assert roots['root_count']==822 and not roots['failed_roots'] and not any(x['proper_intersections'] for x in geo['records'])
assert all(x['closed'] for x in source['records']) and source['all822_plants_exact']
native=read(DATA/'aaa04-cove-check-1/result.json');assert native['shore_contacts']==361 and native['route_sweeps']==7
images=[]
for label,file,comment in [
 ('before-wide','whole_lagoon','Saved SurfaceV9 baseline: broad level pale bank around the lagoon.'),
 ('before-flank','shore_flank','Existing two-sector transition with raised pale banks at both sides.'),
 ('after-wide','whole_lagoon','Lowered side banks leave a smaller asymmetric beach and more direct rock-water contact.'),
 ('after-flank','shore_flank','Geometry and matching depth expose angular underwater material patches.'),
 ('after-beach','beach_to_water','Protected beach and jetty shore attachment remain usable; arch remains open.'),
 ('after-aerial','whole_island','Geometry candidate preserves all approved vegetation and the island silhouette.'),
 ('hidden-flank','shore_flank','Water hidden: the angular patches are visible on the substrate.'),
 ('blend-flank','shore_flank','Broader/deeper shared mineral blend removes the angular patches.'),
 ('blend-wide','whole_lagoon','V1 blend keeps the improved beach composition.'),
 ('blend-beach','beach_to_water','V1 beach/jetty view remains intact.'),
 ('blend-aerial','whole_island','Rejected V1 material extent: repeated mineral-bed pattern spreads into the basin centre.'),
 ('blend-entrance','arch_passage','Existing arch and navigable passage remain intact; existing arch/shore detail remains unfinished.'),
 ('blend2-aerial','whole_island','Shore-following V2 collar removes the added central basin pattern.'),
 ('blend2-flank','shore_flank','V2 retains continuous underwater shading without the angular patches.'),
 ('blend2-wide','whole_lagoon','V2 retains the smaller beach pocket and direct side-cliff contact.'),
 ('blend2-beach','beach_to_water','V2 preserves the jetty, central beach and arch relationship.'),
 ('restored-beach','beach_to_water','Canonical baseline restored; paired beach comparison.'),
 ('restored-aerial','whole_island','Canonical baseline restored; approved canopy remains intact.')]:
    folder=DATA/('aaa04-cove-'+label+'-1');result=read(folder/'result.json');image=folder/(file+'.png');assert result['result']=='CAPTURE_REQUESTED'
    data=image.read_bytes();assert data[:8]==b'\x89PNG\r\n\x1a\n' and data[-12:]==b'\0\0\0\0IEND\xaeB`\x82'
    destination=OUT/(label+'.png');assert not destination.exists();shutil.copy2(image,destination);assert sha(image)==sha(destination)
    images.append(dict(label=label,source=str(image),archive=destination.relative_to(ROOT).as_posix(),sha256=sha(image),view=result['view_definition'],visual_observation=comment,viewed=True))
bylabel={r['label']:r for r in images}
for a,b in [('before-wide','blend2-wide'),('before-flank','blend2-flank'),('blend-aerial','blend2-aerial'),('restored-aerial','blend2-aerial'),('restored-beach','blend2-beach')]:assert bylabel[a]['view']==bylabel[b]['view']
pins={}
for p in [H/'DriftwoodCove_ShorelineCove.blend',H/'config.json',H/'shore-field.py',H/'manifest.json',H/'export-manifest.json',H/'geometry-review.json',H/'source-scope-root-review.json',H/'depth-optics/manifest.json',H/'depth-optics/T_Island02_Bathymetry.png',H/'depth-optics/depth.npz',H/'prepared.json',H/'material-prepared-v2.json',H/'shore-radius-fit-v2.json',H/'shore-material-v2.py',H/'native-config.json',H/'depth-native-config.json']:
    pins[p.relative_to(ROOT).as_posix()]=sha(p)
r=dict(decision='QUALIFIED_VISUAL_DIRECTION_FOR_MOTION_COST_AND_CANONICAL_INTEGRATION',canonical_retained=False,source_sha256=source['source_sha256'],pins=pins,reviewed_native_images=images,
    accepted='Lowered connected side shore, matching depth atlas and ShorelineCoveTransition_V2 collar improve the intimate beach/rock-water composition while preserving all822 approved plants.',
    rejected='Do not retain the geometry-only material appearance or the unconfined ShorelineCoveTransition_V1 field. The first exposes angular substrate joins; the second exposes repeated texture in the basin centre.',
    source_checks=dict(objects=840,approved_plants_exact=822,closed_meshes=18,shared_positions_exact=9269,finite_crossing_check_pass=True,root_checks=822,arch_exact=True,protected_beach_exact=True),
    native_checks=dict(meshes=16,maximum_coordinate_error_cm=0,contacts=361,maximum_contact_error_cm=native['maximum_shore_contact_error_cm'],clear_route_sweeps=7,jetty_verified=True,home_actors=529,home_packages=1697,material_bindings=52,original_world_restored=True),
    shader_statistics=read(H/'material-prepared-v2.json')['proofs'],
    limits=['Actual static Unreal D3D11 SM5 views only; no new motion, CPU/GPU timing, VR, package or user final approval.', 'Sediment uses16samplers; shader statistics are not frame-time evidence.', 'The existing local reflection capture was not rebuilt for this candidate.', 'Finite crossing review excludes shared-vertex neighbours and coplanar containment.'],
    remaining=['Focused movement and material-cost comparison, then integrate this exact qualified source/depth/V2 blend into canonical versioned source/assets.', 'Existing thin/regular cliff layers, exposed crest forms and outer-coast vertical streaks.', 'Beach/jetty/camp detail, integrated lighting/reflections, performance and current playable delivery.'],full_AAA_complete=False)
assert not (H/'visual-review.json').exists();write(H/'visual-review.json',r);write(OUT/'visual-review.json',r)
print(json.dumps(dict(result=r['decision'],images=len(images),source_sha256=source['source_sha256'],canonical_retained=False)))
