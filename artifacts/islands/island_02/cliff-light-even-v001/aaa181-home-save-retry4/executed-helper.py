"""User-directed caustic refinement and home-island survey, via serial Unreal MCP."""
from pathlib import Path
import json, gzip, re, os, math, shutil

H = Path(__file__).parent
KEY = '_island_even_light_181'
DEST = '/Game/SeaplaneVR/Islands/Island02/LightEven_V1'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def normalized(value):
    return json.loads(re.sub(r'0x[0-9A-Fa-f]+', 'ADDR', json.dumps(value)))

def stable_home_editor_icons(value):
    value=json.loads(json.dumps(value))
    for actor in value['actors'].values():
        if not actor['label'].startswith('NAV_Veg_'):continue
        components=actor['components']
        icons=[p for p,c in components.items() if c['class']=='/Script/Engine.BillboardComponent']
        assert len(icons)==1
        p=icons[0];icon=components.pop(p)
        assert icon['hidden_in_game'] and not icon['cast_shadow'] and icon['collision_enabled']=='<CollisionEnabled.NO_COLLISION: 0>'
        components[re.sub(r'\.BillboardComponent_\d+$','.BillboardComponent_EDITOR',p)]=icon
    return value

def main(N, mode, run_id):
    U=N.U; E=U.MaterialEditingLibrary
    ed=U.get_editor_subsystem(U.UnrealEditorSubsystem)
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    V=N.module('make_navigation_scene'); O=N.module('assign_production_cockpit')
    W=N.module('new_island_water_native')
    world=N.clean_world(mode=='OPEN')
    observe=lambda: normalized(O.observe(U,V))
    s=getattr(U,KEY,None)
    assert os.getpid()==read(N.ROOT/'gates/mcp/aaa181-even-home-native-1/editor-process.json')['pid']
    out=H/run_id; out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    result={'mode':mode,'pid':os.getpid()}
    if mode=='OPEN':
        assert s is None
        before=observe()
        expected=normalized(json.loads(gzip.decompress((H.with_name('cliff-light-delivery-v001')/'production-world.json.gz').read_bytes())))
        V.C.equal(before,expected,'Current saved world before user refinement')
        actor=next(a for a in before['actors'].values() if a['label']=='Island02_Continuous69_Diagnostic')
        cp=next(k for k,c in actor['components'].items() if c.get('mesh'))
        mi=U.find_object(None,cp).get_material(0)
        sig,graph=W.graph_proof(N,mi.get_editor_property('parent'))
        assert sig==read(H.with_name('cliff-light-delivery-v001')/'Coverage01.json')['signature']
        s={'before':before,'target':cp,'source':mi.get_path_name(),'camera':ed.get_level_viewport_camera_info(),'game':level.editor_get_game_view(),'selection':'original'}
        setattr(U,KEY,s)
        (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
        N.write(H/'inspection.json',dict(source=s['source'],signature=sig,graph=graph,actors=len(before['actors'])))
        homes=[]
        for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            if a.get_actor_label().startswith('Island02') or a.is_hidden_ed():continue
            comps=[]
            for c in a.get_components_by_class(U.StaticMeshComponent):
                mesh=c.get_editor_property('static_mesh')
                if not mesh or not c.is_visible():continue
                comps.append(dict(path=c.get_path_name(),mesh=mesh.get_path_name(),materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],instances=c.get_instance_count() if isinstance(c,U.InstancedStaticMeshComponent) else None))
            if comps:
                origin,extent=a.get_actor_bounds(False)
                homes.append(dict(label=a.get_actor_label(),path=a.get_path_name(),origin=N.xyz(origin),extent=N.xyz(extent),components=comps))
        N.write(H/'home-visible-inventory.json',homes)
        result.update(result='CURRENT_WORLD_AND_HOME_INSPECTED',home_visible_actors=len(homes))
    else:
        assert s
        if mode=='PREPARE':
            src=U.load_asset(s['source']); parent=src.get_editor_property('parent')
            assert not U.EditorAssetLibrary.does_asset_exist(DEST+'/M_Even01')
            mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),DEST+'/M_Even01');assert mat
            node=next(n for n in E.get_material_expressions(mat) if n.get_name()=='MaterialExpressionCustom_99')
            old=node.get_editor_property('code')
            start=old.index('// Broad stationary coverage variation:')
            end=old.index('coverage*=1-smoothstep(ViewFade',start)
            new=old[:start]+'''// Broad low-intensity reflected light; no stationary bright/dark patches.
// Orientation, shore separation, waterline and distance masks remain intact.
float crest=Height.y;
coverage*=smoothstep(Rise.x,Rise.y,P.z)*(1-smoothstep(crest*0.20,crest,P.z));
'''+old[end:]
            node.set_editor_property('code',new)
            errors=list(E.recompile_material(mat));assert not errors,errors
            assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
            mi=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),DEST+'/MI_Even01');assert mi
            E.set_material_instance_parent(mi,mat)
            E.set_material_instance_scalar_parameter_value(mi,'ReflectedCausticStrength',0.38)
            E.update_material_instance(mi)
            assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
            sig,graph=W.graph_proof(N,mat)
            N.write(H/'candidate.json',dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,strength_before=1.25,strength_after=0.38,old_code=old,new_code=new,compile_errors=errors))
            result.update(result='LOWER_INTENSITY_EVEN_LIGHT_SAVED',strength=0.38)
        elif mode in ('HOME_MATERIALS','HOME_LIGHT'):
            directory='/Game/SeaplaneVR/Islands/HomeRefresh_V1'
            results=[]
            for plan in read(H/('home-light-plan.json' if mode=='HOME_LIGHT' else 'home-material-plan.json')):
                src=U.load_asset(plan['source']);parent=src.get_editor_property('parent')
                assert W.graph_proof(N,parent)[0]==plan['source_signature']
                name=plan['name'];destination=directory+'/M_Home'+name
                assert not U.EditorAssetLibrary.does_asset_exist(destination)
                mat=U.EditorAssetLibrary.duplicate_asset(parent.get_path_name(),destination);assert mat
                nodes={n.get_name():n for n in E.get_material_expressions(mat)}
                for key,code in plan['changes'].items():nodes[key].set_editor_property('code',code)
                errors=list(E.recompile_material(mat));assert not errors,errors
                assert U.EditorAssetLibrary.save_loaded_asset(mat,False)
                mi=U.EditorAssetLibrary.duplicate_asset(src.get_path_name(),directory+'/MI_Home'+name);assert mi
                E.set_material_instance_parent(mi,mat);E.update_material_instance(mi)
                assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
                sig,graph=W.graph_proof(N,mat)
                results.append(dict(name=name,material=mi.get_path_name(),signature=sig,parent=mat.get_path_name(),compile_errors=errors))
                N.write(H/('home-light-created.json' if mode=='HOME_LIGHT' else 'home-materials-created.json'),results)
            if mode=='HOME_LIGHT':
                assignments=read(H/'home-surface-assignments.json')
                for row in assignments:
                    if row['new'].endswith('.MI_HomeRock01'):
                        c=U.find_object(None,row['component']);assert c.get_material(row['slot']).get_path_name()==row['new']
                        c.set_material(row['slot'],mi);row['new']=mi.get_path_name()
                N.write(H/'home-surface-assignments.json',assignments)
            result.update(result='HOME_MATERIALS_SAVED_UNASSIGNED',materials=len(results))
        elif mode=='HOME_SURFACE_SELECT':
            assert s.get('home_canopy') and not s.get('home_surfaces')
            mats={r['name']:U.load_asset(r['material']) for r in read(H/'home-materials-created.json')}
            changes=[]
            for a in read(H/'home-visible-inventory.json'):
                for row in a['components']:
                    c=U.find_object(None,row['path'])
                    if a['label'].startswith('NAV_Veg_'):continue
                    for i,old in enumerate(row['materials']):
                        kind=None
                        if a['label']=='GEN_Sea':kind='Water01'
                        elif old and old.split('.')[-1] in ('MI_CliffFront','MI_SedimentCliff'):kind='Rock01'
                        elif old and old.split('.')[-1]=='MI_PlateauLimestone':kind='Ground01'
                        elif old and old.split('.')[-1] in ('MI_BeachGravel','MI_CoastSand'):kind='Beach01'
                        if kind:
                            assert c.get_material(i).get_path_name()==old
                            c.set_material(i,mats[kind]);changes.append(dict(component=row['path'],slot=i,old=old,new=mats[kind].get_path_name()))
            s['home_surfaces']=True;N.write(H/'home-surface-assignments.json',changes)
            result.update(result='HOME_SURFACES_PREVIEW_APPLIED',slots=len(changes),saved=False)
        elif mode=='HOME_CANOPY_DENSITY':
            assert s.get('home_canopy')
            plan=read(H/'home-canopy-plan.json')
            for row in plan['groups']:
                c=U.find_object(None,row['component'])
                assert c.get_editor_property('static_mesh').get_path_name()==row['mesh']
                assert str(c.get_collision_enabled())==row['collision']
                c.clear_instances();transforms=[]
                for pose in row['instances']:
                    t=U.Transform();t.translation=U.Vector(*pose['location_cm']);t.rotation=U.Quat(*pose['quaternion_xyzw']);t.scale3d=U.Vector(*pose['scale']);transforms.append(t)
                c.add_instances(transforms,False,True,False)
                assert c.get_instance_count()==len(transforms)
            result.update(result='HOME_CANOPY_DENSITY_PREVIEW',instances=plan['new_instances'])
        elif mode=='HOME_RESET':
            assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
            s.pop('home_canopy',None);s.pop('home_before',None);s.pop('home_surfaces',None)
            result.update(result='SAVED_LIGHT_WORLD_RELOADED')
        elif mode=='HOME_CANOPY':
            assert not s.get('home_canopy')
            s['home_before']=observe()
            plan=read(H/'home-canopy-plan.json')
            for row in plan['groups']:
                c=U.find_object(None,row['component'])
                assert c.get_editor_property('static_mesh').get_path_name()==row['old_mesh']
                assert c.get_instance_count()==row['old_count']
                assert str(c.get_collision_enabled())==row['collision']
            for row in plan['groups']:
                c=U.find_object(None,row['component'])
                c.set_editor_property('override_materials',[])
                c=U.find_object(None,row['component'])
                assert c.set_static_mesh(U.load_asset(row['mesh']))
                for i,m in enumerate(row['materials']):
                    c=U.find_object(None,row['component']);c.set_material(i,U.load_asset(m))
                c=U.find_object(None,row['component']);c.clear_instances()
                transforms=[]
                for pose in row['instances']:
                    t=U.Transform();t.translation=U.Vector(*pose['location_cm']);t.rotation=U.Quat(*pose['quaternion_xyzw']);t.scale3d=U.Vector(*pose['scale'])
                    transforms.append(t)
                c.add_instances(transforms,False,True,False)
                c=U.find_object(None,row['component']);c.set_bounds_scale(1.0)
                assert c.get_instance_count()==len(row['instances']),(row['label'],c.get_instance_count(),len(row['instances']))
                assert c.get_editor_property('static_mesh').get_path_name()==row['mesh']
                assert str(c.get_collision_enabled())==row['collision']
            s['home_canopy']=True
            result.update(result='HOME_CANOPY_PREVIEW_APPLIED',instances=plan['new_instances'],saved=False)
        elif mode=='HOME_SURFACES':
            paths=['/Game/SeaplaneVR/Islands/Island02/LagoonShore_V1Trial/MI_LagoonShore01','/Game/SeaplaneVR/Islands/Island02/ArchTransmission_V1Trial/MI_CoherentVolume01']
            terrain=U.find_object(None,s['target'])
            paths += [terrain.get_material(i).get_path_name() for i in (1,3,2)]
            records=[]
            for path in paths:
                mi=U.load_asset(path);mat=mi.get_editor_property('parent') if isinstance(mi,U.MaterialInstanceConstant) else mi
                sig,graph=W.graph_proof(N,mat)
                records.append(dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph))
            N.write(H/'home-surface-sources.json',records)
            result.update(result='REFRESH_SURFACE_SOURCES_INSPECTED',materials=len(records))
        elif mode=='HOME_DETAIL':
            actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
            trees=[];templates=[]
            for a in actors:
                label=a.get_actor_label()
                if not (label.startswith('NAV_Veg_') or label.startswith('Island02_Canopy_')):continue
                for c in a.get_components_by_class(U.InstancedStaticMeshComponent):
                    mesh=c.get_editor_property('static_mesh');bounds=mesh.get_bounds()
                    row=dict(label=label,component=c.get_path_name(),mesh=mesh.get_path_name(),materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())],mesh_bounds=dict(origin=N.xyz(bounds.origin),extent=N.xyz(bounds.box_extent)),instances=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())],collision=str(c.get_collision_enabled()))
                    (templates if label.startswith('Island02_') else trees).append(row)
            N.write(H/'home-tree-detail.json',dict(home=trees,templates=templates))
            result.update(result='HOME_TREE_TRANSFORMS_INSPECTED',home_groups=len(trees),template_groups=len(templates),home_instances=sum(len(r['instances']) for r in trees))
        elif mode=='FINISH_INSTANCE':
            mat=U.load_asset(DEST+'/M_Even01')
            mi=U.load_asset(DEST+'/MI_Even01')
            assert mat and mi
            assert mi.get_editor_property('parent')==mat
            E.set_material_instance_scalar_parameter_value(mi,'ReflectedCausticStrength',0.38)
            E.update_material_instance(mi)
            value=E.get_material_instance_scalar_parameter_value(mi,'ReflectedCausticStrength')
            assert abs(value-0.38)<0.0001,value
            assert U.EditorAssetLibrary.save_loaded_asset(mi,False)
            sig,graph=W.graph_proof(N,mat)
            N.write(H/'candidate.json',dict(material=mi.get_path_name(),parent=mat.get_path_name(),signature=sig,graph=graph,strength_before=1.25,strength_after=value,compile_errors=[]))
            result.update(result='INSTANCE_RECOVERED_AND_SAVED',strength=value)
        elif mode in ('SELECT','RESTORE'):
            path=read(H/'candidate.json')['material'] if mode=='SELECT' else s['source']
            U.find_object(None,s['target']).set_material(0,U.load_asset(path))
            s['selection']='candidate' if mode=='SELECT' else 'original'
            result.update(result='CLIFF_SLOT_SELECTED',selection=s['selection'])
        elif mode.startswith('POSE_'):
            name=mode[5:].lower()
            if name.startswith('home'):
                view=read(H/'home-views.json')[name];pos=U.Vector(*view['position_cm']);target=U.Vector(*view['target_cm'])
            else:
                cfg=read(H.with_name('massing-v035')/'runtime-config.json')
                view=read(H.with_name('cliff-light-coverage-v001')/'views.json')[name]
                pos=N.local_world(cfg,view['position']);target=N.local_world(cfg,view['target'])
            delta=target-pos
            rot=U.Rotator(pitch=math.degrees(math.atan2(delta.z,math.hypot(delta.x,delta.y))),yaw=math.degrees(math.atan2(delta.y,delta.x)),roll=0)
            ed.set_level_viewport_camera_info(pos,rot);level.editor_set_game_view(True);level.editor_invalidate_viewports()
            result.update(result='POSE_SET',position_cm=N.xyz(pos),rotation=[rot.pitch,rot.yaw,rot.roll],selection=s['selection'])
        elif mode=='SAVE':
            assert s['selection']=='candidate'
            actual=observe();expected=json.loads(json.dumps(s['before']))
            component=U.find_object(None,s['target']);row=expected['actors'][component.get_owner().get_path_name()]['components'][s['target']]
            for field in ('materials','override_materials'):row[field][0]=read(H/'candidate.json')['material']
            V.C.equal(actual,expected,'Only declared cliff material slot changed')
            file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
            rollback=H/'JourneyBeforeEvenLight.umap.rollback';assert not rollback.exists();shutil.copy2(file,rollback)
            assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP)
            assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
            V.C.equal(observe(),expected,'Saved and reopened exact world')
            N.write(H/'saved.json',dict(result='EVEN_LIGHT_SAVED_REOPENED',map_sha256=N.sha(file),rollback_sha256=N.sha(rollback),actors=len(expected['actors']),changes='terrain cliff material slot0 only'))
            s['before']=expected;s['saved']=True
            result.update(result='EVEN_LIGHT_SAVED_REOPENED')
        elif mode=='HOME_SAVE':
            assert s.get('home_canopy') and s.get('home_surfaces')
            actual=observe();expected=json.loads(json.dumps(s['before']))
            changes=read(H/'home-surface-assignments.json');plan=read(H/'home-canopy-plan.json')
            (H/'home-preview-world.json.gz').write_bytes(gzip.compress(json.dumps(actual).encode(),mtime=0))
            for change in changes:
                c=U.find_object(None,change['component'])
                row=expected['actors'][c.get_owner().get_path_name()]['components'][change['component']]
                assert row['materials'][change['slot']]==change['old']
                row['materials'][change['slot']]=change['new']
                while len(row['override_materials'])<=change['slot']:row['override_materials'].append(None)
                row['override_materials'][change['slot']]=change['new']
            for item in plan['groups']:
                c=U.find_object(None,item['component']);actor=c.get_owner().get_path_name()
                row=expected['actors'][actor]['components'][item['component']]
                now=actual['actors'][actor]['components'][item['component']]
                assert now['mesh']==item['mesh'] and now['materials']==item['materials']
                assert now['override_materials']==item['materials']
                assert now['instance_count']==len(item['instances'])
                assert str(c.get_collision_enabled())==item['collision']
                for i,pose in enumerate(item['instances']):
                    observed=N.pose(c.get_instance_transform(i,True))
                    for key,tol in [('location_cm',.02),('quaternion_xyzw',.00001),('scale',.00001)]:
                        assert max(abs(a-b) for a,b in zip(observed[key],pose[key]))<tol,(item['label'],i,key)
                for field in ('mesh','materials','override_materials','instance_count','instance_local_transforms','instance_transforms_sha256'):
                    row[field]=now[field]
            N.write(H/'home-preview-diff.json',dict(expected=expected==actual))
            V.C.equal(stable_home_editor_icons(actual),stable_home_editor_icons(expected),'Only declared home materials and noncolliding canopy changed; editor icon suffix ignored')
            file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
            rollback=H/'JourneyBeforeHomeRefresh.umap.rollback';assert not rollback.exists();shutil.copy2(file,rollback)
            assert U.EditorLoadingAndSavingUtils.save_map(world,N.MAP)
            assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
            reopened=observe()
            V.C.equal(stable_home_editor_icons(reopened),stable_home_editor_icons(expected),'Saved reopened full scene including all canopy transforms')
            expected=reopened
            (H/'production-world.json.gz').write_bytes(gzip.compress(json.dumps(expected).encode(),mtime=0))
            packages={}
            for directory in [DEST,'/Game/SeaplaneVR/Islands/HomeRefresh_V1']:
                for asset in U.EditorAssetLibrary.list_assets(directory,True,False):
                    p=N.ROOT/'unreal/SeaplaneVR/Content'/(asset.split('.')[0][6:]+'.uasset')
                    assert p.is_file();packages[str(p.relative_to(N.ROOT)).replace('\\','/')]=N.sha(p)
            record=dict(result='HOME_REFRESH_SAVED_REOPENED',map_sha256=N.sha(file),rollback_sha256=N.sha(rollback),actors=len(expected['actors']),home_canopy_instances=plan['new_instances'],home_surface_slots=len(changes),packages=packages,scope='Exact remaining world and collision state retained; all planned rooted canopy transforms checked. Visual refresh, not flight or headset acceptance.')
            N.write(H/'production-manifest.json',record)
            s['before']=expected;s['saved']=True
            result.update(result=record['result'],instances=plan['new_instances'])
        elif mode=='CLOSE':
            assert U.EditorLoadingAndSavingUtils.load_map(N.MAP)
            ed.set_level_viewport_camera_info(*s['camera']);level.editor_set_game_view(s['game'])
            N.clean_world()
            result.update(result='EDITOR_CLOSED',saved=s.get('saved',False))
            N.write(out/'result.json',result)
            U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR')
            return json.dumps(result)
        else:raise ValueError(mode)
    N.write(out/'result.json',result)
    return json.dumps(result)

_main=main
def main(N,mode,run_id):
    try:return _main(N,mode,run_id)
    except Exception:
        import traceback
        N.write(H/(run_id+'-error.json'),dict(error=traceback.format_exc()))
        raise
