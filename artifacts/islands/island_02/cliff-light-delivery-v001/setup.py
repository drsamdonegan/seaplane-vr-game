from pathlib import Path
import json,subprocess,shutil
R=Path.cwd();H=R/'artifacts/islands/island_02/cliff-light-delivery-v001';P=H.with_name('beach-delivery-v001');Q=H.with_name('cliff-light-coverage-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
b=read(Q/'baseline.json');b.update(parent=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),previous_turn='progress: AAA178 qualified one softer cliff-light coverage material with native motion and comparative cost');write(H/'baseline.json',b)
q=read(Q/'Coverage01.json');assert read(Q/'visual-review.json')['decision']=='retain_for_in_place_delivery_with_current_package_verification';assert read(Q/'performance.json')['result']=='COMPLETE_7200_FRAME_CLIFF_COVERAGE_ABBA_DATA'
write(H/'candidate-status.json',dict(result='COVERAGE_01_QUALIFIED_FOR_DELIVERY',signature=q['signature'],visual=str(Q/'visual-review.json'),cost=str(Q/'performance-review.json'),motion=[str(Q/(k+'-verified.json')) for k in ('control','trial')],limitations='Trial standalone exit code was unobserved; current packaged delivery needs its own observed zero exit. No final pacing/stereo/user approval.',allowed_change='Only terrain slot0',whole_goal_accepted=False));shutil.copy2(Q/'Coverage01.json',H/'Coverage01.json');shutil.copy2(Q/'views.json',H/'views.json')
for name in ['native-pilot.py','operate.py','build-owned.ps1','verify-cook.py','record-build.py','reverify-package.py','select-build.py','verify-selection.py','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','check-combat-startup.py','capture-fresh.py','verify-world-diff.py','restore-build-logs.ps1']:
 s=(P/name).read_text(encoding='utf-8').replace('new-island-shallow-blend-1','new-island-cliff-coverage-1').replace('runtime-shallow-blend-review-1','runtime-cliff-coverage-review-1').replace('aaa176','aaa179').replace('BEACH_DELIVERY1_','LIGHT_DELIVERY1_')
 if name=='native-pilot.py':
  s=s.replace("P=H.with_name('volume-delivery-v001');Q=H.with_name('beach-output-v001');KEY='_island02_beach_promotion1'","P=H.with_name('beach-delivery-v001');Q=H.with_name('cliff-light-coverage-v001');KEY='_island02_light_promotion1'").replace('aaa179-beach-delivery-native-','aaa179-light-delivery-native-').replace('ShallowBlend01.json','Coverage01.json').replace('SHALLOW_BLEND_01_QUALIFIED_FOR_DELIVERY','COVERAGE_01_QUALIFIED_FOR_DELIVERY').replace('JourneyBeforeShallowBlend','JourneyBeforeCliffCoverage').replace('(1,3)','(0,)').replace('Only two beach material slots changed','Only cliff material slot0 changed').replace('SHALLOW_BLEND_PRODUCTION_SAVED_REOPENED','CLIFF_COVERAGE_PRODUCTION_SAVED_REOPENED').replace('beach_material=mi.get_path_name(),beach_graph_signature','cliff_material=mi.get_path_name(),cliff_graph_signature').replace('beach-texture-bindings-','cliff-texture-bindings-').replace('ALL_BEACH_TEXTURE_BINDINGS_EXACT','ALL_CLIFF_TEXTURE_BINDINGS_EXACT')
  a=s.index("    saved['packages']={p:d");z=s.index("    for key in ('package'",a);s=s[:a]+"    saved['packages'].update(q['packages']);assert len(saved['packages'])==33\n"+s[z:]
  s=s.replace('beach material; change only terrain slots1/3','cliff material; change only terrain slot0').replace('BEACH_DELIVERY_','LIGHT_DELIVERY_')
 if name=='verify-world-diff.py':s=s.replace("P=H.with_name('volume-delivery-v001')","P=H.with_name('beach-delivery-v001')").replace('ShallowBlend01.json','Coverage01.json').replace('(1,3)','(0,)').replace('ONLY_TWO_BEACH_SLOTS_CHANGED','ONLY_CLIFF_SLOT_ZERO_CHANGED').replace('slots=[1,3]','slots=[0]')
 if name=='verify-cook.py':
  a=s.index("cliff=read(H.with_name('beach-light-delivery-v001')");z=s.index("for texture in read(H.with_name('reflected-caustics-v001')",a)
  s=s[:a]+"cliff=read(H/'Coverage01.json');include(cliff['parent']);include(cliff['material']);include(read(H.with_name('reflected-caustics-v001')/'recipe.json')['atlas'])\nfor path,digest in cliff['packages'].items():\n required.add('SeaplaneVR/Content/'+path.split('unreal/SeaplaneVR/Content/',1)[1]);assert sha(R/path)==digest\nfor texture in cliff['texture_bindings'].values():include(texture)\n"+s[z:]
 if name=='select-build.py':
  s=s.replace('SHALLOW_BLEND_01_QUALIFIED_FOR_DELIVERY','COVERAGE_01_QUALIFIED_FOR_DELIVERY').replace('Qualified ShallowBlend01 beach shoreline delivered.','Qualified Coverage01 reflected cliff light delivered.').replace('sampled motion and ABBA beach cost','consecutive native motion and comparative cliff shader cost')
  insert="motion=read(H/'packaged-motion-verified.json');assert motion['per_frame_csv_sequence_exact'] and motion['native_exit_code_verified']\n"
  s=s.replace("assert read(H/'fresh-verification.json')",insert+"assert read(H/'fresh-verification.json')")
 if name=='capture-fresh.py':s=s.replace("view='shore_float'","view='west'").replace('fresh-shoreline','fresh-cliff')
 if name=='restore-build-logs.ps1':s=s.replace('artifacts/islands/island_02/beach-delivery-v001','artifacts/islands/island_02/cliff-light-delivery-v001')
 if name=='verify-selection.py':s=s.replace('all31 selected','all33 selected')
 if name=='capture-runtime.ps1':
  s=s.replace('AddSeconds(300)','AddMinutes(20)').replace("if($live.ExecutablePath -ne $exe){throw 'Unexpected process owner'}\n  Stop-Process -Id $process.Id\n  throw 'Owned capture deadline; evidence preserved'", "if([IO.Path]::GetFullPath($live.ExecutablePath) -ne [IO.Path]::GetFullPath($exe)){throw 'Unexpected process owner'}\n  throw 'Observation deadline; owned process remains live. Poll same PID before any restart.'")
 (H/name).write_text(s,encoding='utf-8')
