"""Physical-scale natural stone, authored and compiled through Unreal MCP."""
from pathlib import Path
import json
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary


def main(p,S,F):
    dest=p['destination'];cfg=p['surface'];folder=ROOT/cfg['source']
    proof=S.read(folder/'provenance.json');textures={};reports=[]
    for filename,row in proof['files'].items():
        path=folder/filename;S.require(S.sha(path)==row['sha256'],'Pinned natural rock texture')
        role={'Diffuse':'Base','nor_dx':'Normal','arm':'ARM'}[row['role']]
        if p.get('texture_source'):
            t=U.load_asset(p['texture_source']+'/T_Limestone_'+role);S.require(t is not None,'Inspected saved texture');textures[role]=t;continue
        name='T_Limestone_'+role;S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/'+name),'Fresh texture')
        task=U.AssetImportTask();task.filename=str(path);task.destination_path=dest;task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);S.require(len(task.imported_object_paths)==1,'One imported texture')
        t=U.load_asset(task.imported_object_paths[0]);t.set_editor_property('srgb',role=='Base');t.set_editor_property('flip_green_channel',False)
        t.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_MASKS)
        t.set_virtual_texture_streaming(False)
        U.SystemLibrary.execute_console_command(U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(),'Editor.AsyncTextureCompilationFinishAll')
        S.require(U.EditorAssetLibrary.save_loaded_asset(t,False),'Save source texture');textures[role]=t
        reports.append(dict(texture=t.get_path_name(),size=[t.blueprint_get_size_x(),t.blueprint_get_size_y()],srgb=t.get_editor_property('srgb')))
    S.require(not U.EditorAssetLibrary.does_asset_exist(dest+'/M_CliffFront'),'Fresh material')
    mat=U.AssetToolsHelpers.get_asset_tools().create_asset('M_CliffFront',dest,U.Material,U.MaterialFactoryNew());S.require(mat,'Create material')
    mat.set_editor_property('tangent_space_normal',False)
    g=F.module('_limestone_graph','build_forest_floor_materials.py').Graph(mat)
    pos=g.node('WorldPosition');normal=g.node('VertexNormalWS');tile=cfg['tile_cm']
    weights=g.custom('Projection weights','float3 w=pow(abs(N),4);return w/max(dot(w,1),.0001);',dict(N=normal),3)
    uv=[g.custom('Physical rock '+axis,code,dict(P=pos,N=normal),2) for axis,code in [
        ('X',f'return float2(P.y*sign(N.x),-P.z)/{tile}+float2(.17,.41);'),
        ('Y',f'return float2(-P.x*sign(N.y),-P.z)/{tile}+float2(.61,.23);'),
        ('Z',f'return P.xy/{tile}+float2(.39,.83);')]]
    # Triangular stochastic offsets keep physical texel density but remove the
    # repeating square lattice. The same offsets/weights drive colour and relief.
    samples={}
    layout='''
float2 q=float2(UV.x-UV.y*.57735027,UV.y*1.15470054);
float2 cell=floor(q),f=frac(q);float2 a,b,c;float3 w;
if(f.x+f.y<1){a=cell;b=cell+float2(1,0);c=cell+float2(0,1);w=float3(1-f.x-f.y,f.x,f.y);}
else{a=cell+1;b=cell+float2(0,1);c=cell+float2(1,0);w=float3(f.x+f.y-1,1-f.x,1-f.y);}
'''
    for role in ['Base','Normal']:
        samples[role]=[]
        for coord in uv:
            triweights=g.custom('Stochastic triangle weights',layout+'w=pow(max(w,0),4);return w/max(dot(w,1),.0001);',dict(UV=coord),3)
            tri=[]
            for corner in ['a','b','c']:
                offset=g.custom('Natural rock tile offset',layout+'float2 h=frac(sin(float2(dot('+corner+',float2(127.1,311.7)),dot('+corner+',float2(269.5,183.3))))*43758.5453);return UV+h*7;',dict(UV=coord),2)
                texture=g.node('TextureObject',texture=textures[role],sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL)
                dx=g.custom('Continuous mapping derivative X','return ddx(UV);',dict(UV=coord),2)
                dy=g.custom('Continuous mapping derivative Y','return ddy(UV);',dict(UV=coord),2)
                code='return Texture2DSampleGrad(T,TSampler,UV,DX,DY).rgb;' if role=='Base' else 'float2 xy=Texture2DSampleGrad(T,TSampler,UV,DX,DY).rg*2-1;return float3(xy,sqrt(saturate(1-dot(xy,xy))));'
                n=g.custom('Correct filtering across stochastic tile boundaries',code,dict(T=texture,UV=offset,DX=dx,DY=dy),3);tri.append(n)
            n=g.custom('Nonperiodic '+role,'return A.rgb*W.x+B.rgb*W.y+C.rgb*W.z;',dict(A=tri[0],B=tri[1],C=tri[2],W=triweights),3)
            samples[role].append(n)
    def blend(role):return g.custom('Blend '+role,'return X.rgb*W.x+Y.rgb*W.y+Z.rgb*W.z;',dict(X=samples[role][0],Y=samples[role][1],Z=samples[role][2],W=weights),3)
    colour=blend('Base')
    tint_code=("float lum=dot(C,float3(.2126,.7152,.0722));return saturate(lum*float3(1.07,1.025,.93)*"+str(cfg['albedo_gain'])+");") if cfg.get('sedimentary') else f"float lum=dot(C,float3(.2126,.7152,.0722));float variation=.94+.06*sin(P.x/1370+sin(P.z/830))+.04*sin(P.y/710+P.z/1190);return saturate(lerp(C,lum.xxx,.18)*float3(1.02,1.015,.98)*{cfg['albedo_gain']}*variation);"
    colour=g.custom('Restrained limestone colour variation',tint_code,dict(C=colour,P=pos),3)
    g.out(colour,'BASE_COLOR')
    eye=g.node('CameraPositionWS')
    mapped=g.custom('Geometric normal plus fine rock relief',f'''float3 gn=normalize(N);
float3 d=float3(0,X.x*sign(N.x),-X.y)*W.x+float3(-Y.x*sign(N.y),0,-Y.y)*W.y+float3(Z.x,Z.y,0)*W.z;
d-=gn*dot(d,gn);float strength={cfg['normal_strength']}*lerp(1,.3,smoothstep(1000,5000,distance(P,Eye)));return normalize(gn+d*strength);''',dict(P=pos,Eye=eye,N=normal,W=weights,X=samples['Normal'][0],Y=samples['Normal'][1],Z=samples['Normal'][2]),3)
    g.out(mapped,'NORMAL');rough=g.node('Constant',r=.83);g.out(rough,'ROUGHNESS')
    spec=g.node('Constant',r=.25);g.out(spec,'SPECULAR')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile failed: '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save material')
    mi=U.AssetToolsHelpers.get_asset_tools().create_asset('MI_CliffFront',dest,U.MaterialInstanceConstant,U.MaterialInstanceConstantFactoryNew());S.require(mi,'Create instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save instance')
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),textures=reports,compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_vertex_shader_instructions','num_pixel_shader_instructions','num_samplers']},geometry_unchanged=True,whole_world_lighting_unchanged=True,profile=cfg)
