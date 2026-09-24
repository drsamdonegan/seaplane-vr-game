"""Weather existing scanned timber while retaining every material texture and UV."""
import unreal as U
E=U.MaterialEditingLibrary

def inspect(p,S,F):
    result={}
    for source in p['mapping']:
        mi=U.load_asset(source);mat=mi.get_editor_property('parent');c=E.get_material_instance_vector_parameter_value(mi,'PierTint')
        result[source]=dict(parent=mat.get_path_name(),tint=[c.r,c.g,c.b,c.a],textures={str(n):E.get_material_instance_texture_parameter_value(mi,n).get_path_name() for n in E.get_texture_parameter_names(mi)},outputs={str(prop):dict(node=E.get_material_property_input_node(mat,prop).get_path_name(),pin=E.get_material_property_input_node_output_name(mat,prop)) for prop in [U.MaterialProperty.MP_BASE_COLOR,U.MaterialProperty.MP_ROUGHNESS,U.MaterialProperty.MP_NORMAL]})
    S.require(len({r['parent'] for r in result.values()})==2,'Existing boards and projected parents');return result

NOISE='''struct Field {float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);} float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}}; Field field;'''

def colour_code(cfg):
    return NOISE+f'''
float exposure=field.n(P.xy/{cfg['weather_scale_cm']}.0)*.65+field.n(P.xy/43.0)*.35;
float gain=clamp(1+(V.r-1)*({cfg['board_variation']}-1),.65,1.3);
float3 timber=C*gain;float grey=dot(timber,float3(.2126,.7152,.0722));
float3 dry=lerp(timber,grey*float3(1.05,1.03,.97),{cfg['bleach_strength']}*smoothstep(.18,.8,exposure));
float wet=1-smoothstep(-25,{cfg['wet_height_cm']},P.z);
return dry*(1-wet*{cfg['wet_darkening']});'''

def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh timber material destination')
    parents={};results=[]
    for source,r in before.items():
        old=r['parent']
        if old not in parents:
            name=old.rsplit('/',1)[1].split('.')[0];mat=U.EditorAssetLibrary.duplicate_asset(old,dest+'/'+name);S.require(mat,'Copy current timber parent');parents[old]=mat
            g=F.module('_pier_weather_graph','build_forest_floor_materials.py').Graph(mat)
            original=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);pin=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_BASE_COLOR)
            pos=g.node('WorldPosition');vertex=g.node('VertexColor');weather=g.custom('Salt-weathered timber colour',colour_code(p['settings']),dict(C=original,P=pos,V=vertex),3);g.link(original,weather,'C',pin);g.out(weather,'BASE_COLOR')
            errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile weathered timber');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save timber parent');results.append(dict(parent=mat.get_path_name(),compile_errors=list(errors),code=colour_code(p['settings'])))
        mi=U.EditorAssetLibrary.duplicate_asset(source,dest+'/'+p['mapping'][source]);S.require(mi,'Copy original timber instance');E.set_material_instance_parent(mi,parents[old]);E.set_material_instance_vector_parameter_value(mi,'PierTint',U.LinearColor(*p['settings']['tint'],1));E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save weathered timber instance')
    return dict(before=before,parents=results)

def refine(p,S,F):
    parents=set()
    for name in p['mapping'].values():
        mi=U.load_asset(p['destination']+'/'+name);mat=mi.get_editor_property('parent')
        if mat.get_path_name() not in parents:
            nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Salt-weathered timber colour'];S.require(len(nodes)==1,'Existing weathering node');nodes[0].set_editor_property('code',colour_code(p['settings']));errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile refined timber');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined timber parent');parents.add(mat.get_path_name())
        E.set_material_instance_vector_parameter_value(mi,'PierTint',U.LinearColor(*p['settings']['tint'],1));E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save refined tint')
    return dict(settings=p['settings'],parents=sorted(parents))
