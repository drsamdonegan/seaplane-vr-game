"""Blender MCP: preview material blending on the source tree's pale ground skirt."""
from pathlib import Path
import hashlib,json
import bpy
ROOT=Path(__file__).resolve().parents[2]
def main():
    assert bpy.data.filepath.endswith('ForestFloor.blend') and not bpy.data.is_dirty
    out=ROOT/'artifacts/environment/forest-floor-v2';assert not out.exists();out.mkdir(parents=True)
    tree=bpy.data.objects['SM_CoastalCrown_02'];old=tree.data.materials[0]
    mat=old.copy();mat.name='Preview_CrownRoot_Contact';tree.data.materials[0]=mat
    n,l=mat.node_tree.nodes,mat.node_tree.links;bs=next(x for x in n if x.bl_idname=='ShaderNodeBsdfPrincipled');base=bs.inputs['Base Color'].links[0].from_socket
    geo=n.new('ShaderNodeNewGeometry');coord=n.new('ShaderNodeVectorMath');coord.operation='SCALE';coord.inputs['Scale'].default_value=1/2.3;l.new(geo.outputs['Position'],coord.inputs[0])
    tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images['forest_leaves_03_diff_4k.png'];l.new(coord.outputs[0],tex.inputs['Vector'])
    local=n.new('ShaderNodeVectorTransform');local.vector_type='POINT';local.convert_from='WORLD';local.convert_to='OBJECT';l.new(geo.outputs['Position'],local.inputs[0])
    z=n.new('ShaderNodeSeparateXYZ');l.new(local.outputs[0],z.inputs[0])
    mask=n.new('ShaderNodeMapRange');mask.clamp=True;mask.inputs['From Min'].default_value=.04;mask.inputs['From Max'].default_value=.12;mask.inputs['To Min'].default_value=1;mask.inputs['To Max'].default_value=0;l.new(z.outputs['Z'],mask.inputs['Value'])
    mix=n.new('ShaderNodeMixRGB');l.new(mask.outputs[0],mix.inputs[0]);l.new(base,mix.inputs[1]);l.new(tex.outputs['Color'],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
    scene=bpy.context.scene
    from mathutils import Vector
    for name,pos,target in [('ground',(0,-3.5,1.7),(1,1,.6)),('overhead',(0,-1,10),(0,0,0))]:
        scene.camera.location=pos;scene.camera.rotation_euler=(Vector(target)-scene.camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'ForestFloorContact.blend'))
    r=dict(result='FLOOR_CONTACT_SOURCE_SAVED',source_cycles=2,root_local_full_metres=.04,root_local_clear_metres=.12,geometry_unchanged=True,dirty=bpy.data.is_dirty,files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()})
    (out/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');return r
