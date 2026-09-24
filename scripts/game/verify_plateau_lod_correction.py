"""Require all corrected native plateau data to match the authored derivatives."""
from collections import Counter
from pathlib import Path
import gzip,hashlib,json,numpy as np
from verify_shore_rock_lightmaps_native import cyclic_key
ROOT=Path(__file__).resolve().parents[2]
INDICES=[25,26,27,29,30,31,33,34,35]


def read(folder,stage,receipt):
    file=folder/(stage+'.json.gz');assert hashlib.sha256(file.read_bytes()).hexdigest()==receipt[stage+'_sha256']
    return np.asarray(json.loads(gzip.decompress(file.read_bytes()))['triangles'])


def colors(file):
    d=json.loads(gzip.decompress(file.read_bytes()));assert d.get('colors_present',True);result={}
    for row in d['vertices']:
        key=tuple(row[:3]);value=tuple(row[3:]);assert key not in result or result[key]==value;result[key]=value
    return result


def main():
    rows=[]
    for i,index in enumerate(INDICES):
        corrected=ROOT/f'gates/mcp/plateau-lod-correction-read-{i}';pair=ROOT/f'gates/mcp/flat-lm-pair-{index}'
        cr=json.loads((corrected/'result.json').read_text());pr=json.loads((pair/'result.json').read_text())
        assert cr['result']==f'PLATEAU_LOD_READ_{i}_PASS' and pr['result']==f'FLAT_PAIR_{index}_PASS'
        old_source=read(pair/'base','source',pr['readbacks']['base']);new_source=read(corrected,'source',cr['readback']);candidate_source=read(pair/'candidate','source',pr['readbacks']['candidate'])
        key=lambda a:Counter(cyclic_key(t) for t in a)
        assert key(old_source)==key(new_source)==key(candidate_source[:,:,:7]),'Stored geometry and original source UV0/UV1 must remain exact'
        new_render=read(corrected,'render',cr['readback']);candidate_render=read(pair/'candidate','render',pr['readbacks']['candidate'])
        assert key(new_render)==key(candidate_render[:,:,:16]),'Corrected native full geometry/winding/basis/UV01 must match authored derivative'
        original_name=pr['name'].replace('SM_LM_Flat_','SM_NAV_',1)
        assert colors(corrected/(original_name+'.json.gz'))==colors(pair/(original_name+'.json.gz'))==colors(pair/(pr['name']+'.json.gz')),'Original colours unchanged'
        rows.append(dict(index=index,name=original_name,corrected_run=corrected.name,candidate_run=pair.name,source_geometry_uv01_exact=True,native_geometry_winding_full_basis_uv01_matches_derivative=True,native_colors_unchanged=True,readback=cr['readback']))
        print(original_name,'corrected native PASS',flush=True)
    assert len(rows)==9
    result=dict(status='PASS',scope='Only three original plateau assets, LOD1-3. Disable unintended normal/tangent/UV regeneration and restore full UV precision; all original stored source geometry/UVs/colours retained. Corrected native render data must match the independently authored/export-verified derivatives exactly. Visual review and save remain required.',lods=rows)
    (ROOT/'gates/lightmap-allocation/plateau-lod-correction-proof.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
