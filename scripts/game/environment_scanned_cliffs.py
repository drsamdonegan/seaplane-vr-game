"""Fixed Blender cliff import and production preview, invoked serially through Unreal MCP."""
from pathlib import Path
import hashlib, importlib.util, json, os, re, traceback
import unreal as U

ROOT=Path(__file__).resolve().parents[2]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
def module(name,relative):
    spec=importlib.util.spec_from_file_location(name,ROOT/relative)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2,default=str)+'\n',encoding='utf-8')
def require(v,m):
    if not v:raise RuntimeError(m)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def facts(mesh,row,common):
    require(isinstance(mesh,U.StaticMesh),'Missing imported static mesh')
    bounds=common.mesh_bounds(mesh)
    require(mesh.get_num_triangles(0)==row['triangles'],'Native triangle count differs')
    require(mesh.get_num_sections(0)==1,'One material section expected')
    require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Nanite unexpectedly enabled')
    for actual,wanted in zip([bounds['min_cm'],bounds['max_cm']],row['bounds_unreal_cm']):
        require(max(abs(a-b) for a,b in zip(actual,wanted))<.04,'Native source bounds/axes differ')
    require(bounds['min_cm'][2]>=320,'Rock entered the shore walk-height band')
    collision=common.collision_facts(mesh)
    require(collision['simple_count']==0 and 'USE_COMPLEX_AS_SIMPLE' in collision['complexity'].upper(),'Static surface collision differs')
    return {'path':mesh.get_path_name(),'triangles':mesh.get_num_triangles(0),'bounds':bounds,
            'collision':collision,'lods':mesh.get_num_lods(),'material':mesh.get_material(0).get_path_name()}

