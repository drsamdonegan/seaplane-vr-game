"""Small travelling shore wavelets and light foam on the inspected lagoon material."""
import unreal as U
E=U.MaterialEditingLibrary


def inspect(p,S,F):
    return F.module('_shorewash_inspect','build_water_wavelets_finish.py').inspect(p,S,F)


def phase_code(c):
    return f'''float phase=D.x/{c['depth_period_cm']}+T/{c['period_seconds']}+{c.get('phase_warp',.065)}*sin(P.x/230+sin(P.y/310));
float shore=smoothstep(0,3,D.x)*(1-smoothstep({c['fade_depth_cm'][0]},{c['fade_depth_cm'][1]},D.x));
'''


def foam_code(c):
    return '''struct Field {
float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Field field;
''' + phase_code(c) + f'''
// Increasing time carries each crest towards decreasing depth, into the beach.
float d=abs(frac(phase+.5)-.5);
float aa=min(fwidth(phase),.12);
float crest=1-smoothstep({c.get('crest_inner',.045)},{c.get('crest_outer',.115)}+aa,d);
float trail=(1-smoothstep(.10,.30,frac(phase)))*.16;
float film=(1-smoothstep(4,16,D.x))*(.35+.65*crest)*{c.get('film_gain',.12)};
float2 uv=P.xy/128.0+float2(T*.003,T*.0018);
float2 dx=ddx(uv),dy=ddy(uv);float e=.2/128;
float centre=Texture2DSampleGrad(Froth,FrothSampler,uv,dx,dy).r;
float nearHole=min(min(Texture2DSampleGrad(Froth,FrothSampler,uv+float2(e,0),dx,dy).r,Texture2DSampleGrad(Froth,FrothSampler,uv-float2(e,0),dx,dy).r),min(Texture2DSampleGrad(Froth,FrothSampler,uv+float2(0,e),dx,dy).r,Texture2DSampleGrad(Froth,FrothSampler,uv-float2(0,e),dx,dy).r));
float bubbles=centre*(1-nearHole);
bubbles=lerp(bubbles,.12,smoothstep(1.5,4,max(length(dx),length(dy))*1024));
float breaks=smoothstep({c.get('break_low',.18)},{c.get('break_high',.64)},field.n(P.xy/145+float2(T*.018,T*.009)));
float lace=.30+.70*field.n(P.xy/14+float2(T*.032,T*.017));
return saturate(shore*((crest+trail)*breaks*lace*(.32+bubbles*.68)*{c['foam_gain']}+film));
'''


def normal_code(c):
    return phase_code(c)+f'''
// Reconstruct the local shore direction from screen derivatives of world position.
float2 x=ddx(P.xy),y=ddy(P.xy);float det=x.x*y.y-x.y*y.x;
float safeDet=abs(det)>1e-7?det:(det<0?-1e-7:1e-7);
float2 slope=float2(ddx(D.x)*y.y-ddy(D.x)*x.y,ddy(D.x)*x.x-ddx(D.x)*y.x)/safeDet;
float2 direction=slope/max(length(slope),.0001);
float filter=1-smoothstep(.15,.45,length(float2(ddx(phase),ddy(phase))));
float rolling=sin(phase*6.28318530718)*{c['shore_slope']}*shore*filter;
return normalize(float3(N.xy/max(N.z,.1)+direction*rolling*(1-saturate(F)),1));
'''


def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination']
    S.require(before['graph']['settings']['tangent_space_normal'] is True,'Unrotated tangent-space lagoon plane')
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh shore wash destination')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Duplicate saved lagoon parent')
    properties=['BASE_COLOR','NORMAL','OPACITY','ROUGHNESS','SPECULAR','EMISSIVE_COLOR','REFRACTION','WORLD_POSITION_OFFSET']
    outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in properties}
    normal=outputs['NORMAL'];S.require(isinstance(normal,U.MaterialExpressionCustom) and normal.get_editor_property('description')=='Crossing sheltered wavelets','Current sheltered wave output')
    foam=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Broken shallow shoreline froth']
    S.require(len(foam)==1,'One existing foam expression');foam=foam[0]
    depth=[n for n in E.get_inputs_for_material_expression(mat,foam) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Vertical depth and underwater ray length']
    S.require(len(depth)==1,'Inspected live contact depth')
    old=foam.get_editor_property('code');foam.set_editor_property('code',foam_code(p['settings']))
    g=F.module('_shorewash_graph','build_forest_floor_materials.py').Graph(mat)
    n=g.custom('Gentle waves arriving at the shore',normal_code(p['settings']),dict(N=normal,P=g.node('WorldPosition'),T=g.node('Time'),D=depth[0],F=foam),3);g.out(n,'NORMAL')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile shore wavelets: '+str(errors))
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==v for k,v in outputs.items() if k!='NORMAL'),'Preserve optics and physical displacement output links')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save shore wash parent')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],dest+'/MI_ShallowWater');S.require(mi,'Duplicate lagoon instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    S.require({str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}==before['scalars'],'Original scalar settings retained')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save shore wash instance')
    stats=E.get_statistics(mat)
    return dict(previous_foam=old,foam=foam_code(p['settings']),normal=normal_code(p['settings']),compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']},scope='Animated shading and foam move towards shallow depth; current physical displacement, water provider, optics and scene geometry preserved.')


def refine(p,S,F):
    mat=U.load_asset(p['destination']+'/M_ShallowWater');nodes=list(E.get_material_expressions(mat));previous=p['refinement']['previous_settings']
    receipt=p['refinement'].get('previous_codes_receipt')
    codes=S.read(__import__('pathlib').Path(receipt))['material'] if receipt else None
    for description,fn in [('Broken shallow shoreline froth',foam_code),('Gentle waves arriving at the shore',normal_code)]:
        found=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')==description]
        expected=codes['foam' if fn==foam_code else 'normal'] if codes else fn(previous)
        S.require(len(found)==1 and found[0].get_editor_property('code')==expected,'Exact inspected shore wash before refinement');found[0].set_editor_property('code',fn(p['settings']))
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile refined shore wash')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined parent')
    return dict(settings=p['settings'],compile_errors=list(errors))
