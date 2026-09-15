"""Local submerged limestone/sediment blend on qualified ShoreCap_V2 + ShoreDepth_V1.

Four unbound material assets are prepared before the nested terrain preview. The
unchanged dry graphs feed a shared, world-aligned mineral bed below the water.
Only six material slots on two actors change; restore these before depth OLD.
"""
from pathlib import Path
import copy,gzip,json,os,re,traceback

HERE=Path(__file__).parent
STATE='_island02_shore_transition_v1'
DEST='/Game/SeaplaneVR/Islands/Island02/ShoreTransition_V1'
SOURCE={
 'Limestone':'/Game/SeaplaneVR/Islands/Island02/Surface_V8/MI_Island02_Limestone.MI_Island02_Limestone',
 'Sediment':'/Game/SeaplaneVR/Islands/Island02/ShoreDetail_V1/MI_ShoreSand.MI_ShoreSand',
}
PROPS=('BASE_COLOR','NORMAL','ROUGHNESS','SPECULAR')
MASK='''struct Field {
float h(float2 p){return frac(sin(dot(p,float2(127.1,311.7)))*43758.5453);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Field field;
float2 w=P.xy-float2(234000,312000);
float2 local=float2(.8*w.x-.6*w.y,.6*w.x+.8*w.y);
float2 delta=local-float2(0,16116);
float angle=atan2(delta.y,delta.x)*57.2957795131;
float area=smoothstep(-7.5,-3,angle)*(1-smoothstep(25.5,29.5,angle))*(1-smoothstep(7000,8000,length(delta)));
float noise=field.n(local/245)*.7+field.n(local/71)*.3;
float d=-P.z;
float upper=smoothstep(25+noise*30,105+noise*25,d);
float lower=1-smoothstep(260+noise*50,480+noise*80,d);
return area*upper*lower;
'''

