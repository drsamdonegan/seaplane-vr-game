"""Extract exact exported arrays and evaluate established first-contact segments."""
from pathlib import Path
import hashlib, importlib.util, json
import numpy as np

ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
OUT=ROOT/'artifacts/islands/island_02/massing-v033'

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def run():
    manifest=json.loads((OUT/'manifest.json').read_text())
    assert sha(Path(manifest['source']))==manifest['source_sha256']
    expected={}
    for row in manifest['meshes']:
        path=OUT/(row['name']+'.npz');d=np.load(path)
        assert len(d['triangles'])==row['triangles'] and len(d['blender_vertices_m'])==row['vertices']
        expected[row['name']]=dict(vertices_cm=d['unreal_vertices_cm'].tolist(),triangles=len(d['triangles']),source_array_sha256=sha(path))
        if 'collision_points_cm' in d:
            expected[row['name']]['collision_controls']=[dict(point_cm=p.tolist(),normal=n.tolist()) for p,n in zip(d['collision_points_cm'],d['collision_normals'])]
    target=OUT/'native-expectations.json';assert not target.exists()
    target.write_text(json.dumps(expected,separators=(',',':'))+'\n')
    path=ROOT/'scripts/game/prepare_new_island_cliff_contacts.py'
    spec=importlib.util.spec_from_file_location('first_contacts_v32',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    contacts=m.main(str(OUT/'authoring-config.json'))
    p=json.loads((OUT/'authoring-config.json').read_text())
    p.update(native_expectations_sha256=sha(target),native_trace_expectations_sha256=sha(OUT/'native-trace-expectations.json'))
    runtime=OUT/'runtime-config.json';assert not runtime.exists();runtime.write_text(json.dumps(p,indent=2)+'\n')
    result=dict(result='FULL18_EXPECTATIONS_AND96_FIRST_CONTACTS_READY',source_sha256=manifest['source_sha256'],
                expectations_sha256=sha(target),trace_sha256=p['native_trace_expectations_sha256'],
                runtime_config_sha256=sha(runtime),contacts=contacts,first_contact_helper_sha256=sha(path))
    (OUT/'expectations-preparation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':run()
