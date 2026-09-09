"""Native source/render surface, color and lightmap validation for Cliff01."""
from pathlib import Path
from collections import Counter
import gzip,json,numpy as np
from verify_shore_rock_lightmaps_native import cyclic_key,read
import verify_cliff_lightmap_uv as V
import verify_lightmap_padding as P

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff01-lighting-v1'


def verify(SOURCE=SOURCE,base_folder=None,candidate_folders=None,color_folder=None,original_name='SM_NAV_InteriorCliff_01',resolution=1024,minimum_density=4):
    assert resolution in [64,128,256,512,1024]
    if minimum_density is None:
        assert original_name.startswith(('SM_NAV_DeepSeabed','SM_NAV_EntranceSeabed','SM_NAV_LagoonFloor','SM_NAV_OuterShelf','SM_NAV_Plateau_','SM_NAV_Support_')), 'Only named flat surfaces have a separately reviewed density allocation'
    base_folder=base_folder or ROOT/'gates/mcp/cliff01-lm-read-base-1'
    color_folder=color_folder or ROOT/'gates/mcp/cliff01-lm-colors-1'
    original=read(base_folder/'render.json.gz');original_counts=Counter(cyclic_key(t) for t in original);actual_counts=Counter();rows=[]
    original_colors=json.loads(gzip.decompress((color_folder/(original_name+'.json.gz')).read_bytes()));colors_present=original_colors.get('colors_present',True)
    assert colors_present or original_name.startswith('SM_NAV_Support_'),'Only named supports may have no native colour overlay'
    colors=original_colors['vertices'];assert colors_present or not colors;lookup={}
    for c in colors:
        p=tuple(c[:3]);v=tuple(c[3:]);assert p not in lookup or lookup[p]==v;lookup[p]=v
    names=[r['name'] for r in json.loads((SOURCE/'fbx-verification.json').read_text())['sectors']]
    candidate_folders=candidate_folders or [ROOT/f'gates/mcp/cliff01-lm-read-{i}' for i in range(len(names))]
    assert len(candidate_folders)==len(names)
    for i,name in enumerate(names):
        file=SOURCE/(name+'.npz')
        d=dict(np.load(file));candidate=read(candidate_folders[i]/'render.json.gz');actual_counts.update(cyclic_key(t[:,:16]) for t in candidate)
        points=d['vertices'][d['loops'].reshape(-1,3)]*np.float32(100);points[:,:,1]*=-1;channels=[]
        for channel in range(3):
            q=d['uv'+str(channel)].reshape(-1,3,2).copy();q[:,:,1]=1-q[:,:,1];channels.append(q)
        expected=np.concatenate([points]+channels,axis=2)
        unordered=lambda t:tuple(sorted(map(tuple,t)))
        assert Counter(unordered(t) for t in expected)==Counter(unordered(t[:,[0,1,2,12,13,14,15,16,17]]) for t in candidate),(file.stem,'authored material and lighting UV correspondence')
        source=read(candidate_folders[i]/'source.json.gz')
        assert Counter(unordered(t) for t in expected)==Counter(unordered(t[:,:9]) for t in source),(file.stem,'native source UVs')
        layout=V.check(candidate[:,:,16:18],candidate[:,:,:3]*.01);density=layout['minimum_area_density_at_4096']*resolution/4096
        assert layout['overlapping_pairs']==layout['collapsed_uv_faces']==0 and layout['within_unit_square'] and (minimum_density is None or density>=minimum_density),(file.stem,layout)
        padding=SOURCE/(file.stem+'-native-padding.npz');np.savez_compressed(padding,loops=d['loops'],uv2=channels[2].reshape(-1,2));P.main(padding,SOURCE/(file.stem+'-native-padding.json'),resolution,4,'uv2');assert json.loads((SOURCE/(file.stem+'-native-padding.json')).read_text())['status']=='PASS'
        candidate_colors=json.loads(gzip.decompress((color_folder/(file.stem+'.json.gz')).read_bytes()));assert candidate_colors.get('colors_present',True)==colors_present,'Native colour presence changed'
        c=candidate_colors['vertices'];assert colors_present or not c;assert all(tuple(v[3:])==lookup[tuple(v[:3])] for v in c)
        rows.append(dict(name=file.stem,triangles=len(candidate),minimum_density=density,resolution=resolution,required_minimum_density=minimum_density,authored_uv2_exact=True,original_render_vertex_colors_exact=True,layout_padding_pass=True))
    assert actual_counts==original_counts,'Native geometry, winding, basis or original UV0/UV1 changed'
    result=dict(status='PASS',all_original_native_triangles_once=True,original_geometry_winding_full_basis_uv01_exact=True,sectors=rows,production_bound=False,bake_attempted=False)
    (SOURCE/'native-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
    return result


if __name__=='__main__':verify()
