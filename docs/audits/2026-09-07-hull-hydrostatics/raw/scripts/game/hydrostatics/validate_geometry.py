"""Bound compact buoyancy approximation against the unchanged full-detail Blender meshes."""
from pathlib import Path
import csv, hashlib, importlib.util, json
import numpy as np

ROOT=Path(__file__).absolute().parents[3]
SCOPE=ROOT/'gates/p3-hull-hydrostatics'
spec=importlib.util.spec_from_file_location('_clip',Path(__file__).with_name('compare.py'))
M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 out=SCOPE/'geometry-validation-1';out.mkdir(exist_ok=False)
 source=SCOPE/'geometry-derive-2/geometry.json';data=json.loads(source.read_text(encoding='utf-8'))
 assert sha(source)=='fdb6650700d3fc6bbedc3daba95d1adae1925c91f57ddc7c90f1444caa9a4a8c'
 v=np.array(data['vertices_body_m']);t=np.array(data['triangles']);compact={};offset=0
 full={};inputs={str(source.relative_to(ROOT)):sha(source)}
 for part in data['parts']:
  name=part['name'];compact[name]=v[t[offset:offset+part['triangles']]];offset+=part['triangles']
  p=ROOT/f'docs/audits/2026-09-07-mass-flight/raw/gates/p3-mass-flight/blender-measure-1/{name}.json'
  d=json.loads(p.read_text(encoding='utf-8'));full[name]=np.array(d['vertices_body_m'])[np.array(d['triangles'])];inputs[str(p.relative_to(ROOT))]=sha(p)
 rows=[]
 # Include emergence, operating drafts, deep immersion, both banks and inverted recovery.
 for pitch in (-20,-10,0,5,10,20,90,180):
  for roll in (-30,-10,0,10,30,90):
   R=M.basis(pitch,roll).as_matrix()
   for z in (-2,-.5,0,.2,.4,.6,1,5):
    a=[];b=[]
    for name in full:
     a.append(M.clip_volume(full[name]@R.T+[0,0,z]));b.append(M.clip_volume(compact[name]@R.T+[0,0,z]))
    av=sum(x[0] for x in a);bv=sum(x[0] for x in b)
    af=sum((x[1] for x in a),np.zeros(3));bf=sum((x[1] for x in b),np.zeros(3))
    com=R@M.COM+[0,0,z]
    torque_delta=np.cross((bf-bv*com)-(af-av*com),[0,0,9810])
    cb_error=float(np.linalg.norm(bf/bv-af/av)) if min(av,bv)>.1 else None
    rows.append(dict(pitch=pitch,roll=roll,z=z,full_volume=av,compact_volume=bv,volume_error=abs(av-bv),cb_error=cb_error,torque_error_nm=float(np.linalg.norm(torque_delta))))
 with (out/'samples.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 # Approximation budget: 2% enclosed volume per part; 2% operating displacement
 # or enclosed volume at deeper immersion; 4cm CB and 2% weight * 1m moment.
 limits={'part_relative_volume':.02,'relative_volume':.02,'minimum_volume_budget_m3':.028,'cb_m':.04,'torque_nm':.02*1400*9.81}
 parts={name:abs(M.clip_volume(compact[name]-[0,0,10])[0]/M.clip_volume(full[name]-[0,0,10])[0]-1) for name in full}
 failures=[r for r in rows if r['volume_error']>max(.028,.02*r['full_volume']) or (r['cb_error'] is not None and r['cb_error']>.04) or r['torque_error_nm']>limits['torque_nm']]
 result=dict(result='PASS' if not failures and max(parts.values())<.02 else 'FAIL',samples=len(rows),limits=limits,part_relative_errors=parts,max_volume_error=max(r['volume_error'] for r in rows),max_cb_error=max(r['cb_error'] or 0 for r in rows),max_torque_error_nm=max(r['torque_error_nm'] for r in rows),failures=failures,inputs=inputs,script_sha256=sha(Path(__file__)),whole_game_acceptance=False)
 (out/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2));assert result['result']=='PASS'
if __name__=='__main__':main()