# Same exact preservation scope; no storage-offload operation occurs in this delivery.
s=(P/'verify-preservation.py').read_text(encoding='utf-8').replace('ShallowBlend01.json','Coverage01.json').replace('JourneyBeforeShallowBlend','JourneyBeforeCliffCoverage').replace('slots1/3','slot0');a=s.index("for directory in read(H/'storage-offload.json')");z=s.index("r=dict(result=",a);s=s[:a]+s[z:];(H/'verify-preservation.py').write_text(s,encoding='utf-8')
rows=[]
for path,digest in b['unrelated'].items():
 dest=H/'preserved'/path;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(R/path,dest);rows.append(dict(path=path,sha256=digest))
write(H/'unrelated-before.json',rows)
p=R/'scripts/game/new_island_rock_patch_native.py';s=p.read_bytes();needle=b"    if mode.startswith('LIGHT_COVERAGE1_'):";assert s.count(needle)==1;s=s.replace(needle,b"    if mode.startswith('LIGHT_DELIVERY1_'):\n        sub='cliff-light-delivery-v001';mode=mode.removeprefix('LIGHT_DELIVERY1_')\n    elif mode.startswith('LIGHT_COVERAGE1_'):");p.write_bytes(s)
for p in H.glob('*.py'):compile(p.read_text(encoding='utf-8'),str(p),'exec')
print('H179 delivery prepared: exact Coverage01; only slot0; current package protected')
