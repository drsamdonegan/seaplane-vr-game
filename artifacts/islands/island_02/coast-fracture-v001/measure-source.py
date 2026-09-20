from pathlib import Path
import numpy as np,json,hashlib
H=Path(__file__).parent;P=H.with_name('coast-transition-v001')
old=np.load(P/'native-expectations.npz');new=np.load(H/'native-expectations.npz');v=new['vertices_cm'];w=old['vertices_cm'];f=new['triangles']
assert np.array_equal(f,old['triangles']) and np.array_equal(v[:,:2],w[:,:2]);assert np.array_equal(v[::65],w[::65]) and np.array_equal(v[64::65],w[64::65])
delta=(v[:,2]-w[:,2])/100;corridor=(abs(v[:,0])<2400)&(v[:,1]<10500)
assert v[:,2].max()<=-150 and np.all(v[corridor,2]==-4600)
report=dict(result='COAST_FRACTURE_SOURCE_SCOPE_PASS',triangles=len(f),xy_exact=True,topology_exact=True,inner_outer_boundaries_exact=True,changed_heights=int(np.count_nonzero(delta)),maximum_raise_m=float(delta.max()),maximum_lower_m=float(delta.min()),highest_point_m=float(v[:,2].max()/100),lowest_point_m=float(v[:,2].min()/100),entrance_highest_m=float(v[corridor,2].max()/100),scope='Entire new shelf vertex/topology comparison to02; accepted terrain is a separate unchanged source. Vertex corridor proof is not aircraft clearance.')
(H/'source-scope.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
samples=[v[f[i*128+j*2]].mean(0).tolist() for i in range(0,720,20) for j in (8,34)]
(H/'collision-samples.json').write_text(json.dumps([[x/100,y/100,z/100] for x,y,z in samples],indent=2)+'\n')
