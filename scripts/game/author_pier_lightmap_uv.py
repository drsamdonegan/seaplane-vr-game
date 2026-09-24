"""Add only a bake UV channel to the inspected pier, through Blender MCP."""
from pathlib import Path
import bpy, hashlib, importlib.util, json
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'artifacts/environment/pier-structure-v1/PierStructure.blend'
OUT = ROOT/'artifacts/environment/pier-lightmap-uv-v2'
PARTS = {'SM_Pier_BeachRamp': ([1040, 12], 256),
         'SM_Pier_HingeApron': ([368, 12], 128),
         'SM_Pier_Neck': ([6584, 12], 512),
         'SM_Pier_Understructure': ([2672, 1456, 624], 1024)}


def array(items, prop, width, dtype=np.float32):
    result = np.empty(len(items)*width, dtype=dtype)
    items.foreach_get(prop, result)
    return result.reshape(-1, width)


def snapshot(mesh):
    result = dict(vertices=array(mesh.vertices,'co',3), loops=array(mesh.loops,'vertex_index',1,np.int32),
                normals=array(mesh.corner_normals,'vector',3), uv0=array(mesh.uv_layers[0].data,'uv',2),
                materials=array(mesh.polygons,'material_index',1,np.int32),
                smooth=array(mesh.polygons,'use_smooth',1,np.bool_))
    result.update({'color_'+a.name:array(a.data,'color',4) for a in mesh.color_attributes})
    return result


