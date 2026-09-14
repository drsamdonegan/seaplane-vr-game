"""Read-only surface survey and temporary renders of the pinned CC0 cliff donor."""
from pathlib import Path
import hashlib,json,math,os
import bpy
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/coastal-cliff-04-source/coastal_cliff_04_8k.blend'
OUT=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-scan-source-1')
SHA='bedc41d93fc9d7e621a3ffe8bea24ffd5db96a5fadfc96e85e4d24f5985fd28d'


def main():
    assert not bpy.data.is_dirty and Path(bpy.data.filepath).resolve()==SOURCE.resolve()
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    obj=bpy.data.objects['coastal_cliff_04_LOD0'];m=obj.data;m.calc_loop_triangles()
    vertices=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',vertices);vertices=vertices.reshape(-1,3)
    faces=np.array([tuple(t.vertices) for t in m.loop_triangles],np.int32)
    corners=np.array([tuple(t.loops) for t in m.loop_triangles],np.int32)
    uv=np.array([tuple(t.uv) for t in m.uv_layers.active.data],np.float32)
    normals=np.array([tuple(t.vector) for t in m.corner_normals],np.float32)
    target=OUT/'donor-lod0.npz';assert not target.exists()
    np.savez_compressed(target,vertices_m=vertices,triangles=faces,corner_uv=uv[corners],corner_normals=normals[corners])
    cross=np.cross(vertices[faces[:,1]]-vertices[faces[:,0]],vertices[faces[:,2]]-vertices[faces[:,0]])
    areas=np.linalg.norm(cross,axis=1)/2;normal=cross/np.maximum(areas[:,None]*2,1e-10)
    bins={str(axis)+sign:float(areas[(normal[:,axis]>.5) if sign=='+' else (normal[:,axis]<-.5)].sum()) for axis in range(3) for sign in '+-'}
    report=dict(pid=os.getpid(),source_sha256=SHA,array_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
        vertices=len(vertices),triangles=len(faces),bounds=[vertices.min(0).tolist(),vertices.max(0).tolist()],
        projected_facing_area_m2=bins,source_normal_z_quantiles=np.quantile(normal[:,2],[0,.1,.5,.9,1]).tolist())
    (OUT/'donor-surface.json').write_text(json.dumps(report,indent=2)+'\n')
    for o in bpy.data.objects:o.hide_render=o!=obj
    scene=bpy.context.scene;scene.render.engine='BLENDER_WORKBENCH'
    scene.render.resolution_x=1600;scene.render.resolution_y=650;scene.render.resolution_percentage=100
    shade=scene.display.shading;shade.light='STUDIO';shade.color_type='SINGLE';shade.single_color=(.58,.53,.44)
    shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH'
    camera_data=bpy.data.cameras.new('REVIEW_Camera');camera=bpy.data.objects.new('REVIEW_Camera',camera_data)
    scene.collection.objects.link(camera);scene.camera=camera;camera_data.type='ORTHO';camera_data.ortho_scale=94;camera_data.clip_end=1000
    images=[]
    for name,pos,target in [('front',(-4,-70,23),(-4,0,5)),('back',(-4,70,25),(-4,0,5)),('top',(-4,-10,90),(-4,0,0))]:
        camera.location=pos;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(OUT/(name+'.png'));bpy.ops.render.render(write_still=True);images.append(scene.render.filepath)
    # The donor is never saved after review-only camera/visibility changes.
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA
    return dict(result='DONOR_SURFACE_SURVEY_PASS',pid=os.getpid(),images=images,arrays=str(OUT/'donor-lod0.npz'),area=report['projected_facing_area_m2'])
