"""Prove the unbound UV pilot retains the current production LOD0 render surface."""
from pathlib import Path
import argparse,gzip,hashlib,json,numpy as np
from scipy.spatial import cKDTree
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]

def main(run,out,baseline='cliff-lightmap-baseline-read-1'):
    pilot=ROOT/'gates/mcp'/run;base=ROOT/'gates/mcp'/baseline
    pr=json.loads((pilot/'result.json').read_text());br=json.loads((base/'result.json').read_text())
    rows={}
    for stage in ['source','render']:
        arrays=[]
        for folder,receipt in [(base,br),(pilot,pr)]:
            f=folder/(stage+'.json.gz');assert hashlib.sha256(f.read_bytes()).hexdigest()==receipt[stage+'_sha256']
            arrays.append(np.array(json.loads(gzip.decompress(f.read_bytes()))['triangles']))
        before,after=arrays;after=after[:,:,:before.shape[2]]
        unique,ids=np.unique(before[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
        dist,aid=cKDTree(unique).query(after[:,:,:3].reshape(-1,3))
        bk,bv,bc=canonical(ids.reshape(-1,3),np.zeros(len(before)),before)
        ak,av,ac=canonical(aid.reshape(-1,3),np.zeros(len(after)),after)
        assert np.array_equal(bk,ak) and len(np.unique(bk,axis=0))==len(bk)
        delta=np.abs(bv-av)
        rows[stage]=dict(triangles=len(before),maximum_component_difference=float(delta.max()),winding_agrees=bool((np.sum(bc*ac,axis=1)>0).all()),exact=bool(np.array_equal(bv,av)))
    report=dict(status='PASS' if all(x['exact'] and x['winding_agrees'] for x in rows.values()) else 'FAIL',run=run,baseline_run=base.name,rows=rows,
                scope='Existing source positions/UV0/UV1 and actual production render positions, normals, tangent X, bitangent and UV0/UV1 remain bit-exact after corner correspondence. Does not claim raw FBX tangent correspondence or a visual lighting pass.')
    (ROOT/out).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));assert report['status']=='PASS'
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',default='cliff-lightmap-read-2');p.add_argument('--out',default='gates/cliff-lightmap-native/preservation.json');a=p.parse_args();main(a.run,a.out)
