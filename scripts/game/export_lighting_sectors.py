"""Blender MCP: subset the proven FBX payload and insert the authored lightmap UVs."""
from pathlib import Path
import bpy, numpy as np, importlib.util, json, hashlib, array
from io_scene_fbx import parse_fbx,encode_bin,data_types
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/cliff-lighting-sectors-v2'

def main():
    assert Path(bpy.data.filepath).resolve()==(SOURCE/'CliffLightingSectors.blend').resolve() and not bpy.data.is_dirty
    proof=json.loads((SOURCE/'layout-verification.json').read_text());assert proof['status']=='PASS'
    spec=importlib.util.spec_from_file_location('_sector_fbx_clone',ROOT/'scripts/game/export_pier_lightmap_channel.py')
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper);child=helper.child
    original=ROOT/'artifacts/environment/cliff-lightmap-uv-v4/export-v2/SM_NAV_InteriorCliff_02_A.fbx'
    tree,version=parse_fbx.parse(str(original));old=next(c for c in child(tree,b'Objects').elems if c.id==b'Geometry')
    raw=np.array(child(old,b'PolygonVertexIndex').props[0]).reshape(-1,3);faces=np.where(raw<0,-raw-1,raw)
    original_vertices=np.array(child(old,b'Vertices').props[0]).reshape(-1,3)
    folder=SOURCE/'export';assert not folder.exists() or not any(folder.iterdir());folder.mkdir(exist_ok=True);rows=[]
    def replace(parent,name,values,kind):
        node=encode_bin.FBXElem(name);getattr(node,'add_'+('float64_array' if kind=='d' else 'int32_array'))(array.array(data_types.ARRAY_FLOAT64 if kind=='d' else data_types.ARRAY_INT32,np.asarray(values).ravel().tolist()))
        parent.elems[parent.elems.index(child(parent,name))]=node
    for row in proof['sectors']:
        name=row['name'];file=SOURCE/(name+'.npz');assert hashlib.sha256(file.read_bytes()).hexdigest()==row['source_sha256']
        data=np.load(file);selected=data['original_faces'];corners=(selected[:,None]*3+np.arange(3)).ravel()
        used,newfaces=np.unique(faces[selected],return_inverse=True);newfaces=newfaces.reshape(-1,3)
        assert np.array_equal(newfaces,data['loops'].reshape(-1,3))
        assert np.array_equal(original_vertices[used],data['vertices']*np.float32(100))
        encoded=helper.clone(tree);objects=child(encoded,b'Objects');geom=next(c for c in objects.elems if c.id==b'Geometry')
        oldmodel=next(c for c in child(tree,b'Objects').elems if c.id==b'Model')
        for node,rawnode in [(geom,old),(next(c for c in objects.elems if c.id==b'Model'),oldmodel)]:
            prop=encode_bin.FBXElem(b'_');prop.add_string(name.encode()+rawnode.props[1][rawnode.props[1].index(b'\0'):]);node.props[1]=prop.props[0]
        stream=newfaces.copy();stream[:,-1]=-stream[:,-1]-1
        replace(geom,b'Vertices',original_vertices[used],'d');replace(geom,b'PolygonVertexIndex',stream,'i')
        edges={}
        for i,f in enumerate(newfaces):
            for j in range(3):edges.setdefault(tuple(sorted((int(f[j]),int(f[(j+1)%3])))),i*3+j)
        replace(geom,b'Edges',list(edges.values()),'i')
        layer2,rawlayer2=next((c,r) for c,r in zip(geom.elems,old.elems) if r.id==b'Layer' and r.props[0]==2)
        for layer,rawlayer in zip(list(geom.elems),old.elems):
            if not layer.id.startswith(b'LayerElement'):continue
            mapping=child(rawlayer,b'MappingInformationType').props[0];reference=child(rawlayer,b'ReferenceInformationType').props[0]
            if layer.id in [b'LayerElementTangent',b'LayerElementBinormal'] and rawlayer.props[0]==2:
                geom.elems.remove(layer);continue
            if layer.id==b'LayerElementUV' and rawlayer.props[0]==2:
                replace(layer,b'UV',data['uv2'],'d');replace(layer,b'UVIndex',np.arange(len(corners)),'i')
            elif mapping==b'ByPolygonVertex':
                if reference==b'IndexToDirect':
                    key={b'LayerElementNormal':b'NormalsIndex',b'LayerElementUV':b'UVIndex',b'LayerElementColor':b'ColorIndex'}[layer.id]
                    replace(layer,key,np.array(child(rawlayer,key).props[0])[corners],'i')
                else:
                    assert reference==b'Direct' and layer.id in [b'LayerElementTangent',b'LayerElementBinormal']
                    key=b'Tangents' if layer.id==b'LayerElementTangent' else b'Binormals'
                    replace(layer,key,np.array(child(rawlayer,key).props[0]).reshape(-1,3)[corners],'d')
            elif mapping==b'ByPolygon':
                assert layer.id==b'LayerElementSmoothing';replace(layer,b'Smoothing',np.array(child(rawlayer,b'Smoothing').props[0])[selected],'i')
            else:assert mapping==b'AllSame' and layer.id==b'LayerElementMaterial'
        layer2.elems=[c for c,r in zip(layer2.elems,rawlayer2.elems) if r.id!=b'LayerElement' or child(r,b'Type').props[0] not in [b'LayerElementTangent',b'LayerElementBinormal']]
        target=folder/(name+'.fbx');encode_bin.write(str(target),encoded,version)
        rows.append(dict(name=name,fbx_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),triangles=len(selected)))
    result=dict(status='EXPORTED_REQUIRES_INDEPENDENT_READBACK',original_fbx_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),sectors=rows)
    (SOURCE/'export.json').write_text(json.dumps(result,indent=2)+'\n');return result
