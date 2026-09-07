"""Serial Unreal MCP import and the existing EF6 pier item's second preview."""
from pathlib import Path
import copy,gzip,hashlib,importlib.util,json,os,re,traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'scripts/game/pier_structure.json'
def module(n,file):
    s=importlib.util.spec_from_file_location(n,ROOT/'scripts/game'/file);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
F=module('_pier_structure_shared','pine_forest_trial.py');S,N,O,I=F.S,F.N,F.O,F.I
TAG='pier_understructure_ef6_cycle2'
NO_COLLISION_RESPONSES='(ResponseArray=((Channel="Visibility",Response=ECR_Ignore),(Channel="Camera",Response=ECR_Ignore)))'
def path(p):return p['destination']+'/'+p['mesh']
def packages():
    root=ROOT/'unreal/SeaplaneVR/Content'
    return {f.relative_to(root).as_posix():S.sha(f) for f in root.rglob('*') if f.suffix in ['.uasset','.umap']}
def facts(p,m):
    mesh=U.load_asset(path(p));S.require(isinstance(mesh,U.StaticMesh) and mesh.get_num_lods()==3,'Three LOD structure required')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    S.require(slots==['PierWood','PierIron'],'Timber/metal roles differ')
    S.require(all(mesh.get_material(i)==U.load_asset(p['materials'][n]) for i,n in enumerate(slots)),'Existing material bindings differ')
    collision=I.common.collision_facts(mesh);S.require(collision['simple_count']==0 and not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'No generated collision/Nanite')
    sizes=list(sub.get_lod_screen_sizes(mesh));lods=[]
    for i,row in enumerate(m['lods']):
        S.require(mesh.get_num_triangles(i)==row['triangles'] and sub.get_num_uv_channels(mesh,i)==1,'Native triangle/UV count differs')
        S.require(abs(sizes[i]-p['lod_screen_sizes'][i])<1e-6,'Manual LOD threshold differs')
        settings=sub.get_lod_build_settings(mesh,i)
        build={k:settings.get_editor_property(k) for k in ['use_full_precision_u_vs','recompute_normals','recompute_tangents','generate_lightmap_u_vs']}
        S.require(build==dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False),'Native build settings differ')
        S.require(all(not sub.is_section_collision_enabled(mesh,i,j) for j in range(mesh.get_num_sections(i))),'Unexpected section collision')
        lods.append(dict(lod=i,triangles=mesh.get_num_triangles(i),screen_size=sizes[i],build=build,sections=[sub.get_lod_material_slot(mesh,i,j) for j in range(mesh.get_num_sections(i))]))
    b=I.common.mesh_bounds(mesh)
    for k,key in enumerate(['min_cm','max_cm']):S.require(max(abs(a-b) for a,b in zip(b[key],m['lods'][0]['bounds_unreal_cm'][k]))<.05,'Native bounds differ')
    S.require(b['min_cm'][0]>=p['bounds_x_m'][0]*100-.02 and b['max_cm'][0]<=p['bounds_x_m'][1]*100+.02 and b['max_cm'][2]<p['maximum_z_m']*100,'Fixed under-deck extent exceeded')
    return dict(mesh=mesh.get_path_name(),lods=lods,slots=slots,bounds=b,collision=collision,materials=[mesh.get_material(i).get_path_name() for i in range(2)])
