"""Blender MCP source authoring for a new island; starts in an inspected empty dedicated scene."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import re

import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]


def main(config_name='new_island.json'):
    if not re.fullmatch(r'new_island(?:_massing(?:_v[0-9]+)?)?\.json',config_name):raise ValueError('Declared source config required')
    config_path=ROOT/'scripts/game'/config_name
    p=json.loads(config_path.read_text())
    out=ROOT/p['source_directory']
    storage=p.get('fresh_source_storage_directory')
    fresh_link=(storage is not None and out.is_dir() and out.resolve()==Path(storage).resolve()
                and out.resolve().drive.upper()=='D:' and not any(out.iterdir()))
    if (storage is not None and not fresh_link) or (out.exists() and not fresh_link) or bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError('Fresh inspected dedicated Blender scene and absent revision directory required')
    spec=importlib.util.spec_from_file_location('_island02_geometry',ROOT/'scripts/game'/(p.get('geometry_module','new_island_geometry')+'.py'))
    G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
    bpy.ops.wm.read_homefile(use_empty=True,use_factory_startup=True)
    if not fresh_link:out.mkdir(parents=True)
    (out/'authoring-config.json').write_bytes(config_path.read_bytes())
    scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    if hasattr(G,'initialize'):G.initialize(p)
    materials={}
    for name,settings in p['materials'].items():
        mat=bpy.data.materials.new('Island02_'+name);mat.diffuse_color=(*settings['base_colour'],1)
        materials[name]=mat
    keys=list(materials);objects=[];records=[]
    definitions=[(f'SM_Island02_Sector_{i:02d}',G.sector(p,i)) for i in range(p['terrain']['sectors'])]
    definitions.append(('SM_Island02_LagoonFloor',G.floor(p)))
    extras=G.extra(p) if hasattr(G,'extra') else []
    if [name for name,_ in extras]!=p.get('extra_meshes',[]):raise RuntimeError('Extra source inventory differs from declared meshes')
    definitions.extend(extras)
    for name,(vertices,faces,roles) in definitions:
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([(x,-y,z) for x,y,z in vertices],[],[tuple(reversed(f)) for f in faces]);mesh.update()
        for mat in materials.values():mesh.materials.append(mat)
        for face,role in zip(mesh.polygons,roles):face.material_index=keys.index(role)
        bm=bmesh.new();bm.from_mesh(mesh)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.000001)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if any(not e.is_manifold for e in bm.edges):raise RuntimeError('Non-manifold solid: '+name)
        if bm.calc_volume(signed=True)<=0:raise RuntimeError('Non-positive volume: '+name)
        bm.to_mesh(mesh);bm.free();mesh.update()
        if 'steep_ground_to_rock_normal_z' in p:
            for face in mesh.polygons:
                if face.material_index==keys.index('ground') and abs(face.normal.z)<p['steep_ground_to_rock_normal_z']:
                    face.material_index=keys.index('rock')
        for face in mesh.polygons:face.use_smooth='geology' in p
        if 'geology' in p:
            bm=bmesh.new();bm.from_mesh(mesh)
            for edge in bm.edges:
                edge.smooth=edge.is_manifold and edge.calc_face_angle()<math.radians(p['geology']['sharp_angle_deg'])
            bm.to_mesh(mesh);bm.free();mesh.update()
        uv=mesh.uv_layers.new(name='UVMap')
        for face in mesh.polygons:
            axis=max(range(3),key=lambda j:abs(face.normal[j]));axes=[j for j in range(3) if j!=axis]
            for li in face.loop_indices:
                v=mesh.vertices[mesh.loops[li].vertex_index].co
                uv.data[li].uv=[v[a]/p['terrain']['uv_tile_m'] for a in axes]
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);objects.append(obj)
        coords=np.array([v.co[:] for v in mesh.vertices],np.float32)
        triangles=np.array([f.vertices[:] for f in mesh.polygons],np.int32)
        controls={}
        if 'geology' in p and 'Sector' in name:
            centres=np.array([f.center[:] for f in mesh.polygons]);normals=np.array([f.normal[:] for f in mesh.polygons])
            origin=np.array(p.get('collision_origin_local_m',[0,0,0]))*np.array([1,-1,1])
            relative=centres-origin
            radii=np.linalg.norm(relative[:,:2],axis=1)
            facing=np.sum(normals[:,:2]*relative[:,:2],axis=1)/radii
            sector_index=int(name[-2:]);t=p['terrain']
            angle=math.radians(-90+t['entrance_half_angle_deg']+(360-2*t['entrance_half_angle_deg'])*(sector_index+.5)/t['sectors'])
            heading=np.arctan2(-relative[:,1],relative[:,0]);gap=np.abs(np.arctan2(np.sin(heading-angle),np.cos(heading-angle)))
            chosen=[]
            for side in (-1,1):
                eligible=np.flatnonzero((side*facing>.65)&(gap<.04)&(centres[:,2]>4)&(np.abs(normals[:,2])<.7))
                if len(eligible)<3:raise RuntimeError('Missing measured cliff contact faces: '+name)
                for z in p.get('collision_heights_m',(8,30,55)):
                    score=np.abs(centres[eligible,2]-z)+gap[eligible]*30
                    chosen.append(int(eligible[np.argmin(score)]))
            controls=dict(collision_points_cm=centres[chosen]*np.array([100,-100,100]),collision_normals=normals[chosen]*np.array([1,-1,1]))
        np.savez_compressed(out/(name+'.npz'),blender_vertices_m=coords,unreal_vertices_cm=coords*np.array([100,-100,100],np.float32),triangles=triangles,**controls)
        records.append(dict(name=name,vertices=len(mesh.vertices),triangles=len(mesh.polygons),manifold=True,bounds_unreal_cm=[(coords*np.array([100,-100,100])).min(axis=0).tolist(),(coords*np.array([100,-100,100])).max(axis=0).tolist()]))
    blend=out/p.get('blend_name','DriftwoodCove_Blockout.blend');bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    for obj in objects:
        bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
        mesh=obj.data;coords=np.array([v.co[:] for v in mesh.vertices],np.float32)
        mesh.vertices.foreach_set('co',(coords*100).ravel());mesh.update();scene.unit_settings.scale_length=.01
        bpy.ops.export_scene.fbx(filepath=str(out/(obj.name+'.fbx')),use_selection=True,object_types={'MESH'},global_scale=1,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False,mesh_smooth_type='FACE',use_tspace=True,add_leaf_bones=False,bake_anim=False,axis_forward='X',axis_up='Z',use_space_transform=False,bake_space_transform=False,path_mode='STRIP',embed_textures=False)
        mesh.vertices.foreach_set('co',coords.ravel());mesh.update()
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    # Fresh file readback verifies metre-scale source before optional source previews.
    for row in records:
        data=np.load(out/(row['name']+'.npz'))
        current=np.array([v.co[:] for v in bpy.data.objects[row['name']].data.vertices],np.float32)
        if not np.array_equal(current,data['blender_vertices_m']):raise RuntimeError('Fresh source mismatch')
        row['fbx_sha256']=hashlib.sha256((out/(row['name']+'.fbx')).read_bytes()).hexdigest()
    report=dict(result=p.get('source_result','BLOCKOUT_SOURCE_PASS'),feature=p['feature_id'],revision=p['revision'],source=str(blend),source_sha256=hashlib.sha256(blend.read_bytes()).hexdigest(),config_sha256=hashlib.sha256(config_path.read_bytes()).hexdigest(),author_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),geometry_sha256=hashlib.sha256(Path(G.__file__).read_bytes()).hexdigest(),meshes=records,scope='Verified terrain source only; native art and collision review required')
    (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def preview(config_name='new_island.json'):
    if not re.fullmatch(r'new_island(?:_massing(?:_v[0-9]+)?)?\.json',config_name):raise ValueError('Declared source config required')
    p=json.loads((ROOT/'scripts/game'/config_name).read_text());out=ROOT/p['source_directory']
    blend=out/p.get('blend_name','DriftwoodCove_Blockout.blend')
    if Path(bpy.data.filepath).resolve()!=blend.resolve() or bpy.data.is_dirty:raise RuntimeError('Saved reviewed terrain required')
    scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
    shade=scene.display.shading;shade.light='STUDIO';shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH';shade.background_type='WORLD'
    if scene.world is None:scene.world=bpy.data.worlds.new('REVIEW_ONLY_WORLD')
    scene.world.color=(0.12,0.2,0.27)
    camera_data=bpy.data.cameras.new('Island02_ReviewCamera');camera=bpy.data.objects.new('Island02_ReviewCamera',camera_data);scene.collection.objects.link(camera);scene.camera=camera;camera_data.lens=35;camera_data.clip_end=10000
    # Reference-only sea plane; never saved/exported as island source or runtime geometry.
    bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,0,-0.02));water=bpy.context.object;water.name='REVIEW_ONLY_WATER';watermat=bpy.data.materials.new('REVIEW_ONLY_TURQUOISE');watermat.diffuse_color=(.025,.28,.34,1);water.data.materials.append(watermat)
    images=[]
    for name,view in p['review_cameras_local_m'].items():
        camera.location=Vector((view['position'][0],-view['position'][1],view['position'][2]));target=Vector((view['target'][0],-view['target'][1],view['target'][2]));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/(name+'-source.png'));bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    return dict(result='SOURCE_PREVIEWS',images=images,scope='Blender blockout composition only; native review required')
