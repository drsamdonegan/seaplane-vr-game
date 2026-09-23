from pathlib import Path
import json,shutil,csv,hashlib
H=Path(__file__).parent;R=H.parents[3];P=H.with_name('volume-delivery-v001');Q=H.with_name('beach-output-v001')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
perf=read(H/'performance.json');assert perf['result']=='COMPLETE_3600_FRAME_OVERHEAD_ABBA_DATA'
tail=[]
for profile in perf['profiles']:
 data=list(csv.reader((H/profile['file']).open(newline='',encoding='utf-8-sig')));header=data[-2];rows=data[1:-2];ix=header.index('GPUTime')
 for i in sorted(range(len(rows)),key=lambda i:float(rows[i][ix]),reverse=True)[:5]:
  tail.append(dict(stage=profile['index'],material=profile['material'],row=i,values={k:float(rows[i][j]) for j,k in enumerate(header) if k in ('FrameTime','GameThreadTime','RenderThreadTime','GPUTime') or k.startswith('GPU/')}))
write(H/'overhead-tail-rows.json',tail)
write(H/'candidate-status.json',dict(result='SHALLOW_BLEND_01_QUALIFIED_FOR_DELIVERY',signature=read(Q/'ShallowBlend01.json')['signature'],visual_evidence=str(Q/'REVIEW.md'),cost_evidence=str(H/'performance.json'),decision='900-frame ABBA does not reproduce consistent candidate p95 regression; medians11.56..11.64ms for both. Prior240-frame result and all3600 current rows retained. Candidate188.81ms outlier remains unexplained; no pacing/90Hz approval. Visual benefit and unchanged normal cost support scoped delivery.',allowed_change='Only terrain material slots1/3',whole_goal_accepted=False))
shutil.copy2(H/'native-pilot.py',H/'cost-native-pilot.py');shutil.copy2(H/'promotion-native.py',H/'native-pilot.py')
for name in ('operate.py','build-owned.ps1','verify-cook.py','record-build.py','reverify-package.py','select-build.py','verify-selection.py','prepare-runtime.py','capture-runtime.ps1','summarize-runtime.py','verify-runtime-startup.py','check-combat-startup.py','capture-fresh.py'):
 if not (P/name).exists():continue
 s=(P/name).read_text().replace('new-island-coherent-volume-1','new-island-shallow-blend-1').replace('runtime-coherent-volume-review-1','runtime-shallow-blend-review-1').replace('aaa173','aaa176').replace('VOLUME_DELIVERY1_','BEACH_DELIVERY1_')
 if name=='verify-cook.py':
  s=s.replace("H.glob('texture-bindings-*.json')","H.with_name('volume-delivery-v001').glob('texture-bindings-*.json')")
  s=s.replace("missing=sorted(required-set(cooked))", "blend=read(H.with_name('beach-output-v001')/'ShallowBlend01.json');include(blend['parent']);include(blend['material'])\nfor texture in blend['texture_bindings'].values():include(texture)\nmissing=sorted(required-set(cooked))")
 if name=='select-build.py':
  s=s.replace("read(H.with_name('arch-transmission-v001')/'candidate-status.json')['result']=='COHERENT_VOLUME_01_QUALIFIED_FOR_DELIVERY'", "read(H/'candidate-status.json')['result']=='SHALLOW_BLEND_01_QUALIFIED_FOR_DELIVERY'")
  s=s.replace('Qualified CoherentVolume01 entrance water delivered.', 'Qualified ShallowBlend01 beach shoreline delivered.').replace('ABBA water cost','ABBA beach cost')
 if name=='capture-fresh.py':
  s=s.replace("view='frame20'", "view='shore_float'").replace('fresh-arch-foot','fresh-shoreline')
 (H/name).write_text(s)
# Whole-world comparison independent of the editor helper, invoked after promotion.
for name in ('verify-world-diff.py',):
 if (P/name).exists():print('Prior optional helper:',name)
print('Exact candidate qualified; delivery helpers ready')
