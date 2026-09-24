"""Independent source scope/contact checks and matched neutral geology previews."""
from pathlib import Path
import hashlib
import json
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]
OUT=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-geology-v15')

def settings():
    p=json.loads((ROOT/'scripts/game/new_island_massing_v15.json').read_text())
    source=ROOT/p['source_directory'];m=json.loads((source/'manifest.json').read_text())
    assert hashlib.sha256(Path(m['source']).read_bytes()).hexdigest()==m['source_sha256']
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==Path(m['source']).resolve()
    return p,source,m

def audit():
    p,source,m=settings();prior=(ROOT/p['cliff_revision']['source_blend']).parent
    arrays={};trees={};changes=[];changed_meshes=[]
    width=4+p['geology']['inner_rows']+4+p['geology']['outer_rows']
    rows=p['terrain']['steps_per_sector']+1
    for record in m['meshes']:
        name=record['name'];mesh=bpy.data.objects[name].data
        v=np.array([(q.co.x,-q.co.y,q.co.z) for q in mesh.vertices]);old=np.load(prior/(name+'.npz'))['unreal_vertices_cm'].astype(float)/100
        # Read the source metre arrays to avoid centimetre rounding in protection checks.
        old=np.load(prior/(name+'.npz'))['blender_vertices_m'].astype(float)*[1,-1,1]
        assert v.shape==old.shape and np.array_equal(v[:,2],old[:,2]),'All elevations must stay exact'
        protected=np.ones(len(v),bool)
        if name in [f'SM_Island02_Sector_{i:02d}' for i in (3,4,5,6,9,10,11,12)]:
            for i in range(rows):protected[i*width+4:i*width+4+p['geology']['inner_rows']]=False
        assert np.array_equal(v[protected],old[protected]),'Protected crown/shore/arch/exterior changed'
        assert np.array_equal(v[old[:,2]<=3.5],old[old[:,2]<=3.5]),'Water atlas and shore geometry changed'
        delta=np.linalg.norm(v-old,axis=1);count=int(np.count_nonzero(delta))
        if count:changed_meshes.append(name)
        bm=bmesh.new();bm.from_mesh(mesh);manifold=all(e.is_manifold for e in bm.edges);volume=bm.calc_volume(signed=True);bm.free()
        assert manifold and volume>0,'Closed positive-volume solid required'
        arrays[name]=v;trees[name]=BVHTree.FromPolygons(v.tolist(),[f.vertices[:] for f in mesh.polygons],all_triangles=True)
        changes.append(dict(name=name,changed_vertices=count,maximum_change_m=float(delta.max()),protected_vertices=int(protected.sum()),manifold=manifold,volume_m3=volume))
    assert changed_meshes==[f'SM_Island02_Sector_{i:02d}' for i in (3,4,5,6,9,10,11,12)],'Only the declared main-wall sections may change'
    def ray(start,end):
        a=Vector(start);d=Vector(end)-a;hits=[]
        for name,tree in trees.items():
            q,n,i,t=tree.ray_cast(a,d.normalized(),d.length)
            if q is not None:hits.append(dict(mesh=name,point=list(q),distance=t))
        return min(hits,key=lambda h:h['distance']) if hits else None
    passage=[]
    for x in (-8,-5.25,0,5.25,8):
        for z in (.2,4,8):
            a=[x,-90,z];b=[x,135,z];hit=ray(a,b);assert hit is None;passage.append(dict(start=a,end=b,hit=hit))
    depths=[]
    for x,y in p['depth_control_points_local_m']:
        hit=ray([x,y,1],[x,y,-60]);depth=-hit['point'][2] if hit else 60
        assert depth>=p['route_local_m']['depth_required'];depths.append(dict(x=x,y=y,depth_or_clear_to_m=depth))
    hinge=ray([0,237,3],[0,237,-10]);assert hinge and abs(hinge['point'][2]-.910503)<.003
    roots=[];canopy=json.loads((ROOT/'artifacts/islands/island_02/canopy-v008/manifest.json').read_text())
    for row in canopy['placements']:
        x,y,_=row['location_m'];hit=ray([x,y,row['ground_z_m']+1],[x,y,row['ground_z_m']-1])
        assert hit and abs(hit['point'][2]-row['ground_z_m'])<.0001,('Retained canopy root changed',row['id'],hit)
        roots.append(dict(id=row['id'],mesh=hit['mesh'],error_m=abs(hit['point'][2]-row['ground_z_m'])))
    seams=[]
    for i in range(15):
        a=arrays[f'SM_Island02_Sector_{i:02d}'][(rows-1)*width:rows*width];b=arrays[f'SM_Island02_Sector_{i+1:02d}'][:width]
        error=float(np.max(np.abs(a-b)));assert error<.00004;seams.append(dict(sector=i,error_m=error))
    result=dict(result='HERO_GEOLOGY_SOURCE_AUDIT_PASS',source_sha256=m['source_sha256'],changes=changes,passage=passage,depths=depths,hinge=hinge,roots=roots,seams=seams,
                scope='Source topology, protected coordinates and actual ray contacts. Native look, contact and performance validation remain.')
    (source/'compact-audit.json').write_text(json.dumps(result,indent=2)+'\n')
    return dict(result=result['result'],changed_meshes=changed_meshes,changed_vertices=sum(r['changed_vertices'] for r in changes),maximum_change_m=max(r['maximum_change_m'] for r in changes),roots=len(roots),passage=len(passage),depths=len(depths))

def preview():
    p,source,m=settings();out=OUT/'neutral-preview';assert not out.exists();out.mkdir()
    views=json.loads((ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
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
            data.lens=18;data.sensor_width=36;data.clip_end=10000
            bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.02));water=bpy.context.object;water.name='REVIEW_WATER'
            material=bpy.data.materials.new('REVIEW_WATER');material.diffuse_color=(.025,.28,.34,1);water.data.materials.append(material)
            for name in ['inner_wall','whole_island']:
                v=views[name];camera.location=Vector((v['position'][0],-v['position'][1],v['position'][2]));target=Vector((v['target'][0],-v['target'][1],v['target'][2]))
                camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
                image=out/(label+'-'+name+'.png');scene.render.filepath=str(image);bpy.ops.render.render(write_still=True);images.append(str(image))
    finally:bpy.ops.wm.open_mainfile(filepath=m['source'],use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty
    return dict(result='MATCHED_NEUTRAL_GEOLOGY_PREVIEWS',images=images,scope='Actual Blender source geometry comparison; no native material or gameplay claim')
