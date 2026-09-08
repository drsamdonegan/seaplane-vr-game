"""Blender MCP bake and source review of generated, irregular limestone."""
from pathlib import Path
import bpy,json,hashlib
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'artifacts/environment/cliff-eroded-v2'

def prepare():
    assert not bpy.data.filepath and not bpy.data.is_dirty
    assert set(bpy.data.objects.keys())=={'Camera','Cube','Light'}
    assert not OUT.exists();OUT.mkdir(parents=True)
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=8;scene.render.threads_mode='FIXED';scene.render.threads=8
    bpy.ops.mesh.primitive_plane_add(size=4);plane=bpy.context.object;plane.name='ErodedLimestone_4m_BakePlane'
    mat=bpy.data.materials.new('ErodedLimestone_Bake');mat.use_nodes=True;plane.data.materials.append(mat)
    n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');output=n.get('Material Output')
    src=ROOT/'artifacts/environment/cliff-eroded-source-v2/Limestone_Eroded_Albedo.png'
    im=bpy.data.images.load(str(src));im.colorspace_settings.name='sRGB';tex=n.new('ShaderNodeTexImage');tex.image=im
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.5;bump.inputs['Distance'].default_value=.015;l.new(tex.outputs['Color'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
    l.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.82
    emit=n.new('ShaderNodeEmission');l.new(tex.outputs['Color'],emit.inputs['Color'])
    baked={}
    for role in ['Base','Normal']:
        image=bpy.data.images.new('T_CliffEroded_'+role,width=2048,height=2048,alpha=False,float_buffer=False,is_data=role=='Normal')
        image.colorspace_settings.name='sRGB' if role=='Base' else 'Non-Color'
        target=n.new('ShaderNodeTexImage');target.image=image;n.active=target
        l.new(emit.outputs[0] if role=='Base' else bs.outputs[0],output.inputs['Surface'])
        bpy.ops.object.bake(type='EMIT' if role=='Base' else 'NORMAL',margin=0,use_clear=True)
        image.filepath_raw=str(OUT/(image.name+'.png'));image.file_format='PNG';image.save();baked[role]=image.filepath_raw
    reviewed=ROOT/'artifacts/environment/cliff-projection-v1/CliffProjection.blend'
    assert hashlib.sha256(reviewed.read_bytes()).hexdigest()=='564670c7eb80b31732e249cfbefa9c768533137032abcf7813b71d5bcdf2d821'
    bpy.ops.wm.open_mainfile(filepath=str(reviewed),use_scripts=False,load_ui=False)
    mat=bpy.data.materials.new('CliffEroded_Source');mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n.get('Principled BSDF');bs.inputs['Roughness'].default_value=.82
    geo=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=.25;l.new(geo.outputs['Position'],scale.inputs[0])
    tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(baked['Base']);tex.projection='BOX';tex.projection_blend=.25;l.new(scale.outputs[0],tex.inputs['Vector'])
    tint=n.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(1.16*.63,.63,.795*.63,1);l.new(tex.outputs['Color'],tint.inputs[1]);l.new(tint.outputs[0],bs.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.5;bump.inputs['Distance'].default_value=.015;l.new(tex.outputs['Color'],bump.inputs['Height']);l.new(bump.outputs['Normal'],bs.inputs['Normal'])
    for o in bpy.data.objects:
        if o.type=='MESH':o.data.materials[0]=mat
    scene=bpy.context.scene;scene.render.threads=8;scene.cycles.samples=16
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'CliffEroded.blend'))
    report=dict(result='ERODED_SOURCE_PREPARED',source_cycle=2,tile_m=4,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),mode='built-in image generation followed by Blender MCP texture baking',normal_convention='OpenGL tangent +Y; flip green on Unreal import',normal_provenance='Approximate luminance-derived bump, strength0.5 distance0.015m on4m plane; not scanned relief',geometry_source=str(reviewed.relative_to(ROOT)),files={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in OUT.iterdir() if f.is_file()})
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');return report

def render(view):
    assert view in ['beach','ledge']
    poses={'beach':((0,100,3),(110,235,20)),'ledge':((105,170,8),(160,215,24))}
    scene=bpy.context.scene;pos,target=poses[view];scene.camera.location=pos;scene.camera.rotation_euler=(Vector(target)-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    out=ROOT/'gates/cliff-projection/source-eroded-v2';out.mkdir(exist_ok=True,parents=True);path=out/(view+'.png');assert not path.exists()
    scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
    return dict(result='ERODED_SOURCE_RENDERED',view=view,path=str(path))
