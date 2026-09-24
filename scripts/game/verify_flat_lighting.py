"""Source/export checks for flat terrain LODs and small-support lighting channels."""
from pathlib import Path
import argparse,contextlib,hashlib,io,json,numpy as np
from verify_cliff_lightmap_uv import check
from verify_lightmap_padding import main as padding
from verify_cliff01_exports import verify
ROOT=Path(__file__).resolve().parents[2]


def main():
    parser=argparse.ArgumentParser();parser.add_argument('group',choices=['nav','plateau']);parser.add_argument('mode',choices=['source','exports']);args=parser.parse_args()
    folder=ROOT/'artifacts/environment/flat-lighting-v1'/args.group;proof=json.loads((folder/'manifest.json').read_text());results=[]
    for row in proof['rows']:
        sub=folder/row['name'];file=sub/(row['name']+'.npz');assert hashlib.sha256(file.read_bytes()).hexdigest()==row['npz_sha256']
        if args.mode=='exports':
            assert hashlib.sha256((ROOT/row['source']).read_bytes()).hexdigest()==row['source_sha256']
            result=verify(sub,ROOT/row['source'],1,expect_no_colors=row['original_name'].startswith('SM_NAV_Support_'))
        else:
            d=dict(np.load(file));r=check(d['uv2'].reshape(-1,3,2).astype(float),d['vertices'][d['loops'].reshape(-1,3)].astype(float))
            with contextlib.redirect_stdout(io.StringIO()):padding(file,sub/'padding.json',row['resolution'],4,'uv2')
            pad=json.loads((sub/'padding.json').read_text())
            assert r['overlapping_pairs']==r['collapsed_uv_faces']==0 and r['within_unit_square'] and pad['status']=='PASS',(row['name'],r)
            # These named seabed/plateau/support surfaces do not inherit the cliff-face
            # density gate. Record their density at each actual LOD allocation for
            # explicit native allocation and baked-quality review.
            r.pop('all_overlap_pairs');result=dict(status='PASS',sectors=[dict(name=row['name'],source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),**r)],resolution=row['resolution'],minimum_density=r['minimum_area_density_at_4096']*row['resolution']/4096,allocation_accepted=False)
            (sub/'layout-verification.json').write_text(json.dumps(result,indent=2)+'\n')
        results.append(dict(name=row['name'],status=result['status'],lod=row['lod']))
    result=dict(status='PASS',group=args.group,mode=args.mode,rows=results,native_verified=False,production_bound=False)
    (folder/('layout-verification.json' if args.mode=='source' else 'fbx-verification.json')).write_text(json.dumps(result,indent=2)+'\n')
    print(args.group,args.mode,'PASS',len(results))


if __name__=='__main__':main()
