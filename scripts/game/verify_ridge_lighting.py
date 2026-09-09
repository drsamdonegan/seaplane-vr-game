"""Validate the diagnosed ridge lightmap in source, export or native render data."""
from pathlib import Path
import argparse,contextlib,hashlib,io,json,numpy as np
from verify_cliff_lightmap_uv import check
from verify_lightmap_padding import main as padding
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/ridge-lighting-v1'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['source','exports','native']);args=parser.parse_args()
    proof=json.loads((OUT/'manifest.json').read_text());assert len(proof['sectors'])==11
    if args.mode=='exports':
        from verify_cliff01_exports import verify
        return verify(OUT,ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_RearRidge.fbx',11)
    if args.mode=='native':
        from verify_cliff01_native import verify
        return verify(OUT,ROOT/'gates/mcp/ridge-lm-read-base-1',[ROOT/f'gates/mcp/ridge-lm-read-{i}' for i in range(11)],ROOT/'gates/mcp/ridge-lm-colors-1','SM_NAV_RearRidge')
    rows=[]
    for row in proof['sectors']:
        file=OUT/(row['name']+'.npz');d=dict(np.load(file));uv=d['uv2'].reshape(-1,3,2).astype(float);p=d['vertices'][d['loops'].reshape(-1,3)].astype(float);r=check(uv,p)
        with contextlib.redirect_stdout(io.StringIO()):padding(file,OUT/(file.stem+'-padding.json'),1024,4,'uv2')
        pad=json.loads((OUT/(file.stem+'-padding.json')).read_text())
        assert r['overlapping_pairs']==r['collapsed_uv_faces']==0 and r['within_unit_square'] and r['minimum_area_density_at_4096']/4>=4 and pad['status']=='PASS',(row['name'],r)
        r.pop('all_overlap_pairs');rows.append(dict(name=row['name'],source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),**r))
    result=dict(status='PASS',sectors=rows);(OUT/'layout-verification.json').write_text(json.dumps(result,indent=2)+'\n');print('Ridge source layout PASS',len(rows))


if __name__=='__main__':main()
