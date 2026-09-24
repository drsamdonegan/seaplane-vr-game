"""Blender MCP: move only the shared aircraft backing behind the exact 02B face.

The visible full wall supplies exact collision. This preserves the old 02A
aircraft surface, back and caps; its obsolete 02B approximation must not protrude.
"""
from pathlib import Path
import bpy,bmesh,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.kdtree import KDTree
ROOT=Path(__file__).resolve().parents[2]

def main(revision=68):
    assert revision in [68,69,70]
    folder=ROOT/('artifacts/environment/continuation/cliff-mass-v'+str(revision))
    assert Path(bpy.data.filepath).resolve()==(folder/'CliffMass.blend').resolve() and not bpy.data.is_dirty
    out=folder/('backing6' if revision==68 else 'backing2');assert not out.exists()
    face=bpy.data.objects['SM_FullPierLimestone_'+str(revision)]
    original_face=bpy.data.objects['SM_NAV_InteriorCliff_02_B' if revision==68 else 'SM_FullPierLimestone_68']
    boundary_mesh=bmesh.new();boundary_mesh.from_mesh(face.data)
    points=[v.co.copy() for v in boundary_mesh.verts if any(e.is_boundary for e in v.link_edges)]
    boundary=KDTree(len(points))
    for i,v in enumerate(points):boundary.insert(v,i)
    boundary.balance();boundary_mesh.free()
    def ray(obj,angle,z):
        a=math.radians(angle);d=Vector((math.cos(a),math.sin(a),0));hit,p,_,_=obj.ray_cast(Vector((0,100,float(z))),d,distance=400)
        return math.hypot(p.x,p.y-100) if hit else None
    def affected(v):
        x,y,z=v;angle=math.degrees(math.atan2(y-100,x));radius=math.hypot(x,y-100)
        if not .3<z or not -12<angle<(49 if revision==68 else 1):return False
        old_surface=ray(original_face,angle,z);target=ray(face,angle,z)
        return old_surface is not None and target is not None and abs(radius-old_surface)<(.8 if revision==68 else 2) and radius<target+1
    prior=ROOT/('artifacts/environment/continuation/cliff-mass-v59/collision/CliffCollision.blend' if revision==68 else 'artifacts/environment/continuation/cliff-mass-v68/backing6/CliffBacking.blend')
    assert hashlib.sha256(prior.read_bytes()).hexdigest()==('7645bd3f10b30f4fa3b3488afb4309e637518944b383c1b49b8645170adf863d' if revision==68 else 'd0b920c0a6ba9317e06de2b9bde26df7252757557470055015259757504f55f3')
    with bpy.data.libraries.load(str(prior),link=False) as (src,dst):dst.objects=['COLV_BeachCliff_02' if revision==68 else 'COLV_FullPierBacking_68']
    old=dst.objects[0];bpy.context.scene.collection.objects.link(old)
    assert len(old.data.polygons)==(619388 if revision==68 else 671486) and old.matrix_world==__import__('mathutils').Matrix.Identity(4)
    new=old.copy();new.data=old.data.copy();new.name='COLV_FullPierBacking_'+str(revision);bpy.context.scene.collection.objects.link(new)
    bm=bmesh.new();bm.from_mesh(new.data)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,plane_co=Vector((0,0,.3)),plane_no=Vector((0,0,1)),clear_inner=False,clear_outer=False)
    for _ in range(3):
        edges=[e for e in bm.edges if e.calc_length()>.6 and any(affected(v.co) for v in e.verts)]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.poke(bm,faces=[f for f in bm.faces if len(f.verts)>3],center_mode='MEAN_WEIGHTED');bm.to_mesh(new.data);bm.free()
    before=np.array([v.co[:] for v in new.data.vertices]);after=before.copy();changed=[]
    for i,(x,y,z) in enumerate(before):
        angle=math.degrees(math.atan2(y-100,x));radius=math.hypot(x,y-100)
        if not affected((x,y,z)):continue
        target=ray(face,angle,z)
        if target is not None and radius<target+.8:
            blend=min(1,max(0,(z-.3)/.7));blend=blend*blend*(3-2*blend)
            distance=boundary.find(Vector((x,y,z)))[2]
            edge=min(1,max(0,(distance-(1.5 if revision==68 else 0))/1.5));blend*=edge*edge*(3-2*edge)
            radius_new=radius+blend*(target+.8-radius);after[i,:2]=[x*radius_new/radius,100+(y-100)*radius_new/radius];changed.append(i)
    assert changed and np.array_equal(before[:,2],after[:,2])
    assert np.linalg.norm(after-before,axis=1).max()<3,'Bounded backing contact correction'
    assert np.array_equal(before[before[:,2]<=.3],after[before[:,2]<=.3]),'Retain original submerged aircraft approximation'
    new.data.vertices.foreach_set('co',after.ravel());new.data.update()
    assert all(f.area>1e-10 for f in new.data.polygons)
    samples=[];outside=[];outside_samples=[];violations=[];inherited=[]
    for angle in np.arange(-10.17,94,.63):
        for z in [-42,-30,-20,-2,.3,1,3,8,15,25,35,45]:
            a=ray(old,angle,z);b=ray(new,angle,z);f=ray(face,angle,z)
            assert (a is None)==(b is None),'Shared volume coverage changed'
            if a is None:continue
            if f is not None and z>.3:
                samples.append([float(angle),z,f,a,b]);
                if b<f-.002:
                    prior_surface=ray(original_face,angle,z)
                    if prior_surface is not None and abs(prior_surface-f)<.002 and abs(a-b)<.002:inherited.append(samples[-1])
                    else:violations.append(samples[-1])
            else:outside.append(abs(a-b));outside_samples.append([float(angle),z,a,b])
    out.mkdir();np.savez_compressed(out/'deformation.npz',before=before,after=after,samples=samples,outside_samples=outside_samples)
    report=dict(result='SOURCE_REVIEW',triangles=len(new.data.polygons),changed_vertices=len(changed),backing_rays=len(samples),protrusions=len(violations),outside_rays=len(outside),max_outside_change_m=max(outside),max_displacement_m=float(np.linalg.norm(after-before,axis=1).max()),previous_volume_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),scope=f'Exact visible{revision} supplies collision; shared aircraft backing is recessed only where it covers it. Outside coverage must remain unchanged.')
    (out/'source-check.json').write_text(json.dumps(report,indent=2)+'\n')
    assert not violations and max(outside)<.002,report
    # Preserve documented approximations only where BOTH the visible source and
    # old shared collider are unchanged. Never exempt a newly displaced contact.
    report['unchanged_boundary_approximation_rays']=inherited
    exceptions=[];rays=json.loads((ROOT/('gates/environment-art-next/cliff'+str(revision)+'-collision-rays.json')).read_text())['rays']
    for row in rays:
        if not row['blocking_hit']:continue
        a=row['angle'];z=row['height_m'];f=ray(face,a,z);o=ray(original_face,a,z);v=ray(old,a,z);n=ray(new,a,z)
        if revision>=70 and None not in [f,o,v,n]:
            if z<=.3:assert abs(f-o)<.002,'Fixed submerged triangle coverage'
            assert n>=f-.002 or (abs(f-o)<.002 and abs(v-n)<.002),'Dense native-ray manifest found new backing protrusion'
        if None not in [f,o,v,n] and abs(f-o)<.002 and abs(v-n)<.002:
            direction=[math.cos(math.radians(a)),math.sin(math.radians(a))]
            point=[v*direction[0]*70,-12700-v*direction[1]*70,z*100]
            exceptions.append(dict(angle=a,height_m=z,point_cm=point,visible_change_m=abs(f-o),backing_change_m=abs(v-n),existing_approximation_m=v-f))
    (out/'unchanged-contacts.json').write_text(json.dumps(dict(scope='Only unchanged source surface and unchanged prior shared aircraft approximation; no new contact exemption.',contacts=exceptions),indent=2)+'\n')
    for obj in list(bpy.data.objects):
        if obj!=new:bpy.data.objects.remove(obj,do_unlink=True)
    new.data.materials.clear();bpy.ops.wm.save_as_mainfile(filepath=str(out/'CliffBacking.blend'))
    np.savez_compressed(out/'source.npz',vertices=after.astype(np.float32),faces=np.array([f.vertices[:] for f in new.data.polygons],np.int32))
    for v in new.data.vertices:v.co*=100
    bpy.ops.object.select_all(action='DESELECT');new.select_set(True);bpy.context.view_layer.objects.active=new
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=.01
    fbx=out/(new.name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(fbx),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=False,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
    report.update(result='SOURCE_PASS',fbx_sha256=hashlib.sha256(fbx.read_bytes()).hexdigest(),blend_sha256=hashlib.sha256((out/'CliffBacking.blend').read_bytes()).hexdigest());(out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    bpy.ops.wm.open_mainfile(filepath=str(out/'CliffBacking.blend'),use_scripts=False,load_ui=False)
    return report
