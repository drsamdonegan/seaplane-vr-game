"""Inspect and author home shore planting through serial official Unreal MCP."""
from pathlib import Path
import os,json,gzip,math,runpy
H=Path(__file__).parent;OWNER=None;KEY='_aaa205_home_shore'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def verify(N,s,w):
    import copy
    normalized=copy.deepcopy(w)
    for g in s['groups']:
        if g['label'] not in s.get('applied',[]):continue
        replacement=next(x for x in s['groups'] if x['label']=='Island02_BeachGrass_'+g['label'][-1])
        row=normalized['actors'][g['actor']]['components'][g['component']]
        old=s['before']['actors'][g['actor']]['components'][g['component']]
        assert row['mesh']==replacement['mesh'] and row['materials']==replacement['materials']
        assert row['override_materials']==replacement['materials']
        row['mesh']=old['mesh'];row['materials']=old['materials'];row['override_materials']=old['override_materials']
    if stable(normalized)!=stable(s['before']):
        diffs=[]
        def walk(a,b,p=''):
            if type(a)!=type(b):diffs.append(dict(path=p,before=a,after=b));return
            if isinstance(a,dict):
                for k in set(a)|set(b):
                    if k not in a or k not in b:diffs.append(dict(path=p+'/'+k,before=a.get(k),after=b.get(k)))
                    else:walk(a[k],b[k],p+'/'+k)
            elif isinstance(a,list):
                if len(a)!=len(b):diffs.append(dict(path=p,before_length=len(a),after_length=len(b)))
                else:
                    for i,(x,y) in enumerate(zip(a,b)):walk(x,y,p+'/'+str(i))
            elif a!=b:diffs.append(dict(path=p,before=a,after=b))
        walk(stable(s['before']),stable(normalized));N.write(H/'unexpected-delta.json',diffs)
        raise AssertionError('Unexpected scene delta; inspect unexpected-delta.json')
