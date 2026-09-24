"""Compare native sector LOD0 with the original native surface and authored UV2."""
from pathlib import Path
import gzip,json,argparse,numpy as np
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-lighting-sectors-v2'
def read(p,key):return np.asarray(json.loads(gzip.decompress(p.read_bytes()))[key])
def key(t):return tuple(sorted(map(tuple,t[:,:3])))
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--prefix",default="lighting-sectors-read-");parser.add_argument("--output",default="native-lod0-verification.json");args=parser.parse_args()
    base=read(ROOT/'gates/mcp/cliff-lods-fresh-read-0/render.json.gz','triangles')
    lookup={key(t):(i,t) for i,t in enumerate(base)};assert len(lookup)==len(base)
    colors=read(ROOT/'gates/mcp/lighting-sectors-colors-1/SM_NAV_InteriorCliff_02_A.json.gz','vertices')
    color_lookup={}
    for row in colors:
        k=tuple(row[:3]);v=tuple(row[3:]);assert k not in color_lookup or color_lookup[k]==v
        color_lookup[k]=v
    results=[];seen=[]
    for index,file in enumerate(sorted(SOURCE.glob('*.npz'))):
        d=np.load(file);p=d['vertices'][d['loops'].reshape(-1,3)]*np.float32(100);p[:,:,1]*=-1
        uv=d['uv2'].reshape(-1,3,2).copy();uv[:,:,1]=1-uv[:,:,1]
        expected={key(t):(t,q) for t,q in zip(p,uv)}
        a=read(ROOT/f'gates/mcp/{args.prefix}{index}/render.json.gz','triangles')
        err=0.;uv_err=0.
        for t in a:
            k=key(t);i,b=lookup[k];seen.append(i)
            order=[next(j for j in range(3) if np.array_equal(x[:3],b[j,:3])) for x in t]
            assert order in [[0,1,2],[1,2,0],[2,0,1]]
            err=max(err,float(np.max(np.abs(t[:,:16]-b[order,:16]))))
            ep,eu=expected[k];order=[next(j for j in range(3) if np.array_equal(x[:3],ep[j])) for x in t]
            uv_err=max(uv_err,float(np.max(np.abs(t[:,16:18]-eu[order]))))
        c=read(ROOT/f'gates/mcp/lighting-sectors-colors-1/{file.stem}.json.gz','vertices')
        assert all(tuple(row[3:])==color_lookup[tuple(row[:3])] for row in c)
        assert err==0 and uv_err<1e-7,(file.stem,err,uv_err)
        results.append(dict(name=file.stem,triangles=len(a),original_position_basis_uv01_max_error=err,authored_uv2_max_error=uv_err,render_vertex_colors_exact=True))
    assert sorted(seen)==list(range(len(base)))
    result=dict(status='PASS',all_original_native_triangles_once=True,sectors=results)
    (SOURCE/args.output).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
