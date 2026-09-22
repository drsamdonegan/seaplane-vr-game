"""Retain all samples; report capture-start and subsequent timing separately."""
from pathlib import Path
import csv,json,math,statistics,hashlib,shutil
from PIL import Image
H=Path(__file__).parent;R=H.parents[3];out=R/'gates/journey-package/runtime-waterline-capture-146-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def stats(values,timing=True):
 ordered=sorted(values);s=dict(median=statistics.median(values),p95=ordered[math.ceil(.95*len(ordered))-1],maximum=max(values),maximum_index=values.index(max(values)))
 if timing:s.update(over20ms=sum(x>20 for x in values),over11_111ms=sum(x>1000/90 for x in values))
 return s
assert read(out/'result.json')['result']=='PACKAGED_CAMERA_CAPTURE_PASS';plan=read(out/'review-plan.json');records=[]
view=plan['view'];pitch,yaw,_=map(math.radians,view['rotation_deg']);direction=[math.cos(pitch)*math.cos(yaw),math.cos(pitch)*math.sin(yaw),math.sin(pitch)]
for phase in plan['phases']:
 p=out/'User/Saved/Profiling/CSV'/(out.name+'-'+phase['name']+'.csv');d=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));header=d[-2];rows=d[1:-2];assert len(rows)==phase['frames'];assert d[-1][:2]==['[HasHeaderRowAtEnd]','1'];assert header[:len(d[0])]==d[0]
 def col(k):
  index=header.index(k);v=[float(row[index]) for row in rows];assert all(math.isfinite(x) for x in v);return v
 for j,k in enumerate(['View/PosX','View/PosY','View/PosZ']):assert max(abs(x-view['position_cm'][j]) for x in col(k))<.02
 for j,k in enumerate(['View/ForwardX','View/ForwardY','View/ForwardZ']):assert max(abs(x-direction[j]) for x in col(k))<.001
 metadata=dict(zip(d[-1][::2],d[-1][1::2]));assert metadata['[systemresolution.resx]']=='1600' and metadata['[systemresolution.resy]']=='900';assert metadata['[verbatimrhiname]']=='D3D11'
 keys=['FrameTime','GPUTime','GameThreadTime','RenderThreadTime','RHIThreadTime','GPU/Basepass','GPU/ShadowDepths','GPU/Postprocessing','CsvProfiler/NumTimestampsProcessed','CsvProfiler/ProcessCSVStats'];columns={k:col(k) for k in keys}
 ts=columns['CsvProfiler/NumTimestampsProcessed'];assert (max(ts)>80000) if phase['benchmark'] else (max(ts)<2000)
 record=dict(phase=phase,sha256=sha(p),metadata=metadata,full={k:stats(v,'NumTimestamps' not in k) for k,v in columns.items()},first8={k:v[:8] for k,v in columns.items()},after_first8={k:stats(v[8:],'NumTimestamps' not in k) for k,v in columns.items()},note='First8comparison is diagnostic only; full samples and maxima are retained. No discarded hitch/pacing pass.');records.append(record);shutil.copyfile(p,H/p.name)
with Image.open(out/'waterline.png') as im:assert im.size==(1600,900)
r=dict(result='WATERLINE_CAPTURE_ABA_VERIFIED',same_actual_camera_all_frames=True,total_frames=sum(q['phase']['frames'] for q in records),phases=records,scope=plan['scope'],whole_goal_accepted=False)
(H/'timing-analysis.json').write_text(json.dumps(r,indent=2)+'\n')
for name in ['review-plan.json','launch.json','result.json','game.log','waterline.png']:shutil.copyfile(out/name,H/name)
shutil.copyfile(out/'Binaries/commands.txt',H/'commands.txt')
print(json.dumps({q['phase']['name']:{k:q['full'][k] for k in ['FrameTime','GPUTime','CsvProfiler/NumTimestampsProcessed']} for q in records},indent=2))
