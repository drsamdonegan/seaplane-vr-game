"""Full native LOD corner and bidirectional mask correspondence."""
from pathlib import Path
import gzip,json,hashlib
import numpy as np
from scipy.spatial import cKDTree
import canopy_fbx as F
from verify_pine_material_native import canonical
ROOT=Path(__file__).resolve().parents[2]
p=json.loads((ROOT/'scripts/game/beach_stone_patch.json').read_text());source=ROOT/p['export_directory']
m=json.loads((source/'manifest.json').read_text());file=ROOT/'gates/mcp/beach-stone-readback-1/readback.json.gz'
receipt=json.loads((file.parent/'result.json').read_text());assert receipt['result']=='BEACH_STONE_READBACK_PASS' and receipt['readback']['sha256']==hashlib.sha256(file.read_bytes()).hexdigest()
rows=[]
for lod,row in enumerate(json.loads(gzip.decompress(file.read_bytes()))['lods']):
    e=np.load(source/(m['lods'][lod]['name']+'.npz'));f=F.parse(source/(m['lods'][lod]['name']+'.fbx'))
    points=f['vertices_cm']*[1,-1,1];unique,ids=np.unique(points,axis=0,return_inverse=True);tree=cKDTree(unique)
    uv=e['uv'].reshape(-1,3,2).copy();uv[:,:,1]=np.float32(1)-uv[:,:,1]
    wanted=np.concatenate([points[e['faces']],f['corner_normals'].reshape(-1,3,3)*[1,-1,1],uv],axis=2)
    render=np.array(row['render']['vertices'])[row['render']['indices']].reshape(-1,3,8);errors={}
    for kind,actual,expected in [('source',np.array(row['source_triangles']),wanted[:,:,[0,1,2,6,7]]),('render',render,wanted)]:
        distances,indices=tree.query(actual[:,:,:3].reshape(-1,3));assert distances.max()<.02
        roles=np.zeros(len(expected),dtype=int)
        keys,want,cross=canonical(ids[e['faces']],roles,expected)
        akeys,observed,across=canonical(indices.reshape(-1,3),roles,actual)
        assert np.array_equal(keys,akeys) and (np.sum(cross*across,axis=1)>0).all()
        pos=float(np.abs(observed[:,:,:3]-want[:,:,:3]).max());uv_error=float(np.abs(observed[:,:,-2:]-want[:,:,-2:]).max())
        assert pos<.02 and uv_error<2e-6
        errors[kind]=dict(position_cm=pos,uv=uv_error,triangles=len(actual),topology_winding=True)
        if kind=='render':
            normal=float(np.abs(observed[:,:,3:6]-want[:,:,3:6]).max());assert normal<.02;errors[kind]['normal_component']=normal
    expected=np.unique(np.concatenate([points,e['colour']],axis=1),axis=0)
    scale=np.array([.02]*3+[1/255+.00001]*4)
    for kind,value in row['colours'].items():
        actual=np.array(value);_,idx=cKDTree(expected/scale).query(actual/scale);delta=np.abs(actual-expected[idx])
        _,idx=cKDTree(actual/scale).query(expected/scale);reverse=np.abs(expected-actual[idx])
        assert (delta[:,:3]<.02).all() and (reverse[:,:3]<.02).all()
        assert max(delta[:,3:].max(),reverse[:,3:].max())<=1/255+.00001
        errors[kind+'_mask']=dict(max_channel_error=float(max(delta[:,3:].max(),reverse[:,3:].max())),native_vertices=len(actual),bidirectional=True)
    rows.append(dict(lod=lod,checks=errors))
out=ROOT/'gates/beach-scatter/native-correspondence.json';assert not out.exists()
report=dict(result='BEACH_STONE_NATIVE_CORRESPONDENCE_PASS',lods=rows,scope='All three LOD positions, topology, winding, UVs, render normals and source/render masks within 8-bit colour quantization. Tangent, visual, collision and VR acceptance still pending.')
out.write_text(json.dumps(report,indent=2));print(json.dumps(report))
