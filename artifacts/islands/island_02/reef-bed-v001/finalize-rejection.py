"""Retain a failed art experiment and prove that production was restored, without promotion."""
from pathlib import Path
import json,gzip,hashlib,shutil,zipfile,subprocess,ast,re,copy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-reef-bed';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,r):p.write_text(json.dumps(r,indent=2)+'\n')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (A/'raw-evidence.zip').exists()
base=read(H/'baseline.json');saved=base['saved'];protected=read(H/'protected-before.json');source=read(H/'source-manifest.json')
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
for row in protected+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
for path,digest in saved['tree_derivatives'].items():assert sha(path)==digest
for name in ('source','grass_source'):assert sha(saved[name+'_file'])==saved[name+'_sha256']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256'] and read(Path(row['config']))['packaged_build']=='D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows'
package=R/'gates/journey-package/build-new-island-lagoon-volume-1/package.json';assert sha(package)=='3256e898a56e00991f9ff8526dc11e0b2b9c8e86c71ebf4e7f981e389e182489'
world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));restored=json.loads(gzip.decompress((B/'aaa46-restored-scope-1/world-observed.json.gz').read_bytes()));normalized=copy.deepcopy(world);repr_differences=[]
for ak,actor in normalized['actors'].items():
 for ck,component in actor['components'].items():
  left=component.get('lighting_settings',{});right=restored['actors'][ak]['components'][ck].get('lighting_settings',{})
  if 'light_color' in left and left['light_color']!=right.get('light_color'):
   a=left['light_color'];b=right['light_color'];pattern=r"^<Struct 'Color' \(0x[0-9a-fA-F]+\) (\{b: \d+, g: \d+, r: \d+, a: \d+\})>$";ma=re.fullmatch(pattern,a);mb=re.fullmatch(pattern,b);assert ma and mb and ma[1]==mb[1],(a,b)
   repr_differences.append(dict(actor=ak,component=ck,before=a,after=b,rgba_exact=True));left['light_color']=b
