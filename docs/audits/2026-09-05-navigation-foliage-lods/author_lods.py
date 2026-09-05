"""Bounded leaf-only LOD authoring through Blender MCP; frozen LOD0 is untouched."""
from pathlib import Path
import hashlib,json
import bpy,numpy as np
from mathutils import Matrix
HERE=Path(__file__).resolve().parent;SOURCE=HERE.parent/'2026-09-05-navigation-foliage';OUT=HERE/'cycle-1'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def config():return json.loads((HERE/'lod-config.json').read_text())
def profile():return json.loads((SOURCE/'runtime-profile.json').read_text())
def write(path,value):
    path=Path(path);assert not path.exists();path.parent.mkdir(exist_ok=True,parents=True);path.write_text(json.dumps(value,indent=2)+'\n')
def arrays(mesh):
    mesh.calc_loop_triangles();return {'vertices':np.array([v.co[:] for v in mesh.vertices],np.float32),
        'faces':np.array([t.vertices[:] for t in mesh.loop_triangles],np.int32),'material_indices':np.array([t.material_index for t in mesh.loop_triangles],np.int32),
        'smooth':np.array([mesh.polygons[t.polygon_index].use_smooth for t in mesh.loop_triangles],np.bool_),
        'corner_normals':np.array([n.vector[:] for n in mesh.corner_normals],np.float32)}
def signature(obj):
    data=arrays(obj.data);return {'arrays':{k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in data.items()},
        'matrix_world':[list(x) for x in obj.matrix_world],'slots':[m.name for m in obj.data.materials],'uvs':[u.name for u in obj.data.uv_layers],
        'color_attributes':[a.name for a in obj.data.color_attributes]}
def prepare():
    c=config();p=profile();assert sha(SOURCE/'runtime-profile.json')==c['source_profile_sha256'];source=SOURCE/p['source_blend'];assert sha(source)==c['source_blend_sha256']
    assert not bpy.data.is_dirty and (not OUT.exists() or not any(OUT.iterdir()));OUT.mkdir(exist_ok=True)
    before={'current_file':bpy.data.filepath,'dirty':bpy.data.is_dirty}
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True);scene=bpy.context.scene;scene.name='Retained_Navigation_Foliage_LODs';scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    names=sorted(r['prototype_id'] for r in p['batches']);assert len(names)==21
    with bpy.data.libraries.load(str(source),link=False) as (available,loaded):
        assert set(names).issubset(available.objects);loaded.objects=names
    for obj in loaded.objects:
        scene.collection.objects.link(obj);obj.hide_set(False);obj.hide_render=False
    bpy.context.view_layer.update();records={}
    for obj in loaded.objects:
        assert obj.parent is None and np.array_equal(np.array(obj.matrix_world),np.eye(4));a=arrays(obj.data);expected=np.load(SOURCE/'prototypes'/(obj.name+'.npz'))
        assert np.array_equal(a['vertices'],expected['verts']) and np.array_equal(a['faces'],expected['faces']);records[obj.name]=signature(obj)
        np.savez_compressed(OUT/(obj.name+'_LOD0.npz'),**a)
    scene['lod_profile_id']=c['profile_id'];write(OUT/'source-before.json',{'scene_before':before,'records':records,'source_blend_sha256':sha(source),'source_profile_sha256':sha(SOURCE/'runtime-profile.json'),'config_sha256':sha(HERE/'lod-config.json'),'builder_sha256':sha(__file__)})
    return {'originals':len(records),'lod0_geometry_verified':True,'source_blend_sha256':sha(source)}
def mesh_object(name,vertices,faces,indices,materials):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.scene.collection.objects.link(obj)
    for material in materials:mesh.materials.append(material)
    for poly,index in zip(mesh.polygons,indices):poly.material_index=int(index);poly.use_smooth=False
    return obj
def compact(v,f):
    used=np.unique(f);mapping=np.full(len(v),-1,np.int32);mapping[used]=np.arange(len(used));return v[used],mapping[f]
