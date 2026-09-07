"""Blender MCP: final source-only fractured limestone study."""
from pathlib import Path
import hashlib
import json
import os
import bpy
import numpy as np
from mathutils import Vector, noise

ROOT = Path(__file__).resolve().parents[2]


def main():
    p = json.loads((ROOT/'scripts/game/limestone_surface_fracture.json').read_text())
    assert Path(bpy.data.filepath)==ROOT/p['source'] and not bpy.data.is_dirty
    out=ROOT/p['output']; assert not out.exists(); out.mkdir(parents=True)
    baseline=json.loads((ROOT/'artifacts/environment/limestone-surface-v1/result.json').read_text())
    mesh=bpy.data.objects['Limestone_Surface_Study'].data
    xyz=np.empty((len(mesh.vertices),3),dtype=np.float32); mesh.vertices.foreach_get('co',xyz.ravel())
    x,z=xyz[:,0].astype(float),xyz[:,2].astype(float)
    def h(a,b):return np.mod(np.sin(a*127.1+b*311.7+23.7)*43758.5453,1)
    def field(a,b,seed):return np.asarray([noise.noise_vector(Vector((float(i),float(j),seed)))[0] for i,j in zip(a,b)])
    macro=field(x*.09,z*.13,3.7); medium=field(x*.55,z*.43,7.3); fine=field(x*3.1,z*3.1,9.7)
    wz=z+.19*medium+.18*np.sin(x*.63)+.13*np.sin(x*1.7+z*.25)
    beds=[-3.]
    for i in range(65):beds.append(beds[-1]+p['bed_height_range_m'][0]+np.diff(p['bed_height_range_m'])[0]*h(i,1))
    beds=np.asarray(beds); row=np.searchsorted(beds,wz,side='right')-1
    low,high=beds[row],beds[row+1]
    vertical=np.minimum(wz-low,high-wz)-p['horizontal_joint_m']
    width=p['block_width_range_m'][0]+np.diff(p['block_width_range_m'])[0]*h(row,2)
    wx=x+.11*np.sin(z*2.3)+.12*medium+11*h(row,3)
    col=np.floor(wx/width); phase=np.mod(wx,width)
    horizontal=np.minimum(phase,width-phase)-p['vertical_joint_m']
    edge=np.clip(np.minimum(vertical,horizontal)/p['edge_bevel_m'],0,1)
    depth=p['block_relief_range_m'][0]+np.diff(p['block_relief_range_m'])[0]*h(row,col+5)
    face_tilt=.18*(h(row,col+11)-.5)*(phase/width-.5)+.10*(h(row,col+17)-.5)*((wz-low)/(high-low)-.5)
    relief=(depth+face_tilt)*edge+p['macro_relief_m']*macro+p['medium_relief_m']*medium+p['surface_relief_m']*fine
    xyz[:,1]=-relief
    mesh.vertices.foreach_set('co',xyz.ravel());mesh.update()
    nodes=mesh.materials[0].node_tree.nodes
    ramp=next(n for n in nodes if n.bl_idname=='ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=p['dark_limestone_linear'];ramp.color_ramp.elements[1].color=p['light_limestone_linear']
    for n in nodes:
        if n.bl_idname=='ShaderNodeNormalMap':n.inputs['Strength'].default_value=p['normal_strength']
    scene=bpy.context.scene
    for view in baseline['views']:
        scene.camera.location=view['eye'];scene.camera.rotation_euler=(Vector(view['target'])-scene.camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x,scene.render.resolution_y=view['resolution'];scene.render.filepath=str(out/(view['name']+'.png'))
        bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'LimestoneSurface.blend'));assert not bpy.data.is_dirty
    result=dict(result='SOURCE_FRACTURE_STUDY_SAVED',pid=os.getpid(),parameters=p,vertices=len(mesh.vertices),triangles=len(mesh.polygons),
                bounds_m=[xyz.min(0).tolist(),xyz.max(0).tolist()],views=baseline['views'],native_scene_changed=False,
                files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in out.iterdir() if f.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');return result
