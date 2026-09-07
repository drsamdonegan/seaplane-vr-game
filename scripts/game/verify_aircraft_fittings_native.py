"""Host source/native correspondence for the deliberately revised cosmetic fittings."""
from pathlib import Path
import gzip,hashlib,json
import numpy as np
from scipy.spatial import cKDTree
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]
p=json.loads((ROOT/'scripts/game/aircraft_fittings.json').read_text());source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text())
readback=ROOT/'gates/mcp/aircraft-fittings-readback-1';receipt=json.loads((readback/'result.json').read_text());assert receipt['result']=='AIRCRAFT_FITTINGS_READBACK_PASS'
file=readback/'meshes.json.gz';assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt['meshes']['sha256'];native=json.loads(gzip.decompress(file.read_bytes()));rows=[]
for row in native:
    a=np.load(source/('SM_S21_Fittings_'+row['part']+'.npz'));points=a['xyz']*[1,-1,1];unique,ids=np.unique(points,axis=0,return_inverse=True);tree=cKDTree(unique)
    uv=a['uv'].reshape(-1,3,2).copy();uv[:,:,1]=np.float32(1)-uv[:,:,1]
    render=np.concatenate([points[a['faces']],a['normals'].reshape(-1,3,3)*[1,-1,1],uv],axis=2);stored=np.concatenate([points[a['faces']],uv],axis=2)
    native_render=np.concatenate([np.asarray(s['vertices'])[np.asarray(s['indices'])].reshape(-1,3,8) for s in row['render_sections']]);native_roles=np.concatenate([np.full(len(s['indices'])//3,s['slot']) for s in row['render_sections']]);roles=np.where(a['roles']==4,0,1) if row['part']=='Windscreen' else np.zeros(len(a['faces']),dtype=int);checks={}
    for kind,actual,wanted,expected_roles,actual_roles in [('source',np.asarray(row['source_triangles']),stored,np.zeros(len(roles)),np.zeros(len(roles))),('render',native_render,render,roles,native_roles)]:
        assert actual.shape==wanted.shape and np.isfinite(actual).all();dist,native_ids=tree.query(actual[:,:,:3].reshape(-1,3));assert dist.max()<.02
        k,w,cross=canonical(ids[a['faces']],expected_roles,wanted);nk,n,ncross=canonical(native_ids.reshape(-1,3),actual_roles,actual)
        assert np.array_equal(k,nk) and (np.sum(cross*ncross,axis=1)>0).all(),(row['part'],kind,'oriented topology/material roles')
        pos=float(np.abs(w[:,:,:3]-n[:,:,:3]).max());err=float(np.abs(w[:,:,-2:]-n[:,:,-2:]).max());assert pos<.02 and err<2e-6
        checks[kind]=dict(triangles=len(actual),position_error_cm=pos,uv_error=err,oriented_topology_preserved=True,roles_checked=kind=='render')
        if kind=='render':
            err=float(np.abs(w[:,:,3:6]-n[:,:,3:6]).max());assert err<.02;checks[kind]['normal_component_error']=err
    rows.append(dict(part=row['part'],checks=checks))
imported=json.loads((ROOT/'gates/mcp/aircraft-fittings-meshes-1/result.json').read_text());prefix=p['destination'].removeprefix('/Game/')+'/'
files={k:v for k,v in imported['packages'].items() if k.startswith(prefix)};assert len(files)==17
assert all(hashlib.sha256((ROOT/'unreal/SeaplaneVR/Content'/k).read_bytes()).hexdigest()==v for k,v in files.items())
result=dict(result='PASS',scope='Revised cosmetic source to native topology, winding, rendered material roles, positions, UVs and normals; no old construction identity or runtime acceptance claim.',parts=rows,candidate_packages=files,source_manifest_sha256=p['source_manifest_sha256'],render_tangents_and_visual_stereo_not_accepted=True)
out=ROOT/'gates/aircraft-fittings/native-verification.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
