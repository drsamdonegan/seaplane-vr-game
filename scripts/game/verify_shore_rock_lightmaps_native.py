"""Compare all native original/candidate rock LODs and their actual lightmap layouts."""
from pathlib import Path
from collections import Counter
import argparse,gzip,json,numpy as np
import verify_cliff_lightmap_uv as V
import verify_lightmap_padding as P
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
def cyclic_key(t):
    rows=list(map(tuple,t));return min(tuple(rows[i:]+rows[:i]) for i in range(3))
def read(path):return np.asarray(json.loads(gzip.decompress(path.read_bytes()))['triangles'])
def main():
    global SOURCE
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,choices=[3,4],default=3);parser.add_argument('--candidate-prefix',default='shore-rock-lm-candidate-');parser.add_argument('--output',default='native-v1');args=parser.parse_args()
    SOURCE=ROOT/f'artifacts/environment/shore-rock-lightmaps-v{args.version}'
    out=ROOT/'gates/shore-rock-lightmaps'/args.output;assert not out.exists();out.mkdir(parents=True)
    profile=json.loads((ROOT/'scripts/game/shore_rock_lightmaps.json').read_text(encoding='utf-8'));rows=[]
    for asset,(base,rule) in enumerate(profile['assets'].items()):
        for lod in range(4):
            index=asset*4+lod;name=base+('_LOD'+str(lod) if lod else '')
            original=read(ROOT/f'gates/mcp/shore-rock-lm-original-{index}/render.json.gz');candidate=read(ROOT/f'gates/mcp/{args.candidate_prefix}{index}/render.json.gz')
            assert len(candidate)==len(original)==rule['triangles'][lod]
            assert Counter(cyclic_key(t) for t in original)==Counter(cyclic_key(t[:,:14]) for t in candidate),'Native geometry, winding, shading basis or materialUV0 changed: '+name
            d=np.load(SOURCE/(name+'.npz'));points=d['vertices'][d['loops'].reshape(-1,3)]*np.float32(100);points[:,:,1]*=-1
            uv0=d['uv0'].reshape(-1,3,2).copy();uv0[:,:,1]=1-uv0[:,:,1];uv1=d['uv1'].reshape(-1,3,2).copy();uv1[:,:,1]=1-uv1[:,:,1]
            expected=np.concatenate((points,uv0,uv1),axis=2)
            def unordered(t):return tuple(sorted(map(tuple,t)))
            actual=candidate[:,:,[0,1,2,12,13,14,15]]
            assert Counter(unordered(t) for t in expected)==Counter(unordered(t) for t in actual),'Native UV1 differs from the source at corresponding corners: '+name
            native_points=candidate[:,:,:3]/100*rule['conservative_scale'];native_uv=candidate[:,:,14:16];layout=V.check(native_uv,native_points);res=profile['provisional_base_resolution']//2**lod;density=layout['minimum_area_density_at_4096']*res/4096
            assert layout['overlapping_pairs']==0 and layout['collapsed_uv_faces']==0 and layout['within_unit_square'] and density>=profile['minimum_density'],(name,layout)
            source_layout=json.loads((SOURCE/'layout-verification.json').read_text(encoding='utf-8'));row=next(x for x in source_layout['lods'] if x['name']==name);assert row['passed'] and row['effective_resolution']==res
            # Correspondence above proves these quantized UV values occur in the native mesh.
            # Recheck padding after UE's float32 V-axis conversion, using unchanged source topology.
            padding_data=out/(name+'-native-uv.npz');np.savez_compressed(padding_data,loops=d['loops'],uv1=uv1.reshape(-1,2))
            padding_report=out/(name+'-padding.json');P.main(padding_data,padding_report,resolution=res,pixels=profile['minimum_padding_pixels'],uv_channel='uv1');assert json.loads(padding_report.read_text(encoding='utf-8'))['status']=='PASS'
            (out/(name+'-layout.json')).write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
            rows.append(dict(name=name,lod=lod,triangles=len(candidate),original_native_geometry_winding_basis_uv0_exact=True,authored_uv1_exact=True,effective_resolution=res,minimum_density=density,native_quantized_uv_padding_pass=True))
    result=dict(status='PASS',lods=rows,collision_verified=False,production_bound=False)
    (out/'integration.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