assert normalized==restored and len(world['actors'])==593
write(H/'host-observer-repr-differences.json',dict(comparison='Only process allocation addresses normalized in light_color after identical RGBA verification; all other fields exact.',differences=repr_differences))
assert read(B/'aaa46-restore-1/result.json')['result']=='REEF_BED_ORIGINAL_RESTORED';assert read(B/'aaa46-close-1/result.json')['result']=='REEF_BED_CLOSED';assert sha(source['source'])==source['sha256'];assert sha(H/'placements.json')==source['placements_sha256']
for p in H.glob('*.py'):ast.parse(p.read_text())
pres=dict(result='REEF_BED_REJECTED_PRODUCTION_EXACT',classification='FAILURE',protected_files=len(protected),external_files=len(base['external_files']),actors=593,world_restored_exact=True,production_source_file=saved['source_file'],production_source_sha256=saved['source_sha256'],rejected_source_sha256=source['sha256'],map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],tree_derivatives_exact=18,grass_source_sha256=saved['grass_source_sha256'],existing_reef_stones=599,native_packages_created=0,production_map_saved=False,launchers_unchanged=True,current_package_receipt_sha256=sha(package),combat_preserved=True,whole_goal_accepted=False)
write(H/'preservation.json',pres)
viewed=[(B/'aaa46-original-oblique-1/interior_oblique.png','baseline'),(B/'aaa46-bed-oblique-1/interior_oblique.png','rejected_candidate'),(B/'aaa46-original-bed-1/reef_bed.png','baseline'),(B/'aaa46-bed-detail-1/reef_bed.png','rejected_candidate'),(H/'survey.png','source_data_plot_not_visual_acceptance')];images=[]
for p,role in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);images.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True,role=role))
review=dict(decision='reject_candidate_restore_production',revision='ReefBed01',source_cycles=1,native_visual_cycles=1,actually_viewed=images,reference_images_actually_viewed=['docs/reference/new-island-2026-09-13/photo-1.jpg','docs/reference/new-island-compact-arch-2026-09-13/photo-1.jpg'],observations=['Aerial comparison replaces broad empty water areas with conspicuous small separated stone clusters, without creating the reference-like connected irregular limestone patches.','Close view shows flattened rounded discs, dark caps and regular fine striations. Appearance is less natural than required; geometry/count success does not justify retention.','The source used four rounds of convex averaging intended for small worn shore stones. Large XY scales with capped Z flatten these into discs.','Native material inspection shows 24cm world-projected grain and base colour multiplied by .38*exp(-depth_cm/float3(280,850,1250)), with no emissive fill. This is not proof that attenuation alone causes the whole visual failure.'],limits=['Animated water phase differs; no fixed-time image equality claim.','No performance/motion/cook campaign because the candidate failed the initial visual gate.','No new retained art, played flight/taxi or VR acceptance.'],next='Use source-authored angular fractured bedrock patches with sand gaps and a separate material/instance group; start from the current BeachStones01 production master, not the rejected ReefBed01. Review a small native pilot before full distribution. Preserve current599stones and all navigation.',whole_goal_accepted=False)
write(H/'visual-review.json',review)
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa46-*'))]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa46-*')) if not p.name.endswith('checkpoint')]
entries=[];archive=A/'raw-evidence.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:assert len(z.namelist())==len(entries)==len(set(z.namelist())) and z.testzip() is None
write(A/'evidence-manifest.json',dict(result='AAA46_REJECTED_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
for name in ('source-manifest.json','source-recovery.json','visual-review.json','preservation.json','ownership-released.json','native-rock-inspection.json'):shutil.copy2(H/name,A/name)
report=f'''# ReefBed01 — rejected seabed study

The candidate was rejected in actual Unreal before saving the map. The enlarged rounded
shore stones read as isolated dark discs, not natural fractured limestone. No visual
improvement is claimed. NI-AAA remains ACTIVE and unfinished; this turn is FAILURE.

The current AAA45 scene, full source, all18tree derivatives, BeachTufts02, all593actors,
599original reef stones, water, approved cliffs/materials, jetty, home and navigation
are preserved. Both launchers still select new-island-lagoon-volume-1, including combat.
Map {saved['map_sha256']}; BuiltData {saved['built_data_sha256']}.
216protected/31external file hashes exact. No native packages were created or changed.
The restored native593actor observation matches its baseline; only2light Color allocation
addresses differ, with identical RGBA values. Initial raw host equality failure is retained
in restored-raw-differences.json; exact non-address field checks pass. Editor14688 and
Blender13960 closed normally, all GPU owners and8000/9876listeners released.

## Source and diagnosis

The actual floor survey contains3000samples. Most eligible floor is6–8m deep; the
existing599stones occupy a thin0.8–5.4m shelf distribution. ReefBed01 appended278pieces
in18clusters using the four WeatheredReef meshes. All8509original objects were exact.
Saved/reopened source SHA{source['sha256']}.
Actual80064vertices pass route/turn/submergence/contact checks: highest-6.346997m,
minimum route margin1.123335m, minimum turning ellipse equation1.054728, exposure<=.236m.
These technical passes do not confer visual acceptance. Production source remains
shore-contact-v002/DriftwoodCove_BeachStones01.blend, SHA{saved['source_sha256']}.
Do not promote the rejected full master or overwrite current tree/grass derivatives.

One source bookkeeping failure is retained. Initial sidecars captured unevaluated
identity matrices after setting object transforms. The saved blend was correct.
verify-source.py independently verified all saved poses, quaternions and actual vertices,
then corrected only the sidecar. The blend hash was unchanged; author.py now evaluates
the view layer before snapshotting. Do not replay one-shot scripts on existing outputs.

Unreal appended the278poses to four inspected existing HISM components. Original599
instance prefixes and every other observed world field were exact; added transforms
match the source with0cm position error and quaternion/scale roundoff below3.2e-15.
One native visual cycle: aerial oblique and closer seabed before/after were inspected.
The rounded prototypes had been smoothed for small shore pebbles; enlarged XY/cappedZ
scaling makes flat discs. Fine24cm grain repeats visibly across large caps. The material
also strongly attenuates colour with actual depth and has no underwater ambient fill.
This is a combined shape/distribution/shading defect, not a proven water-shader defect.

The preview was discarded by reloading the saved production map. No new map save,
import, Blueprint/C++ change, performance, motion or package run was needed for a failed
visual candidate. {len(entries)}raw records and5actually viewed images retained; the survey
is a data plot, not a render. Current package manifest/launcher hashes are unchanged;
this is not a fresh package-integrity campaign or new played/headset evidence.

## Next action

Keep the source/native counters at1/3for this seabed study; do not repeat large smoothed
pebble scatter. Inspect available limestone source meshes and author a small pilot of
interlocking angular bedrock with irregular sand-filled gaps, based on the actual terrain
survey. Give it separate native groups/material so the599accepted shore stones remain
untouched. Fit real vertices outside19m half-width route and34x31m turning ellipse;
preserve depths/collision and all current art. Start from the accepted BeachStones01
master. Verify new source/mesh payloads, then judge oblique/near native pixels before
scaling distribution. A different label must not reset the failed-cycle history.

The material pilot should retain physical texture scale, readable faceted relief and
depth-coherent colour. Diagnose at fixed geometry before broadening; do not brighten
the whole lagoon or weaken masks to make a visual candidate pass. Later retain only a
visibly improved revision, measure it, save/reopen and package it for user review.
Broader canopy/beach/water cohesion, foliage aliasing/cost and normal-play/final VR remain.

Scoped checkpoint proof: gates/mcp/aaa46-reef-bed-checkpoint/checkpoint-head-verified.json.
'''
shutil.copy2(H/'AUTHORING.md',H/'INVESTIGATION.md');(H/'AUTHORING.md').write_text(report)
(A/'README.md').write_text(report+'\n![Baseline](aaa46-original-oblique-1-interior_oblique.png)\n\n![Rejected candidate](aaa46-bed-oblique-1-interior_oblique.png)\n\n![Rejected close detail](aaa46-bed-detail-1-reef_bed.png)\n')
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();start=t.index('**Current AAA46 /');end=t.index('**Delivered AAA45 /',start)
block=f'''**Current AAA46 / ReefBed01 REJECTED; AAA45 remains delivered.**
Turn FAILURE after source/native1/3 seabed study. NI-AAA ACTIVE and unfinished.
[Diagnosis/evidence](../audits/new-island/2026-09-20-reef-bed/README.md).
278new pieces/18clusters passed source/native pose/route/depth checks but actual oblique
and close views show dark flattened discs and separated spot clusters. Rejected before
map save. Original599stones/all593actor fields restored exactly;216protected/31external
hashes exact. No native packages changed. Blender13960/Unreal14688 closed; all owners
and8000/9876listeners released. Production map29e95a86... and both launchers AAA45.
ReefBed01 is retained rejected source only, SHA9c2abc3d...; never promote it. Initial
lazy-matrix sidecar failure independently repaired without rewriting source. Read
reef-bed-v001/AUTHORING.md. {len(entries)}raw records/5viewed images retained (one data plot).
Checkpoint proof: gates/mcp/aaa46-reef-bed-checkpoint/checkpoint-head-verified.json.

**Next:** same seabed study, source/native1/3 already used. Prepare a SMALL source-led
pilot of angular fractured bedrock and sand gaps, with separate native groups/material;
do not enlarge smoothed shore-pebble prototypes again. Inspect available source rocks
first. Current grain uses24cm projection and strong depth attenuation, no ambient fill;
diagnose on the small pilot before full distribution. Keep599shore stones exact and
use actual3000sample survey/vertex route19m/turn34x31m masks. Parent must be accepted
BeachStones01 master2669dafe..., not rejected ReefBed01. Preserve18tree derivatives,
BeachTufts02, accepted cliffs/materials, water, combat and navigation. Judge real pixels
before performance/save/reopen/package. Broader canopy/beach/water and final review remain.

'''
t=t[:start]+block+t[end:];t=t.replace('work resumed after combat release; AAA45 delivered.','AAA46 candidate rejected/restored; AAA45 delivered.');q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();start=t.index('Current delivered checkpoint:');end=t.index('```text',start);t=t[:start]+'''Current checkpoint: **AAA46 ReefBed01 rejected**, source/native1/3seabed study.
Read GAME-STATE and reef-bed-v001/AUTHORING.md. Enlarged smoothed pebbles read as dark
discs;278candidate poses were technically correct but failed actual native visual review.
Reload restored all593actors exactly;216protected/31external hashes exact. All owners
closed. No native asset/map changes. Both launchers retain deliveredAAA45 BedBounce01
and existing combat. NI-AAA ACTIVE, unfinished; this turn FAILURE, no final acceptance.

Next inspect available source limestone; build a SMALL angular fractured bedrock pilot
with sand gaps, separate groups/material, preserving599shore stones. Do not repeat the
smoothed-pebble enlargement or reset counters. Use the actual seabed survey/route masks
and accepted BeachStones01 master2669dafe...; rejectedReefBed01is NOT production.
Keep18current tree derivatives and BeachTufts02. Native pixels decide retention before
performance/save/reopen/package. Do not repeat global water brightness experiments.

'''+t[end:];q.write_text(t)
q=R/'.gitattributes';t=q.read_text();marker='\n# AAA46 rejected seabed source and native evidence\n';assert marker not in t;t+=marker+'''artifacts/islands/island_02/reef-bed-v001/** -text whitespace=cr-at-eol
artifacts/islands/island_02/reef-bed-v001/*.gz filter=lfs diff=lfs merge=lfs -text
artifacts/islands/island_02/reef-bed-v001/*.png filter=lfs diff=lfs merge=lfs -text
docs/audits/new-island/2026-09-20-reef-bed/** -text whitespace=cr-at-eol
docs/audits/new-island/2026-09-20-reef-bed/*.png filter=lfs diff=lfs merge=lfs -text
docs/audits/new-island/2026-09-20-reef-bed/*.zip filter=lfs diff=lfs merge=lfs -text
''';q.write_text(t)
print(json.dumps(dict(result=pres['result'],raw_entries=len(entries),viewed_images=len(images),goal='ACTIVE',classification='FAILURE')))
