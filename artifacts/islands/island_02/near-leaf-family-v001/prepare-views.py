"""Use inspected native instance transforms and each original source's exposed leaves."""
from pathlib import Path
import json,re,numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent
instances=json.loads((H/'review-instances.json').read_text());inputs=json.loads((H/'family-inputs.json').read_text());views={}
for suffix in ['A01','B04','R05']:
 name='SM_Island02_Crown_'+suffix;row=next(r for r in instances if r['name']==name);spec=next(r for r in inputs if r['name']==name)
 text=re.search(r'Rotation=\(([^\)]+)\)',row['transform']).group(1);q={k:float(v) for k,v in re.findall(r'([XYZW])=([^,]+)',text)};x,y,z,w=[q[k] for k in 'XYZW']
 rotation=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
 export=json.loads(Path(spec['source_export']).read_text())['rows'][0];a=np.load(R/export['arrays']);triangles=(a['vertices_cm'][a['faces'][a['material_indices']==1]]*[1,-1,1]).mean(axis=1);points=(triangles*np.array(row['scale']))@rotation.T+np.array(row['position']);target=points[np.argmax(points[:,1])]
 views[suffix.lower()]=dict(position_cm=(target+[0,220,25]).tolist(),target_cm=target.tolist(),instance_index=row['index'],component=spec['component'],scope='North-facing exposed leaf detail on inspected pilot instance')
(H/'views.json').write_text(json.dumps(views,indent=2)+'\n');print(json.dumps(views,indent=2))
