"""Inspect the saved lagoon surface before refining the visible wave scale."""
import unreal as U
E=U.MaterialEditingLibrary


def inspect(p,S,F):
    S.require(len(p['targets'])==1 and p['targets'][0]['component']==p['component'],'One current lagoon surface')
    mi=U.load_asset(p['input_material']);mat=mi.get_editor_property('parent')
    S.require(mat.get_path_name()==p['parent'],'Current saved water parent')
    reader=F.module('_wavelets_graph_read','probe_production_water.py')
    reader.NODE_PROPERTIES['MaterialExpressionCustom']=('description','code')
    reader.OUTPUTS+=('MP_EMISSIVE_COLOR','MP_REFRACTION')
    errors=[];graph=reader.graph(U,mat,errors)
    S.require(not errors,'Native exposed water graph inspection: '+str(errors))
    values={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}
    vectors={str(n):reader.encode(E.get_material_instance_vector_parameter_value(mi,n)) for n in E.get_vector_parameter_names(mi)}
    return dict(graph=graph,scalars=values,vectors=vectors)


def wave_code(cfg):
    code='''struct Waves {
float2 gradient(float2 P,float T,float2 d,float wavelength,float slope,float speed,float offset){
 float k=6.28318530718/wavelength;float2 across=float2(-d.y,d.x);
 float warp=dot(P,across)*k*.19+T*.13+offset;
 float phase=dot(P,d)*k-T*speed*k+.55*sin(warp)+offset;
 float footprint=length(float2(ddx(phase),ddy(phase)));
 float filter=1-smoothstep(.8,2.8,footprint);
 return (d+across*.1045*cos(warp))*cos(phase)*slope*filter;
}
};Waves waves;
float2 gradient=float2(0,0);
'''
    if cfg.get('irregular_packets'):
        code='''struct Waves {
float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float3 noise(float2 p){
 float2 i=floor(p),f=frac(p),u=f*f*(3-2*f),du=6*f*(1-f);
 float a=h(i),b=h(i+float2(1,0)),c=h(i+float2(0,1)),d=h(i+1);
 return float3(lerp(lerp(a,b,u.x),lerp(c,d,u.x),u.y),du.x*lerp(b-a,d-c,u.y),du.y*lerp(c-a,d-b,u.x));
}
float2 gradient(float2 P,float T,float2 d,float wavelength,float slope,float speed,float offset){
 float k=6.28318530718/wavelength;
 float3 warp=noise(P/(wavelength*1.25)+float2(offset*3.7,offset*8.1)+T*.008);
 float phase=dot(P,d)*k-T*speed*k+3.2*(warp.x-.5)+offset;
 float packet=.25+.75*noise(P/(wavelength*3.6)+float2(offset*8.9,offset*5.1)+T*.011).x;
 float footprint=length(float2(ddx(phase),ddy(phase)));
 float filter=1-smoothstep(.8,2.8,footprint);
 return (d+warp.yz*(3.2/(6.28318530718*1.25)))*cos(phase)*slope*packet*filter;
}
};Waves waves;
float2 gradient=float2(0,0);
'''
    for w in cfg['waves']:
        d='float2('+','.join(str(x) for x in w['direction'])+')'
        code+=f"gradient+=waves.gradient(P.xy,T,{d},{w['wavelength_cm']},{w['slope']},{w['speed_cm_s']},{w['phase']});\n"
    code+=f"float shallow=smoothstep({cfg['shallow_fade_cm'][0]},{cfg['shallow_fade_cm'][1]},D.x);\n"
    code+=f"return normalize(float3(N.xy/max(N.z,.1)*{cfg['existing_slope_gain']}+gradient*shallow*(1-saturate(F)),1));"
    return code


def refine(p,S,F):
    mat=U.load_asset(p['destination']+'/M_ShallowWater')
    n=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
    S.require(isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Crossing sheltered wavelets','Current wavelet comparison')
    before=n.get_editor_property('code');S.require(before==wave_code(p['refinement']['previous_settings']),'Exact first wavelet preview')
    n.set_editor_property('code',wave_code(p['settings']))
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile irregular wave packets')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save refined wavelet parent')
    return dict(before=before,after=wave_code(p['settings']),compile_errors=list(errors))


