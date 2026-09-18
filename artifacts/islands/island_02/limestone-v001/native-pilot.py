"""Inspect and review limestone against saved topology11 without changing geometry."""
from pathlib import Path
import os,json,gzip,copy,traceback
H=Path(__file__).parent;P=H.with_name('cliff-topology-v011');KEY='_island02_limestone1';B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')

def main(N,mode,run_id):
    U=N.U;out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());canonical=N.MAP;study=json.loads((P/'study-manifest.json').read_text());V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');E=U.MaterialEditingLibrary;Q=N.module('probe_production_water');observe=lambda:O.observe(U,V);content=N.ROOT/'unreal/SeaplaneVR/Content';editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    def clean():
        assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    def pin_current():
        for rel,digest in study['retained_packages'].items():assert N.sha(content/rel)==digest,rel
        assert N.sha(content/(canonical[6:]+'.umap'))=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1'
    def verify(s):
        assert s and s['pid']==os.getpid() and editor.get_editor_world().get_outermost().get_path_name()==s.get('active_map',study['map']);V.C.equal(observe(),s['after'],'Exact limestone preview world');assert not level.is_in_play_in_editor()
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
    try:
        if mode=='OPEN_SAVED':
            N.clean_world();assert not getattr(U,KEY,None);pin_current();before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Cold canonical before saved limestone review')
            saved=json.loads((H/'study-manifest.json').read_text())
            for rel,digest in saved['retained_packages'].items():assert N.sha(content/rel)==digest,rel
            assert U.EditorLoadingAndSavingUtils.load_map(saved['map']);clean();current=observe();V.C.equal(current,json.loads(gzip.decompress((H/'study-world.json.gz').read_bytes())),'Cold saved limestone whole world')
            s=dict(pid=os.getpid(),canonical=before,before=current,after=current,active_map=saved['map'],applied=True,saved_readonly=True);setattr(U,KEY,s);r.update(result='LIMESTONE1_COLD_SAVED_WORLD_EXACT',actors=len(current['actors']),map=saved['map'],map_sha256=saved['map_sha256'])
        elif mode=='OPEN':
            N.clean_world();assert not getattr(U,KEY,None);pin_current();before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before limestone study');assert U.EditorLoadingAndSavingUtils.load_map(study['map']);N.MAP=study['map'];clean();current=observe();V.C.equal(current,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Fresh topology11 whole world')
            mesh='/Game/SeaplaneVR/Islands/Island02/CliffTopology_V11Trial/SM_Island02_CliffTopology11.SM_Island02_CliffTopology11';found=[(ak,ck) for ak,ar in current['actors'].items() for ck,cr in ar['components'].items() if cr.get('mesh')==mesh];assert len(found)==1;actor,component=found[0];s=dict(pid=os.getpid(),canonical=before,before=current,after=current,actor=actor,component=component,applied=False);setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(current).encode()));r.update(result='LIMESTONE1_TOPOLOGY11_OPENED_EXACT',actors=len(current['actors']),restore_required=True)
        else:
            N.MAP=study['map'];s=getattr(U,KEY,None);verify(s)
            if mode in ('PREPARE','APPLY','REVISE','SAVE','REOPEN','RESTORE'):
                import runpy
                helper=H/'material-study.py';(out/'executed-material-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out,study));verify(s)
            elif mode=='INSPECT':
                clean();c=U.load_object(None,s['component']);materials=[];errors=[]
                for index,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
                    mi=c.get_material(index);parent=mi.get_editor_property('parent') if isinstance(mi,U.MaterialInstance) else mi
                    params={kind:{str(n):Q.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)} for kind in ('scalar','vector','texture')};nodes=[]
                    for node in E.get_material_expressions(parent):
                        row=dict(name=node.get_name(),kind=node.get_class().get_name(),inputs=[v.get_name() if v else None for v in E.get_inputs_for_material_expression(parent,node)])
                        names=list(Q.NODE_PROPERTIES.get(row['kind'],()))
                        if isinstance(node,U.MaterialExpressionCustom):names+=['code','description','output_type']
                        row['properties']=Q.properties(node,names,errors,node.get_path_name());nodes.append(row)
                    materials.append(dict(slot=index,role=str(slot.material_slot_name),material=mi.get_path_name(),parent=parent.get_path_name(),parameters=params,graph=nodes,properties=Q.properties(parent,Q.PROPERTIES,errors,parent.get_path_name())))
                lights=[];post=[]
                for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                    for c in actor.get_components_by_class(U.LightComponentBase):
                        names=['intensity','light_color','indirect_lighting_intensity','volumetric_scattering_intensity','cast_shadows','mobility'];names+=['temperature','use_temperature'] if isinstance(c,U.LightComponent) else []
                        if isinstance(c,U.SkyLightComponent):names+=['lower_hemisphere_is_black','lower_hemisphere_color','source_type','cubemap','sky_distance_threshold','real_time_capture']
                        lights.append(dict(actor=actor.get_path_name(),label=actor.get_actor_label(),component=c.get_path_name(),kind=c.get_class().get_name(),transform=Q.encode(actor.get_actor_transform()),properties=Q.properties(c,names,errors,c.get_path_name())))
                    if isinstance(actor,U.PostProcessVolume):
                        settings=actor.get_editor_property('settings');names=['auto_exposure_method','auto_exposure_min_brightness','auto_exposure_max_brightness','auto_exposure_bias','white_temp','white_tint','color_saturation','color_contrast','color_gamma','color_gain','ambient_cubemap','ambient_cubemap_intensity','ambient_cubemap_tint'];post.append(dict(actor=actor.get_path_name(),unbound=actor.get_editor_property('unbound'),settings=Q.properties(settings,names,errors,actor.get_path_name())))
                cvars={name:U.SystemLibrary.get_console_variable_string_value(name) for name in ['r.ForwardShading','r.AntiAliasingMethod','r.MSAACount','r.ScreenPercentage','r.EyeAdaptationQuality','r.ExposureOffset']};data=dict(materials=materials,lights=lights,postprocess=post,cvars=cvars,errors=errors,geometry_unchanged=True,source=study['source_sha256'],viewport_api={k:[n for n in dir(obj) if 'view_mode' in n or 'viewport' in n] for k,obj in [('level',level),('automation',U.AutomationLibrary),('editor',editor)]});N.write(H/'inspection.json',data);clean();verify(s);r.update(result='LIMESTONE1_MATERIAL_LIGHTING_INSPECTED',materials=len(materials),lights=len(lights),postprocess=len(post),read_errors=len(errors))
            elif mode=='RENDER':
                clean();render_mode=U.AutomationLibrary.get_editor_active_viewport_view_mode();row=dict(mode=str(render_mode),getter_doc=U.AutomationLibrary.get_editor_active_viewport_view_mode.__doc__,setter_doc=U.AutomationLibrary.set_editor_active_viewport_view_mode.__doc__,outputs={})
                for material in json.loads((H/'inspection.json').read_text())['materials']:
                    parent=U.load_asset(material['parent']);row['outputs'][material['role']]={name:dict(node=Q.encode(E.get_material_property_input_node(parent,getattr(U.MaterialProperty,name))),output=str(E.get_material_property_input_node_output_name(parent,getattr(U.MaterialProperty,name)))) for name in ['MP_BASE_COLOR','MP_NORMAL','MP_ROUGHNESS','MP_SPECULAR','MP_EMISSIVE_COLOR','MP_WORLD_POSITION_OFFSET']}
                N.write(H/'render-inspection.json',row);r.update(result='LIMESTONE1_RENDER_MODE_INSPECTED',render_mode=str(render_mode));verify(s)
            elif mode.startswith('VIEW_'):
                assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT,'Matched lit viewport required'
                p=json.loads((P.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((P.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views.update(panel_detail=dict(position=[-43,134,25],target=[-72,128,32]),panel_context=dict(position=[-10,117,8],target=[-61,128,22]),sunlit_wall=dict(position=[18,157,8],target=[75,188,26]),crest_oblique=dict(position=[-42,105,72],target=[-74,135,46]));name={'VIEW_DETAIL':'panel_detail','VIEW_CONTEXT':'panel_context','VIEW_SUNLIT':'sunlit_wall','VIEW_ARCH':'arch_passage','VIEW_OVERHEAD':'lagoon_overhead','VIEW_OBLIQUE':'crest_oblique'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(view_definition=views[name],candidate_applied=s['applied'])
            elif mode=='CLOSE_SAVED':
                assert s.get('saved_readonly');clean();pin_current();assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical restored after cold limestone review');setattr(U,KEY,None);r.update(result='LIMESTONE1_COLD_CANONICAL_RESTORED')
            elif mode=='CLOSE':
                assert not s['applied'];clean();pin_current();assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical restored after limestone review');setattr(U,KEY,None);r.update(result='LIMESTONE1_CANONICAL_RESTORED')
            else:raise ValueError(mode)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
    finally:N.MAP=canonical
