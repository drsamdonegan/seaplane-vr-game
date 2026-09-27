"""Serial native art review. No gameplay automation; candidates stay unsaved."""
from pathlib import Path
import json,gzip,os,math,runpy
H=Path(__file__).parent;DEST='/Game/SeaplaneVR/Islands/HomeGeology_V1';KEY='_aaa198_geology_preview';OWNER=None # Editor15016 closed normally; inspect and bind a new owner before reuse.
ARTDEST='/Game/SeaplaneVR/Islands/HomeCanopy_V1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stable(w):return runpy.run_path(str(H.with_name('two-island-art-v001')/'native.py'))['stable_world'](w)
def main(N,mode,run_id):
    U=N.U;assert os.getpid()==OWNER
    world=N.clean_world(mode=='OPEN');actors=U.get_editor_subsystem(U.EditorActorSubsystem);ed=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');s=getattr(U,KEY,None);r=dict(mode=mode,pid=os.getpid())
    if mode=='OPEN':
        assert s is None
        before=O.observe(U,V);expected=json.loads(gzip.decompress((H.with_name('two-island-art-v001')/'world-after.json.gz').read_bytes()));assert stable(before)==stable(expected)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
        source=read(H/'uniform/bounded/export.json');targets=[]
        names=read(H/'source-candidate.json')['original_sectors']
        for a in actors.get_all_level_actors():
            for c in a.get_components_by_class(U.StaticMeshComponent):
                mesh=c.get_editor_property('static_mesh')
                if mesh and mesh.get_name() in names:
                    targets.append(dict(component=c.get_path_name(),mesh=mesh.get_path_name(),material=c.get_material(0).get_path_name(),visible=c.is_visible(),hidden=c.get_editor_property('hidden_in_game')))
        assert len(targets)==9 and all(x['visible'] and not x['hidden'] for x in targets)
        assert not U.EditorAssetLibrary.list_assets(DEST,True,False)
        s=dict(before=before,targets=targets,camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),selection=actors.get_selected_level_actors());setattr(U,KEY,s)
        N.write(H/'native-inspection.json',dict(targets=targets,actors=len(before['actors']),destination_empty=True,source=source));r['result']='NATIVE_BASELINE_INSPECTED'
    elif mode=='IMPORT':
        assert s and not s.get('mesh');proof=read(H/'uniform/bounded/export.json');file=Path(proof['file']);assert N.sha(file)==proof['sha256']
        I=N.module('import_navigation_runtime');I.common.enable_interchange_fbx();override,settings=I.pipeline(file)
        task=U.AssetImportTask();task.filename=str(file);task.destination_path=DEST;task.automated=True;task.save=False;task.replace_existing=False;task.options=override
        U.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task]);U.InterchangeManager.get_interchange_manager_scripted().wait_until_all_tasks_done(False)
        assert len(task.imported_object_paths)==1,task.imported_object_paths
        mesh=U.load_asset(task.imported_object_paths[0]);s['mesh']=mesh.get_path_name();bounds=mesh.get_bounding_box()
        expected=proof['bounds_cm'];lower=[expected[0][0],-expected[1][1],expected[0][2]];upper=[expected[1][0],-expected[0][1],expected[1][2]]
        assert max(abs(a-b) for a,b in zip(N.xyz(bounds.min)+N.xyz(bounds.max),lower+upper))<.1,(bounds,lower,upper)
        assert mesh.get_num_triangles(0)>1000000
        mesh.set_material(0,U.load_asset(s['targets'][0]['material']))
        r.update(result='TRIAL_MESH_IMPORTED_UNSAVED',mesh=s['mesh'],triangles=mesh.get_num_triangles(0),bounds_min=N.xyz(bounds.min),bounds_max=N.xyz(bounds.max))
    elif mode=='PREVIEW_UNITS':
        assert s and s.get('mesh') and not s.get('actor')
        mesh=U.load_asset(s['mesh']);proof=read(H/'uniform/bounded/export.json');bounds=mesh.get_bounding_box();b=proof['bounds_cm']
        expected=[b[0][0],-b[1][1],b[0][2],b[1][0],-b[0][1],b[1][2]]
        assert max(abs(100*a-b) for a,b in zip(N.xyz(bounds.min)+N.xyz(bounds.max),expected))<.1
        assert mesh.get_num_triangles(0)>1000000
        mesh.set_material(0,U.load_asset(s['targets'][0]['material']));s['preview_scale']=100
        r.update(result='RAW_METRE_IMPORT_VERIFIED_ACTOR_SCALE_100_PREVIEW',bounds_min=N.xyz(bounds.min),bounds_max=N.xyz(bounds.max),preview_scale=100,triangles=mesh.get_num_triangles(0))
    elif mode=='SHOW':
        assert s and s.get('mesh') and not s.get('actor')
        for t in s['targets']:
            c=U.find_object(None,t['component']);c.set_visibility(False);c.set_hidden_in_game(True)
        a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(0,-9025,0));a.set_actor_label('HomeEastGeology_Preview');c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(s['mesh']));c.set_material(0,U.load_asset(s['targets'][0]['material']));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
        assert s.get('preview_scale')==100;a.set_actor_scale3d(U.Vector(100,100,100))
        s['actor']=a;r.update(result='SCENERY_PREVIEW_ONLY',actor=a.get_path_name(),collision_ready=False)
    elif mode=='REVERT':
        assert s
        if s.get('actor'):actors.destroy_actor(s.pop('actor'))
        for t in s['targets']:
            c=U.find_object(None,t['component']);c.set_visibility(t['visible']);c.set_hidden_in_game(t['hidden'])
        assert stable(O.observe(U,V))==stable(s['before'])
        r['result']='SCENE_RESTORED_EXACT'
    elif mode=='CANOPY_INSPECT':
        assert s and not s.get('actor')
        rows=[]
        for a in actors.get_all_level_actors():
            if not a.get_actor_label().startswith('NAV_Veg_SM_Veg_broadleaf'):continue
            c=a.get_component_by_class(U.HierarchicalInstancedStaticMeshComponent);assert c and c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION
            rows.append(dict(label=a.get_actor_label(),actor=a.get_path_name(),component=c.get_path_name(),mesh=c.get_editor_property('static_mesh').get_path_name(),count=c.get_instance_count(),component_pose=N.pose(c.get_world_transform()),custom_floats=c.get_editor_property('num_custom_data_floats'),custom_data=list(c.get_editor_property('per_instance_sm_custom_data')),bounds=N.xyz(c.get_editor_property('static_mesh').get_bounds().box_extent)))
        assert len(rows)==18
        N.write(H/'canopy-inspection.json',rows);r.update(result='CANOPY_INSPECTED',groups=len(rows),trees=sum(x['count'] for x in rows))
    elif mode=='CANOPY_APPLY':
        assert s and not s.get('actor')
        plan=read(H/'canopy-plan.json');F=N.module('place_foliage_rollout');out=[]
        for g in plan['groups']:
            c=U.find_object(None,g['component']);assert c.get_collision_enabled()==U.CollisionEnabled.NO_COLLISION and c.get_editor_property('num_custom_data_floats')==0
            expected=next(x for x in read(H/'canopy-plan-previous.json')['groups'] if x['component']==g['component'])['after'] if s.get('canopy') else g['before']
            assert c.get_instance_count()==len(expected)
            for i,p in enumerate(expected):assert max(abs(x-y) for x,y in zip(F.observed_pose(c.get_instance_transform(i,False)),p))<.02
            c.clear_instances()
            ts=[U.Transform(U.Vector(*p[:3]),U.Quat(*p[3:7]).rotator(),U.Vector(*p[7:])) for p in g['after']]
            c.add_instances(ts,False,False,False)
            assert c.get_instance_count()==len(ts)
            out.append(dict(component=g['component'],count=len(ts)))
        s['canopy']=out;N.write(H/'canopy-applied.json',out);r.update(result='VARIED_CANOPY_PREVIEW',trees_before=plan['trees_before'],trees_after=plan['trees_after'],openings=len(plan['openings']))
    elif mode=='CONTACT_SURVEY':
        assert s;Q=N.module('probe_journey_spawn');ignored=[a for a in actors.get_all_level_actors() if not a.get_actor_label().startswith('NavRuntime_COL')];rows=[]
        for g in read(H/'canopy-plan.json')['groups']:
            c=U.find_object(None,g['component']);mesh=c.get_editor_property('static_mesh');b=mesh.get_bounding_box()
            for i in range(min(5,c.get_instance_count())):
                t=c.get_instance_transform(i,True);p=t.translation;hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(p.x,p.y,p.z+400),U.Vector(p.x,p.y,p.z-600),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                rows.append(dict(group=g['label'],index=i,pose=N.pose(t),mesh_min=N.xyz(b.min),mesh_max=N.xyz(b.max),ground=hit))
        N.write(H/'canopy-contact-survey.json',rows);r.update(result='TREE_CONTACT_SURVEY',count=len(rows))
    elif mode=='ROOT_MATERIAL_INSPECT':
        assert s;E=U.MaterialEditingLibrary;W=N.module('new_island_water_native');paths=set();rows={}
        for row in read(H/'canopy-inspection.json'):
            c=U.find_object(None,row['component']);m=c.get_material(0);paths.add(m.get_path_name())
        for path in paths:
            m=U.load_asset(path);mat=m.get_editor_property('parent') if isinstance(m,U.MaterialInstanceConstant) else m;sig,g=W.graph_proof(N,mat);rows[path]=dict(signature=sig,graph=g)
        N.write(H/'root-materials.json',rows);r.update(result='ROOT_MATERIALS_INSPECTED',materials=list(paths))
    elif mode=='ROOT_BLEND':
        assert s and not s.get('roots');E=U.MaterialEditingLibrary;B=N.module('build_forest_floor_materials');replacements={};reports=[]
        textures={key:U.load_asset('/Game/SeaplaneVR/Environment/ForestFloor_V1/T_ForestFloor_'+key) for key in ['Base','Normal','ARM']};assert all(textures.values())
        for path in sorted(read(H/'root-materials.json')):
            original=U.load_asset(path);name=original.get_name().replace('_Breeze02','_Forest01');assert not U.EditorAssetLibrary.does_asset_exist(ARTDEST+'/'+name)
            mat=U.EditorAssetLibrary.duplicate_asset(path,ARTDEST+'/'+name);assert mat
            old={key:(E.get_material_property_input_node(mat,getattr(U.MaterialProperty,'MP_'+key)),E.get_material_property_input_node_output_name(mat,getattr(U.MaterialProperty,'MP_'+key))) for key in ['BASE_COLOR','NORMAL','ROUGHNESS','AMBIENT_OCCLUSION']}
            assert mat.get_editor_property('tangent_space_normal') and all(old[k][0] for k in ['BASE_COLOR','NORMAL','ROUGHNESS'])
            g=B.Graph(mat);layer=B.layers(g,dict(tile_cm=230),textures);local=g.node('PreSkinnedPosition');interp=g.node('VertexInterpolator');g.link(local,interp,'');mask=g.custom('Leaf litter at scanned basal substrate','return saturate((16-P.z)/12);',dict(P=interp),1)
            old_world=g.node('Transform',transform_source_type=U.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT,transform_type=U.MaterialVectorCoordTransform.TRANSFORM_WORLD);g.link(old['NORMAL'][0],old_world,'',old['NORMAL'][1])
            for key,kind in [('BASE_COLOR','colour'),('NORMAL','normal'),('ROUGHNESS','rough'),('AMBIENT_OCCLUSION','ao')]:
                node,pin=(old_world,'') if key=='NORMAL' else old[key]
                if node is None:node=g.node('Constant',r=1);pin=''
                g.out(g.lerp(node,layer[kind],mask,pin),key)
            mat.set_editor_property('tangent_space_normal',False);errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            replacements[path]=mat.get_path_name();reports.append(dict(original=path,material=mat.get_path_name(),compile_errors=errors))
        changes=[]
        for row in read(H/'canopy-inspection.json'):
            c=U.find_object(None,row['component']);old=c.get_material(0).get_path_name();new=replacements[old];c.set_material(0,U.load_asset(new));changes.append(dict(component=row['component'],old=old,new=new))
        s['roots']=changes;N.write(H/'root-blending.json',dict(materials=reports,assignments=changes));r.update(result='HOME_ROOTS_BLENDED_WITH_FOREST_FLOOR',materials=len(reports),groups=len(changes))
    elif mode=='ROOT_BLEND_REVERT':
        assert s and s.get('roots') and not s.get('root_debug')
        changes=s.pop('roots')
        for row in changes:U.find_object(None,row['component']).set_material(0,U.load_asset(row['old']))
        paths=sorted(set(row['new'] for row in changes))
        for path in paths:
            assert path.startswith(ARTDEST+'/M_Root')
            assert not U.EditorAssetLibrary.find_package_referencers_for_asset(path,True)
            assert U.EditorAssetLibrary.delete_asset(path)
        N.write(H/'root-study-verdict.json',dict(result='REVERTED_NO_VISIBLE_BENEFIT',diagnostic='Red root-material identity view left pale patches unchanged: these patches are separate terrain, not root substrate.',removed_new_materials=paths));r['result']='UNNECESSARY_ROOT_MATERIAL_STUDY_REVERTED'
    elif mode=='ROOT_DEBUG':
        assert s and s.get('roots') and not s.get('root_debug');E=U.MaterialEditingLibrary;changes=[]
        for row in read(H/'root-blending.json')['materials']:
            mat=U.load_asset(row['material']);old=E.get_material_property_input_node(mat,U.MaterialProperty.MP_BASE_COLOR);pin=E.get_material_property_input_node_output_name(mat,U.MaterialProperty.MP_BASE_COLOR);n=E.create_material_expression(mat,U.MaterialExpressionConstant3Vector);n.set_editor_property('constant',U.LinearColor(1,0,0,1));assert E.connect_material_property(n,'',U.MaterialProperty.MP_BASE_COLOR);assert not list(E.recompile_material(mat));changes.append(dict(mat=mat,old=old,pin=pin,node=n))
        s['root_debug']=changes;r['result']='ROOT_MATERIAL_IDENTITY_DEBUG_ONLY'
    elif mode=='ROOT_DEBUG_RESTORE':
        E=U.MaterialEditingLibrary
        for row in s.pop('root_debug'):
            assert E.connect_material_property(row['old'],row['pin'],U.MaterialProperty.MP_BASE_COLOR);E.delete_material_expression(row['mat'],row['node']);assert not list(E.recompile_material(row['mat']));assert U.EditorAssetLibrary.save_loaded_asset(row['mat'],False)
        r['result']='ROOT_DEBUG_RESTORED'
    elif mode=='GLADE_SURVEY':
        assert s and s.get('canopy')
        Q=N.module('probe_journey_spawn');old=H.with_name('two-island-art-v001');src=read(old/'coast-rock-plan.json')['source'];mesh=U.load_asset(src['mesh']);assert mesh
        plants=read(old/'dressing-survey.json')['assets'];sources={}
        for variant in range(3):
            key='Island02_Canopy_SM_Veg_small_tree_'+str(variant).zfill(2);row=plants[key];c=U.find_object(None,row['component']);assert c and c.get_editor_property('static_mesh').get_path_name()==row['mesh'];b=c.get_editor_property('static_mesh').get_bounds();sources[str(variant)]=dict(row,origin=N.xyz(b.origin),extent=N.xyz(b.box_extent))
        allactors=list(actors.get_all_level_actors());ignored=[a for a in allactors if not a.get_actor_label().startswith('NavRuntime_COL')];rows=[]
        for j,g in enumerate(read(H/'canopy-plan.json')['openings']):
            for i in range(17):
                rock=i<3;t=i*2.399963+j*.83;radius=(2+3.1*i) if rock else (5+8*((i*7)%13)/13)
                x=g['x']*100+math.cos(t)*radius*100;y=g['y']*100+math.sin(t)*radius*70
                hit=Q.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,U.Vector(x,y,11000),U.Vector(x,y,1000),U.Name('BlockAll'),True,ignored,U.DrawDebugTrace.NONE,False))
                if not hit['blocking_hit'] or hit['impact_normal'][2]<.7:continue
                rows.append(dict(type='rock' if rock else 'shrub',position=hit['impact_point_cm'],normal=hit['impact_normal'],ground=hit['component'],glade=j,index=i,yaw=(i*137.5+j*47)%360,width_cm=350+170*(.5+.5*math.sin(i*3.4+j)) if rock else 180+80*(.5+.5*math.cos(i*2.1)),height_cm=130+90*(.5+.5*math.cos(i*5.3+j)) if rock else 100+90*(.5+.5*math.sin(i*3.1+j)),variant=(i+j)%3))
        assert len(rows)>70
        N.write(H/'glade-plan.json',dict(rows=rows,rock=src,plants=sources));r.update(result='GLADE_GROUND_CONTACTS_MEASURED',details=len(rows))
    elif mode=='GLADE_APPLY':
        assert s and s.get('canopy') and not s.get('glades')
        plan=read(H/'glade-plan.json');src=plan['rock'];added=[]
        for row in plan['rows']:
            if row['type']!='rock':continue
            ext=src['extent'];origin=src['origin'];sx=row['width_cm']/(ext[0]*2);sy=sx*.85;sz=row['height_cm']/(ext[2]*2);p=row['position'];z=p[2]-45-(origin[2]-ext[2])*sz
            a=actors.spawn_actor_from_class(U.StaticMeshActor,U.Vector(p[0],p[1],z),U.Rotator(pitch=0,yaw=row['yaw'],roll=0));a.set_actor_label('HomeArt_GladeRock_'+str(row['glade'])+'_'+str(row['index']));a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Glades'));c=a.get_component_by_class(U.StaticMeshComponent);c.set_static_mesh(U.load_asset(src['mesh']));c.set_material(0,U.load_asset('/Game/SeaplaneVR/Islands/HomeRefresh_V2/MI_HomeRockLight02'));c.set_collision_profile_name(U.Name('BlockAll'));c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);a.set_actor_scale3d(U.Vector(sx,sy,sz));added.append(a.get_path_name())
        F=N.module('place_foliage_rollout')
        for variant in range(3):
            src=plan['plants'][str(variant)];template=U.find_object(None,src['component']).get_owner();rows=[x for x in plan['rows'] if x['type']=='shrub' and x['variant']==variant]
            a=actors.spawn_actor_from_class(template.get_class(),U.Vector(0,0,0));a.set_actor_label('HomeArt_GladeScrub_'+str(variant));a.set_folder_path(U.Name('SeaplaneVR/HomeEnvironment/Glades'))
            c=F.live_hism(a);c.set_mobility(U.ComponentMobility.MOVABLE);c=F.live_hism(a);c.set_static_mesh(U.load_asset(src['mesh']));c=F.live_hism(a);c.set_collision_profile_name(U.Name('NoCollision'));c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            for i,m in enumerate(src['materials']):F.live_hism(a).set_material(i,U.load_asset(m))
            ts=[]
            for row in rows:
                p=list(row['position']);sx=row['width_cm']/(src['extent'][0]*2);sz=row['height_cm']/(src['extent'][2]*2);p[2]-=8+(src['origin'][2]-src['extent'][2])*sz
                ts.append(U.Transform(U.Vector(*p),U.Rotator(pitch=0,yaw=row['yaw'],roll=0),U.Vector(sx,sx,sz)))
            c=F.live_hism(a);c.add_instances(ts,False,True,False);c.set_cull_distances(18000,26000);added.append(a.get_path_name())
        s['glades']=added;N.write(H/'glades-applied.json',added);r.update(result='ROCKY_OPENINGS_DRESSED',actors=len(added),rocks=sum(x['type']=='rock' for x in plan['rows']),shrubs=sum(x['type']=='shrub' for x in plan['rows']))
    elif mode=='REFLECTION_PREPARE':
        assert s and s.get('glades') and not s.get('capture_actor') and not s.get('roots')
        rt=U.EditorAssetLibrary.duplicate_asset('/Game/SeaplaneVR/Islands/HomeRefresh_V2/RT_HomeLagoon01',ARTDEST+'/RT_HomeLagoon03');assert rt;assert U.EditorAssetLibrary.save_loaded_asset(rt,False)
        a=actors.spawn_actor_from_class(U.SceneCaptureCube,U.Vector(0,-12000,100),U.Rotator(pitch=0,yaw=0,roll=0));a.set_actor_label('HomeArt_OfflineCapture198');c=a.get_component_by_class(U.SceneCaptureComponentCube)
        for key,value in dict(capture_every_frame=False,capture_on_movement=False,capture_rotation=False,max_view_distance_override=90000.0,lod_distance_factor=1.0,texture_target=rt).items():c.set_editor_property(key,value)
        hidden=[]
        for row in read(H.with_name('two-island-art-v001')/'inventory.json'):
            if row['label']=='GEN_Sea' or any(t in row['label'].lower() for t in ('aircraft','seaplane','floatplane','cockpit')):c.hide_component(U.find_object(None,row['component']));hidden.append(row['label'])
        s.update(capture_actor=a,capture_component=c,rt=rt);N.write(H/'reflection-recipe.json',dict(position_cm=[0,-12000,100],hidden=hidden,target=rt.get_path_name()));r['result']='SCENERY_REFLECTION_PREPARED'
    elif mode=='REFLECTION_CAPTURE':
        assert s and s.get('capture_actor');s['capture_component'].capture_scene();r['result']='SCENERY_REFLECTION_CAPTURED'
    elif mode=='REFLECTION_SAVE':
        E=U.MaterialEditingLibrary;assert s and s.get('capture_actor') and not s.get('water')
        cube=U.RenderingLibrary.render_target_create_static_texture_cube_editor_only(s['rt'],ARTDEST+'/T_HomeLagoon03',U.TextureCompressionSettings.TC_HDR_COMPRESSED,U.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE);assert cube;assert U.EditorAssetLibrary.save_loaded_asset(cube,False)
        assert actors.destroy_actor(s.pop('capture_actor'));s.pop('capture_component')
        a=next(a for a in actors.get_all_level_actors() if a.get_actor_label()=='GEN_Sea');c=a.get_component_by_class(U.StaticMeshComponent);old=c.get_material(0);assert old.get_path_name()=='/Game/SeaplaneVR/Islands/HomeRefresh_V2/MI_HomeWater02.MI_HomeWater02'
        mat=U.EditorAssetLibrary.duplicate_asset(old.get_editor_property('parent').get_path_name(),ARTDEST+'/M_HomeWater03');assert mat
        n=next(n for n in E.get_material_expressions(mat) if isinstance(n,U.MaterialExpressionTextureObject) and n.get_editor_property('texture') and n.get_editor_property('texture').get_name()=='T_HomeLagoon02');n.set_editor_property('texture',cube)
        errors=list(E.recompile_material(mat));assert not errors,errors;assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
        mi=U.EditorAssetLibrary.duplicate_asset(old.get_path_name(),ARTDEST+'/MI_HomeWater03');assert mi;E.set_material_instance_parent(mi,mat);E.update_material_instance(mi);assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
        s['water']=dict(component=c.get_path_name(),actor=a.get_path_name(),old=old.get_path_name(),new=mi.get_path_name());c.set_material(0,mi);N.write(H/'water-binding.json',s['water']);r.update(result='CURRENT_CANOPY_REFLECTION_SAVED',compile_errors=errors)
    elif mode=='SAVE':
        assert s and s.get('canopy') and s.get('glades') and s.get('water') and not any(s.get(k) for k in ['actor','capture_actor','roots','root_debug'])
        before=stable(s['before']);actual=stable(O.observe(U,V));expected=json.loads(json.dumps(before));allowed={}
        for g in read(H/'canopy-plan.json')['groups']:
            old=before['actors'][g['actor']]['components'][g['component']];cur=actual['actors'][g['actor']]['components'][g['component']]
            assert old['instance_count']==len(g['before']) and cur['instance_count']==len(g['after'])
            for a,b in zip(cur['instance_local_transforms'],g['after']):assert max(abs(x-y) for x,y in zip(a,b))<.02
            allowed[(g['actor'],g['component'])]=['instance_count','instance_local_transforms','instance_transforms_sha256']
        w=s['water'];allowed[(w['actor'],w['component'])]=['materials','override_materials']
        for (ap,cp),keys in allowed.items():
            for key in keys:expected['actors'][ap]['components'][cp][key]=actual['actors'][ap]['components'][cp][key]
        additions=set(actual['actors'])-set(before['actors']);assert additions==set(s['glades'])
        for ap in additions:
            assert actual['actors'][ap]['label'].startswith('HomeArt_Glade');expected['actors'][ap]=actual['actors'][ap]
        N.write(H/'scope-comparison.json',dict(matches=actual==expected,new_actors=len(additions),changed_components=len(allowed)))
        V.C.equal(actual,expected,'Only approved canopy, glade details and water reflection changed')
        assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP);assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
        reopened=stable(O.observe(U,V));V.C.equal(reopened,actual,'Canopy scenery saved and reopened exactly')
        (H/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(reopened).encode(),mtime=0))
        packages={}
        for asset in U.EditorAssetLibrary.list_assets(ARTDEST,True,False):
            p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.split('.')[0][6:]+'.uasset');packages[p.relative_to(N.ROOT).as_posix()]=N.sha(p)
        p=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';N.write(H/'saved-manifest.json',dict(map=N.MAP,map_sha256=N.sha(p),packages=packages,actors=len(reopened['actors']),added_actors=sorted(additions),water=s['water'],cliff_geometry='REJECTED_RESTORED',trees=3770,rocks=16,shrubs=78));s['saved']=True;r.update(result='CANOPY_SCENERY_SAVED_REOPENED',actors=len(reopened['actors']))
    elif mode=='CLOSE':
        assert s and s.get('saved') and not s.get('actor')
        ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game']);actors.clear_actor_selection_set()
        if s.get('mesh'):
            assert not U.EditorAssetLibrary.find_package_referencers_for_asset(s['mesh'],True)
            assert U.EditorAssetLibrary.delete_asset(s['mesh']);s.pop('mesh')
        N.clean_world();r['result']='SAVED_ART_EDITOR_CLOSE_REQUESTED';N.write(H/(run_id+'.json'),r);U.SystemLibrary.execute_console_command(world,'QUIT_EDITOR');return json.dumps(r)
    elif mode.startswith('POSE_'):
        assert s
        v=read(H/'views.json')[mode[5:].lower()];p=U.Vector(*v['position_cm']);d=U.Vector(*v['target_cm'])-p;rot=U.Rotator(pitch=math.degrees(math.atan2(d.z,math.hypot(d.x,d.y))),yaw=math.degrees(math.atan2(d.y,d.x)),roll=0)
        actors.clear_actor_selection_set();level.editor_set_game_view(True);ed.set_level_viewport_camera_info(p,rot);level.editor_invalidate_viewports();r.update(result='ART_VIEW_SET',position_cm=N.xyz(p))
    else:raise ValueError(mode)
    N.write(H/(run_id+'.json'),r);return json.dumps(r)
