"""Independent source chart overlap, collapse, border and all-LOD padding checks."""
from pathlib import Path
import contextlib, hashlib, io, json
import numpy as np
from verify_cliff_lightmap_uv import check
import verify_lightmap_padding as padding

ROOT=Path(__file__).resolve().parents[2]


def main(source=None,out=None):
    source=source or ROOT/'artifacts/environment/pier-lightmap-uv-v4'
    out=out or ROOT/'gates/pier-lightmap-uv/source-4'
    assert not out.exists(), 'Retain prior verification'
    out.mkdir(parents=True)
    manifest=json.loads((source/'manifest.json').read_text())
    rows=[]
    for row in manifest['lods']:
        name=row['name'];file=source/(name+'.npz');d=np.load(file)
        p=d['vertices'][d['loops'].reshape(-1,3)].astype(float)
        uv=d['uv1'].reshape(-1,3,2).astype(float)
        layout=check(uv,p);resolution=row['effective_resolution']
        border=float(np.minimum(uv,1-uv).min()*resolution)
        # The existing generic boundary checker names its input channel uv2.
        temporary=out/(name+'-padding-input.npz')
        np.savez_compressed(temporary,loops=d['loops'],uv2=d['uv1'])
        with contextlib.redirect_stdout(io.StringIO()):
            padding.main(temporary,out/(name+'-padding.json'),resolution)
        pad=json.loads((out/(name+'-padding.json')).read_text())
        passed=layout['overlapping_pairs']==layout['collapsed_uv_faces']==0 and layout['within_unit_square'] and border>=4-1e-4 and pad['status']=='PASS'
        result=dict(**row,status='PASS' if passed else 'FAIL',source_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                    layout=layout,padding=pad,border_pixels=border,
                    minimum_area_density=layout['minimum_area_density_at_4096']*resolution/4096)
        (out/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
        rows.append(result)
    result=dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'FAIL',lods=rows,
                scope='Source layout validity only; allocation and bake quality remain separate.')
    (source/'layout-verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({r['name']:{'status':r['status'],'overlaps':r['layout']['overlapping_pairs'],
          'collapsed':r['layout']['collapsed_uv_faces'],'padding':r['padding']['status'],
          'density':r['minimum_area_density']} for r in rows}))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    main(args.source,args.out)