def main(N,mode,run_id):
    if mode.startswith(('MOTION_','COST_')):
        import runpy
        return runpy.run_path(str(HERE/'review.py'))['main'](N,mode,run_id)
    assert not getattr(N.U,'_island02_shore_transition_review_v1',{}).get('active')
    assert mode in ('INSPECT','BUILD','PARTIAL','REPAIR_SAMPLERS','APPLY','CHECK','RESTORE','HIDE','SHOW')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');R=N.module('probe_production_water')
    V=N.module('make_navigation_scene');out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def eq(a,b,label):V.C.equal(a,b,label)
    def params(mi):return {kind:{str(n):R.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')}
    def targets():
        actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();rows=[]
        for suffix in ('03','04'):
            a=next(a for a in actors if a.get_actor_label()=='Island02_SM_Island02_Sector_'+suffix)
            c=a.static_mesh_component
            for slot,kind in ((0,'Limestone'),(1,'Sediment'),(3,'Sediment')):
                rows.append(dict(actor=a.get_path_name(),component=c.get_path_name(),slot=slot,kind=kind,old=SOURCE[kind]))
        return rows
    def candidate(kind):return DEST+'/MI_'+kind+'.MI_'+kind
    def expected(world,rows):
        answer=copy.deepcopy(world)
        for row in rows:
            c=answer['actors'][row['actor']]['components'][row['component']]
            for key in ('materials','override_materials'):
                assert c[key][row['slot']]==row['old'];c[key][row['slot']]=candidate(row['kind'])
        return answer
    def graph_subset(original,mat):
        before_sig,before=W.graph_proof(N,original);after_sig,after=W.graph_proof(N,mat)
        def clean(g,path):return json.loads(json.dumps(g).replace(path,'MATERIAL'))
        a=clean(before,original.get_path_name());b=clean(after,mat.get_path_name())
        eq(a['settings'],b['settings'],'Copied material settings')
        nodes={x['node']:x for x in b['nodes']}
        for row in a['nodes']:eq(row,nodes[row['node']],'Original graph node remains exact '+row['node'])
        for key,value in a['outputs'].items():
            if key not in ['MP_'+p for p in PROPS]:eq(value,b['outputs'][key],'Unchanged output '+key)
        return dict(before=before_sig,after=after_sig,original_nodes=len(a['nodes']),added_nodes=len(b['nodes'])-len(a['nodes'])),after
    def verify():
        proof=json.loads((HERE/'prepared.json').read_text())
        for path,digest in proof['packages'].items():assert N.sha(N.ROOT/path)==digest,path
        for kind,row in proof['materials'].items():
            oldmi=U.load_asset(SOURCE[kind]);mi=U.load_asset(candidate(kind));mat=mi.get_editor_property('parent')
            facts,unused=graph_subset(oldmi.get_editor_property('parent'),mat)
            eq(facts,row['graph'],'Prepared exact graph');eq(params(mi),params(oldmi),'Preserved instance parameters')
        return proof
    try:
        world=N.clean_world(False);assert N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')=='a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e'
        if mode in ('PARTIAL','REPAIR_SAMPLERS'):
            N.clean_world(False);assert not getattr(U,'_island02_shore_cap_v2',None)
            dirty=[p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
            assert dirty==[DEST+'/M_Sediment'],dirty
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid()
            eq(observe(),s['world'],'Inspected world remains exact after failed unbound compilation')
            now=N.packages();assert all(now.get(k)==v for k,v in s['packages'].items())
            partial={};materials={}
            for kind,path in SOURCE.items():
                oldmi=U.load_asset(path);old=oldmi.get_editor_property('parent');mat=U.load_asset(DEST+'/M_'+kind);assert mat
                facts,graph=graph_subset(old,mat);N.write(out/(kind+'-before-graph.json'),graph)
                names={n.get_name() for n in E.get_material_expressions(old)}
                added=[n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_name() not in names]
                assert len(added)==4
                partial[kind]=dict(graph=facts,samplers={n.get_name():str(n.get_editor_property('sampler_source')) for n in added})
                if mode=='REPAIR_SAMPLERS':
                    assert s.get('partial_inspected') and s['partial_inspected']['packages']==now
                    eq(partial[kind],s['partial_inspected']['materials'][kind],'Exact inspected failed candidate')
                    for node in added:node.set_editor_property('sampler_source',U.SamplerSourceMode.SSM_FROM_TEXTURE_ASSET)
                    facts,graph=graph_subset(old,mat);N.write(out/(kind+'-after-graph.json'),graph)
                    errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
                    assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
                    mi=U.load_asset(candidate(kind))
                    if mi is None:
                        mi=U.EditorAssetLibrary.duplicate_asset(path,DEST+'/MI_'+kind);assert mi
                        E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
                    assert mi.get_editor_property('parent')==mat;eq(params(mi),params(oldmi),'Exact instance parameters')
                    assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
                    materials[kind]=dict(graph=facts,compile_errors=list(errors),pixel_instructions=int(E.get_statistics(mat).get_editor_property('num_pixel_shader_instructions')),samplers=int(E.get_statistics(mat).get_editor_property('num_samplers')))
            if mode=='PARTIAL':
                s['partial_inspected']=dict(packages=now,materials=partial)
                r.update(result='SHORE_TRANSITION_PARTIAL_INSPECTED',materials=partial,dirty_content=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
            else:
                after=N.packages();assert all(after.get(k)==v for k,v in s['packages'].items())
                added=sorted(set(after)-set(s['packages']));assert len(added)==4 and all(x.startswith(DEST.removeprefix('/Game/')+'/') for x in added)
                N.write(HERE/'prepared.json',dict(materials=materials,packages={'unreal/SeaplaneVR/Content/'+x:after[x] for x in added},retained=False,mask=MASK))
                r['verification']=verify();s['prepared_packages']=after;r.update(result='SHORE_TRANSITION_PREPARED_UNBOUND',new_packages=added,sampler_repair='Added gravel samples reuse existing texture sampler states')
                N.clean_world()
            eq(observe(),s['world'],'Unbound material operation preserves exact world')
        elif mode in ('INSPECT','BUILD'):
            N.clean_world();assert not getattr(U,'_island02_shore_cap_v2',None)
            if mode=='INSPECT':
                assert not getattr(U,STATE,None);rows=targets();facts={}
                for row in rows:assert U.load_object(None,row['component']).get_material(row['slot']).get_path_name()==row['old']
                for kind,path in SOURCE.items():
                    mi=U.load_asset(path);parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent)
                    N.write(out/(kind+'-source-graph.json'),graph)
                    facts[kind]=dict(parent=parent.get_path_name(),signature=signature,parameters=params(mi),tangent_space_normal=bool(parent.get_editor_property('tangent_space_normal')))
                s=dict(pid=os.getpid(),world=observe(),packages=N.packages(),rows=rows,facts=facts)
                setattr(U,STATE,s);N.write(out/'inspected-materials.json',facts)
                r.update(result='SHORE_TRANSITION_INSPECTED',bindings=len(rows),selection=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()],destination_assets=list(U.EditorAssetLibrary.list_assets(DEST,True,False)))
            else:
                s=getattr(U,STATE,None);assert s and s['pid']==os.getpid()
                eq(observe(),s['world'],'Exact inspected world before material preparation');assert N.packages()==s['packages']
                assert not U.EditorAssetLibrary.list_assets(DEST,True,False) and not (HERE/'prepared.json').exists()
                materials={}
                for kind,path in SOURCE.items():
                    oldmi=U.load_asset(path);old=oldmi.get_editor_property('parent')
                    mat=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),DEST+'/M_'+kind);assert mat
                    G=N.module('build_forest_floor_materials').Graph(mat)
                    oldouts={p:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+p)),str(E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+p)))) for p in PROPS}
                    assert all(v[0] is not None for v in oldouts.values())
                    pos=G.node('WorldPosition');normal=G.node('VertexNormalWS')
                    mask=G.custom('Local submerged rock sediment transition',MASK,dict(P=pos),1)
                    uv=G.custom('Shared mineral bed physical mapping','return P.xy/300;',dict(P=pos),2)
                    uv2=G.custom('Shared mineral bed rotated mapping','return float2(-P.y,P.x)/300+float2(.37,.71);',dict(P=pos),2)
                    mix=G.custom('Shared mineral bed broad variation','return smoothstep(-.7,.7,sin(P.x/420+sin(P.y/710))*cos(P.y/570));',dict(P=pos),1)
                    samples={}
                    for role in ('Base','Normal'):
                        tex=U.load_asset('/Game/SeaplaneVR/Environment/BeachDetail_V1/T_Gravel_'+role);assert tex
                        pair=[]
                        for coord in (uv,uv2):
                            n=G.node('TextureSample',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_COLOR,sampler_source=U.SamplerSourceMode.SSM_FROM_TEXTURE_ASSET)
                            G.link(coord,n,'UVs');pair.append(n)
                        samples[role]=pair
                    colour=G.lerp(*samples['Base'],mix,'RGB','RGB')
                    colour=G.custom('Shared mineral bed submerged irradiance','return C*.38*exp(-max(-P.z,0)/float3(280,850,1250));',dict(C=colour,P=pos),3)
                    mapped=G.custom('Shared mineral bed world normal','float3 t=normalize(lerp(A,float3(B.y,-B.x,B.z),Mix));float3 gn=normalize(N);float3 tx=normalize(abs(gn.z)+abs(gn.x)>.001 ? float3(gn.z,0,-gn.x) : float3(1,0,0));float3 ty=cross(gn,tx);return normalize(tx*t.x*.5+ty*t.y*.5+gn*max(t.z,.2));',dict(A=samples['Normal'][0],B=samples['Normal'][1],Mix=mix,N=normal),3)
                    if mat.get_editor_property('tangent_space_normal'):
                        converted=G.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_TANGENT)
                        G.link(mapped,converted,'');mapped=converted
                    layer={'BASE_COLOR':colour,'NORMAL':mapped,'ROUGHNESS':G.node('Constant',r=.78),'SPECULAR':G.node('Constant',r=.03)}
                    for prop in PROPS:
                        original,pin=oldouts[prop]
                        if prop=='NORMAL':
                            blended=G.custom('Preserve dry normal and blend submerged mineral','if(M<=0) return A; return normalize(lerp(A,B,M));',dict(A=original,B=layer[prop],M=mask),3)
                        else:blended=G.lerp(original,layer[prop],mask,pin)
                        G.out(blended,prop)
                    facts,graph=graph_subset(old,mat);N.write(out/(kind+'-candidate-graph.json'),graph)
                    errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
                    assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
                    mi=U.EditorAssetLibrary.duplicate_asset(path,DEST+'/MI_'+kind);assert mi
                    E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);eq(params(mi),params(oldmi),'Copied instance parameters')
                    assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
                    materials[kind]=dict(graph=facts,compile_errors=list(errors),pixel_instructions=int(E.get_statistics(mat).get_editor_property('num_pixel_shader_instructions')),samplers=int(E.get_statistics(mat).get_editor_property('num_samplers')))
                after=N.packages();assert all(after.get(k)==v for k,v in s['packages'].items())
                added=sorted(set(after)-set(s['packages']));assert len(added)==4 and all(x.startswith(DEST.removeprefix('/Game/')+'/') for x in added)
                packages={'unreal/SeaplaneVR/Content/'+x:after[x] for x in added}
                N.write(HERE/'prepared.json',dict(materials=materials,packages=packages,retained=False,mask=MASK))
                r['verification']=verify();N.clean_world();eq(observe(),s['world'],'Preparation leaves exact world')
                s['prepared_packages']=after;r.update(result='SHORE_TRANSITION_PREPARED_UNBOUND',new_packages=added)
        else:
            s=getattr(U,STATE,None);parent=getattr(U,'_island02_shore_cap_v2',None)
            assert s and parent and s['pid']==parent['pid']==os.getpid();assert N.packages()==parent['packages']
            verify()
            if mode=='APPLY':
                assert not s.get('after');eq(observe(),parent['depth_preview_after'],'Exact matching depth preview before transition')
                s['before']=observe()
                try:
                    with U.ScopedEditorTransaction('Preview local underwater rock sediment transition'):
                        for row in s['rows']:
                            c=U.load_object(None,row['component']);c.modify();c.set_material(row['slot'],U.load_asset(candidate(row['kind'])))
                    eq(observe(),expected(s['before'],s['rows']),'Only six declared bindings change')
                    r.update(result='SHORE_TRANSITION_APPLIED_UNSAVED',bindings=6,restore_required=True)
                finally:s['after']=observe()
            elif mode in ('HIDE','SHOW'):
                sea=U.load_object(None,W.recipe()['component']);cp=sea.get_path_name();actor=cp.rsplit('.',1)[0]
                if mode=='HIDE':
                    eq(observe(),s['after'],'Owned transition before hiding water');assert sea.get_editor_property('visible')
                    sea.set_visibility(False,False);want=copy.deepcopy(s['after']);row=want['actors'][actor]['components'][cp];row['visible']=False;row['observable_render_eligible']=False
                    s['hidden']=observe();eq(s['hidden'],want,'Only water visibility changes');r.update(result='SHORE_TRANSITION_WATER_HIDDEN')
                else:
                    eq(observe(),s['hidden'],'Owned hidden-water transition');sea.set_visibility(True,False)
                    eq(observe(),s['after'],'Water visibility restored');s.pop('hidden');r.update(result='SHORE_TRANSITION_WATER_SHOWN')
            elif mode=='RESTORE':
                eq(observe(),s['after'],'Owned transition before restoring six bindings')
                for row in s['rows']:U.load_object(None,row['component']).set_material(row['slot'],U.load_asset(row['old']))
                eq(observe(),s['before'],'Exact depth preview restored');s.pop('after');r.update(result='SHORE_TRANSITION_RESTORED_TO_DEPTH_PREVIEW')
            else:
                eq(observe(),s['after'],'Owned transition exact');eq(observe(),expected(s['before'],s['rows']),'Only six material bindings')
                r.update(result='SHORE_TRANSITION_CHECK_PASS',all_other_world_fields_exact=True,all_packages_exact=True,geometry_unchanged=True,restore_required=True)
            assert N.packages()==parent['packages']
        (out/'world.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode()))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r.update(error=traceback.format_exc());N.write(out/'result.json',r);raise
