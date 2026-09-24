"""Revalidate the retained arch contact segments on V25 exported coordinates."""
from pathlib import Path
import json,numpy as np
from prepare_new_island_cliff_contacts import first_hit,sha
ROOT=Path(__file__).resolve().parents[2]

def main():
    out=ROOT/'artifacts/islands/island_02/massing-v025'
    manifest=json.loads((out/'manifest.json').read_text());audit=json.loads((out/'coast-audit.json').read_text())
    assert audit['result']=='COAST_V25_SOURCE_AUDIT_PASS' and audit['source_sha256']==manifest['source_sha256']
    assert sha(Path(manifest['source']))==manifest['source_sha256']
    prior=ROOT/'artifacts/islands/island_02/massing-v024/compact-audit.json';old=json.loads(prior.read_text())
    expected=json.loads((out/'native-expectations.json').read_text());rows=[]
    for c in old['arch_contacts']:
        f=out/(c['mesh']+'.npz');assert sha(f)==expected[c['mesh']]['source_array_sha256']
        d=np.load(f);v=d['unreal_vertices_cm'].astype(float)/100;t=d['triangles']
        point=np.array(c['point']);normal=np.array(c['normal']);start=point+.2*normal;end=point-.2*normal
        hit,face,time=first_hit(v,t,start,end);error=float(np.linalg.norm(hit-point));assert error<.0001
        a=v[t[face]];actual=np.cross(a[1]-a[0],a[2]-a[0]);actual/=np.linalg.norm(actual)
        assert abs(float(np.dot(actual,normal)))>.99999
        rows.append(dict(c,point=hit.tolist(),source_face=face,segment_start=start.tolist(),segment_end=end.tolist(),retained_control_error_m=error))
    assert len(rows)==9
    result=dict(result='CLIFF_SOURCE_AUDIT_PASS',source_sha256=manifest['source_sha256'],arch_contacts=rows,
        coast_audit_sha256=sha(out/'coast-audit.json'),inherited_probe_definition_sha256=sha(prior),
        scope='Nine unchanged arch contact segments measured again on V25 arrays. Full closed-solid, passage, depths and exact dry geometry are independently verified by pinned coast-audit.json.')
    target=out/'compact-audit.json';assert not target.exists();target.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(result=result['result'],arch_contacts=len(rows),sha256=sha(target))))

if __name__=='__main__':main()