def build(p,m):
    S.require(not U.EditorAssetLibrary.does_asset_exist(path(p)),'Inspect existing partial import')
    I.common.enable_interchange_fbx();source=ROOT/p['source_directory'];override,settings=I.pipeline(source/(p['mesh']+'.fbx'))
    task=U.AssetImportTask();task.filename=str(source/(p['mesh']+'.fbx'));task.destination_path=p['destination'];task.destination_name=p['mesh'];task.automated=True;task.save=False;task.replace_existing=False;task.options=override
    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
    S.require(len(task.imported_object_paths)==1,'One static mesh required');mesh=U.load_asset(task.imported_object_paths[0]);S.require(mesh.get_path_name().split('.')[0]==path(p),'Import path differs')
    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    for row in m['lods'][1:]:S.require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'],'Custom LOD import failed')
    slots=[str(s.get_editor_property('imported_material_slot_name')) for s in mesh.get_editor_property('static_materials')];S.require(slots==['PierWood','PierIron'],'Unexpected imported roles')
    for i,n in enumerate(slots):mesh.set_material(i,U.load_asset(p['materials'][n]))
    for lod in range(3):
        for j in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,False,lod,j)
        b=sub.get_lod_build_settings(mesh,lod)
        for k,v in dict(use_full_precision_u_vs=True,recompute_normals=False,recompute_tangents=False,generate_lightmap_u_vs=False).items():b.set_editor_property(k,v)
        sub.set_lod_build_settings(mesh,lod,b)
    S.require(sub.set_lod_screen_sizes(mesh,p['lod_screen_sizes']),'LOD screen write failed')
    S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit structure asset save failed')
    return settings
def readback(p,m,out):
    f=facts(p,m);mesh=U.load_asset(path(p));sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows=[]
    for lod in range(3):
        d=mesh.get_static_mesh_description(lod);S.require(d,'Native source description unavailable')
        triangles=[]
        for index in range(d.get_triangle_count()):
            t=U.TriangleID();t.set_editor_property('id_value',index);S.require(d.is_triangle_valid(t),'Sparse source triangle')
            corners=[]
            for corner in d.get_triangle_vertex_instances(t):
                v=d.get_vertex_position(d.get_vertex_instance_vertex(corner));uv=d.get_vertex_instance_uv(corner,0)
                corners.append([v.x,v.y,v.z,uv.x,uv.y])
            triangles.append(corners)
        sections=[]
        for j in range(mesh.get_num_sections(lod)):
            v,indices,n,uv,tangents=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,j)
            sections.append(dict(slot=sub.get_lod_material_slot(mesh,lod,j),indices=list(indices),vertices=[[a.x,a.y,a.z,b.x,b.y,b.z,c.x,c.y] for a,b,c in zip(v,n,uv)]))
        colours={}
        for kind in ['SOURCE_MODEL','RENDER_DATA']:
            dynamic=U.new_object(U.DynamicMesh);request=U.GeometryScriptMeshReadLOD(lod_type=getattr(U.GeometryScriptLODType,kind),lod_index=lod)
            dynamic,outcome=U.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(mesh,dynamic,U.GeometryScriptCopyMeshFromAssetOptions(),request,False)
            S.require(outcome==U.GeometryScriptOutcomePins.SUCCESS,'Transient colour copy failed')
            dynamic,positions,gaps=U.GeometryScript_MeshQueries.get_all_vertex_positions(dynamic,False)
            dynamic,colors,valid,color_gaps=U.GeometryScript_VertexColors.get_mesh_per_vertex_colors(dynamic,False)
            S.require(valid and not gaps and not color_gaps,'Complete native vertex colours required')
            xyz=U.GeometryScript_List.convert_vector_list_to_array(positions);col=U.GeometryScript_List.convert_color_list_to_array(colors)
            S.require(len(xyz)==len(col),'Colour/position lengths differ')
            colours[kind]=[[a.x,a.y,a.z,b.r,b.g,b.b,b.a] for a,b in zip(xyz,col)]
        rows.append(dict(lod=lod,source_triangles=triangles,render_sections=sections,vertex_colours=colours))
    file=out/'readback.json.gz';F.world_file(file,dict(facts=f,lods=rows));return dict(file=str(file),sha256=S.sha(file))
