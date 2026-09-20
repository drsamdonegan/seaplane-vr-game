"""Archive the rejected pilot and its exact production restoration. One shot."""
from pathlib import Path
import json,gzip,hashlib,shutil,zipfile,ast,re,copy
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-reef-bed-02';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,r):p.write_text(json.dumps(r,indent=2)+'\n')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (A/'raw-evidence.zip').exists();base=read(H/'baseline.json');saved=base['saved'];protected=read(H/'protected-before.json');source=read(H/'source-manifest.json')
assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
for row in protected+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==saved['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==saved['built_data_sha256']
for path,digest in saved['tree_derivatives'].items():assert sha(path)==digest
for name in ('source','grass_source'):assert sha(saved[name+'_file'])==saved[name+'_sha256']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256'] and read(Path(row['config']))['packaged_build']=='D:/SeaplaneVR-Builds/new-island-lagoon-volume-1/archive/Windows'
for path,digest in read(H/'native-inspection.json')['asset_pins'].items():assert sha(C/path)==digest
package=R/'gates/journey-package/build-new-island-lagoon-volume-1/package.json';assert sha(package)=='3256e898a56e00991f9ff8526dc11e0b2b9c8e86c71ebf4e7f981e389e182489'
world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));restored=json.loads(gzip.decompress((B/'aaa47-restored-scope-1/world-observed.json.gz').read_bytes()));normalized=copy.deepcopy(world);diff=[]
for ak,actor in normalized['actors'].items():
 for ck,component in actor['components'].items():
  left=component.get('lighting_settings',{});right=restored['actors'][ak]['components'][ck].get('lighting_settings',{})
  if 'light_color' in left and left['light_color']!=right.get('light_color'):
   a=left['light_color'];b=right['light_color'];pattern=r"^<Struct 'Color' \(0x[0-9a-fA-F]+\) (\{b: \d+, g: \d+, r: \d+, a: \d+\})>$";ma=re.fullmatch(pattern,a);mb=re.fullmatch(pattern,b);assert ma and mb and ma[1]==mb[1];diff.append(dict(actor=ak,component=ck,before=a,after=b,rgba_exact=True));left['light_color']=b
assert normalized==restored and len(world['actors'])==593
write(H/'host-observer-repr-differences.json',dict(comparison='Only allocation addresses normalized after identical RGBA verification; every other field exact.',differences=diff))
assert read(B/'aaa47-restore-1/result.json')['result']=='FRACTURED_BED_ORIGINAL_RESTORED';assert read(B/'aaa47-close-1/result.json')['result']=='FRACTURED_BED_CLOSED';assert sha(source['source'])==source['sha256'];assert sha(H/'placements.json')==source['placements_sha256']
for p in H.glob('*.py'):ast.parse(p.read_text())
trial=C/'SeaplaneVR/Islands/Island02/ReefBed_V2Trial/M_FracturedBed02.uasset';assert trial.is_file()
pres=dict(result='REEF_BED2_REJECTED_PRODUCTION_EXACT',classification='VISUAL_FAILURE_WITH_RETAINED_DIAGNOSIS',protected_files=len(protected),external_files=len(base['external_files']),actors=593,world_restored_exact=True,production_source_file=saved['source_file'],production_source_sha256=saved['source_sha256'],rejected_source_sha256=source['sha256'],map_sha256=saved['map_sha256'],built_data_sha256=saved['built_data_sha256'],tree_derivatives_exact=18,grass_source_sha256=saved['grass_source_sha256'],existing_reef_stones=599,unassigned_trial_assets={trial.relative_to(C).as_posix():sha(trial)},old_mesh_material_textures_exact=True,production_map_saved=False,launchers_unchanged=True,current_package_receipt_sha256=sha(package),combat_preserved=True,whole_goal_accepted=False)
write(H/'preservation.json',pres)
viewed=[(B/'aaa47-original-oblique-1/interior_oblique.png','baseline'),(B/'aaa47-original-bed-1/reef_bed.png','baseline'),(B/'aaa47-candidate-oblique-1/interior_oblique.png','rejected_fill_0.5'),(B/'aaa47-candidate-bed-1/reef_bed.png','rejected_fill_0.5'),(B/'aaa47-candidate-near-1/reef_near.png','rejected_fill_0.5'),(B/'aaa47-refined-oblique-1/interior_oblique.png','rejected_fill_0.1'),(B/'aaa47-refined-near-1/reef_near.png','rejected_fill_0.1'),(B/'aaa47-restored-shelf-1/shelf_detail.png','restored_production'),(B/'aaa47-restored-beach-1/beach_to_water.png','restored_production'),(H/'source-preview.png','source_ungraded_dark'),(H/'source-clay.png','source_neutral_clay')];images=[]
for p,role in viewed:
 target=A/(p.parent.name+'-'+p.name);assert not target.exists();shutil.copy2(p,target);images.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True,role=role))
