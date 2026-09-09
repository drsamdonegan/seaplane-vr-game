"""Full source UV validation and independent FBX verification for the cove batch."""
from pathlib import Path
import argparse,contextlib,hashlib,io,json,numpy as np
from verify_cliff_lightmap_uv import check
from verify_lightmap_padding import main as padding
from verify_cliff01_exports import verify
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cove-lighting-v1'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--exports',action='store_true');args=parser.parse_args()
    proof=json.loads((OUT/'manifest.json').read_text());groups=[]
    for g in proof['groups']:
        folder=OUT/g['name'];rows=[]
        if args.exports:
            assert hashlib.sha256((ROOT/'artifacts/environment/lagoon-reshape-v1'/(g['name']+'.fbx')).read_bytes()).hexdigest()==g['source_fbx_sha256']
            result=verify(folder,ROOT/'artifacts/environment/lagoon-reshape-v1'/(g['name']+'.fbx'),len(g['sectors']))
        else:
            for row in g['sectors']:
                file=folder/(row['name']+'.npz');d=dict(np.load(file));uv=d['uv2'].reshape(-1,3,2).astype(float);p=d['vertices'][d['loops'].reshape(-1,3)].astype(float);r=check(uv,p)
                with contextlib.redirect_stdout(io.StringIO()):padding(file,folder/(file.stem+'-padding.json'),1024,4,'uv2')
                pad=json.loads((folder/(file.stem+'-padding.json')).read_text());assert r['overlapping_pairs']==r['collapsed_uv_faces']==0 and r['within_unit_square'] and r['minimum_area_density_at_4096']/4>=4 and pad['status']=='PASS',(row['name'],r)
                r.pop('all_overlap_pairs');rows.append(dict(name=row['name'],source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),**r))
            result=dict(status='PASS',sectors=rows);(folder/'layout-verification.json').write_text(json.dumps(result,indent=2)+'\n')
        groups.append(dict(name=g['name'],status='PASS',sectors=len(g['sectors'])));print(g['name'],'PASS',flush=True)
    result=dict(status='PASS',groups=groups,mode='exports' if args.exports else 'layout');(OUT/('fbx-verification.json' if args.exports else 'layout-verification.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
