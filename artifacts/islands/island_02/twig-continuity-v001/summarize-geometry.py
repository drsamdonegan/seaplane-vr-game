"""Aggregate existing source/native proofs without repeating geometry work."""
from pathlib import Path
import json
H=Path(__file__).parent
def read(p):return json.loads(p.read_text())
specs=read(H/'variants.json')['variants'];rows=[];sections=[];bounds=[]
for spec in specs:
 p=H/spec['name'];source=read(p/'manifest.json');native=read(p/'native-verification.json');imp=read(p/'native-import.json')
 assert source['result']=='TWIG_VARIANT_SAVED_REOPENED' and native['result']=='TWIG_SOURCE_NATIVE_PASS'
 assert all(x['retained_geometry_uv_roles_exact'] and x['maximum_normal_delta']==0 for x in source['lods'])
 assert [x['removed_triangles'] for x in source['lods']]==[249,231,231,231]
 for lod in native['lods']:sections.extend(lod['sections'])
 change=imp.get('bounds_restoration',{})
 if any(change.get('positive_extension_delta_cm',[])+change.get('negative_extension_delta_cm',[])):bounds.append(dict(name=spec['name'],restoration=change))
 rows.append(dict(name=spec['name'],instances=spec['instances'],source_sha256=source['blend_sha256'],source_result=source['result'],native_result=native['result']))
assert len(rows)==18 and sum(x['instances'] for x in rows)==573
record=dict(result='ALL_MATURE_TREE_DERIVATIVES_VERIFIED',variants=rows,prototypes=18,instances=573,lods_per_prototype=4,all_leaf_and_bark_faces_retained=True,remaining_source_attributes_exact=True,source_native_triangle_corners_verified=sum(x['triangles']*3 for x in sections),maximum_position_error_cm=max(x['maximum_position_error_cm'] for x in sections),maximum_uv_error=max(x['maximum_uv_error'] for x in sections),maximum_normal_angle_deg=max(x['maximum_normal_angle_deg'] for x in sections),original_bounds_restorations=bounds,scope='Source surfaces exact except declared isolated twig removals. Packed native normals retain the established one-degree import tolerance; every oriented triangle corner is checked.')
(H/'geometry-summary.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:v for k,v in record.items() if k not in ('variants','original_bounds_restorations')}))
