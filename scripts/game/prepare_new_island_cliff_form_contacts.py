"""Remeasure V27 arch contacts on source arrays; pin native comparison inputs."""
from pathlib import Path
import json,numpy as np
from prepare_new_island_cliff_contacts import first_hit,sha
ROOT=Path(__file__).resolve().parents[2]

def main():
    config=ROOT/'scripts/game/new_island_massing_v27.json';p=json.loads(config.read_text());out=ROOT/p['source_directory']
    manifest=json.loads((out/'manifest.json').read_text());audit=json.loads((out/'cliff-form-audit.json').read_text())
    assert audit['result']=='CLIFF_FORM_SOURCE_AUDIT_PASS' and audit['source_sha256']==manifest['source_sha256']
    assert sha(Path(manifest['source']))==manifest['source_sha256']
    previous=ROOT/'artifacts/islands/island_02/massing-v025/compact-audit.json';old=json.loads(previous.read_text())
    expected=json.loads((out/'native-expectations.json').read_text());rows=[]
    for c in old['arch_contacts']:
        f=out/(c['mesh']+'.npz');assert sha(f)==expected[c['mesh']]['source_array_sha256']
        d=np.load(f);v=d['unreal_vertices_cm'].astype(float)/100;t=d['triangles']
        point=np.array(c['point']);normal=np.array(c['normal']);start=point+.2*normal;end=point-.2*normal
        hit,face,time=first_hit(v,t,start,end);error=float(np.linalg.norm(hit-point));assert error<.0001
        rows.append(dict(c,point=hit.tolist(),source_face=face,segment_start=start.tolist(),segment_end=end.tolist(),retained_control_error_m=error))
    assert len(rows)==9
    proof=dict(result='CLIFF_SOURCE_AUDIT_PASS',source_sha256=manifest['source_sha256'],arch_contacts=rows,
        source_scope_audit_sha256=sha(out/'cliff-form-audit.json'),previous_contacts_sha256=sha(previous))
    target=out/'compact-audit.json';assert not target.exists();target.write_text(json.dumps(proof,indent=2)+'\n')
    p.update(native_expectations_sha256=sha(out/'native-expectations.json'),native_trace_expectations_sha256=sha(out/'native-trace-expectations.json'))
    config.write_text(json.dumps(p,indent=2)+'\n')
    print(json.dumps(dict(result='CLIFF_FORM_NATIVE_INPUTS_PASS',arch_contacts=9,source_sha256=manifest['source_sha256'])))

if __name__=='__main__':main()