next_action='Park disconnected seabed scatter at source2/3 and native3/3; do not relabel/reset or repeat ambient tuning. Inspect visible sky/lagoon composition in restored beach/shelf and home views against compact references1/6. Current SkyDome uses MI_Sky_Island and has no observed cloud actor; inspect its live parent, texture, UV coverage and the historical photographic-sky audit before any change. Determine why sky reads pale/featureless from the new island. Preserve sun/exposure, approved cliff materials, home appearance and all current beach/tree/water bindings. If supported, prepare one isolated sky-composition preview with before/after new-island AND home evidence, measure and retain only an improvement. Do not revive old global water brightness controls. Broader natural seabed geology remains unresolved.'
review=dict(decision='reject_candidate_restore_production',revision='ReefBed02',source_cycles=2,native_visual_cycles=3,actually_viewed=images,reference_images_actually_viewed=['docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg'],observations=['Scanned ledges have convincing broken geometry and sharper relief than rejected ReefBed01 discs.','At native fill0.5 the20rocks read as bright, isolated decorative clusters on the floor; the pilot does not create naturally connected geology.','Changing ONLY underwater fill from0.5 to0.1 at identical20poses slightly reduces contrast but does not cure the isolated appearance; reject both native versions.','Restored shelf view has a coherent turquoise transition and visible sand; do not undo it to compensate for failed rocks.','Restored beach view has an uninterrupted pale sky, unlike the structured cloud/blue-sky composition of reference6; inspect current sky graph/coverage before proposing a cause or correction.'],limits=['Water phase differs; these are matched camera comparisons, not pixel equality tests.','No new retained art, performance, motion, save/reopen or cook campaign for a failed visual candidate.','No played, firing, final AAA or headset acceptance.'],next=next_action,whole_goal_accepted=False)
write(H/'visual-review.json',review)
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa47-*'))]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa47-*')) if not p.name.endswith('checkpoint')];entries=[];archive=A/'raw-evidence.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist())) and z.testzip() is None
 for e in entries:assert hashlib.sha256(z.read(e['file'])).hexdigest()==e['sha256']
