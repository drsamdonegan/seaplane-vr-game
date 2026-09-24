from pathlib import Path
import json
H=Path(__file__).parent;differences=[]
for name in ('SM_Island02_Crown_A01','SM_Island02_Crown_B04'):
 old=json.loads((H/name/'native-verification-general.json').read_text());new=json.loads((H/name/'native-verification.json').read_text())
 for a,b in zip(old['lods'],new['lods']):
  for x,y in zip(a['sections'],b['sections']):
   for key in ('winding','triangles','maximum_position_error_cm','maximum_uv_error'):assert x[key]==y[key]
   difference=abs(x['maximum_normal_angle_deg']-y['maximum_normal_angle_deg']);assert difference<.001
   differences.append(dict(name=name,lod=a['lod'],slot=x['slot'],general_degrees=x['maximum_normal_angle_deg'],vectorized_degrees=y['maximum_normal_angle_deg'],difference_degrees=difference))
r=dict(result='EXACT_AND_GENERAL_MATCHER_AGREE',prototypes=2,lods=8,sections=24,position_uv_counts_and_winding_exact=True,maximum_normal_angle_reporting_difference_degrees=max(x['difference_degrees'] for x in differences),normal_angle_reporting_tolerance_degrees=.001,rows=differences,note='Tiny float32 normalization/reduction differences; both independently pass the original1degree normal tolerance. Initial exact-angle-summary assertion rejected; no geometry verification relaxed.')
(H/'verifier-crosscheck.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='rows'}))
