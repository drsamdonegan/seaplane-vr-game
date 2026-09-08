"""Serial Unreal MCP terrain import, coherent foliage preview, and explicit persistence."""
from pathlib import Path
import copy,gzip,hashlib,importlib.util,json,os,re,traceback
import unreal as U
ROOT=Path(__file__).resolve().parents[2]
MAP='/Game/SeaplaneVR/Maps/L_IslandJourney_V1'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def require(v,m):
    if not v:raise RuntimeError(m)
def module(n,p):
    s=importlib.util.spec_from_file_location(n,ROOT/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def normalized(v):
    if isinstance(v,dict):return {k:normalized(x) for k,x in v.items()}
    if isinstance(v,list):return [normalized(x) for x in v]
    if isinstance(v,str):return re.sub(r'0x[0-9A-Fa-f]+','0xADDRESS',v)
    return v
def import_assets(p,manifest,bindings):
    I=module('_reshape_import','scripts/game/import_navigation_runtime.py');I.common.DEST=p['destination'];I.common.enable_interchange_fbx()
    source=ROOT/p['source_directory'];sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);nav=read(ROOT/'scripts/game/navigation_profiles/island_nav_runtime_v1.json');progress=ROOT/'gates/environment-reshape/import-progress.json';results=read(progress) if progress.exists() else {}
    for cp,b in bindings.items():
        name=b['part'];rows=sorted([r for r in manifest['assets'] if r['part']==name],key=lambda r:r['lod']);path=p['destination']+'/'+name
        if name in results:
            mesh=U.load_asset(path);require(mesh and mesh.get_num_triangles(0)==rows[0]['triangles'],'Inspected completed import differs');continue
        original=U.load_asset(b['original_mesh']);require(isinstance(original,U.StaticMesh),'Original native terrain missing')
        require(not U.EditorAssetLibrary.does_asset_exist(path),'Inspect existing derivative before resuming: '+path)
        partial=path+'_001'
        if name=='COLQ_SM_NAV_InteriorCliff_03' and U.EditorAssetLibrary.does_asset_exist(partial):
            inspected=read(ROOT/'gates/mcp/ef7-partial-inspect-1/result.json');require(any(x['path']==partial+'.'+name+'_001' and x['triangles']==rows[0]['triangles'] for x in inspected['candidate_assets']),'Partial import was not inspected');mesh=U.load_asset(partial)
        else:
            override,_=I.pipeline(source/(name+'.fbx'));task=U.AssetImportTask();task.filename=str(source/(name+'.fbx'));task.destination_path=p['destination'];task.automated=True;task.save=False;task.options=override
            U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
            require(len(task.imported_object_paths)==1,'One terrain mesh expected');mesh=U.load_asset(task.imported_object_paths[0])
        if mesh.get_name()!=name:
            require(mesh.get_name()==name+'_001' and mesh.get_num_triangles(0)==rows[0]['triangles'],'Unexpected derivative identity')
            require(U.EditorAssetLibrary.rename_asset(mesh.get_path_name(),path),'Canonical derivative rename failed');mesh=U.load_asset(path)
        mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
        if rows[0]['role']=='scanned_cliff':
            options=U.StaticMeshReductionOptions();settings=U.Array(U.StaticMeshReductionSettings)
            for pct in [1,.5,.22,.08]:
                setting=U.StaticMeshReductionSettings();setting.percent_triangles=pct;settings.append(setting)
            options.reduction_settings=settings;options.auto_compute_lod_screen_size=True
            require(sub.set_lods(mesh,options)==4,'Four scanned cliff LODs required');screens=[1,.45,.2,.07]
        else:
            for row in rows[1:]:require(sub.import_lod(mesh,row['lod'],str(source/(row['name']+'.fbx')))==row['lod'],'Terrain LOD import failed')
            # import_lod supplies fresh defaults. Reapply the authored-source contract
            # to every LOD; otherwise it regenerates UVs and the shading basis.
            for row in rows:
                build=sub.get_lod_build_settings(mesh,row['lod'])
                build.generate_lightmap_u_vs=False
                build.recompute_normals=False
                build.recompute_tangents=False
                build.use_full_precision_u_vs=True
                sub.set_lod_build_settings(mesh,row['lod'],build)
            screens=[r['screen_size'] for r in nav['assets'][name]['lods']]
        # LOD imports may append a default slot when the source slot name differs.
        require(len(original.get_editor_property('static_materials'))<=1,'Reviewed one-slot terrain required')
        for lod in range(mesh.get_num_lods()):
            for section in range(mesh.get_num_sections(lod)):sub.set_lod_material_slot(mesh,0,lod,section)
        mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
        require(sub.set_lod_screen_sizes(mesh,screens),'Terrain LOD thresholds failed')
        mesh.get_editor_property('body_setup').set_editor_property('collision_trace_flag',original.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))
        for lod in range(mesh.get_num_lods()):
            for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,rows[0]['role']!='render',lod,section)
        require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit terrain asset save failed')
        bounds=I.common.mesh_bounds(mesh)
        require(mesh.get_num_triangles(0)==rows[0]['triangles'],'Base triangle count differs: '+name)
        for a,bound in zip([bounds['min_cm'],bounds['max_cm']],rows[0]['bounds_unreal_cm']):require(max(abs(x-y) for x,y in zip(a,bound))<.08,'Native bounds/axes differ: '+name)
        results[name]={'path':mesh.get_path_name(),'triangles':[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],'screen_sizes':list(sub.get_lod_screen_sizes(mesh)),'bounds':bounds,'collision':I.common.collision_facts(mesh),'materials':[mesh.get_material(i).get_path_name() if mesh.get_material(i) else None for i in range(len(mesh.get_editor_property('static_materials')))]}
        (ROOT/'gates/environment-reshape/import-progress.json').write_text(json.dumps(results,indent=2)+'\n')
    (source/'native-facts.json').write_text(json.dumps(results,indent=2)+'\n')
    return results
