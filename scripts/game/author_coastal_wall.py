"""Blender MCP: full scanned east-wall surface, before any native placement."""
from pathlib import Path
import hashlib
import json
import math
import os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[2]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p=json.loads((ROOT/'scripts/game/coastal_wall.json').read_text())
    assert p['stage']=='SOURCE_PREVIEW_DEFINED' and p['source_cycles_used']==0
    assert sha(ROOT/p['source_blend'])==p['source_sha256'] and sha(ROOT/p['backing_blend'])==p['backing_sha256']
    assert Path(bpy.data.filepath)==ROOT/p['source_blend']
    backing=[o for o in bpy.data.objects if o.name.startswith('SM_NAV_InteriorCliff_')]
    scans=sorted([o for o in bpy.data.objects if o.name.startswith('coastal_cliff_01_LOD')],key=lambda o:o.name)
    assert len(backing)==5 and len(scans)==4 and len(bpy.data.objects)==9
    out=ROOT/p['output'];assert not out.exists();out.mkdir(parents=True)
    verts=[];faces=[]
    for obj in backing:
        obj.data.calc_loop_triangles();base=len(verts);verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        faces.extend(tuple(base+i for i in t.vertices) for t in obj.data.loop_triangles)
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    angles=np.linspace(*p['angle_range_deg'],int(round(np.diff(p['angle_range_deg'])[0]/p['grid_angle_step_deg']))+1)
    heights=np.arange(p['bottom_m'],65+p['grid_height_step_m']/2,p['grid_height_step_m'])
    radii=np.full((len(angles),len(heights)),np.nan)
    tops=[]
    for i,angle in enumerate(angles):
        direction=Vector((math.cos(math.radians(angle)),math.sin(math.radians(angle)),0))
        for j,z in enumerate(heights):
            hit,normal,face,distance=tree.ray_cast(Vector((*p['center_m'],float(z))),direction,400)
            if hit is not None:radii[i,j]=distance
        valid=np.flatnonzero(np.isfinite(radii[i]));assert len(valid)>20
        tops.append(float(heights[valid[-1]]))
        radii[i]=np.interp(heights,heights[valid],radii[i,valid])
    tops=np.asarray(tops)
    np.savez_compressed(out/'backing-contours.npz',angles=angles,heights=heights,radii=radii,tops=tops)
    source_xyz=np.empty((len(scans[0].data.vertices),3),dtype=np.float32);scans[0].data.vertices.foreach_get('co',source_xyz.ravel())
    lo,hi=source_xyz.min(0).astype(float),source_xyz.max(0).astype(float)
    def smooth(t):t=np.clip(t,0,1);return t*t*(3-2*t)
    records=[]
    for lod,obj in enumerate(scans):
        mesh=obj.data;mesh.calc_loop_triangles()
        xyz=np.empty((len(mesh.vertices),3),dtype=np.float32);mesh.vertices.foreach_get('co',xyz.ravel())
        uv=np.empty((len(mesh.uv_layers.active.data),2),dtype=np.float32);mesh.uv_layers.active.data.foreach_get('uv',uv.ravel())
        triangles=np.asarray([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32)
        # Clockwise source-X mapping retains the orientation of the source's XYZ frame.
        angle=p['angle_range_deg'][1]-(xyz[:,0]-lo[0])/(hi[0]-lo[0])*np.diff(p['angle_range_deg'])[0]
        angle=np.clip(angle,*p['angle_range_deg']);top=np.interp(angle,angles,tops)
        fraction=(xyz[:,2]-lo[2])/(hi[2]-lo[2]);z=p['bottom_m']+fraction*(top-p['bottom_m'])
        ax=np.clip((angle-angles[0])/p['grid_angle_step_deg'],0,len(angles)-1.000001)
        hz=np.clip((z-heights[0])/p['grid_height_step_m'],0,len(heights)-1.000001)
        ai,zi=np.floor(ax).astype(int),np.floor(hz).astype(int);af,zf=ax-ai,hz-zi
        radius=(1-af)*((1-zf)*radii[ai,zi]+zf*radii[ai,zi+1])+af*((1-zf)*radii[ai+1,zi]+zf*radii[ai+1,zi+1])
        edge=smooth(np.minimum(angle-angles[0],angles[-1]-angle)/p['edge_fade_degrees'])
        low=smooth((z-p['lower_fade_start_m'])/(p['lower_fade_end_m']-p['lower_fade_start_m']))
        high=1-smooth((fraction-p['upper_fade_start_fraction'])/(1-p['upper_fade_start_fraction']))
        # Rebase the complete source face, with buried perimeters and real source relief inside.
        offset=(xyz[:,1]*p['scan_depth_scale']-p['front_offset_m'])*edge*low*high
        new_radius=radius+offset
        assert np.all(new_radius>50) and np.all(np.isfinite(new_radius))
        radians=np.radians(angle)
        changed=np.column_stack((p['center_m'][0]+new_radius*np.cos(radians),p['center_m'][1]+new_radius*np.sin(radians),z)).astype(np.float32)
        mesh.vertices.foreach_set('co',changed.ravel());mesh.update()
        obj.name='SM_CoastalEastWall_LOD'+str(lod);obj.hide_render=lod!=0
        after_uv=np.empty_like(uv);mesh.uv_layers.active.data.foreach_get('uv',after_uv.ravel());assert np.array_equal(uv,after_uv)
        mesh.calc_loop_triangles();assert np.array_equal(triangles,np.asarray([tuple(t.vertices) for t in mesh.loop_triangles],dtype=np.int32))
        np.savez_compressed(out/(obj.name+'.npz'),source_vertices=xyz,vertices=changed,triangles=triangles,uvs=uv)
        records.append(dict(name=obj.name,lod=lod,vertices=len(changed),triangles=len(triangles),bounds_m=[changed.min(0).tolist(),changed.max(0).tolist()],uv_and_topology_unchanged=True,source_custom_normals=mesh.has_custom_normals))
    mat=bpy.data.materials['coastal_cliff_01'];mat=mat.copy();mat.name='CoastalWall_Limestone'
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    bsdf=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
    incoming=list(bsdf.inputs['Base Color'].links);assert len(incoming)==1
    previous=incoming[0].from_socket;links.remove(incoming[0])
    hue=nodes.new('ShaderNodeHueSaturation');hue.inputs['Saturation'].default_value=p['material_saturation'];links.new(previous,hue.inputs['Color'])
    mult=nodes.new('ShaderNodeMixRGB');mult.blend_type='MULTIPLY';mult.inputs[0].default_value=1;mult.inputs[2].default_value=p['material_gain']
    links.new(hue.outputs['Color'],mult.inputs[1]);links.new(mult.outputs[0],bsdf.inputs['Base Color'])
    for obj in scans:obj.data.materials.clear();obj.data.materials.append(mat)
    clay=bpy.data.materials.new('Backing_Context_Only');clay.diffuse_color=p['preview_backing_color'];clay.use_nodes=True
    clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=p['preview_backing_color']
    clay.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.85
    for obj in backing:obj.data.materials.clear();obj.data.materials.append(clay)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=p['render_samples'];scene.cycles.use_denoising=True
    scene.render.threads_mode='FIXED';scene.render.threads=12;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0
    world=bpy.data.worlds.new('Coastal_Review_World');world.use_nodes=True;scene.world=world
    world.node_tree.nodes['Background'].inputs['Color'].default_value=p['review_world_color'];world.node_tree.nodes['Background'].inputs['Strength'].default_value=p['review_world_strength']
    light=bpy.data.lights.new('Coastal_Review_Sun','SUN');light.energy=p['review_sun_energy'];light.angle=math.radians(3)
    sun=bpy.data.objects.new('Coastal_Review_Sun',light);scene.collection.objects.link(sun);sun.rotation_euler=(-Vector(p['review_sun_source'])).to_track_quat('-Z','Y').to_euler()
    cam=bpy.data.objects.new('Coastal_Review_Camera',bpy.data.cameras.new('Coastal_Review_Camera'));scene.collection.objects.link(cam);scene.camera=cam;cam.data.clip_end=2000
    views=[dict(name='wall-wide',eye=[-10,80,25],target=[135,80,22],lens=21,resolution=[1500,900]),
           dict(name='wall-pier',eye=[85,162,3.5],target=[145,80,20],lens=24,resolution=[1500,900]),
           dict(name='wall-close',eye=[105,85,15],target=[132,85,20],lens=28,resolution=[1400,900])]
    for view in views:
        cam.location=view['eye'];cam.rotation_euler=(Vector(view['target'])-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=view['lens']
        scene.render.resolution_x,scene.render.resolution_y=view['resolution'];scene.render.filepath=str(out/(view['name']+'.png'));bpy.ops.render.render(write_still=True)
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'CoastalEastWall.blend'));assert not bpy.data.is_dirty
    result=dict(result='COASTAL_WALL_SOURCE_PREVIEW_SAVED',pid=os.getpid(),parameters=p,assets=records,views=views,
                ridge_height_range_m=[float(tops.min()),float(tops.max())],native_scene_changed=False,clearance_accepted=False,
                files={f.name:sha(f) for f in out.iterdir() if f.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
