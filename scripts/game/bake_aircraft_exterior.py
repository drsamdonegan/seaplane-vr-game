"""Blender MCP: bake a shared painted exterior atlas from centimetre-space shaders."""
from pathlib import Path
import hashlib,json,os,time
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/aircraft_exterior.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')

def graph(mat,part,p):
    mat.use_nodes=True;n=mat.node_tree.nodes;l=mat.node_tree.links;n.clear()
    def node(kind,name):
        q=n.new(kind);q.name=name;return q
    def bind(value,socket):
        if isinstance(value,(int,float,tuple,list)):socket.default_value=value
        else:l.new(value,socket)
    def math(op,*values):
        q=node('ShaderNodeMath',op);q.operation=op
        for i,v in enumerate(values):bind(v,q.inputs[i])
        return q.outputs[0]
    def distance(axis,period,offset=0):return math('PINGPONG',math('ADD',axis,offset),period/2)
    def mask(d,width):return math('MAXIMUM',0,math('SUBTRACT',1,math('DIVIDE',d,width)))
    geo=node('ShaderNodeNewGeometry','RootCentimetres');split=node('ShaderNodeSeparateXYZ','Coordinates');l.new(geo.outputs['Position'],split.inputs[0]);x,y,z=split.outputs
    if part in ['Hull','Nacelle']:
        radius=60 if part=='Hull' else 32;center=15 if part=='Hull' else 210
        angle=math('ARCTAN2',math('DIVIDE',math('SUBTRACT',z,center),70 if part=='Hull' else 32),math('DIVIDE',y,radius))
        a=x;b=math('MULTIPLY',angle,radius);pa=65 if part=='Hull' else 40;pb=radius*np.pi/(4 if part=='Hull' else 3)
    elif part in ['Fin','Rudder']:
        a=z;b=x;pa=42;pb=55
    else:a=y;b=x;pa=70 if part=='Wing' else 50;pb=85 if part=='Wing' else 55
    da=distance(a,pa,11);db=distance(b,pb,17)
    seam=mask(math('MINIMUM',da,db),p['panel_seam_width_cm'])
    # Flush fastener rows offset from each panel seam; relief stays below 0.4 mm.
    r1=math('SQRT',math('ADD',math('MULTIPLY',distance(a,pa,9),distance(a,pa,9)),math('MULTIPLY',distance(b,7),distance(b,7))))
    r2=math('SQRT',math('ADD',math('MULTIPLY',distance(b,pb,15),distance(b,pb,15)),math('MULTIPLY',distance(a,7),distance(a,7))))
    rivet=mask(math('MINIMUM',r1,r2),p['fastener_radius_cm'])
    noise=node('ShaderNodeTexNoise','Broad paint variation');l.new(geo.outputs['Position'],noise.inputs['Vector']);noise.inputs['Scale'].default_value=.008;noise.inputs['Detail'].default_value=2
    fine=node('ShaderNodeTexNoise','Small paint variation');l.new(geo.outputs['Position'],fine.inputs['Vector']);fine.inputs['Scale'].default_value=.5;fine.inputs['Detail'].default_value=2
    factor=math('MULTIPLY',math('ADD',.92,math('MULTIPLY',noise.outputs['Fac'],.16)),math('SUBTRACT',1,math('ADD',math('MULTIPLY',seam,.38),math('MULTIPLY',rivet,.13))))
    color=node('ShaderNodeVectorMath','Paint colour');color.operation='SCALE';color.inputs[0].default_value=p['paint_linear_rgb'];l.new(factor,color.inputs['Scale'])
    rough=math('ADD',p['paint_roughness'],math('ADD',math('MULTIPLY',math('SUBTRACT',noise.outputs['Fac'],.5),p['paint_roughness_variation']),math('MULTIPLY',math('SUBTRACT',fine.outputs['Fac'],.5),.04)))
    height=math('ADD',math('MULTIPLY',seam,-p['panel_groove_depth_cm']),math('MULTIPLY',rivet,p['small_fastener_relief_cm']))
    bump=node('ShaderNodeBump','Panel relief');bump.inputs['Strength'].default_value=1;bump.inputs['Distance'].default_value=1;l.new(height,bump.inputs['Height'])
    bsdf=node('ShaderNodeBsdfPrincipled','Paint');l.new(color.outputs[0],bsdf.inputs['Base Color']);l.new(rough,bsdf.inputs['Roughness']);bsdf.inputs['Metallic'].default_value=p['paint_metallic'];l.new(bump.outputs['Normal'],bsdf.inputs['Normal'])
    output=node('ShaderNodeOutputMaterial','Output');l.new(bsdf.outputs[0],output.inputs['Surface'])
    packed=node('ShaderNodeCombineXYZ','ORM');packed.inputs['X'].default_value=1;l.new(rough,packed.inputs['Y']);packed.inputs['Z'].default_value=p['paint_metallic']
    emit=node('ShaderNodeEmission','BakeEmission');target=node('ShaderNodeTexImage','BakeTarget');n.active=target
    return dict(mat=mat,output=output,bsdf=bsdf,emit=emit,target=target,Base=color.outputs[0],ORM=packed.outputs[0])

