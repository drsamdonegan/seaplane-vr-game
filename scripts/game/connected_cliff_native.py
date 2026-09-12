"""Serial native review of four connected cliff surfaces and their tree contacts."""
import copy,gzip,json,os,re,traceback
from pathlib import Path
import unreal as U

def asset(p,part):return p['destination']+'/'+part['name']
def actor_path(B,i):return B.S.MAP+'.L_IslandJourney_V1:PersistentLevel.StaticMeshActor_'+str(i)
def component(B,i):return U.load_object(None,actor_path(B,i)).static_mesh_component

def import_parts(p):return p['parts']+p.get('collision_parts',[])

def tree_displacement(root):
    return root['native_displacement_cm'] if 'native_displacement_cm' in root else [0,0,root['height_change_m']*100]

def verify(B,p,baseline):
    S=B.S; observed=B.O.observe(U,B.N); normal=copy.deepcopy(observed)
    if p['stage'] in ['PREVIEW','SAVED']:
        for part in p['parts']:
            ids=[part['renderer']]+(part['collision_role_ids'] if p.get('collision_ready') else [])
            for i in ids:
                c=component(B,i); ap=c.get_owner().get_path_name(); cp=c.get_path_name()
                row=normal['actors'][ap]['components'][cp]; old=baseline['actors'][ap]['components'][cp]
                expected_mesh=part.get('collision_asset',asset(p,part)) if i!=part['renderer'] else asset(p,part)
                S.require(row['mesh']==expected_mesh+'.'+expected_mesh.rsplit('/',1)[1],'Declared connected terrain binding')
                material=part.get('preview_material',part['material']) if i==part['renderer'] else part['material']
                expected=material+'.'+material.rsplit('/',1)[1]
                S.require(all(m==expected for m in row['materials']),'Preserved terrain surface material')
                for key in ['mesh','materials']:row[key]=copy.deepcopy(old[key])
                if i==part['renderer'] and part.get('preview_material'):
                    S.require(all(m==expected for m in row['override_materials']),'Declared plateau material override')
                    row['override_materials']=copy.deepcopy(old['override_materials'])
        for binding in p.get('additional_material_bindings',[]):
            c=component(B,binding['renderer']);ap=c.get_owner().get_path_name();cp=c.get_path_name();row=normal['actors'][ap]['components'][cp];old=baseline['actors'][ap]['components'][cp]
            expected=binding['material']+'.'+binding['material'].rsplit('/',1)[1]
            S.require(all(m==expected for m in row['materials']) and all(m==expected for m in row['override_materials']),'Declared adjoining plateau material')
            for key in ['materials','override_materials']:row[key]=copy.deepcopy(old[key])
        for root in p['tree_adjustments']:
            cp=root['component'];ap=cp.rsplit('.',1)[0];row=normal['actors'][ap]['components'][cp];old=baseline['actors'][ap]['components'][cp]
            S.require(observed['actors'][ap]['components'][cp]['instance_transforms_sha256']==B.N.C.digest(observed['actors'][ap]['components'][cp]['instance_local_transforms']),'Current instance digest')
            actual=row['instance_local_transforms'][root['index']];want=old['instance_local_transforms'][root['index']].copy()
            for axis,delta in enumerate(tree_displacement(root)):want[axis]+=delta
            S.require(max(abs(a-b) for a,b in zip(actual,want))<.02,'Exact grounded tree position')
            row['instance_local_transforms'][root['index']]=copy.deepcopy(old['instance_local_transforms'][root['index']])
            row['instance_transforms_sha256']=old['instance_transforms_sha256']
    S.compare_world(normal,baseline,B.N.C)
    return observed

def tree_binding(B,p,baseline,candidate=True):
    groups={}
    for root in p['tree_adjustments']:groups.setdefault(root['component'],[]).append(root)
    for cp,roots in groups.items():
        c=U.load_object(None,cp);c.modify();transforms=[c.get_instance_transform(i,False) for i in range(c.get_instance_count())]
        old=baseline['actors'][cp.rsplit('.',1)[0]]['components'][cp]
        for root in roots:
            point=old['instance_local_transforms'][root['index']][:3].copy()
            if candidate:
                for axis,delta in enumerate(tree_displacement(root)):point[axis]+=delta
            transforms[root['index']].translation=U.Vector(*point)
        B.S.require(c.batch_update_instances_transforms(0,transforms,False,True,True),'Ground tree roots')

