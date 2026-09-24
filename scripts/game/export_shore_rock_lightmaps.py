"""Blender MCP append-only UV1 export; original FBX render payload stays intact."""
from pathlib import Path
import hashlib,importlib.util,json
import bpy,numpy as np
from io_scene_fbx import parse_fbx,encode_bin
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/shore-rock-lightmaps-v3'
def main(version=3,folder_name='export'):
    global SOURCE
    assert version in [3,4]
    SOURCE=ROOT/f'artifacts/environment/shore-rock-lightmaps-v{version}'
    assert not bpy.data.is_dirty,'Clean source session required'
    review=json.loads((SOURCE/'layout-verification.json').read_text(encoding='utf-8'));assert review['status']=='PASS' and len(review['lods'])==8
    profile=json.loads((ROOT/'scripts/game/shore_rock_lightmaps.json').read_text(encoding='utf-8'))
    spec=importlib.util.spec_from_file_location('_shore_uv_fbx_clone',ROOT/'scripts/game/export_pier_lightmap_channel.py');helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    assert folder_name in ['export','export-v2']
    folder=SOURCE/folder_name;assert not folder.exists();folder.mkdir();rows=[]
    def element(parent,name,kind,value):
        e=encode_bin.FBXElem(name);getattr(e,'add_'+kind)(value);parent.elems.append(e);return e
    for row in review['lods']:
        base=row['base'];name=row['name'];original=ROOT/'artifacts/environment/shore-rocks-v1'/(name+'.fbx');pin=profile['assets'][base]['original_fbx_sha256'][name]
        assert hashlib.sha256(original.read_bytes()).hexdigest()==pin
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE/(base+'.blend')),use_scripts=False,load_ui=False)
        mesh=bpy.data.objects[name].data;data=np.load(SOURCE/(name+'.npz'));uv=np.empty(len(mesh.loops)*2,np.float32);mesh.uv_layers[1].data.foreach_get('uv',uv);assert np.array_equal(uv,data['uv1'].ravel())
        tree,fbx_version=parse_fbx.parse(str(original));encoded=helper.clone(tree);geometry=next(e for e in helper.child(encoded,b'Objects').elems if e.id==b'Geometry')
        assert len([e for e in geometry.elems if e.id==b'LayerElementUV'])==1
        for index in range(1,3 if version==4 else 2):
            channel=element(geometry,b'LayerElementUV','int32',index)
            element(channel,b'Version','int32',101);element(channel,b'Name','string',b'UV1ShoreLightmap' if index==1 else b'UV2LightmapWeldGuard');element(channel,b'MappingInformationType','string',b'ByPolygonVertex');element(channel,b'ReferenceInformationType','string',b'IndexToDirect')
            values=data['uv'+str(index)]
            element(channel,b'UV','float64_array',values.astype(np.float64).ravel());element(channel,b'UVIndex','int32_array',np.arange(len(values),dtype=np.int32))
            layer=element(geometry,b'Layer','int32',index);element(layer,b'Version','int32',100)
            binding=encode_bin.FBXElem(b'LayerElement');layer.elems.append(binding);element(binding,b'Type','string',b'LayerElementUV');element(binding,b'TypedIndex','int32',index)
        file=folder/(name+'.fbx');encode_bin.write(str(file),encoded,fbx_version)
        rows.append(dict(name=name,original_sha256=pin,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    result=dict(status='UV1_EXPORTED_REQUIRES_INDEPENDENT_READBACK',export_directory=folder_name,lods=rows);(SOURCE/(folder_name+'.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');return result
