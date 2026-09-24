"""Serial Unreal MCP: integrate qualified V24 geometry and GroundFeatherV2 as complete V30/canopy-v021."""
from pathlib import Path
import gc,gzip,json,math,os,re,shutil,traceback

STATE='_island02_v30_integration'
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
SOURCE=ROOT/'artifacts/islands/island_02/massing-v030'
CANOPY=ROOT/'artifacts/islands/island_02/canopy-v021'
CONTROL=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-outcrop-integration-1')
OLD_MAP='cf7b83bf870c62dc85a1b2108fcc00e9be6a23a2430315dc9462d4f47f0ddf4c'
MAPFILE=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
MAPKEY='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
QUALIFIED=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-rim-v25-bind-1/world-qualified-preview.json.gz')

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write_gzip(path,data):path.write_bytes(gzip.compress(json.dumps(data).encode()))

def overwrite_existing(path,data):
    old=path.read_bytes()
    assert len(data)<=len(old),'Keep C writes within previously allocated content'
    with path.open('r+b') as f:f.write(data);f.truncate()
    assert path.read_bytes()==data

def main(N,mode,run_id):
    assert mode in ('SURFACE_INSPECT','SURFACE_PREPARE','INSPECT','IMPORT_STATUS','IMPORT','APPLY','CHECK','SAVE','RESTORE','AUDIT','VIEW_INNER','VIEW_AERIAL','VIEW_ARCH')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    U=N.U;V=N.module('make_navigation_scene');C=N.module('new_island_canopy_placement')
    p=read(SOURCE/'runtime-config.json');old=read(ROOT/'artifacts/islands/island_02/massing-v029/runtime-config.json');cp=read(CANOPY/'authoring-config.json')
    directory,manifest=N.source(p);terrain,plants=C.source(N,cp)
    assert manifest['source_sha256']=='78ce37dfc7b5e2158f75ba3c04d8653a110fe342ec8f9a897ceeebb40972dbb8'
    assert plants['source_sha256']=='b2d43575d3e058c6a36f4003a7db7dcce4ce3b780ddd43e1842a4cfd8d2f7b37'
    assert terrain==p and read(SOURCE/'bathymetry-equivalence.json')['result']=='V29_BATHYMETRY_EXACT_ON_V30'
    qualified_names={r['name']:r['native_name'] for r in read(SOURCE.parent/'rim-v024/export-manifest.json')['meshes']}
    surfaces=__import__('runpy').run_path(str(SOURCE/'surfaces.py'))
    rows=manifest['meshes'];names={r['name'] for r in rows};moves=set(cp['reprojection']['changed_placement_ids'])
    assert len(rows)==18 and plants['count']==822 and len(moves)==30
    dest=p['native_directory'];F=N.module('place_foliage_rollout')
    result=dict(mode=mode,pid=os.getpid(),result='FAIL',helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def actor(name):
        found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_'+name and isinstance(a,U.StaticMeshActor)]
        assert len(found)==1;return found[0]
    def native_path(folder,name):return folder+'/'+name+'.'+name
    def plant_components():
        found={}
        for a in C.actors(N):
            proto=a.get_actor_label().removeprefix('Island02_Canopy_');c=F.live_hism(a)
            indices=[i for i,row in enumerate([x for x in plants['placements'] if x['prototype']==proto]) if row['id'] in moves]
            if indices:found[c.get_path_name()]=indices
        return found
    def normalized(world,before=None,qualified=False):
        data=json.loads(json.dumps(world));changed=plant_components() if before else {}
        for key,a in data['actors'].items():
            name=a['label'].removeprefix('Island02_')
            if name in names:
                assert a['tags']==['island_02',p['actor_tag']]
                a['tags']=['island_02',old['actor_tag']]
            for component,c in a['components'].items():
                if c.get('mesh','').startswith(dest+'/'):
                    mesh=c['mesh'].split('/')[-1].split('.')[0];assert mesh in names
                    c['mesh']=(native_path('/Game/SeaplaneVR/Islands/Island02/Rim_V24',qualified_names[mesh])
                               if qualified and mesh in p['qualified_snapshot']['changed_meshes'] else native_path(old['native_directory'],mesh))
                if component in changed:
                    previous=before['actors'][key]['components'][component]
                    for i in changed[component]:c['instance_local_transforms'][i]=previous['instance_local_transforms'][i]
                    c['instance_transforms_sha256']=V.C.digest(c['instance_local_transforms'])
        return surfaces['normalize'](data,qualified)
    def full_check():
        geometry=N.verify_destination(p);N.write(out/'geometry.json',geometry)
        world=N.clean_world(False)
        result['collision']=N.check_collision(world,p,out)
        result['canopy']=C.verify(N,cp,out)
        result['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
        result['water']=N.module('new_island_water_native').verify_optional(N,p,out)
        result['preservation'],_=N.preserve_home(p,True)
        assert result['preservation']['destination_actors']==41
        result['geometry']=geometry
    try:
        if mode.startswith('SURFACE_'):
            result.update(surfaces['main'](N,mode,out))
        elif mode.startswith('VIEW_'):
            N.clean_world(False);views=read(ROOT/'scripts/game/new_island_art_views.json')['views']
            name={'VIEW_INNER':'inner_wall','VIEW_AERIAL':'whole_island','VIEW_ARCH':'arch_passage'}[mode]
            p['review_cameras_local_m']=views;result.update(N.capture_view(p,out,name));result['view_definition']=views[name]
        elif mode=='IMPORT_STATUS':
            assert N.sha(MAPFILE)==OLD_MAP
            found=[]
            for row in rows:
                path=dest+'/'+row['name'];mesh=U.load_asset(path) if U.EditorAssetLibrary.does_asset_exist(path) else None
                found.append(dict(name=row['name'],exists=bool(mesh),source_tag=U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256') if mesh else None,
                    derived_from=U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.DerivedFrom') if mesh else None,expected=row['fbx_sha256']))
            result.update(result='V30_PARTIAL_IMPORT_INSPECTED',assets=found,dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())])
        elif mode=='INSPECT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            result['geometry']=N.verify_destination(old);result['canopy']=C.verify(N,C.recipe(),out)
            result['preservation'],_=N.preserve_home(old,True);write_gzip(out/'world-before.json.gz',observe())
            assert MAPFILE.resolve().is_relative_to(Path('D:/SeaplaneVR-Authoring/new-island/runtime-maps-v28'))
            result.update(result='V30_BASELINE_INSPECTED',map_storage=str(MAPFILE.resolve()),source_sha256=manifest['source_sha256'])
        elif mode=='IMPORT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            before=N.packages();world_before=observe();N.verify_destination(old)
            for row in rows:
                if not row['copied_exact_v29']:continue
                src=old['native_directory']+'/'+row['name'];dst=dest+'/'+row['name'];mesh=U.load_asset(src)
                assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
                if U.EditorAssetLibrary.does_asset_exist(dst):
                    copy=U.load_asset(dst)
                    assert U.EditorAssetLibrary.get_metadata_tag(copy,'SeaplaneVR.DerivedFrom')==mesh.get_path_name()
                    assert U.EditorAssetLibrary.get_metadata_tag(copy,'SeaplaneVR.SourceFbxSha256') in ('',row['fbx_sha256'])
                else:
                    copy=U.EditorAssetLibrary.duplicate_asset(src,dst);assert copy
                    U.EditorAssetLibrary.set_metadata_tag(copy,'SeaplaneVR.DerivedFrom',mesh.get_path_name())
                # Package metadata is not copied by duplicate_asset. Establish it from
                # the checked original and byte-identical source FBX, then verify geometry.
                U.EditorAssetLibrary.set_metadata_tag(copy,'SeaplaneVR.IslandId','island_02')
                U.EditorAssetLibrary.set_metadata_tag(copy,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256'])
                assert U.EditorAssetLibrary.save_loaded_asset(copy,False)
            result.update(N.import_meshes(p,out,False))
            owned=U.EditorAssetLibrary.list_assets(dest,recursive=True,include_folder=False)
            for path in owned:
                asset=U.load_asset(path);assert asset and U.EditorAssetLibrary.save_loaded_asset(asset,False)
            after=N.packages();assert all(after.get(k)==v for k,v in before.items() if not k.startswith(dest.removeprefix('/Game/')+'/'))
            added=sorted(set(after)-set(before));assert added and all(k.startswith(dest.removeprefix('/Game/')+'/') for k in added)
            N.clean_world();V.C.equal(observe(),world_before,'Native assets leave complete world unchanged')
            result.update(result='V30_ALL18_NATIVE_ASSETS_SAVED_UNBOUND',new_packages=added)
        elif mode=='APPLY':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            N.verify_destination(old);C.verify(N,C.recipe(),out);N.preserve_home(old,True)
            surfaces['verify_ready'](N)
            for row in rows:
                mesh=U.load_asset(dest+'/'+row['name']);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
                N.verify_mesh(mesh,row,directory)
            state=dict(pid=os.getpid(),before=observe(),packages=N.packages(),checked=False);setattr(U,STATE,state)
            N.write(out/'packages-before.json',state['packages']);write_gzip(out/'world-before.json.gz',state['before'])
            shutil.copyfile(MAPFILE,out/'L_IslandJourney_V1-before.umap')
            try:
                with U.ScopedEditorTransaction('Integrate qualified limestone and supported natural plants'):
                    for row in rows:
                        a=actor(row['name']);c=a.static_mesh_component;materials=list(c.get_materials())
                        c.set_static_mesh(U.load_asset(dest+'/'+row['name']))
                        for i,material in enumerate(materials):c.set_material(i,material)
                        assert [str(t) for t in a.tags]==['island_02',old['actor_tag']]
                        a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
                    surfaces['bind'](N)
                    for a in C.actors(N):
                        proto=a.get_actor_label().removeprefix('Island02_Canopy_');c=F.live_hism(a)
                        for i,row in enumerate([x for x in plants['placements'] if x['prototype']==proto]):
                            if row['id'] in moves:assert c.update_instance_transform(i,C.transform(N,p,row),True,True,True)
                result.update(result='V30_APPLIED_AWAITING_SETTLED_CHECK',terrain_bindings=18,geometry_changes=2,plant_translations=30)
            finally:
                state['after']=observe();write_gzip(out/'world-preview.json.gz',state['after'])
        elif mode=='CHECK':
            state=getattr(U,STATE,None);assert state and state['pid']==os.getpid() and N.packages()==state['packages'] and N.sha(MAPFILE)==OLD_MAP
            V.C.equal(observe(),state['after'],'Owned integration before deferred check')
            full_check()
            current=observe();V.C.equal(normalized(current,state['before']),state['before'],'Only18 mesh bindings/tags and30 supported plant translations plus34 surface bindings differ')
            qualified=json.loads(gzip.decompress(QUALIFIED.read_bytes()))
            V.C.equal(normalized(current,qualified=True),qualified,'Integrated scene matches qualified V24/GroundFeatherV2 scene except canonical asset paths/tags')
            assert N.packages()==state['packages'];state['checked']=True
            state['qualification_receipt']=str(out/'result.json')
            result.update(result='V30_INTEGRATION_CHECK_PASS',qualified_scene_equivalent=True,retained=False)
        elif mode=='SAVE':
            state=getattr(U,STATE,None);assert state and state['pid']==os.getpid() and state['checked']
            assert N.packages()==state['packages'] and N.sha(MAPFILE)==OLD_MAP
            V.C.equal(observe(),state['after'],'Reviewed integrated world before save')
            assert MAPFILE.resolve().parent==Path('D:/SeaplaneVR-Authoring/new-island/runtime-maps-v28')
            assert shutil.disk_usage(MAPFILE.resolve().parent).free>256*1024*1024
            pipeline=ROOT/'scripts/game/new_island_art_pipeline.json';placement=ROOT/'scripts/game/new_island_canopy_placement.py'
            lagoon=ROOT/'scripts/game/new_island_lagoon.json'
            surface_file=ROOT/'scripts/game/new_island_surfaces.json'
            originals={path:path.read_bytes() for path in (pipeline,placement,lagoon,surface_file)}
            assert read(surface_file)==read(ROOT/'scripts/game/new_island_surfaces_v7.json')
            for path,data in originals.items():(out/(path.name+'.before')).write_bytes(data)
            assert read(pipeline)==dict(previous_config='massing-v028',candidate_config='massing-v029')
            assert b"CONFIG='../../artifacts/islands/island_02/canopy-v020/authoring-config.json'" in originals[placement]
            new_lagoon=read(lagoon);assert new_lagoon['terrain_config']=='../../artifacts/islands/island_02/massing-v029/runtime-config.json'
            new_lagoon['terrain_config']=cp['terrain_config']
            try:
                overwrite_existing(pipeline,(json.dumps(dict(previous_config='massing-v029',candidate_config='massing-v030'),separators=(',',':'))+'\n').encode())
                overwrite_existing(placement,originals[placement].replace(b"CONFIG='../../artifacts/islands/island_02/canopy-v020/authoring-config.json'",b"CONFIG='../../artifacts/islands/island_02/canopy-v021/authoring-config.json'"))
                overwrite_existing(lagoon,(json.dumps(new_lagoon,separators=(',',':'))+'\n').encode())
                overwrite_existing(surface_file,(json.dumps(read(SOURCE/'surface-config.json'),separators=(',',':'))+'\n').encode())
                assert N.module('new_island_art_native').terrain_config('massing-v030',True)==p
                fresh_c=N.module('new_island_canopy_placement');assert fresh_c.recipe()==cp and fresh_c.source(N,cp)[0]==p
                N.write(out/'selectors-before-save.json',dict(paths={str(path):N.sha(path) for path in originals},check=state['qualification_receipt']))
                assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level(),'Map save failed'
                N.clean_world();after=N.packages()
                assert set(after)==set(state['packages']) and all(after[k]==v for k,v in state['packages'].items() if k!=MAPKEY)
                V.C.equal(observe(),state['after'],'Saving preserves integrated world')
                result.update(result='V30_AND_CANOPY21_SAVED',map_sha256=N.sha(MAPFILE),source_sha256=manifest['source_sha256'],
                              canopy_source_sha256=plants['source_sha256'],qualified_scene_equivalent=True,selectors={str(path):N.sha(path) for path in originals})
                write_gzip(out/'world-retained.json.gz',observe());N.write(out/'packages.json',after)
                N.write(CONTROL/'RETENTION.json',dict(result='RETAINED_PENDING_FRESH_AUDIT',map_sha256=result['map_sha256'],run=run_id,world=str(out/'world-retained.json.gz'),packages=str(out/'packages.json')))
                setattr(U,STATE,None)
            except Exception:
                if N.sha(MAPFILE)==OLD_MAP:
                    for path,data in originals.items():
                        # Existing files still retain their allocated clusters after smaller writes.
                        with path.open('r+b') as f:f.write(data);f.truncate()
                        assert path.read_bytes()==data
                raise
        elif mode=='RESTORE':
            state=getattr(U,STATE,None);assert state and state['pid']==os.getpid() and N.sha(MAPFILE)==OLD_MAP
            assert N.packages()==state['packages'];V.C.equal(observe(),state['after'],'Owned preview before restoration')
            dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
            assert all(x==N.MAP for x in dirty);gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE))
            N.clean_world();V.C.equal(observe(),state['before'],'Original saved world restored');assert N.packages()==state['packages']
            result['canopy']=C.verify(N,C.recipe(),out);setattr(U,STATE,None);result.update(result='V30_PREVIEW_EXACTLY_RESTORED',map_sha256=OLD_MAP)
        elif mode=='AUDIT':
            retention=read(CONTROL/'RETENTION.json');assert N.sha(MAPFILE)==retention['map_sha256'] and not getattr(U,STATE,None)
            N.clean_world();assert C.recipe()==cp and N.module('new_island_art_native').terrain_config('massing-v030',True)==p
            assert N.packages()==read(retention['packages'])
            V.C.equal(observe(),json.loads(gzip.decompress(Path(retention['world']).read_bytes())), 'Fresh world matches retained integration')
            result['layers']=N.module('new_island_lagoon_native').surfaces(N,'AUDIT',out)
            result.update(result='V30_CANOPY21_FRESH_AUDIT_PASS',map_sha256=retention['map_sha256'])
        N.write(out/'result.json',result);return json.dumps(result)
    except Exception:
        result.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)),current_map_sha256=N.sha(MAPFILE))
        N.write(out/'result.json',result);raise