def main():
    p=json.loads(PROFILE.read_text());out=ROOT/p['source_directory'];uv=json.loads((out/'uv-manifest.json').read_text())
    assert p['stage']=='UV_SOURCE_SAVED' and Path(bpy.data.filepath).resolve()==(out/'S21_ExteriorFinish.blend').resolve() and not bpy.data.is_dirty
    assert all(sha(out/k)==v for k,v in uv['files'].items())
    # Keep the checked UV-only blend as independent source evidence.
    saved_uv=ROOT/'gates/aircraft-exterior/source-1/S21_ExteriorUV.blend';assert not saved_uv.exists();saved_uv.write_bytes((out/'S21_ExteriorFinish.blend').read_bytes())
    scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=4;scene.render.threads_mode='FIXED';scene.render.threads=12
    scene.render.bake.margin=p['bake_margin_pixels'];scene.render.bake.use_clear=True;scene.render.bake.use_selected_to_active=False;scene.render.bake.normal_space='TANGENT';scene.render.bake.normal_r='POS_X';scene.render.bake.normal_g='POS_Y';scene.render.bake.normal_b='POS_Z'
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.view_settings.exposure=0;scene.view_settings.gamma=1
    proxy=bpy.data.objects['ExteriorBakeProxy'];proxy.hide_render=False
    hidden={o.name:o.hide_render for o in scene.objects if o!=proxy}
    for o in scene.objects:
        o.select_set(False)
        if o!=proxy:o.hide_render=True
    proxy.select_set(True);bpy.context.view_layer.objects.active=proxy
    graphs=[graph(bpy.data.materials['ExteriorPaint_'+part],part,p) for part in p['parts']]
    reports=[]
    for kind in ['Base','ORM','Normal']:
        file=out/('T_S21_Exterior_'+kind+'.png');assert not file.exists()
        image=bpy.data.images.new('T_S21_Exterior_'+kind,width=p['atlas_size'],height=p['atlas_size'],alpha=False,float_buffer=False)
        image.colorspace_settings.name='sRGB' if kind=='Base' else 'Non-Color'
        for g in graphs:
            g['target'].image=image;g['mat'].node_tree.nodes.active=g['target'];links=g['mat'].node_tree.links
            if kind=='Normal':links.new(g['bsdf'].outputs[0],g['output'].inputs['Surface'])
            else:links.new(g[kind],g['emit'].inputs['Color']);links.new(g['emit'].outputs[0],g['output'].inputs['Surface'])
        start=time.monotonic();bpy.ops.object.bake(type='NORMAL' if kind=='Normal' else 'EMIT')
        image.filepath_raw=str(file);image.file_format='PNG';image.save()
        reports.append(dict(kind=kind,sha256=sha(file),size=list(image.size),seconds=time.monotonic()-start,colour_space=image.colorspace_settings.name))
        write(out/'bake-progress.json',reports)
    for g in graphs:g['mat'].node_tree.links.new(g['bsdf'].outputs[0],g['output'].inputs['Surface'])
    for name,value in hidden.items():bpy.data.objects[name].hide_render=value
    proxy.hide_render=True
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'S21_ExteriorFinish.blend'))
    bpy.ops.wm.open_mainfile(filepath=str(out/'S21_ExteriorFinish.blend'),use_scripts=False,load_ui=False)
    assert not bpy.data.is_dirty and sha(ROOT/p['source_blend'])==p['source_sha256']
    report=dict(result='AIRCRAFT_EXTERIOR_BAKED',pid=os.getpid(),textures=reports,normal_convention='OpenGL tangent +Y; Unreal import flips green',uv_source_sha256=sha(saved_uv),unreal_appearance_accepted=False)
    write(out/'bake-manifest.json',report);p['stage']='BAKED';write(PROFILE,p);return report
