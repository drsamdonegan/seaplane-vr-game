"""Blender MCP: shared UV layout for the nine existing red exterior surfaces."""
from pathlib import Path
import hashlib,json,math,os
import bpy,bmesh
import numpy as np
from mathutils import Matrix,Vector

ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def snapshot(mesh):
    mesh.calc_loop_triangles()
    return dict(xyz=np.array([tuple(v.co) for v in mesh.vertices],dtype=np.float32),
        faces=np.array([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32),
        loops=np.array([tuple(t.loops) for t in mesh.loop_triangles],dtype=np.int32),
        normals=np.array([tuple(n.vector) for n in mesh.corner_normals],dtype=np.float32))
def main():
    p=json.loads((ROOT/'scripts/game/aircraft_exterior.json').read_text());source=ROOT/p['source_blend'];out=ROOT/p['source_directory']
    assert p['stage']=='SOURCE_SURVEYED' and sha(source)==p['source_sha256']
    assert Path(bpy.data.filepath).resolve()==source.resolve()
    resume=bpy.data.objects.get('ExteriorBakeProxy')
    assert (resume and out.exists() and not list(out.iterdir())) or (not resume and not out.exists())
    objects={n:bpy.data.objects[n] for n in p['parts']};assert all(o.type=='MESH' and not o.data.uv_layers and not o.modifiers for o in objects.values())
    originals={n:snapshot(o.data) for n,o in objects.items()};out.mkdir(parents=True,exist_ok=True)
    vertices=[];faces=[];normals=[];ranges={};count=0;material_ids=[]
    for i,(name,obj) in enumerate(objects.items()):
        a=originals[name];start=len(vertices);vertices.extend([tuple(obj.matrix_world@v.co) for v in obj.data.vertices]);faces.extend((a['faces']+start).tolist())
        normals.extend(a['normals'][a['loops']].reshape(-1,3).tolist());ranges[name]=[count,count+len(a['faces'])];count+=len(a['faces']);material_ids.extend([i]*len(a['faces']))
    if resume:
        proxy=resume;proxy_mesh=proxy.data
        assert proxy.mode=='OBJECT'
        assert np.array_equal(np.array([tuple(v.co) for v in proxy_mesh.vertices],dtype=np.float32),np.array(vertices,dtype=np.float32))
        assert np.array_equal(np.array([tuple(f.vertices) for f in proxy_mesh.polygons]),faces)
        assert [m.name for m in proxy_mesh.materials]==['ExteriorPaint_'+n for n in p['parts']]
    else:
        proxy_mesh=bpy.data.meshes.new('ExteriorBakeProxy');proxy_mesh.from_pydata(vertices,[],faces);proxy_mesh.update()
        for name in p['parts']:proxy_mesh.materials.append(bpy.data.materials.new('ExteriorPaint_'+name))
        for face,role in zip(proxy_mesh.polygons,material_ids):face.material_index=role;face.use_smooth=True
        proxy_mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',np.array(normals,dtype=np.float32).ravel())
        proxy_mesh.update();proxy=bpy.data.objects.new('ExteriorBakeProxy',proxy_mesh);bpy.context.scene.collection.objects.link(proxy)
        bpy.ops.object.select_all(action='DESELECT');proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(p['uv_angle_degrees']),island_margin=p['uv_margin'],correct_aspect=True,scale_to_bounds=True)
        bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.array([tuple(v.uv) for v in proxy_mesh.uv_layers[0].data],dtype=np.float32).reshape(-1,3,2)
    assert np.isfinite(uv).all() and uv.min()>=-1e-6 and uv.max()<=1+1e-6
    area=np.abs(np.cross(uv[:,1].astype(float)-uv[:,0],uv[:,2].astype(float)-uv[:,0]))/2
    slivers=np.flatnonzero(area<=1e-12)
    # Smart projection collapses seven nonzero boolean slivers. Preserve their
    # geometry and give them separate texel-sized islands in a reserved strip.
    assert slivers.tolist()==[12883,12889,13657,13803,16076,16081,16096]
    assert all(material_ids[i]==p['parts'].index('Hull') for i in slivers)
    uv[:,:,1]*=(p['atlas_size']-64)/p['atlas_size']
    for j,i in enumerate(slivers):
        uv[i]=np.array([[16+j*64,p['atlas_size']-48],[48+j*64,p['atlas_size']-48],[16+j*64,p['atlas_size']-16]],dtype=float)/p['atlas_size']
    proxy_mesh.uv_layers[0].data.foreach_set('uv',uv.ravel());proxy_mesh.update()
    area=np.abs(np.cross(uv[:,1].astype(float)-uv[:,0],uv[:,2].astype(float)-uv[:,0]))/2
    assert area.min()>1e-12,'Degenerate material UV triangle'
    rows=[]
    for name,obj in objects.items():
        a=originals[name];first,last=ranges[name];copy_name='SM_S21_Exterior_'+name
        mesh=bpy.data.meshes.new(copy_name);mesh.from_pydata(a['xyz'].tolist(),[],a['faces'].tolist());mesh.materials.append(bpy.data.materials['ExteriorPaint_'+name])
        for face in mesh.polygons:face.use_smooth=True
        custom=a['normals'][a['loops']].reshape(-1,3);mesh.attributes.new('custom_normal','FLOAT_VECTOR','CORNER').data.foreach_set('vector',custom.ravel())
        mesh.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[first:last].ravel());mesh.update()
        new=bpy.data.objects.new(copy_name,mesh);bpy.context.scene.collection.objects.link(new);new.matrix_world=obj.matrix_world.copy()
        assert np.array_equal(np.array([tuple(v.co) for v in mesh.vertices],dtype=np.float32),a['xyz'])
        assert np.array_equal(np.array([tuple(f.vertices) for f in mesh.polygons]),a['faces'])
        error=float(np.abs(np.array([tuple(n.vector) for n in mesh.corner_normals])-custom).max());assert error<1e-6
        np.savez_compressed(out/(copy_name+'.npz'),xyz=a['xyz'],faces=a['faces'],normals=custom,uv=uv[first:last].reshape(-1,2))
        rows.append(dict(part=name,name=copy_name,vertices=len(a['xyz']),triangles=len(a['faces']),source_polygon_count=len(obj.data.polygons),normal_error=error,
            matrix_world_cm=[list(r) for r in obj.matrix_world],parent_source=obj.parent.name if obj.parent else None,
            bounds_local_unreal_cm=[(a['xyz']*[1,-1,1]).min(0).tolist(),(a['xyz']*[1,-1,1]).max(0).tolist()],proxy_triangle_range=[first,last],uv_area=float(area[first:last].sum())))
    for name,obj in objects.items():
        a=snapshot(obj.data);assert all(np.array_equal(v,originals[name][k]) for k,v in a.items()) and not obj.data.uv_layers
    proxy.hide_render=True
    for obj in objects.values():obj.hide_render=True
    for name in p['parts']:bpy.data.objects['SM_S21_Exterior_'+name].hide_render=False
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'S21_ExteriorFinish.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(out/'S21_ExteriorFinish.blend'),use_scripts=False,load_ui=False)
    for row in rows:
        mesh=bpy.data.objects[row['name']].data;e=np.load(out/(row['name']+'.npz'))
        assert np.array_equal(np.array([tuple(v.co) for v in mesh.vertices],dtype=np.float32),e['xyz'])
        assert np.array_equal(np.array([tuple(f.vertices) for f in mesh.polygons]),e['faces'])
        assert np.array_equal(np.array([tuple(v.uv) for v in mesh.uv_layers[0].data],dtype=np.float32),e['uv'])
        assert np.abs(np.array([tuple(n.vector) for n in mesh.corner_normals])-e['normals']).max()<1e-6
    assert not bpy.data.is_dirty and sha(source)==p['source_sha256']
    report=dict(result='AIRCRAFT_EXTERIOR_UV_SOURCE_SAVED',pid=os.getpid(),source_sha256=p['source_sha256'],parts=rows,atlas_size=p['atlas_size'],
        total_triangles=count,total_uv_area=float(area.sum()),minimum_uv_triangle_area=float(area.min()),source_meshes_and_pivots_preserved=True,
        uv_sliver_repair=dict(triangles=slivers.tolist(),reserved_strip_pixels=64,triangle_leg_pixels=32,geometry_removed=False,uv_area_threshold_unchanged=1e-12),
        surface_materials_not_yet_authored=True,native_import_performed=False,source_reopened_clean=True,
        files={f.name:sha(f) for f in out.iterdir() if f.is_file()})
    write(out/'uv-manifest.json',report);p['stage']='UV_SOURCE_SAVED';write(ROOT/'scripts/game/aircraft_exterior.json',p)
    return dict(result=report['result'],parts=len(rows),triangles=count,uv_area=report['total_uv_area'],source_reopened_clean=True)