def main(B,mode,run_id):
    S,A,O,F=B.S,B.A,B.O,B.F
    S.require(mode in ['INSPECT','IMPORT','READ','PREVIEW','CHECK','RESTORE','CLOSE','COLLISION_INSPECT','COLLISION_BIND','COLLISION_CHECK','SAVE','AUDIT','COST_BEACH','COST_CLOSE','MATERIAL_INSPECT','MATERIAL_BUILD','MATERIAL_PREVIEW','MATERIAL_EXTEND_INSPECT','MATERIAL_EXTEND_PREVIEW'] and re.fullmatch('[a-z0-9-]{1,70}',run_id),'Bounded connected cliff operation')
    p=S.read(B.PROFILE);out=Path(p['native_evidence_storage_root'])/run_id;S.require(not out.exists(),'Preserve native evidence');out.mkdir(parents=True)
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        baseline=json.loads(gzip.decompress((B.ROOT/p['baseline']/'world-after.json.gz').read_bytes()))
        pins=p['saved_packages'] if p['stage']=='SAVED' else S.read(B.ROOT/p['protected_receipt'])['packages']
        packages=A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'Protected saved packages')
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        S.require(B.N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor without PIE')
        S.require(set(O.dirty_package_names(U))<=({S.MAP} if p['stage']=='PREVIEW' else set()),'Only owned preview dirt')
        F.world_file(out/'world-before.json.gz',verify(B,p,baseline))
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED','New connected preview');r['parts']=[]
            for extra in p.get('collision_parts',[]):S.require(not U.EditorAssetLibrary.does_asset_exist(asset(p,extra)),'New full collision destination')
            for part in p['parts']:
                S.require(not U.EditorAssetLibrary.does_asset_exist(asset(p,part)),'New destination asset')
                rows=[]
                for i in [part['renderer']]+part['collision_role_ids']:
                    c=component(B,i);a=c.get_owner();S.require(a.get_actor_location()==U.Vector(0,-5700,0) and a.get_actor_scale3d()==U.Vector(.7,.7,1),'Compact placement')
                    rows.append(dict(component=c.get_path_name(),mesh=c.static_mesh.get_path_name(),facts=B.B.C.facts(c.static_mesh)))
                r['parts'].append(dict(name=part['name'],bindings=rows))
            p['stage']='INSPECTED';level.editor_set_game_view(True)
        elif mode=='IMPORT':
            S.require(p['stage']=='INSPECTED','Inspect all bindings first');r['parts']=[]
            I=B.module('_connected_import','import_navigation_runtime.py');I.common.enable_interchange_fbx()
            for part in import_parts(p):
                folder=B.ROOT/part['source_directory'];manifest=S.read(folder/'manifest.json');file=folder/(part['name']+'.fbx')
                S.require(S.sha(file)==manifest['fbx_sha256'],'Frozen source FBX');options,_=I.pipeline(file)
                task=U.AssetImportTask();task.filename=str(file);task.destination_path=p['destination'];task.destination_name=part['name'];task.automated=True;task.save=False;task.replace_existing=False;task.options=options
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                path=asset(p,part);S.require([str(x) for x in task.imported_object_paths]==[path+'.'+part['name']],'One intended part import')
                mesh=U.load_asset(path);mat=U.load_asset(part['material'])
                for i in range(len(mesh.get_editor_property('static_materials'))):mesh.set_material(i,mat)
                settings=sub.get_lod_build_settings(mesh,0)
                for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():settings.set_editor_property(k,v)
                sub.set_lod_build_settings(mesh,0,settings)
                for i in range(mesh.get_num_sections(0)):sub.enable_section_collision(mesh,False,0,i)
                facts=B.B.C.facts(mesh);S.require(facts['triangles']==[manifest['triangles']],'Source triangles')
                S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Explicit unbound asset save');r['parts'].append(dict(name=part['name'],facts=facts))
            p['stage']='IMPORTED'
        elif mode=='READ':
            S.require(p['stage'] in ['IMPORTED','PREVIEW','SAVED'],'Imported parts required')
            index=p.get('read_part_index',0);parts=import_parts(p);S.require(0<=index<len(parts),'Declared read part');part=parts[index];mesh=U.load_asset(asset(p,part))
            read_out=Path(p['readback_storage_root'])/run_id;S.require(not read_out.exists(),'Fresh external readback');read_out.mkdir(parents=True)
            L=B.module('_connected_read','cliff_lightmap_lods_native.py');r['readback']=L.read_lod(mesh,0,read_out,S,F,sub.get_num_uv_channels(mesh,0));r['readback'].update(uv_channels=sub.get_num_uv_channels(mesh,0),directory=str(read_out));r['part']=part['name']
            part['readback']=str(out);p['read_part_index']=index+1
        elif mode=='PREVIEW':
            S.require(p['stage']=='IMPORTED' and all(x.get('transport_verified') for x in import_parts(p)),'Verify every imported part')
            for part in p['parts']:
                c=component(B,part['renderer']);c.modify();S.require(c.set_static_mesh(U.load_asset(asset(p,part))),'Bind connected render mesh')
            tree_binding(B,p,baseline);p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode.startswith('MATERIAL_'):
            S.require(p['stage']=='PREVIEW','Connected preview required')
            r['material']=B.module('_connected_plateau_material','connected_plateau_material.py').main(B,p,mode)
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Owned unsaved preview');S.require(U.EditorLoadingAndSavingUtils.load_map(S.MAP),'Reload saved baseline');p['stage']='RESTORED';p.pop('collision_ready',None)
        elif mode.startswith('COLLISION_') or mode=='AUDIT':
            S.require(not p.get('distinct_collision_sources_pending'),'Preserve full underwater collision coverage until the dedicated collision sources are authored and verified')
            S.require(p.get('visual_selected'),'Visual selection required')
            if mode=='AUDIT':S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved editor');level.editor_set_game_view(True)
            operation='COLLISION_CHECK' if mode=='AUDIT' else mode;r['parts']=[]
            for part in p['parts']:
                local=dict(part,stage=p['stage'],visual_selected=True,replace_original_sectors=True,existing_collision_roles=True)
                collision_part=part
                if part.get('collision_asset'):
                    collision_part=next(x for x in p.get('collision_parts',[]) if asset(p,x)==part['collision_asset'])
                    S.require(collision_part.get('transport_verified'),'Verified full collision surface')
                for key in ['collision_ready','collision_inspected','collision_verified','original_collision_meshes']:
                    if key in part:local[key]=part[key]
                bridge=__import__('types').SimpleNamespace(S=S,N=B.N,F=F,ROOT=B.ROOT,SOURCE=B.ROOT/collision_part['source_directory'],NAME=collision_part['name'],owned=lambda part=part:[component(B,part['renderer']).get_owner()],module=B.module)
                evidence={};B.module('_connected_collision','eastern_cliff_collision.py').operation(bridge,operation,local,evidence,out)
                for key in ['collision_ready','collision_inspected','collision_verified','original_collision_meshes']:
                    if key in local:part[key]=local[key]
                r['parts'].append(dict(name=part['name'],evidence=evidence))
            if operation=='COLLISION_BIND':p['collision_ready']=True
            if operation=='COLLISION_CHECK':p['collision_verified']=True
            if operation=='COLLISION_CHECK':
                Q=B.module('_connected_tree_ground','probe_journey_spawn.py');world=B.N.world(U)
                keepers={component(B,part['collision_role_ids'][0]).get_owner() for part in p['parts']}
                ignored=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a not in keepers]
                contacts=S.read(B.ROOT/p['tree_contact_report'] if p.get('tree_contact_report') else B.ROOT/Path(p['source_directory']).parent/'support-inspection.json')['tree_contacts']
                lookup={(x['component'],x['index']):x for x in contacts};r['tree_ground']=[]
                for root in p['tree_adjustments']:
                    expected=lookup[(root['component'],root['index'])]['surfaces']['candidate'][0]*100
                    c=U.load_object(None,root['component']);pos=c.get_instance_transform(root['index'],True).translation
                    hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(pos.x,pos.y,10000),U.Vector(pos.x,pos.y,0),U.Name('Pawn'),False,ignored,U.DrawDebugTrace.NONE,False))
                    S.require(hit['blocking_hit'] and abs(hit['impact_point_cm'][2]-expected)<.25,'Grounded tree agrees with imported terrain')
                    r['tree_ground'].append(dict(component=root['component'],index=root['index'],expected_surface_z_cm=expected,hit=hit))
            if mode=='AUDIT':
                U.log('JOINTED_CLIFF_BUILD_VALIDITY_BEGIN '+run_id);U.SystemLibrary.execute_console_command(B.N.world(U),'DumpUnbuiltLightInteractions');U.log('JOINTED_CLIFF_BUILD_VALIDITY_END '+run_id)
        elif mode in ['COST_BEACH','COST_CLOSE']:
            S.require(p.get('visual_selected'),'Reviewed connected preview')
            return B.module('_connected_cost','jointed_cliff_cost.py').main(mode[5:].lower(),run_id,p,baseline,out)
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and all(p.get(k) for k in ['visual_selected','collision_verified','cost_verified','motion_reviewed']),'Review and affected validation before save')
            S.require(level.save_current_level(),'Save connected cliff map');p.update(stage='SAVED',save_pid=os.getpid(),saved_packages=A.packages());pins=p['saved_packages']
        elif mode=='CLOSE':S.require(not O.dirty_package_names(U),'Clean editor required')
        F.world_file(out/'world-after.json.gz',verify(B,p,baseline));packages=A.packages();S.require(all(packages.get(k)==v for k,v in pins.items()),'Protected original packages')
        r.update(result='CONTINUOUS_CLIFF_'+mode+'_PASS',stage=p['stage'],packages=packages,dirty=O.dirty_package_names(U));F.write(B.PROFILE,p)
        if mode=='CLOSE':U.SystemLibrary.execute_console_command(B.N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);S.require(r['result']!='FAIL',r.get('error','Connected operation failed'))
    return json.dumps(dict(result=r['result'],pid=r['pid'],receipt=str(out/'result.json')))
