"""Compare the UV-only pier FBX bytes with the accepted production exports."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import canopy_fbx as F
from verify_shore_shading import layer_values

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/pier-lightmap-uv-v4'


def geometry(file,allow_unmaterialed=False):
    value=F.parse(file,allow_unmaterialed=allow_unmaterialed)
    tree,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file))
    g=next(x for x in F.child(tree,'Objects').elems if x.id==b'Geometry')
    return value,g


def uv_layers(g):
    result=[]
    for layer in (x for x in g.elems if x.id==b'LayerElementUV'):
        assert F.child(layer,'MappingInformationType').props[0]==b'ByPolygonVertex'
        a=np.array(F.child(layer,'UV').props[0]).reshape(-1,2)
        if F.child(layer,'ReferenceInformationType').props[0]==b'IndexToDirect':a=a[np.array(F.child(layer,'UVIndex').props[0])]
        result.append(a)
    return result


def main():
    rows=[]
    manifest=json.loads((SOURCE/'manifest.json').read_text())
    for row in manifest['lods']:
        name=row['name'];file=SOURCE/'export-channel'/(name+'.fbx')
        base=ROOT/'artifacts/environment'/('pier-structure-v1' if row['base']=='SM_Pier_Understructure' else 'pier-finish-v2')/(name+'.fbx')
        current,g=geometry(file);old,bg=geometry(base);data=np.load(SOURCE/(name+'.npz'))
        exact={key:bool(np.array_equal(current[key],old[key])) for key in
               ['vertices_cm','faces','corner_normals','material_indices','material_slots','axes','unit_scale']}
        exact['axes']=current['axes']==old['axes']
        new_uv=uv_layers(g);old_uv=uv_layers(bg)
        assert len(new_uv)==2 and len(old_uv)==1
        exact['uv0']=bool(np.array_equal(new_uv[0],old_uv[0]))
        exact['uv1_source']=bool(np.array_equal(new_uv[1],data['uv1']))
        for layer,key in [('LayerElementTangent','Tangents'),('LayerElementBinormal','Binormals')]:
            exact[key]=bool(np.array_equal(layer_values(g,layer,key,current['faces'],3),layer_values(bg,layer,key,old['faces'],3)))
        for key in ['Colors','ColorIndex']:
            a=F.child(F.child(g,'LayerElementColor'),key).props
            b=F.child(F.child(bg,'LayerElementColor'),key).props
            exact[key]=all(np.array_equal(x,y) for x,y in zip(a,b)) and len(a)==len(b)
        rows.append(dict(**row,exact=exact,status='PASS' if all(exact.values()) else 'FAIL',
                         fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),baseline_sha256=hashlib.sha256(base.read_bytes()).hexdigest()))
    report=dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'FAIL',lods=rows,native_verified=False)
    (SOURCE/'fbx-verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({r['name']:{k:v for k,v in r['exact'].items() if not v} for r in rows}))
    assert report['status']=='PASS'


if __name__=='__main__':main()
