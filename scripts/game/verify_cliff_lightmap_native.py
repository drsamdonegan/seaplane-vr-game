"""Compare every native pilot triangle with the verified FBX, including all UV channels."""
from pathlib import Path
import argparse,gzip,hashlib,json,sys,numpy as np
from scipy.spatial import cKDTree
import canopy_fbx as F
from verify_pine_material_native import canonical
from verify_shore_shading import layer_values

ROOT=Path(__file__).resolve().parents[2]
FBX=ROOT/'artifacts/environment/cliff-lightmap-uv-v4/export-v2/SM_NAV_InteriorCliff_02_A.fbx'

def main(run,out):
    folder=ROOT/'gates/mcp'/run;receipt=json.loads((folder/'result.json').read_text());e=F.parse(FBX)
    assert receipt['result']=='CLIFF_LIGHTMAP_READ_PASS' or (receipt['result'].startswith(('CLIFF_LODS_READ_','BEACH_LIGHTMAP_READ_')) and receipt['result'].endswith('_PASS'))
    root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(FBX));g=next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry')
    p=e['vertices_cm']*[1,-1,1];normal=e['corner_normals'].reshape(-1,3,3)*[1,-1,1]
    tangent=layer_values(g,'LayerElementTangent','Tangents',e['faces'],3).reshape(-1,3,3)*[1,-1,1]
    bitangent=layer_values(g,'LayerElementBinormal','Binormals',e['faces'],3).reshape(-1,3,3)*[-1,1,-1]
    uvs=[]
    for layer in [x for x in g.elems if x.id==b'LayerElementUV']:
        a=np.array(F.child(layer,'UV').props[0]).reshape(-1,2)
        if F.child(layer,'ReferenceInformationType').props[0]==b'IndexToDirect':a=a[np.array(F.child(layer,'UVIndex').props[0])]
        a=a.copy();a[:,1]=1-a[:,1];uvs.append(a.reshape(-1,3,2))
    unique,ids=np.unique(p,axis=0,return_inverse=True);rows={}
    for stage in ['source','render']:
        file=folder/(stage+'.json.gz');assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt[stage+'_sha256']
        actual=np.array(json.loads(gzip.decompress(file.read_bytes()))['triangles'])
        expected=np.concatenate([p[e['faces']]]+([normal,tangent,bitangent] if stage=='render' else [])+uvs,axis=2)
        distances,indices=cKDTree(unique).query(actual[:,:,:3].reshape(-1,3))
        keys,want,cross=canonical(ids[e['faces']],np.zeros(len(expected)),expected)
        ak,have,ac=canonical(indices.reshape(-1,3),np.zeros(len(actual)),actual)
        assert np.array_equal(keys,ak),'Oriented topology correspondence failed'
        assert len(np.unique(keys,axis=0))==len(keys),'Ambiguous duplicated triangle keys need explicit matching'
        delta=np.abs(want-have);offset=12 if stage=='render' else 3
        row=dict(triangles=len(actual),position_error_cm=float(delta[:,:,:3].max()),uv_errors=[float(delta[:,:,offset+2*i:offset+2*i+2].max()) for i in range(3)],winding_agrees=bool((np.sum(cross*ac,axis=1)>0).all()))
        if stage=='render':
            row.update(normal_component_error=float(delta[:,:,3:6].max()),tangent_component_error=float(delta[:,:,6:9].max()),bitangent_component_error=float(delta[:,:,9:12].max()))
            sn,st,sb=want[:,:,3:6],want[:,:,6:9],want[:,:,9:12]
            nn,nt,nb=have[:,:,3:6],have[:,:,6:9],have[:,:,9:12]
            defined=np.linalg.norm(st,axis=2)>1e-8;defined_b=np.linalg.norm(sb,axis=2)>1e-8
            assert np.array_equal(defined,defined_b),'Partially undefined FBX basis needs investigation'
            sign=np.sign(np.sum(np.cross(sn,st)*sb,axis=2))
            expected_b=np.cross(nn,nt)*sign[:,:,None]
            fallback=~defined
            fallback_ok=True
            if fallback.any():
                vectors=[nn[fallback],nt[fallback],nb[fallback]]
                fallback_ok=all(bool(((np.linalg.norm(v,axis=1)>.99)&(np.linalg.norm(v,axis=1)<1.01)).all()) for v in vectors)
                fallback_ok &= all(bool((np.abs(np.sum(a*b,axis=1))<.02).all()) for a,b in [(vectors[0],vectors[1]),(vectors[0],vectors[2]),(vectors[1],vectors[2])])
            row.update(zero_source_tangent_corners=int(fallback.sum()),fallback_basis_valid=bool(fallback_ok),
                       defined_tangent_component_error=float(delta[:,:,6:9][defined].max(initial=0)),
                       bitangent_from_native_nt_error=float(np.abs(expected_b[defined]-nb[defined]).max(initial=0)))
        row['pass']=row['position_error_cm']<.02 and max(row['uv_errors'])<2e-6 and row['winding_agrees']
        if stage=='render':row['pass'] &= row['normal_component_error']<.004 and row['defined_tangent_component_error']<.004 and row['bitangent_from_native_nt_error']<1e-6 and row['fallback_basis_valid']
        rows[stage]=row
    report=dict(status='PASS' if all(r['pass'] for r in rows.values()) else 'FAIL',run=run,fbx_sha256=hashlib.sha256(FBX.read_bytes()).hexdigest(),rows=rows,
                scope='All triangles of the specified LOD: source positions/UV0-2 and render positions, normal/tangent/bitangent basis and UV0-2. Defined FBX tangents must match quantization; bitangents must retain source handedness and equal native N cross T. Explicit zero FBX tangents require a finite near-unit orthogonal fallback. No visual bake or PSVR2 acceptance.')
    (ROOT/out).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));assert report['status']=='PASS'

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',default='cliff-lightmap-read-2');p.add_argument('--out',default='gates/cliff-lightmap-native/correspondence.json');p.add_argument('--fbx',type=Path);a=p.parse_args()
    if a.fbx:FBX=a.fbx.resolve()
    main(a.run,a.out)