def apply(p,migration,bindings,restore):
    for cp,b in bindings.items():
        c=U.find_object(None,cp);require(isinstance(c,U.StaticMeshComponent),'Inspected terrain component missing')
        require(not c.is_simulating_physics(),'Static terrain required');mesh=U.load_asset(b['original_mesh'] if restore else p['destination']+'/'+b['part']);require(mesh,'Terrain derivative missing')
        c.modify();require(c.set_static_mesh(mesh),'Native terrain mesh replacement failed')
    for row in migration['rows']:
        if 'component' in row:
            c=U.find_object(None,row['component']);require(c.get_instance_count()==row['count'],'Foliage count changed');c.modify()
            if row['instances']:
                transforms=[c.get_instance_transform(i,False) for i in range(row['count'])]
                for item in row['instances']:transforms[item['index']].translation=U.Vector(*(item['before'][:3] if restore else item['position_cm']))
                require(c.batch_update_instances_transforms(0,transforms,False,True,True),'Foliage root batch update failed')
        else:
            a=U.find_object(None,row['actor']);a.modify();a.set_actor_location(U.Vector(*(row['before'][:3] if restore else row['position_cm'])),False,True)
def verify_world(p,migration,bindings,baseline,after,N,restore=False):
    normal=copy.deepcopy(after)
    for cp,b in bindings.items():
        c=normal['actors'][b['actor']]['components'][cp];wanted=b['original_mesh'] if restore else p['destination']+'/'+b['part']+'.'+b['part']
        require(c['mesh']==wanted,'Terrain binding differs: '+cp);c['mesh']=b['original_mesh']
    for row in migration['rows']:
        if 'component' in row:
            c=normal['actors'][row['actor']]['components'][row['component']]
            require(c['instance_transforms_sha256']==N.C.digest(c['instance_local_transforms']),'Observed instance digest is inconsistent')
            for item in row['instances']:
                actual=c['instance_local_transforms'][item['index']];wanted=item['before'][:3] if restore else item['position_cm']
                require(max(abs(a-b) for a,b in zip(actual[:3],wanted))<.02,'Foliage root readback differs')
                actual[:3]=item['before'][:3]
            c['instance_transforms_sha256']=baseline['actors'][row['actor']]['components'][row['component']]['instance_transforms_sha256']
        else:
            a=normal['actors'][row['actor']];wanted=row['before'][:3] if restore else row['position_cm']
            require(max(abs(x-y) for x,y in zip(a['transform'][:3],wanted))<.02,'Coastal root readback differs');a['transform'][:3]=row['before'][:3]
            for cp,c in a['components'].items():
                old=baseline['actors'][row['actor']]['components'][cp]
                for key in ['relative_transform','world_transform']:
                    if key in c:c[key][:3]=old[key][:3]
    N.C.equal(normalized(normal),normalized(baseline),'Only terrain bindings and reviewed root positions may change')
