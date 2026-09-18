"""Read and review the current lagoon before a bounded water/shore intervention."""
from pathlib import Path
import json,gzip,os,traceback,runpy
H=Path(__file__).parent;P=H.with_name('limestone-v001');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_lagoon_water1'
def main(N,mode,run_id):
    U=N.U;E=U.MaterialEditingLibrary;Q=N.module('probe_production_water');W=N.module('new_island_water_native');V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);canonical=N.MAP;study=json.loads((P/'study-manifest.json').read_text());content=N.ROOT/'unreal/SeaplaneVR/Content';s=getattr(U,KEY,None)
    def clean():
        assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
        dirty=[p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()];assert set(dirty)<=({s.get('active_map',study['map'])} if s and s.get('applied') else set()),dirty
    def verify():
        assert s and s['pid']==os.getpid() and editor.get_editor_world().get_outermost().get_path_name()==s.get('active_map',study['map']);V.C.equal(observe(),s['after'],'Exact lagoon water review world');clean()
        if s.get('light_after'):V.C.equal(runpy.run_path(str(H/'caustic-study.py'))['light_state'](U,s['sun_component']),s['light_after'],'Exact current caustic binding')
    if mode in ('MOTION_STATUS','MOTION_CANCEL'):
        assert s and s['pid']==os.getpid() and s.get('motion',{}).get('run_id')==run_id
        if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
        return json.dumps(s['motion']['record'])
    if mode=='DIAG_STATUS':
        assert s and s['pid']==os.getpid() and s.get('diagnostic',{}).get('run_id')==run_id;return json.dumps(s['diagnostic']['record'])
    assert not s or not s.get('motion',{}).get('active'),'Motion callback still active'
    assert not s or not s.get('diagnostic',{}).get('active'),'Diagnostic callback still active'
    out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',mode=mode,pid=os.getpid(),whole_goal_accepted=False)
    try:
        if mode=='OPEN':
            N.clean_world();assert not s;before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before current lagoon review')
            for rel,digest in study['retained_packages'].items():assert N.sha(content/rel)==digest,rel
            assert U.EditorLoadingAndSavingUtils.load_map(study['map']);clean();after=observe();V.C.equal(after,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved Limestone01 whole world')
            s=dict(pid=os.getpid(),canonical=before,before=after,after=after);setattr(U,KEY,s);(H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));r.update(result='LAGOON_WATER1_CURRENT_WORLD_OPENED',actors=len(after['actors']),map=study['map'])
        else:
            verify();N.MAP=s.get('active_map',study['map'])
            if mode in ('PREPARE','APPLY','SAVE','REOPEN','RESTORE'):
                helper=H/'caustic-study.py';(out/'executed-study.py').write_bytes(helper.read_bytes());r.update(runpy.run_path(str(helper))['main'](N,s,mode,out,study));N.write(out/'result.json',r);return json.dumps(r)
            if mode=='INSPECT_LIGHT':
                lights=[]
                for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                    if not isinstance(a,U.DirectionalLight):continue
                    c=a.light_component;m=c.get_editor_property('light_function_material');forward=a.get_actor_forward_vector();row=dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),direction=[forward.x,forward.y,forward.z],material=m.get_path_name() if m else None,scale=Q.encode(c.get_editor_property('light_function_scale')),disabled_brightness=c.get_editor_property('disabled_brightness'),fade_distance=c.get_editor_property('light_function_fade_distance'))
                    if m:row['signature'],row['graph']=W.graph_proof(N,m)
                    lights.append(row)
                assert len(lights)==1;s['sun_component']=lights[0]['component'];N.write(H/'light-inspection.json',dict(lights=lights));verify();r.update(result='LAGOON_WATER1_LIGHT_INSPECTED',lights=lights)
            elif mode=='INSPECT':
                actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();rows=[];parents={};errors=[]
                for a in actors:
                    for c in a.get_components_by_class(U.StaticMeshComponent):
                        materials=list(c.get_materials());paths=[m.get_path_name() if m else '' for m in materials]
                        if not any(any(k in m for k in ('Water','Ocean','Limestone01','ShorelineCoveTransition')) for m in paths):continue
                        slots=[]
                        for i,m in enumerate(materials):
                            if not m:continue
                            parent=m.get_editor_property('parent') if isinstance(m,U.MaterialInstance) else m
                            if parent.get_path_name() not in parents:
                                sig,graph=W.graph_proof(N,parent);parents[parent.get_path_name()]=dict(signature=sig,graph=graph)
                            parameters={kind:{str(n):Q.encode(getattr(E,'get_material_instance_'+kind+'_parameter_value')(m,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(m)} for kind in ('scalar','vector','texture')} if isinstance(m,U.MaterialInstance) else {}
                            slots.append(dict(index=i,material=m.get_path_name(),parent=parent.get_path_name(),parameters=parameters))
                        rows.append(dict(actor=a.get_path_name(),label=a.get_actor_label(),component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),pose=Q.encode(c.get_world_transform()),slots=slots))
                provider=[dict(actor=a.get_path_name(),label=a.get_actor_label(),kind=a.get_class().get_name(),pose=Q.encode(a.get_actor_transform())) for a in actors if any(k in a.get_class().get_name().lower() for k in ('water','ocean'))]
                water=[row for row in rows if any(slot['material']=='/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V4Trial/MI_ShoreFoot_Water.MI_ShoreFoot_Water' for slot in row['slots'])];assert len(water)==1;s['water_component']=water[0]['component']
                data=dict(material_components=rows,parents=parents,water_providers=provider,cvars={k:U.SystemLibrary.get_console_variable_string_value(k) for k in ('r.ForwardShading','r.MSAACount','r.RefractionQuality','r.ReflectionEnvironment','r.ShadowQuality','r.EyeAdaptationQuality')},viewport_mode=str(U.AutomationLibrary.get_editor_active_viewport_view_mode()),water_recipe=W.recipe(),errors=errors);N.write(H/'inspection.json',data);verify();r.update(result='LAGOON_WATER1_MATERIALS_INSPECTED',components=len(rows),parents=len(parents),providers=len(provider))
            elif mode=='MOTION_START':
                assert 'water_component' in s;helper=H/'motion.py';(out/'executed-motion.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe)
            elif mode in ('NO_WATER','UNLIT_NO_WATER','NO_CAUSTICS'):
                helper=H/'diagnostic.py';(out/'executed-diagnostic.py').write_bytes(helper.read_bytes());return runpy.run_path(str(helper))['start'](N,s,out,run_id,observe,mode)
            elif mode=='VIEW_HOME':
                assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
                p=U.Vector(4800,-17900,230);rotation=U.Rotator(pitch=-35,yaw=70,roll=0);editor.set_level_viewport_camera_info(p,rotation);level.editor_set_game_view(True);path=out/'home_shore.png';task=U.AutomationLibrary.take_high_res_screenshot(1280,900,str(path));r.update(result='CAPTURE_REQUESTED',image=str(path),camera_cm=[4800,-17900,230],rotation_deg=[-35,70,0],capture_task=str(task))
            elif mode.startswith('VIEW_'):
                assert U.AutomationLibrary.get_editor_active_viewport_view_mode()==U.ViewModeIndex.VMI_LIT
                p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text());views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);name={'VIEW_ARCH':'arch_passage','VIEW_JETTY':'jetty_float_height','VIEW_BEACH':'beach_to_water','VIEW_OVERHEAD':'lagoon_overhead'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
            elif mode=='CLOSE':
                import gc
                gc.collect();clean();assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical restored after lagoon review');setattr(U,KEY,None);r.update(result='LAGOON_WATER1_CANONICAL_RESTORED')
            else:raise ValueError(mode)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
    finally:N.MAP=canonical
