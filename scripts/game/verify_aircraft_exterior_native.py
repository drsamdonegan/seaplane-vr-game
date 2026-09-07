"""Host correspondence: original shapes and native UV/normal render data."""
from pathlib import Path
import gzip,hashlib,json
import numpy as np
from scipy.spatial import cKDTree
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]
p=json.loads((ROOT/'scripts/game/aircraft_exterior.json').read_text());source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text())
readback=ROOT/'gates/mcp/aircraft-exterior-readback-1';receipt=json.loads((readback/'result.json').read_text());assert receipt['result']=='AIRCRAFT_EXTERIOR_READBACK_PASS'
file=readback/'meshes.json.gz';assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt['meshes']['sha256'];native=json.loads(gzip.decompress(file.read_bytes()))
old={r['part']:r for r in json.loads(gzip.decompress((ROOT/'gates/mcp/aircraft-exterior-inspect-1/meshes.json.gz').read_bytes()))};rows=[]
measured={r['part']:r for r in json.loads((ROOT/'gates/aircraft-exterior/retriangulation-measurement-2.json').read_text())['parts']}
for row in native:
    a=np.load(source/('SM_S21_Exterior_'+row['part']+'.npz'));points=a['xyz']*[1,-1,1];unique,ids=np.unique(points,axis=0,return_inverse=True);tree=cKDTree(unique);roles=np.zeros(len(a['faces']),dtype=int)
    uv=a['uv'].reshape(-1,3,2).copy();uv[:,:,1]=np.float32(1)-uv[:,:,1]
    render=np.concatenate([points[a['faces']],a['normals'].reshape(-1,3,3)*[1,-1,1],uv],axis=2);stored=np.concatenate([points[a['faces']],uv],axis=2)
    native_render=np.concatenate([np.asarray(s['vertices'])[np.asarray(s['indices'])].reshape(-1,3,8) for s in row['render_sections']]);checks={}
    for kind,actual,wanted in [('original_geometry',np.asarray(old[row['part']]['source_triangles'])[:,:,:3],points[a['faces']]),('source',np.asarray(row['source_triangles']),stored),('render',native_render,render)]:
        assert actual.shape==wanted.shape and np.isfinite(actual).all();dist,native_ids=tree.query(actual[:,:,:3].reshape(-1,3));assert dist.max()<.02
        k,w,cross=canonical(ids[a['faces']],roles,wanted);nk,n,ncross=canonical(native_ids.reshape(-1,3),roles,actual)
        if kind=='original_geometry' and not np.array_equal(k,nk):
            measurement=measured[row['part']]
            assert measurement['vertex_positions_exact'] and all(measurement[d]['max_distance_upper_bound_cm']<.02 for d in ['new_to_old','old_to_new'])
            checks[kind]=dict(original_topology_identical=False,triangulation_identity_check='FAIL',sampled_surface_comparison=measurement,continuous_surface_bound_claimed=False)
            continue
        assert np.array_equal(k,nk) and (np.sum(cross*ncross,axis=1)>0).all(),(row['part'],kind,'oriented topology')
        pos=float(np.abs(w[:,:,:3]-n[:,:,:3]).max());assert pos<.02;checks[kind]=dict(triangles=len(actual),position_error_cm=pos,oriented_topology_preserved=True)
        if kind!='original_geometry':
            err=float(np.abs(w[:,:,-2:]-n[:,:,-2:]).max());assert err<2e-6;checks[kind]['uv_error']=err
        if kind=='render':
            err=float(np.abs(w[:,:,3:6]-n[:,:,3:6]).max());assert err<.02;checks[kind]['normal_component_error']=err
    rows.append(dict(part=row['part'],checks=checks))
imported=json.loads((ROOT/'gates/mcp/aircraft-exterior-meshes-1/result.json').read_text());prefix=p['destination'].removeprefix('/Game/')+'/'
files={k:v for k,v in imported['packages'].items() if k.startswith(prefix)};assert len(files)==13
assert all(hashlib.sha256((ROOT/'unreal/SeaplaneVR/Content'/k).read_bytes()).hexdigest()==v for k,v in files.items())
result=dict(result='PASS',scope='Prepared source to native exact topology/roles/winding and existing position/UV/normal tolerances. Six parts have different old triangulations, explicitly retained as identity FAIL; sampled shape evidence is recorded separately.',parts=rows,candidate_packages=files,source_manifest_sha256=p['source_manifest_sha256'],render_tangents_and_visual_stereo_not_accepted=True)
out=ROOT/'gates/aircraft-exterior/native-verification.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
