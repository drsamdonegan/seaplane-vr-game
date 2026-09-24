"""Serial MCP integration of the final EF6 deck distance revision."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/pier_distance.json'
def module(name,file):
    s=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
W=module('_deck_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
C=module('_deck_facts','cliff_lightmap_native.py');L=module('_deck_read','cliff_lightmap_lods_native.py')
TAG='pier-distance:EF6:3'

def context():
    p=S.read(PROFILE);base=ROOT/p['baseline'];pins=S.read(base/'result.json')['packages'];world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()))
    source=ROOT/p['source_directory'];manifest=S.read(source/'manifest.json');return p,pins,world,source,manifest

def originals():
    a=N.actors(U)[0]
    return [a[S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)].static_mesh_component for i in [220,221,222]]

def owned():return [a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if TAG in [str(t) for t in a.tags]]

def visibility(c,value):
    c.set_visibility(value);c.set_hidden_in_game(not value);c.set_cast_shadow(value);c.set_editor_property('render_in_main_pass',value)

def bind(candidate):
    for c in originals():visibility(c,not candidate)
    for a in owned():visibility(a.static_mesh_component,candidate)

def verify(p,baseline,manifest,candidate):
    now=O.observe(U,N);normal=copy.deepcopy(now);actors=owned()
    S.require(len(actors)==(len(manifest['assets']) if p['stage'] in ['PREVIEW','SAVED'] else 0),'Exact candidate actor count')
    if actors:
        S.require({a.get_actor_label() for a in actors}=={r['name'] for r in manifest['assets']},'Exact deck pieces')
        for a in actors:
            c=a.static_mesh_component;path=a.get_path_name();label=a.get_actor_label()
            S.require(c.static_mesh.get_path_name()==p['destination']+'/'+label+'.'+label,'Exact piece binding')
            S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not c.is_simulating_physics() and not c.get_editor_property('use_default_collision'),'Render-only candidate')
            S.require(a.get_actor_location()==U.Vector() and a.get_actor_rotation()==U.Rotator() and a.get_actor_scale3d()==U.Vector(1,1,1),'World-space identity required')
            row=normal['actors'].pop(path)['components'][c.get_path_name()]
            S.require(row['visible']==candidate and row['hidden_in_game']!=candidate and row['cast_shadow']==candidate and row['render_in_main_pass']==candidate,'Candidate visibility')
        for c in originals():
            path=c.get_path_name();a=c.get_owner().get_path_name();row=normal['actors'][a]['components'][path]
            S.require(row['visible']!=candidate and row['hidden_in_game']==candidate and row['cast_shadow']!=candidate and row['render_in_main_pass']!=candidate,'Original visibility')
            for k in ['visible','hidden_in_game','cast_shadow','render_in_main_pass','observable_render_eligible']:row[k]=baseline['actors'][a]['components'][path][k]
    S.compare_world(normal,baseline,N.C);return now

def read_colors(mesh,lod):
    dynamic=U.new_object(U.DynamicMesh)
    dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod),False)
    S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Color copy')
    dynamic,positions,gaps=U.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic,False)
    dynamic,colors,valid,color_gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False)
    S.require(not gaps and not color_gaps,'Compact color vertices')
    xyz=U.GeometryScript_List.convert_vector_list_to_array(positions);col=U.GeometryScript_List.convert_color_list_to_array(colors)
    return dict(present=valid,vertices=[[a.x,a.y,a.z,b.r,b.g,b.b,b.a] for a,b in zip(xyz,col)])

def main(mode,run_id):
    if mode.startswith('COST_'):return module('_deck_cost','pier_distance_cost.py').main(mode[5:].lower(),run_id)
    if mode.startswith('MOTION_'):return module('_deck_motion','pier_distance_motion.py').main(mode[7:],run_id)
    S.require(mode in ['INSPECT','IMPORT_A','IMPORT_B','ENCODE_BASIS','REIMPORT_A','REIMPORT_B','READ_A','READ_B','PREVIEW','RECOVER_PREVIEW','SAVE','RESTORE','AUDIT','CLOSE'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Fixed deck operation')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Fresh evidence');out.mkdir(parents=True);r=dict(result='FAIL',pid=os.getpid(),mode=mode,AAA_accepted=False)
    try:
        p,pins,baseline,source,manifest=context();level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor')
        S.require(p['existing_EF6_visual_cycle']==3 and p['maximum_EF6_visual_cycles']==3,'Final existing EF6 revision')
        if mode=='RECOVER_PREVIEW':
            failed=S.read(ROOT/'gates/mcp/pier-distance-preview-1/result.json')
            S.require(p['stage']=='IMPORTED' and p['native_reviews']==0 and failed['result']=='FAIL' and 'observable_render_eligible' in failed['error'],'Only recover the known derived-observer rejection')
            p.update(stage='PREVIEW',native_reviews=1,recovery_note='Initial preview created the intended actors, then its observer omitted normalization of derived render eligibility. Full corrected world verification is mandatory before retaining this preview.')
        before=verify(p,baseline,manifest,p['stage'] in ['PREVIEW','SAVED']);F.world_file(out/'world-before.json.gz',before)
        assets={p['destination']+'/'+x['name'] for x in manifest['assets']};packages=A.packages();allowed={x.removeprefix('/Game/')+'.uasset' for x in assets}|{A.MAPFILE}
        S.require(all(packages.get(k)==v for k,v in pins.items() if k!=A.MAPFILE or p['stage']!='SAVED') and set(packages)-set(pins)<=allowed,'Protected content hashes')
        S.require(set(O.dirty_package_names(U))<=assets|({S.MAP} if p['stage']=='PREVIEW' else set()),'Only owned dirt')
        if mode=='INSPECT':
            S.require(p['stage']=='SOURCE_VERIFIED' and not U.EditorAssetLibrary.list_assets(p['destination'],True,False),'Empty candidate destination')
            S.require(not O.dirty_package_names(U),'Clean inspection');p['stage']='INSPECTED'
        if mode.startswith('IMPORT_'):
            index=0 if mode.endswith('_A') else 1;S.require(p['stage']==('INSPECTED' if index==0 else 'IMPORTED_A'),'Serial import order')
            proof=S.read(source/'fbx-normal-verification.json');S.require(proof['status']=='PASS','Source transport verified')
            I=module('_deck_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
            for row in manifest['assets'][index*7:(index+1)*7]:
                name=row['name'];S.require(not U.EditorAssetLibrary.does_asset_exist(p['destination']+'/'+name),'New asset only')
                for lod in range(len(row['lods'])):
                    fn=name+('_LOD1' if lod else '');want=next(x for x in proof['lods'] if x['name']==fn)
                    S.require(S.sha(source/'export-normal'/(fn+'.fbx'))==want['sha256'],'Frozen FBX')
                file=source/'export-normal'/(name+'.fbx');override,settings=I.pipeline(file)
                task=U.AssetImportTask();task.filename=str(file);task.destination_path=p['destination'];task.destination_name=name;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                S.require(len(task.imported_object_paths)==1,'One mesh import');mesh=U.load_asset(task.imported_object_paths[0])
                S.require(mesh.get_path_name()==p['destination']+'/'+name+'.'+name,'Imported identity')
                if len(row['lods'])==2:S.require(sub.import_lod(mesh,1,str(source/'export-normal'/(name+'_LOD1.fbx')))==1,'Authored far LOD')
                original=U.load_asset('/Game/SeaplaneVR/Environment/PierLightmap_V1/'+row['part']);mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
                for lod in range(len(row['lods'])):
                    settings=sub.get_lod_build_settings(mesh,lod)
                    for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():settings.set_editor_property(k,v)
                    sub.set_lod_build_settings(mesh,lod,settings)
                    for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
                S.require(sub.set_lod_screen_sizes(mesh,row['screens']),'LOD thresholds');mesh.set_editor_property('light_map_coordinate_index',1);mesh.set_editor_property('light_map_resolution',row['lightmap_resolution'])
                S.require(C.facts(mesh)['triangles']==row['lods'],'Native triangle inventory')
            p['stage']='IMPORTED_A' if index==0 else 'IMPORTED'
        if mode=='ENCODE_BASIS':
            import subprocess
            S.require(p['stage']=='IMPORTED','Unbound imported candidate only')
            result=subprocess.run([S.read(ROOT/'scripts/game/env.json')['python'],str(ROOT/'scripts/game/encode_pier_distance_basis.py')],cwd=str(ROOT),capture_output=True,text=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=60)
            r['encoder']=dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr);S.require(result.returncode==0,'Exact native basis encoding failed');p['stage']='BASIS_ENCODED'
        if mode.startswith('REIMPORT_'):
            index=0 if mode.endswith('_A') else 1;S.require(p['stage']==('BASIS_ENCODED' if index==0 else 'BASIS_IMPORTED_A'),'Basis transport order')
            proof=S.read(source/'export-native-basis/receipt.json')
            for row in manifest['assets'][index*7:(index+1)*7]:
                name=row['name'];file=source/'export-native-basis'/(name+'.fbx');S.require(S.sha(file)==next(x['sha256'] for x in proof['assets'] if x['name']==name),'Encoded FBX hash')
                mesh=U.load_asset(p['destination']+'/'+name);S.require(sub.import_lod(mesh,0,str(file))==0,'Replace only owned near transport')
                build=sub.get_lod_build_settings(mesh,0)
                for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(k,v)
                sub.set_lod_build_settings(mesh,0,build);S.require(C.facts(mesh)['triangles']==row['lods'],'Preserved two-LOD inventory')
            p['stage']='BASIS_IMPORTED_A' if index==0 else 'IMPORTED'
        if mode.startswith('READ_') or mode=='AUDIT':
            index=0 if mode.endswith('_A') else 1;selected=manifest['assets'] if mode=='AUDIT' else manifest['assets'][index*7:(index+1)*7];r['meshes']={}
            for row in selected:
                mesh=U.load_asset(p['destination']+'/'+row['name']);facts=C.facts(mesh);S.require(facts['triangles']==row['lods'] and facts['uv_channels']==[3]*len(row['lods']),'Native LOD/channel facts')
                r['meshes'][row['name']]=dict(facts=facts,screens=list(sub.get_lod_screen_sizes(mesh)),lods=[])
                for lod in range(mesh.get_num_lods()):
                    folder=out/row['name']/str(lod);folder.mkdir(parents=True);item=L.read_lod(mesh,lod,folder,S,F,3)
                    F.world_file(folder/'colors.json.gz',read_colors(mesh,lod));item['colors_sha256']=S.sha(folder/'colors.json.gz');item['material_slots']=[sub.get_lod_material_slot(mesh,lod,j) for j in range(mesh.get_num_sections(lod))]
                    r['meshes'][row['name']]['lods'].append(item)
            if mode=='AUDIT':
                S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid() and packages==p['saved_packages'],'Fresh saved candidate')
                level.editor_set_game_view(True)
                U.log('PIER_DISTANCE_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('PIER_DISTANCE_BUILD_VALIDITY_END '+run_id)
        if mode=='PREVIEW':
            S.require(p['stage']=='IMPORTED' and p['native_reviews']==0 and S.read(ROOT/'gates/pier-lod-review/native-verification.json')['status']=='PASS','Verified first final preview')
            # Save the verified new assets explicitly before binding the map.
            for path in sorted(assets):S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False),'Explicit mesh save')
            for c in originals():c.modify();visibility(c,False)
            actors=U.get_editor_subsystem(U.EditorActorSubsystem)
            for row in manifest['assets']:
                a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(),U.Rotator(),False);a.set_actor_label(row['name']);a.tags=[U.Name(TAG)]
                c=a.static_mesh_component;c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(U.load_asset(p['destination']+'/'+row['name']));c.set_editor_property('use_default_collision',False);c.set_collision_profile_name(U.Name('NoCollision'),True);visibility(c,True)
            p.update(stage='PREVIEW',native_reviews=1);level.editor_set_game_view(True)
        if mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED' and p.get('cost_verified') and p.get('motion_reviewed'),'Reviewed final candidate required')
            S.require(level.save_current_level(),'Explicit map save');p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages())
        if mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Discard only this preview');S.require(level.load_level(S.MAP),'Reload unchanged saved map');p['stage']='REJECTED'
        after=verify(p,baseline,manifest,p['stage'] in ['PREVIEW','SAVED']);F.world_file(out/'world-after.json.gz',after)
        r.update(result='PIER_DISTANCE_'+mode+'_PASS',stage=p['stage'],packages=A.packages(),dirty=O.dirty_package_names(U),actors=len(after['actors']))
        if mode in ['SAVE','AUDIT','CLOSE','RESTORE']:S.require(not r['dirty'],'Clean persisted/restored state')
        F.write(PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Deck operation failed'));return json.dumps({k:r.get(k) for k in ['result','stage','pid','actors','dirty']})
