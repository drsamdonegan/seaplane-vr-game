"""Blender MCP: restore source material inputs on the already repaired pine geometry."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def snapshot(mesh):
    mesh.calc_loop_triangles()
    xyz = np.asarray([tuple(v.co) for v in mesh.vertices], dtype=np.float32)
    faces = np.asarray([tuple(t.vertices) for t in mesh.loop_triangles], dtype=np.int32)
    loops = np.asarray([i for t in mesh.loop_triangles for i in t.loops], dtype=np.int32)
    normals = np.asarray([tuple(n.vector) for n in mesh.corner_normals], dtype=np.float32)
    uv = np.asarray([tuple(v.uv) for v in mesh.uv_layers[0].data], dtype=np.float32)
    roles = np.asarray([t.material_index for t in mesh.loop_triangles], dtype=np.int32)
    return {'xyz': xyz, 'faces': faces, 'loops': loops, 'normals': normals, 'uv0': uv, 'roles': roles}

def mask_atlas(profile, out):
    atlas_dir = ROOT / profile['existing_atlas_directory']
    meta = read(atlas_dir / 'atlas-manifest.json')
    for file, value in meta['files'].items():
        assert sha(atlas_dir / file) == value
    path = (ROOT / profile['original_blend']).parent / 'textures/pine_tree_01_twig_mask_1k.png'
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = 'Non-Color'
    data = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(data)
    source = data.reshape(image.size[1], image.size[0], 4)
    assert np.max(np.abs(source[:, :, 0]-source[:, :, 1])) < 1e-7 and np.max(np.abs(source[:, :, 0]-source[:, :, 2])) < 1e-7
    alpha_image = bpy.data.images.load(str(atlas_dir / 'T_Pine_Leaves_Alpha.png'), check_existing=False)
    alpha_image.colorspace_settings.name = 'Non-Color'
    alpha_pixels = np.empty(len(alpha_image.pixels), dtype=np.float32)
    alpha_image.pixels.foreach_get(alpha_pixels)
    size, cell, padding = meta['size'], meta['cell'], meta['padding']
    alpha = alpha_pixels.reshape(size, size, 4)[:, :, 0]
    target = np.zeros((size, size, 4), dtype=np.float32); target[:, :, 3] = 1
    inner = cell-2*padding
    for tile in meta['tiles']:
        low, high = np.asarray(tile['source_uv_low']), np.asarray(tile['source_uv_high'])
        yy, xx = np.mgrid[:inner, :inner]
        ux = (xx+.5)/inner*(high[0]-low[0])+low[0]
        vy = (yy+.5)/inner*(high[1]-low[1])+low[1]
        values = source[(vy*source.shape[0]).astype(int).clip(0,source.shape[0]-1), (ux*source.shape[1]).astype(int).clip(0,source.shape[1]-1)].copy()
        x, y = (tile['tile'] % (size//cell))*cell+padding, (tile['tile']//(size//cell))*cell+padding
        values[alpha[y:y+inner,x:x+inner] < .33, :3] = 0
        values[:, :, 3] = 1
        target[y:y+inner,x:x+inner] = values
    path_out = out / 'textures/T_Pine_Leaves_Mask.png'
    path_out.parent.mkdir(parents=True)
    image = bpy.data.images.new('Pine source transmission mask', width=size, height=size, alpha=False)
    image.colorspace_settings.name = 'Non-Color'
    image.pixels.foreach_set(target.ravel())
    image.filepath_raw, image.file_format = str(path_out), 'PNG'
    image.save()
    loaded = bpy.data.images.load(str(path_out), check_existing=False)
    loaded.colorspace_settings.name = 'Non-Color'
    actual = np.empty(len(loaded.pixels), dtype=np.float32); loaded.pixels.foreach_get(actual)
    error = float(np.max(np.abs(actual.reshape(size,size,4)-target)))
    assert error <= 1/255+1e-7
    return {'path': path_out.relative_to(ROOT).as_posix(), 'sha256': sha(path_out), 'source_sha256': sha(path), 'tiles': len(meta['tiles']), 'encoded_texel_max_error': error, 'native_srgb_required': True, 'outside_existing_alpha_mask_is_zero': True}

def export(obj, file):
    data = snapshot(obj.data)
    old_name = obj.name
    obj.name = 'AUTHORING_' + old_name
    obj.data.name = 'AUTHORING_' + old_name
    mesh = bpy.data.meshes.new(old_name)
    mesh.from_pydata([tuple(v.co*100) for v in obj.data.vertices], [], data['faces'].tolist())
    for mat in obj.data.materials: mesh.materials.append(mat)
    for poly, role in zip(mesh.polygons, data['roles']):
        poly.material_index = int(role); poly.use_smooth = True
    for layer in obj.data.uv_layers:
        target = mesh.uv_layers.new(name=layer.name)
        values = np.asarray([tuple(v.uv) for v in layer.data],dtype=np.float32)
        target.data.foreach_set('uv', values[data['loops']].ravel())
    mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',data['normals'][data['loops']].ravel())
    temp = bpy.data.objects.new(old_name,mesh); bpy.context.scene.collection.objects.link(temp)
    bpy.ops.object.select_all(action='DESELECT'); temp.select_set(True); bpy.context.view_layer.objects.active=temp
    bpy.context.scene.unit_settings.scale_length=.01
    bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    bpy.data.objects.remove(temp,do_unlink=True);bpy.data.meshes.remove(mesh);obj.name=old_name;obj.data.name=old_name

def main():
    profile=read(ROOT/'scripts/game/pine_material_parity.json')
    assert profile['phase']=='SOURCE_MATERIAL_PREPARATION_ONLY' and not bpy.data.is_dirty
    out=ROOT/profile['source_directory'];assert not out.exists()
    inspection=read(ROOT/'gates/pine-material-parity/source-inspection.json')
    pins=inspection['source_pins'];assert all(sha(Path(path))==value for path,value in pins.items())
    spec=importlib.util.spec_from_file_location('_blend_transfer',ROOT/'scripts/game/probe_pine_blend_transfer.py')
    transfer=importlib.util.module_from_spec(spec);spec.loader.exec_module(transfer)
    xyz,faces,cols,bvh,ground=transfer.source_data()
    # Vertex painting must be continuous at shared source trunk vertices for this lookup.
    lo=np.full(len(xyz),np.inf);hi=np.full(len(xyz),-np.inf)
    np.minimum.at(lo,faces.ravel(),cols.ravel());np.maximum.at(hi,faces.ravel(),cols.ravel())
    used=np.isfinite(lo);assert np.max(hi[used]-lo[used])<1e-7,'Source Col has corner discontinuities; use UV-aware transfer'
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/profile['repaired_blend']),use_scripts=False,load_ui=False)
    objects=sorted((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:o.name);assert len(objects)==4
    before={o.name:snapshot(o.data) for o in objects}
    names=[m.name for m in objects[0].data.materials]
    for mat in list(bpy.data.materials):mat.name='OLD_DERIVATIVE_'+mat.name
    with bpy.data.libraries.load(str(ROOT/profile['original_blend']),link=False) as (available,loaded):
        assert all(name in available.materials for name in names)
        # The library loader replaces entries in its list with datablocks on exit.
        # Preserve our independent list of expected string names.
        loaded.materials=list(names)
    materials=list(loaded.materials);assert [m.name for m in materials]==names
    source_textures=(ROOT/profile['original_blend']).parent/'textures'
    for mat in materials:
        for node in mat.node_tree.nodes:
            if node.type=='TEX_IMAGE' and node.image:
                path=source_textures/Path(node.image.filepath).name
                assert path.is_file(),str(path)
                node.image.filepath=str(path);node.image.reload()
    out.mkdir(parents=True)
    mask=mask_atlas(profile,out)
    twig=materials[2]
    paths={'Image Texture.001':'T_Pine_Leaves_Base.png','Image Texture.002':'T_Pine_Leaves_Rough.png','Image Texture.003':'T_Pine_Leaves_Normal.png','Image Texture.004':'T_Pine_Leaves_Alpha.png','Image Texture.005':'T_Pine_Leaves_Mask.png'}
    for name,file in paths.items():
        path=out/'textures'/file if file.endswith('_Mask.png') else ROOT/profile['existing_atlas_directory']/file
        image=bpy.data.images.load(str(path),check_existing=False)
        image.colorspace_settings.name='sRGB' if file.endswith(('_Base.png','_Mask.png')) else 'Non-Color'
        twig.node_tree.nodes[name].image=image
    trunk=materials[1];nodes=trunk.node_tree.nodes
    inverse=nodes.new('ShaderNodeMapping');inverse.name='Recover original source coordinates';inverse.vector_type='POINT'
    inverse.inputs['Scale'].default_value=[1/x for x in profile['prototype_scale_xyz']]
    inverse.inputs['Location'].default_value=[0,0,ground]
    trunk.node_tree.links.new(nodes['Texture Coordinate.001'].outputs['Object'],inverse.inputs['Vector'])
    trunk.node_tree.links.new(inverse.outputs['Vector'],nodes['Mapping.001'].inputs['Vector'])
    rows=[];source_probe=read(ROOT/'gates/pine-material-parity/blend-transfer-probe.json')
    for lod,obj in enumerate(objects):
        old_name=obj.name;mesh=obj.data
        assert len(mesh.uv_layers)==1 and not mesh.color_attributes
        factor=np.zeros(len(mesh.vertices),dtype=np.float32)
        ids=sorted({v for poly in mesh.polygons if poly.material_index==1 for v in poly.vertices})
        distances=[]
        for index in ids:
            point=np.asarray(mesh.vertices[index].co)/profile['prototype_scale_xyz']+[0,0,ground]
            value,distance,_=transfer.project(point,xyz,faces,cols,bvh)
            factor[index]=np.clip(value,0,1);distances.append(distance)
        expected=source_probe['rows'][lod]['source_distance_m_quantiles'][-1]
        assert abs(max(distances)-expected)<1e-7,'Inspected transfer changed'
        layer=mesh.uv_layers.new(name='TrunkBlend')
        color=mesh.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='CORNER')
        for poly in mesh.polygons:
            for loop in poly.loop_indices:
                value=float(factor[mesh.loops[loop].vertex_index]) if poly.material_index==1 else 0
                layer.data[loop].uv=(value,0);color.data[loop].color=(value,value,value,1)
        mesh.uv_layers.active_index=0
        for index,mat in enumerate(materials):mesh.materials[index]=mat
        after=snapshot(mesh)
        assert all(np.array_equal(before[old_name][key],after[key]) for key in before[old_name]),'Material preparation changed geometry/UV0/normals'
        obj.name=profile['asset_name']+('' if lod==0 else '_LOD'+str(lod));mesh.name=obj.name
        values=np.asarray([tuple(v.uv) for v in layer.data],dtype=np.float32)
        np.savez_compressed(out/(obj.name+'.npz'),**after,uv1=values,col=np.asarray([tuple(v.color) for v in color.data],dtype=np.float32))
        pts=after['xyz']*[100,-100,100]
        rows.append({'lod':lod,'name':obj.name,'triangles':len(after['faces']),'triangles_by_role':np.bincount(after['roles'],minlength=4).tolist(),'bounds_unreal_cm':[pts.min(0).tolist(),pts.max(0).tolist()],'source_transfer_distance_m_max':max(distances),'geometry_uv0_normals_preserved':True,'uv_channels':2,'trunk_blend_range':[float(factor.min()),float(factor.max())]})
    bpy.context.scene.unit_settings.scale_length=1
    blend=out/'PineMaterialSource.blend';bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for obj in objects:export(obj,out/(obj.name+'.fbx'))
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    for row in rows:
        mesh=bpy.data.objects[row['name']].data;data=np.load(out/(row['name']+'.npz'));actual=snapshot(mesh)
        assert all(np.array_equal(actual[key],data[key]) for key in actual)
        assert np.array_equal(np.asarray([tuple(v.uv) for v in mesh.uv_layers[1].data],dtype=np.float32),data['uv1'])
        assert np.array_equal(np.asarray([tuple(v.color) for v in mesh.color_attributes['Col'].data],dtype=np.float32),data['col'])
    assert not bpy.data.is_dirty and all(sha(Path(path))==value for path,value in pins.items())
    result={'result':'PINE_SOURCE_MATERIAL_INPUTS_SAVED','pid':os.getpid(),'source_pins':pins,'profile':profile,'ground_z_m':ground,'mask_atlas':mask,'lods':rows,'source_materials_restored':names,'native_imported':False,'AAA_accepted':False,'files':{file.relative_to(out).as_posix():sha(file) for file in out.rglob('*') if file.is_file()}}
    (out/'manifest.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    return {'result':result['result'],'pid':os.getpid(),'lods':len(rows),'mask_atlas_tiles':mask['tiles'],'receipt':str(out/'manifest.json'),'dirty':bpy.data.is_dirty}
