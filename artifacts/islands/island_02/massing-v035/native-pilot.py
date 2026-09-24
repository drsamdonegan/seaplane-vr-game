"""Retain compact low shore, all822unchanged plants, matching depth and52shore material roles as complete V35/c26."""
from pathlib import Path
import copy,gc,gzip,json,os,re,shutil,traceback
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');SOURCE=Path(__file__).parent
CANOPY=SOURCE.parent/'canopy-v026';STATE='_island02_v35_integration'
OLD_MAP='44979cc7a4d89646e0f89ff453a65d1c0e23273641f5a79d31f1cadd6477ce50'
MAPFILE=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';MAPKEY='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
QUALIFIED=SOURCE.parent/'shoreline-cove-v002/qualified-world.json.gz'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def zipped(p,v):p.write_bytes(gzip.compress(json.dumps(v).encode()))
def unzipped(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def physical_colour(world):
    data=copy.deepcopy(world)
    a='/Game/SeaplaneVR/Maps/L_IslandJourney_V1.L_IslandJourney_V1:PersistentLevel.DirectionalLight_0'
    setting=data['actors'][a]['components'][a+'.LightComponent0']['lighting_settings']
    value=setting['light_color']
    assert re.fullmatch(r"<Struct 'Color' \(0x[0-9A-Fa-f]+\) \{b: 255, g: 255, r: 255, a: 255\}>",value)
    setting['light_color']={'b':255,'g':255,'r':255,'a':255}
    return data

def main(N,mode,run_id):
    assert mode in ('INSPECT','SHADING_INSPECT','IMPORT','APPLY','CHECK','SAVE','AUDIT','RESTORE','VIEW_FLANK','VIEW_INNER','VIEW_AERIAL','VIEW_ARCH','VIEW_WIDE','HOME_VIEW')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    U=N.U;V=N.module('make_navigation_scene');C=N.module('new_island_canopy_placement');W=N.module('new_island_water_native')
    p=read(SOURCE/'runtime-config.json');old=read(SOURCE.parent/'massing-v034/runtime-config.json');cp=read(CANOPY/'authoring-config.json')
    directory,manifest=N.source(p);terrain,plants=C.source(N,cp);rows=manifest['meshes'];names={r['name'] for r in rows};dest=p['native_directory']
    assert terrain==p and len(rows)==18 and plants['count']==822 and plants['changed_placement_ids']==[]
    assert manifest['source_sha256']==read(SOURCE/'integration-pins.json')['terrain_source_sha256']
    assert plants['source_sha256']==read(SOURCE/'integration-pins.json')['canopy_source_sha256']
    assert N.sha(QUALIFIED)==read(SOURCE/'integration-pins.json')['qualified_world_sha256']
    assert read(SOURCE/'bathymetry-equivalence.json')['result']=='QUALIFIED_SHORE_COVE_DEPTH_EXACT_ON_V35'
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def actor(name):
        found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_'+name and isinstance(a,U.StaticMeshActor)]
        assert len(found)==1;return found[0]
    def path(folder,name):return folder+'/'+name+'.'+name
    def normalize(world,qualified=False):
        data=copy.deepcopy(world);s=getattr(U,STATE,None)
        changed={r['name']:r['native_name'] for r in read(SOURCE.parent/'shoreline-cove-v001/export-manifest.json')['meshes']}
        for key,a in data['actors'].items():
            name=a['label'].removeprefix('Island02_')
            if name in names:
                assert a['tags']==['island_02',p['actor_tag']];a['tags']=['island_02',old['actor_tag']]
                for c in a['components'].values():
                    if c.get('mesh')==path(dest,name):
                        c['mesh']=path('/Game/SeaplaneVR/Islands/Island02/ShorelineCove_V1',changed[name]) if qualified and name in changed else path(old['native_directory'],name)
            if not qualified:
                for component,c in a['components'].items():
                    if component in s['plant_components']:
                        original=s['before']['actors'][key]['components'][component]
                        for index in s['plant_components'][component]:c['instance_local_transforms'][index]=original['instance_local_transforms'][index]
                        c['instance_transforms_sha256']=V.C.digest(c['instance_local_transforms'])
        if not qualified:
            rows=read(SOURCE.parent/'shoreline-cove-v001/material-inspection-v2.json')['rows']
            for row in rows:
                c=data['actors'][row['actor']]['components'][row['component']]
                original=s['before']['actors'][row['actor']]['components'][row['component']]
                want='/Game/SeaplaneVR/Islands/Island02/ShorelineCoveTransition_V2/MI_'+row['kind']+'.MI_'+row['kind']
                for field in ('materials','override_materials'):
                    assert c[field][row['slot']]==want;c[field][row['slot']]=original[field][row['slot']]
            water=read(SOURCE/'water-config.json');component=water['component'];key=component.rsplit('.',1)[0]
            original=s['before']['actors'][key]['components'][component];c=data['actors'][key]['components'][component]
            baseline=read(SOURCE/'new_island_water.json.before')
            for field in ('materials','override_materials'):
                assert c[field]==[W.full(water['candidate_material'])] and original[field]==[W.full(baseline['candidate_material'])]
                c[field]=original[field]
        return data
    def full_check():
        r['geometry']=N.verify_destination(p);N.write(out/'geometry.json',r['geometry'])
        world=N.clean_world(False);r['collision']=N.check_collision(world,p,out)
        r['canopy']=C.verify(N,cp,out);r['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
        r['water']=W.verify_optional(N,p,out);r['preservation'],_=N.preserve_home(p,True)
        assert r['preservation']['destination_actors']==41
        targets=N.module('new_island_shore_transition_native').targets(N,p,dict(local_shore_transition_config='scripts/game/new_island_shore_transition.json'))
        assert len(targets)==52
        for (name,role),mi in targets.items():
            c=actor(name).static_mesh_component;slots=[i for i,s in enumerate(c.static_mesh.get_editor_property('static_materials')) if str(s.material_slot_name).lower().endswith(role)]
            assert len(slots)==1 and c.get_material(slots[0])==mi
        r['local_material_bindings']=len(targets)
    def selectors():
        baseline=read(SOURCE/'selector-baseline.json')
        for name,digest in baseline.items():assert N.sha(ROOT/'scripts/game'/name)==digest,name
        return {name:(ROOT/'scripts/game'/name).read_bytes() for name in baseline}
    def activate():
        N.write(ROOT/'scripts/game/new_island_art_pipeline.json',dict(previous_config='massing-v034',candidate_config='massing-v035'))
        target=ROOT/'scripts/game/new_island_canopy_placement.py';before=target.read_bytes();oldline=b"CONFIG='../../artifacts/islands/island_02/canopy-v025/authoring-config.json'";assert before.count(oldline)==1
        target.write_bytes(before.replace(oldline,b"CONFIG='../../artifacts/islands/island_02/canopy-v026/authoring-config.json'"))
        target=ROOT/'scripts/game/new_island_lagoon.json';settings=read(target);settings['terrain_config']=cp['terrain_config'];N.write(target,settings)
        for a,b in [('shore-transition-config.json','new_island_shore_transition.json'),('water-shore-config.json','new_island_water_shore.json'),('water-config.json','new_island_water.json')]:
            (ROOT/'scripts/game'/b).write_bytes((SOURCE/a).read_bytes())
    try:
        if mode.startswith('VIEW_') or mode=='HOME_VIEW':
            N.clean_world(False)
            if mode=='HOME_VIEW':r.update(W.home_view(N,out))
            else:
                views=read(ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(read(SOURCE.parent/'shoreline-cove-v001/native-config.json')['camera_overrides'])
                name={'VIEW_FLANK':'shore_flank','VIEW_INNER':'inner_wall','VIEW_AERIAL':'whole_island','VIEW_ARCH':'arch_passage','VIEW_WIDE':'whole_lagoon'}[mode]
                p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
        elif mode=='SHADING_INSPECT':
            import runpy
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            before=observe();packages=N.packages();r['shading']=runpy.run_path(str(SOURCE/'verify-qualified-shading.py'))['inspect'](N)
            V.C.equal(observe(),before,'Read-only shading inspection preserves full world');assert N.packages()==packages;r['result']='QUALIFIED_SHADING_DIFFERENCES_INSPECTED'
        elif mode=='INSPECT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            selectors();r['geometry']=N.verify_destination(old);r['canopy']=C.verify(N,C.recipe(),out);r['preservation'],_=N.preserve_home(old,True)
            r['water']=W.verify_optional(N,old,out)
            r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            r['existing_destination_assets']=list(U.EditorAssetLibrary.list_assets(dest,True,False))
            zipped(out/'world-before.json.gz',observe());N.write(out/'packages-before.json',N.packages());r['result']='V35_BASELINE_AND_QUALIFIED_STUDY_INSPECTED'
        elif mode=='IMPORT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            before=N.packages();world=observe();r['geometry']=[]
            for row in rows:
                asset_path=dest+'/'+row['name'];assert not U.EditorAssetLibrary.does_asset_exist(asset_path),'Fresh import only; inspect partial output before retry'
                original=actor(row['name']).static_mesh_component.static_mesh
                I=N.module('import_s21');I.FBX=str(directory/(row['name']+'.fbx'));I.DEST=dest
                override,settings=I.get_fbx_pipeline();I.import_fbx(override)
                mesh=U.load_asset(asset_path);assert isinstance(mesh,U.StaticMesh)
                assert Path(mesh.get_editor_property('asset_import_data').get_first_filename()).resolve()==(directory/(row['name']+'.fbx')).resolve()
                assert [str(s.material_slot_name) for s in mesh.get_editor_property('static_materials')]==[str(s.material_slot_name) for s in original.get_editor_property('static_materials')]
                body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
                sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)
                for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(k,v)
                sub.set_lod_build_settings(mesh,0,build)
                for i,s in enumerate(original.get_editor_property('static_materials')):mesh.set_material(i,s.material_interface)
                U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256'])
                assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);r['geometry'].append(N.verify_mesh(mesh,row,directory))
            after=N.packages();assert all(after.get(k)==v for k,v in before.items())
            added=sorted(set(after)-set(before));assert len(added)==22 and all(k.startswith(dest.removeprefix('/Game/')+'/') for k in added)
            N.clean_world();V.C.equal(observe(),world,'Imports preserve full world');r.update(result='V35_ALL18_SAVED_UNBOUND',new_packages=added)
        elif mode=='APPLY':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            selectors();import runpy
            r['qualified_shading']=runpy.run_path(str(SOURCE/'verify-qualified-shading.py'))['verify'](N);N.write(out/'qualified-shading.json',r['qualified_shading'])
            for row in rows:
                mesh=U.load_asset(dest+'/'+row['name']);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
            s=dict(pid=os.getpid(),before=observe(),packages=N.packages(),checked=False,originals=selectors(),plant_components={});setattr(U,STATE,s)
            N.write(out/'packages-before.json',s['packages']);zipped(out/'world-before.json.gz',s['before']);shutil.copy2(MAPFILE,out/'L_IslandJourney_V1-before.umap')
            for name,data in s['originals'].items():(out/(name+'.before')).write_bytes(data)
            try:
                with U.ScopedEditorTransaction('Retain qualified compact beach and connected shore'):
                    for row in rows:
                        a=actor(row['name']);c=a.static_mesh_component;overrides=list(c.get_editor_property('override_materials'))
                        a.modify();c.modify();c.set_static_mesh(U.load_asset(dest+'/'+row['name']));c.set_editor_property('override_materials',overrides)
                        assert [str(t) for t in a.tags]==['island_02',old['actor_tag']];a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
                    shore=read(SOURCE/'shore-transition-config.json')
                    for row in shore['bindings']:
                        c=actor(row['mesh']).static_mesh_component
                        slots=[i for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')) if str(slot.material_slot_name)=='Island02_'+row['role']]
                        assert len(slots)==1;c.modify();c.set_material(slots[0],U.load_asset(shore['materials'][row['kind']]['material']))
                    water=read(SOURCE/'water-config.json');sea=U.load_object(None,water['component'])
                    assert sea.get_material(0).get_path_name()==W.full(read(SOURCE/'new_island_water.json.before')['candidate_material'])
                    sea.modify();sea.set_material(0,U.load_asset(water['candidate_material']))
                activate();V.C.equal(normalize(observe()),s['before'],'Only18 mesh paths/tags,52shore roles and shared depth differ; all822plants exact')
                V.C.equal(physical_colour(normalize(observe(),True)),physical_colour(unzipped(QUALIFIED)),'Exact qualified preview except canonical paths/tags and Color address')
                r.update(result='V35_APPLIED_AWAITING_CHECK',mesh_bindings=18,plant_moves=0)
            finally:s['after']=observe();zipped(out/'world-preview.json.gz',s['after'])
        elif mode in ('CHECK','RESTORE','SAVE'):
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and N.packages()==s['packages'] and N.sha(MAPFILE)==OLD_MAP
            V.C.equal(observe(),s['after'],'Owned integration preview exact')
            if mode=='CHECK':
                full_check();V.C.equal(normalize(observe()),s['before'],'Only declared bindings');assert N.packages()==s['packages']
                s['checked']=True;s['check']=str(out/'result.json');r.update(result='V35_CHECK_PASS',qualified_scene_exact=True)
            elif mode=='RESTORE':
                assert set(N.module('assign_production_cockpit').dirty_package_names(U))<={N.MAP}
                for name,data in s['originals'].items():(ROOT/'scripts/game'/name).write_bytes(data)
                gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE));N.clean_world();V.C.equal(observe(),s['before'],'Original full world restored')
                assert N.packages()==s['packages'];setattr(U,STATE,None);r['result']='V35_PREVIEW_EXACTLY_RESTORED'
            else:
                assert s['checked'] and read(SOURCE/'integration-review.json')['decision']=='RETAIN_QUALIFIED_COMPACT_SHORE_COVE'
                assert C.recipe()==cp
                assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level();N.clean_world()
                packages=N.packages();assert set(packages)==set(s['packages']) and all(packages[k]==v for k,v in s['packages'].items() if k!=MAPKEY)
                saved=N.sha(MAPFILE);gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE));N.clean_world()
                V.C.equal(observe(),s['after'],'Saved and reopened integrated world');assert N.packages()==packages
                N.write(SOURCE/'retention.json',dict(result='V35_C26_SAVED_REOPENED',map_sha256=saved,previous_map_sha256=OLD_MAP,source_sha256=manifest['source_sha256'],canopy_source_sha256=plants['source_sha256'],check=s['check'],save_run=run_id,qualified_scene_exact=True))
                N.write(SOURCE/'retained-packages.json',packages);zipped(SOURCE/'retained-world.json.gz',observe());setattr(U,STATE,None)
                r.update(result='V35_C26_SAVED_REOPENED',map_sha256=saved,all822_plants_exact=True)
        else:
            N.clean_world();assert not getattr(U,STATE,None);retained=read(SOURCE/'retention.json')
            assert N.sha(MAPFILE)==retained['map_sha256'] and N.packages()==read(SOURCE/'retained-packages.json')
            V.C.equal(observe(),unzipped(SOURCE/'retained-world.json.gz'),'Reopened retained full world')
            assert C.recipe()==cp and N.module('new_island_art_native').terrain_config('massing-v035',True)==p
            r['layers']=N.module('new_island_lagoon_native').surfaces(N,'AUDIT',out)
            r.update(result='V35_C26_RETENTION_AUDIT_PASS',map_sha256=retained['map_sha256'])
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
