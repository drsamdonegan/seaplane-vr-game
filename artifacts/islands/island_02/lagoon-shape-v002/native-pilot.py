"""Preview connected island composition and declared supported canopy transforms."""
from pathlib import Path
import gc,gzip,json,os,re,traceback,math

STATE='_island02_lagoon_shape_v2'

def main(N,mode,run_id):
    if mode in ('NEUTRAL','LIT','RECOVER_RELOAD'):
        import runpy
        return runpy.run_path(str(Path(__file__).parent/'neutral-pilot.py'))['main'](N,mode,run_id)
    if mode in ('INSPECT_IMPORT','INSPECT','IMPORT','APPLY','CHECK','RESTORE'):
        assert not getattr(N.U,'_island02_lagoon_shape_v2_neutral',None),'Restore production materials first'
    assert mode in ('INSPECT_IMPORT','INSPECT','IMPORT','APPLY','CHECK','RESTORE','VIEW_INNER','VIEW_FLANK','VIEW_AERIAL','VIEW_ENTRANCE','VIEW_BEACH','VIEW_WIDE')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;directory=Path(__file__).parent
    q=json.loads((directory/'native-config.json').read_text())
    EXPECTED_MAP=q['expected_map_sha256'];DEST=q['native_directory']
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    p=json.loads((N.ROOT/q['terrain']).read_text())
    export=json.loads((directory/'export-manifest.json').read_text());rows=export['meshes']
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    V=N.module('make_navigation_scene');C=N.module('new_island_canopy_placement')
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    def target(row):
        found=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Island02_'+row['name'] and isinstance(a,U.StaticMeshActor)]
        assert len(found)==1 and 'island_02' in [str(t) for t in found[0].tags]
        return found[0]
    def native_path(row):return DEST+'/'+row['native_name']
    def verify(mesh,row):
        r=N.verify_mesh(mesh,row,directory)
        slots=[str(s.material_slot_name) for s in mesh.get_editor_property('static_materials')]
        original=U.load_asset(p['native_directory']+'/'+row['name'])
        original_slots=[str(s.material_slot_name) for s in original.get_editor_property('static_materials')]
        expected_slots=[name for i,name in enumerate(row['material_slots']) if row['section_triangles'].get(str(i),0)>0]
        assert slots==original_slots==expected_slots,(row['name'],slots,original_slots,expected_slots)
        assert mesh.get_num_sections(0)==original.get_num_sections(0)
        counts={str(i):len(U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i)[1])//3 for i in range(mesh.get_num_sections(0))}
        original_counts={str(i):len(U.ProceduralMeshLibrary.get_section_from_static_mesh(original,0,i)[1])//3 for i in range(original.get_num_sections(0))}
        assert counts==original_counts and sum(counts.values())==row['triangles'],(row['name'],counts,original_counts)
        r['section_triangles']=counts;return r
    def validated_plants():
        cp=C.recipe();terrain,base=C.source(N,cp);assert terrain==p
        assert N.sha(directory/'plant-manifest.json')==export['plants_sha256']
        plants=json.loads((directory/'plant-manifest.json').read_text());assert plants['source_sha256']==export['source_sha256']
        assert plants['count']==base['count']==822 and plants['counts']==base['counts'] and not plants['failed_roots']
        assert [x['id'] for x in plants['placements']]==list(range(822))
        changes={x['id']:x for x in plants['changes']};assert len(changes)==703
        shape=json.loads((directory/'config.json').read_text())
        for old,new in zip(base['placements'],plants['placements']):
            assert old['id']==new['id'] and old['prototype']==new['prototype'] and old['yaw_deg']==new['yaw_deg']
            if old['id'] in changes:
                change=changes[old['id']];assert change['before']==old and change['after']==new
                assert all(old[k]==new[k] for k in old if k not in ('location_m','scale','radius_m','ground_z_m','ground_mesh','root_relief_m','bounds_m'))
                assert math.dist([old['location_m'][i]+change['delta_m'][i] for i in range(3)],new['location_m'])<1e-8
                mult=[shape['small_tree_width_multiplier'],shape['small_tree_width_multiplier'],shape['small_tree_height_multiplier']] if 'small_tree' in old['prototype'] else [1,1,1]
                assert math.dist([old['scale'][i]*mult[i] for i in range(3)],new['scale'])<1e-8
            else:assert old==new
            assert new['ground_z_m']>=cp['distribution']['minimum_height_m'] and new['root_relief_m']<=cp['distribution']['maximum_root_relief_m']
            assert abs(new['ground_z_m']-new['location_m'][2]-cp['distribution']['root_sink_m'])<1e-6
            assert not any(all(new['bounds_m'][0][a]<=pr['high'][a] and new['bounds_m'][1][a]>=pr['low'][a] for a in range(3)) for pr in cp['protected_prisms_m'])
        return cp,plants,changes
    def normalize(world,before,plant_components):
        normalized=json.loads(json.dumps(world))
        substitutions={native_path(row)+'.'+row['native_name']:p['native_directory']+'/'+row['name']+'.'+row['name'] for row in rows}
        for key,a in normalized['actors'].items():
            for component,c in a['components'].items():
                if c.get('mesh') in substitutions:c['mesh']=substitutions[c['mesh']]
                if component in plant_components:
                    old=before['actors'][key]['components'][component]
                    for index in plant_components[component]:c['instance_local_transforms'][index]=old['instance_local_transforms'][index]
                    c['instance_transforms_sha256']=V.C.digest(c['instance_local_transforms'])
        return normalized
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),author_sha256=N.sha(Path(__file__)))
    try:
        assert N.sha(map_file)==EXPECTED_MAP and len(rows)==14
        if mode in ('INSPECT','IMPORT','APPLY'):
            assert N.sha(directory/'DriftwoodCove_LagoonShape.blend')==export['source_sha256']
            assert N.sha(directory/'native-expectations.json')==export['expectations_sha256']
            root_review=json.loads((directory/'source-scope-root-review.json').read_text());geometry_review=json.loads((directory/'geometry-review.json').read_text())
            assert root_review['source_sha256']==geometry_review['source_sha256']==export['source_sha256']
            assert root_review['root_count']==822 and not root_review['failed_roots']
            assert not any(x['proper_intersections'] or x['zero_area_triangles'] for x in geometry_review['records'])
        if mode=='INSPECT_IMPORT':
            assert not getattr(U,STATE,None);N.clean_world()
            inspected=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa02-shape-inspect-1')
            V.C.equal(observe(),json.loads(gzip.decompress((inspected/'world-before.json.gz').read_bytes())),'Saved world exact after interrupted import')
            before=json.loads((inspected/'packages-before.json').read_text());after=N.packages()
            assert all(after.get(k)==v for k,v in before.items())
            added={k:v for k,v in after.items() if k not in before}
            assert len(added)==5 and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
            row=rows[0];assert row['name']=='SM_Island02_LagoonFloor'
            old=target(row).static_mesh_component.static_mesh;mesh=U.load_asset(native_path(row))
            r['geometry']=N.verify_mesh(mesh,row,directory)
            r['slots']={label:[dict(name=str(s.material_slot_name),material=s.material_interface.get_path_name()) for s in obj.get_editor_property('static_materials')] for label,obj in [('source_native',old),('imported',mesh)]}
            r['sections']={label:[len(U.ProceduralMeshLibrary.get_section_from_static_mesh(obj,0,i)[1])//3 for i in range(obj.get_num_sections(0))] for label,obj in [('source_native',old),('imported',mesh)]}
            r['added_packages']=added
            r.update(result='LAGOON_SHAPE_PARTIAL_IMPORT_INSPECTED',full_world_exact=True)
        elif mode.startswith('VIEW_'):
            N.clean_world(False)
            views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
            views.update(q['camera_overrides'])
            name={'VIEW_INNER':'inner_wall','VIEW_FLANK':'shore_flank','VIEW_AERIAL':'whole_island','VIEW_ENTRANCE':'arch_passage','VIEW_BEACH':'beach_to_water','VIEW_WIDE':'whole_lagoon'}[mode]
            p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
        elif mode in ('CHECK','RESTORE'):
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid() and N.packages()==s['packages']
            V.C.equal(observe(),s['after'],'Exact owned preview')
            if mode=='RESTORE':
                dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
                assert all(x==N.MAP for x in dirty)
                gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world()
                V.C.equal(observe(),s['before'],'Full retained world restored')
                r['canopy']=C.verify(N,C.recipe(),out)
                assert N.packages()==s['packages'];setattr(U,STATE,None)
                r.update(result='LAGOON_SHAPE_EXACT_WORLD_RESTORED',map_sha256=EXPECTED_MAP)
            else:
                cp,plants,changes=validated_plants()
                V.C.equal(normalize(observe(),s['before'],s['plant_components']),s['before'],'Only declared terrain references and supported plant instances may change')
                r['canopy']=C.verify_rows(N,cp,out,p,plants)
                world=N.clean_world(False);routes=N.route_queries(world,p);N.write(out/'routes.json',routes)
                assert not any(x['hit']['blocking_hit'] for x in routes)
                H=N.module('probe_journey_spawn');contacts=[];rays=json.loads((directory/'source-contact-rays.json').read_text())
                assert rays['source_sha256']==export['source_sha256'] and N.sha(directory/'source-contact-rays.json')==export['contacts_sha256']
                for ray in rays['rays']:
                    hit=H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,ray['start_m']),N.local_world(p,ray['end_m']),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
                    error=math.dist(hit['impact_point_cm'],N.xyz(N.local_world(p,ray['hit_m']))) if hit['blocking_hit'] else None
                    contacts.append(dict(label=ray['label'],hit=hit,error_cm=error));assert error is not None and error<2
                N.write(out/'shore-contacts.json',contacts);r['shore_contacts']=len(contacts);r['maximum_shore_contact_error_cm']=max(x['error_cm'] for x in contacts)
                r['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
                r['preservation'],unused=N.preserve_home(p,True)
                assert N.packages()==s['packages']
                r.update(result='LAGOON_SHAPE_CHECK_PASS_UNSAVED',route_sweeps=len(routes),mesh_changes=14,plant_changes=703,restore_required=True)
        else:
            assert not getattr(U,STATE,None);N.clean_world()
            for row in rows:
                assert N.sha(directory/(row['name']+'.fbx'))==row['fbx_sha256']
                assert target(row).static_mesh_component.static_mesh.get_path_name()==p['native_directory']+'/'+row['name']+'.'+row['name']
            if mode=='INSPECT':
                r['geometry']=N.verify_destination(p);r['canopy']=C.verify(N,C.recipe(),out)
                r['preservation'],before=N.preserve_home(p,True)
                (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
                N.write(out/'packages-before.json',N.packages())
                r.update(result='LAGOON_SHAPE_INSPECTED',source_sha256=export['source_sha256'],plants=822)
            elif mode=='IMPORT':
                before=N.packages();world=observe();imported=[]
                for row in rows:
                    old=target(row).static_mesh_component.static_mesh;path=native_path(row)
                    if U.EditorAssetLibrary.does_asset_exist(path):
                        # The sole completed mesh from the interrupted first import was
                        # inspected against source, original slots and the full world.
                        proof=json.loads(Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa02-shape-import-inspect-1/result.json').read_text())
                        assert proof['result']=='LAGOON_SHAPE_PARTIAL_IMPORT_INSPECTED' and proof['full_world_exact']
                        assert row['name']=='SM_Island02_LagoonFloor'
                        for asset,digest in proof['added_packages'].items():assert before[asset]==digest
                        mesh=U.load_asset(path)
                        assert U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
                        assert Path(mesh.get_editor_property('asset_import_data').get_first_filename()).resolve()==(directory/(row['name']+'.fbx')).resolve()
                        assert [s.material_interface for s in mesh.get_editor_property('static_materials')]==[s.material_interface for s in old.get_editor_property('static_materials')]
                        body=mesh.get_editor_property('body_setup')
                        assert body.get_editor_property('collision_trace_flag')==U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE and body.get_editor_property('double_sided_geometry')
                        imported.append(verify(mesh,row));continue
                    I=N.module('import_s21');I.FBX=str(directory/(row['name']+'.fbx'));I.DEST=DEST
                    override,settings=I.get_fbx_pipeline();I.import_fbx(override)
                    mesh=U.load_asset(path);assert isinstance(mesh,U.StaticMesh)
                    assert Path(mesh.get_editor_property('asset_import_data').get_first_filename()).resolve()==(directory/(row['name']+'.fbx')).resolve()
                    assert [str(s.material_slot_name) for s in mesh.get_editor_property('static_materials')]==[str(s.material_slot_name) for s in old.get_editor_property('static_materials')]
                    body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
                    sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)
                    for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(k,v)
                    sub.set_lod_build_settings(mesh,0,build)
                    for i,s in enumerate(old.get_editor_property('static_materials')):mesh.set_material(i,s.material_interface)
                    U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256'])
                    assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);imported.append(verify(mesh,row))
                after=N.packages();assert all(after.get(k)==v for k,v in before.items())
                added=sorted(set(after)-set(before));assert all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
                N.clean_world();V.C.equal(observe(),world,'Imports preserve full world')
                r.update(result='LAGOON_SHAPE_IMPORTED_UNBOUND',new_packages=added,geometry=imported)
            else:
                r['geometry']=[]
                for row in rows:
                    mesh=U.load_asset(native_path(row));assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
                    r['geometry'].append(verify(mesh,row))
                cp,plants,changes=validated_plants();F=N.module('place_foliage_rollout')
                before=observe();s=dict(pid=os.getpid(),before=before,packages=N.packages(),plant_components={});setattr(U,STATE,s)
                N.write(out/'packages-before.json',s['packages']);(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
                try:
                    with U.ScopedEditorTransaction('Preview asymmetric lagoon and supported wooded rim'):
                        for row in rows:
                            c=target(row).static_mesh_component;overrides=list(c.get_editor_property('override_materials'))
                            c.set_static_mesh(U.load_asset(native_path(row)));c.set_editor_property('override_materials',overrides)
                        for actor in C.actors(N):
                            name=actor.get_actor_label().removeprefix('Island02_Canopy_');component=F.live_hism(actor)
                            expected=[r for r in plants['placements'] if r['prototype']==name];indices=[]
                            for index,row in enumerate(expected):
                                if row['id'] in changes:
                                    assert component.update_instance_transform(index,C.transform(N,p,row),True,True,True);indices.append(index)
                            if indices:s['plant_components'][component.get_path_name()]=indices
                    V.C.equal(normalize(observe(),before,s['plant_components']),before,'Only declared terrain meshes and canopy instance transforms changed')
                    r.update(result='LAGOON_SHAPE_PREVIEW_AWAITING_CHECK',mesh_changes=14,plant_changes=703,restore_required=True)
                finally:
                    s['after']=observe();(out/'world-preview.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode()))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
