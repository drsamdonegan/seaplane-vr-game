"""Independent arch scope, clearance, support and neutral-view checks."""
from pathlib import Path
import hashlib,json
import bpy,bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
OUT=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-arch-v18')

def settings():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v18.json').read_text())
    source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text())
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(m['source']).resolve()
    assert hashlib.sha256(Path(m['source']).read_bytes()).hexdigest()==m['source_sha256']
    return p,source,m

def box_contacts(vertices,faces,lo,hi):
    """Triangle/box separating-axis test; checks the full clearance volume."""
    lo=np.asarray(lo);hi=np.asarray(hi);centre=(lo+hi)/2;half=(hi-lo)/2
    triangles=vertices[np.asarray(faces)]-centre
    selected=np.all(triangles.min(1)<=half,axis=1)&np.all(triangles.max(1)>=-half,axis=1)
    ids=np.flatnonzero(selected);t=triangles[ids]
    if not len(t):return []
    edges=np.roll(t,-1,axis=1)-t
    axes=[np.cross(edges[:,0],edges[:,1])]
    for edge in range(3):
        for unit in np.eye(3):axes.append(np.cross(edges[:,edge],unit))
    overlap=np.ones(len(t),bool)
    for axis in axes:
        projection=np.sum(t*axis[:,None,:],axis=2);radius=np.sum(np.abs(axis)*half,axis=1)
        overlap&=(projection.min(1)<=radius+1e-8)&(projection.max(1)>=-radius-1e-8)
    return ids[overlap].tolist()

