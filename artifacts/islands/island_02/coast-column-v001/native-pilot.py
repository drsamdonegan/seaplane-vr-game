"""Connected submerged outer coast trial, invoked only by serial Unreal MCP."""
from pathlib import Path
import json,gzip,copy,os,traceback,array,re,runpy
H=Path(__file__).parent;KEY='_island02_coast_column1';DEST='/Game/SeaplaneVR/Islands/Island02/CoastFracture_V1Trial';NAME='SM_Island02_CoastShelf03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def norm(w):return json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(w)))
def main(N,mode,run_id):
    U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');W=N.module('new_island_water_native');E=U.MaterialEditingLibrary
    ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    observe=lambda:O.observe(U,V);s=getattr(U,KEY,None);proof=read(H/'baseline.json')['saved'];source=read(H/'source-manifest.json');content=N.ROOT/'unreal/SeaplaneVR/Content';p=read(H.with_name('massing-v035')/'runtime-config.json')
    assert sum(read(x)['pid']==os.getpid() for x in (N.ROOT/'gates/mcp').glob('aaa72-coast-column-native-*/editor-process.json'))==1
    if mode in ('MOTION_STATUS','MOTION_CANCEL'):
        assert s and s['motion']['run_id']==run_id
        if mode.endswith('CANCEL') and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
        return json.dumps(s['motion']['record'])
    assert not s or not s.get('motion',{}).get('active')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());r=dict(result='FAIL',pid=os.getpid(),mode=mode,whole_goal_accepted=False)
    def verify():
        N.clean_world(False);V.C.equal(norm(observe()),norm(s['after']),'Only declared coast shelf trial changes');assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap')==proof['map_sha256'];assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset')==proof['built_data_sha256']
    def select(name):
        path=proof['material'] if name=='Baseline' else read(H/'water-manifest.json')['candidates'][name]['material'];c=U.find_object(None,s['water']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['water']]
        for key in ('materials','override_materials'):row[key]=[path]
        s['water_selected']=name;verify();return path
    try:
        if mode=='INSPECT':
            assert not s;N.clean_world();world=observe();V.C.equal(norm(world),norm(json.loads(gzip.decompress((H/'world-baseline.json.gz').read_bytes()))),'Delivered AAA66 world')
            terrain=next(ck for a in world['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic' for ck,c in a['components'].items() if c.get('mesh'));c=U.find_object(None,terrain);water=U.find_object(None,W.recipe()['component']);assert water.get_material(0).get_path_name()==proof['material']
            s=dict(pid=os.getpid(),before=world,after=copy.deepcopy(world),camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),terrain=terrain,material=c.static_mesh.get_material(0).get_path_name(),selected='Original',water=water.get_path_name());setattr(U,KEY,s);verify();r.update(result='COAST_NATIVE_INSPECTED',terrain=terrain,material=s['material'],actors=len(world['actors']));N.write(H/'native-inspection.json',r)
        else:
            assert s and s['pid']==os.getpid();verify()
            if mode=='PREPARE':
                r.update(runpy.run_path(str(H/'water.py'))['prepare'](N,s,out))
            elif mode=='REFINE':
                r.update(runpy.run_path(str(H/'water.py'))['refine'](N,s,out))
            elif mode in ('SAVE_STUDY','VERIFY_STUDY'):
                r.update(runpy.run_path(str(H/'study.py'))['main'](N,s,mode,out,observe))
            elif mode=='APPLY':
                assert s['selected']=='Original';assert read(H/'native-fidelity.json')['result']=='COAST_NATIVE_FIDELITY_PASS' and read(H/'native-fidelity.json')['triangles']==source['triangles'];mesh=U.load_asset(DEST+'/'+NAME)
                a=actors.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,[0,0,0]),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0));a.set_actor_label('Island02_CoastShelf03_TRIAL');a.set_folder_path(U.Name('SeaplaneVR/Island02/UnderwaterShelf'));c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_profile_name(U.Name('BlockAll'));c.set_editor_property('cast_shadow',False)
                s['shelf']=a.get_path_name();world=observe();original=copy.deepcopy(world);original['actors'].pop(s['shelf']);V.C.equal(norm(original),norm(s['before']),'Every existing actor exact');s.update(after=world,selected='Shelf03');r.update(result='COAST_APPLIED_UNSAVED',actor=s['shelf'],existing_actors_exact=594)
            elif mode=='TIMING_ABAB':
                assert s.get('shelf') and s.get('water_selected')=='ColumnShelf03' and not {'shelf_visibility_before','water_visibility_before'}.intersection(s)
                def timing_select(name):return select('ClearShelf04' if name=='Baseline' else 'ColumnShelf03')
                return runpy.run_path(str(H/'perf.py'))['start'](N,s,out,run_id,observe,timing_select,True)
            elif mode.startswith('MOTION_'):
                assert s.get('shelf') and s.get('water_selected')=='ColumnShelf03';key=mode.removeprefix('MOTION_').lower();s['review_config']=read(H/'motion-configs.json')[key];s['review_name']=key;return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
            elif mode in ('SSR_OFF','AO_OFF','SSR_RESTORE','AO_RESTORE','REFLECT_OFF','REFLECT_RESTORE'):
                key=mode.split('_')[0];name={'SSR':'r.SSR.Quality','AO':'r.AmbientOcclusionLevels','REFLECT':'r.ReflectionEnvironment'}[key];stash=key.lower()+'_before'
                if mode.endswith('_OFF'):
                    assert stash not in s;s[stash]=U.SystemLibrary.get_console_variable_int_value(name);value=0
                else:value=s.pop(stash)
                U.SystemLibrary.execute_console_command(ed.get_editor_world(),name+' '+str(value));assert U.SystemLibrary.get_console_variable_int_value(name)==value;r.update(result='COAST_RENDERER_DIAGNOSTIC',cvar=name,value=value)
            elif mode=='FOG_OFF':
                assert 'fog_before' not in s;s['fog_before']=U.SystemLibrary.get_console_variable_int_value('r.Fog');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.Fog 0');assert U.SystemLibrary.get_console_variable_int_value('r.Fog')==0;r.update(result='COAST_FOG_DISABLED_TEMPORARILY',before=s['fog_before'])
            elif mode=='FOG_RESTORE':
                before=s.pop('fog_before');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.Fog '+str(before));assert U.SystemLibrary.get_console_variable_int_value('r.Fog')==before;r.update(result='COAST_FOG_RESTORED',value=before)
            elif mode=='SHADOW_OFF':
                assert 'shadow_before' not in s;s['shadow_before']=U.SystemLibrary.get_console_variable_int_value('r.ShadowQuality');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.ShadowQuality 0');assert U.SystemLibrary.get_console_variable_int_value('r.ShadowQuality')==0;r.update(result='COAST_SHADOW_DISABLED_TEMPORARILY',before=s['shadow_before'])
            elif mode=='SHADOW_RESTORE':
                before=s.pop('shadow_before');U.SystemLibrary.execute_console_command(ed.get_editor_world(),'r.ShadowQuality '+str(before));assert U.SystemLibrary.get_console_variable_int_value('r.ShadowQuality')==before;r.update(result='COAST_SHADOW_RESTORED',value=before)
            elif mode in ('SHELF_SHADOW_ON','SHELF_SHADOW_OFF'):
                c=U.find_object(None,s['shelf']).static_mesh_component;c.modify();value=mode.endswith('_ON');c.set_editor_property('cast_shadow',value);s['after']['actors'][s['shelf']]['components'][c.get_path_name()]['cast_shadow']=value;r.update(result='COAST_SHELF_SHADOW_SELECTED',cast_shadow=value)
            elif mode in ('SHELF_HIDE','SHELF_SHOW'):
                c=U.find_object(None,s['shelf']).static_mesh_component;row=s['after']['actors'][s['shelf']]['components'][c.get_path_name()]
                if mode=='SHELF_HIDE':
                    assert 'shelf_visibility_before' not in s;s['shelf_visibility_before']=bool(c.get_editor_property('visible'));value=False
                else:value=s.pop('shelf_visibility_before')
                c.modify();c.set_visibility(value);row['visible']=value;row['observable_render_eligible']=value and not row['hidden_in_game'] and not s['after']['actors'][s['shelf']]['hidden'] and row['render_in_main_pass'];r.update(result='COAST_SHELF_VISIBILITY_DIAGNOSTIC',visible=value)
            elif mode in ('WATER_HIDE','WATER_SHOW'):
                c=U.find_object(None,s['water']);row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['water']]
                if mode=='WATER_HIDE':
                    assert 'water_visibility_before' not in s;s['water_visibility_before']=bool(c.get_editor_property('visible'));value=False
                else:value=s.pop('water_visibility_before')
                c.modify();c.set_visibility(value);row['visible']=value;row['observable_render_eligible']=value and not row['hidden_in_game'] and not s['after']['actors'][c.get_owner().get_path_name()]['hidden'] and row['render_in_main_pass'];r.update(result='COAST_WATER_VISIBILITY_DIAGNOSTIC',visible=value)
            elif mode.startswith('SELECT_'):
                label=mode.removeprefix('SELECT_');path=proof['material'] if label=='Original' else read(H/'water-manifest.json')['candidates'][label]['material'];c=U.find_object(None,s['water']);c.get_owner().modify();c.modify();c.set_material(0,U.load_asset(path));row=s['after']['actors'][c.get_owner().get_path_name()]['components'][s['water']]
                for k in ('materials','override_materials'):row[k]=[path]
                s['water_selected']=label;r.update(result='COAST_WATER_SELECTED',material=path)
            elif mode.startswith('VIEW_'):
                name=mode.removeprefix('VIEW_').lower();p['review_cameras_local_m']=dict(patch=dict(position=[67,25,3.0],target=[66.45,56.2,-3.05]),west=dict(position=[-255,150,65],target=[-120,145,-3]),east=dict(position=[255,145,65],target=[125,145,-3]),entrance=dict(position=[60,-40,28],target=[10,58,-1]),north=dict(position=[0,405,90],target=[0,285,-3]),aerial=dict(position=[0,345,125],target=[0,165,20]),coast=dict(position=[-190,265,38],target=[-111,225,-5]),overhead=dict(position=[-110,265,110],target=[-110,265,-8]),arch=dict(position=[0,-28,2.6],target=[0,115,7]),inner=dict(position=[0,140,3],target=[0,233,18]));r.update(N.capture_view(p,out,name));r['selected_geometry']=U.find_object(None,s['shelf']).static_mesh_component.static_mesh.get_path_name() if s.get('shelf') else 'Original';r['selected_water']=U.find_object(None,s['water']).get_material(0).get_path_name()
            elif mode=='PATCH_PROBE':
                P=N.module('probe_journey_spawn');shelf=U.find_object(None,s['shelf']);ignored=[a for a in actors.get_all_level_actors() if a!=shelf];a=N.local_world(p,[60,-40,28]);b=N.local_world(p,[66.450945,56.196089,-3.050054]);ray=b-a;hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),a,b+ray*.02,U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit']
                sun=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='Sun');light=sun.get_component_by_class(U.DirectionalLightComponent);toward=light.get_forward_vector()*-1;start=U.Vector(*hit['impact_point_cm'])+U.Vector(*hit['impact_normal'])*3;lit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),start,start+toward*100000,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False));r.update(result='COAST_PATCH_SOURCE_AND_LIGHT_PROBED',shelf_hit=hit,sun_ray=lit,toward_sun=N.xyz(toward),normal_dot_sun=sum(x*y for x,y in zip(hit['impact_normal'],N.xyz(toward))),scope='Complex collision traces locate lit cap and test direct-light path; not shader radiance or shadow-map proof.');N.write(H/'patch-probe.json',r)
            elif mode=='COLLISION':
                assert s.get('shelf');P=N.module('probe_journey_spawn');shelf=U.find_object(None,s['shelf']);ignored=[a for a in actors.get_all_level_actors() if a!=shelf];rows=[]
                for x,y,z in read(H/'collision-samples.json'):
                    hit=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(ed.get_editor_world(),N.local_world(p,[x,y,.2]),N.local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,ignored,U.DrawDebugTrace.NONE,False));assert hit['blocking_hit'];error=abs(hit['impact_point_cm'][2]-z*100);assert error<.15,(x,y,z,hit,error);rows.append(dict(source=[x,y,z],hit=hit,error_cm=error))
                r.update(result='COAST_COLLISION_PASS',samples=len(rows),maximum_error_cm=max(x['error_cm'] for x in rows),scope='Vertical complex traces of new surface only; not complete aircraft clearance or played route proof.');N.write(H/'collision-proof.json',dict(**r,rows=rows))
            elif mode=='RESTORE':
                assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);s.update(after=copy.deepcopy(s['before']),selected='Original');s.pop('shelf',None);verify();N.clean_world();r['result']='COAST_ORIGINAL_RESTORED'
            elif mode=='VERIFY_ASSETS':
                N.clean_world(False);mesh=U.load_asset(DEST+'/'+NAME);assert mesh.get_num_triangles(0)==source['triangles'];assert mesh.get_material(0).get_path_name()==s['material'];assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==source['fbx_sha256'];records=read(H/'water-manifest.json')
                for row in records['candidates'].values():
                    mat=U.load_asset(row['parent']);mi=U.load_asset(row['material']);assert mi.get_editor_property('parent')==mat;sig,g=W.graph_proof(N,mat);assert sig==row['signature'];V.C.equal(g,row['graph'],'Saved shelf water graph exact')
                    for key,value in row.get('extra_properties',{}).items():assert mat.get_editor_property(key)==value
                texture=records['texture03'];tex=U.load_asset(texture['path']);assert [tex.blueprint_get_size_x(),tex.blueprint_get_size_y()]==texture['size']
                for k,value in texture['properties'].items():assert str(tex.get_editor_property(k))==value
                assert bool(tex.get_editor_property('virtual_texture_streaming'))==texture['virtual_texture_streaming']
                packages={f.relative_to(content).as_posix():N.sha(f) for f in (content/'SeaplaneVR/Islands/Island02/CoastColumn_V1Trial').iterdir() if f.suffix in ('.uasset','.umap')};r.update(result='COAST_TRIAL_ASSETS_VERIFIED',packages=packages);N.write(H/('assets-verified-'+str(os.getpid())+'.json'),r)
            elif mode=='CLOSE':
                assert s['selected']=='Original' and not {'shelf_visibility_before','water_visibility_before','fog_before','shadow_before','ssr_before','ao_before','reflect_before'}.intersection(s);N.clean_world();verify();ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);r['result']='COAST_NATIVE_CLOSED';N.write(out/'result.json',r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
            else:raise ValueError(mode)
            verify()
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
