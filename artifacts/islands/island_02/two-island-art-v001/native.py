"""Serial MCP art inspection and revision; no aircraft or flight automation."""
from pathlib import Path
import json, gzip, math, os, re
H=Path(__file__).parent
KEY='_aaa197_environment_art'
DEST='/Game/SeaplaneVR/Islands/HomeRefresh_V2'
OWNER_PID=None # Editor15616 closed normally after save/reopen; inspect and rebind before reuse.
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable_world(value):
    value=json.loads(re.sub(r'0x[0-9A-Fa-f]+','ADDR',json.dumps(value)))
    for actor in value['actors'].values():
        cs=actor['components']
        for key in list(cs):
            if cs[key]['class']=='/Script/Engine.BillboardComponent':
                row=cs.pop(key);assert row['hidden_in_game'] and not row['cast_shadow']
                cs[re.sub(r'\.BillboardComponent_\d+$','.BillboardComponent_EDITOR',key)]=row
    return value
def main(N,mode,run_id):
    U=N.U; E=U.MaterialEditingLibrary
    assert os.getpid()==OWNER_PID, 'Archived owner is closed; inspect the next editor before rebinding'
    world=N.clean_world(mode=='OPEN')
    ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    actors=U.get_editor_subsystem(U.EditorActorSubsystem)
    s=getattr(U,KEY,None)
    result=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None
        O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene')
        before=O.observe(U,V)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
        s=dict(camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=actors.get_selected_level_actors())
        setattr(U,KEY,s)
        W=N.module('new_island_water_native')
        inventory=[];materials={}
        for a in actors.get_all_level_actors():
            if a.is_hidden_ed():continue
            for c in a.get_components_by_class(U.StaticMeshComponent):
                mesh=c.get_editor_property('static_mesh')
                if not mesh or not c.is_visible():continue
                origin,extent=a.get_actor_bounds(False)
                mats=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
                inventory.append(dict(label=a.get_actor_label(),component=c.get_path_name(),mesh=mesh.get_path_name(),materials=mats,origin=N.xyz(origin),extent=N.xyz(extent),instances=c.get_instance_count() if isinstance(c,U.InstancedStaticMeshComponent) else None))
                for path in mats:
                    if path and (('HomeRefresh' in path) or ('LightEven' in path)) and path not in materials:
                        mi=U.load_asset(path);mat=mi.get_editor_property('parent')
                        sig,graph=W.graph_proof(N,mat)
                        materials[path]=dict(parent=mat.get_path_name(),signature=sig,graph=graph,scalars=[dict(name=str(x.parameter_info.name),value=x.parameter_value) for x in mi.get_editor_property('scalar_parameter_values')])
        N.write(H/'inventory.json',inventory);N.write(H/'materials-before.json',materials)
        actors.clear_actor_selection_set();level.editor_set_game_view(True)
        result.update(result='ART_BASELINE_INSPECTED',actors=len(before['actors']),components=len(inventory))
    elif mode=='LEDGE_SURVEY':
        Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());ignored=[a for a in allactors if not any(t in a.get_actor_label() for t in ('NAV_','Cliff','LightingSector'))]
        hits=[]
        for j,height in enumerate([800,1400,2100,2800,3500]):
            for i in range(28):
                t=math.radians(150+i*8);v=U.Vector(math.cos(t),math.sin(t),0);start=U.Vector(0,-12000,height)
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,start+v*18000,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                if not hit['blocking_hit']:continue
                q=hit['impact_point_cm'];x=q[0]+v.x*45;y=q[1]+v.y*45
                root=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,height+200),U.Vector(x,y,height-180),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                if not root['blocking_hit'] or root['impact_normal'][2]<.50:continue
                p=root['impact_point_cm']
                if any(sum((p[k]-r['position'][k])**2 for k in range(3))<350**2 for r in hits):continue
                hits.append(dict(position=p,normal=root['impact_normal'],variant=(i+j)%3,scale=.2+.18*(.5+.5*math.sin(i*4.3+j*2.1)),yaw=(i*137.5+j*23)%360,component=root['component']))
        N.write(H/'ledge-plan.json',hits);result.update(result='NATIVE_LEDGE_ROOTS_INSPECTED',plants=len(hits))
    elif mode=='LEDGE_APPLY':
        assert not s.get('ledges')
        F=N.module('place_foliage_rollout');detail=read(H/'dressing-survey.json')['assets'];rows=read(H/'ledge-plan.json');added=[]
        for variant in range(3):
            src=detail['Island02_Canopy_SM_Veg_small_tree_'+str(variant).zfill(2)];template=U.find_object(None,src['component']).get_owner();items=[r for r in rows if r['variant']==variant]
            if not items:continue
            a=actors.spawn_actor_from_class(template.get_class(),U.Vector(0,0,0),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_LedgePlants_'+str(variant));a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Detail'))
            c=F.live_hism(a);c.set_mobility(U.ComponentMobility.MOVABLE)
            c=F.live_hism(a);c.set_static_mesh(U.load_asset(src['mesh']))
            c=F.live_hism(a);c.set_collision_profile_name(U.Name('NoCollision'));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            c=F.live_hism(a);c.set_cull_distances(15000,23000)
            for i,m in enumerate(src['materials']):F.live_hism(a).set_material(i,U.load_asset(m))
            ts=[U.Transform(U.Vector(r['position'][0],r['position'][1],r['position'][2]-12),U.Rotator(pitch=0,yaw=r['yaw'],roll=0),U.Vector(r['scale'],r['scale'],r['scale'])) for r in items]
            c=F.live_hism(a);c.add_instances(ts,False,True,False);c.set_bounds_scale(1.0);assert c.get_instance_count()==len(ts)
            added.append(dict(actor=a.get_path_name(),count=len(ts)))
        s['ledges']=added;N.write(H/'ledge-applied.json',added);result.update(result='HOME_CLIFF_LEDGE_GROWTH_ADDED',plants=len(rows))
    elif mode=='LIGHT_REFINE':
        assert s and not s.get('light')
        replacements={}
        for name,src in [('HomeRockLight02','/Game/SeaplaneVR/Islands/HomeRefresh_V1/MI_HomeRockLight01'),('SmallRockLight02','/Game/SeaplaneVR/Islands/Island02/LightEven_V1/MI_Even01')]:
            mi=U.EditorAssetLibrary.duplicate_asset(src,DEST+'/MI_'+name);assert mi
            E.set_material_instance_scalar_parameter_value(mi,'ReflectedCausticStrength',.24);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
            replacements[U.load_asset(src).get_path_name()]=mi.get_path_name()
        changes=[]
        for a in actors.get_all_level_actors():
            for c in a.get_components_by_class(U.StaticMeshComponent):
                for i in range(c.get_num_materials()):
                    old=c.get_material(i)
                    if old and old.get_path_name() in replacements:
                        new=replacements[old.get_path_name()];c.set_material(i,U.load_asset(new));changes.append(dict(component=c.get_path_name(),slot=i,old=old.get_path_name(),new=new))
        s['light']=changes;N.write(H/'light-assignments.json',changes);result.update(result='BOTH_ISLANDS_GENTLER_REFLECTED_LIGHT',strength=.24,slots=len(changes))
    elif mode=='COAST_ROCK_SURVEY':
        Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());ignored=[a for a in allactors if not any(t in a.get_actor_label() for t in ('NAV_','Cliff','LightingSector'))]
        hits=[];centre=U.Vector(0,-15000,450)
        for i,angle in enumerate([163,181,203,220,238,257,279,299,317,339,355,377]):
            t=math.radians(angle);outward=U.Vector(math.cos(t),math.sin(t),0)
            hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,centre+outward*60000,centre,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
            if not hit['blocking_hit']:continue
            p=hit['impact_point_cm'];x=p[0]+outward.x*(380+140*math.sin(i*4.1));y=p[1]+outward.y*(380+140*math.sin(i*4.1))
            bed=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,400),U.Vector(x,y,-5000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
            if not bed['blocking_hit'] or bed['impact_point_cm'][2]>100:continue
            hits.append(dict(x=x,y=y,bed_z=bed['impact_point_cm'][2],height=450+400*(.5+.5*math.sin(i*3.3)),width=1000+650*(.5+.5*math.cos(i*4.7)),yaw=angle+27*i,ground=bed['component']))
        src=next(x for x in read(H/'inventory.json') if x['label']=='Island02_CoastalBoulder01_00');c=U.find_object(None,src['component']);mesh=c.get_editor_property('static_mesh');b=mesh.get_bounds()
        N.write(H/'coast-rock-plan.json',dict(placements=hits,source=dict(src,origin=N.xyz(b.origin),extent=N.xyz(b.box_extent),collision=str(c.get_collision_enabled()))))
        result.update(result='OUTER_COAST_ROCK_ROOTS_INSPECTED',rocks=len(hits))
    elif mode=='COAST_ROCK_APPLY':
        assert s and not s.get('rocks')
        plan=read(H/'coast-rock-plan.json');src=plan['source'];records=[]
        for i,row in enumerate(plan['placements']):
            ext=src['extent'];origin=src['origin'];sx=row['width']/(ext[0]*2);sy=sx*(.85+.25*math.sin(i*3.7)**2);sz=(row['height']-row['bed_z']+140)/(ext[2]*2)
            z=row['bed_z']-100-(origin[2]-ext[2])*sz
            a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(row['x'],row['y'],z),U.Rotator(pitch=0,yaw=row['yaw'],roll=0));a.set_actor_label('HomeArt_CoastalBoulder_'+str(i).zfill(2));a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Coast'))
            c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(src['mesh']));c.set_material(0,U.load_asset(DEST+'/MI_HomeRockLight02'));c.set_collision_profile_name(U.Name('BlockAll'));c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);a.set_actor_scale3d(U.Vector(sx,sy,sz))
            records.append(dict(actor=a.get_path_name(),pose=N.pose(a.get_actor_transform()),bed_z=row['bed_z']))
        s['rocks']=records;N.write(H/'coast-rocks-applied.json',records);result.update(result='HOME_OUTER_COAST_BOULDERS_ADDED',rocks=len(records))
    elif mode=='COASTAL_TREES':
        assert s and not s.get('trees')
        F=N.module('place_foliage_rollout');detail=read(H/'detail-inspection.json');groups={};records=[]
        for i,row in enumerate(detail['coastal_trees']):groups.setdefault(i%3,[]).append(row)
        for variant,rows in groups.items():
            src=detail['sources']['Island02_Canopy_SM_Veg_broadleaf_rim_'+str(variant).zfill(2)];template=U.find_object(None,src['component']).get_owner()
            a=actors.spawn_actor_from_class(template.get_class(),U.Vector(0,0,0),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_CoastalTrees_'+str(variant));a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Detail'))
            c=F.live_hism(a);c.set_mobility(U.ComponentMobility.MOVABLE)
            c=F.live_hism(a);c.set_static_mesh(U.load_asset(src['mesh']))
            c=F.live_hism(a);c.set_collision_profile_name(U.Name('NoCollision'));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            for i,m in enumerate(src['materials']):F.live_hism(a).set_material(i,U.load_asset(m))
            transforms=[]
            for row in rows:
                old=U.find_object(None,row['component']);assert str(old.get_collision_enabled())==row['collision']
                # Retain the original trunk collision while replacing only its render geometry.
                old.set_visibility(False,False);old.set_cast_shadow(False)
                pose=row['pose'];factor=row['extent'][2]/src['extent'][2];scale=[v*factor for v in pose['scale']]
                transforms.append(U.Transform(U.Vector(*pose['location_cm']),U.Quat(*pose['quaternion_xyzw']).rotator(),U.Vector(*scale)))
            c=F.live_hism(a);c.add_instances(transforms,False,True,False);c.set_bounds_scale(1.0)
            records.append(dict(actor=a.get_path_name(),source=src['label'],old_components=[r['component'] for r in rows],count=len(rows)))
        s['trees']=records;N.write(H/'coastal-trees-applied.json',records);result.update(result='COASTAL_TREE_RENDER_GEOMETRY_REPLACED',trees=15)
    elif mode=='DETAIL_INSPECT':
        W=N.module('new_island_water_native');rows=[];graphs={}
        for a in actors.get_all_level_actors():
            if a.get_actor_label().startswith('EF4_Coastal'):
                c=a.get_component_by_class(U.StaticMeshComponent);mesh=c.get_editor_property('static_mesh');b=mesh.get_bounds()
                rows.append(dict(label=a.get_actor_label(),component=c.get_path_name(),pose=N.pose(c.get_world_transform()),origin=N.xyz(b.origin),extent=N.xyz(b.box_extent),collision=str(c.get_collision_enabled())))
        for key in ['Island02_Dressing_pebble_0','Island02_Canopy_SM_Veg_broadleaf_rim_00','Island02_Canopy_SM_Veg_broadleaf_rim_01','Island02_Canopy_SM_Veg_broadleaf_rim_02']:
            row=next(x for x in read(H/'inventory.json') if x['label']==key);c=U.find_object(None,row['component']);mesh=c.get_editor_property('static_mesh');b=mesh.get_bounds();row=dict(row,origin=N.xyz(b.origin),extent=N.xyz(b.box_extent));graphs[key]=row
            if 'pebble' in key:
                m=c.get_material(0);mat=m.get_editor_property('parent') if isinstance(m,U.MaterialInstanceConstant) else m
                sig,g=W.graph_proof(N,mat);graphs['pebble_graph']=g
        N.write(H/'detail-inspection.json',dict(coastal_trees=rows,sources=graphs));result.update(result='DETAIL_SOURCES_INSPECTED',old_coastal_trees=len(rows))
    elif mode=='DRESSING_PREPARE':
        assert s
        Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());ignored=[a for a in allactors if not any(t in a.get_actor_label() for t in ('NAV_','Cliff','LightingSector','GEN_Beach','GEN_Island','Beach'))]
        placements=[]
        for row in read(H/'dressing-plan.json'):
            x,y=row['xy'];hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,12000),U.Vector(x,y,-300),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
            if not hit['blocking_hit'] or not 25<hit['impact_point_cm'][2]<250 or hit['impact_normal'][2]<.88:continue
            row=dict(row,position=hit['impact_point_cm'],normal=hit['impact_normal'],ground=hit['component']);placements.append(row)
        N.write(H/'dressing-rooted.json',placements)
        result.update(result='DRESSING_ROOTS_RESOLVED',instances=len(placements))
    elif mode=='DRESSING_APPLY':
        assert s and not s.get('dressing')
        F=N.module('place_foliage_rollout');assets=read(H/'dressing-survey.json')['assets'];placed=read(H/'dressing-rooted.json');groups={};added=[]
        for r in placed:groups.setdefault(r['source'],[]).append(r)
        for key,rows in groups.items():
            src=assets[key];template=U.find_object(None,src['component']).get_owner()
            a=actors.spawn_actor_from_class(template.get_class(),U.Vector(0,0,0),U.Rotator(pitch=0,yaw=0,roll=0));assert a
            a.set_actor_label('HomeArt_'+key.removeprefix('Island02_'));a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Detail'))
            c=F.live_hism(a);c.set_mobility(U.ComponentMobility.MOVABLE)
            c=F.live_hism(a);c.set_static_mesh(U.load_asset(src['mesh']))
            c=F.live_hism(a);c.set_collision_profile_name(U.Name('NoCollision'));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            c=F.live_hism(a);c.set_editor_property('generate_overlap_events',False)
            c=F.live_hism(a);c.set_cull_distances(14000,22000)
            for k,mat in enumerate(src['materials']):F.live_hism(a).set_material(k,U.load_asset(mat))
            transforms=[]
            for row in rows:
                z=row['position'][2]+row['offset'];rot=U.Rotator(pitch=0,yaw=row['yaw'],roll=0)
                transforms.append(U.Transform(U.Vector(row['position'][0],row['position'][1],z),rot,U.Vector(*row['scale'])))
            c=F.live_hism(a);c.add_instances(transforms,False,True,False);c.set_bounds_scale(1.0)
            assert F.live_hism(a).get_instance_count()==len(rows)
            added.append(dict(actor=a.get_path_name(),component=F.live_hism(a).get_path_name(),source=key,count=len(rows)))
        s['dressing']=added;N.write(H/'dressing-applied.json',added)
        result.update(result='HOME_BEACH_DRESSING_APPLIED',groups=len(added),instances=len(placed))
    elif mode=='DRESSING_SURVEY':
        Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors());ignored=[a for a in allactors if not any(t in a.get_actor_label() for t in ('NAV_','Cliff','LightingSector','GEN_Beach','GEN_Island','Beach'))]
        points=[]
        for j in range(40):
            for k in range(80):
                x=-8000+(k+.5)*200;y=-24000+(j+.5)*200
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,15000),U.Vector(x,y,-500),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                if hit['blocking_hit']:points.append(dict(position=hit['impact_point_cm'],normal=hit['impact_normal'],component=hit['component']))
        assets={}
        for row in read(H/'inventory.json'):
            if row['label'].startswith('Island02_Dressing') or row['label'].startswith('Island02_Canopy_SM_Veg_small_tree'):
                c=U.find_object(None,row['component']);m=c.get_editor_property('static_mesh');b=m.get_bounds()
                assets[row['label']]=dict(row,cls=c.get_owner().get_class().get_path_name(),mesh_origin=N.xyz(b.origin),mesh_extent=N.xyz(b.box_extent))
        N.write(H/'dressing-survey.json',dict(points=points,assets=assets))
        result.update(result='BEACH_ROOTS_AND_SOURCE_ASSETS_INSPECTED',points=len(points))
    elif mode=='SUN_SURVEY':
        Q=N.module('probe_journey_spawn');allactors=list(actors.get_all_level_actors())
        ignored=[a for a in allactors if a.get_actor_label() in ('GEN_Sea','GEN_DeepOcean') or any(k in a.get_class().get_name() for k in ('Aircraft','Character','Rival'))]
        sun=next(a for a in allactors if a.get_actor_label()=='Sun');direction=-sun.get_actor_forward_vector()
        values=[]
        for j in range(64):
            for k in range(64):
                start=U.Vector(-15000+(k+.5)*30000/64,-27000+(j+.5)*33000/64,25)
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,start,start+direction*50000,U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                values.append(0 if hit['blocking_hit'] else 255)
        N.write(H/'home-sun-field.json',dict(width=64,height=64,origin_cm=[-15000,-27000],size_cm=[30000,33000],direction=N.xyz(direction),values=values))
        result.update(result='HOME_DAYLIGHT_FIELD_MEASURED',rays=len(values))
    elif mode in ('PREPARE_REFLECTION','FINAL_REFLECTION_PREPARE'):
        assert s and not s.get('capture_actor')
        rt=U.load_asset(s['rt']) if mode=='FINAL_REFLECTION_PREPARE' else U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Islands/Island02/WaterBake_V1Trial/RT_LagoonBake01',DEST+'/RT_HomeLagoon01');assert rt
        assert U.EditorAssetLibrary.save_loaded_asset(rt,False)
        a=actors.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(0,-12000,100),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_OfflineCapture')
        c=a.get_component_by_class(U.SceneCaptureComponentCube)
        for key,value in dict(capture_every_frame=False,capture_on_movement=False,capture_rotation=False,max_view_distance_override=90000.0,lod_distance_factor=1.0,texture_target=rt).items():c.set_editor_property(key,value)
        hidden=[]
        for row in read(H/'inventory.json'):
            if row['label']=='GEN_Sea' or any(t in row['label'].lower() for t in ('aircraft','seaplane','floatplane','cockpit')):
                c.hide_component(U.find_object(None,row['component']));hidden.append(row['label'])
        s.update(capture_actor=a.get_path_name(),capture_component=c.get_path_name(),rt=rt.get_path_name())
        N.write(H/'reflection-recipe.json',dict(position_cm=[0,-12000,100],hidden=hidden,target=s['rt']))
        result.update(result='HOME_REFLECTION_PREPARED')
    elif mode=='CAPTURE_REFLECTION':
        U.find_object(None,s['capture_component']).capture_scene();result.update(result='HOME_REFLECTION_CAPTURED')
    elif mode in ('SAVE_REFLECTION','FINAL_REFLECTION_SAVE'):
        cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(U.load_asset(s['rt']),DEST+('/T_HomeLagoon02' if mode=='FINAL_REFLECTION_SAVE' else '/T_HomeLagoon01'),U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert cube
        assert U.EditorAssetLibrary.save_loaded_asset(cube,False)
        assert actors.destroy_actor(U.find_object(None,s['capture_actor']));s.pop('capture_actor');s['cube']=cube.get_path_name()
        result.update(result='HOME_REFLECTION_SAVED',cube=s['cube'])
        if mode=='FINAL_REFLECTION_SAVE':
            mat=U.load_asset(DEST+'/M_HomeWater02')
            n=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture') and n.get_editor_property('texture').get_name()=='T_HomeLagoon01');n.set_editor_property('texture',cube)
            errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            result.update(result='FINAL_HOME_SCENERY_REFLECTION_SAVED',compile_errors=errors)
    elif mode=='SAVE':
        assert s and not s.get('capture_actor') and s.get('water') and s.get('light') and s.get('trees') and s.get('rocks')
        O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');W=N.module('new_island_water_native')
        norm=stable_world
        before=norm(json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())));actual=norm(O.observe(U,V));expected=json.loads(json.dumps(before));allowed={}
        for change in [s['water']]+s['light']:
            cp=change['component'];ap=U.find_object(None,cp).get_owner().get_path_name();allowed.setdefault((ap,cp),set()).update(['materials','override_materials'])
        for row in read(H/'detail-inspection.json')['coastal_trees']:
            cp=row['component'];ap=U.find_object(None,cp).get_owner().get_path_name();allowed.setdefault((ap,cp),set()).update(['visible','observable_render_eligible','cast_shadow'])
        for (ap,cp),keys in allowed.items():
            for key in keys:expected['actors'][ap]['components'][cp][key]=actual['actors'][ap]['components'][cp][key]
        additions=set(actual['actors'])-set(before['actors'])
        for ap in additions:
            assert actual['actors'][ap]['label'].startswith('HomeArt_')
            expected['actors'][ap]=actual['actors'][ap]
        N.write(H/'scope-comparison.json',dict(expected=expected==actual,added_actors=len(additions),changed_components=len(allowed)))
        V.C.equal(actual,expected,'Only declared environment art changes')
        assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP)
        assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
        reopened=norm(O.observe(U,V));V.C.equal(reopened,actual,'Art saved and reopened exactly')
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(reopened).encode(),mtime=0))
        packages={}
        for asset in U.EditorAssetLibrary.list_assets(DEST,True,False):
            p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
        p=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
        N.write(H/'saved-manifest.json',dict(map=N.MAP,map_sha256=N.sha(p),packages=packages,actors=len(reopened['actors']),added_actors=sorted(additions),water=s['water'],cliff_light_strength=.24))
        sig,g=W.graph_proof(N,U.load_asset(DEST+'/M_HomeWater02'));N.write(H/'water-final-graph.json',dict(signature=sig,graph=g))
        s['saved']=True;result.update(result='ENVIRONMENT_ART_SAVED_REOPENED',actors=len(reopened['actors']))
    elif mode=='CLOSE':
        assert s and s.get('saved');N.clean_world()
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        result.update(result='SAVED_ART_EDITOR_CLOSE_REQUESTED');N.write(H/(run_id+'.json'),result);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(result)
    elif mode=='WATER_BUILD':
        assert s and s.get('cube')
        task=U.AssetImportTask();task.set_editor_property('filename',str(H/'home-sun-field.png'));task.set_editor_property('destination_path',DEST);task.set_editor_property('destination_name','T_HomeSun01');task.set_editor_property('automated',True);task.set_editor_property('save',True)
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);tex=U.load_asset(DEST+'/T_HomeSun01');assert tex
        tex.set_editor_property('srgb',False);tex.set_editor_property('compression_settings',U.TextureCompressionSettings.TC_MASKS);tex.set_editor_property('address_x',U.TextureAddress.TA_CLAMP);tex.set_editor_property('address_y',U.TextureAddress.TA_CLAMP)
        assert U.EditorAssetLibrary.save_loaded_asset(tex,False)
        row=next(r for r in read(H/'inventory.json') if r['label']=='GEN_Sea');c=U.find_object(None,row['component']);old=c.get_material(0)
        mat=U.EditorAssetLibrary.duplicate_asset(old.get_editor_property('parent').get_path_name(),DEST+'/M_HomeWater02');assert mat
        nodes={n.get_name():n for n in E.get_material_expressions(mat)}
        plan=read(H/'water-plan.json')
        for key,code in plan['changes'].items():nodes[key].set_editor_property('code',code)
        custom=nodes['MaterialExpressionCustom_27'];inputs=list(custom.get_editor_property('inputs'))
        for name,asset in [('HomeCube',U.load_asset(s['cube'])),('HomeSun',tex)]:
            n=E.create_material_expression(mat,U.MaterialExpressionTextureObject,-1800,-2000);n.set_editor_property('texture',asset)
            pin=U.CustomInput();pin.set_editor_property('input_name',U.Name(name));inputs.append(pin);custom.set_editor_property('inputs',inputs)
            assert E.connect_material_expressions(n,'',custom,name)
        # Reassigning the input struct array invalidates earlier copied connections.
        for node in E.get_material_expressions(mat):
            if isinstance(node,U.MaterialExpressionTextureObject):
                asset=node.get_editor_property('texture')
                if asset and asset.get_path_name()==s['cube']:assert E.connect_material_expressions(node,'',custom,'HomeCube')
                if asset==tex:assert E.connect_material_expressions(node,'',custom,'HomeSun')
        errors=list(E.recompile_material(mat));N.write(H/'water-compile.json',dict(errors=errors));assert not errors,errors
        assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
        mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),DEST+'/MI_HomeWater02');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
        s['water']=dict(component=c.get_path_name(),old=old.get_path_name(),new=mi.get_path_name());c.set_material(0,mi);N.write(H/'water-binding.json',s['water'])
        result.update(result='HOME_WATER_PREVIEW',compile_errors=errors)
    elif mode=='WATER_REFINE':
        mat=U.load_asset(DEST+'/M_HomeWater02');nodes={n.get_name():n for n in E.get_material_expressions(mat)}
        plan=read(H/'water-refine.json')
        for key,code in plan.items():nodes[key].set_editor_property('code',code)
        errors=list(E.recompile_material(mat));assert not errors,errors
        assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
        result.update(result='HOME_WATER_DEPTH_REFINED',compile_errors=errors)
    elif mode=='WATER_FINISH':
        mat=U.load_asset(DEST+'/M_HomeWater02');custom=next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionCustom_27')
        for node in E.get_material_expressions(mat):
            if isinstance(node,U.MaterialExpressionTextureObject):
                asset=node.get_editor_property('texture')
                if asset and asset.get_path_name()==s['cube']:assert E.connect_material_expressions(node,'',custom,'HomeCube')
                if asset and asset.get_name()=='T_HomeSun01':assert E.connect_material_expressions(node,'',custom,'HomeSun')
        errors=list(E.recompile_material(mat));N.write(H/'water-compile-recovered.json',dict(errors=errors));assert not errors,errors
        assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
        row=next(r for r in read(H/'inventory.json') if r['label']=='GEN_Sea');c=U.find_object(None,row['component']);old=c.get_material(0)
        mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),DEST+'/MI_HomeWater02');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
        s['water']=dict(component=c.get_path_name(),old=old.get_path_name(),new=mi.get_path_name());c.set_material(0,mi);N.write(H/'water-binding.json',s['water'])
        result.update(result='HOME_WATER_PREVIEW',compile_errors=errors)
    elif mode.startswith('POSE_'):
        assert s
        name=mode[5:].lower();v=read(H/'views.json')[name];pos=U.Vector(*v['position_cm']);target=U.Vector(*v['target_cm']);d=target-pos
        rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        actors.clear_actor_selection_set();level.editor_set_game_view(True);ed.set_level_viewport_camera_info(pos,rot);level.editor_invalidate_viewports()
        result.update(result='ART_VIEW_SET',position_cm=N.xyz(pos),rotation=[rot.pitch,rot.yaw,rot.roll])
    else:raise ValueError(mode)
    N.write(H/(run_id+'.json'),result)
    return json.dumps(result)
