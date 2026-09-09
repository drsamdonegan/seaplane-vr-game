"""Blender MCP: append verified UVs to exact native render-LOD FBX payloads."""
from pathlib import Path
from collections import Counter
import array,hashlib,importlib.util,json
import bpy,numpy as np
from io_scene_fbx import parse_fbx,encode_bin,data_types
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/scanned-lighting-v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(index):
    spec=importlib.util.spec_from_file_location('_scan_export_base',ROOT/'scripts/game/export_pier_lightmap_channel.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h);child=h.child
    manifest=json.loads((OUT/'manifest.json').read_text());assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==(OUT/'ScannedLighting.blend').resolve() and sha(OUT/'ScannedLighting.blend')==manifest['blend_sha256'];row=manifest['rows'][index];assert row['lighting_file']=='lighting-repaired.npz'
    plan=json.loads((ROOT/row['repair_plan']).read_text());assert plan['status']=='CALCULATED_LAYOUT_NOT_AUTHORED' and json.loads((ROOT/row['repair_plan']).with_name('padding.json').read_text())['status']=='PASS'
    data=np.load(OUT/row['name']/row['lighting_file']);source=ROOT/row['source'];assert sha(source)==row['source_sha256'];tree,version=parse_fbx.parse(str(source));raw_objects=child(tree,b'Objects').elems;geoms=[e for e in raw_objects if e.id==b'Geometry'];old=geoms[row['lod']];gid=old.props[0]
    connections=child(tree,b'Connections').elems;mid=next(c.props[2] for c in connections if c.props[:2]==[b'OO',gid]);oldmodel=next(e for e in raw_objects if e.id==b'Model' and e.props[0]==mid)
    vertices=np.asarray(child(old,b'Vertices').props[0]).reshape(-1,3);raw=np.asarray(child(old,b'PolygonVertexIndex').props[0]).reshape(-1,3);faces=np.where(raw<0,-raw-1,raw);assert np.array_equal(vertices,data['vertices']) and np.array_equal(faces,data['loops'].reshape(-1,3))
    def prop(kind,value):
        t=encode_bin.FBXElem(b'_');getattr(t,'add_'+kind)(value);return t.props[0]
    def replace(parent,key,values,kind):
        node=encode_bin.FBXElem(key);getattr(node,'add_'+kind)(values);parent.elems[parent.elems.index(child(parent,key))]=node
    encoded=h.clone(tree);objects=child(encoded,b'Objects');kept=[(r,e) for r,e in zip(raw_objects,objects.elems) if r.props[0] in [gid,mid] or r.id in [b'Material',b'Texture',b'Video']];objects.elems=[e for r,e in kept];ids={r.props[0] for r,e in kept};g=next(e for r,e in kept if r.props[0]==gid);model=next(e for r,e in kept if r.props[0]==mid)
    for node,oldnode in [(g,old),(model,oldmodel)]:node.props[1]=prop('string',row['name'].encode()+oldnode.props[1][oldnode.props[1].index(b'\0'):])
    target_connections=child(encoded,b'Connections');retained=[]
    for raw,c in zip(connections,target_connections.elems):
        if raw.props[1]==mid and raw.props[0]==b'OO':c.props[2]=prop('int64',0);retained.append(c)
        elif raw.props[1] in ids and raw.props[2] in ids:retained.append(c)
    target_connections.elems=retained
    definitions=child(encoded,b'Definitions');counts=Counter(r.id for r,e in kept);child(definitions,b'Count').props[0]=prop('int32',len(kept));oldtypes=[x for x in child(tree,b'Definitions').elems if x.id==b'ObjectType'];newtypes=[x for x in definitions.elems if x.id==b'ObjectType'];retained_types=[]
    for oldtype,newtype in zip(oldtypes,newtypes):
        count=counts.get(oldtype.props[0],0)
        if count:child(newtype,b'Count').props[0]=prop('int32',count);retained_types.append(newtype)
    definitions.elems=[x for x in definitions.elems if x.id!=b'ObjectType']+retained_types
    for channel in [1,2]:
        uv=h.clone(child(old,b'LayerElementUV'));uv.props[0]=prop('int32',channel);child(uv,b'Name').props[0]=prop('string',('UV'+str(channel)).encode())
        replace(uv,b'UV',array.array(data_types.ARRAY_FLOAT64,data['uv'+str(channel)].ravel().tolist()),'float64_array');replace(uv,b'UVIndex',array.array(data_types.ARRAY_INT32,range(len(faces)*3)),'int32_array')
        layer=encode_bin.FBXElem(b'Layer');layer.add_int32(channel);v=encode_bin.FBXElem(b'Version');v.add_int32(100);entry=encode_bin.FBXElem(b'LayerElement');typ=encode_bin.FBXElem(b'Type');typ.add_string(b'LayerElementUV');idx=encode_bin.FBXElem(b'TypedIndex');idx.add_int32(channel);entry.elems=[typ,idx];layer.elems=[v,entry];g.elems.extend([uv,layer])
    folder=OUT/row['name']/'export';folder.mkdir(exist_ok=False);file=folder/(row['name']+'.fbx');encode_bin.write(str(file),encoded,version);assert not bpy.data.is_dirty
    report=dict(status='EXPORTED_REQUIRES_INDEPENDENT_READBACK',name=row['name'],lod=row['lod'],source_sha256=sha(source),lighting_sha256=sha(OUT/row['name']/row['lighting_file']),fbx_sha256=sha(file));(folder/'receipt.json').write_text(json.dumps(report,indent=2)+'\n');return report