def audit():
    p,source,m=settings();prior=(ROOT/p['cliff_revision']['source_blend']).parent
    trees={};changes=[];arrays={};arch_name=p['arch']['name']
    for row in m['meshes']:
        name=row['name'];mesh=bpy.data.objects[name].data
        v=np.array([(q.co.x,-q.co.y,q.co.z) for q in mesh.vertices]);faces=[f.vertices[:] for f in mesh.polygons]
        old=np.load(prior/(name+'.npz'));a=old['blender_vertices_m'].astype(float)*[1,-1,1]
        if name==arch_name:
            # Rebuilt Boolean topology may differ; compare actual unchanged bed triangles.
            def bed(vtx,tri):
                t=vtx[np.asarray(tri)];t=t[np.max(t[:,:,2],axis=1)<=2.4]
                ordered=np.sort(t.view([('x',t.dtype),('y',t.dtype),('z',t.dtype)]).reshape(len(t),3),axis=1)
                flat=ordered.view(t.dtype).reshape(len(t),9)
                return flat[np.lexsort(tuple(flat[:,i] for i in range(8,-1,-1)))]
            old_bed=bed(a,old['triangles']);new_bed=bed(v,faces)
            assert old_bed.shape==new_bed.shape and np.array_equal(old_bed,new_bed),'Unchanged submerged triangle surface required'
            for sector,at_end in [('SM_Island02_Sector_00',False),('SM_Island02_Sector_15',True)]:
                width=4+p['geology']['inner_rows']+4+p['geology']['outer_rows']
                other=np.load(prior/(sector+'.npz'))['blender_vertices_m'].astype(float)*[1,-1,1]
                begin=p['terrain']['steps_per_sector']*width if at_end else 0
                for point in other[begin:begin+width]:
                    assert np.min(np.linalg.norm(v-point,axis=1))<.00004,'Arch endpoint seam changed'
        else:assert v.shape==a.shape and np.array_equal(v,a) and np.array_equal(np.asarray(faces),old['triangles']),'Unrelated terrain changed'
        bm=bmesh.new();bm.from_mesh(mesh);manifold=all(e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
        assert manifold and volume>0
        changes.append(dict(name=name,rebuilt=name==arch_name,vertices=len(v),triangles=len(faces),manifold=manifold,volume_m3=volume))
        arrays[name]=(v,faces);trees[name]=BVHTree.FromPolygons(v.tolist(),faces,all_triangles=True)
    def ray(start,end):
        start=Vector(start);d=Vector(end)-start;hits=[]
        for name,tree in trees.items():
            point,normal,face,distance=tree.ray_cast(start,d.normalized(),d.length)
            if point is not None:hits.append(dict(mesh=name,point=list(point),normal=list(normal),face=face,distance=distance))
        return min(hits,key=lambda h:h['distance']) if hits else None
    intersections=[]
    for name,(v,f) in arrays.items():
        contacts=box_contacts(v,f,[-8,-90,0],[8,135,8])
        if contacts:intersections.append(dict(mesh=name,triangles=contacts))
    assert not intersections,('Full 16x8m passage volume obstructed',intersections)
    passage=[]
    for x in np.linspace(-8,8,17):
        for z in np.linspace(.2,8,9):
            hit=ray([x,-90,z],[x,135,z]);assert hit is None
            passage.append(dict(x=float(x),z=float(z),hit=hit))
    contacts=[]
    for y in (55,65,75):
        for label,end in [('roof',[0,y,55]),('left',[-40,y,8]),('right',[40,y,8])]:
            hit=ray([0,y,8],end);assert hit and hit['mesh']==arch_name
            contacts.append(dict(label=label,y=y,**hit))
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        hit=ray([x,y,1],[x,y,-60]);depth=-hit['point'][2] if hit else 60
        assert depth>=p['route_local_m']['depth_required'];depths.append(dict(x=x,y=y,depth_or_clear_to_m=depth))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910503)<.003
    canopy=json.loads((ROOT/'artifacts/islands/island_02/canopy-v009/manifest.json').read_text());roots=[]
    for row in canopy['placements']:
        x,y,_=row['location_m'];hit=ray([x,y,110],[x,y,0])
        assert hit and hit['point'][2]>2.4,('Plant has no dry support',row['id'],hit)
        roots.append(dict(id=row['id'],old_z_m=row['ground_z_m'],new_z_m=hit['point'][2],mesh=hit['mesh'],delta_m=hit['point'][2]-row['ground_z_m']))
    result=dict(result='CLIFF_SOURCE_AUDIT_PASS',source_sha256=m['source_sha256'],changes=changes,
                full_passage_box=dict(minimum=[-8,-90,0],maximum=[8,135,8],intersections=intersections),
                passage=passage,arch_contacts=contacts,depths=depths,hinge=hinge,roots=roots,
                scope='Actual source geometry, full triangle/box clearance, first-hit contacts and changed plant supports. Native checks and visual review remain.')
    (source/'compact-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],rebuilt_arch_vertices=len(arrays[arch_name][0]),clear_passage_rays=len(passage),arch_contacts=len(contacts),roots=len(roots),moved_roots=sum(abs(r['delta_m'])>.0001 for r in roots),maximum_root_change_m=max(abs(r['delta_m']) for r in roots))


def preview():
    p,source,m=settings();out=OUT/'neutral-preview';assert not out.exists();out.mkdir()
    views={'front':dict(position=[0,-6,7],target=[0,63,20]),'oblique':dict(position=[70,0,30],target=[0,64,20]),'whole':dict(position=[110,40,150],target=[0,160,22])}
    images=[]
    try:
        for label,path in [('before',ROOT/p['cliff_revision']['source_blend']),('candidate',Path(m['source']))]:
            bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
            scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
            scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
            shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH';shade.background_type='WORLD'
            if scene.world is None:scene.world=bpy.data.worlds.new('REVIEW_WORLD')
            scene.world.color=(.12,.2,.27)
            data=bpy.data.cameras.new('REVIEW_CAMERA');camera=bpy.data.objects.new('REVIEW_CAMERA',data);scene.collection.objects.link(camera);scene.camera=camera
            data.lens=22;data.sensor_width=36;data.clip_end=10000
            bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.02));water=bpy.context.object;water.name='REVIEW_WATER'
            material=bpy.data.materials.new('REVIEW_WATER');material.diffuse_color=(.025,.28,.34,1);water.data.materials.append(material)
            for name,v in views.items():
                camera.location=Vector((v['position'][0],-v['position'][1],v['position'][2]));target=Vector((v['target'][0],-v['target'][1],v['target'][2]))
                camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
                image=out/(label+'-'+name+'.png');scene.render.filepath=str(image);bpy.ops.render.render(write_still=True);images.append(str(image))
    finally:bpy.ops.wm.open_mainfile(filepath=m['source'],use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    return dict(result='MATCHED_NEUTRAL_ARCH_PREVIEWS',images=images,views=views,scope='Actual Blender source comparison; temporary sea only, no native materials/foliage/gameplay claim')
