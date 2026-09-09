"""Strict independent native scan geometry/basis/UV and lightmap verification."""
from pathlib import Path
import argparse,gzip,hashlib,json
import numpy as np
import verify_cliff_lightmap_uv as V
import verify_lightmap_padding as P
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/scanned-lighting-v1'

def read(p):return np.asarray(json.load(gzip.open(p,'rt',encoding='utf8'))['triangles'])
def ordered(a):
    # Align corners using only native geometry, preserving winding; sort faces.
    first=np.lexsort((a[:,:,2],a[:,:,1],a[:,:,0]),axis=1)[:,0]
    a=a[np.arange(len(a))[:,None],(first[:,None]+np.arange(3))%3]
    key=a[:,:,:3].reshape(len(a),9);order=np.lexsort(key.T[::-1]);a=a[order]
    assert not np.any(np.all(a[1:,:,:3]==a[:-1,:,:3],axis=(1,2)))
    return a

def main(index,run=None):
    row=json.loads((SOURCE/'manifest.json').read_text())['rows'][index];folder=SOURCE/row['name'];out=folder/'native-verification';out.mkdir(exist_ok=True)
    original_folder=ROOT/f'gates/mcp/scan-lm-direct-original-{index}';candidate_folder=ROOT/'gates/mcp'/(run or f'scan-lm-direct-candidate-{index}-v2')
    original_receipt=json.loads((original_folder/'result.json').read_text());candidate_receipt=json.loads((candidate_folder/'result.json').read_text())
    for directory,receipt in [(original_folder,original_receipt),(candidate_folder,candidate_receipt)]:
        assert receipt['result'].endswith('_PASS') and hashlib.sha256((directory/'render.json.gz').read_bytes()).hexdigest()==receipt['readback']['render_sha256']
    original=ordered(read(original_folder/'render.json.gz'));candidate=ordered(read(candidate_folder/'render.json.gz'));assert len(original)==len(candidate)==row['triangles']
    assert np.array_equal(original,candidate[:,:,:14]),'Original geometry, winding, normals, tangents, bitangents or UV0 changed'
    d=np.load(folder/'lighting-repaired.npz');positions=d['vertices'][d['loops'].reshape(-1,3)].astype('f8')*[1,-1,1];uv=[]
    for channel in [1,2]:
        q=d['uv'+str(channel)].astype('f8').reshape(-1,3,2).copy();q[:,:,1]=1-q[:,:,1];uv.append(q.astype('f4'))
    expected=ordered(np.concatenate([positions,*uv],axis=2));assert np.array_equal(expected,candidate[:,:,[0,1,2,14,15,16,17]]),'Authored lighting and guard UVs must be exact at every native corner'
    source=ordered(read(candidate_folder/'source.json.gz'));assert np.array_equal(source,candidate[:,:,[0,1,2,12,13,14,15,16,17]]),'Stored native descriptions must match rendered UVs'
    resolution=8192//2**row['lod'];layout=V.check(candidate[:,:,14:16],candidate[:,:,:3]*.01);density=layout['minimum_area_density_at_4096']*resolution/4096
    (out/'layout.json').write_text(json.dumps(layout,indent=2)+'\n');assert layout['within_unit_square'] and layout['overlapping_pairs']==layout['collapsed_uv_faces']==0 and density>=4
    np.savez_compressed(out/'padding-input.npz',loops=d['loops'],uv1=uv[0].reshape(-1,2));P.main(out/'padding-input.npz',out/'padding.json',resolution,4,'uv1');assert json.loads((out/'padding.json').read_text())['status']=='PASS'
    result=dict(status='PASS',index=index,name=row['name'],lod=row['lod'],triangles=row['triangles'],original_native_geometry_winding_full_basis_uv0_exact=True,authored_lighting_guard_uvs_exact=True,stored_source_uvs_exact=True,resolution=resolution,minimum_density=density,layout_padding_pass=True,original_run=original_folder.name,candidate_run=candidate_folder.name,original_render_sha256=original_receipt['readback']['render_sha256'],candidate_render_sha256=candidate_receipt['readback']['render_sha256'])
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(row['name'],'NATIVE PASS',density,flush=True)
    return result
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--index',type=int,choices=range(12));parser.add_argument('--run');parser.add_argument('--collect',action='store_true');args=parser.parse_args()
    if args.collect:
        manifest=json.loads((SOURCE/'manifest.json').read_text());rows=[]
        for i,row in enumerate(manifest['rows']):
            result=json.loads((SOURCE/row['name']/'native-verification/result.json').read_text());assert result['status']=='PASS' and result['index']==i
            for role in ['original','candidate']:
                file=ROOT/'gates/mcp'/result[role+'_run']/'render.json.gz';assert hashlib.sha256(file.read_bytes()).hexdigest()==result[role+'_render_sha256']
            rows.append(result)
        assert len(rows)==12;(SOURCE/'native-verification.json').write_text(json.dumps(dict(status='PASS',lods=rows,allocation_accepted=False,production_bound=False),indent=2)+'\n');print('All12 native LOD proofs pinned')
    elif args.index is None:
        rows=[main(i) for i in range(12)];(SOURCE/'native-verification.json').write_text(json.dumps(dict(status='PASS',lods=rows,allocation_accepted=False,production_bound=False),indent=2)+'\n')
    else:main(args.index,args.run)