def clearance(p,bindings,world):
    import math
    probe=module('_reshape_hits','scripts/game/probe_journey_spawn.py');actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors();migration=read(ROOT/p['source_directory']/'foliage-migration.json');owned={b['actor'] for b in bindings.values()}|{r['actor'] for r in migration['rows']};ignored=[a for a in actors if a.get_path_name() not in owned];rows=[]
    for angle in [7,77,172]:
        t=math.radians(angle);hit=U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(0,-8000,1200),U.Vector(math.cos(t)*40000,-8000-math.sin(t)*40000,1200),U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False)
        rows.append({'kind':'positive_reshaped_wall','angle':angle,'hit':probe.hit_record(U,hit)})
    for name,start,end,size in [('departure_changed_terrain_and_vegetation',U.Vector(0,-13274.336,1000),U.Vector(0,76725.665,1000),U.Vector(1750,250,1000)),('dock_approach_changed_terrain_and_vegetation',U.Vector(7965,-19000,210),U.Vector(8500,-16200,210),U.Vector(35,35,90))]:
        hit=U.SystemLibrary.box_trace_single_by_profile(world,start,end,size,U.Rotator(),U.Name('PhysicsActor'),False,ignored,U.DrawDebugTrace.NONE,False);rows.append({'kind':name,'hit':probe.hit_record(U,hit)})
    require(all(x['hit']['blocking_hit'] for x in rows[:3]),'Positive reshaped collision controls failed');require(all(not x['hit']['blocking_hit'] for x in rows[3:]),'Reshaped terrain blocks the route prism')
    ground_actors={b['actor'] for b in bindings.values() if b['part'].startswith('COLQ_')};ground_ignored=[a for a in actors if a.get_path_name() not in ground_actors]
    samples=[r for r in migration['rows'] if 'component' not in r]+[r['instances'][0] for r in migration['rows'] if r.get('instances')]
    for sample in samples:
        x,y,z=sample['ground_after_m'];target=[x*100,-y*100,z*100]
        hit=U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(target[0],target[1],target[2]+100),U.Vector(target[0],target[1],target[2]-100),U.Name('Pawn'),True,ground_ignored,U.DrawDebugTrace.NONE,False)
        record=probe.hit_record(U,hit);rows.append({'kind':'migrated_ground_positive','expected_cm':target,'hit':record})
        require(record['blocking_hit'],'Migrated root lost native traversal ground')
        require(max(abs(a-b) for a,b in zip(record['impact_point_cm'],target))<.3,'Migrated ground differs by more than 3mm')
    return rows
def native_facts(p,manifest):
    I=module('_reshape_facts','scripts/game/import_s21.py');sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);rows={}
    for r in manifest['assets']:
        if r['lod']:continue
        name=r['part'];mesh=U.load_asset(p['destination']+'/'+name);require(isinstance(mesh,U.StaticMesh),'Saved derivative missing')
        b=I.mesh_bounds(mesh);require(mesh.get_num_triangles(0)==r['triangles'],'Saved base triangles differ')
        for a,w in zip([b['min_cm'],b['max_cm']],r['bounds_unreal_cm']):require(max(abs(x-y) for x,y in zip(a,w))<.08,'Saved source bounds differ')
        require(not mesh.get_editor_property('nanite_settings').get_editor_property('enabled'),'Unexpected Nanite')
        rows[name]={'path':mesh.get_path_name(),'triangles':[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],'screen_sizes':list(sub.get_lod_screen_sizes(mesh)),'bounds':b,'collision':I.collision_facts(mesh),'materials':[mesh.get_material(i).get_path_name() if mesh.get_material(i) else None for i in range(len(mesh.get_editor_property('static_materials')))]}
    expected=read(ROOT/p['source_directory']/'native-facts.json');require(rows==expected,'Saved native geometry/material/collision facts differ from import')
    return rows
