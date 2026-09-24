"""Compare current native profiles with the accepted AAA51 source profiles."""
from pathlib import Path
import json,math
H=Path(__file__).parent
rows=json.loads((H/'native-profiles.json').read_text())['rows']
source=json.loads((H.with_name('shoreline-form-v001')/'proposal-profiles.json').read_text())
sections=[];errors=[]
for x in sorted(set(q['x'] for q in rows)):
 hits=[q for q in rows if q['x']==x and q['hit']['blocking_hit']]
 samples=[dict(y=q['y'],z_m=q['hit']['impact_point_cm'][2]/100,slope_deg=math.degrees(math.acos(max(-1,min(1,q['hit']['impact_normal'][2]))))) for q in hits]
 pair=next((a for a in source if a['x']==x),None)
 if pair:
  for q in hits:
   old=next((a for a in pair['samples'] if abs(a['y']-q['y'])<1e-6),None)
   if old and old['after'] is not None:errors.append(abs(q['hit']['impact_point_cm'][2]-old['after']*100))
 sections.append(dict(x=x,samples=samples,near_water=[q for q in samples if -.5<=q['z_m']<=1.2]))
result=dict(result='PROFILE_ANALYSIS',sections=sections,source_native_comparisons=len(errors),maximum_height_error_cm=max(errors),scope='Actual complex hit triangle normals at 0.5m sampling, not a continuous slope bound. Missing hits include high cliff areas above the ray start at8m. Props/water ignored.')
(H/'profile-analysis.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='sections'}))