def verify_world(p,before,owned):
    baseline=json.loads(gzip.decompress((ROOT/p['baseline_world']).read_bytes()));normal=copy.deepcopy(before)
    if owned:
        S.require(len(owned)==1,'Only one structure actor allowed');actor=owned[0];component=actor.static_mesh_component
        S.require(actor.get_actor_location()==U.Vector() and actor.get_actor_rotation()==U.Rotator() and actor.get_actor_scale3d()==U.Vector(1,1,1),'Identity world-space placement required')
        S.require(component.static_mesh==U.load_asset(path(p)) and component.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and not component.is_simulating_physics(),'Render-only structure binding required')
        S.require(component.get_editor_property('visible') and not component.get_editor_property('hidden_in_game'),'Structure must be visible')
        S.require(all(component.get_material(i)==U.load_asset(p['materials'][name]) for i,name in enumerate(['PierWood','PierIron'])),'Structure material override differs')
        if p.get('collision_repair_run'):S.require(str(component.get_collision_profile_name())=='NoCollision' and not component.get_editor_property('use_default_collision'),'Saved explicit collision override differs')
        del normal['actors'][actor.get_path_name()]
    S.compare_world(normal,baseline,N.C)
def main(mode,run_id):
    S.require(mode in ['INSPECT','IMPORT','READBACK','PREVIEW','SAVE','AUDIT','RESTORE','VIEW','FINISH','REPAIR_COLLISION'],'Fixed mode required');S.require(re.fullmatch('[a-z0-9-]{1,70}',run_id),'Safe fresh run ID required')
    out=ROOT/'gates/mcp'/run_id;S.require(not out.exists(),'Preserve receipts');out.mkdir(parents=True);r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        p=S.read(PROFILE);m=S.read(ROOT/p['source_directory']/'manifest.json');S.require(all(S.sha(ROOT/p['source_directory']/k)==v for k,v in m['files'].items()),'Source pin differs')
        S.require(p['existing_EF6_visual_cycles_used']<=3 and p['maximum_EF6_visual_cycles']==3,'Existing pier cap required')
        world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.EditorActorSubsystem)
        S.require(world.get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production NoPIE editor required')
        dirty=O.dirty_package_names(U);S.require(set(dirty)<=({S.MAP} if p['stage']=='PREVIEW' or mode=='REPAIR_COLLISION' else set()),'Unexpected dirty packages')
        before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
        owned=[a for a in sub.get_all_level_actors() if U.Name(TAG) in a.tags];r.update(dirty_before=dirty,selected=[a.get_path_name() for a in sub.get_selected_level_actors()],helper_sha256=S.sha(Path(__file__)))
        if mode=='INSPECT':
            S.require(p['stage']=='SOURCE_INSPECTED' and not owned and not dirty,'First inspected source required')
            current=packages();expected=S.read(ROOT/'gates/mcp/pine-final-fresh-audit-1/result.json')['packages'];S.require(current==expected,'Restored baseline package differs')
            S.compare_world(before,json.loads(gzip.decompress((ROOT/'gates/mcp/pine-final-fresh-audit-1/world-after.json.gz').read_bytes())),N.C)
            r['assets_before']=U.EditorAssetLibrary.list_assets(p['destination'],True,False);S.require(not r['assets_before'],'Candidate destination must be empty')
            old=U.load_asset('/Game/SeaplaneVR/Environment/PierFinish_V1/SM_Pier_Neck');d=old.get_static_mesh_description(0)
            r['geometry_script_api']={name:[method for method in dir(getattr(U,name)) if 'color' in method or 'vertex_positions' in method or 'copy_mesh_from_static' in method] for name in dir(U) if name.startswith('GeometryScript') and ('Color' in name or 'Asset' in name or 'Query' in name or 'List' in name)}
            p.update(stage='NATIVE_READY',baseline_world=(out/'world-before.json.gz').relative_to(ROOT).as_posix(),baseline_world_sha256=S.sha(out/'world-before.json.gz'),baseline_packages=(out/'packages.json').relative_to(ROOT).as_posix(),original_game_view=bool(level.editor_get_game_view()),inspect_pid=os.getpid())
            F.write(out/'packages.json',current);F.write(PROFILE,p)
        else:
            S.require(S.sha(ROOT/p['baseline_world'])==p['baseline_world_sha256'],'Baseline world pin differs')
            if mode=='REPAIR_COLLISION':
                S.require(p['stage']=='SAVED_PARTIAL' and len(owned)==1 and p['save_pid']!=os.getpid(),'Inspected fresh saved component required')
                actor=owned[0];c=actor.static_mesh_component;ap=actor.get_path_name();cp=c.get_path_name()
                saved=json.loads(gzip.decompress(((ROOT/p['saved_packages']).parent/'world-after.json.gz').read_bytes()))
                normalized=copy.deepcopy(before)
                resume=c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
                if resume:
                    failed=S.read(ROOT/'gates/mcp/pier-structure-collision-repair-1/result.json')
                    S.require(failed['result']=='FAIL' and failed['pid']==os.getpid() and failed['collision_after']==dict(profile='NoCollision',uses_default=False,enabled=str(U.CollisionEnabled.NO_COLLISION)) and set(dirty)=={S.MAP},'Only inspected unsaved correction may resume')
                    S.require(str(c.get_collision_profile_name())=='NoCollision' and not c.get_editor_property('use_default_collision'),'Unsaved correction differs')
                    normalized['actors'][ap]['components'][cp]['collision_profile']='Custom'
                    S.require(normalized['actors'][ap]['components'][cp]['collision_responses']==NO_COLLISION_RESPONSES,'Only installed NoCollision responses allowed')
                    normalized['actors'][ap]['components'][cp]['collision_responses']='(ResponseArray=)'
                else:S.require(c.get_collision_enabled()==U.CollisionEnabled.QUERY_AND_PHYSICS and not dirty,'Only observed reload mismatch may repair')
                normalized['actors'][ap]['components'][cp]['collision_enabled']=saved['actors'][ap]['components'][cp]['collision_enabled']
                S.compare_world(normalized,saved,N.C)
                r['collision_before']=dict(profile=str(c.get_collision_profile_name()),uses_default=c.get_editor_property('use_default_collision'),enabled=str(c.get_collision_enabled()))
                if not resume:actor.modify();c.modify();c.set_collision_profile_name(U.Name('NoCollision'),True)
                r['collision_after']=dict(profile=str(c.get_collision_profile_name()),uses_default=c.get_editor_property('use_default_collision'),enabled=str(c.get_collision_enabled()))
                S.require(r['collision_after']['profile']=='NoCollision' and not r['collision_after']['uses_default'],'Explicit serialized NoCollision override required')
                S.require(saved['actors'][ap]['components'][cp]['collision_profile']=='Custom','Expected previous profile required')
                saved['actors'][ap]['components'][cp]['collision_profile']='NoCollision'
                S.require(saved['actors'][ap]['components'][cp]['collision_responses']=='(ResponseArray=)','Expected previous responses required')
                saved['actors'][ap]['components'][cp]['collision_responses']=NO_COLLISION_RESPONSES
                r['serialized_override_fields']=['collision_profile','collision_responses','use_default_collision']
                S.compare_world(O.observe(U,N),saved,N.C);S.require(level.save_current_level(),'Collision override map save failed')
                p['save_pid']=os.getpid();p['collision_repair_run']=run_id;F.write(PROFILE,p)
            else:verify_world(p,before,owned)
            if mode=='IMPORT':
                S.require(p['stage']=='NATIVE_READY' and not owned,'Inspected first asset import required')
                r['colour_copy_api']={name:getattr(cls,method).__doc__ for name,cls,method in [('copy',U.GeometryScript_AssetUtils,'copy_mesh_from_static_mesh_v2'),('positions',U.GeometryScript_MeshQueries,'get_all_vertex_positions'),('colours',U.GeometryScript_VertexColors,'get_mesh_per_vertex_colors'),('vectors',U.GeometryScript_List,'convert_vector_list_to_array'),('colour_array',U.GeometryScript_List,'convert_color_list_to_array')]}
                r['read_lod_api']=U.GeometryScriptMeshReadLOD.__doc__
                r['pipeline']=build(p,m);p['stage']='IMPORTED';F.write(PROFILE,p)
            elif mode=='READBACK':r['readback']=readback(p,m,out)
            elif mode=='PREVIEW':
                S.require(p['stage']=='IMPORTED' and p['existing_EF6_visual_cycles_used']==1 and not owned,'Existing EF6 second preview only')
                check=S.read(ROOT/'gates/pier-structure/native-readback-check.json');S.require(check['result']=='PASS' and check['mesh_sha256']==S.sha(ROOT/'unreal/SeaplaneVR/Content'/(path(p).removeprefix('/Game/')+'.uasset')),'Host native geometry/UV/normal/colour verification required')
                p['stage']='PREVIEW';p['existing_EF6_visual_cycles_used']=2;F.write(PROFILE,p)
                actor=sub.spawn_actor_from_class(U.StaticMeshActor,U.Vector(),U.Rotator(),False);S.require(actor,'Structure spawn failed');actor.set_actor_label('Pier_Understructure_EF6_02');actor.set_editor_property('tags',[U.Name(TAG)])
                c=actor.static_mesh_component;c.modify();c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(U.load_asset(path(p)));c.set_collision_profile_name(U.Name('NoCollision'),True);c.set_cast_shadow(True)
                owned=[actor];p['actor']=actor.get_path_name();F.write(PROFILE,p);level.editor_set_game_view(True)
            elif mode=='RESTORE':
                S.require(p['stage']=='PREVIEW' and len(owned)==1,'Existing preview required');S.require(sub.destroy_actor(owned[0]),'Structure removal failed');owned=[];S.require(level.save_current_level(),'Restored map save failed');p['stage']='REJECTED';F.write(PROFILE,p);level.editor_set_game_view(p['original_game_view'])
            elif mode=='SAVE':
                S.require(p['stage']=='PREVIEW' and p.get('visual_verdict')=='IMPROVED','Reviewed improvement required');S.require(level.save_current_level(),'Explicit preview save failed');p.update(stage='SAVED_PARTIAL',save_pid=os.getpid());F.write(PROFILE,p)
            elif mode=='AUDIT':S.require(p['stage']=='SAVED_PARTIAL' and p['save_pid']!=os.getpid(),'Fresh saved process required')
            elif mode=='VIEW':level.editor_set_game_view(True)
            elif mode=='FINISH':level.editor_set_game_view(p['original_game_view'])
            r['asset']=facts(p,m);verify_world(p,O.observe(U,N),owned)
            if mode in ['IMPORT','SAVE','RESTORE','AUDIT','REPAIR_COLLISION']:
                current=packages();prior=S.read(ROOT/p['baseline_packages']);allowed={'SeaplaneVR/Maps/L_IslandJourney_V1.umap',path(p).removeprefix('/Game/')+'.uasset'}
                S.require(all(current[k]==v for k,v in prior.items() if k not in allowed),'Protected native package changed')
                S.require(set(current)-set(prior)=={path(p).removeprefix('/Game/')+'.uasset'},'Unexpected new native packages');r['packages']=current
            if mode in ['SAVE','REPAIR_COLLISION']:p['saved_packages']=(out/'result.json').relative_to(ROOT).as_posix();F.write(PROFILE,p)
            if mode=='AUDIT':
                S.require(r['packages']==S.read(ROOT/p['saved_packages'])['packages'],'Fresh saved package hashes differ')
                saved_world=(ROOT/p['saved_packages']).parent/'world-after.json.gz'
                S.compare_world(O.observe(U,N),json.loads(gzip.decompress(saved_world.read_bytes())),N.C)
        after=O.observe(U,N);F.world_file(out/'world-after.json.gz',after);r.update(actors=len(after['actors']),dirty_after=O.dirty_package_names(U),result='PIER_STRUCTURE_'+mode+'_PASS')
        S.require(set(r['dirty_after'])<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Unexpected resulting dirtiness')
    except Exception as e:r.update(result='FAIL',error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Pier operation failed'))
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json'),pid=r['pid']))
