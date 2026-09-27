from pathlib import Path
import json,hashlib,numpy as np
H=Path(__file__).parent;rows=[]
for variant in ['baseline','pilot']:
 folder=H/('aaa190-motion-'+variant);r=json.loads((folder/'result.json').read_text());captures=json.loads((folder/'capture-times.json').read_text());assert r['result']=='DISTANT_BRANCH1_MOTION_RESTORED' and not r['error'] and not r['restore_errors'];start=np.array(r['start_world_cm']);end=np.array(r['end_world_cm']);samples=np.array([x['position_cm'] for x in r['samples']]);checks=[]
 for c in captures:
  p=folder/(c['name']+'.png');assert hashlib.sha256(p.read_bytes()).hexdigest()==c['sha256'];xyz=np.array([c['cameraLocation'][k] for k in ['x','y','z']]);distance=float(np.linalg.norm(samples-xyz,axis=1).min());assert distance<.0001
  f=float((xyz-start)@(end-start)/((end-start)@(end-start)));assert np.linalg.norm(xyz-(start+f*(end-start)))<.0001 and 0<=f<=1
  checks.append(dict(frame=c['name'],fraction=f,nearest_native_sample_cm=distance))
 assert len(captures)==24 and checks[0]['fraction']<.04 and checks[-1]['fraction']>.9
 rows.append(dict(variant=variant,captured_frames=len(captures),recorded_camera_samples=len(samples),start_cm=start.tolist(),end_cm=end.tolist(),checks=checks))
r=dict(result='DISTANT_BRANCH_NATIVE_MOTION_POSES_VERIFIED',runs=rows,scope='Two actual twelve-second monoscopic editor camera moves, 24 sparse native captures each. Not continuous video, gameplay, headset or performance acceptance.');(H/'motion-verification.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='runs'}))
