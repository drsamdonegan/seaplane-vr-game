"""Preserve the tested capture refresh and exact production restoration. One shot."""
from pathlib import Path
import json,gzip,hashlib,shutil,zipfile,copy,re,ast
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;A=R/'docs/audits/new-island/2026-09-20-water-sky';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');C=R/'unreal/SeaplaneVR/Content'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert not (A/'raw-evidence.zip').exists();base=read(H/'baseline.json');s=base['saved'];protected=read(H/'protected-before.json');assert read(H/'ownership-released.json')['result']=='ALL_ART_OWNERS_RELEASED'
for row in protected+base['external_files']:assert sha(R/row['path'])==row['sha256'],row['path']
assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==s['map_sha256'];assert sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==s['built_data_sha256']
for path,digest in s['tree_derivatives'].items():assert sha(path)==digest
for name in ('source','grass_source'):assert sha(s[name+'_file'])==s[name+'_sha256']
for row in base['selectors']:assert sha(row['config'])==row['after_sha256'] and read(Path(row['config']))['packaged_build']=='D:/SeaplaneVR-Builds/new-island-sky-composition-1/archive/Windows'
package=R/'gates/journey-package/build-new-island-sky-composition-1/package.json';assert sha(package)=='31b0dadd3dca1ae11768e77f81325fa8b683e20361f31851c30f8980cb584b0f'
world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()));restored=json.loads(gzip.decompress((H/'world-restored.json.gz').read_bytes()));normalized=copy.deepcopy(world);diff=[]
for ak,actor in normalized['actors'].items():
 for ck,component in actor['components'].items():
  left=component.get('lighting_settings',{});right=restored['actors'][ak]['components'][ck].get('lighting_settings',{})
  if 'light_color' in left and left['light_color']!=right.get('light_color'):
   a=left['light_color'];b=right['light_color'];pattern=r"^<Struct 'Color' \(0x[0-9a-fA-F]+\) (\{b: \d+, g: \d+, r: \d+, a: \d+\})>$";ma=re.fullmatch(pattern,a);mb=re.fullmatch(pattern,b);assert ma and mb and ma[1]==mb[1];diff.append(dict(actor=ak,component=ck,before=a,after=b,rgba_exact=True));left['light_color']=b
assert normalized==restored and len(world['actors'])==593
write(H/'host-observer-repr-differences.json',dict(comparison='Only allocation addresses normalized after identical RGBA verification; every other field exact.',differences=diff))
assert read(B/'aaa49-restore-1/result.json')['result']=='WATER_SKY_ORIGINAL_RESTORED';assert read(B/'aaa49-close-1/result.json')['result']=='WATER_SKY_CLOSED'
for p in H.glob('*.py'):ast.parse(p.read_text())
trial={p.relative_to(C).as_posix():sha(p) for p in (C/'SeaplaneVR/Islands/Island02/WaterSky_V1Trial').glob('*.uasset')};assert len(trial)==8
pres=dict(result='WATER_SKY_REJECTED_PRODUCTION_EXACT',classification='INVESTIGATIVE_PROGRESS_NO_RETAINED_ART',protected_files=len(protected),external_files=len(base['external_files']),actors=593,world_restored_exact=True,production_source_file=s['source_file'],production_source_sha256=s['source_sha256'],map_sha256=s['map_sha256'],built_data_sha256=s['built_data_sha256'],tree_derivatives_exact=18,grass_source_sha256=s['grass_source_sha256'],unassigned_trial_assets=trial,original_material_and_cube_exact=True,production_map_saved=False,launchers_unchanged=True,current_package_receipt_sha256=sha(package),combat_preserved=True,whole_goal_accepted=False);write(H/'preservation.json',pres)
images=[]
for folder,name,role in [('original-water-1','water_detail','original'),('original-bowl-1','bowl_waterline','original'),('candidate-water-2','water_detail','refreshed'),('candidate-bowl-1','bowl_waterline','refreshed'),('frozen-old-water-1','water_detail','fixed_time_original'),('frozen-new-water-1','water_detail','fixed_time_refreshed')]:
 p=B/('aaa49-'+folder)/(name+'.png');target=A/(p.parent.name+'-'+p.name);shutil.copy2(p,target);images.append(dict(source=str(p),file=target.name,sha256=sha(target),actually_viewed=True,role=role))
