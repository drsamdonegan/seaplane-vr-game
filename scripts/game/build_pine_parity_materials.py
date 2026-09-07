"""Draft source-aware Unreal materials; native execution remains disabled in the profile.

Prepare the unassigned mask texture and inspect expression pins through Unreal MCP before
enabling this builder. Host syntax/source checks do not establish native compilation.
"""
from pathlib import Path
import json
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
E=U.MaterialEditingLibrary

def require(value,message):
    if not value: raise RuntimeError(message)

def source_nodes(material):
    observation=json.loads((ROOT/'gates/canopy-parity/source-audit-2.json').read_text(encoding='utf-8'))['sources'][0]
    graph=observation['graphs']['material/'+material]
    return {node['name']:node for node in graph['nodes']}

def default(nodes,node,input_name):
    return next(v['default'] for v in nodes[node]['inputs'] if v['name']==input_name)

def specular(nodes,node):
    ior=default(nodes,node,'IOR');level=default(nodes,node,'Specular IOR Level')
    return ((ior-1)/(ior+1))**2*2*level/.08

class Graph:
    def __init__(self,profile,role):
        self.role=role;self.nodes=[]
        name='M_PineParity_'+role;path=profile['destination']+'/'+name
        require(not U.EditorAssetLibrary.does_asset_exist(path),'Inspect existing material before retry')
        self.mat=U.AssetToolsHelpers.get_asset_tools().create_asset(name,profile['destination'],U.Material,U.MaterialFactoryNew())
        require(self.mat,'Material creation failed')
        leaf=role=='Leaves'
        for key,value in {'two_sided':leaf,'tangent_space_normal':True,'blend_mode':U.BlendMode.BLEND_MASKED if leaf else U.BlendMode.BLEND_OPAQUE,'shading_model':U.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE if leaf else U.MaterialShadingModel.MSM_DEFAULT_LIT,'opacity_mask_clip_value':.33,'used_with_instanced_static_meshes':True}.items():self.mat.set_editor_property(key,value)
    def node(self,cls,name,**props):
        n=E.create_material_expression(self.mat,cls,-1600+(len(self.nodes)%7)*220,(len(self.nodes)//7)*210)
        require(n,'Node creation failed');n.set_editor_property('desc','PineParity:'+name)
        for k,v in props.items():n.set_editor_property(k,v)
        self.nodes.append(n);return n
    def link(self,a,output,b,pin):
        names=list(E.get_material_expression_input_names(b))
        require((names.count(pin)==1) if pin else len(names)==1,'Missing/ambiguous material pin '+pin+': '+str(names))
        require(E.connect_material_expressions(a,output,b,pin),'Material connection failed: '+pin)
    def output(self,node,pin,prop):require(E.connect_material_property(node,pin,getattr(U.MaterialProperty,'MP_'+prop)),'Material output failed: '+prop)
    def scalar(self,value,name):return self.node(U.MaterialExpressionConstant,name,r=value)
    def custom(self,name,code,inputs,width):
        n=self.node(U.MaterialExpressionCustom,name,code=code,output_type=getattr(U.CustomMaterialOutputType,'CMOT_FLOAT'+str(width)),description=name)
        entries=[]
        for key in inputs:
            entry=U.CustomInput();entry.set_editor_property('input_name',U.Name(key));entries.append(entry)
        n.set_editor_property('inputs',entries)
        for key,value in inputs.items():self.link(value,'',n,key)
        return n
    def texture(self,texture_role,kind,uv,mask=None):
        path=mask if mask and kind=='Mask' else '/Game/SeaplaneVR/Environment/PineCanopy_V1/T_Pine_'+texture_role+'_'+kind
        tex=U.load_asset(path);require(isinstance(tex,U.Texture2D),'Inspected texture missing: '+path)
        wanted_srgb=kind in ['Base','Mask'];require(tex.get_editor_property('srgb')==wanted_srgb,'Texture encoding differs')
        if kind=='Normal':require(tex.get_editor_property('flip_green_channel'),'OpenGL normal needs imported green flip')
        n=self.node(U.MaterialExpressionTextureSample,texture_role+kind,texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if kind=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR if wanted_srgb else U.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        self.link(uv,'',n,'UVs');return n
    def product(self,a,pin_a,b,pin_b,name):
        n=self.node(U.MaterialExpressionMultiply,name);self.link(a,pin_a,n,'A');self.link(b,pin_b,n,'B');return n
    def finish(self):
        errors=E.recompile_material(self.mat);require(errors is not None and not list(errors),'Pine material compile failed: '+str(errors))
        require(U.EditorAssetLibrary.save_loaded_asset(self.mat,False),'Explicit material save failed')
        return {'path':self.mat.get_path_name(),'nodes':len(self.nodes),'compile_errors':list(errors)}

# Mathematical box-weight partition from Blender's Apache-2.0 Cycles image-box implementation.
# https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/svm/image.h
BOX_WEIGHTS='''float3 a=abs(N); a/=max(a.x+a.y+a.z,0.000001);
float k=(1.0+B)*0.5;
if(a.x>k*(a.x+max(a.y,a.z))) return float3(1,0,0);
if(a.y>k*(a.y+max(a.x,a.z))) return float3(0,1,0);
if(a.z>k*(a.z+max(a.x,a.y))) return float3(0,0,1);
float h=(1.0-B)*0.5;
if(a.z<(1.0-k)*(a.x+a.y)){float t=saturate((a.x/(a.x+a.y)-h)/B);return float3(t,1-t,0);}
if(a.x<(1.0-k)*(a.y+a.z)){float t=saturate((a.y/(a.y+a.z)-h)/B);return float3(0,t,1-t);}
if(a.y<(1.0-k)*(a.x+a.z)){float t=saturate((a.x/(a.x+a.z)-h)/B);return float3(t,0,1-t);}
return ((2.0-k)*a+(k-1.0))/(2.0*k-1.0);'''

def build(profile,manifest,mask_path,role):
    require(profile.get('native_material_builder_enabled') is True,
            'Draft builder is disabled pending a coordinated Unreal MCP preparation step')
    require(profile['phase']=='PREPARE_UNASSIGNED_NATIVE_MATERIALS'
            and profile['native_production_rollout_authorized_by_this_profile'] is False,
            'This builder may prepare unassigned materials only')
    source_roles={'Bark':'pine_tree_01_bark','Dead':'pine_tree_01_dead_branches','Leaves':'pine_tree_01_twig','Trunk':'pine_tree_01_trunk_b'}
    require(role in source_roles,'One explicit material role per MCP operation')
    results={}
    for role,source_role in [(role,source_roles[role])]:
        g=Graph(profile,role);sn=source_nodes(source_role)
        uv=g.node(U.MaterialExpressionTextureCoordinate,'UV0',coordinate_index=0)
        if role=='Bark':
            scale=default(sn,'Mapping','Scale')
            uv=g.custom('Source bark UV scale',f'return float2(UV.x*{scale[0]:.12g},1.0-(1.0-UV.y)*{scale[1]:.12g});',{'UV':uv},2)
        texture_role='Bark' if role in ['Bark','Dead'] else role
        samples={kind:g.texture(texture_role,kind,uv) for kind in ['Base','Normal','Rough']}
        base_spec=g.scalar(specular(sn,'Principled BSDF'),'Source IOR reflectivity')
        if role!='Trunk':
            for kind,pin,prop in [('Base','RGB','BASE_COLOR'),('Normal','RGB','NORMAL'),('Rough','R','ROUGHNESS')]:g.output(samples[kind],pin,prop)
            g.output(base_spec,'','SPECULAR')
        if role=='Leaves':
            alpha=g.texture('Leaves','Alpha',uv);g.output(alpha,'R','OPACITY_MASK')
            mask=g.texture('Leaves','Mask',uv,mask_path)
            amount=sn['Math']['inputs'][1]['default']
            amount*=default(sn,'Mix Shader','Factor')
            masked=g.product(samples['Base'],'RGB',mask,'R','Source leaf transmission mask')
            weighted=g.product(masked,'',g.scalar(amount,'Source translucent closure weight'),'','Source transmission colour')
            g.output(weighted,'','SUBSURFACE_COLOR')
        if role=='Trunk':
            pos=g.node(U.MaterialExpressionPreSkinnedPosition,'Mesh local position')
            normal=g.node(U.MaterialExpressionPreSkinnedNormal,'Mesh local normal')
            sc=profile['prototype_scale_xyz'];mapping=default(sn,'Mapping.001','Scale');z=manifest['ground_z_m']
            pos=g.custom('Prepared Blender object coordinates',f'return (P*float3({1/(100*sc[0]):.12g},{-1/(100*sc[1]):.12g},{1/(100*sc[2]):.12g})+float3(0,0,{z:.12g}))*float3({mapping[0]:.12g},{mapping[1]:.12g},{mapping[2]:.12g});',{'P':pos},3)
            normal=g.custom('Prepared Blender object normal','return N*float3(1,-1,1);',{'N':normal},3)
            pi=g.node(U.MaterialExpressionVertexInterpolator,'Interpolate source coordinates');g.link(pos,'',pi,'')
            ni=g.node(U.MaterialExpressionVertexInterpolator,'Interpolate source normal');g.link(normal,'',ni,'')
            weights=g.custom('Source box blend partition',BOX_WEIGHTS,{'N':ni,'B':g.scalar(.3330000042915344,'Source box blend')},3)
            formulas=['return float2(N.x<0?1.0-P.y:P.y,1.0-P.z);','return float2(N.y>0?1.0-P.x:P.x,1.0-P.z);','return float2(N.z>0?1.0-P.y:P.y,1.0-P.x);']
            projections=[g.custom('Source box UV '+str(i),code,{'P':pi,'N':ni},2) for i,code in enumerate(formulas)]
            factor_uv=g.node(U.MaterialExpressionTextureCoordinate,'Transferred trunk blend UV1',coordinate_index=1)
            factor=g.node(U.MaterialExpressionComponentMask,'Linear trunk blend factor',r=True,g=False,b=False,a=False)
            g.link(factor_uv,'',factor,'')
            for kind,pin,prop in [('Base','RGB','BASE_COLOR'),('Normal','RGB','NORMAL'),('Rough','R','ROUGHNESS')]:
                textures=[g.texture('Bark',kind,coords) for coords in projections]
                values={}
                for index,texture in enumerate(textures):
                    # Custom inputs take the explicitly selected sample output.
                    extract=g.node(U.MaterialExpressionComponentMask,kind+' projection '+str(index),r=True,g=kind!='Rough',b=kind!='Rough',a=False)
                    g.link(texture,'RGB' if kind!='Rough' else 'R',extract,'');values['T'+str(index)]=extract
                values['W']=weights
                blended=g.custom('Source box '+kind,'return T0*W.x+T1*W.y+T2*W.z;',values,1 if kind=='Rough' else 3)
                mix=g.node(U.MaterialExpressionLinearInterpolate,'Trunk '+kind+' material blend')
                g.link(samples[kind],pin,mix,'A');g.link(blended,'',mix,'B');g.link(factor,'',mix,'Alpha')
                if kind=='Normal':
                    norm=g.node(U.MaterialExpressionNormalize,'Normalize mixed tangent normal');g.link(mix,'',norm,'');mix=norm
                g.output(mix,'',prop)
            mix=g.node(U.MaterialExpressionLinearInterpolate,'Trunk source reflectivity blend')
            g.link(base_spec,'',mix,'A');g.link(g.scalar(specular(sn,'Principled BSDF.001'),'Bark IOR reflectivity'),'',mix,'B');g.link(factor,'',mix,'Alpha');g.output(mix,'','SPECULAR')
        results[role]=g.finish()
    return results
