"""Import and inspect the bounded beach profile before production acceptance."""
from pathlib import Path
import copy,gzip,json,os,traceback
import unreal as U

def main(B,mode,run_id):
    S,N,O,F,A=B.S,B.N,B.O,B.F,B.A
    root=Path(__file__).resolve().parents[2];profile=root/'scripts/game/beach_profile.json';p=S.read(profile)
    out=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/run_id
    S.require(mode in ['INSPECT','IMPORT','SAVE_ASSETS','PREVIEW','SURVEY','CONFORM','SAVE','AUDIT','RESTORE','CLOSE'] or mode in ['READ_'+str(i) for i in range(6)],'Declared beach profile operation')
    S.require(not out.exists(),'Fresh evidence');out.mkdir()
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),AAA_accepted=False)
    try:
        base=Path(p['baseline']);world=json.loads(gzip.decompress((base/'world-after.json.gz').read_bytes()));pins=S.read(base/'result.json')['packages'];dest='/Game/SeaplaneVR/Environment/BeachProfile_V1'
        level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
        S.require(N.world(U).get_outermost().get_path_name()==S.MAP and not level.is_in_play_in_editor(),'Production editor')
        S.require(A.packages()==p.get('native_packages',pins),'Current saved checkpoint')
        allowed_dirty={S.MAP} if p['stage']=='PREVIEW' else ({dest+'/'+n for n in ['SM_NAV_Beach','COLQ_SM_NAV_Beach','COLV_SM_NAV_Beach']} if mode.startswith('READ_') or mode=='SAVE_ASSETS' else set())
        S.require(set(O.dirty_package_names(U))<=allowed_dirty,'Only declared map or native-read asset dirt')
        def verify():
            now=O.observe(U,N);normal=copy.deepcopy(now)
            for g in p.get('targets',[]):
                c=normal['actors'][g['actor']]['components'][g['component']];expected=dest+'/'+g['name']+'.'+g['name'] if p['stage'] in ['PREVIEW','SAVED'] else g['mesh']
                S.require(c['mesh']==expected,'Declared mesh binding');c['mesh']=g['mesh']
            for g in p.get('contact_groups',[]):
                c=normal['actors'][g['actor']]['components'][g['component']];old=world['actors'][g['actor']]['components'][g['component']]
                expected=copy.deepcopy(g['original'])
                if p.get('contacts_conformed'):
                    for q in g['changes']:expected[q['index']][2]+=q['delta_z_cm']
                S.require(len(expected)==len(c['instance_local_transforms']),'Same dressing instance count')
                for a,b in zip(c['instance_local_transforms'],expected):
                    S.require(max(abs(x-y) for x,y in zip(a[:3]+a[7:],b[:3]+b[7:]))<.002 and abs(sum(x*y for x,y in zip(a[3:7],b[3:7])))>.999999,'Only declared measured dressing Z adjustments')
                for k in ['instance_count','instance_local_transforms','instance_transforms_sha256']:c[k]=old[k]
            S.compare_world(normal,world,N.C);return now
        before=verify();F.world_file(out/'world-before.json.gz',before)
        C=F.module('_beach_profile_facts','cliff_lightmap_native.py');I=F.module('_beach_profile_import','import_navigation_runtime.py')
        source=root/p['source_directory'];proof=S.read(source/'export-verification.json');S.require(proof['result']=='BEACH_PROFILE_EXPORT_PASS','Verified source files')
        if mode=='INSPECT':
            S.require(p['stage']=='DEFINED' and not U.EditorAssetLibrary.list_assets(dest,True,False),'Fresh derivative destination');p['targets']=[]
            names=['SM_NAV_Beach','COLQ_SM_NAV_Beach','COLV_SM_NAV_Beach']
            for ap,a in before['actors'].items():
                for cp,c in a['components'].items():
                    if str(c.get('mesh') or '').split('.')[-1] not in names:continue
                    obj=U.load_object(None,cp);mesh=obj.static_mesh
                    p['targets'].append(dict(actor=ap,component=cp,name=mesh.get_name(),mesh=mesh.get_path_name(),facts=C.facts(mesh),collision=I.common.collision_facts(mesh),screens=list(sub.get_lod_screen_sizes(mesh)),profile=str(obj.get_collision_profile_name())))
            S.require(len(p['targets'])==3,'One render/query/volume owner');p['stage']='INSPECTED';r['targets']=p['targets']
        elif mode=='IMPORT':
            S.require(p['stage']=='INSPECTED' and not U.EditorAssetLibrary.list_assets(dest,True,False),'Inspected unbound import');I.common.enable_interchange_fbx();r['assets']=[]
            for row in proof['rows']:S.require(S.sha(source/(row['name']+'.fbx'))==row['sha256'],'Frozen export')
            for g in p['targets']:
                file=source/(g['name']+'.fbx');options,_=I.pipeline(file);task=U.AssetImportTask();task.filename=str(file);task.destination_path=dest;task.automated=True;task.save=False;task.replace_existing=False;task.options=options
                U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
                path=dest+'/'+g['name'];S.require(list(task.imported_object_paths)==[path+'.'+g['name']],'Exact imported mesh');mesh=U.load_asset(path);original=U.load_asset(g['mesh'])
                for lod in range(1,g['facts']['lods']):S.require(sub.import_lod(mesh,lod,str(source/(g['name']+'_LOD'+str(lod)+'.fbx')))==lod,'Authored LOD import')
                mesh.set_editor_property('static_materials',original.get_editor_property('static_materials'))
                for lod in range(g['facts']['lods']):
                    build=sub.get_lod_build_settings(original,lod);sub.set_lod_build_settings(mesh,lod,build)
                    for section in range(mesh.get_num_sections(lod)):sub.enable_section_collision(mesh,g['name'].startswith('COL'),lod,section)
                if g['facts']['lods']>1:S.require(sub.set_lod_screen_sizes(mesh,g['screens']),'Original LOD screens')
                for key in ['light_map_coordinate_index','light_map_resolution']:mesh.set_editor_property(key,original.get_editor_property(key))
                for key in ['collision_trace_flag','double_sided_geometry']:mesh.get_editor_property('body_setup').set_editor_property(key,original.get_editor_property('body_setup').get_editor_property(key))
                facts=C.facts(mesh);S.require(facts['triangles']==g['facts']['triangles'] and facts['uv_channels']==g['facts']['uv_channels'] and facts['build']==g['facts']['build'],'Original topology/UV channels/build policy')
                S.require(U.EditorAssetLibrary.save_loaded_asset(mesh,False),'Save unbound derivative');r['assets'].append(facts)
            p.update(stage='IMPORTED',native_packages=A.packages())
        elif mode.startswith('READ_'):
            S.require(p['stage']=='IMPORTED','Read unbound saved derivatives');i=int(mode[-1]);name='SM_NAV_Beach' if i<4 else ['COLQ_SM_NAV_Beach','COLV_SM_NAV_Beach'][i-4];lod=i if i<4 else 0
            mesh=U.load_asset(dest+'/'+name)
            if i<4:r.update(F.module('_beach_profile_lod','cliff_lightmap_lods_native.py').read_lod(mesh,lod,out,S,F,sub.get_num_uv_channels(mesh,lod)))
            else:
                F.module('_beach_profile_collision_read','cliff_structure_collision_native.py').geometry(mesh,out)
                r.update(source_sha256=S.sha(out/'collision-source.json.gz'),render_sha256=S.sha(out/'collision-render.json.gz'))
            r.update(mesh=name,lod=lod)
        elif mode=='SAVE_ASSETS':
            S.require(p['stage']=='IMPORTED' and p.get('native_geometry_verified'),'Verified native readback')
            for g in p['targets']:S.require(U.EditorAssetLibrary.save_loaded_asset(U.load_asset(dest+'/'+g['name']),False),'Save verified derivative')
            p['native_packages']=A.packages()
        elif mode=='PREVIEW':
            S.require(p['stage']=='IMPORTED' and p.get('native_geometry_verified'),'Verified native geometry before preview')
            for g in p['targets']:
                c=U.load_object(None,g['component']);c.modify();S.require(c.set_static_mesh(U.load_asset(dest+'/'+g['name'])),'Coherent beach binding')
            p['stage']='PREVIEW';level.editor_set_game_view(True)
        elif mode=='SURVEY':
            S.require(p['stage']=='PREVIEW','Current beach preview')
            P=F.module('_beach_profile_hit','probe_journey_spawn.py')
            actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
            query=next(g for g in p['targets'] if g['name']=='COLQ_SM_NAV_Beach')
            owner=U.load_object(None,query['actor']);ignored=[a for a in actors if a!=owner]
            def trace(x,y):
                h=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(N.world(U),U.Vector(x,y,700),U.Vector(x,y,-1500),U.Name('Pawn'),True,ignored,U.DrawDebugTrace.NONE,False))
                h.pop('serialized_hit_result',None);return h
            field=p['field'];points=[]
            for ap,a in before['actors'].items():
                for cp,c in a['components'].items():
                    rows=c.get('instance_local_transforms',[])
                    if rows:
                        S.require(c['world_transform']==[0.,0.,0.,0.,0.,0.,1.,1.,1.,1.],'Survey uses world aligned instance owners')
                    for i,t in enumerate(rows):
                        if field['x_min']<t[0]<field['x_max'] and field['y_min']<t[1]<field['y_max']:
                            points.append(dict(actor=ap,component=cp,index=i,transform=t,label=a.get('label')))
            r['profile']=[dict(x=x,y=y,hit=trace(x,y)) for x in [1500,2500,3600,4800] for y in range(-19000,-16399,100)]
            r['static_contacts']=[]
            for ap,a in before['actors'].items():
                t=a['transform']
                if field['x_min']<t[0]<field['x_max'] and field['y_min']<t[1]<field['y_max']:
                    r['static_contacts'].append(dict(actor=ap,label=a['label'],transform=t,candidate=trace(*t[:2])))
            for q in points:q['candidate']=trace(*q['transform'][:2])
            component=U.load_object(None,query['component'])
            try:
                S.require(component.set_static_mesh(U.load_asset(query['mesh'])),'Temporary original query for contact comparison')
                for q in points:q['original']=trace(*q['transform'][:2])
                for q in r['static_contacts']:q['original']=trace(*q['transform'][:2])
            finally:
                S.require(component.set_static_mesh(U.load_asset(dest+'/'+query['name'])),'Restore candidate query after survey')
            r['contacts']=points
            r['route']=F.module('_beach_profile_route','lagoon_cosy_support.py').survey(U,S.read(root/'scripts/game/lagoon_cosy.json'),P,N)
            S.require(all(not q['hit']['blocking_hit'] for q in r['route']['sweeps']),'Clear route sweeps')
            S.require(r['route']['continuous_pier_ground'] and r['route']['max_pier_step_cm']<15,'Continuous pier approach')
            S.require(all(q['hit']['blocking_hit'] and q['hit']['impact_point_cm'][2]<=-600 for q in r['route']['depth']),'Departure depth preserved')
            p['survey_receipt']=str(out/'result.json')
        elif mode=='CONFORM':
            S.require(p['stage']=='PREVIEW' and not p.get('contacts_conformed'),'Measured contacts before conforming')
            prepared=[]
            for g in p['contact_groups']:
                c=U.load_object(None,g['component']);S.require(c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION,'Render-only ground dressing')
                expected=copy.deepcopy(g['original'])
                for q in g['changes']:expected[q['index']][2]+=q['delta_z_cm']
                rows=[]
                for a in expected:
                    t=U.Transform();t.translation=U.Vector(*a[:3]);t.rotation=U.Quat(*a[3:7]);t.scale3d=U.Vector(*a[7:]);rows.append(t)
                prepared.append((c,rows))
            for c,rows in prepared:c.modify();c.clear_instances();c.add_instances(rows,False,False,False)
            p['contacts_conformed']=True
        elif mode=='SAVE':
            S.require(p['stage']=='PREVIEW' and p.get('contacts_conformed') and p.get('visual_improved'),'Grounded and visually reviewed candidate')
            verify();S.require(level.save_current_level(),'Explicit accepted beach scene save');p.update(stage='SAVED',save_pid=os.getpid(),native_packages=A.packages())
        elif mode=='AUDIT':
            S.require(p['stage']=='SAVED' and p['save_pid']!=os.getpid(),'Fresh saved beach load');level.editor_set_game_view(True)
            U.log('BEACH_PROFILE_LIGHTING_BEGIN '+run_id);U.SystemLibrary.execute_console_command(N.world(U),'DumpUnbuiltLightInteractions');U.log('BEACH_PROFILE_LIGHTING_END '+run_id)
            p['fresh_pid']=os.getpid()
        elif mode=='RESTORE':
            S.require(p['stage']=='PREVIEW','Existing profile preview')
            for g in p.get('contact_groups',[]):
                c=U.load_object(None,g['component']);rows=[]
                for a in g['original']:
                    t=U.Transform();t.translation=U.Vector(*a[:3]);t.rotation=U.Quat(*a[3:7]);t.scale3d=U.Vector(*a[7:]);rows.append(t)
                c.modify();c.clear_instances();c.add_instances(rows,False,False,False)
            p['contacts_conformed']=False
            for g in p['targets']:
                c=U.load_object(None,g['component']);c.modify();S.require(c.set_static_mesh(U.load_asset(g['mesh'])),'Restore original beach')
            p['stage']='RESTORED';verify();S.require(level.save_current_level(),'Save restored map');p['native_packages']=A.packages()
        after=verify();F.world_file(out/'world-after.json.gz',after);current=A.packages()
        S.require(all(current[k]==v for k,v in pins.items() if k!='SeaplaneVR/Maps/L_IslandJourney_V1.umap' or p['stage'] not in ['RESTORED','SAVED']),'Original saved content unchanged')
        S.require(set(current)-set(pins)==({dest[6:]+'/'+n+'.uasset' for n in ['SM_NAV_Beach','COLQ_SM_NAV_Beach','COLV_SM_NAV_Beach']} if p['stage'] not in ['DEFINED','INSPECTED'] else set()),'Only declared derivatives')
        r.update(result='BEACH_PROFILE_'+mode+'_PASS',stage=p['stage'],packages=current,dirty=O.dirty_package_names(U));F.write(profile,p)
        if mode=='CLOSE':S.require(not O.dirty_package_names(U),'Save or restore first');U.SystemLibrary.execute_console_command(N.world(U),'QUIT_EDITOR')
    except Exception as e:r.update(error=str(e),traceback=traceback.format_exc())
    F.write(out/'result.json',r);return json.dumps(dict(result=r['result'],error=r.get('error'),receipt=str(out/'result.json')))