def main(p,S,F):
    before=inspect(p,S,F);dest=p['destination']
    S.require(before['graph']['settings']['tangent_space_normal'] is True,'Inspected tangent-space normal on the unrotated lagoon plane')
    S.require(not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh wavelet destination')
    mat=U.EditorAssetLibrary.duplicate_asset(p['parent'],dest+'/M_ShallowWater');S.require(mat,'Copy the saved lagoon material')
    properties=['BASE_COLOR','NORMAL','OPACITY','ROUGHNESS','SPECULAR','EMISSIVE_COLOR','REFRACTION','WORLD_POSITION_OFFSET']
    outputs={k:E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k)) for k in properties}
    normal=outputs['NORMAL'];S.require(isinstance(normal,U.MaterialExpressionCustom) and normal.get_editor_property('description')=='Sheltered ripple patches','Inspected saved normal output')
    nodes=list(E.get_material_expressions(mat))
    depth=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Vertical depth and underwater ray length']
    foam=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and n.get_editor_property('description')=='Broken shallow shoreline froth']
    S.require(len(foam)==1,'One inspected froth expression')
    # A retained optical graph also has a depth expression. Follow the live
    # froth input instead of selecting an arbitrary duplicate by description.
    depth=[n for n in E.get_inputs_for_material_expression(mat,foam[0]) if n in depth]
    S.require(len(depth)==1,'One active froth depth input')
    g=F.module('_wavelet_graph','build_forest_floor_materials.py').Graph(mat)
    code=wave_code(p['settings'])
    n=g.custom('Crossing sheltered wavelets',code,dict(N=normal,P=g.node('WorldPosition'),T=g.node('Time'),D=depth[0],F=foam[0]),3);g.out(n,'NORMAL')
    errors=E.recompile_material(mat);S.require(errors is not None and not list(errors),'Compile wavelet normals: '+str(errors))
    S.require(all(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+k))==v for k,v in outputs.items() if k!='NORMAL'),'Optical colours, transmission, foam, reflection weight and physical displacement output links preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mat,False),'Save the new parent explicitly')
    mi=U.EditorAssetLibrary.duplicate_asset(p['input_material'],dest+'/MI_ShallowWater');S.require(mi,'Copy the saved lagoon instance')
    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
    scalars={str(n):float(E.get_material_instance_scalar_parameter_value(mi,n)) for n in E.get_scalar_parameter_names(mi)}
    S.require(scalars==before['scalars'],'Current material parameter values preserved')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mi,False),'Save the wavelet instance explicitly')
    stats=E.get_statistics(mat)
    return dict(code=code,settings=p['settings'],compile_errors=list(errors),statistics={k:int(stats.get_editor_property(k)) for k in ['num_pixel_shader_instructions','num_samplers']},scope='Filtered analytic normal waves only; current depth colours, absorption, marine dressing, froth and water-provider displacement remain intact. Native visual and moving review required.')


def recover(B,run_id,profile):
    """Discard only the unchanged, unbound clone from the failed first build."""
    import json,gzip,os
    from pathlib import Path
    S,F=B.S,B.F;p=S.read(profile)
    S.require(run_id=='wavelets1-recover-build-1' and p['stage']=='INSPECTED','Only the first failed wavelet build')
    failed=S.read(Path(p['native_evidence_storage_root'])/'wavelets1-build-1/result.json')
    S.require(failed['result']=='FAIL' and failed['pid']==os.getpid() and failed['error']=='Inspected active depth and froth expressions','Known interrupted duplicate before graph edits')
    base=B.ROOT/p['baseline'];baseline=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()));before=B.verify(p,baseline)
    pins=S.read(base/'result.json')['packages'];packages=B.A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'Saved scene preserved')
    path=p['destination']+'/M_ShallowWater';assets=list(U.EditorAssetLibrary.list_assets(p['destination'],True,False))
    S.require(assets==[path+'.M_ShallowWater'],'Only the newly created unbound parent')
    dirty=B.O.dirty_package_names(U);S.require(set(dirty)<={path},'Only the owned parent may be dirty')
    S.require(not U.EditorAssetLibrary.find_package_referencers_for_asset(path,False),'No scene or instance refers to the failed clone')
    reader=F.module('_wavelet_recovery_graph','probe_production_water.py');reader.NODE_PROPERTIES['MaterialExpressionCustom']=('description','code');reader.OUTPUTS+=('MP_EMISSIVE_COLOR','MP_REFRACTION')
    errors=[];source=reader.graph(U,U.load_asset(p['parent']),errors);copy=reader.graph(U,U.load_asset(path),errors)
    normalized=json.loads(json.dumps(copy).replace(path+'.M_ShallowWater',p['parent']))
    S.require(not errors and normalized==source,'Failed clone still exactly matches its saved source graph')
    out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Fresh recovery receipt');out.mkdir()
    F.write(out/'discarded-graph.json',copy)
    S.require(U.EditorAssetLibrary.delete_asset(path),'Discard only the failed unbound copy')
    S.require(not B.O.dirty_package_names(U) and B.A.packages()==pins,'Clean original packages after recovery')
    S.compare_world(B.verify(p,baseline),before,B.N.C)
    r=dict(result='UNBOUND_WAVELET_BUILD_RECOVERY_PASS',pid=os.getpid(),removed=path,scope='Exact unchanged clone from failed first build; source and scene preserved.')
    F.write(out/'result.json',r);return json.dumps(r)