def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER;world=N.clean_world(mode=='OPEN')
    ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);actors=U.get_editor_subsystem(U.EditorActorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None;before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('home-canopy-distance-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
        s=dict(before=before,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=actors.get_selected_level_actors());setattr(U,KEY,s)
        groups=[];meshes={}
        for a in actors.get_all_level_actors():
            label=a.get_actor_label()
            if not label.startswith(('HomeArt_Dressing_grass_','Island02_BeachGrass_')):continue
            c=a.get_component_by_class(U.InstancedStaticMeshComponent);assert c
            m=c.static_mesh;poses=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())]
            groups.append(dict(label=label,actor=a.get_path_name(),component=c.get_path_name(),mesh=m.get_path_name(),instances=c.get_instance_count(),poses=poses,
                materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],overrides=[x.get_path_name() if x else None for x in c.get_editor_property('override_materials')],
                start=c.get_editor_property('instance_start_cull_distance'),end=c.get_editor_property('instance_end_cull_distance'),collision=str(c.get_collision_enabled())))
            if m.get_path_name() not in meshes:
                meshes[m.get_path_name()]=dict(bounds_min=N.xyz(m.get_bounding_box().min),bounds_max=N.xyz(m.get_bounding_box().max),triangles=[m.get_num_triangles(i) for i in range(m.get_num_lods())],screens=list(sub.get_lod_screen_sizes(m)),materials=[x.material_interface.get_path_name() if x.material_interface else None for x in m.get_editor_property('static_materials')],sources=list(m.get_editor_property('asset_import_data').extract_filenames()))
        assert len(groups)==10;s['groups']=groups;s['meshes']=meshes
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0));N.write(H/'planting-inspection.json',dict(groups=groups,meshes=meshes))
        r.update(result='HOME_AND_COMPACT_SHORE_PLANTS_INSPECTED',actors=len(before['actors']),groups=[{k:v for k,v in g.items() if k not in ['poses','overrides']} for g in groups],meshes=meshes)
    elif mode=='SAVE':
        assert s and len(s.get('applied',[]))==5;before=O.observe(U,V);verify(N,s,before)
        dirty=[p.get_path_name() for p in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
        assert set(dirty)=={N.MAP},dirty
        assert U.EditorLoadingAndSavingUtils.save_map(ed.get_editor_world(),N.MAP)
        assert U.EditorLoadingAndSavingUtils.load_map(N.MAP);after=O.observe(U,V);verify(N,s,after);assert stable(after)==stable(before);N.clean_world()
        s['saved']=True;s['after']=after;(H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode(),mtime=0))
        reused={p.split('.')[0] for g in s['groups'] for p in [g['mesh'],*g['materials']]}
        assets={('unreal/SeaplaneVR/Content/'+p[6:]+'.uasset'):N.sha(N.ROOT/'unreal/SeaplaneVR/Content'/(p[6:]+'.uasset')) for p in reused}
        r.update(result='FIVE_HOME_TUFT_BINDINGS_SAVED_AND_REOPENED_EXACT',actors=len(after['actors']),groups=5,instances=470,packages={},reused_assets=assets,map_sha256=N.sha(N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'),flight_tests=False);N.write(H/'saved-manifest.json',r)
    elif mode=='CLOSE_SAVED':
        assert s and s.get('saved');verify(N,s,O.observe(U,V));assert stable(O.observe(U,V))==stable(s['after']);N.clean_world()
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        r['result']='SAVED_HOME_SHORE_PLANTING_CLOSED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR');return json.dumps(r)
    elif mode=='INSPECT_FOOT':
        assert s;target=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='SM_CliffMass_Rear03');mesh=target.get_component_by_class(U.StaticMeshComponent).static_mesh
        matches=[]
        for a in actors.get_all_level_actors():
            for c in a.get_components_by_class(U.StaticMeshComponent):
                if c.static_mesh==mesh:matches.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name(),pose=N.pose(c.get_world_transform()),visible=c.is_visible(),collision=str(c.get_collision_enabled())))
        sources=list(mesh.get_editor_property('asset_import_data').extract_filenames());body=mesh.get_editor_property('body_setup')
        proof=dict(mesh=mesh.get_path_name(),matches=matches,sources={p:N.sha(Path(p)) for p in sources},triangles=[mesh.get_num_triangles(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),materials=[x.material_interface.get_path_name() if x.material_interface else None for x in mesh.get_editor_property('static_materials')],collision_trace_flag=str(body.get_editor_property('collision_trace_flag')),double_sided=body.get_editor_property('double_sided_geometry'))
        N.write(H/'rear-foot-source.json',proof);r.update(result='REAR_CLIFF_FOOT_SOURCE_INSPECTED',mesh=proof['mesh'],matches=len(matches),triangles=proof['triangles'])
    elif mode=='INSPECT_SHORE':
        assert s;Q=N.module('probe_journey_spawn');rows=[];rays=[]
        for a in actors.get_all_level_actors():
            if not any(x in a.get_actor_label().lower() for x in ['beach','seabed','lagoonfloor']):continue
            if a.get_actor_location().x>100000:continue
            for c in a.get_components_by_class(U.StaticMeshComponent):
                m=c.static_mesh
                if not m:continue
                rows.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name(),mesh=m.get_path_name(),pose=N.pose(c.get_world_transform()),visible=c.is_visible(),collision=str(c.get_collision_enabled()),triangles=m.get_num_triangles(0),bounds_min=N.xyz(m.get_bounding_box().min),bounds_max=N.xyz(m.get_bounding_box().max),sources=list(m.get_editor_property('asset_import_data').extract_filenames())))
        for x in [-5000,-4800,-4600]:
            for y in range(-17000,-14999,200):
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,1800),U.Vector(x,y,-1800),U.Name('BlockAll'),True,[],U.DrawDebugTrace.NONE,True))
                rays.append(dict(x=x,y=y,hit=hit))
        N.write(H/'shore-inspection.json',dict(meshes=rows,rays=rays));r.update(result='CURRENT_SHORE_GEOMETRY_AND_CONTACTS_INSPECTED',meshes=len(rows),rays=len(rays))
    elif mode.startswith('APPLY_') or mode=='ORIGINAL':
        assert s;letters=[] if mode=='ORIGINAL' else list('ABCDE' if mode=='APPLY_ALL' else mode[6:]);assert set(letters)<=set('ABCDE')
        for g in s['groups']:
            if not g['label'].startswith('HomeArt_'):continue
            replacement=next(x for x in s['groups'] if x['label']=='Island02_BeachGrass_'+g['label'][-1]) if g['label'][-1] in letters else g
            c=U.find_object(None,g['component']);assert len(g['materials'])==len(replacement['materials'])==1
            c.modify();assert c.set_static_mesh(U.load_asset(replacement['mesh'])) or c.static_mesh.get_path_name()==replacement['mesh']
            c.set_material(0,U.load_asset(replacement['materials'][0]))
        s['applied']=[g['label'] for g in s['groups'] if g['label'].startswith('HomeArt_') and g['label'][-1] in letters]
        r.update(result='HOME_TUFT_PREVIEW_SELECTED',groups=s['applied'],instances=sum(g['instances'] for g in s['groups'] if g['label'] in s['applied']))
    elif mode.startswith('POSE_'):
        assert s;v=read(H/'views.json')[mode[5:].lower()];p=v['position_cm'];d=[b-a for a,b in zip(p,v['target_cm'])]
        rot=U.Rotator(math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),math.degrees(math.atan2(d[1],d[0])),0)
        ed.set_level_viewport_camera_info(U.Vector(*p),rot);level.editor_set_game_view(True);actors.clear_actor_selection_set();r['result']='SCENERY_CAMERA_SET'
    else:raise ValueError(mode)
    verify(N,s,O.observe(U,V))
    N.write(H/(run_id+'.json'),r);return json.dumps(r)
