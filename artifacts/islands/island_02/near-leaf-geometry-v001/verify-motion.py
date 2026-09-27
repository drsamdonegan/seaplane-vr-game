"""Check actual sparse native captures against the declared moving camera path."""
from pathlib import Path
import hashlib,json,numpy as np
H=Path(__file__).parent
views=json.loads((H/'views.json').read_text());a=np.array(views['crown']['position_cm']);b=np.array(views['leaf']['position_cm']);target=np.array(views['leaf']['target_cm']);d=b-a;rows=[]
for kind in ['baseline','candidate']:
 folder=H/('aaa187-motion-'+kind);receipt=json.loads((folder/'result.json').read_text());assert receipt['result']=='NEAR_LEAF1_MOTION_RESTORED' and not receipt['restore_errors'];frames=json.loads((folder/'capture-times.json').read_text());proof=[]
 for f in frames:
  p=np.array([f['cameraLocation'][k] for k in ['x','y','z']]);fraction=float((p-a)@d/(d@d));error=float(np.linalg.norm(p-(a+np.clip(fraction,0,1)*d)));assert error<.02
  delta=target-p;pitch=np.degrees(np.arctan2(delta[2],np.linalg.norm(delta[:2])));yaw=np.degrees(np.arctan2(delta[1],delta[0]));rotation=f['cameraRotation'];assert abs(rotation['pitch']-pitch)<.001 and abs(rotation['yaw']-yaw)<.001 and abs(rotation['roll'])<.001
  assert hashlib.sha256((folder/(f['name']+'.png')).read_bytes()).hexdigest()==f['sha256'];proof.append(dict(name=f['name'],fraction=fraction,path_error_cm=error))
 assert len(proof)==24 and min(p['fraction'] for p in proof)<.05 and max(p['fraction'] for p in proof)>.98
 rows.append(dict(kind=kind,frames=proof,engine_samples=len(receipt['samples']),restored=True))
report=dict(result='SPARSE_NATIVE_MOVING_CAMERAS_VERIFIED',runs=rows,scope='48 sparse native frames during two real 12-second editor camera moves. Review covers only explicitly listed samples; no continuous-video, timing, gameplay or VR acceptance.')
(H/'motion-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(result=report['result'],frames=48)))
