"""Blender MCP: preserve the surface while packing three lighting sectors."""
from pathlib import Path
import bpy, numpy as np, json, hashlib, importlib.util
ROOT=Path(__file__).resolve().parents[2]

def prepare():
    p=json.loads((ROOT/'scripts/game/lighting_sector_profile.json').read_text())
    source=ROOT/p['source'];out=ROOT/p['out']
    assert not out.exists() or not any(out.iterdir()),'Preserve candidate payloads'
    assert Path(bpy.data.filepath).resolve()==source.resolve() and not bpy.data.is_dirty
    assert hashlib.sha256(source.read_bytes()).hexdigest()==p['source_sha256']
    spec=importlib.util.spec_from_file_location('_sector_uv',ROOT/'scripts/game/author_cliff_lightmap_uv.py')
    helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
    original=bpy.data.objects[p['mesh']];mesh=original.data;data=helper.snapshot(mesh)
    oldfaces=data['loops'].reshape(-1,3);centers=data['vertices'][oldfaces].mean(1)
    masks=[centers[:,2]>=0,(centers[:,2]<0)&(centers[:,0]<50),(centers[:,2]<0)&(centers[:,0]>=50)]
    assert np.all(np.sum(masks,axis=0)==1)
    out.mkdir(parents=True,exist_ok=True);rows=[]
    for row,mask in zip(p['sectors'],masks):
        ids=np.flatnonzero(mask);vertices,inverse=np.unique(oldfaces[ids],return_inverse=True)
        new=bpy.data.meshes.new(row['name']);new.from_pydata(data['vertices'][vertices].tolist(),[],inverse.reshape(-1,3).tolist());new.update()
        for material in mesh.materials:new.materials.append(material)
        obj=original.copy();obj.name='SM_LM_'+row['name'];obj.data=new;bpy.context.scene.collection.objects.link(obj)
        for i,old in enumerate(ids):new.polygons[i].material_index=mesh.polygons[int(old)].material_index;new.polygons[i].use_smooth=mesh.polygons[int(old)].use_smooth
        oldloops=(ids[:,None]*3+np.arange(3)[None,:]).ravel()
        for layer in mesh.uv_layers:
            uv=new.uv_layers.new(name=layer.name);values=helper.array(layer.data,'uv',2)[oldloops];uv.data.foreach_set('uv',values.ravel())
        normals=data['normals'][oldloops];new.normals_split_custom_set(normals.tolist())
        new.uv_layers.active_index=2
        bpy.ops.object.select_all(action='DESELECT');obj.hide_set(False);obj.hide_viewport=False;obj.hide_render=False;obj.select_set(True);bpy.context.view_layer.objects.active=obj
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT')
        res=row['lightmap_resolution'];status=bpy.ops.uv.pack_islands('EXEC_DEFAULT',rotate=True,rotate_method='ANY',scale=True,merge_overlap=False,
                   margin_method='FRACTION',margin=p['chart_gap_pixels']/res,shape_method='CONCAVE')
        bpy.ops.object.mode_set(mode='OBJECT');assert status=={'FINISHED'}
        uv=helper.array(new.uv_layers[2].data,'uv',2);border=p['outer_border_pixels']/res;uv=uv*(1-2*border)+border;new.uv_layers[2].data.foreach_set('uv',uv.ravel())
        new.uv_layers.active_index=0;new.uv_layers[0].active_render=True
        # Reassert original corner shading after edit-mode UV packing.
        new.normals_split_custom_set(normals.tolist());got=helper.snapshot(new)
        assert np.array_equal(got['vertices'][got['loops'].ravel()],data['vertices'][oldfaces[ids].ravel()])
        assert np.array_equal(got['uv0'],data['uv0'][oldloops]) and np.array_equal(got['uv1'],data['uv1'][oldloops])
        assert np.array_equal(got['materials'],data['materials'][ids])
        normal_error=float(np.max(np.abs(got['normals']-normals)))
        a=got['normals'].astype(float);b=normals.astype(float)
        dots=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1))
        normal_angle=float(np.degrees(np.arccos(np.clip(dots,-1,1))).max());assert normal_angle<.05
        np.savez_compressed(out/(obj.name+'.npz'),**got,uv2=uv,original_faces=ids,original_normal_input=normals)
        stats=helper.metrics(new,uv);stats['minimum_density_at_assigned']=stats['minimum_density_at_2048']*res/2048
        rows.append(dict(**row,object=obj.name,normal_component_error=normal_error,normal_angle_degrees=normal_angle,exact_original_normals_required_at_export=True,metrics=stats))
    original.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffLightingSectors.blend'))
    result=dict(status='SOURCE_SAVED_REQUIRES_UV_LOD_NATIVE_VALIDATION',source_sha256=p['source_sha256'],sectors=rows,
                all_original_triangles_preserved_once=True,source_faces=len(oldfaces),new_faces=sum(len(np.flatnonzero(m)) for m in masks),
                production_changed=False,bake_attempted=False,structure_art_cycle=False,
                candidate_sha256=hashlib.sha256((out/'CliffLightingSectors.blend').read_bytes()).hexdigest())
    (out/'manifest.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

def repack():
    source=ROOT/'artifacts/environment/cliff-lighting-sectors-v1'
    out=ROOT/'artifacts/environment/cliff-lighting-sectors-v2';assert not out.exists()
    bpy.ops.wm.open_mainfile(filepath=str(source/'CliffLightingSectors.blend'))
    spec=importlib.util.spec_from_file_location('_metric_sector_pack',ROOT/'scripts/game/pack_pier_lightmap_charts.py')
    packer=importlib.util.module_from_spec(spec);spec.loader.exec_module(packer)
    report=json.loads((source/'manifest.json').read_text());out.mkdir()
    for row in report['sectors']:
        name=row['object'];data=dict(np.load(source/(name+'.npz')));chart_data=dict(data,uv1=data['uv2']);items=packer.charts(chart_data)
        points=data['vertices'][data['loops'].reshape(-1,3)].astype(float)
        for chart in items:
            q=chart['uv'];p=points[chart['faces']];a=q[:,1]-q[:,0];b=q[:,2]-q[:,0]
            ua=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2;wa=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2
            factor=float(np.sqrt(ua/wa).min());chart['uv']/=factor;chart['size']/=factor
        res=row['lightmap_resolution'];lo=0.;hi=float(res)
        for _ in range(25):
            mid=(lo+hi)/2
            if packer.pack(items,res,mid) is None:hi=mid
            else:lo=mid
        density=lo*.995;placements=packer.pack(items,res,density);assert placements is not None and density>=4
        uv=np.zeros((len(points),3,2),np.float32)
        for chart in items:uv[chart['faces']]=(chart['uv']*density+placements[chart['index']])/res
        obj=bpy.data.objects[name];obj.data.uv_layers[2].data.foreach_set('uv',uv.ravel())
        data['uv2']=uv.reshape(-1,2);np.savez_compressed(out/(name+'.npz'),**data)
        row.update(charts=len(items),guaranteed_minimum_area_density=density,pixel_gap=4.5,pixel_border=4.5)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffLightingSectors.blend'))
    report.update(status='METRIC_PACK_SAVED_REQUIRES_FULL_UV_VALIDATION',packing='Existing valid charts, each normalized by its minimum triangle metric, deterministic shelves with4.5px gaps and borders.',candidate_sha256=hashlib.sha256((out/'CliffLightingSectors.blend').read_bytes()).hexdigest())
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def complete_colors():
    out=ROOT/'artifacts/environment/cliff-lighting-sectors-v2';target=out/'CliffLightingSectorsComplete.blend'
    assert Path(bpy.data.filepath).resolve()==(out/'CliffLightingSectors.blend').resolve() and not bpy.data.is_dirty and not target.exists()
    original=bpy.data.objects['SM_NAV_InteriorCliff_02_A'].data
    assert len(original.color_attributes)==1 and original.color_attributes[0].name=='MASKS'
    source=original.color_attributes[0];assert source.domain=='POINT' and source.data_type=='FLOAT_COLOR'
    colors=np.empty((len(source.data),4),np.float32);source.data.foreach_get('color',colors.ravel())
    faces=np.array([list(p.vertices) for p in original.polygons]);rows=[]
    for file in sorted(out.glob('*.npz')):
        d=np.load(file);used=np.unique(faces[d['original_faces']]);mesh=bpy.data.objects[file.stem].data
        assert len(mesh.color_attributes)==0 and len(used)==len(mesh.vertices)
        attr=mesh.color_attributes.new(name='MASKS',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',colors[used].ravel())
        got=np.empty((len(used),4),np.float32);attr.data.foreach_get('color',got.ravel());assert np.array_equal(got,colors[used])
        mesh.color_attributes.active_color_index=0;mesh.color_attributes.render_color_index=0
        np.save(out/(file.stem+'-colors.npy'),got);rows.append(dict(name=file.stem,vertices=len(used),colors_exact=True))
    bpy.ops.wm.save_as_mainfile(filepath=str(target))
    result=dict(status='SOURCE_COLOR_RESTORATION_PASS',source=str(target.relative_to(ROOT)),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),sectors=rows,
                note='FBX exports already preserve the original ColorIndex and Colors payloads. This also retains MASKS in the saved Blender derivative; no exported geometry or UV change.')
    (out/'source-complete.json').write_text(json.dumps(result,indent=2)+'\n');return result
