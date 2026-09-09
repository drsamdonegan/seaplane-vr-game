"""Blender MCP: append the authored UV1 to the original FBX geometry payload.

Blender's centimetre-space normal recalculation changes the existing thin beam
basis. Retain every original geometry layer and add only the new lightmap layer.
The saved Blender source still owns the UV layout; independent byte readback
verifies all old geometry/normal/tangent/colour/material values and new UV1.
"""
from pathlib import Path
import hashlib,json
import bpy
from io_scene_fbx import parse_fbx,encode_bin

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/pier-lightmap-uv-v4'


def child(node,name):return next(c for c in node.elems if c.id==name)


def clone(node):
    result=encode_bin.FBXElem(node.id)
    methods={'B':'bool','C':'char','Z':'int8','Y':'int16','I':'int32','L':'int64',
             'F':'float32','D':'float64','R':'bytes','S':'string','i':'int32_array',
             'l':'int64_array','f':'float32_array','d':'float64_array','b':'bool_array','c':'byte_array'}
    for kind,value in zip(node.props_type,node.props):getattr(result,'add_'+methods[chr(kind)])(value)
    result.elems=[clone(c) for c in node.elems]
    return result


def main():
    assert Path(bpy.data.filepath).resolve()==(SOURCE/'PierLightmapUV.blend').resolve() and not bpy.data.is_dirty
    review=json.loads((SOURCE/'layout-verification.json').read_text());assert review['status']=='PASS'
    folder=SOURCE/'export-channel';assert not folder.exists();folder.mkdir()
    rows=[]
    for row in review['lods']:
        name=row['name'];original=ROOT/'artifacts/environment'/('pier-structure-v1' if row['base']=='SM_Pier_Understructure' else 'pier-finish-v2')/(name+'.fbx')
        tree,version=parse_fbx.parse(str(original));candidate,cv=parse_fbx.parse(str(SOURCE/'export-v2'/(name+'.fbx')))
        assert version==cv
        old=next(c for c in child(tree,b'Objects').elems if c.id==b'Geometry')
        new=next(c for c in child(candidate,b'Objects').elems if c.id==b'Geometry')
        assert len([c for c in old.elems if c.id==b'LayerElementUV'])==1
        added=next(c for c in new.elems if c.id==b'LayerElementUV' and c.props[0]==1)
        binding=next(c for c in new.elems if c.id==b'Layer' and c.props[0]==1)
        uv_binding=[e for e in binding.elems if e.id==b'LayerElement' and child(e,b'Type').props[0]==b'LayerElementUV']
        assert len(uv_binding)==1 and child(uv_binding[0],b'TypedIndex').props[0]==1
        layer=encode_bin.FBXElem(b'Layer');layer.add_int32(1)
        layer.elems=[clone(child(binding,b'Version')),clone(uv_binding[0])]
        encoded=clone(tree)
        geom=next(c for c in child(encoded,b'Objects').elems if c.id==b'Geometry')
        geom.elems.extend([clone(added),layer])
        file=folder/(name+'.fbx');encode_bin.write(str(file),encoded,version)
        rows.append(dict(name=name,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest(),original_sha256=hashlib.sha256(original.read_bytes()).hexdigest()))
    assert not bpy.data.is_dirty
    return dict(status='UV_CHANNEL_EXPORTED_REQUIRES_INDEPENDENT_READBACK',lods=rows)