def build(start='0',count='7'):
    c=config();p=profile();names=sorted(r['prototype_id'] for r in p['batches']);selected=names[int(start):int(start)+int(count)];assert bpy.context.scene.get('lod_profile_id')==c['profile_id']
    before=json.loads((OUT/'source-before.json').read_text());assert before['builder_sha256']==sha(__file__) and before['config_sha256']==sha(HERE/'lod-config.json')
    result=[]
    for name in selected:
        original=bpy.data.objects[name];assert signature(original)==before['records'][name];a=arrays(original.data);materials=list(original.data.materials);bark=next(i for i,m in enumerate(materials) if m.name=='MAT_Bark')
        is_bark=a['material_indices']==bark;bv,bf=compact(a['vertices'],a['faces'][is_bark]);lv,lf=compact(a['vertices'],a['faces'][~is_bark]);li=a['material_indices'][~is_bark]
        for level,ratio in enumerate(c['leaf_collapse_ratios'],1):
            full=name+'_LOD'+str(level);assert full not in bpy.data.objects
            leaf=mesh_object('TEMP_'+full,lv.tolist(),lf.tolist(),li,materials)
            bpy.ops.object.select_all(action='DESELECT');leaf.select_set(True);bpy.context.view_layer.objects.active=leaf
            modifier=leaf.modifiers.new('LeafOnlyCollapse','DECIMATE');modifier.decimate_type='COLLAPSE';modifier.ratio=ratio;modifier.use_collapse_triangulate=True
            bpy.ops.object.modifier_apply(modifier=modifier.name);reduced=arrays(leaf.data)
            vertices=np.concatenate((reduced['vertices'],bv));faces=np.concatenate((reduced['faces'],bf+len(reduced['vertices'])));indices=np.concatenate((reduced['material_indices'],np.full(len(bf),bark,np.int32)))
            obj=mesh_object(full,vertices.tolist(),faces.tolist(),indices,materials);obj['lod']=level;obj['prototype_id']=name;obj.hide_render=True;obj.hide_set(True)
            mesh=leaf.data;bpy.data.objects.remove(leaf,do_unlink=True);bpy.data.meshes.remove(mesh)
            saved=arrays(obj.data);assert np.isfinite(saved['vertices']).all();assert len(saved['faces'])<len(a['faces'])
            areas=np.linalg.norm(np.cross(saved['vertices'][saved['faces'][:,1]]-saved['vertices'][saved['faces'][:,0]],saved['vertices'][saved['faces'][:,2]]-saved['vertices'][saved['faces'][:,0]]),axis=1)
            assert (areas>1e-12).all(),(full,float(areas.min()))
            assert np.array_equal(saved['vertices'][saved['faces'][saved['material_indices']==bark]],a['vertices'][a['faces'][is_bark]]),'Bark changed'
            path=OUT/(full+'.npz');assert not path.exists();np.savez_compressed(path,**saved)
            row={'prototype':name,'lod':level,'object':full,'array_file':path.name,'array_sha256':sha(path),'triangles':len(saved['faces']),
                'leaf_ratio_requested':ratio,'bark_triangles_preserved':len(bf),'bounds_m':[saved['vertices'].min(0).tolist(),saved['vertices'].max(0).tolist()],
                'material_slots':[m.name for m in materials],'used_slots':sorted({materials[int(i)].name for i in saved['material_indices']}),'scale':[1,1,1],'uv_channels':0}
            result.append(row)
        assert signature(original)==before['records'][name]
    write(OUT/('build-'+str(start)+'.json'),result);return {'prototypes':len(selected),'rows':[{k:r[k] for k in ('prototype','lod','triangles')} for r in result]}
def finish():
    c=config();p=profile();before=json.loads((OUT/'source-before.json').read_text());names=sorted(r['prototype_id'] for r in p['batches']);records=sum((json.loads(x.read_text()) for x in sorted(OUT.glob('build-*.json'))),[])
    assert len(records)==63 and {r['object'] for r in records}=={n+'_LOD'+str(i) for n in names for i in (1,2,3)}
    for name,expected in before['records'].items():assert signature(bpy.data.objects[name])==expected
    path=OUT/'RetainedFoliage_LODs.blend';assert not path.exists();bpy.ops.wm.save_as_mainfile(filepath=str(path));bpy.ops.wm.open_mainfile(filepath=str(path))
    for name,expected in before['records'].items():assert signature(bpy.data.objects[name])==expected
    for row in records:
        expected=np.load(OUT/row['array_file']);actual=arrays(bpy.data.objects[row['object']].data)
        assert all(np.array_equal(actual[k],expected[k]) for k in actual),row['object']
    source=SOURCE/p['source_blend'];assert sha(source)==c['source_blend_sha256'];counts={i:sum(r['triangles']*next(b['count'] for b in p['batches'] if b['prototype_id']==r['prototype']) for r in records if r['lod']==i) for i in (1,2,3)}
    result={'schema':1,'status':'SAVED_REOPENED_LOD_SOURCE_CANDIDATE','acceptance_eligible':False,'blend':path.name,'blend_sha256':sha(path),'records':records,
        'original_lod0_signatures_unchanged':21,'source_blend_sha256':sha(source),'placement_profile_sha256':sha(SOURCE/'runtime-profile.json'),
        'lod0_triangle_instances':p['full_lod0_triangle_instances'],'triangle_instances_if_all_at_one_lod':counts,'source_before_sha256':sha(OUT/'source-before.json'),
        'builder_sha256':sha(__file__),'config_sha256':sha(HERE/'lod-config.json'),'limits':['Geometry authoring/readback only; visual silhouette review pending','No billboard, runtime culling, engine import or frame-time acceptance']}
    write(OUT/'saved-readback.json',result);return {k:result[k] for k in ('blend_sha256','original_lod0_signatures_unchanged','lod0_triangle_instances','triangle_instances_if_all_at_one_lod')}
