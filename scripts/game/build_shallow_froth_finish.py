"""Thin bubble-rim shoreline froth using the existing procedural project mask."""
import unreal as U
E=U.MaterialEditingLibrary

def foam(mat,S):
    nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Broken shallow shoreline froth']
    S.require(len(nodes)==1,'Exact saved froth expression');return nodes[0]

def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'Single current water owner')
    mi=U.load_asset(p['source']);mat=mi.get_editor_property('parent');S.require(mat.get_path_name()==p['parent'],'Current foam parent')
    node=foam(mat,S);code=node.get_editor_property('code')
    S.require('float flecks=Texture2DSampleGrad' in code and code.endswith('return band*flecks*breaks*patches*0.38;'),'Current rounded-hole froth')
    return dict(parent=mat.get_path_name(),code=code,scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)})

def code(original,cfg):
    # Retain the exact deterministic field implementation and native inputs.
    prefix=original[:original.index('float surge=')]
    return prefix+f'''
float surge=.5+.5*sin(T*.72+field.n(P.xy/310)*4);
float band=smoothstep(0,3,D.x)*(1-smoothstep(7+surge*6,{cfg['depth_width_cm']}+surge*6,D.x));
float2 uv=P.xy/{cfg['tile_cm']}.0+float2(T*.003,T*.0018);
float2 dx=ddx(uv),dy=ddy(uv);float e={cfg['rim_cm']}/{cfg['tile_cm']}.0;
float centre=Texture2DSampleGrad(Froth,FrothSampler,uv,dx,dy).r;
float nearHole=min(min(Texture2DSampleGrad(Froth,FrothSampler,uv+float2(e,0),dx,dy).r,Texture2DSampleGrad(Froth,FrothSampler,uv-float2(e,0),dx,dy).r),min(Texture2DSampleGrad(Froth,FrothSampler,uv+float2(0,e),dx,dy).r,Texture2DSampleGrad(Froth,FrothSampler,uv-float2(0,e),dx,dy).r));
float rim=centre*(1-nearHole);
float footprint=max(length(dx),length(dy))*1024;
rim=lerp(rim,.12,smoothstep(1.5,4,footprint));
float breaks=smoothstep({cfg.get('break_low',.28)},{cfg.get('break_high',.72)},field.n(P.xy/95+T*.035));
float patches=smoothstep({cfg.get('patch_low',.28)},{cfg.get('patch_high',.62)},field.n(P.xy/18+float2(T*.05,T*.02)));
return band*rim*breaks*patches*{cfg['strength']};'''

def refine(p,S,F):
    S.require(p.get('refinement')=={'readable_thin_rims':True},'Declared froth visibility refinement')
    source=U.load_asset(p['parent']);mat=U.load_asset(p['destination']+'/M_ShallowWater');node=foam(mat,S)
    before=node.get_editor_property('code');S.require('float rim=centre*(1-nearHole);' in before,'Existing rim preview')
    after=code(foam(source,S).get_editor_property('code'),p['settings']);node.set_editor_property('code',after)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile refined thin froth')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined froth parent')
    return dict(before=before,code=after,compile_errors=list(errors))

def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh froth copy')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Copy selected water parent')
    node=foam(mat,S);candidate=code(before['code'],p['settings']);node.set_editor_property('code',candidate)
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile bubble-rim froth: '+str(errors))
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save isolated froth parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['source'],dest+'/MI_ShallowWater');S.require(mi,'Copy current water instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    after={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}
    S.require(after==before['scalars'],'Exact current water scalars');S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save froth instance')
    stats=E.get_statistics(mat)
    return dict(before=before,code=candidate,compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']})
