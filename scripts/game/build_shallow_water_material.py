"""Native depth and clarity revision; existing wave displacement and motion remain."""
import unreal as U
E=U.MaterialEditingLibrary

def refine_foam(p,S):
    mat=U.load_asset(p['destination']+'/M_ShallowWater');nodes=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Broken shallow shoreline froth'];S.require(len(nodes)==1,'Inspected shoreline foam expression')
    n=nodes[0];before=n.get_editor_property('code');f=p['surface_finish'];r=p['foam_refinement']
    old=f'float flecks=smoothstep(.4,.69,field.n(P.xy/{f["foam_grain_cm"]}+float2(T*.13,T*.07)));'
    S.require(old in before,'Original foam noise before refinement')
    new=f'float flecks=smoothstep({r["threshold_low"]},{r["threshold_high"]},field.n(P.xy/{r["grain_cm"]}+float2(T*.13,T*.07)));float footprint=max(fwidth(P.x),fwidth(P.y))/{r["grain_cm"]};flecks=lerp(flecks,.12,smoothstep(.35,1.5,footprint));'
    code=before.replace(old,new).replace(f'return band*flecks*breaks*{f["foam_strength"]};',f'return band*flecks*breaks*{r["strength"]};')
    S.require(code!=before,'Specific foam refinement');n.set_editor_property('code',code);errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Refined foam compile');S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined foam parent')
    return dict(before=before,after=code,compile_errors=list(errors),refinement=r)

def main(p,S,F):
    dest=p['destination'];S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh water material destination')
    source=U.load_asset(p['input_material']);parent=source.get_editor_property('parent');S.require(parent.get_path_name()==p.get('input_parent','/Game/SeaplaneVR/Environment/Finish_V1/M_Water_Depth.M_Water_Depth'),'Inspected water source parent')
    mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),dest+'/M_ShallowWater');S.require(mat,'Duplicate inspected water graph')
    wpo=E.get_material_property_input_node(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET)
    old_normal=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
    g=F.module('_clear_water_graph','build_forest_floor_materials.py').Graph(mat)
    pos=g.node('WorldPosition');eye=g.node('CameraPositionWS');scene=g.node('SceneDepth');pixel=g.node('PixelDepth')
    depth=g.custom('Vertical depth and underwater ray length','float delta=max(Scene-Pixel,0);float ray=delta*distance(Eye,P)/max(Pixel,1);float vertical=delta*abs(Eye.z-P.z)/max(Pixel,1);return float2(clamp(vertical,0,100000),clamp(ray,0,100000));',dict(Scene=scene,Pixel=pixel,Eye=eye,P=pos),2)
    cfg=p['surface']
    colours={key:g.node('Constant3Vector',constant=U.LinearColor(*cfg[key],1)) for key in ['clear_colour','teal_colour','deep_colour']}
    shore=','.join(str(v) for v in cfg['shore_depth_cm']);deep=','.join(str(v) for v in cfg['deep_depth_cm'])
    colour=g.custom('Depth colour with underwater path absorption',f'float shore=smoothstep({shore},D.x);float deep=smoothstep({deep},D.x);float path=1-exp(-D.y/{cfg["optical_colour_distance_cm"]});float3 local=lerp(lerp(Clear,Teal,shore),Deep,deep);return lerp(local,Deep,path);',dict(D=depth,Clear=colours['clear_colour'],Teal=colours['teal_colour'],Deep=colours['deep_colour']),3)
    fresnel=g.node('Fresnel',exponent=5,base_reflect_fraction=.0204)
    opacity=g.custom('Clear shallow transmission with restrained grazing opacity',f'float absorption=1-exp(-D.y/{cfg["absorption_distance_cm"]});float opacity={cfg["minimum_opacity"]}+{cfg["absorption_opacity_gain"]}*absorption;opacity=lerp(opacity,min(opacity+{cfg["grazing_opacity_gain"]},{cfg["maximum_opacity"]}),F);return saturate(opacity)*smoothstep(0,{cfg["shore_fade_cm"]},D.x);',dict(D=depth,F=fresnel),1)
    g.out(colour,'BASE_COLOR');g.out(opacity,'OPACITY')
    if p.get('surface_finish'):
        f=p['surface_finish'];time=g.node('Time')
        foam_code='''struct Field {
float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Field field;
float surge=.5+.5*sin(T*RATE+field.n(P.xy/310)*4);
float band=smoothstep(0,4,D.x)*(1-smoothstep(10+surge*8,WIDTH+surge*8,D.x));
float flecks=smoothstep(.4,.69,field.n(P.xy/GRAIN+float2(T*.13,T*.07)));
float breaks=smoothstep(.24,.68,field.n(P.xy/95+T*.035));
return band*flecks*breaks*STRENGTH;'''.replace('RATE',str(f['foam_rate'])).replace('WIDTH',str(f['foam_depth_cm'])).replace('GRAIN',str(f['foam_grain_cm'])).replace('STRENGTH',str(f['foam_strength']))
        foam=g.custom('Broken shallow shoreline froth',foam_code,dict(P=pos,D=depth,T=time),1)
        foam_colour=g.node('Constant3Vector',constant=U.LinearColor(*f['foam_colour'],1));g.out(g.lerp(colour,foam_colour,foam),'BASE_COLOR')
        alpha=g.custom('Surface foam coverage','return max(A,F*.9);',dict(A=opacity,F=foam),1);g.out(alpha,'OPACITY')
        normal=g.custom('Sheltered small surface ripples',f'return normalize(float3(N.xy*{f["normal_strength"]}*(1-.7*F),N.z));',dict(N=old_normal,F=foam),3);g.out(normal,'NORMAL')
        rough=g.custom('Water and foam roughness',f'return lerp({f["roughness"]},.65,F);',dict(F=foam),1);g.out(rough,'ROUGHNESS')
        mat.set_editor_property('refraction_method',U.RefractionMode.RM_PIXEL_NORMAL_OFFSET);mat.set_editor_property('translucency_pass',U.MaterialTranslucencyPass.MTP_BEFORE_DOF)
        refract=g.custom('Restrained ripple refraction',f'return 1+{f["refraction_offset"]}*(1-F)*smoothstep(8,100,D.x);',dict(F=foam,D=depth),1);g.out(refract,'REFRACTION')
    S.require(E.get_material_property_input_node(mat,U.MaterialProperty.MP_WORLD_POSITION_OFFSET)==wpo,'Existing physical displacement output unchanged')
    if not p.get('surface_finish'):S.require(E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)==old_normal,'Existing animated normal output unchanged')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile clear-water material: '+str(errors));S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Explicit water parent save')
    mi=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),dest+'/MI_ShallowWater');S.require(mi,'Duplicate existing water instance');E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Explicit water instance save')
    if p.get('foam_refined'):refine_foam(p,S)
    stats=E.get_statistics(mat)
    return dict(material=mi.get_path_name(),compile_errors=list(errors),surface=cfg,surface_finish=p.get('surface_finish'),unchanged_displacement_output=wpo.get_name(),source_normal_output=old_normal.get_name(),statistics={key:int(stats.get_editor_property(key)) for key in ['num_pixel_shader_instructions','num_samplers']},scope='Depth/path colour and opacity. Optional sheltered ripple, broken shallow foam and modest native pixel-normal refraction. Water-provider/MPC displacement and gameplay physics preserved.')
