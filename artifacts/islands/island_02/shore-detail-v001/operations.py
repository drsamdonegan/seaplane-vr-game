"""Prepare a fresh island-only sand material and compare exact seventeen-slot previews."""
from pathlib import Path
import json,os,re,traceback,copy,gc
OUT=Path(__file__).parent;STATE='_island02_shore_detail_v1'

def run(N,mode,run_id):
    assert mode in ('BUILD','APPLY','CHECK','RESTORE','VIEW_CLOSE','INSPECT_PREVIEW','RECOVER_PREVIEW','TUNE','SLOPE','BEACH_MASK') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;E=U.MaterialEditingLibrary;q=json.loads((OUT/'config.json').read_text());dest=q['destination']
    target=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;target.mkdir(exist_ok=False)
    state=getattr(U,STATE,None);assert state and state['pid']==os.getpid()
    p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v030/runtime-config.json').read_text())
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    def observe():return O.observe(U,V)
    def same(actual,expected,label):V.C.equal(actual,expected,label)
    def components():
        return {c.get_path_name():c for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() for c in a.get_components_by_class(U.StaticMeshComponent)}
    def unchanged_packages():
        now=N.packages()
        for key,value in state['packages'].items():assert now.get(key)==value,('Protected package changed',key)
        assert all(k.startswith(dest.removeprefix('/Game/')+'/') for k in set(now)-set(state['packages']))
        return now
    def expected_preview():
        expected=copy.deepcopy(state['world'])
        for row in state['observation']['bindings']:
            component=expected['actors'][row['actor']]['components'][row['component']]
            for field in ('materials','override_materials'):
                assert component[field][row['slot']]==q['source_material']
                component[field][row['slot']]=state['candidate']
        return expected
    record=dict(mode=mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    try:
        assert N.sha(map_file)==q['expected_map_sha256']
        if mode=='INSPECT_PREVIEW':
            actual=observe();changes=[]
            def diff(a,b,path=()):
                if isinstance(a,dict) and isinstance(b,dict) and set(a)==set(b):
                    for key in a:diff(a[key],b[key],path+(key,))
                elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
                    for i,(x,y) in enumerate(zip(a,b)):diff(x,y,path+(i,))
                elif a!=b:changes.append(dict(path=list(path),actual=a,previous=b))
            diff(actual,state['world']);live=components()
            mat=U.load_asset(state['candidate']).get_editor_property('parent')
            graph=[dict(name=n.get_name(),kind=n.get_class().get_name(),input_names=[str(x) for x in E.get_material_expression_input_names(n)],inputs=[x.get_name() if x else None for x in E.get_inputs_for_material_expression(mat,n)]) for n in E.get_material_expressions(mat) if isinstance(n,(U.MaterialExpressionDesaturation,U.MaterialExpressionScalarParameter))]
            record.update(result='SHORE_PREVIEW_READ_ONLY',phase=state['phase'],changes=changes,graph=graph,bindings=[dict(row,actual=live[row['component']].get_material(row['slot']).get_path_name()) for row in state['observation']['bindings']])
            N.write(target/'result.json',record);return json.dumps(record)
        if mode=='VIEW_CLOSE':
            N.clean_world(False);p['review_cameras_local_m']={'shore_close':q['close_view']}
            record.update(N.capture_view(p,target,'shore_close'));N.write(target/'result.json',record);return json.dumps(record)
        if mode=='BUILD':
            assert state['phase']=='INSPECTED';N.clean_world();same(observe(),state['world'],'World before sand preparation')
            assert not U.EditorAssetLibrary.list_assets(dest,True,False)
            source=U.load_asset(q['source_material']);parent=source.get_editor_property('parent')
            assert parent.get_path_name()==state['observation']['parent']
            folder=N.ROOT/q['texture_source'];proof=json.loads((folder/'provenance.json').read_text());textures={};texture_reports=[]
            for filename,row in proof['files'].items():
                path=folder/filename;assert N.sha(path)==row['sha256'];role=row['role'];name='T_ShoreSand_'+role
                task=U.AssetImportTask();task.filename=str(path);task.destination_path=dest;task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1
                texture=U.load_asset(task.imported_object_paths[0]);assert isinstance(texture,U.Texture2D)
                texture.set_editor_property('srgb',role=='Base');texture.set_editor_property('flip_green_channel',False)
                texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_BC7 if role=='Base' else U.TextureCompressionSettings.TC_NORMALMAP if role=='Normal' else U.TextureCompressionSettings.TC_MASKS)
                texture.set_editor_property('max_texture_size',q['max_texture_size']);texture.set_virtual_texture_streaming(False)
                U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll')
                assert U.EditorAssetLibrary.save_loaded_asset(texture,False);textures[role]=texture
                texture_reports.append(dict(role=role,path=texture.get_path_name(),source_sha256=row['sha256'],max_texture_size=texture.get_editor_property('max_texture_size'),srgb=texture.get_editor_property('srgb'),flip_green=texture.get_editor_property('flip_green_channel')))
            mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),dest+'/M_ShoreSand');assert mat
            nodes=list(E.get_material_expressions(mat));params={str(n.get_editor_property('parameter_name')):n for n in nodes if isinstance(n,U.MaterialExpressionScalarParameter)}
            old_arm=[n for n in nodes if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture') and n.get_editor_property('texture').get_path_name()=='/Game/SeaplaneVR/Environment/BeachSurface_V1/T_CoastSand_ARM.T_CoastSand_ARM']
            assert len(old_arm)==1
            old_arm[0].set_editor_property('texture',textures['ARM'])
            def inputs(n):return list(E.get_inputs_for_material_expression(mat,n))
            wet_sub=[n for n in nodes if isinstance(n,U.MaterialExpressionSubtract) and params['CoastWetTop'] in inputs(n)];assert len(wet_sub)==1
            wet_div=[n for n in nodes if isinstance(n,U.MaterialExpressionDivide) and wet_sub[0] in inputs(n) and params['CoastWetFade'] in inputs(n)];assert len(wet_div)==1
            wet_sat=[n for n in nodes if isinstance(n,U.MaterialExpressionSaturate) and wet_div[0] in inputs(n)];assert len(wet_sat)==1
            pos=next(n for n in nodes if n.get_name()=='MaterialExpressionWorldPosition_0')
            G=N.module('build_forest_floor_materials').Graph(mat)
            code='''struct Noise {
float h(float2 p){float3 q=frac(float3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return frac((q.x+q.y)*q.z);}
float n(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
};Noise noise;
float variation=(noise.n(P.xy/350)*.75+noise.n(P.xy/65)*.25-.5)*VARIATION;
float edge=Top+variation;
return smoothstep(0,1,saturate((edge-P.z)/max(Fade,1)));
'''.replace('VARIATION',str(q['wet_edge_variation_cm']))
            wet=G.custom('Island02 gentle irregular wet sand edge',code,dict(P=pos,Top=params['CoastWetTop'],Fade=params['CoastWetFade']),1)
            G.link(wet,wet_sat[0],'')
            errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
            assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            mi=U.EditorAssetLibrary.duplicate_asset(source.get_path_name(),dest+'/MI_ShoreSand');assert mi
            E.set_material_instance_parent(mi,mat)
            for key,value in q['scalars'].items():
                E.set_material_instance_scalar_parameter_value(mi,key,value)
                assert abs(float(E.get_material_instance_scalar_parameter_value(mi,key))-value)<1e-5
            E.set_material_instance_vector_parameter_value(mi,'SandTint',U.LinearColor(*q['sand_tint'],1))
            for key,role in [('SandBase','Base'),('SandNrm','Normal')]:
                E.set_material_instance_texture_parameter_value(mi,key,textures[role]);assert E.get_material_instance_texture_parameter_value(mi,key)==textures[role]
            E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
            N.clean_world();same(observe(),state['world'],'New sand preparation preserves world');state['built_packages']=unchanged_packages();state['phase']='BUILT';state['candidate']=mi.get_path_name()
            record.update(result='SHORE_SAND_BUILT_UNBOUND',textures=texture_reports,material=mi.get_path_name(),compile_errors=list(errors),config_sha256=N.sha(OUT/'config.json'),wet_edge_shader=code)
        elif mode=='BEACH_MASK':
            import math
            assert state['phase']=='APPLIED';same(observe(),state['after'],'Owned preview before beach mask');assert unchanged_packages()==state['built_packages']
            assert not getattr(U,'_island02_shore_review_v1',{}).get('active')
            mat=U.load_asset(state['candidate']).get_editor_property('parent');nodes=list(E.get_material_expressions(mat));G=N.module('build_forest_floor_materials').Graph(mat)
            masks=[n for n in nodes if isinstance(n,U.MaterialExpressionCustom) and str(n.get_editor_property('description'))=='Fine sand only on gentle ground'];assert len(masks)==1;mask=masks[0]
            entries=list(mask.get_editor_property('inputs'));assert [str(x.get_editor_property('input_name')) for x in entries]==['N']
            extra=U.CustomInput();extra.set_editor_property('input_name',U.Name('P'));mask.set_editor_property('inputs',entries+[extra])
            pos=next(n for n in nodes if n.get_name()=='MaterialExpressionWorldPosition_0');G.link(pos,mask,'P')
            area=q['fine_sand_beach_area'];x,y=area['centre_local_m'];rx,ry=area['radii_m'];ox,oy,_=p['world_transform']['location_cm'];angle=math.radians(p['world_transform']['yaw_deg']);c,s=math.cos(angle),math.sin(angle)
            code=f'float2 d=P.xy-float2({ox},{oy});float2 local=float2(d.x*{c}+d.y*{s},-d.x*{s}+d.y*{c})*.01;float beach=1-smoothstep({area["fade_start"]},1,length((local-float2({x},{y}))/float2({rx},{ry})));return beach*smoothstep({q["fine_sand_slope_normal_z"][0]},{q["fine_sand_slope_normal_z"][1]},N.z);'
            mask.set_editor_property('code',code);errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
            assert U.EditorAssetLibrary.save_loaded_asset(mat,False);same(observe(),state['after'],'Beach mask preserves owned world');state['built_packages']=unchanged_packages()
            record.update(result='SHORE_SAND_BEACH_MASK_SAVED_UNSAVED_WORLD',config_sha256=N.sha(OUT/'config.json'),compile_errors=list(errors),code=code)
        elif mode=='SLOPE':
            assert state['phase']=='APPLIED';same(observe(),state['after'],'Owned preview before slope blend');assert unchanged_packages()==state['built_packages']
            mi=U.load_asset(state['candidate']);mat=mi.get_editor_property('parent');nodes=list(E.get_material_expressions(mat))
            assert not any(isinstance(n,U.MaterialExpressionCustom) and str(n.get_editor_property('description'))=='Fine sand only on gentle ground' for n in nodes)
            G=N.module('build_forest_floor_materials').Graph(mat);pos=next(n for n in nodes if n.get_name()=='MaterialExpressionWorldPosition_0')
            vertex=G.node('VertexNormalWS');mask=G.custom('Fine sand only on gentle ground','return smoothstep('+str(q['fine_sand_slope_normal_z'][0])+','+str(q['fine_sand_slope_normal_z'][1])+',N.z);',dict(N=vertex),1)
            uv=G.custom('Preserved coarse shore physical tile','return P.xy*'+str(state['observation']['scalars']['SandWorldScale'])+';',dict(P=pos),2)
            old={}
            for role,path in [('Base',state['observation']['textures']['SandBase']),('Normal',state['observation']['textures']['SandNrm']),('ARM','/Game/SeaplaneVR/Environment/BeachSurface_V1/T_CoastSand_ARM.T_CoastSand_ARM')]:
                tex=U.load_asset(path);assert tex
                old[role]=G.node('TextureSample',texture=tex,sampler_type=U.MaterialSamplerType.SAMPLERTYPE_COLOR if role=='Base' else U.MaterialSamplerType.SAMPLERTYPE_NORMAL if role=='Normal' else U.MaterialSamplerType.SAMPLERTYPE_MASKS);G.link(uv,old[role],'UVs')
            desat=next(n for n in nodes if isinstance(n,U.MaterialExpressionDesaturation));base_target=next(n for n in nodes if n.get_name()=='MaterialExpressionMultiply_1')
            assert list(E.get_inputs_for_material_expression(mat,base_target))[0]==desat
            multiplier=[state['observation']['scalars']['SandBrightness']/q['scalars']['SandBrightness']/v for v in q['sand_tint']]
            coarse=G.custom('Preserved coarse shore albedo scale','return Base.rgb*float3('+','.join(str(x) for x in multiplier)+');',dict(Base=old['Base']),3)
            blend=G.lerp(coarse,desat,mask);G.link(blend,base_target,'A')
            fine_normal=E.get_material_property_input_node(mat,U.MaterialProperty.MP_NORMAL)
            coarse_normal=G.custom('Preserved coarse shore normal relief','return normalize(lerp(float3(0,0,1),N.rgb,'+str(state['observation']['scalars']['CoastNormalStrength'])+'));',dict(N=old['Normal']),3)
            G.out(G.lerp(coarse_normal,fine_normal,mask),'NORMAL')
            fine_rough=E.get_material_property_input_node(mat,U.MaterialProperty.MP_ROUGHNESS)
            coarse_rough=G.custom('Coarse shore dry roughness','return ARM.g*'+str(state['observation']['scalars']['CoastDryRoughness'])+';',dict(ARM=old['ARM']),1)
            G.out(G.lerp(coarse_rough,fine_rough,mask),'ROUGHNESS')
            fine_ao=E.get_material_property_input_node(mat,U.MaterialProperty.MP_AMBIENT_OCCLUSION)
            ao=G.node('ComponentMask',r=True,g=False,b=False,a=False);G.link(old['ARM'],ao,'')
            fine_ao_pin=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_AMBIENT_OCCLUSION)
            G.out(G.lerp(ao,fine_ao,mask,bp=fine_ao_pin),'AMBIENT_OCCLUSION')
            errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
            assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            same(observe(),state['after'],'Slope material preserves owned world');state['built_packages']=unchanged_packages()
            record.update(result='SHORE_SAND_SLOPE_BLEND_SAVED_UNSAVED_WORLD',config_sha256=N.sha(OUT/'config.json'),compile_errors=list(errors),fine_sand_slope_normal_z=q['fine_sand_slope_normal_z'])
        elif mode=='TUNE':
            assert state['phase']=='APPLIED';same(observe(),state['after'],'Owned preview before sand colour tuning')
            assert unchanged_packages()==state['built_packages']
            mi=U.load_asset(state['candidate']);mat=mi.get_editor_property('parent')
            assert mat.get_path_name()==dest+'/M_ShoreSand.M_ShoreSand'
            nodes=list(E.get_material_expressions(mat));G=N.module('build_forest_floor_materials').Graph(mat)
            existing=[n for n in nodes if isinstance(n,U.MaterialExpressionScalarParameter) and str(n.get_editor_property('parameter_name'))=='SandDesaturation']
            base=[n for n in nodes if isinstance(n,U.MaterialExpressionTextureSampleParameter2D) and str(n.get_editor_property('parameter_name'))=='SandBase'];assert len(base)==1
            if not existing:
                desat=G.node('Desaturation');amount=G.node('ScalarParameter',parameter_name=U.Name('SandDesaturation'),default_value=q['sand_desaturation'])
            else:
                desaturations=[n for n in nodes if isinstance(n,U.MaterialExpressionDesaturation)]
                assert len(existing)==len(desaturations)==1
                amount=existing[0];desat=desaturations[0]
            consumers=[n for n in nodes if isinstance(n,U.MaterialExpressionMultiply) and list(E.get_inputs_for_material_expression(mat,n))[0] in (base[0],desat)]
            assert len(consumers)==2
            assert [str(x) for x in E.get_material_expression_input_names(desat)]==['None','Fraction']
            G.link(base[0],desat,'','RGB');G.link(amount,desat,'Fraction')
            for n in consumers:G.link(desat,n,'A')
            errors=E.recompile_material(mat);assert errors is not None and not list(errors),str(errors)
            assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            for key,value in dict(q['scalars'],SandDesaturation=q['sand_desaturation']).items():
                E.set_material_instance_scalar_parameter_value(mi,key,value)
                assert abs(float(E.get_material_instance_scalar_parameter_value(mi,key))-value)<1e-5
            E.set_material_instance_vector_parameter_value(mi,'SandTint',U.LinearColor(*q['sand_tint'],1));E.update_material_instance(mi)
            assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
            same(observe(),state['after'],'Sand tuning preserves exact preview world');state['built_packages']=unchanged_packages()
            record.update(result='SHORE_SAND_TUNED_UNSAVED_WORLD',config=q,config_sha256=N.sha(OUT/'config.json'),compile_errors=list(errors))
        elif mode=='RECOVER_PREVIEW':
            assert state['phase']=='BUILT' and 'after' in state
            # The failed count asserted after setting all seventeen slots. Inspect proved
            # the observer records each assignment in two fields; compare their exact paths.
            live=components()
            for row in state['observation']['bindings']:
                c=live[row['component']]
                assert c.get_material(row['slot']).get_path_name()==state['candidate'] and c.static_mesh.get_path_name()==row['mesh']
            same(observe(),expected_preview(),'Only seventeen declared assignments after failed count')
            assert unchanged_packages()==state['built_packages']
            state['after']=observe();state['phase']='APPLIED'
            record.update(result='SHORE_SAND_PREVIEW_RECOVERED',bindings=17,observed_material_fields=34,world_exact=True)
        elif mode=='APPLY':
            assert state['phase']=='BUILT';N.clean_world();same(observe(),state['world'],'Exact baseline before preview');assert unchanged_packages()==state['built_packages']
            live=components();mi=U.load_asset(state['candidate'])
            for row in state['observation']['bindings']:
                c=live[row['component']];assert c.get_material(row['slot']).get_path_name()==row['material'] and c.static_mesh.get_path_name()==row['mesh']
            for row in state['observation']['bindings']:live[row['component']].set_material(row['slot'],mi)
            state['after']=observe();same(state['after'],expected_preview(),'Only seventeen declared material assignments')
            state['phase']='APPLIED';record.update(result='SHORE_SAND_PREVIEW_UNSAVED',observed_material_fields=34,bindings=17)
        elif mode=='CHECK':
            assert state['phase']=='APPLIED';N.clean_world(False);same(observe(),state['after'],'Only owned material preview persists');assert unchanged_packages()==state['built_packages']
            preserved,_=N.preserve_home(p,True)
            record.update(result='SHORE_SAND_PREVIEW_CHECKED',preservation=preserved,only_bindings_changed=17,observed_material_fields=34,geometry_and_poses_exact=True,water_and_seabed_bindings_exact=True)
        elif mode=='RESTORE':
            assert state['phase']=='APPLIED';same(observe(),state['after'],'Owned preview before restoration')
            dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())];assert all(x==N.MAP for x in dirty)
            gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world();same(observe(),state['world'],'Exact retained world restored')
            assert unchanged_packages()==state['built_packages'];state['phase']='BUILT';record.update(result='SHORE_SAND_EXACT_WORLD_RESTORED',map_sha256=N.sha(map_file))
        N.write(target/'result.json',record);return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();N.write(target/'result.json',record);raise