def main(mode,run_id):
    require(mode in ['INSPECT','IMPORT','PREVIEW','MATERIALS','CLEARANCE','SAVE','AUDIT','RESTORE'],'Fixed reshape mode required');require(re.fullmatch('[a-zA-Z0-9_-]{1,70}',run_id),'Fresh safe run ID required')
    out=ROOT/'gates/mcp'/run_id;require(not out.exists(),'Preserve earlier receipts');out.mkdir(parents=True)
    r={'mode':mode,'pid':os.getpid(),'result':'FAIL','AAA_accepted':False}
    try:
        p=read(ROOT/'scripts/game/navigation_profiles/lagoon_steepening_v1.json');source=ROOT/p['source_directory'];manifest=read(source/'manifest.json');migration=read(source/'foliage-migration.json')
        require(manifest['result']=='BLENDER_LAGOON_RESHAPE_SAVED' and not migration['misses'],'Complete Blender derivatives required')
        require(manifest['parameters']==p,'Profile no longer describes the saved geometry')
        for name,h in manifest['files'].items():require(hashlib.sha256((source/name).read_bytes()).hexdigest()==h,'Source changed: '+name)
        N=module('_reshape_nav','scripts/game/make_navigation_scene.py');O=module('_reshape_world','scripts/game/assign_production_cockpit.py')
        world=N.world(U);level=U.get_editor_subsystem(U.LevelEditorSubsystem);require(world.get_outermost().get_path_name()==MAP and not level.is_in_play_in_editor(),'Production editor without PIE required')
        dirty=set(O.dirty_package_names(U));allowed={MAP} if mode in ['MATERIALS','CLEARANCE','SAVE','AUDIT','RESTORE'] else set()
        if mode in ['INSPECT','IMPORT']:allowed.update(x for x in dirty if x.startswith(p['destination']+'/'))
        require(dirty<=allowed,'Unrelated dirty packages')
        baseline_file=ROOT/migration['baseline_world'];require(hashlib.sha256(baseline_file.read_bytes()).hexdigest()==migration['baseline_world_sha256'],'Pinned baseline changed')
        r['before']=O.observe(U,N);baseline=json.loads(gzip.decompress(baseline_file.read_bytes()));parts={x['part']:x for x in manifest['assets'] if x['lod']==0};bindings={}
        for ap,a in baseline['actors'].items():
            for cp,c in a.get('components',{}).items():
                mesh=c.get('mesh','') or '';name=mesh.rsplit('.',1)[-1]
                if name in parts and (a['label'].startswith('NavRuntime_') or a['label'].startswith('EF3_Scan_')):
                    bindings[cp]={'actor':ap,'part':name,'original_mesh':mesh,'original':c}
        require(len(bindings)==len(parts),'Every derivative must bind to one inspected terrain component')
        r['bindings']={cp:{k:v for k,v in row.items() if k!='original'} for cp,row in bindings.items()}
        if mode in ['INSPECT','IMPORT','PREVIEW']:N.C.equal(normalized(r['before']),normalized(baseline),'Saved EF6 baseline must still match')
        if mode=='INSPECT':
            r['candidate_assets']=[{'path':path,'triangles':U.load_asset(path).get_num_triangles(0)} for path in U.EditorAssetLibrary.list_assets(p['destination'],True,False)]
            r['native_api']={n:str(getattr(U.HierarchicalInstancedStaticMeshComponent,n).__doc__) for n in ['get_instance_transform','update_instance_transform','batch_update_instances_transforms']}
            r['native_api']['set_lods']=str(U.StaticMeshEditorSubsystem.set_lods.__doc__)
        elif mode=='IMPORT':r['assets']=import_assets(p,manifest,bindings)
        elif mode in ['PREVIEW','RESTORE']:apply(p,migration,bindings,mode=='RESTORE')
        elif mode=='MATERIALS':
            sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);progress=ROOT/'gates/environment-reshape/import-progress.json';facts=read(progress)
            inspected=read(ROOT/'gates/mcp/ef7-preview-1/result.json');require(inspected['result']=='FAIL' and 'materials: list inventory differs' in inspected['error'],'Inspect the LOD material defect first')
            for cp,b in bindings.items():
                name=b['part']
                if parts[name]['role']!='render':continue
                mesh=U.load_asset(p['destination']+'/'+name);original=U.load_asset(b['original_mesh']);require(len(original.get_editor_property('static_materials'))==1,'Single original material expected')
                for lod in range(mesh.get_num_lods()):
                    for section in range(mesh.get_num_sections(lod)):sub.set_lod_material_slot(mesh,0,lod,section)
                mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'));require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Canonical material slot save failed')
                facts[name]['materials']=[mesh.get_material(0).get_path_name()]
            progress.write_text(json.dumps(facts,indent=2)+'\n')
            (source/'native-facts.json').write_text(json.dumps(facts,indent=2)+'\n')
        elif mode=='CLEARANCE':r['clearance']=clearance(p,bindings,world)
        if mode in ['SAVE','RESTORE']:require(level.save_current_level(),'Explicit production map save failed')
        if mode in ['SAVE','AUDIT']:r['assets']=native_facts(p,manifest)
        r['after']=O.observe(U,N);r['dirty_after']=O.dirty_package_names(U)
        if mode in ['INSPECT','IMPORT']:N.C.equal(normalized(r['before']),normalized(r['after']),'Read/import must preserve the world')
        else:verify_world(p,migration,bindings,baseline,r['after'],N,mode=='RESTORE')
        r['result']='LAGOON_RESHAPE_'+mode
    except Exception as error:r.update(error=str(error),traceback=traceback.format_exc())
    (out/'result.json').write_text(json.dumps(r,indent=2,default=str)+'\n',encoding='utf-8')
    require(r['result']!='FAIL',r.get('error','Reshape operation failed'))
    return json.dumps({'result':r['result'],'pid':r['pid'],'receipt':str(out/'result.json'),'dirty_after':r['dirty_after']})
