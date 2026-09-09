"""Serial source-preserving lighting integration for seven flat surfaces/eight supports."""
from pathlib import Path
import copy,gzip,importlib.util,json,os,re
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'artifacts/environment/flat-lighting-v1'
DEST='/Game/SeaplaneVR/Environment/FlatLighting_V1'
PROFILE=ROOT/'scripts/game/flat_lighting_profile.json'


def module(name,file):
    spec=importlib.util.spec_from_file_location(name,ROOT/'scripts/game'/file)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result


def inventory():
    groups=[];lods=[]
    for batch in ['nav','plateau']:
        folder=SOURCE/batch
        assert json.loads((folder/'fbx-verification.json').read_text())['status']=='PASS'
        records=json.loads((folder/'manifest.json').read_text())['rows']
        for name in dict.fromkeys(r['original_name'] for r in records):
            rows=[r for r in records if r['original_name']==name]
            assert [r['lod'] for r in rows]==list(range(1 if name.startswith('SM_NAV_Support_') else 4))
            original_root='/Game/SeaplaneVR/Island/NavRuntime_V1' if batch=='nav' else '/Game/SeaplaneVR/Environment/LagoonReshape_V1'
            g=dict(name=name,original=original_root+'/'+name,path=DEST+'/'+rows[0]['name'],rows=rows,batch=batch)
            lods.extend(dict(group=len(groups),**r) for r in rows);groups.append(g)
    assert len(groups)==15 and len(lods)==36
    return groups,lods


def write_colors(mesh,lod,name,out,S,F):
    dynamic=U.new_object(U.DynamicMesh);dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),U.GeometryScriptMeshReadLOD(lod_type=U.GeometryScriptLODType.RENDER_DATA,lod_index=lod),False);S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Render colour copy')
    dynamic,colors,valid,gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False)
    # UE's implementation returns false when the copied mesh has no primary colour
    # overlay. Its initialized transparent list is not authored colour data.
    support=bool(re.fullmatch(r'SM_(?:NAV|LM_Flat)_Support_[0-3]_[LR]',name))
    S.require(not gaps and (valid or support),'Complete native colours or named colourless support');values=[]
    if valid:
        for i,c in enumerate(U.GeometryScript_List.convert_color_list_to_array(colors)):
            p,position_valid=U.GeometryScript_MeshQueries.get_vertex_position(dynamic,i);S.require(position_valid,'Dense colour vertices');values.append([p.x,p.y,p.z,c.r,c.g,c.b,c.a])
    F.world_file(out/(name+'.json.gz'),dict(vertices=values,colors_present=bool(valid)))