next_action='''Inspect the beach-to-water transition at actual beach, close shoreline and float-height
views against compact references1/6. Read shore-finish-v001, shore-contact-v002,
beach-occlusion-v001 and beach-tufts-v002 AUTHORING before changes: earlier wet-band,
stone-contact and thin-grass defects were already addressed. Inspect the current terrain
material slots/height/slope and sand/gravel scale to identify the largest remaining
shoreline mismatch, then choose one coherent source or local-material correction.
Do not resume reflection-refresh, global radiance or disconnected submerged-rock trials.
Preserve approved cliffs/materials, existing tree prototypes/wind, water and all route/
turning/depth/jetty envelopes. Broader seabed structure and foliage cost remain open.'''
review=dict(decision='reject_refresh_restore_production',native_visual_cycles=1,comparison='Same1024-face offline capture at original position; same live shader except cube pointer. Additional42-second comparator pair removes ripple-time variation.',actually_viewed=images,reference_images_actually_viewed=['docs/reference/new-island-compact-arch-2026-09-13/photo-1.jpg','docs/reference/new-island-compact-arch-2026-09-13/photo-6.jpg'],observations=['Animated water/bowl comparisons show no compelling art improvement.','Same-time water comparison retains the same broad turquoise shapes and limestone highlights.','Lower-water ROI mean channel difference0.4483/255,95th-percentile max channel difference3/255, only0.697percent pixels differ by more than8/255; temporal rendering/dynamic foliage remain possible contributors.','Outdated cube refresh is not a useful correction for the remaining broad flat appearance in these views; do not promote merely for freshness.'],invalid_capture='aaa49-candidate-water-1 was still Original after failed selection; excluded from candidate comparison.',next=next_action,whole_goal_accepted=False);write(H/'visual-review.json',review)
folders=[('native/'+p.name,p) for p in sorted(B.glob('aaa49-*'))]+[('controls/'+p.name,p) for p in sorted((R/'gates/mcp').glob('aaa49-*')) if not p.name.endswith('checkpoint')];entries=[];archive=A/'raw-evidence.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for prefix,folder in folders:
  for p in sorted(folder.rglob('*')):
   if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
    name=prefix+'/'+p.relative_to(folder).as_posix();z.write(p,name);entries.append(dict(file=name,bytes=p.stat().st_size,sha256=sha(p)))
with zipfile.ZipFile(archive) as z:
 assert len(z.namelist())==len(entries)==len(set(z.namelist())) and z.testzip() is None
 for e in entries:assert hashlib.sha256(z.read(e['file'])).hexdigest()==e['sha256']