def main():
    assert not OUT.exists(), 'Retain prior source preparation'
    assert not bpy.data.is_dirty, 'Inspect/save current Blender state before opening source'
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    pin = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    originals = {o.name:snapshot(o.data) for o in bpy.data.objects if o.type=='MESH'}
    transforms = {o.name:[list(row) for row in o.matrix_world] for o in bpy.data.objects}
    materials = {o.name:[m.name if m else None for m in o.data.materials]
                 for o in bpy.data.objects if o.type=='MESH'}
    OUT.mkdir(parents=True)
    rows = []
    for base, (counts, resolution) in PARTS.items():
        for lod, count in enumerate(counts):
            name = base+('_LOD'+str(lod) if lod else '')
            obj = bpy.data.objects[name]
            mesh = obj.data
            assert len(mesh.polygons)==count and all(len(p.vertices)==3 for p in mesh.polygons)
            assert len(mesh.uv_layers)==1 and not obj.modifiers and tuple(obj.scale)==(1,1,1)
            effective = resolution//2**lod
            mesh.uv_layers.new(name='UV1PierLightmap',do_init=False)
            mesh.uv_layers.active_index=1
            bpy.ops.object.select_all(action='DESELECT')
            obj.hide_set(False)
            obj.select_set(True)
            bpy.context.view_layer.objects.active=obj
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.select_all(action='SELECT')
            # Keep each bevel with its broad adjacent face rather than allocating
            # thousands of sub-pixel bevel charts. Geometry/normals stay fixed.
            assert bpy.ops.uv.smart_project(angle_limit=np.deg2rad(66),island_margin=8/effective,
                                            area_weight=0,correct_aspect=True,scale_to_bounds=False)=={'FINISHED'}
            assert bpy.ops.uv.pack_islands('EXEC_DEFAULT',rotate=True,rotate_method='ANY',scale=True,
                       merge_overlap=False,margin_method='FRACTION',margin=8/effective,
                       shape_method='CONCAVE')=={'FINISHED'}
            bpy.ops.object.mode_set(mode='OBJECT')
            uv=array(mesh.uv_layers[1].data,'uv',2)*(1-8/effective)+4/effective
            mesh.uv_layers[1].data.foreach_set('uv',uv.ravel())
            mesh.uv_layers.active_index=0
            mesh.uv_layers[0].active_render=True
            assert all(np.array_equal(value,snapshot(mesh)[key]) for key,value in originals[name].items())
            np.savez_compressed(OUT/(name+'.npz'),**originals[name],uv1=uv)
            rows.append(dict(name=name,base=base,lod=lod,triangles=count,
                             provisional_base_resolution=resolution,effective_resolution=effective))
    for obj in bpy.data.objects:
        assert transforms[obj.name]==[list(row) for row in obj.matrix_world]
        if obj.type=='MESH':
            assert materials[obj.name]==[m.name if m else None for m in obj.data.materials]
            assert all(np.array_equal(value,snapshot(obj.data)[key]) for key,value in originals[obj.name].items())
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'PierLightmapUV.blend'))
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==pin
    report=dict(status='SOURCE_SAVED_REQUIRES_LAYOUT_VERIFICATION',source_sha256=pin,
                source=str(SOURCE.relative_to(ROOT)),candidate_sha256=hashlib.sha256((OUT/'PierLightmapUV.blend').read_bytes()).hexdigest(),
                preserved_objects=len(originals),lods=rows,production_changed=False,bake_attempted=False)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def export():
    verification=json.loads((OUT/'layout-verification.json').read_text())
    assert verification['status']=='PASS', 'All source layouts must pass before export'
    folder=OUT/'export-v2'
    assert not folder.exists(), 'Preserve previous exports'
    folder.mkdir()
    rows=[]
    for row in verification['lods']:
        name=row['name']
        assert hashlib.sha256((OUT/(name+'.npz')).read_bytes()).hexdigest()==row['source_sha256']
        bpy.ops.wm.open_mainfile(filepath=str(OUT/'PierLightmapUV.blend'),use_scripts=False,load_ui=False)
        obj=bpy.data.objects[name]
        expected=np.load(OUT/(name+'.npz'))
        assert all(np.array_equal(expected[k],v) for k,v in snapshot(obj.data).items())
        assert np.array_equal(expected['uv1'],array(obj.data.uv_layers[1].data,'uv',2))
        if name.startswith('SM_Pier_Understructure'):
            # Match the accepted understructure export: a data copy retains the
            # metre-space normal cache while its coordinates convert to cm.
            duplicate=obj.copy();duplicate.data=obj.data.copy()
            bpy.context.scene.collection.objects.link(duplicate)
            obj=duplicate
        bpy.ops.object.select_all(action='DESELECT')
        obj.hide_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        if name.startswith('SM_Pier_Understructure'):
            for vertex in obj.data.vertices:vertex.co*=100
        else:
            obj.data.vertices.foreach_set('co',(expected['vertices']*np.float32(100)).ravel())
            obj.data.update()
        bpy.context.scene.unit_settings.scale_length=.01
        file=folder/(name+'.fbx')
        assert bpy.ops.export_scene.fbx(filepath=str(file),use_selection=True,object_types={'MESH'},global_scale=1,
            apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',
            use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,
            bake_space_transform=False,path_mode='STRIP',embed_textures=False)=={'FINISHED'}
        rows.append(dict(name=name,fbx_sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'PierLightmapUV.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    return dict(status='EXPORTED_REQUIRES_FBX_VERIFICATION',lods=rows,dirty=False)


def repair_last_lod():
    """Unfold the 52 inspected rectangular members as connected box nets."""
    global OUT
    previous=OUT
    OUT=ROOT/'artifacts/environment/pier-lightmap-uv-v3'
    assert not OUT.exists() and not bpy.data.is_dirty
    review=json.loads((previous/'layout-verification.json').read_text())
    assert [r['name'] for r in review['lods'] if r['status']!='PASS']==['SM_Pier_Understructure_LOD2']
    bpy.ops.wm.open_mainfile(filepath=str(previous/'PierLightmapUV.blend'),use_scripts=False,load_ui=False)
    obj=bpy.data.objects['SM_Pier_Understructure_LOD2'];mesh=obj.data
    before=snapshot(mesh);vertices=before['vertices'].astype(float)
    assert len(vertices)==416 and len(mesh.polygons)==624
    uv=np.zeros((len(mesh.loops),2),dtype=np.float32)
    for poly in mesh.polygons:
        ids=np.array(poly.vertices);group=int(ids[0]//8)
        assert (ids//8==group).all(), 'Expected one rectangular member per connected component'
        v=vertices[group*8:group*8+8]
        edges=np.linalg.norm(np.roll(v[:4],-1,axis=0)-v[:4],axis=1)
        assert np.allclose(edges[:2],edges[2:],atol=2e-5,rtol=0)
        shift=v[4:]-v[:4]
        assert np.allclose(shift,shift[0],atol=2e-5,rtol=0)
        length=float(np.linalg.norm(shift[0]));width,depth=edges[:2]
        assert abs(np.dot(v[1]-v[0],v[3]-v[0]))<2e-5
        local=ids%8;ring=local//4;corner=local%4
        if len(set(ring))==1:
            coords=[(0,0),(width,0),(width,-depth),(0,-depth)] if ring[0]==0 else [(0,length),(width,length),(width,length+depth),(0,length+depth)]
            mapped=[coords[j] for j in corner]
        else:
            perimeter=np.r_[0,np.cumsum(edges)]
            seam=0 in corner and 3 in corner
            mapped=[(perimeter[4 if seam and j==0 else j],length*r) for j,r in zip(corner,ring)]
        uv[list(poly.loop_indices)]=np.array(mapped)+[group*100,0]
    mesh.uv_layers[1].data.foreach_set('uv',uv.ravel());mesh.uv_layers.active_index=1
    bpy.ops.object.select_all(action='DESELECT');obj.hide_set(False);obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
    resolution=256
    assert bpy.ops.uv.pack_islands('EXEC_DEFAULT',rotate=True,rotate_method='ANY',scale=True,
                merge_overlap=False,margin_method='FRACTION',margin=8/resolution,shape_method='CONCAVE')=={'FINISHED'}
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=array(mesh.uv_layers[1].data,'uv',2)*(1-8/resolution)+4/resolution
    mesh.uv_layers[1].data.foreach_set('uv',uv.ravel());mesh.uv_layers.active_index=0;mesh.uv_layers[0].active_render=True
    assert all(np.array_equal(v,snapshot(mesh)[k]) for k,v in before.items())
    OUT.mkdir(parents=True)
    for file in previous.glob('*.npz'):
        if file.stem==obj.name:np.savez_compressed(OUT/file.name,**before,uv1=uv)
        else:
            expected=np.load(file)
            other=bpy.data.objects[file.stem]
            assert all(np.array_equal(expected[k],v) for k,v in snapshot(other.data).items())
            assert np.array_equal(expected['uv1'],array(other.data.uv_layers[1].data,'uv',2))
            (OUT/file.name).write_bytes(file.read_bytes())
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'PierLightmapUV.blend'))
    report=json.loads((previous/'manifest.json').read_text())
    report.update(status='SOURCE_SAVED_REQUIRES_LAYOUT_VERIFICATION',repair='LOD2: 52 exact connected rectangular box nets; other eight layouts unchanged',
                  candidate_sha256=hashlib.sha256((OUT/'PierLightmapUV.blend').read_bytes()).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
