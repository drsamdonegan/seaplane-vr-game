"""Independent binary FBX/source-array correspondence check; no scene mutation."""
from pathlib import Path
import json,importlib
import numpy as np
import canopy_fbx as F
ROOT=Path(__file__).resolve().parents[2];SOURCE=ROOT/'artifacts/environment/beach-stone-patch-export-v4'
def layer_data(g,kind,values,index,width,faces):
    layer=F.child(g,kind);data=np.array(F.child(layer,values).props[0]).reshape(-1,width)
    mode=F.child(layer,'ReferenceInformationType').props[0]
    if mode==b'IndexToDirect':data=data[np.array(F.child(layer,index).props[0])]
    else:assert mode==b'Direct'
    mapping=F.child(layer,'MappingInformationType').props[0]
    if mapping in [b'ByVertice',b'ByVertex']:data=data[faces.reshape(-1)]
    else:assert mapping==b'ByPolygonVertex'
    return data
def main():
    manifest=json.loads((SOURCE/'manifest.json').read_text());rows=[]
    for row in manifest['lods']:
        path=SOURCE/(row['name']+'.fbx');f=F.parse(path);a=np.load(SOURCE/(row['name']+'.npz'))
        assert np.array_equal(f['faces'],a['faces'])
        parser=importlib.import_module('_canopy_binary_fbx.parse_fbx');root,_=parser.parse(str(path));g=next(o for o in F.child(root,'Objects').elems if o.id==b'Geometry')
        uv=layer_data(g,'LayerElementUV','UV','UVIndex',2,f['faces']);colour=layer_data(g,'LayerElementColor','Colors','ColorIndex',4,f['faces'])
        errors=dict(position_cm=float(np.max(abs(f['vertices_cm']-a['xyz'].astype(float)*100))),normal=float(np.max(abs(f['corner_normals']-a['normals']))),uv=float(np.max(abs(uv-a['uv']))),colour=float(np.max(abs(colour-a['colour'][a['faces'].reshape(-1)]))))
        actual=f['corner_normals'];expected=a['normals'].astype(float)
        lengths=np.linalg.norm(actual,axis=1);expected_lengths=np.linalg.norm(expected,axis=1)
        cosine=np.sum(actual*expected,axis=1)/(lengths*expected_lengths)
        errors['normal_angle_degrees']=float(np.max(np.degrees(np.arccos(np.clip(cosine,-1,1)))))
        # Compare directions in angular units; Blender's stored custom normals are not bit-exact vectors.
        assert errors['position_cm']<.001 and max(errors['uv'],errors['colour'])<1e-5,errors
        assert errors['normal_angle_degrees']<.05 and np.max(abs(lengths-1))<1e-5,errors
        assert f['uv_count']==f['color_count']==1 and abs(f['unit_scale']-1)<1e-6
        t=f['vertices_cm'][f['faces']];cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);assert np.linalg.norm(cross,axis=1).min()>1e-6
        bad=int((np.sum(cross*f['corner_normals'].reshape(-1,3,3).mean(1),axis=1)<=0).sum())
        assert bad==0,'Export contains opposing smooth normals'
        rows.append(dict(name=row['name'],triangles=len(t),errors=errors,uv_channels=f['uv_count'],colour_channels=f['color_count'],nonpositive_average_normal_faces=bad))
    result=dict(result='FBX_CORRESPONDENCE_PASS',lods=rows,native_import_verified=False)
    (ROOT/'gates/beach-scatter/export-preflight.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
