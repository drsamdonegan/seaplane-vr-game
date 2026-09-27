from pathlib import Path
import hashlib,json
H=Path(__file__).parent;R=H.parents[3]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
a={r['label']:r for r in read(H/'plant-survey.json')};pie=read(H/'pie-survey.json');rows=[]
for r in pie['rows']:
 old=a[r['label']];assert old['poses']==r['poses'] and old['bounds']==r['bounds'] and old['instances']==r['instances']
 proof=old['bounds_check'];assert 'error' not in proof
 rows.append(dict(label=r['label'],instances=r['instances'],poses_and_bounds_exact=True,maximum_editor_bounds_error_cm=proof['maximum_bounds_error_cm'],spatial_queries=len(proof['spatial_queries']),cull_cm=r['cull']))
assert sum(r['instances'] for r in rows)==12
mp=R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';digest=hashlib.sha256(mp.read_bytes()).hexdigest();assert digest==read(H/'before.json')['map_sha256']
assert read(H/'editor-exit.json')['exit_code']==0 and read(H/'aaa219-close-readonly.json')['result']=='READ_ONLY_PLANT_SESSION_CLOSED'
report=dict(result='EDITOR_AND_PIE_PLANT_DATA_MATCH',groups=rows,pie_cvars=pie['cvars'],map_sha256=digest,saved_scene_changed=False,editor_closed=True,flight_tests=False,not_proven=['Packaged instance data and render buffer','Cause of packaged plant absence','Any art correction or delivery'])
(H/'survey-analysis.json').write_text(json.dumps(report,indent=2)+'\n');print('12 retained plants, 72 bounds queries, exact PIE poses; saved map unchanged.')
