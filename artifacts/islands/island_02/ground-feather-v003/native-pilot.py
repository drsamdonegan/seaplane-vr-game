"""Serial native comparison of current-shape ground boundary; no geometry changes."""
from pathlib import Path
import gc,gzip,json,os,re,traceback

HERE=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/GroundFeather_V3'
OLD_MI='/Game/SeaplaneVR/Islands/Island02/Surface_V8/MI_Island02_RockyRidge'
STATE='_island02_ground_shape_v3'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def zipped(p,data):p.write_bytes(gzip.compress(json.dumps(data).encode()))

def main(N,mode,run_id):
    if mode.startswith('RETAIN_'):
        import runpy
        return runpy.run_path(str(HERE/'retention-native.py'))['main'](N,mode.removeprefix('RETAIN_'),run_id)
    if mode.startswith('RUNTIME_'):
        import runpy
        return runpy.run_path(str(HERE/'runtime-native.py'))['main'](N,mode.removeprefix('RUNTIME_'),run_id)
    if mode.startswith('COVERAGE_'):
        import runpy
        return runpy.run_path(str(HERE/'coverage-native.py'))['main'](N,mode.removeprefix('COVERAGE_'),run_id)
    assert mode in ('INSPECT','PREPARE','APPLY','CHECK','RESTORE','VIEW_AERIAL','VIEW_CLOSE','VIEW_WIDE','VIEW_CROWN') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');V=N.module('make_navigation_scene')
    q=read(HERE/'config.json');p=read(N.ROOT/q['terrain']);source=read(HERE/'manifest.json')
    mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def parameters(mi):
        R=N.module('probe_production_water');result={}
        for kind in ('scalar','vector','texture'):
            getter=getattr(E,'get_material_instance_'+kind+'_parameter_value')
            result[kind]={str(n):R.encode(getter(mi,n)) for n in getattr(E,'get_'+kind+'_parameter_names')(mi)}
        return result
    def state():
        s=getattr(U,STATE,None);assert s and s['pid']==os.getpid();return s
    def assert_preview(s):
        assert s.get('bound') and N.packages()==s['packages']
        V.C.equal(observe(),s['after'],'Owned ground preview exact')
        normalized=json.loads(json.dumps(observe()).replace(s['candidate'],U.load_asset(OLD_MI).get_path_name()))
        V.C.equal(normalized,s['before'],'Only17 ground material bindings differ; all terrain/822plants/water/home/jetty exact')
    try:
        expected_map=read(HERE/'retention.json')['map_sha256'] if mode.startswith('VIEW_') and (HERE/'retention.json').exists() else q['expected_map_sha256']
        assert N.sha(mapfile)==expected_map
        assert source['result']=='CURRENT_GROUND_BOUNDARY_SOURCE_PASS' and source['packed_image_reopen_verified']
        for path,digest in [(source['source'],source['source_sha256']),(HERE/'GroundBoundaryDistance.png',source['texture_sha256']),(source['terrain_source'],source['terrain_sha256'])]:assert N.sha(Path(path))==digest
        if mode.startswith('VIEW_'):
            N.clean_world(False);views=read(N.ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(read(HERE.with_name('lagoon-shape-v002')/'native-config.json')['camera_overrides'])
            views['rim_close']=dict(position=[-4,251,76],target=[-32,275,48])
            name={'VIEW_AERIAL':'whole_island','VIEW_CLOSE':'rim_close','VIEW_WIDE':'whole_lagoon','VIEW_CROWN':'cliff_crown_transition'}[mode]
            p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
        elif mode=='INSPECT':
            N.clean_world();assert not getattr(U,STATE,None);before=observe();packages=N.packages()
            baseline=read(HERE.with_name('massing-v034')/'retention.json');assert baseline['map_sha256']==q['expected_map_sha256']
            V.C.equal(before,json.loads(gzip.decompress((HERE.with_name('massing-v034')/'retained-world.json.gz').read_bytes())),'Current saved canonical world')
            mi=U.load_asset(OLD_MI);parent=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,parent)
            assert signature=='880971b60a3e8a7eb63d1996b82ed10b13aa35a743219507ff7d6d89fb9d7838'
            samples=[n for n in E.get_material_expressions(parent) if isinstance(n,U.MaterialExpressionTextureSample) and n.get_editor_property('texture') and 'T_GroundBoundaryDistance' in n.get_editor_property('texture').get_path_name()];assert len(samples)==1
            actors=[]
            for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if a.get_actor_label().startswith('Island02_SM_Island02_') and isinstance(a,U.StaticMeshActor):
                    c=a.static_mesh_component
                    if c.get_material(2) and c.get_material(2).get_path_name()==mi.get_path_name():actors.append(dict(actor=a.get_actor_label(),component=c.get_path_name(),material=mi.get_path_name()))
            assert len(actors)==17
            s=dict(pid=os.getpid(),parent=parent.get_path_name(),signature=signature,texture=samples[0].get_editor_property('texture').get_path_name(),node=samples[0].get_name(),actors=actors,parameters=parameters(mi),before=before,packages=packages)
            setattr(U,STATE,s);N.write(out/'source-graph.json',graph);N.write(out/'ground-bindings.json',actors);N.write(out/'packages-before.json',packages);zipped(out/'world-before.json.gz',before)
            r.update(result='CURRENT_GROUND_NATIVE_INSPECTED',parent=s['parent'],signature=signature,node=s['node'],texture=s['texture'],parameters=s['parameters'],ground_slots=len(actors),selected=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()])
        elif mode=='PREPARE':
            N.clean_world();s=state();assert N.packages()==s['packages'];V.C.equal(observe(),s['before'],'Inspected world unchanged')
            mi=U.load_asset(OLD_MI);origin=mi.get_editor_property('parent');signature,graph=W.graph_proof(N,origin);assert signature==s['signature']
            paths=[DEST+'/'+n for n in ('T_GroundBoundaryDistance','M_RockyRidge','MI_RockyRidge')];assert not any(U.EditorAssetLibrary.does_asset_exist(x) for x in paths)
            task=U.AssetImportTask();task.filename=str(HERE/'GroundBoundaryDistance.png');task.destination_path=DEST;task.destination_name='T_GroundBoundaryDistance';task.automated=True;task.save=False;task.replace_existing=False;task.factory=U.TextureFactory()
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);assert len(task.imported_object_paths)==1;texture=U.load_asset(task.imported_object_paths[0])
            texture.set_editor_property('srgb',False);texture.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_GRAYSCALE);texture.set_editor_property('mip_gen_settings',U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
            texture.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);texture.set_editor_property('address_y',U.TextureAddress.TA_CLAMP);texture.set_virtual_texture_streaming(False)
            U.SystemLibrary.execute_console_command(N.clean_world(False),'Editor.AsyncTextureCompilationFinishAll');assert [texture.blueprint_get_size_x(),texture.blueprint_get_size_y()]==[1024,1024];assert U.EditorAssetLibrary.save_loaded_asset(texture,False)
            parent=U.EditorAssetLibrary.duplicate_asset(origin.get_path_name(),paths[1]);node=next(n for n in E.get_material_expressions(parent) if n.get_name()==s['node']);assert node.get_editor_property('texture').get_path_name()==s['texture'];node.set_editor_property('texture',texture)
            sig,candidate=W.graph_proof(N,parent);expected=json.loads(json.dumps(graph).replace(origin.get_path_name(),parent.get_path_name()).replace(s['texture'],texture.get_path_name()));V.C.equal(candidate,expected,'Only one boundary texture changes in copied graph')
            errors=E.recompile_material(parent);assert errors is not None and not list(errors);assert U.EditorAssetLibrary.save_loaded_asset(parent,False)
            instance=U.EditorAssetLibrary.duplicate_asset(mi.get_path_name(),paths[2]);E.set_material_instance_parent(instance,parent);E.update_material_instance(instance);assert parameters(instance)==s['parameters'];assert U.EditorAssetLibrary.save_loaded_asset(instance,False)
            assert W.graph_proof(N,origin)[0]==signature;N.clean_world();V.C.equal(observe(),s['before'],'Unbound preparation preserves full world')
            after=N.packages();assert all(after[k]==v for k,v in s['packages'].items());added=sorted(set(after)-set(s['packages']));assert len(added)==3 and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
            s.update(candidate=instance.get_path_name(),candidate_signature=sig,packages=after);N.write(out/'source-graph.json',graph);N.write(out/'candidate-graph.json',candidate)
            r.update(result='CURRENT_GROUND_PREPARED_UNBOUND',candidate=s['candidate'],signature=sig,compile_errors=list(errors),packages={k:after[k] for k in added},parameters_exact=True)
        elif mode=='APPLY':
            N.clean_world();s=state();assert s.get('candidate') and not s.get('bound') and N.packages()==s['packages'];V.C.equal(observe(),s['before'],'Inspected clean world')
            candidate=U.load_asset(s['candidate'])
            with U.ScopedEditorTransaction('Preview soil boundary matched to current island'):
                for row in s['actors']:
                    c=U.load_object(None,row['component']);assert c.get_material(2).get_path_name()==row['material'];c.modify();c.set_material(2,candidate)
            s.update(bound=True,after=observe());assert_preview(s);zipped(out/'world-preview.json.gz',s['after']);N.write(out/'packages.json',s['packages'])
            r.update(result='CURRENT_GROUND_PREVIEW_UNSAVED',ground_slots=17,restore_required=True)
        elif mode=='CHECK':
            s=state();assert_preview(s);mi=U.load_asset(s['candidate']);assert W.graph_proof(N,mi.get_editor_property('parent'))[0]==s['candidate_signature'];assert parameters(mi)==s['parameters']
            r['preservation'],_=N.preserve_home(p,True);s['checked']=True
            r.update(result='CURRENT_GROUND_PREVIEW_CHECK_PASS',all822_plants_exact=True,terrain_water_jetty_home_exact=True,restore_required=True)
        else:
            s=state();assert_preview(s);assert set(N.module('assign_production_cockpit').dirty_package_names(U))<={N.MAP}
            gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(mapfile));N.clean_world();V.C.equal(observe(),s['before'],'Full saved world restored');assert N.packages()==s['packages'];setattr(U,STATE,None)
            r.update(result='CURRENT_GROUND_PREVIEW_RESTORED',map_sha256=N.sha(mapfile))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