write(A/'evidence-manifest.json',dict(result='AAA49_REJECTED_EVIDENCE_RETAINED',archive=archive.name,bytes=archive.stat().st_size,sha256=sha(archive),entries=entries,viewed_images=images,whole_goal_accepted=False))
for n in ('visual-review.json','preservation.json','ownership-released.json','frozen-water-difference.json'):shutil.copy2(H/n,A/n)
report=f'''# AAA49 — reflection refresh tested and rejected

The live water still uses Reflection10 from the earlier foliage-normal pass. Refreshing
that static cube from the current AAA48 sky and scene gives no useful visible improvement
in matched water/bowl views. The42-second matched-ripple comparison confirms the water
retains its broad turquoise shapes and limestone highlights. ROI difference is small;
see frozen-water-difference.json. Restore production rather than retain an invisible edit.
This investigation changes the next action; no new production art is claimed.

One reflection revision tested. Offline capture: original position[243669.6,324892.8,100]cm,
1024px faces, sea hidden, continuous capture disabled. Temporary capture actor removed.
Candidate preserves all water nodes/settings/parameters/overrides; only its static cube
pointer changes. Two extra comparator parents/instances set the same seven time inputs
to42seconds. Eight saved native assets remain UNASSIGNED, pinned in preservation.json.

Initial inspection used unavailable render-target override_format and failed before
mutation. Save-capture created/compiled assets successfully, but the verifier assumed
the common graph observer included TextureObject.texture. It does not. Verification
now checks every TextureObject binding directly in addition to exact enumerated graph,
flags and parameters. Original/candidate graph signatures therefore match despite
different cube pointers; signature alone cannot prove this property. No recapture needed.
Selection before verification failed; candidate-water-1 is actually Original and excluded.

All593 original actor fields restored;223 protected/31 external files exact. Original
water assets/cube, accepted cliffs, sky, tree/grass source, source master, combat and
navigation preserved. Map{s['map_sha256']}; BuiltData{s['built_data_sha256']} unchanged.
No map save/package/launcher changes. Both launchers remain AAA48 sky-composition-1.
Unreal19884 closed, all owners/listeners released. No Blender source mutation.
{len(entries)} raw entries individually SHA-verified; six actual native images viewed.
No new performance/motion/cook campaign for this rejected visual candidate.
NI-AAA ACTIVE and unfinished; no played/headset/user/final-quality acceptance.
ReefBed02 remains parked at source2/3/native3/3; those counts are not reset.

## Next action

{next_action}

Scoped proof: gates/mcp/aaa49-water-sky-checkpoint/checkpoint-head-verified.json.
'''
shutil.copy2(H/'AUTHORING.md',H/'INVESTIGATION.md');(H/'AUTHORING.md').write_text(report);(A/'README.md').write_text(report+'\n![Original at42seconds](aaa49-frozen-old-water-1-water_detail.png)\n\n![Refreshed at42seconds](aaa49-frozen-new-water-1-water_detail.png)\n')
q=R/'docs/goals/GAME-STATE.md';t=q.read_text();a=t.index('**Current AAA48 /');t=t[:a]+f'''**Current AAA49 / reflection refresh rejected; AAA48 remains delivered.**
Investigative PROGRESS: matched-time evidence redirects work to shoreline integration.
[Review/evidence](../audits/new-island/2026-09-20-water-sky/README.md). NI-AAA ACTIVE.
One refresh of six 1024-pixel cube faces tested against Reflection10; same-time pair shows no useful
visible improvement. Original593actor fields restored;223protected/31external exact.
Eight compiled assets saved unassigned; no map/package/launcher changes. Unreal19884
closed and all owners/listeners released. Read water-sky-v001/AUTHORING.md.
TextureObject bindings now verified directly; common graph signature omits those fields.
{len(entries)}raw records/six viewed images retained. Source and AAA48 map/sky remain exact.
Proof: gates/mcp/aaa49-water-sky-checkpoint/checkpoint-head-verified.json.

**Next:** {next_action}
ReefBed02 remains parked at source2/3/native3/3. Full NI-AAA remains unfinished.

'''+t[a:].replace('**Current AAA48 /','**Delivered AAA48 /',1);t=t.replace('AAA48 sky delivered; AAA47 pilot remains rejected.','AAA49 reflection study rejected; AAA48 sky delivered.');q.write_text(t)
q=R/'docs/goals/NEW-ISLAND-PROMPT.md';t=q.read_text();a=t.index('Current checkpoint:');b=t.index('```text',a);t=t[:a]+'''Current checkpoint: **AAA49 reflection refresh rejected**, AAA48 remains delivered.
Read GAME-STATE and water-sky-v001/AUTHORING.md. Same-time capture comparison showed
no useful improvement. Original593actor fields,223protected/31external hashes exact.
Eight saved unassigned study assets. No map/package/launcher changes; all owners released.
NI-AAA remains ACTIVE. OriginalReflection10 and newRegionalSky01 remain production.

Next: '''+next_action+'\n\n'+t[b:];q.write_text(t)
q=R/'.gitattributes';t=q.read_text();marker='\n# AAA49 rejected reflection refresh and matched-time evidence\n';assert marker not in t;t+=marker
for folder in ('artifacts/islands/island_02/water-sky-v001','docs/audits/new-island/2026-09-20-water-sky'):
 t+=folder+'/** -text whitespace=cr-at-eol\n'
 for ext in ('gz','png','zip'):t+=folder+'/*.'+ext+' filter=lfs diff=lfs merge=lfs -text\n'
q.write_text(t);print(json.dumps(dict(result=pres['result'],raw_entries=len(entries),viewed_images=6,goal='ACTIVE',production_restored=True)))
