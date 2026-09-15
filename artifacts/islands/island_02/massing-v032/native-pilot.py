"""Retain qualified shore geometry, optical depth and six materials as complete V32/c23."""
from pathlib import Path
import copy,gc,gzip,json,os,re,shutil,traceback
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');SOURCE=Path(__file__).parent
CANOPY=SOURCE.parent/'canopy-v023';STATE='_island02_v32_integration'
OLD_MAP='a3c1ad55fd0914cd5820b3b9a141172c49115e525321dcb6b3030d9a06c7283e'
MAPFILE=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';MAPKEY='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
QUALIFIED=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa04-transition-apply-1/world.json.gz')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def zipped(p,v):p.write_bytes(gzip.compress(json.dumps(v).encode()))
def unzipped(p):return json.loads(gzip.decompress(Path(p).read_bytes()))

def main(N,mode,run_id):
    assert mode in ('INSPECT','SHADING_INSPECT','IMPORT','APPLY','CHECK','SAVE','AUDIT','RESTORE','VIEW_FLANK','VIEW_BEACH','VIEW_AERIAL','VIEW_ARCH','HOME_VIEW')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    U=N.U;V=N.module('make_navigation_scene');C=N.module('new_island_canopy_placement');W=N.module('new_island_water_native')
    p=read(SOURCE/'runtime-config.json');old=read(SOURCE.parent/'massing-v031/runtime-config.json');cp=read(CANOPY/'authoring-config.json')
    directory,manifest=N.source(p);terrain,plants=C.source(N,cp);rows=manifest['meshes'];names={r['name'] for r in rows};dest=p['native_directory']
    assert terrain==p and len(rows)==18 and plants['count']==822 and plants['changed_placement_ids']==[]
    assert manifest['source_sha256']=='ed77ddc0fdd87c364fabea01c04d518e6a8592977f077d982e6d1b8833b9c548'
    assert plants['source_sha256']=='7ba68c312512fec20e7f0867e347bfafb59c852e529ba9b63dcf244f309248ed'
    assert read(SOURCE/'bathymetry-equivalence.json')['result']=='QUALIFIED_SHORE_DEPTH_EXACT_ON_V32'
    shore=read(SOURCE/'shore-transition-config.json');depth=read(SOURCE/'water-shore-config.json')
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def actor(name):
        found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_'+name and isinstance(a,U.StaticMeshActor)]
        assert len(found)==1;return found[0]
    def path(folder,name):return folder+'/'+name+'.'+name
    def normalize(world,qualified=False):
        data=copy.deepcopy(world)
        for a in data['actors'].values():
            name=a['label'].removeprefix('Island02_')
            if name not in names:continue
            assert a['tags']==['island_02',p['actor_tag']];a['tags']=['island_02',old['actor_tag']]
            for c in a['components'].values():
                if c.get('mesh')!=path(dest,name):continue
                c['mesh']=path('/Game/SeaplaneVR/Islands/Island02/ShoreCap_V2','SM_Island02_ShoreCapV2_'+name[-2:]) if qualified and name.endswith(('_03','_04')) else path(old['native_directory'],name)
                if not qualified and name.endswith(('_03','_04')):
                    for slot,kind in ((0,'Limestone'),(1,'Sediment'),(3,'Sediment')):
                        for key in ('materials','override_materials'):
                            assert c[key][slot]==shore['materials'][kind]['material'];c[key][slot]=shore['materials'][kind]['source']
        if not qualified:
            component=W.recipe()['component'];row=data['actors'][component.rsplit('.',1)[0]]['components'][component]
            for key in ('materials','override_materials'):
                assert row[key]==[depth['candidate_material']];row[key]=[depth['input_material']]
        return data
    def assets():
        r['qualified_water']=N.module('new_island_water_shore_native').verify(N,U.load_asset(depth['candidate_parent']))
        result=N.module('new_island_shore_transition_native').targets(N,p,dict(local_shore_transition_config='scripts/game/new_island_shore_transition.json'))
        assert len(result)==6;return result
    def full_check():
        r['geometry']=N.verify_destination(p);N.write(out/'geometry.json',r['geometry'])
        world=N.clean_world(False);r['collision']=N.check_collision(world,p,out)
        r['canopy']=C.verify(N,cp,out);r['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
        r['water']=W.verify_optional(N,p,out);r['preservation'],_=N.preserve_home(p,True)
        assert r['preservation']['destination_actors']==41
        overrides=assets()
        for (name,role),mi in overrides.items():
            c=actor(name).static_mesh_component;slots=[i for i,s in enumerate(c.static_mesh.get_editor_property('static_materials')) if str(s.material_slot_name).lower().endswith(role)]
            assert len(slots)==1 and c.get_material(slots[0])==mi
        r['local_material_bindings']=len(overrides)
    def selectors():
        baseline=read(SOURCE/'selector-baseline.json')
        for name,digest in baseline.items():assert N.sha(ROOT/'scripts/game'/name)==digest,name
        return {name:(ROOT/'scripts/game'/name).read_bytes() for name in baseline}
    def activate():
        N.write(ROOT/'scripts/game/new_island_art_pipeline.json',dict(previous_config='massing-v031',candidate_config='massing-v032'))
        target=ROOT/'scripts/game/new_island_canopy_placement.py';before=target.read_bytes();oldline=b"CONFIG='../../artifacts/islands/island_02/canopy-v022/authoring-config.json'";assert before.count(oldline)==1
        target.write_bytes(before.replace(oldline,b"CONFIG='../../artifacts/islands/island_02/canopy-v023/authoring-config.json'"))
        for name in ('new_island_lagoon.json','new_island_surfaces.json'):
            target=ROOT/'scripts/game'/name;settings=read(target);settings['local_shore_transition_config']='scripts/game/new_island_shore_transition.json'
            if name=='new_island_lagoon.json':settings['terrain_config']=cp['terrain_config']
            N.write(target,settings)
        (ROOT/'scripts/game/new_island_water.json').write_bytes((SOURCE/'water-config.json').read_bytes())
    try:
        if mode.startswith('VIEW_') or mode=='HOME_VIEW':
            N.clean_world(False)
            if mode=='HOME_VIEW':r.update(W.home_view(N,out))
            else:
                views=read(ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(read(SOURCE.parent/'shore-cap-v002/native-config.json')['camera_overrides'])
                name={'VIEW_FLANK':'shore_flank','VIEW_BEACH':'beach_to_water','VIEW_AERIAL':'whole_island','VIEW_ARCH':'arch_passage'}[mode]
                p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
        elif mode=='SHADING_INSPECT':
            import runpy
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            before=observe();packages=N.packages()
            r['shading']=runpy.run_path(str(SOURCE/'verify-qualified-shading.py'))['inspect'](N)
            N.write(out/'shading-differences.json',r['shading'])
            V.C.equal(observe(),before,'Read-only shading inspection preserves full world');assert N.packages()==packages
            r['result']='QUALIFIED_SHADING_DIFFERENCES_INSPECTED'
        elif mode=='INSPECT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            selectors();r['geometry']=N.verify_destination(old);r['canopy']=C.verify(N,C.recipe(),out);r['preservation'],_=N.preserve_home(old,True)
            assets();r['selection']=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()]
            r['existing_destination_assets']=list(U.EditorAssetLibrary.list_assets(dest,True,False))
            zipped(out/'world-before.json.gz',observe());N.write(out/'packages-before.json',N.packages());r['result']='V32_BASELINE_AND_SAVED_STUDY_ASSETS_INSPECTED'
        elif mode=='IMPORT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            before=N.packages();world=observe();N.verify_destination(old);r['geometry']=[]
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
            added=sorted(set(after)-set(before));assert added and all(k.startswith(dest.removeprefix('/Game/')+'/') for k in added)
            N.clean_world();V.C.equal(observe(),world,'All imports preserve full world');r.update(result='V32_ALL18_SAVED_UNBOUND',new_packages=added)
        elif mode=='APPLY':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            N.verify_destination(old);C.verify(N,C.recipe(),out);N.preserve_home(old,True);overrides=assets()
            for row in rows:
                mesh=U.load_asset(dest+'/'+row['name']);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256'];N.verify_mesh(mesh,row,directory)
            import runpy
            r['qualified_shading']=runpy.run_path(str(SOURCE/'verify-qualified-shading.py'))['verify'](N)
            N.write(out/'qualified-shading.json',r['qualified_shading'])
            s=dict(pid=os.getpid(),before=observe(),packages=N.packages(),checked=False,originals=selectors());setattr(U,STATE,s)
            N.write(out/'packages-before.json',s['packages']);zipped(out/'world-before.json.gz',s['before']);shutil.copy2(MAPFILE,out/'L_IslandJourney_V1-before.umap')
            for name,data in s['originals'].items():(out/(name+'.before')).write_bytes(data)
            try:
                with U.ScopedEditorTransaction('Retain qualified shoreline geometry depth and sediment'):
                    for row in rows:
                        a=actor(row['name']);c=a.static_mesh_component;saved_overrides=list(c.get_editor_property('override_materials'))
                        a.modify();c.modify();c.set_static_mesh(U.load_asset(dest+'/'+row['name']));c.set_editor_property('override_materials',saved_overrides)
                        assert [str(t) for t in a.tags]==['island_02',old['actor_tag']];a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
                        for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
                            role=str(slot.material_slot_name).lower().removeprefix('island02_');mi=overrides.get((row['name'],role))
                            if mi:c.set_material(i,mi)
                    sea=U.load_object(None,W.recipe()['component']);sea.get_owner().modify();sea.modify();assert sea.get_material(0).get_path_name()==depth['input_material'];sea.set_material(0,U.load_asset(depth['candidate_material']))
                activate();V.C.equal(normalize(observe()),s['before'],'Only18 mesh paths/tags, six local materials and one water binding differ')
                V.C.equal(normalize(observe(),True),unzipped(QUALIFIED),'Exact qualified preview except canonical paths/tags')
                r.update(result='V32_APPLIED_AWAITING_CHECK',mesh_bindings=18,local_material_bindings=6,water_binding=1,plant_moves=0)
            finally:s['after']=observe();zipped(out/'world-preview.json.gz',s['after'])
        elif mode in ('CHECK','RESTORE','SAVE'):
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and N.packages()==s['packages'] and N.sha(MAPFILE)==OLD_MAP
            V.C.equal(observe(),s['after'],'Owned integration preview exact')
            if mode=='CHECK':
                full_check();V.C.equal(normalize(observe()),s['before'],'Only declared bindings');V.C.equal(normalize(observe(),True),unzipped(QUALIFIED),'Qualified scene exact')
                assert N.packages()==s['packages'];s['checked']=True;s['check']=str(out/'result.json');r.update(result='V32_CHECK_PASS',qualified_scene_exact=True)
            elif mode=='RESTORE':
                assert set(N.module('assign_production_cockpit').dirty_package_names(U))<={N.MAP}
                for name,data in s['originals'].items():(ROOT/'scripts/game'/name).write_bytes(data)
                gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE));N.clean_world();V.C.equal(observe(),s['before'],'Original full world restored')
                assert N.packages()==s['packages'];setattr(U,STATE,None);r['result']='V32_PREVIEW_EXACTLY_RESTORED'
            else:
                assert s['checked'] and read(SOURCE/'integration-review.json')['decision']=='RETAIN_QUALIFIED_SHORE_TRANSITION'
                assert N.module('new_island_canopy_placement').recipe()==cp
                assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level();N.clean_world()
                packages=N.packages();assert set(packages)==set(s['packages']) and all(packages[k]==v for k,v in s['packages'].items() if k!=MAPKEY)
                saved=N.sha(MAPFILE);gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE));N.clean_world()
                V.C.equal(observe(),s['after'],'Saved and reopened integrated world');assert N.packages()==packages
                N.write(SOURCE/'retention.json',dict(result='V32_C23_SAVED_REOPENED',map_sha256=saved,previous_map_sha256=OLD_MAP,source_sha256=manifest['source_sha256'],canopy_source_sha256=plants['source_sha256'],check=s['check'],save_run=run_id,qualified_scene_exact=True))
                N.write(SOURCE/'retained-packages.json',packages);zipped(SOURCE/'retained-world.json.gz',observe());setattr(U,STATE,None)
                r.update(result='V32_C23_SAVED_REOPENED',map_sha256=saved,all822_plants_exact=True)
        else:
            N.clean_world();assert not getattr(U,STATE,None);retained=read(SOURCE/'retention.json')
            assert N.sha(MAPFILE)==retained['map_sha256'] and N.packages()==read(SOURCE/'retained-packages.json')
            V.C.equal(observe(),unzipped(SOURCE/'retained-world.json.gz'),'Reopened retained full world')
            assert C.recipe()==cp and N.module('new_island_art_native').terrain_config('massing-v032',True)==p
            r['layers']=N.module('new_island_lagoon_native').surfaces(N,'AUDIT',out)
            r.update(result='V32_C23_RETENTION_AUDIT_PASS',map_sha256=retained['map_sha256'])
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
