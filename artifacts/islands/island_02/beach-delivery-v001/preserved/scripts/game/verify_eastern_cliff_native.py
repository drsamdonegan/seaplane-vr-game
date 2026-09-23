"""Compare structural FBX corners with the native source and render buffers."""
from pathlib import Path
import hashlib,json,gzip
import numpy as np
import canopy_fbx as F
from verify_pier_lightmap_exports import geometry,uv_layers
from verify_pier_lightmap_native import matched
from scipy.spatial import cKDTree
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]

def matched_occurrences(before,after,channels,stage):
    """Match every occurrence, including coincident faces at an embedded scan rim.

    Position, winding, UV and normal tolerances are identical to the regular
    checker. Duplicate multiplicity is preserved; no triangle is discarded.
    """
    unique,ids=np.unique(before[:,:,:3].reshape(-1,3),axis=0,return_inverse=True)
    distances,indices=cKDTree(unique).query(after[:,:,:3].reshape(-1,3))
    assert distances.max()<.02
    bk,bv,bc=canonical(ids.reshape(-1,3),np.zeros(len(before)),before)
    ak,av,ac=canonical(indices.reshape(-1,3),np.zeros(len(after)),after)
    assert np.array_equal(bk,ak),'Exact triangle multiplicity'
    _,starts,counts=np.unique(bk,axis=0,return_index=True,return_counts=True)
    for start,count in zip(starts[counts>1],counts[counts>1]):
        unused=list(range(int(start),int(start+count)));ordered=[]
        for i in range(int(start),int(start+count)):
            matches=[j for j in unused if np.dot(bc[i],ac[j])>0
                     and np.max(abs(bv[i,:,:3]-av[j,:,:3]))<.02
                     and np.max(abs(bv[i,:,-2*channels:]-av[j,:,-2*channels:]))<2e-6
                     and (stage!='render' or np.max(abs(bv[i,:,3:6]-av[j,:,3:6]))<.02)]
            assert matches,'Each coincident face must retain its own attributes and winding'
            j=matches[0];unused.remove(j);ordered.append(j)
        av[start:start+count]=av[ordered].copy();ac[start:start+count]=ac[ordered].copy()
    assert (np.sum(bc*ac,axis=1)>0).all()
    return bv,av,int(np.sum(counts[counts>1]-1))


def main(run='cliff-structure-read-2',colour_run='cliff-structure-colors-1',output='gates/cliff-natural/structure7-native-verification.json',part=None):
    profile=json.loads((ROOT/'scripts/game/continuous_cliff_native.json').read_text())
    if part:profile=next(p for p in profile['parts']+profile.get('collision_parts',[]) if p['name']==part)
    source=ROOT/profile['source_directory'];name=profile['name']
    folder=ROOT/'gates/mcp'/run;r=json.loads((folder/'result.json').read_text())
    assert r['result']=='CONTINUOUS_CLIFF_READ_PASS'
    rb=r['readback']
    folder=Path(rb.get('directory',folder))
    f,g=geometry(source/(name+'.fbx'));pos=f['vertices_cm'][f['faces']]*[1,-1,1]
    normals=f['corner_normals'].reshape(-1,3,3)*[1,-1,1]
    uvs=[np.stack((v[:,0],np.float32(1)-v[:,1]),axis=1).reshape(-1,3,2) for v in uv_layers(g)]
    rows={}
    for stage in ['source','render']:
        file=folder/(stage+'.json.gz');assert hashlib.sha256(file.read_bytes()).hexdigest()==rb[stage+'_sha256']
        actual=np.asarray(json.loads(gzip.decompress(file.read_bytes()))['triangles']);channels=rb['uv_channels'];assert channels==len(uvs)
        want=np.concatenate(([pos,normals] if stage=='render' else [pos])+uvs,axis=2)
        if stage=='render':actual=np.concatenate([actual[:,:,:6],actual[:,:,12:]],axis=2)
        if profile.get('coincident_scan_rim'):
            wanted,observed,duplicates=matched_occurrences(want,actual,channels,stage)
        else:
            wanted,observed=matched(want,actual);duplicates=0
        pe=float(np.abs(wanted[:,:,:3]-observed[:,:,:3]).max());ue=float(np.abs(wanted[:,:,-2*channels:]-observed[:,:,-2*channels:]).max())
        assert pe<.02 and ue<2e-6,(stage,pe,ue)
        rows[stage]=dict(triangles=len(actual),position_error_cm=pe,uv_error=ue,uv_channels=channels,oriented_topology=True,coincident_face_occurrences=duplicates)
        if stage=='render':
            ne=float(np.abs(wanted[:,:,3:6]-observed[:,:,3:6]).max());assert ne<.02,ne;rows[stage]['normal_error']=ne
    result=dict(status='PASS',source_fbx_sha256=hashlib.sha256((source/(name+'.fbx')).read_bytes()).hexdigest(),readback=rb,checks=rows,
                scope='Every source/render triangle, winding, position, corner normal and UV. Geometry transport only; no material appearance, tangent-space texture or collision acceptance.')
    out=ROOT/output;assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--colour-run',required=True);p.add_argument('--output',required=True);p.add_argument('--part');a=p.parse_args();main(a.run,a.colour_run,a.output,a.part)