write(A/'evidence-manifest.json',dict(result='AAA47_REJECTED_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
for name in ('source-manifest.json','source-recovery.json','mesh-fidelity.json','fbx-diagnosis.json','visual-review.json','preservation.json','ownership-released.json'):shutil.copy2(H/name,A/name)
report=f'''# ReefBed02 — fractured-bed pilot rejected

Twenty scanned ledges in three patches improve individual rock shape, but look like
isolated bright decorations in the lagoon. Reducing only underwater ambient fill from
0.5 to0.1 gives a small change and does not fix integration. Both versions rejected.
Source/native study counters now2/3 and3/3; park this scatter/material study. No new
retained art or map save. NI-AAA remains ACTIVE and unfinished.

All593old actors/599shore stones restored exactly,219protected/31external hashes exact.
Map {saved['map_sha256']}; BuiltData {saved['built_data_sha256']}.
Accepted BeachStones01 master,18current tree derivatives,BeachTufts02,approved cliffs
and materials,combat,jetty,home,water and routes preserved. Both launchers remain AAA45
new-island-lagoon-volume-1. One compiled trial material remains saved but unassigned;
its package hash is in preservation.json. Every reused original mesh/material/texture
is byte-identical. Blender23176 and Unreal16260 closed; all owned processes and MCP
listeners released. No changed C++, Blueprint, new package or fresh gameplay claim.

The source is a retained rejected candidate, not production:
DriftwoodCove_ReefBed02.blend SHA{source['sha256']}.
It preserves8509original objects.509900vertices across all4LODs pass route/turn/depth
checks, all boundary vertices buried, highest-6.217m, minimum route margin9.497m.
First author attempt hit steep cliff-foot terrain before save; original objects were
verified and reloaded, then the third anchor moved to surveyed flat sand. Guards unchanged.

The first normal verifier was explicitly stopped after confirmed repeated NPZ
decompression; caching immutable arrays made the retry complete in2.4s. The Blender
normal comparison then failed at7corners perLOD. Native matches all four original
hash-pinned exported FBXs: positions0cm,normal component<.004/angle<0.379deg,UV<3e-8.
Those exports predate this pilot and remain the reused asset's shading authority.
The new master owns placement and exact geometry/UV/contact; it does not re-export
the changed Blender-evaluated normals. No threshold relaxed or original asset repaired.
Earlier failed verifiers and diagnosis retained. Native20poses match source exactly.

{len(entries)}raw entries are archived and individually SHA-verified;11actually viewed
images retained (two source controls,nine native images). Animated phases differ.
Performance/motion/cook omitted because the visual candidate failed; no finalAAA claim.

## Next action

{next_action}

Read docs/goals/GAME-STATE.md. Scoped commit proof:
gates/mcp/aaa47-reef-bed-checkpoint/checkpoint-head-verified.json.
'''
shutil.copy2(H/'AUTHORING.md',H/'INVESTIGATION.md');(H/'AUTHORING.md').write_text(report);(A/'README.md').write_text(report+'\n![Rejected pilot](aaa47-refined-oblique-1-interior_oblique.png)\n\n![Restored current scene](aaa47-restored-beach-1-beach_to_water.png)\n')
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();start=t.index('**Current AAA47 /');end=t.index('**Rejected AAA46 /',start);t=t[:start]+f'''**Current AAA47 / ReefBed02 REJECTED; AAA45 remains delivered.**
NI-AAA ACTIVE, unfinished. [Review/evidence](../audits/new-island/2026-09-20-reef-bed-02/README.md).
20scanned ledges/3patches have better fractured shape but read as isolated bright
decorations. Fill0.5 then0.1 atfixedgeometry both rejected. Source/native counters2/3
and3/3; park this scatter/material study.593original actors/599shore stones restored;
219protected/31external hashes exact. Original mesh/material/textures exact. One saved
unassigned trial material only; no map save/package/launcher change. Blender23176 and
Unreal16260 closed, all owners/listeners released. Rejected sourceb0c0a3ac... is NOT
production. Normal discrepancy diagnosed against original FBXs; all4nativeLODs pass
unchanged precision thresholds. Read reef-bed-v002/AUTHORING.md. {len(entries)}raw entries/
11viewed images retained. Checkpoint proof: gates/mcp/aaa47-reef-bed-checkpoint/checkpoint-head-verified.json.

**Next:** {next_action}

'''+t[end:];t=t.replace('AAA46 candidate rejected/restored; AAA45 delivered.','AAA47 pilot rejected/restored; AAA45 delivered.');q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();start=t.index('Current checkpoint:');end=t.index('```text',start);t=t[:start]+'''Current checkpoint: **AAA47 ReefBed02 rejected**, source2/3/native3/3seabed study.
Read GAME-STATE and reef-bed-v002/AUTHORING.md. Fractured20-rock pilot and fill reduction
both fail integration; all593old actors/599stones restored,219protected/31external files
exact. Editors/listeners closed. Trial material saved unassigned. Current master/map/
package/launchers remain deliveredAAA45 with combat. NI-AAA ACTIVE and unfinished.

Next inspect the sky/lagoon composition in restored beach/shelf and home views against
compact reference6. Inspect MI_Sky_Island parent/texture/UV and historical sky audit;
diagnose pale featureless coverage before any isolated preview. Preserve accepted
sun/exposure/cliffs/materials and home. Do not repeat or reset failed seabed scattering
or global water brightness controls. Natural seabed integration remains unresolved.

'''+t[end:];q.write_text(t)
q=R/'.gitattributes';t=q.read_text();marker='\n# AAA47 rejected fractured-bed pilot and verified evidence\n';assert marker not in t;t+=marker
for folder in ('artifacts/islands/island_02/reef-bed-v002','docs/audits/new-island/2026-09-20-reef-bed-02'):
 t+=folder+'/** -text whitespace=cr-at-eol\n'
 for ext in ('gz','npz','png','zip'):t+=folder+'/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n'
 for p in sorted((R/folder).glob('*.json')):
  if p.stat().st_size>100000:t+=p.relative_to(R).as_posix()+' filter=lfs diff=lfs merge=lfs -text\n'
q.write_text(t)
print(json.dumps(dict(result=pres['result'],raw_entries=len(entries),viewed_images=len(images),goal='ACTIVE',native_cycle=3,production_restored=True)))
