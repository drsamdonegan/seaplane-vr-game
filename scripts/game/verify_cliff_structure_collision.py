"""CPU comparison of MCP-read collision buffers with frozen FBX geometry."""
from pathlib import Path
import gzip,json,sys
import canopy_fbx as F
import numpy as np
from verify_pier_lightmap_exports import geometry
from verify_pier_lightmap_native import matched
ROOT=Path(__file__).resolve().parents[2]


def main():
    run=ROOT/'gates/mcp/cliff-structure8-collision-read-1'
    assert json.loads((run/'result.json').read_text())['result']=='CLIFF_STRUCTURE_COLLISION_READ_PASS'
    rows=[]
    geometry(ROOT/'artifacts/environment/cliff-structure-v8/native-export/SM_CliffStructure_02A.fbx')
    for name,file,folder in [('physical','collision/COLV_CliffStructure_02.fbx',run),('query','native-export/SM_CliffStructure_02A.fbx',run/'query')]:
        path=ROOT/'artifacts/environment/cliff-structure-v8'/file
        if name=='physical':
            tree,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(path));objects=F.child(tree,'Objects').elems
            meshes=[x for x in objects if x.id==b'Geometry'];models=[x for x in objects if x.id==b'Model'];assert len(meshes)==len(models)==1
            props=F.properties(models[0]);assert all(np.allclose(props.get(k,d),d) for k,d in [('Lcl Translation',[0,0,0]),('Lcl Rotation',[0,0,0]),('Lcl Scaling',[1,1,1])])
            assert abs(F.properties(F.child(tree,'GlobalSettings'))['UnitScaleFactor'][0]-1)<1e-7
            g=meshes[0];v=np.asarray(F.child(g,'Vertices').props[0]).reshape(-1,3);raw=np.asarray(F.child(g,'PolygonVertexIndex').props[0]).reshape(-1,3)
            assert (raw[:,:2]>=0).all() and (raw[:,2]<0).all();faces=np.where(raw<0,-raw-1,raw);want=v[faces]*[1,-1,1]
            authored=np.load(ROOT/'artifacts/environment/cliff-structure-v8/collision/source.npz');a,b=matched(want,authored['vertices'][authored['faces']]*[100,-100,100]);assert np.abs(a-b).max()<.02
        else:
            source,_=geometry(path);want=source['vertices_cm'][source['faces']]*[1,-1,1]
        for stage in ['source','render']:
            actual=np.asarray(json.loads(gzip.decompress((folder/('collision-'+stage+'.json.gz')).read_bytes()))['triangles'])
            a,b=matched(want,actual);error=float(np.abs(a-b).max());assert error<.02
            rows.append(dict(collider=name,stage=stage,triangles=len(actual),position_error_cm=error,oriented_triangles_match=True))
    result=dict(status='PASS',checks=rows,scope='All native source/render positions and oriented triangles; collision response checked separately in-engine.')
    out=ROOT/'gates/cliff-natural/structure8-collision-verification.json';assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    p=ROOT/'scripts/game/cliff_structure_native.json';profile=json.loads(p.read_text());profile['collision_transport_verified']=True;p.write_text(json.dumps(profile,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
