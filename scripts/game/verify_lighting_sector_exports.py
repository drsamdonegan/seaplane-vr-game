"""Independent binary readback for source-preserving lighting sectors."""
from pathlib import Path
import sys,json,hashlib,numpy as np
import canopy_fbx as F
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-lighting-sectors-v2'

def geometry(file):
    e=F.parse(file);root,_=sys.modules['_canopy_binary_fbx.parse_fbx'].parse(str(file))
    return e,next(x for x in F.child(root,'Objects').elems if x.id==b'Geometry')

def values(g,kind,field,index,width,layer=0):
    node=next(x for x in g.elems if x.id==kind.encode() and x.props[0]==layer)
    a=np.asarray(F.child(node,field).props[0]).reshape(-1,width)
    if F.child(node,'ReferenceInformationType').props[0]==b'IndexToDirect':a=a[np.asarray(F.child(node,index).props[0])]
    assert F.child(node,'MappingInformationType').props[0]==b'ByPolygonVertex'
    return a

def main():
    original=ROOT/'artifacts/environment/cliff-lightmap-uv-v4/export-v2/SM_NAV_InteriorCliff_02_A.fbx'
    base,g=geometry(original);rows=[];all_ids=[]
    fields=[('LayerElementNormal','Normals','NormalsIndex',3),('LayerElementTangent','Tangents','',3),('LayerElementBinormal','Binormals','',3),('LayerElementColor','Colors','ColorIndex',4)]
    source_values={k:values(g,k,f,i,w) for k,f,i,w in fields}
    for file in sorted((SOURCE/'export').glob('*.fbx')):
        d=np.load(SOURCE/(file.stem+'.npz'));ids=d['original_faces'];all_ids.extend(ids.tolist());corners=(ids[:,None]*3+np.arange(3)).ravel()
        e,new=geometry(file)
        checks=dict(model_name=e['model']==file.stem,triangles=np.array_equal(e['faces'],d['loops'].reshape(-1,3)),
                    positions=np.array_equal(e['vertices_cm'],d['vertices']*np.float32(100)),
                    original_surface=np.array_equal(e['vertices_cm'][e['faces']],base['vertices_cm'][base['faces'][ids]]),
                    material_indices=np.array_equal(e['material_indices'],base['material_indices'][ids]),
                    material_slots=e['material_slots']==base['material_slots'],units=e['unit_scale']==base['unit_scale'],axes=e['axes']==base['axes'],uv_count=e['uv_count']==3)
        for kind,field,index,width in fields:
            a=values(new,kind,field,index,width);b=source_values[kind][corners]
            checks[kind]=a.tobytes()==b.tobytes()
        for channel in range(3):checks['uv'+str(channel)]=np.array_equal(values(new,'LayerElementUV','UV','UVIndex',2,channel),d['uv'+str(channel)])
        assert all(checks.values()),(file.stem,checks)
        rows.append(dict(name=file.stem,triangles=len(ids),checks=checks,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    assert len(rows)==3 and sorted(all_ids)==list(range(len(base['faces'])))
    result=dict(status='PASS',all_original_faces_once=True,exact_original_render_basis_and_colors=True,sectors=rows,native_verified=False)
    (SOURCE/'fbx-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
