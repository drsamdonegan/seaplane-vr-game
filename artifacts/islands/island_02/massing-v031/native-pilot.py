"""Serial MCP integration of the qualified closure repair as complete V31/c22."""
from pathlib import Path
import gc,gzip,json,os,re,shutil,traceback
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');SOURCE=Path(__file__).parent
CANOPY=SOURCE.parent/'canopy-v022';STATE='_island02_v31_integration'
OLD_MAP='853fad484281f4d7f5a79906acf42b629b2e8577f369407ee1752748c4e3e4bc'
MAPFILE=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
MAPKEY='SeaplaneVR/Maps/L_IslandJourney_V1.umap'
QUALIFIED=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa04-shore-contact-apply-1/world-preview.json.gz')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def zipped(path,value):path.write_bytes(gzip.compress(json.dumps(value).encode()))
def unzipped(path):return json.loads(gzip.decompress(Path(path).read_bytes()))

def main(N,mode,run_id):
    assert mode in ('INSPECT','IMPORT','APPLY','CHECK','SAVE','AUDIT','RESTORE','VIEW_FLANK','VIEW_BEACH','VIEW_AERIAL','VIEW_ARCH')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    U=N.U;V=N.module('make_navigation_scene');C=N.module('new_island_canopy_placement')
    p=read(SOURCE/'runtime-config.json');old=read(SOURCE.parent/'massing-v030/runtime-config.json');cp=read(CANOPY/'authoring-config.json')
    directory,manifest=N.source(p);terrain,plants=C.source(N,cp);rows=manifest['meshes'];names={r['name'] for r in rows};dest=p['native_directory']
    assert terrain==p and len(rows)==18 and plants['count']==822 and plants['changed_placement_ids']==[]
    assert manifest['source_sha256']=='269aa6f35621cfac27445d14ff4181bfa9393f853c1afaf20432eb57e6460348'
    assert plants['source_sha256']=='f6f221bcfd4129b13932e0033562b17cf575c080bfe13351157c3915c3330468'
    assert read(SOURCE/'bathymetry-equivalence.json')['result']=='V30_BATHYMETRY_EXACT_ON_V31'
    qualified={r['name']:r['native_name'] for r in read(SOURCE.parent/'shore-contact-v001/export-manifest.json')['meshes']}
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def actor(name):
        found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_'+name and isinstance(a,U.StaticMeshActor)]
        assert len(found)==1;return found[0]
    def path(folder,name):return folder+'/'+name+'.'+name
    def normalize(world,use_qualified=False):
        data=json.loads(json.dumps(world))
        for a in data['actors'].values():
            name=a['label'].removeprefix('Island02_')
            if name not in names:continue
            assert a['tags']==['island_02',p['actor_tag']];a['tags']=['island_02',old['actor_tag']]
            for c in a['components'].values():
                if c.get('mesh')==path(dest,name):
                    c['mesh']=path('/Game/SeaplaneVR/Islands/Island02/ShoreContact_V1',qualified[name]) if use_qualified and name in qualified else path(old['native_directory'],name)
        return data
    def full_check():
        r['geometry']=N.verify_destination(p);N.write(out/'geometry.json',r['geometry'])
        world=N.clean_world(False);r['collision']=N.check_collision(world,p,out)
        r['canopy']=C.verify(N,cp,out);r['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
        r['water']=N.module('new_island_water_native').verify_optional(N,p,out);r['preservation'],_=N.preserve_home(p,True)
        assert r['preservation']['destination_actors']==41
    try:
        if mode.startswith('VIEW_'):
            N.clean_world(False);views=read(ROOT/'scripts/game/new_island_art_views.json')['views']
            views.update(read(SOURCE.parent/'shore-contact-v001/native-config.json')['camera_overrides'])
            name={'VIEW_FLANK':'shore_flank','VIEW_BEACH':'beach_to_water','VIEW_AERIAL':'whole_island','VIEW_ARCH':'arch_passage'}[mode]
            p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
        elif mode=='INSPECT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            r['geometry']=N.verify_destination(old);r['canopy']=C.verify(N,C.recipe(),out);r['preservation'],_=N.preserve_home(old,True)
            rejected=[]
            for row in rows:
                if row['name'] not in qualified:continue
                try:N.verify_mesh(actor(row['name']).static_mesh_component.static_mesh,row,directory)
                except RuntimeError as error:
                    assert str(error)=='Triangle connectivity differs: '+row['name'];rejected.append(row['name'])
                else:raise AssertionError('Old folded closure passed the repaired connectivity guard')
            assert len(rejected)==10;r['stale_closure_connectivity_rejected']=rejected
            zipped(out/'world-before.json.gz',observe());N.write(out/'packages-before.json',N.packages());r['result']='V31_BASELINE_INSPECTED'
        elif mode=='IMPORT':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            before=N.packages();world=observe();N.verify_destination(old)
            r['geometry']=[]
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
            N.clean_world();V.C.equal(observe(),world,'All imports preserve full world');r.update(result='V31_ALL18_SAVED_UNBOUND',new_packages=added)
        elif mode=='APPLY':
            N.clean_world();assert N.sha(MAPFILE)==OLD_MAP and not getattr(U,STATE,None)
            N.verify_destination(old);C.verify(N,C.recipe(),out);N.preserve_home(old,True)
            for row in rows:
                mesh=U.load_asset(dest+'/'+row['name']);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256'];N.verify_mesh(mesh,row,directory)
            s=dict(pid=os.getpid(),before=observe(),packages=N.packages(),checked=False);setattr(U,STATE,s)
            N.write(out/'packages-before.json',s['packages']);zipped(out/'world-before.json.gz',s['before']);shutil.copy2(MAPFILE,out/'L_IslandJourney_V1-before.umap')
            try:
                with U.ScopedEditorTransaction('Integrate qualified local shoreline closure repair'):
                    for row in rows:
                        a=actor(row['name']);c=a.static_mesh_component;overrides=list(c.get_editor_property('override_materials'))
                        c.set_static_mesh(U.load_asset(dest+'/'+row['name']));c.set_editor_property('override_materials',overrides)
                        assert [str(t) for t in a.tags]==['island_02',old['actor_tag']]
                        a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
                V.C.equal(normalize(observe()),s['before'],'Only18 canonical mesh paths and tags differ')
                V.C.equal(normalize(observe(),True),unzipped(QUALIFIED),'Exact qualified preview except canonical paths/tags')
                r.update(result='V31_APPLIED_AWAITING_CHECK',mesh_bindings=18,changed_closure_faces=32,plant_moves=0)
            finally:s['after']=observe();zipped(out/'world-preview.json.gz',s['after'])
        elif mode in ('CHECK','RESTORE','SAVE'):
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and N.packages()==s['packages'] and N.sha(MAPFILE)==OLD_MAP
            V.C.equal(observe(),s['after'],'Owned integration preview exact')
            if mode=='CHECK':
                full_check();V.C.equal(normalize(observe()),s['before'],'Only18 paths/tags');V.C.equal(normalize(observe(),True),unzipped(QUALIFIED),'Qualified scene exact')
                assert N.packages()==s['packages'];s['checked']=True;s['check']=str(out/'result.json');r.update(result='V31_CHECK_PASS',qualified_scene_exact=True)
            elif mode=='RESTORE':
                assert set(N.module('assign_production_cockpit').dirty_package_names(U))<={N.MAP}
                gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE));N.clean_world();V.C.equal(observe(),s['before'],'Original full world restored')
                assert N.packages()==s['packages'];setattr(U,STATE,None);r['result']='V31_PREVIEW_EXACTLY_RESTORED'
            else:
                assert s['checked'] and read(SOURCE/'integration-review.json')['decision']=='RETAIN_QUALIFIED_CLOSURE_REPAIR'
                pipeline=ROOT/'scripts/game/new_island_art_pipeline.json';placement=ROOT/'scripts/game/new_island_canopy_placement.py';lagoon=ROOT/'scripts/game/new_island_lagoon.json'
                originals={x:x.read_bytes() for x in (pipeline,placement,lagoon)}
                assert read(pipeline)==dict(previous_config='massing-v029',candidate_config='massing-v030')
                assert b"CONFIG='../../artifacts/islands/island_02/canopy-v021/authoring-config.json'" in originals[placement]
                new_lagoon=read(lagoon);assert new_lagoon['terrain_config']=='../../artifacts/islands/island_02/massing-v030/runtime-config.json';new_lagoon['terrain_config']=cp['terrain_config']
                for path0,data in originals.items():(out/(path0.name+'.before')).write_bytes(data)
                try:
                    N.write(pipeline,dict(previous_config='massing-v030',candidate_config='massing-v031'))
                    placement.write_bytes(originals[placement].replace(b"CONFIG='../../artifacts/islands/island_02/canopy-v021/authoring-config.json'",b"CONFIG='../../artifacts/islands/island_02/canopy-v022/authoring-config.json'"))
                    N.write(lagoon,new_lagoon)
                    assert N.module('new_island_canopy_placement').recipe()==cp
                    assert U.get_editor_subsystem(U.LevelEditorSubsystem).save_current_level();N.clean_world()
                    packages=N.packages();assert set(packages)==set(s['packages']) and all(packages[k]==v for k,v in s['packages'].items() if k!=MAPKEY)
                    saved=N.sha(MAPFILE);gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(MAPFILE));N.clean_world()
                    V.C.equal(observe(),s['after'],'Saved and reopened integrated world');assert N.packages()==packages
                    N.write(SOURCE/'retention.json',dict(result='V31_C22_SAVED_REOPENED',map_sha256=saved,previous_map_sha256=OLD_MAP,source_sha256=manifest['source_sha256'],canopy_source_sha256=plants['source_sha256'],check=s['check'],save_run=run_id,qualified_scene_exact=True))
                    N.write(SOURCE/'retained-packages.json',packages);zipped(SOURCE/'retained-world.json.gz',observe());setattr(U,STATE,None)
                    r.update(result='V31_C22_SAVED_REOPENED',map_sha256=saved,all822_plants_exact=True)
                except Exception:
                    if N.sha(MAPFILE)==OLD_MAP:
                        for path0,data in originals.items():path0.write_bytes(data)
                    raise
        else:
            N.clean_world();assert not getattr(U,STATE,None);retained=read(SOURCE/'retention.json')
            assert N.sha(MAPFILE)==retained['map_sha256'] and N.packages()==read(SOURCE/'retained-packages.json')
            V.C.equal(observe(),unzipped(SOURCE/'retained-world.json.gz'),'Reopened retained full world')
            assert C.recipe()==cp and N.module('new_island_art_native').terrain_config('massing-v031',True)==p
            r['layers']=N.module('new_island_lagoon_native').surfaces(N,'AUDIT',out)
            r.update(result='V31_C22_RETENTION_AUDIT_PASS',map_sha256=retained['map_sha256'])
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
