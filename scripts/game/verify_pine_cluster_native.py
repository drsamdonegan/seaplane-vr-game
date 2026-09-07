"""Compare five-role native MeshDescription/render buffers to the actual exported source."""
from pathlib import Path
import gzip,hashlib,importlib.util,json
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('_pine_cluster_compare',ROOT/'scripts/game/verify_pine_material_native.py')
V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
p=json.loads((ROOT/'scripts/game/pine_cluster_native.json').read_text())
source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text());rows=[]
roles=m['material_slots'];assert len(roles)==5
package=ROOT/'unreal/SeaplaneVR/Content'/p['destination'].removeprefix('/Game/')/(p['asset_name']+'.uasset')
digest=hashlib.sha256(package.read_bytes()).hexdigest()
for lod in range(4):
    out=ROOT/'gates/mcp'/('pine-cluster-readback-'+str(lod))
    receipt=json.loads((out/'result.json').read_text());path=out/('native-readback-lod'+str(lod)+'.json.gz')
    assert receipt['result']=='CLUSTER_READBACK'+str(lod)+'_PASS'
    assert receipt['source_manifest_sha256']==hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest()
    assert receipt['readback']['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    payload=json.loads(gzip.decompress(path.read_bytes()));assert payload['schema']=='pine-cluster-public-readback-v1'
    assert payload['mesh_package_sha256']==digest and payload['lod']==lod
    assert payload['mesh']==p['destination']+'/'+p['asset_name']+'.'+p['asset_name']
    slots=payload['slots'];assert len(slots)==5 and set(slots)==set(roles)
    slot_roles=np.array([roles.index(n) for n in slots]);data=np.load(source/(m['lods'][lod]['name']+'.npz'))
    groups=np.array(payload['source_groups']);assert np.isin(groups,range(5)).all()
    rendered=[];render_roles=[]
    for section in payload['render_sections']:
        assert section['slot'] in range(5)
        v=np.array(section['vertices']);idx=np.array(section['indices']);assert v.shape[1]==8 and len(idx)%3==0 and idx.min()>=0 and idx.max()<len(v)
        rendered.append(v[idx].reshape(-1,3,8));render_roles.extend([slot_roles[section['slot']]]*(len(idx)//3))
    rendered=np.concatenate(rendered);render_roles=np.array(render_roles)
    render=V.compare(data,rendered,render_roles,'render')
    # MeshDescription group IDs are local to each LOD, not global mesh material
    # slots. Join native source and render triangle identities, then require each
    # entire native group to correspond to exactly one independently read section.
    points=np.unique(rendered[:,:,:3].reshape(-1,3),axis=0);tree=cKDTree(points)
    distance,render_ids=tree.query(rendered[:,:,:3].reshape(-1,3));assert distance.max()==0
    render_keys=[tuple(sorted(row)) for row in render_ids.reshape(-1,3)]
    assert len(set(render_keys))==len(render_keys),'Ambiguous native triangle identity'
    by_triangle=dict(zip(render_keys,render_roles))
    source_triangles=np.array(payload['source_triangles']);distance,source_ids=tree.query(source_triangles[:,:,:3].reshape(-1,3))
    assert distance.max()<=V.POSITION_CM
    source_keys=[tuple(sorted(row)) for row in source_ids.reshape(-1,3)]
    assert len(set(source_keys))==len(source_keys) and set(source_keys)==set(render_keys)
    source_roles=np.array([by_triangle[key] for key in source_keys]);group_map={}
    for group in np.unique(groups):
        targets=np.unique(source_roles[groups==group]);assert len(targets)==1,'One source polygon group spans multiple native material sections'
        group_map[int(group)]=roles[int(targets[0])]
    assert len(set(group_map.values()))==len(group_map)
    stored=V.compare(data,source_triangles,source_roles,'source')
    rows.append(dict(lod=lod,source=stored,render=render,source_group_to_role_from_native_triangle_correspondence=group_map))
out=ROOT/'gates/pine-cluster-native/native-correspondence.json';assert not out.exists()
result=dict(result='PINE_CLUSTER_PUBLIC_NATIVE_CORRESPONDENCE_PASS',lods=rows,mesh_sha256=digest,
    scope='MeshDescription positions/UV0+UV1/winding; local source group roles matched to independent native render sections by every triangle. Render positions/normals/UV0/roles/winding.',
    render_uv1_verified=False,tangents_verified=False,normal_shader_pixels_verified=False,AAA_accepted=False)
out.write_text(json.dumps(result,indent=2));print(json.dumps(result))