def main(mode,run_id):
    require(mode in ['IMPORT','PREVIEW','SAVE','AUDIT','RESTORE','CLEARANCE'],'Unsupported fixed mode')
    require(re.fullmatch('[a-zA-Z0-9_-]{1,70}',run_id),'Safe fresh run id required')
    out=ROOT/'gates/mcp'/run_id;require(not out.exists(),'Preserve earlier receipts');out.mkdir(parents=True)
    result={'mode':mode,'run_id':run_id,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        N=module('_cliff_nav','scripts/game/make_navigation_scene.py')
        O=module('_cliff_observe','scripts/game/assign_production_cockpit.py')
        I=module('_cliff_import','scripts/game/import_navigation_runtime.py')
        C=module('_cliff_contract','scripts/game/navigation_scene_contract.py')
        p=read(ROOT/'scripts/game/environment_scanned_cliffs.json');source=ROOT/p['source_directory'];manifest=read(source/'manifest.json')
        require(manifest['result']=='BLENDER_SCANNED_CLIFFS_SAVED','Source not ready')
        for name,digest in manifest['files'].items():require(sha(source/name)==digest,'Source changed: '+name)
        level=U.get_editor_subsystem(U.LevelEditorSubsystem)
        world=N.world(U);require(world.get_outermost().get_path_name()==MAP and not level.is_in_play_in_editor(),'Production editor without PIE required')
        dirty=O.dirty_package_names(U)
        partial=p['destination']+'/Plane_004'
        allowed={MAP} if mode in ['SAVE','RESTORE','CLEARANCE'] else {partial} if mode=='IMPORT' else set()
        require(set(dirty)<=allowed,'Unrelated content is dirty')
        before=O.observe(U,N);result['world_before']=before
        expected={row['name']:row for row in manifest['assets']}
        actors=U.get_editor_subsystem(U.EditorActorSubsystem)
        owned={a.get_actor_label():a for a in actors.get_all_level_actors() if a.get_actor_label().startswith('EF3_Scan_')}
        if mode=='IMPORT':
            require(not owned,'Inspect existing cliff placement first')
            I.common.DEST=p['destination'];I.common.enable_interchange_fbx()
            result['assets']={}
            for name,row in expected.items():
                path=p['destination']+'/'+name
                require(not U.EditorAssetLibrary.does_asset_exist(path),'Do not overwrite an existing candidate')
                if name=='SM_ScannedLagoon_01' and U.EditorAssetLibrary.does_asset_exist(partial):
                    mesh=U.load_asset(partial)
                    require(mesh.get_num_triangles(0)==row['triangles'],'Inspected partial mesh changed')
                else:
                    override,settings=I.pipeline(source/(name+'.fbx'))
                    task=U.AssetImportTask();task.filename=str(source/(name+'.fbx'));task.destination_path=p['destination']
                    task.automated=True;task.replace_existing=False;task.save=False;task.options=override
                    U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
                    U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                    imported=[U.load_asset(q) for q in task.imported_object_paths]
                    require(len(imported)==1 and isinstance(imported[0],U.StaticMesh),'One static mesh import required')
                    mesh=imported[0]
                if mesh.get_path_name().split('.')[0]!=path:
                    require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),path),'Canonical mesh rename failed')
                    mesh=U.load_asset(path)
                mesh.set_material(0,U.load_asset(p['material']))
                mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
                sub.enable_section_collision(mesh,True,0,0)
                require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Imported asset save failed')
                result['assets'][name]=facts(mesh,row,I.common)
            C.equal(before,O.observe(U,N),'Import preserved production world')
            result['result']='CLIFF_ASSETS_IMPORTED'
        elif mode=='PREVIEW':
            require(not owned,'Cliff preview already exists')
            result['assets']={};result['created']=[]
            for name,row in expected.items():
                mesh=U.load_asset(p['destination']+'/'+name);result['assets'][name]=facts(mesh,row,I.common)
                actor=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(),U.Rotator())
                require(actor,'Actor spawn failed');actor.set_actor_label('EF3_Scan_'+name)
                actor.set_editor_property('tags',[U.Name('environment-finish:scan-v1')])
                c=actor.static_mesh_component;c.set_mobility(U.ComponentMobility.STATIC);c.set_static_mesh(mesh)
                c.set_collision_profile_name('BlockAll');c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS)
                c.set_editor_property('can_ever_affect_navigation',False)
                result['created'].append(actor.get_path_name())
            after=O.observe(U,N)
            for path in result['created']:after['actors'].pop(path)
            C.equal(before,after,'Preview preserved existing world fields')
            result['result']='UNSAVED_CLIFF_PREVIEW'
        else:
            require(len(owned)==len(expected),'Exact owned cliff set required')
            result['assets']={}
            for name,row in expected.items():
                actor=owned.get('EF3_Scan_'+name);require(actor,'Owned label missing')
                c=actor.static_mesh_component;mesh=c.get_editor_property('static_mesh')
                require(mesh.get_name()==name and mesh.get_path_name().startswith(p['destination']+'/'),'Owned asset binding differs')
                result['assets'][name]=facts(mesh,row,I.common)
                require(c.get_collision_enabled()==U.CollisionEnabled.QUERY_AND_PHYSICS and not c.is_simulating_physics(),'Expected static collision')
                if mode=='RESTORE': require(actors.destroy_actor(actor),'Owned preview removal failed')
            if mode=='CLEARANCE':
                import math
                probe=module('_scan_hit_record','scripts/game/probe_journey_spawn.py')
                ignored=[a for a in actors.get_all_level_actors() if a not in owned.values()]
                checks=[]
                for angle in [7,77,172]:
                    t=math.radians(angle)
                    start=U.Vector(0,-8000,1200);end=U.Vector(math.cos(t)*40000,-8000-math.sin(t)*40000,1200)
                    hit=U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False)
                    row=probe.hit_record(U,hit);checks.append({'kind':'positive_scanned_rock','angle':angle,'hit':row})
                for name,start,end,size in [
                    ('departure_additions_only',U.Vector(0,-13274.336,1000),U.Vector(0,76725.665,1000),U.Vector(1750,250,1000)),
                    ('dock_approach_additions_only',U.Vector(7965,-19000,210),U.Vector(8500,-16200,210),U.Vector(35,35,90))]:
                    hit=U.SystemLibrary.box_trace_single_by_profile(world,start,end,size,U.Rotator(),U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False)
                    checks.append({'kind':name,'hit':probe.hit_record(U,hit)})
                result['clearance_queries']=checks
                require(all(c['hit']['blocking_hit'] for c in checks[:3]),'Positive scanned collision control failed')
                require(all(not c['hit']['blocking_hit'] for c in checks[3:]),'Scanned geometry obstructs the reviewed route prism')
                C.equal(before,O.observe(U,N),'Read-only scanned clearance queries')
            if mode in ['SAVE','RESTORE']:require(level.save_current_level(),'Explicit map save failed')
            result['result']={'SAVE':'CLIFF_SCENE_SAVED','AUDIT':'CLIFF_SCENE_READBACK','RESTORE':'CLIFF_PREVIEW_RESTORED','CLEARANCE':'SCANNED_ADDITION_QUERIES'}[mode]
        result['dirty_after']=O.dirty_package_names(U)
        result['world_after']=O.observe(U,N)
        result['source_hashes']={str(f.relative_to(ROOT)):sha(f) for f in [Path(__file__),ROOT/'scripts/game/environment_scanned_cliffs.json',source/'manifest.json']}
    except Exception as error:
        result.update(error=str(error),traceback=traceback.format_exc())
    write(out/'result.json',result)
    require(result['result']!='FAIL',result.get('error','Cliff finish failed'))
    return json.dumps({'result':result['result'],'pid':os.getpid(),'receipt':str(out/'result.json'),
                       'assets':list(result.get('assets',{})),'dirty_after':result['dirty_after']})
