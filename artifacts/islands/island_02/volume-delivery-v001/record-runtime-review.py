from pathlib import Path
import json,hashlib,csv
H=Path(__file__).parent;R=H.parents[3];run=R/'gates/journey-package/runtime-coherent-volume-review-1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=read(run/'metrics.json');assert m['result']=='PACKAGED_FIXED_CAMERA_METRICS_VERIFIED'
notes=dict(inside='The bright branching caustic pattern remains visible on the right lower cliff. Through the arch, the distant home island and sky are visible. The earlier straight pale quadrilateral is absent; a rippled arch/sky reflection remains. Submerged rounded rock is visible through turquoise water. No final overall art acceptance.',down='The submerged rounded arch support blends into the bed. Underwater rock detail and small stones remain visible to the right, with dark arch reflection on the left. No straight pale water quadrilateral or serrated bright junction strip observed. Pale cliff caustics remain.',entrance_taxi='Natural rock arch, tree canopy, shaded entrance and inner lagoon remain intact. Entrance water reads as a turquoise passage with rippled cliff reflections; no obvious missing surface or new obstruction observed. This camera view is not a driven taxi test.',home_water='The red seaplane, home jetty, foreground leaves, pale beach and grasses remain visible. Fine water ripples and clear green-blue shallows remain. No obvious new home appearance regression observed.')
assert set(notes)=={v['view']['name'] for v in m['views']}
r=dict(result='PACKAGED_INTEGRATED_VISUALLY_REVIEWED',opened_frames={n:dict(sha256=sha(run/(n+'.png')),finding=v) for n,v in notes.items()},package_sha256=m['package_sha256'],map_sha256=m['map_sha256'],scope='Four actual1600x900mono packaged originals opened. H172 retains qualified sparse motion and ABBA evidence. Not played/stereo/final user acceptance.',whole_goal_accepted=False)
(run/'visual-review.json').write_text(json.dumps(r,indent=2)+'\n')
spikes=[]
for name in notes:
 p=run/'User/Saved/Profiling/CSV'/(run.name+'-'+name+'.csv');data=list(csv.reader(p.open(newline='',encoding='utf-8-sig')));head=data[-2];rows=data[1:-2]
 for i,row in enumerate(rows):
  values={k:float(row[head.index(k)]) for k in ('FrameTime','GPUTime','GameThreadTime','RenderThreadTime')}
  if max(values.values())>50:spikes.append(dict(view=name,row_index=i,values=values,events={head[j]:v for j,v in enumerate(row) if 'event' in head[j].lower() and v}))
t=dict(result='CURRENT_FOUR_VIEW_TIMINGS_RECORDED',frames_per_view=600,views={v['view']['name']:{k:v['statistics'][k] for k in ('GPUTime','FrameTime')} for v in m['views']},spikes_over50ms=spikes,scope='All2400stationary rows retained and camera pose verified. MonoD3D11SM5; no paired performance improvement claim or VR90 pass. Down-view hitch retained; cause not established in this delivery, must not infer CSV initialization from prior editor study. No concurrent GPU owner during capture.',whole_goal_accepted=False)
(H/'timing-review.json').write_text(json.dumps(t,indent=2)+'\n');print(json.dumps(dict(visual=r['result'],spikes=[{k:v for k,v in x.items() if k!='events'} for x in spikes])))
