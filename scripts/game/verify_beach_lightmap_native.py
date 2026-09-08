"""Verify all four native beach LODs and preserve the existing production surface."""
from pathlib import Path
import json,gzip,hashlib,numpy as np
import verify_cliff_lightmap_native as correspondence
import verify_cliff_lightmap_preservation as preservation
from verify_cliff_lightmap_uv import check
import verify_lightmap_padding as padding
ROOT=Path(__file__).resolve().parents[2]

def main():
    out=ROOT/'gates/beach-lightmap-native';rows=[]
    for lod in range(4):
        run='beach-lm-read-'+str(lod);folder=ROOT/'gates/mcp'/run
        receipt=json.loads((folder/'result.json').read_text())
        name='SM_NAV_Beach'+('_LOD'+str(lod) if lod else '')
        correspondence.FBX=ROOT/'artifacts/environment/beach-lightmap-uv-v1/export'/(name+'.fbx')
        correspondence.main(run,out/f'lod{lod}-correspondence.json')
        preservation.main(run,out/f'lod{lod}-preservation.json','beach-lm-base-'+str(lod))
        file=folder/'source.json.gz'
        assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt['source_sha256']
        a=np.array(json.loads(gzip.decompress(file.read_bytes()))['triangles'])
        vertices,ids=np.unique(a[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
        array=out/f'lod{lod}-uv.npz'
        np.savez_compressed(array,vertices=vertices*.01,loops=ids.reshape(-1,1),uv1=a[:,:,5:7].reshape(-1,2),uv2=a[:,:,7:9].reshape(-1,2))
        layout=check(a[:,:,7:9],a[:,:,:3]*.01);resolution=2048//2**lod
        layout['effective_resolution']=resolution
        layout['minimum_area_density']=layout['minimum_area_density_at_4096']*resolution/4096
        layout['minimum_directional_density']=layout['minimum_directional_density_at_4096']*resolution/4096
        (out/f'lod{lod}-layout.json').write_text(json.dumps(layout,indent=2)+'\n')
        padding.main(array,out/f'lod{lod}-padding.json',resolution=resolution)
        pad=json.loads((out/f'lod{lod}-padding.json').read_text())
        border=float(np.minimum(a[:,:,7:9],1-a[:,:,7:9]).min()*resolution)
        assert layout['overlapping_pairs']==layout['collapsed_uv_faces']==0 and layout['within_unit_square'] and pad['status']=='PASS' and border>=4-1e-4
        if lod==0:assert layout['minimum_area_density']>=4
        rows.append(dict(lod=lod,run=run,source_sha256=receipt['source_sha256'],render_sha256=receipt['render_sha256'],
                         resolution=resolution,minimum_area_density=layout['minimum_area_density'],minimum_directional_density=layout['minimum_directional_density'],
                         border_pixels=border,overlap_pairs=0,padding='PASS',production_surface_preserved_exact=True,fbx_correspondence='PASS'))
    report=dict(status='PASS',scope='All-LOD native import/source preservation and UV validity only. Density4 checked at beach LOD0; lower LOD densities explicit, not silently treated as >=4. Allocation/bake/distance visual quality and VR acceptance remain open.',lods=rows,production_bound=False)
    (out/'integration.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))

if __name__=='__main__':main()