def main(mode,run_id):
    W=module('_flat_world','water_discontinuity.py');A,S,N,O,F=W.A,W.S,W.N,W.O,W.F
    C=module('_flat_facts','cliff_lightmap_native.py');L=module('_flat_lod','cliff_lightmap_lods_native.py')
    groups,lods=inventory();paths=[g['path'] for g in groups]
    match=re.fullmatch(r'(IMPORT|COLORS|READ_BASE|READ|PAIR)_(0|[1-9][0-9]*)',mode)
    S.require(mode in ['INSPECT','VIEW','PREVIEW','CHECK','SAVE','AUDIT','CLOSE','COST_BEACH','COST_AERIAL'] or bool(match and int(match[2])<(36 if match[1].startswith('READ') or match[1]=='PAIR' else 15)),'Bounded flat operation')
    S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe receipt name')
    profile=S.read(PROFILE);S.require(profile['native_ready'],'Await final preceding integration baseline')
    base=ROOT/profile['baseline'];prefix=profile['prefix'];receipt=S.read(base/'result.json')
    pins=receipt['packages'] if 'packages' in receipt else S.read(base/'packages.json')
    file=base/'world-after.json.gz';before=json.loads(gzip.decompress(file.read_bytes())) if file.exists() else S.read(base/'world-after.json')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipt');out.mkdir(parents=True)
    saved=mode in ['AUDIT','CLOSE'];expected=S.read(ROOT/f'gates/mcp/{prefix}-save-1/result.json')['packages'] if saved else pins
    S.require(A.packages()==expected,'Exact saved baseline');S.require(set(O.dirty_package_names(U))<=set(paths)|({S.MAP} if mode in ['CHECK','SAVE','AUDIT','CLOSE'] else set()),'Only scoped candidate dirt')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    S.require(not level.is_in_play_in_editor(),'Editor only');originals=[];actors=[];components=[]
    for g in groups:
        mesh=U.load_asset(g['original']);S.require(isinstance(mesh,U.StaticMesh),'Original mesh required');originals.append(mesh)
        targets=[(ap,cp) for ap,a in before['actors'].items() for cp,c in a['components'].items() if c.get('mesh')==mesh.get_path_name()]
        S.require(len(targets)==1,'Exactly one original render component');ap,cp=targets[0];actor=U.find_object(None,ap);c=U.find_object(None,cp)
        S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Preserve separate collision');actors.append(actor);components.append(c)
        S.require(C.facts(mesh)['triangles']==[r['triangles'] for r in g['rows']] and C.facts(mesh)['uv_channels']==[2]*len(g['rows']),'Original source topology and channels')
    def observe(candidate):
        world=O.observe(U,N);normal=copy.deepcopy(world)
        for g,a,c in zip(groups,actors,components):
            S.require(c.static_mesh.get_path_name()==(g['path']+'.'+g['rows'][0]['name'] if candidate else g['original']+'.'+g['name']),'Exact binding')
            normal['actors'][a.get_path_name()]['components'][c.get_path_name()]['mesh']=g['original']+'.'+g['name']
        S.compare_world(normal,before,N.C);return world
    scene=mode in ['CHECK','SAVE','AUDIT','CLOSE']
    observe(scene)
    r=dict(mode=mode,pid=os.getpid(),originals={g['name']:C.facts(m) for g,m in zip(groups,originals)},screens={g['name']:list(sub.get_lod_screen_sizes(m)) for g,m in zip(groups,originals)},bake_attempted=False)
    if mode=='INSPECT':S.require(not U.EditorAssetLibrary.list_assets(DEST,True,False) and not O.dirty_package_names(U),'Clean empty destination')
    if mode=='VIEW':
        r['game_view_before']=bool(level.editor_get_game_view());level.editor_set_game_view(True)
        r['game_view_after']=bool(level.editor_get_game_view());S.require(r['game_view_after'],'Verified Game View')
    if mode.startswith('IMPORT_'):
        inspected=S.read(ROOT/f'gates/mcp/{prefix}-inspect-1/result.json');S.require(inspected['result']=='FLAT_INSPECT_PASS','Inspection first');N.C.equal(r['originals'],inspected['originals'],'Original meshes unchanged')
        index=int(mode.split('_')[-1]);g=groups[index];original=originals[index];S.require(not U.EditorAssetLibrary.does_asset_exist(g['path']),'Never replace imports')
        files=[]
        for row in g['rows']:
            folder=SOURCE/g['batch']/row['name'];proof=S.read(folder/'fbx-verification.json');file=folder/'export'/(row['name']+'.fbx')
            S.require(proof['status']=='PASS' and S.sha(file)==proof['sectors'][0]['sha256'],'Exact verified export');files.append(file)
        I=module('_flat_import','import_navigation_runtime.py');I.common.enable_interchange_fbx();override,settings=I.pipeline(files[0])
        task=U.AssetImportTask();task.filename=str(files[0]);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        S.require(len(task.imported_object_paths)==1,'One asset');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name()==g['path']+'.'+g['rows'][0]['name'],'Exact identity')
        for lod,file in enumerate(files[1:],1):S.require(sub.import_lod(mesh,lod,str(file))==lod,'Authored LOD import')
        for lod in range(len(files)):
            build=sub.get_lod_build_settings(mesh,lod);build.generate_lightmap_u_vs=False;build.recompute_normals=False;build.recompute_tangents=False;build.use_full_precision_u_vs=True;sub.set_lod_build_settings(mesh,lod,build)
            for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,section)
        mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'));S.require(sub.set_lod_screen_sizes(mesh,r['screens'][g['name']]),'Original distance transitions')
        mesh.set_editor_property('light_map_coordinate_index',2);mesh.set_editor_property('light_map_resolution',g['rows'][0]['resolution'])
        facts=C.facts(mesh);S.require(facts['triangles']==[x['triangles'] for x in g['rows']] and facts['uv_channels']==[4]*len(files),'All exact LODs');r['imported']={g['path']:facts}
    if mode.startswith('READ_'):
        row=lods[int(mode.split('_')[-1])];g=groups[row['group']];original=mode.startswith('READ_BASE_');mesh=originals[row['group']] if original else U.load_asset(g['path'])
        r.update(readback=L.read_lod(mesh,row['lod'],out,S,F,2 if original else 4),mesh=mesh.get_path_name(),lod=row['lod'])
    if mode.startswith('PAIR_'):
        row=lods[int(mode.split('_')[-1])];g=groups[row['group']];r['readbacks']={}
        for label,mesh,name,channels in [('base',originals[row['group']],row['object_name'],2),('candidate',U.load_asset(g['path']),row['name'],4)]:
            folder=out/label;folder.mkdir();r['readbacks'][label]=L.read_lod(mesh,row['lod'],folder,S,F,channels)
            write_colors(mesh,row['lod'],name,out,S,F)
        r.update(lod=row['lod'],name=row['name'])
    if mode.startswith('COLORS_'):
        index=int(mode.split('_')[-1]);g=groups[index]
        for row in g['rows']:
            for mesh,name in [(originals[index],row['object_name']),(U.load_asset(g['path']),row['name'])]:
                write_colors(mesh,row['lod'],name,out,S,F)
    if mode.startswith('COST_'):
        S.require(S.read(SOURCE/'native-verification.json')['status']=='PASS','All native LODs verified')
        return module('_flat_cost','lighting_sectors_cost.py').start(run_id,out,r,N.world(U),level,actors[0],[U.load_asset(p) for p in paths],before,pins,mode[5:].lower(),sum(g['rows'][0]['triangles'] for g in groups),actors,candidate_description='lighting derivatives preserving all authored LODs')
    if mode in ['PREVIEW','CHECK','SAVE','AUDIT','CLOSE']:
        S.require(S.read(SOURCE/'native-verification.json')['status']=='PASS','All native geometry/UV/colour checks')
        S.require(all(not c.get_editor_property('override_light_map_res') and c.get_editor_property('lightmap_type')==U.LightmapType.DEFAULT for c in components),'Declared surface lightmap allocation')
        for g,original in zip(groups,originals):
            mesh=U.load_asset(g['path']);facts=C.facts(mesh)
            S.require(facts['triangles']==[x['triangles'] for x in g['rows']] and facts['uv_channels']==[4]*len(g['rows']),'Retain all LODs')
            S.require(facts['lightmap_channel']==2 and facts['lightmap_resolution']==g['rows'][0]['resolution'],'Declared allocation')
            S.require(list(sub.get_lod_screen_sizes(mesh))==list(sub.get_lod_screen_sizes(original)),'Retain original transitions')
            S.require(all(not x['generate_lightmap_u_vs'] and not x['recompute_normals'] and not x['recompute_tangents'] and x['use_full_precision_u_vs'] for x in facts['build']),'Source basis build contract')
        if mode=='PREVIEW':
            S.require(S.read(ROOT/profile['cost_review'])['status']=='ACCEPT_BOUNDED_GEOMETRY_COST','Measured cost reviewed')
            for view in ['beach','aerial']:S.require(S.read(ROOT/f'gates/mcp/{prefix}-cost-{view}-1/result.json')['result']=='LIGHTING_SECTORS_COST_PASS','Cost restored')
            for g,a,c in zip(groups,actors,components):a.modify();c.modify();S.require(c.set_static_mesh(U.load_asset(g['path'])),'Bind exact derivative')
        level.editor_set_game_view(True);F.world_file(out/'world-after.json.gz',observe(True))
        if mode=='SAVE':
            S.require(S.read(ROOT/profile['scene_review'])['status']=='ACCEPT_PREPARATION_ONLY','Actual held-view and allocation review')
            for path in paths:S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(path),False),'Explicit mesh save')
            S.require(level.save_current_level(),'Explicit map save')
        if saved:
            for i,g in enumerate(groups):N.C.equal(C.facts(U.load_asset(g['path'])),S.read(ROOT/f'gates/mcp/{prefix}-import-{i}/result.json')['imported'][g['path']],'Fresh asset metadata')
            if profile.get('original_build_correction'):
                correction=S.read(ROOT/profile['original_build_correction']/'result.json');S.require(correction['result']=='PLATEAU_LOD_SAVE_PASS','Verified original-source correction')
                for name,facts in correction['after'].items():N.C.equal(C.facts(U.load_asset(facts['path'])),facts,'Fresh corrected original metadata')
    else:observe(False)
    current=A.packages()
    if mode=='SAVE':
        additions={p.removeprefix('/Game/')+'.uasset' for p in paths}
        S.require(set(current)-set(pins)==additions and set(pins)<=set(current),'Exactly 15 new mesh packages')
        S.require(all(current[k]==v for k,v in pins.items() if k!=A.MAPFILE),'Preserve unrelated packages')
    else:S.require(current==expected,'Only explicit SAVE changes packages')
    if saved or mode=='SAVE':S.require(not O.dirty_package_names(U),'Clean saved scene')
    r.update(result='FLAT_'+mode+'_PASS',actors=len(before['actors']),dirty=O.dirty_package_names(U),packages=current)
    F.write(out/'result.json',r)
    if mode=='CLOSE':U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    return json.dumps({k:r[k] for k in ['result','pid','actors','dirty']})
