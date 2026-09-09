"""Independent UV layout validation at each authored LOD's actual allocation."""
from pathlib import Path
import json,hashlib,argparse,numpy as np
import verify_cliff_lightmap_uv as V
import verify_lightmap_padding as P
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
def main():
    global SOURCE
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,choices=[1,2,3],default=3);args=parser.parse_args()
    SOURCE=ROOT/f'artifacts/environment/shore-rock-lightmaps-v{args.version}'
    out=ROOT/f'gates/shore-rock-lightmaps/layout-v{args.version}';assert not out.exists();out.mkdir(parents=True)
    profile=json.loads((ROOT/'scripts/game/shore_rock_lightmaps.json').read_text(encoding='utf-8'));rows=[]
    for base,rule in profile['assets'].items():
        manifest=json.loads((SOURCE/(base+'-manifest.json')).read_text(encoding='utf-8'))
        assert manifest['geometry_material_basis_uv0_preserved'] and manifest['source_sha256']==rule['source_sha256']
        for row in manifest['lods']:
            file=SOURCE/(row['name']+'.npz');data=np.load(file);p=data['vertices'][data['loops'].reshape(-1,3)].astype(float)*rule['conservative_scale'];uv=data['uv1'].reshape(-1,3,2).astype(float)
            layout=V.check(uv,p);resolution=row['effective_resolution'];density=layout['minimum_area_density_at_4096']*resolution/4096;border=float(np.minimum(uv,1-uv).min()*resolution)
            (out/(row['name']+'-layout.json')).write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
            padding=out/(row['name']+'-padding.json');P.main(file,padding,resolution=resolution,pixels=profile['minimum_padding_pixels'],uv_channel='uv1');pad=json.loads(padding.read_text(encoding='utf-8'))
            passed=layout['overlapping_pairs']==0 and layout['collapsed_uv_faces']==0 and layout['within_unit_square'] and density>=profile['minimum_density'] and border>=profile['minimum_padding_pixels'] and pad['status']=='PASS'
            rows.append(dict(**row,passed=passed,measured_minimum_density=density,border_pixels=border,source_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    result=dict(status='PASS' if len(rows)==8 and all(r['passed'] for r in rows) else 'FAIL',lods=rows)
    (SOURCE/'layout-verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
