"""Blender MCP export: subset original FBX fields and append lighting/guard UVs."""
from pathlib import Path
import array, hashlib, importlib.util, json
import bpy,numpy as np
from io_scene_fbx import parse_fbx,encode_bin,data_types
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff01-lighting-v1'


def main(OUT=OUT,original=None,blend_file=None):
    original=original or ROOT/'artifacts/environment/lagoon-reshape-v1/SM_NAV_InteriorCliff_01.fbx'
    blend_file=blend_file or OUT/'Cliff01Lighting.blend'
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==blend_file.resolve()
    proof=json.loads((OUT/'layout-verification.json').read_text());assert proof['status']=='PASS'
    spec=importlib.util.spec_from_file_location('_cliff01_export',ROOT/'scripts/game/export_pier_lightmap_channel.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);child=h.child
    tree,version=parse_fbx.parse(str(original));old=next(e for e in child(tree,b'Objects').elems if e.id==b'Geometry')
    raw=np.asarray(child(old,b'PolygonVertexIndex').props[0]).reshape(-1,3);faces=np.where(raw<0,-raw-1,raw);vertices=np.asarray(child(old,b'Vertices').props[0]).reshape(-1,3)
    folder=OUT/'export';assert not folder.exists() or not any(folder.iterdir());folder.mkdir(exist_ok=True);rows=[]
    def encoded_property(kind,value):
        temporary=encode_bin.FBXElem(b'_');getattr(temporary,'add_'+kind)(value);return temporary.props[0]
    def replace(parent,name,values,kind):
        node=encode_bin.FBXElem(name);getattr(node,'add_'+('float64_array' if kind=='d' else 'int32_array'))(array.array(data_types.ARRAY_FLOAT64 if kind=='d' else data_types.ARRAY_INT32,np.asarray(values).ravel().tolist()));parent.elems[parent.elems.index(child(parent,name))]=node
    for row in proof['sectors']:
        file=OUT/(row['name']+'.npz');assert hashlib.sha256(file.read_bytes()).hexdigest()==row['source_sha256'];d=dict(np.load(file));ids=d['original_faces'];corners=(ids[:,None]*3+np.arange(3)).ravel();used,newfaces=np.unique(faces[ids],return_inverse=True);newfaces=newfaces.reshape(-1,3)
        assert np.array_equal(newfaces,d['loops'].reshape(-1,3)) and np.array_equal(vertices[used],d['vertices']*np.float32(100))
        encoded=h.clone(tree);objects=child(encoded,b'Objects');g=next(e for e in objects.elems if e.id==b'Geometry')
        oldmodel=next(e for e in child(tree,b'Objects').elems if e.id==b'Model')
        for node,rawnode in [(g,old),(next(e for e in objects.elems if e.id==b'Model'),oldmodel)]:node.props[1]=encoded_property('string',row['name'].encode()+rawnode.props[1][rawnode.props[1].index(b'\0'):])
        stream=newfaces.copy();stream[:,-1]=-stream[:,-1]-1;replace(g,b'Vertices',vertices[used],'d');replace(g,b'PolygonVertexIndex',stream,'i');edges={}
        for i,f in enumerate(newfaces):
            for j in range(3):edges.setdefault(tuple(sorted((int(f[j]),int(f[(j+1)%3])))),i*3+j)
        replace(g,b'Edges',list(edges.values()),'i')
        for layer,rawlayer in zip(g.elems,old.elems):
            if not layer.id.startswith(b'LayerElement'):continue
            mapping=child(rawlayer,b'MappingInformationType').props[0];reference=child(rawlayer,b'ReferenceInformationType').props[0]
            if mapping==b'ByPolygonVertex':
                if reference==b'IndexToDirect':
                    key={b'LayerElementNormal':b'NormalsIndex',b'LayerElementUV':b'UVIndex',b'LayerElementColor':b'ColorIndex'}[layer.id];replace(layer,key,np.asarray(child(rawlayer,key).props[0])[corners],'i')
                else:
                    assert reference==b'Direct' and layer.id in [b'LayerElementTangent',b'LayerElementBinormal'];key=b'Tangents' if layer.id==b'LayerElementTangent' else b'Binormals';replace(layer,key,np.asarray(child(rawlayer,key).props[0]).reshape(-1,3)[corners],'d')
            elif mapping==b'ByPolygon':assert layer.id==b'LayerElementSmoothing';replace(layer,b'Smoothing',np.asarray(child(rawlayer,b'Smoothing').props[0])[ids],'i')
            else:assert mapping==b'AllSame' and layer.id==b'LayerElementMaterial'
        for channel in [2,3]:
            uv=h.clone(next(e for e in old.elems if e.id==b'LayerElementUV' and e.props[0]==1));uv.props[0]=encoded_property('int32',channel);child(uv,b'Name').props[0]=encoded_property('string',('UV'+str(channel)).encode());replace(uv,b'UV',d['uv'+str(channel)],'d');replace(uv,b'UVIndex',np.arange(len(corners)),'i')
            layer=encode_bin.FBXElem(b'Layer');layer.add_int32(channel);v=encode_bin.FBXElem(b'Version');v.add_int32(100);entry=encode_bin.FBXElem(b'LayerElement');typ=encode_bin.FBXElem(b'Type');typ.add_string(b'LayerElementUV');index=encode_bin.FBXElem(b'TypedIndex');index.add_int32(channel);entry.elems=[typ,index];layer.elems=[v,entry];g.elems.extend([uv,layer])
        target=folder/(row['name']+'.fbx');encode_bin.write(str(target),encoded,version);rows.append(dict(name=row['name'],triangles=len(ids),sha256=hashlib.sha256(target.read_bytes()).hexdigest()))
    result=dict(status='EXPORTED_REQUIRES_INDEPENDENT_READBACK',sectors=rows,original_sha256=hashlib.sha256(original.read_bytes()).hexdigest());(OUT/'export.json').write_text(json.dumps(result,indent=2)+'\n');return result
