"""Complete V15's native contact schema using independently verified unchanged V14 arch data."""
from pathlib import Path
import hashlib
import json
import numpy as np
from prepare_new_island_cliff_contacts import first_hit

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v15.json').read_text())
    out=ROOT/p['source_directory'];m=json.loads((out/'manifest.json').read_text())
    prior=(ROOT/p['cliff_revision']['source_blend']).parent
    old=json.loads((prior/'compact-audit.json').read_text())
    assert old['result']=='CLIFF_SOURCE_AUDIT_PASS' and old['source_sha256']==p['cliff_revision']['source_sha256']
    path=out/'compact-audit.json';hero=json.loads(path.read_text())
    assert hero['result']=='HERO_GEOLOGY_SOURCE_AUDIT_PASS' and hero['source_sha256']==m['source_sha256']==sha(Path(m['source']))
    name=p['arch']['name'];a=np.load(out/(name+'.npz'));b=np.load(prior/(name+'.npz'))
    for key in ('blender_vertices_m','unreal_vertices_cm','triangles'):
        assert np.array_equal(a[key],b[key]),'Retained arch coordinates and topology must be exact'
    assert len(old['arch_contacts'])==9
    controls=[]
    for row in old['arch_contacts']:
        assert row['mesh']==name
        point=np.asarray(row['point']);normal=np.asarray(row['normal'])
        hit,face,t=first_hit(a['unreal_vertices_cm'].astype(float)/100,a['triangles'],point+.2*normal,point-.2*normal)
        error=float(np.linalg.norm(hit-point));assert error<.0001
        controls.append(dict(label=row['label'],face=face,error_m=error,time=t))
    original=out/'hero-audit.json';assert not original.exists();original.write_bytes(path.read_bytes())
    hero.update(result='CLIFF_SOURCE_AUDIT_PASS',hero_result=hero['result'],arch_contacts=old['arch_contacts'],
                arch_contact_verification=controls,arch_arrays_exact_v14=True,
                hero_audit_sha256=sha(original),arch_control_author_sha256=sha(Path(__file__)))
    path.write_text(json.dumps(hero,indent=2)+'\n')
    return dict(result=hero['result'],arch_controls=len(controls),maximum_arch_error_m=max(q['error_m'] for q in controls))

if __name__=='__main__':print(json.dumps(main()))
