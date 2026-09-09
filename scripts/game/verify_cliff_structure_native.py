"""Compare structural FBX corners with the native source and render buffers."""
from pathlib import Path
import hashlib,json,gzip
import numpy as np
import canopy_fbx as F
from verify_pier_lightmap_exports import geometry,uv_layers
from verify_pier_lightmap_native import matched
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[2]


def main(run='cliff-structure-read-2',colour_run='cliff-structure-colors-1',output='gates/cliff-natural/structure7-native-verification.json'):
    p=json.loads((ROOT/'scripts/game/cliff_structure_native.json').read_text());source=ROOT/p['source']
    folder=ROOT/'gates/mcp'/run;r=json.loads((folder/'result.json').read_text())
    assert r['result']=='CLIFF_STRUCTURE_READ_PASS'
    rb=r['readback']
    f,g=geometry(source/'SM_CliffStructure_02A.fbx');pos=f['vertices_cm'][f['faces']]*[1,-1,1]
    normals=f['corner_normals'].reshape(-1,3,3)*[1,-1,1]
    uvs=[np.stack((v[:,0],np.float32(1)-v[:,1]),axis=1).reshape(-1,3,2) for v in uv_layers(g)]
    c=F.child(g,'LayerElementColor');values=np.array(F.child(c,'Colors').props[0]).reshape(-1,4)
    if F.child(c,'ReferenceInformationType').props[0]==b'IndexToDirect':values=values[np.array(F.child(c,'ColorIndex').props[0])]
    mapping=F.child(c,'MappingInformationType').props[0]
    if mapping in (b'ByVertice',b'ByVertex'):values=values[f['faces'].reshape(-1)]
    else:assert mapping==b'ByPolygonVertex'
    colours=values.reshape(-1,3,4);rows={}
    for stage in ['source','render']:
        file=folder/(stage+'.json.gz');assert hashlib.sha256(file.read_bytes()).hexdigest()==rb[stage+'_sha256']
        actual=np.asarray(json.loads(gzip.decompress(file.read_bytes()))['triangles']);channels=rb['uv_channels'];assert channels==len(uvs)
        want=np.concatenate(([pos,normals] if stage=='render' else [pos])+uvs,axis=2)
        if stage=='render':actual=np.concatenate([actual[:,:,:6],actual[:,:,12:]],axis=2)
        wanted,observed=matched(want,actual)
        pe=float(np.abs(wanted[:,:,:3]-observed[:,:,:3]).max());ue=float(np.abs(wanted[:,:,-2*channels:]-observed[:,:,-2*channels:]).max())
        assert pe<.02 and ue<2e-6,(stage,pe,ue)
        rows[stage]=dict(triangles=len(actual),position_error_cm=pe,uv_error=ue,uv_channels=channels,oriented_topology=True)
        if stage=='render':
            ne=float(np.abs(wanted[:,:,3:6]-observed[:,:,3:6]).max());assert ne<.02,ne;rows[stage]['normal_error']=ne
    colour_folder=ROOT/'gates/mcp'/colour_run;cr=json.loads((colour_folder/'result.json').read_text());file=colour_folder/'colors.json.gz'
    assert cr['result']=='CLIFF_STRUCTURE_READ_COLORS_PASS' and hashlib.sha256(file.read_bytes()).hexdigest()==cr['colors_sha256']
    native=json.loads(gzip.decompress(file.read_bytes()));assert native['present']
    actual=np.asarray(native['vertices']);wanted=np.concatenate([pos.reshape(-1,3),colours.reshape(-1,4)[:,3:]],axis=1)
    have=actual[:,[0,1,2,6]];scale=np.array([.02,.02,.02,1/255+1e-5]);distance,indices=cKDTree(wanted/scale).query(have/scale)
    delta=np.abs(wanted[indices]-have);assert delta[:,:3].max()<.02 and delta[:,3].max()<=1/255+1e-5
    rows['linear_alpha_mask']=dict(vertices=len(have),maximum_error=float(delta[:,3].max()))
    result=dict(status='PASS',source_fbx_sha256=hashlib.sha256((source/'SM_CliffStructure_02A.fbx').read_bytes()).hexdigest(),readback=rb,checks=rows,
                scope='Every source/render triangle, winding, position, corner normal, UV and linear alpha mask. RGB colour-space conversion recorded separately from shape; no tangent-space texture or collision acceptance.')
    out=ROOT/output;assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--run',required=True);p.add_argument('--colour-run',required=True);p.add_argument('--output',required=True);a=p.parse_args();main(a.run,a.colour_run,a.output)
