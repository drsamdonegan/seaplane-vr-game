"""Final bounded source blend: stratified faces and irregular eroded ledges."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-slope-v3'

def prepare():
    assert Path(bpy.data.filepath)==ROOT/'artifacts/environment/cliff-eroded-v2/CliffEroded.blend'
    if OUT.exists():assert not any(OUT.iterdir()),'Preserve existing source output'
    else:OUT.mkdir(parents=True)
    mat=bpy.data.materials.new('CliffSlope_Source');mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.82
    wallgeo=n.new('ShaderNodeNewGeometry');wallscale=n.new('ShaderNodeVectorMath');wallscale.operation='SCALE';wallscale.inputs['Scale'].default_value=.05259999888949096;l.new(wallgeo.outputs['Position'],wallscale.inputs[0])
    xyz=n.new('ShaderNodeSeparateXYZ');l.new(wallscale.outputs[0],xyz.inputs[0]);wallimg=bpy.data.images.load(str(ROOT/'textures/generated/T_Limestone_Reference_BaseColor_v2.png'));samples=[]
    for axis in ['X','Y']:
        uv=n.new('ShaderNodeCombineXYZ');l.new(xyz.outputs[axis],uv.inputs['X']);l.new(xyz.outputs['Z'],uv.inputs['Y'])
        sample=n.new('ShaderNodeTexImage');sample.image=wallimg;l.new(uv.outputs[0],sample.inputs[0]);samples.append(sample)
    ns=n.new('ShaderNodeSeparateXYZ');l.new(wallgeo.outputs['Normal'],ns.inputs[0]);ab=[]
    for axis in ['X','Y']:
        a=n.new('ShaderNodeMath');a.operation='ABSOLUTE';l.new(ns.outputs[axis],a.inputs[0]);ab.append(a)
    add=n.new('ShaderNodeMath');add.operation='ADD';l.new(ab[0].outputs[0],add.inputs[0]);l.new(ab[1].outputs[0],add.inputs[1])
    eps=n.new('ShaderNodeMath');eps.operation='ADD';eps.inputs[1].default_value=.001;l.new(add.outputs[0],eps.inputs[0])
    div=n.new('ShaderNodeMath');div.operation='DIVIDE';l.new(ab[0].outputs[0],div.inputs[0]);l.new(eps.outputs[0],div.inputs[1])
    wm=n.new('ShaderNodeMixRGB');l.new(div.outputs[0],wm.inputs[0]);l.new(samples[0].outputs['Color'],wm.inputs[1]);l.new(samples[1].outputs['Color'],wm.inputs[2])
    wt=n.new('ShaderNodeMixRGB');wt.blend_type='MULTIPLY';wt.inputs[0].default_value=1;wt.inputs[2].default_value=(1.16*.63,.63,.795*.63,1);l.new(wm.outputs[0],wt.inputs[1]);old=wt.outputs[0]
    geo=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.25;l.new(geo.outputs['Position'],scale.inputs[0])
    tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ROOT/'artifacts/environment/cliff-eroded-v2/T_CliffEroded_Base.png'));tex.projection='BOX';tex.projection_blend=.25;l.new(scale.outputs[0],tex.inputs['Vector'])
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(1.16*.63,.63,.795*.63,1);l.new(tex.outputs['Color'],tint.inputs[1])
    sep=n.new('ShaderNodeSeparateXYZ');l.new(geo.outputs['Normal'],sep.inputs[0]);absolute=n.new('ShaderNodeMath');absolute.operation='ABSOLUTE';l.new(sep.outputs['Z'],absolute.inputs[0])
    slope=n.new('ShaderNodeMapRange');slope.clamp=True;slope.interpolation_type='SMOOTHSTEP';slope.inputs['From Min'].default_value=.2;slope.inputs['From Max'].default_value=.65;l.new(absolute.outputs[0],slope.inputs['Value'])
    noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.07;noise.inputs['Detail'].default_value=2;l.new(geo.outputs['Position'],noise.inputs['Vector'])
    patch=n.new('ShaderNodeMapRange');patch.inputs['To Min'].default_value=.2;patch.inputs['To Max'].default_value=.6;l.new(noise.outputs['Fac'],patch.inputs['Value'])
    mask=n.new('ShaderNodeMath');mask.operation='MAXIMUM';l.new(slope.outputs[0],mask.inputs[0]);l.new(patch.outputs[0],mask.inputs[1])
    mix=n.new('ShaderNodeMixRGB');l.new(mask.outputs[0],mix.inputs[0]);l.new(old,mix.inputs[1]);l.new(tint.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.5;bump.inputs['Distance'].default_value=.025;l.new(mix.outputs[0],bump.inputs['Height']);l.new(bump.outputs[0],bs.inputs['Normal'])
    for o in bpy.data.objects:
        if o.type=='MESH':o.data.materials[0]=mat
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffSlope.blend'))
    r=dict(result='SLOPE_SOURCE_PREPARED',source_cycle=3,geometry_unchanged=True,wall_tile_m=19.01140724548,erosion_tile_m=4,slope_range=[.2,.65],patch_range=[.2,.6],patch_noise_scale=.07,normal_review='Approximate combined colour bump; native normal blending still requires comparison',source_sha256=hashlib.sha256((OUT/'CliffSlope.blend').read_bytes()).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(r,indent=2)+'\n');return r

def render(view):
    assert view in ['beach','ledge']
    poses={'beach':((0,100,3),(110,235,20)),'ledge':((105,170,8),(160,215,24))}
    scene=bpy.context.scene;pos,target=poses[view];scene.camera.location=pos;scene.camera.rotation_euler=(Vector(target)-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    out=ROOT/'gates/cliff-projection/source-slope-v3';out.mkdir(exist_ok=True,parents=True);path=out/(view+'.png');assert not path.exists()
    scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    return dict(result='SLOPE_SOURCE_RENDERED',view=view,path=str(path))
