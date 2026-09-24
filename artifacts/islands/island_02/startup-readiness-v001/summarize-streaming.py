"""Summarize global cached streaming statistics around the measured views."""
from pathlib import Path
import json,csv
H=Path(__file__).parent;R=H.parents[3];results=[]
for name in ('review-plan.json','approach-plan.json'):
 plan=json.loads((H/name).read_text());run=R/'gates/journey-package'/plan['run']
 rows=list(csv.reader((run/'User/Saved/Profiling/CSV'/(plan['run']+'.csv')).open()))
 header=rows[-2];data=[dict(zip(header,r)) for r in rows[1:-2]]
 elapsed=[0]
 for r in data:elapsed.append(elapsed[-1]+float(r['FrameTime'])/1000)
 for pose in plan.get('telemetry_poses',plan['views']):
  selected=[i for i,r in enumerate(data) if all(abs(float(r['View/Pos'+axis])-pose['position_cm'][j])<.03 for j,axis in enumerate('XYZ'))]
  first,last=selected[0],selected[-1]
  percent=[float(data[i]['TextureStreaming/DesiredDataLoadedPercent']) for i in selected]
  pending=[float(data[i]['TextureStreaming/PendingStreamInData']) for i in selected]
  settle=next((i for i in selected if all(float(data[j]['TextureStreaming/DesiredDataLoadedPercent'])>=99.9 and float(data[j]['TextureStreaming/PendingStreamInData'])==0 for j in range(i,last+1))),None)
  results.append(dict(run=plan['run'],pose=pose['name'],first_csv_row=first,last_csv_row=last,first_pose_capture_s=elapsed[first],global_loaded_percent_range=[min(percent),max(percent)],pending_mib_max=max(pending),first_sustained_global_99_9_and_zero_pending_s=None if settle is None else elapsed[settle]-elapsed[first],settle_csv_row=settle,pose_residence_s=elapsed[last+1]-elapsed[first]))
result=dict(result='GLOBAL_STREAMING_OBSERVATIONS',observations=results,interpretation='UE DesiredDataLoadedPercent is 100*DisplayedStats.WantedMips/(RequiredPool plus NonStreamingMips when GPoolSizeVRAMPercentage is zero). PendingStreamInData is DisplayedStats.PendingRequests in MiB. Cached global statistics, not per-texture resolution or proof every visible texture is complete. PSO counters of -1 are unavailable, not zero misses. Screenshot writes/profiling/deferred-command work perturb timings; no performance acceptance.',engine_source='Engine/Source/Runtime/Engine/Private/Streaming/StreamingManagerTexture.cpp:1988-2001')
(H/'streaming-summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
