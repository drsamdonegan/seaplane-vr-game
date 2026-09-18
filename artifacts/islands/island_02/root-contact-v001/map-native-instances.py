"""Map every source plant to the exact saved LagoonLight01 HISM instance."""
from pathlib import Path
import numpy as np,json,gzip,math,hashlib
H=Path(__file__).parent;P=H.with_name('lagoon-light-v001');world_path=P/'study-world.json.gz';world=json.loads(gzip.decompress(world_path.read_bytes()));proposal=json.loads((H/'proposal.json').read_text());q=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())['world_transform'];yaw=math.radians(q['yaw_deg']);R=np.array([[math.cos(yaw),-math.sin(yaw),0],[math.sin(yaw),math.cos(yaw),0],[0,0,1]]);F=np.diag([1,-1,1]);origin=np.array(q['location_cm']);native=[]
for ak,a in world['actors'].items():
    if not a['label'].startswith('Island02_Canopy_'):continue
    for ck,c in a['components'].items():
        if 'instance_count' not in c:continue
        assert c['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.]
        assert c['instance_custom_data_sha256']==hashlib.sha256(b'[]').hexdigest()
        for index,t in enumerate(c['instance_local_transforms']):native.append(dict(actor=ak,component=ck,label=a['label'],mesh=c['mesh'],index=index,transform=t))
assert len(native)==822;positions=np.array([r['transform'][:3] for r in native]);used=set();records=[]
for row in proposal['rows']:
    M=np.array(row['matrix']);p=origin+100*(R@F@M[:3,3]);d=np.linalg.norm(positions-p,axis=1);i=int(d.argmin());assert d[i]<.01 and i not in used,(row['id'],d[i]);used.add(i);n=native[i];t=n['transform'];x,y,z,w=t[3:7];rotation=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);actual=rotation@np.diag(t[7:10]);expected=R@F@M[:3,:3]@F;error=float(abs(actual-expected).max());assert error<2e-6,(row['id'],error)
    records.append(dict(id=row['id'],name=row['name'],**n,position_error_cm=float(d[i]),basis_error=error,width_delta=row['shrink']-1.,depth_local_cm=row['depth_local_m']*100,changed=bool(row['trials'])))
report=dict(result='ALL822_SOURCE_TO_SAVED_HISM_MATCHED',source='proposal.json',world_sha256=hashlib.sha256(world_path.read_bytes()).hexdigest(),instances=len(records),groups=len({r['component'] for r in records}),changed=sum(r['changed'] for r in records),maximum_position_error_cm=max(r['position_error_cm'] for r in records),maximum_basis_error=max(r['basis_error'] for r in records),runtime_modified=False,rows=records)
(H/'native-instance-map.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
