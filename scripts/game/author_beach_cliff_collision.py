"""Blender MCP: carry the selected beach-wall deformation into its shared volume.

The physical02 volume also covers02B. Preserve that coverage and its existing
approximation; walking queries will use the exact new render mesh separately.
"""
from pathlib import Path
import bpy, bmesh, numpy as np, math, json, hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]

def main(revision=59):
    source=ROOT/f'artifacts/environment/continuation/cliff-mass-v{revision}'
    out=source/'collision';assert revision==59 and not out.exists()
    assert Path(bpy.data.filepath).resolve()==(source/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    render=bpy.data.objects['SM_CliffMass_Beach02A'];previous=bpy.data.objects['SM_NAV_InteriorCliff_02_A']
    volume_file=ROOT/'artifacts/environment/cliff-structure-v8/collision/CliffCollision.blend'
    with bpy.data.libraries.load(str(volume_file),link=False) as (src,dst):dst.objects=['COLV_CliffStructure_02']
    original=dst.objects[0];assert original and len(original.data.polygons)==76710
    bpy.context.scene.collection.objects.link(original)
    candidate=original.copy();candidate.data=original.data.copy();candidate.name='COLV_BeachCliff_02'
    bpy.context.scene.collection.objects.link(candidate);mesh=candidate.data
    def domain(v):
        angle=math.degrees(math.atan2(v.y-100,v.x))
        return 41<angle<93 and .5<v.z<46
    bm=bmesh.new();bm.from_mesh(mesh)
    for _ in range(5):
        edges=[e for e in bm.edges if e.calc_length()>.3 and all(domain(v.co) for v in e.verts)]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED')
    bm.verts.ensure_lookup_table();bm.verts.index_update()
    boundary=sorted({v.index for e in bm.edges if e.is_boundary for v in e.verts})
    bm.to_mesh(mesh);bm.free();mesh.update()
    before=np.array([v.co[:] for v in mesh.vertices]);after=before.copy();changed=[];fixed=set(boundary)
    def ray(obj,angle,z):
        a=math.radians(angle);direction=Vector((math.cos(a),math.sin(a),0))
        hit,point,_,_=obj.ray_cast(Vector((0,100,float(z))),direction,distance=350)
        return math.hypot(point.x,point.y-100) if hit else None
    for i,(x,y,z) in enumerate(before):
        if i in fixed or not 1<z<46:continue
        angle=math.degrees(math.atan2(y-100,x));radius=math.hypot(x,y-100)
        if not 43<angle<90.51:continue
        old_volume=ray(original,angle,z)
        if old_volume is None or abs(old_volume-radius)>.05:continue
        old=ray(previous,angle,z);new=ray(render,angle,z)
        if old is None or new is None or abs(new-old)<1e-6:continue
        target=radius+new-old
        after[i,:2]=[x*target/radius,100+(y-100)*target/radius];changed.append(i)
    assert changed and np.array_equal(before[:,2],after[:,2])
    assert np.array_equal(before[boundary],after[boundary]),'Shared volume outer boundary must remain fixed'
    mesh.vertices.foreach_set('co',after.ravel());mesh.update()
    assert all(len(f.vertices)==3 and f.area>1e-10 for f in mesh.polygons)
    results=[];outside=[]
    for angle in np.arange(-30.13,95,.53):
        for z in np.arange(1.137,44.7,.61):
            old=ray(previous,angle,z);new=ray(render,angle,z)
            a=ray(original,angle,z);b=ray(candidate,angle,z)
            assert (a is None)==(b is None),'Preserve complete aircraft coverage'
            if a is None:continue
            if old is not None and new is not None and abs(new-old)>1e-5:
                results.append([float(angle),float(z),old,new,a,b,abs(b-new)-abs(a-old)])
            else:outside.append(abs(a-b))
    assert len(results)>1000 and max(outside)<.002,'Unchanged neighbouring volume surface'
    metrics=dict(rays=len(results),max_added_error_m=max(r[-1] for r in results),
                 max_error_m=max(abs(r[5]-r[3]) for r in results),
                 p95_error_m=float(np.percentile([abs(r[5]-r[3]) for r in results],95)),
                 unchanged_rays=len(outside),max_unchanged_error_m=max(outside))
    out.mkdir();np.savez_compressed(out/'deformation.npz',before=before,after=after,boundary=boundary,rays=results)
    report=dict(result='SOURCE_REVIEW',source_sha256=hashlib.sha256((source/'CliffMass.blend').read_bytes()).hexdigest(),
                previous_volume_sha256=hashlib.sha256(volume_file.read_bytes()).hexdigest(),
                vertices=len(mesh.vertices),triangles=len(mesh.polygons),changed_vertices=len(changed),
                all_heights_preserved=True,outer_boundary_preserved=True,metrics=metrics,
                scope='Shared aircraft volume retains02B coverage and follows selected02A deformation; exact new render mesh supplies walking query collision.')
    (out/'source-check.json').write_text(json.dumps(report,indent=2)+'\n')
    assert metrics['max_added_error_m']<.15,'Added physical approximation must remain under15cm source'
    np.savez_compressed(out/'source.npz',vertices=after.astype(np.float32),faces=np.array([f.vertices[:] for f in mesh.polygons],np.int32))
    for obj in list(bpy.data.objects):
        if obj!=candidate:bpy.data.objects.remove(obj,do_unlink=True)
    mesh.materials.clear()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffCollision.blend'))
    for v in mesh.vertices:v.co*=100
    bpy.ops.object.select_all(action='DESELECT');candidate.select_set(True);bpy.context.view_layer.objects.active=candidate
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    fbx=out/'COLV_BeachCliff_02.fbx'
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    report.update(result='SOURCE_PASS',fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),blend_sha256=hashlib.sha256((out/'CliffCollision.blend').read_bytes()).hexdigest())
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(out/'CliffCollision.blend'),use_scripts=False,load_ui=False)
    return report
