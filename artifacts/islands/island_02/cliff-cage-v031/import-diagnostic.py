"""Read-only diagnostic of the failed, unbound first native mesh import."""
from pathlib import Path
import json,gzip,os
H=Path(__file__).parent;B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def run(N,run_id):
    assert run_id=='aaa03-cage31-import-diag-1'
    U=N.U;N.clean_world();out=B/run_id;out.mkdir(exist_ok=False)
    assert not getattr(U,'_island02_cliff_cage_v31',None)
    before=json.loads((B/'aaa03-cage31-inspect-1/packages-before.json').read_text());current=N.packages()
    assert all(current.get(k)==v for k,v in before.items())
    q=json.loads((H/'native-config.json').read_text());row=json.loads((H/'export-manifest.json').read_text())['meshes'][0]
    mesh=U.load_asset(q['native_directory']+'/'+row['native_name']);assert isinstance(mesh,U.StaticMesh)
    build=U.get_editor_subsystem(U.StaticMeshEditorSubsystem).get_lod_build_settings(mesh,0)
    parts=[]
    for section in range(mesh.get_num_sections(0)):
        data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
        parts.append(dict(section=section,vertices=[N.xyz(v) for v in data[0]],indices=list(data[1])))
    payload=out/'native-sections.json.gz';payload.write_bytes(gzip.compress(json.dumps(parts,separators=(',',':')).encode()))
    V=N.module('make_navigation_scene');world=N.module('assign_production_cockpit').observe(U,V)
    V.C.equal(world,json.loads(gzip.decompress((B/'aaa03-cage31-inspect-1/world-before.json.gz').read_bytes())),'Failed import is unbound; complete world exact')
    N.clean_world();assert N.packages()==current
    r=dict(result='UNBOUND_IMPORT_DIAGNOSTIC',pid=os.getpid(),expected_triangles=row['triangles'],native_triangles=sum(len(x['indices'])//3 for x in parts),remove_degenerates=bool(build.get_editor_property('remove_degenerates')),source_sha256=json.loads((H/'manifest.json').read_text())['source_sha256'],payload_sha256=N.sha(payload),all_original_packages_exact=len(before),world_exact=True,added_packages=sorted(set(current)-set(before)))
    N.write(out/'result.json',r);return json.dumps(r)
