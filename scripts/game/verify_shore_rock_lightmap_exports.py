"""Verify that UV1 is the only changed FBX payload in all eight rock exports."""
from pathlib import Path
import sys,json,hashlib,array,argparse,numpy as np
import canopy_fbx as F
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
def equal(a,b):
    assert a.id==b.id and a.props_type==b.props_type and len(a.props)==len(b.props)
    for x,y in zip(a.props,b.props):
        if isinstance(x,array.array):assert type(x)==type(y) and x.typecode==y.typecode and x.tobytes()==y.tobytes()
        else:assert x==y
    assert len(a.elems)==len(b.elems)
    for x,y in zip(a.elems,b.elems):equal(x,y)
def main():
    global SOURCE
    parser=argparse.ArgumentParser();parser.add_argument('--version',type=int,choices=[3,4],default=3);parser.add_argument('--export-folder',choices=['export','export-v2'],default='export');args=parser.parse_args();SOURCE=ROOT/f'artifacts/environment/shore-rock-lightmaps-v{args.version}'
    source=json.loads((SOURCE/(args.export_folder+'.json')).read_text(encoding='utf-8'));rows=[]
    for row in source['lods']:
        name=row['name'];oldfile=ROOT/'artifacts/environment/shore-rocks-v1'/(name+'.fbx');file=SOURCE/args.export_folder/(name+'.fbx')
        assert hashlib.sha256(oldfile.read_bytes()).hexdigest()==row['original_sha256'] and hashlib.sha256(file.read_bytes()).hexdigest()==row['fbx_sha256']
        old=F.parse(oldfile);new=F.parse(file);parser=sys.modules['_canopy_binary_fbx.parse_fbx'];a,av=parser.parse(str(oldfile));b,bv=parser.parse(str(file));assert av==bv
        geometry=next(x for x in F.child(b,'Objects').elems if x.id==b'Geometry')
        channels=[1,2] if args.version==4 else [1]
        added=[e for e in geometry.elems if e.id in [b'LayerElementUV',b'Layer'] and e.props[0] in channels];assert len(added)==2*len(channels)
        d=np.load(SOURCE/(name+'.npz'))
        for index in channels:
            uvnode=next(e for e in added if e.id==b'LayerElementUV' and e.props[0]==index);uv=np.asarray(F.child(uvnode,'UV').props[0]).reshape(-1,2)[np.asarray(F.child(uvnode,'UVIndex').props[0])]
            assert np.array_equal(uv,d['uv'+str(index)])
        assert np.array_equal(old['vertices_cm'],d['vertices']*np.float32(100)) and np.array_equal(old['faces'],d['loops'].reshape(-1,3)),'Saved source and original export topology correspondence'
        geometry.elems[:]=[e for e in geometry.elems if e not in added];equal(a,b)
        rows.append(dict(name=name,triangles=len(new['faces']),uv_channels=new['uv_count'],all_original_fbx_payloads_exact=True,authored_uv1_exact=True,fbx_sha256=row['fbx_sha256']))
    assert len(rows)==8
    result=dict(status='PASS',lods=rows);(SOURCE/'fbx-verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
