"""Fresh whole-island native diagnostic of saved69, with known footprint defects."""
from pathlib import Path
import json,gzip,os,traceback,runpy,time,array,gc,copy,math,shutil
H=Path(__file__).parent
DEST='/Game/SeaplaneVR/Islands/Island02/CliffContinuous_V69Trial'
STATE='_island02_continuous69_trial'
def main(N,mode,run_id):
    if mode.startswith('STUDY_'):return runpy.run_path(str(H/'study-runtime.py'))['main'](N,mode.removeprefix('STUDY_'),run_id)
    U=N.U;out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    export=json.loads((H/'export-manifest.json').read_text());row=export['meshes'][0];p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v035/runtime-config.json').read_text());V=N.module('make_navigation_scene')
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    map_file=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap';assert N.sha(map_file)=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1'
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),native_accepted=False,production_promoted=False,known_footprint_defects=233)
    try:
        if mode=='INSPECT':
            N.clean_world();world=observe();V.C.equal(world,json.loads(gzip.decompress((H.with_name('massing-v035')/'retained-world.json.gz').read_bytes())),'Canonical V35 world before trial')
            actors=[];materials={}
            for actor in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if not actor.get_actor_label().startswith('Island02_SM_Island02_'):continue
                c=actor.static_mesh_component;mesh=c.static_mesh;slots=[]
                for i,s in enumerate(mesh.get_editor_property('static_materials')):
                    name=str(s.material_slot_name);mat=c.get_material(i);path=mat.get_path_name() if mat else None;slots.append(dict(role=name,material=path));materials.setdefault(name,[])
                    if path not in materials[name]:materials[name].append(path)
                actors.append(dict(path=actor.get_path_name(),label=actor.get_actor_label(),mesh=mesh.get_path_name(),slots=slots,transform=N.pose(actor.get_actor_transform())))
            assert len(actors)==18,len(actors)
            (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(world).encode()));N.write(out/'packages-before.json',N.packages());N.write(out/'terrain-materials.json',dict(actors=actors,bindings=materials))
            C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout');canopy=[]
            for a in C.actors(N):
                c=F.live_hism(a);canopy.append(dict(actor=a.get_actor_label(),component=c.get_path_name(),count=c.get_instance_count()))
            assert sum(x['count'] for x in canopy)==822
            r.update(result='CONTINUOUS69_CANONICAL_INSPECTED',terrain_actors=18,material_bindings=materials,canopy=canopy,update_instance_doc=U.HierarchicalInstancedStaticMeshComponent.update_instance_transform.__doc__,numpy_available=__import__('importlib').util.find_spec('numpy') is not None)
        elif mode=='IMPORT':
            N.clean_world();before=N.packages();world=observe();inspected=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous69-inspect-1')
            V.C.equal(world,json.loads(gzip.decompress((inspected/'world-before.json.gz').read_bytes())),'Exact inspected scene before import');assert before==json.loads((inspected/'packages-before.json').read_text())
            assert N.sha(Path(export['source']))==export['source_sha256'];fbx=H/(row['name']+'.fbx');assert N.sha(fbx)==row['fbx_sha256'];path=DEST+'/'+row['native_name'];assert not U.EditorAssetLibrary.does_asset_exist(path)
            material_info=json.loads((inspected/'terrain-materials.json').read_text())['bindings'];assert all(len(v)==1 for v in material_info.values())
            start=time.monotonic();N.write(out/'progress.json',dict(stage='interchange_import',pid=os.getpid()))
            I=N.module('import_s21');I.FBX=str(fbx);I.DEST=DEST;override,settings=I.get_fbx_pipeline();I.import_fbx(override)
            mesh=U.load_asset(path);assert isinstance(mesh,U.StaticMesh);slots=[str(s.material_slot_name) for s in mesh.get_editor_property('static_materials')];assert set(slots)==set(row['material_slots'])
            N.write(out/'progress.json',dict(stage='bind_and_save',elapsed=time.monotonic()-start))
            body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True)
            sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)
            for k,v in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(k,v)
            sub.set_lod_build_settings(mesh,0,build)
            for i,slot in enumerate(slots):mesh.set_material(i,U.load_asset(material_info[slot][0]))
            U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256']);assert U.EditorAssetLibrary.save_loaded_asset(mesh,False)
            after=N.packages();assert all(after.get(k)==v for k,v in before.items());added=sorted(set(after)-set(before));assert added and all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added);N.clean_world();V.C.equal(observe(),world,'Import preserves world')
            r.update(result='CONTINUOUS69_IMPORTED_UNBOUND_PENDING_FIDELITY',new_packages=added,material_slots=slots,mesh=path,elapsed=time.monotonic()-start,mesh_bounds_cm=[N.xyz(mesh.get_bounding_box().min),N.xyz(mesh.get_bounding_box().max)])
        elif mode=='DUMP':
            N.clean_world();mesh=U.load_asset(DEST+'/'+row['native_name']);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256'];sections=[];start=time.monotonic()
            for section in range(mesh.get_num_sections(0)):
                N.write(out/'progress.json',dict(section=section,elapsed=time.monotonic()-start));values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
                files={}
                for label,typ,values_to_write in [('positions','f',(value for point in values[0] for value in (point.x,point.y,point.z))),('normals','f',(value for point in values[2] for value in (point.x,point.y,point.z))),('uv','f',(value for point in values[3] for value in (point.x,point.y))),('indices','I',values[1])]:
                    path=out/f'section{section}-{label}.bin';payload=array.array(typ,values_to_write)
                    with path.open('wb') as handle:payload.tofile(handle)
                    files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
                sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
            r.update(result='CONTINUOUS69_NATIVE_ARRAYS_DUMPED',sections=sections,triangles=sum(s['triangles'] for s in sections),elapsed=time.monotonic()-start)
        elif mode=='APPLY':
            N.clean_world();fidelity=json.loads((H/'native-fidelity-review.json').read_text());assert fidelity['result']=='NATIVE69_ALL_TRIANGLE_NORMAL_UV_CORRESPONDENCE_PASS';assert fidelity['source_sha256']==export['source_sha256'];assert not getattr(U,STATE,None)
            before=observe();inspected=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous69-inspect-1');V.C.equal(before,json.loads(gzip.decompress((inspected/'world-before.json.gz').read_bytes())),'Exact canonical world before preview')
            sub=U.get_editor_subsystem(U.EditorActorSubsystem);old=[a for a in sub.get_all_level_actors() if a.get_actor_label().startswith('Island02_SM_Island02_')];assert len(old)==18
            C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout');plants=C.actors(N);changed={a.get_path_name() for a in old+plants};s=dict(pid=os.getpid(),before=before,packages=N.packages(),changed=changed);setattr(U,STATE,s)
            (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()));N.write(out/'packages-before.json',s['packages'])
            try:
                with U.ScopedEditorTransaction('Diagnostic whole-island limestone preview69'):
                    for a in old:a.static_mesh_component.set_static_mesh(None)
                    a=sub.spawn_actor_from_class(U.StaticMeshActor,N.local_world(p,[0,0,0]),U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg'],roll=0));a.set_actor_label('Island02_Continuous69_Diagnostic');a.set_folder_path('Islands/Island02');a.set_editor_property('tags',[U.Name('island_02'),U.Name('island_02:continuous69_diagnostic')]);s['added']=a.get_path_name();c=a.static_mesh_component;c.set_static_mesh(U.load_asset(DEST+'/'+row['native_name']));c.set_collision_profile_name('BlockAll');c.set_editor_property('mobility',U.ComponentMobility.STATIC)
                    oldrows=json.loads((H.with_name('canopy-v026')/'manifest.json').read_text())['placements'];saved=json.loads((H/'source-readback.json').read_text())['plant_signatures'];rootbyid={int(name[-4:]):dict(location_blender_m=[t['matrix'][i][3] for i in range(3)]) for name,t in saved.items()};adjusted=0;maximum_error=0
                    for a in plants:
                        c=F.live_hism(a);prototype=a.get_actor_label().removeprefix('Island02_Canopy_');instances=[t for t in oldrows if t['prototype']==prototype];assert len(instances)==c.get_instance_count()
                        for i,t in enumerate(instances):
                            b=copy.deepcopy(t);x,y,z=rootbyid[t['id']]['location_blender_m'];b['location_m']=[x,-y,z];wanted=C.transform(N,p,b);was=c.get_instance_transform(i,True);adjusted+=int(math.dist(N.xyz(was.translation),N.xyz(wanted.translation))>.01);assert c.update_instance_transform(i,wanted,True,i==len(instances)-1,True)
                        for i,t in enumerate(instances):
                            b=copy.deepcopy(t);x,y,z=rootbyid[t['id']]['location_blender_m'];b['location_m']=[x,-y,z];wanted=C.transform(N,p,b);actual=c.get_instance_transform(i,True);error=math.dist(N.xyz(actual.translation),N.xyz(wanted.translation));maximum_error=max(maximum_error,error);assert error<.05 and math.dist(N.xyz(actual.scale3d),N.xyz(wanted.scale3d))<1e-5
                after=observe();a=copy.deepcopy(before);b=copy.deepcopy(after)
                for key in changed:a['actors'].pop(key);b['actors'].pop(key)
                b['actors'].pop(s['added']);V.C.equal(b,a,'All actors outside declared island terrain/canopy unchanged')
                r.update(result='CONTINUOUS69_PREVIEW_APPLIED',terrain_meshes=1,plants=822,updated_plant_poses=adjusted,maximum_native_plant_error_cm=maximum_error,unrelated_actors_exact=True,restore_required=True)
            finally:s['after']=observe();(out/'world-preview.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode()))
        elif mode=='CONTACTS':
            N.clean_world(False);s=getattr(U,STATE,None);assert s and s['pid']==os.getpid();V.C.equal(observe(),s['after'],'Exact owned preview before static queries')
            assert N.packages()==s['packages'];expected=json.loads((H/'source70-native-contacts.json').read_text());assert expected['source_sha256']==export['source_sha256'] and expected['expectations_sha256']==export['expectations_sha256']
            world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();P=N.module('probe_journey_spawn');records=[]
            for ray in expected['rays']:
                start=N.local_world(p,[x/100 for x in ray['start_local_cm']]);end=N.local_world(p,[x/100 for x in ray['end_local_cm']]);hit=U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=P.hit_record(U,hit)
                error=math.dist(rec['impact_point_cm'],N.xyz(N.local_world(p,[x/100 for x in ray['hit_local_cm']]))) if ray['blocking_hit'] and rec['blocking_hit'] else None
                okay=rec['blocking_hit']==ray['blocking_hit'] and (not ray['blocking_hit'] or (error<2 and rec['actor']==s['added']))
                records.append(dict(label=ray['label'],expected_blocking_hit=ray['blocking_hit'],hit=rec,source_contact_error_cm=error,passed=okay))
            depths=[]
            for x,y in p['depth_control_points_local_m']:
                hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,1]),N.local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=P.hit_record(U,hit)
                depths.append(dict(local_xy_m=[x,y],hit=rec,depth_m=-rec['impact_point_cm'][2]/100 if rec['blocking_hit'] else None))
            routes=N.route_queries(world,p);N.write(out/'collision.json',dict(contacts=records,depths=depths,routes=routes,source_sha256=export['source_sha256'],source_contacts_sha256=N.sha(H/'source70-native-contacts.json')))
            V.C.equal(observe(),s['after'],'Static queries preserve preview');assert N.packages()==s['packages']
            assert all(x['passed'] for x in records),'Sampled source/native first-contact mismatch'
            assert all(x['depth_m'] is None or x['depth_m']>=p['route_local_m']['depth_required'] for x in depths),'Insufficient taxi depth'
            assert not any(x['hit']['blocking_hit'] for x in routes),'Blocked route envelope'
            r.update(result='SOURCE70_NATIVE_STATIC_CONTACT_ROUTE_PASS',contacts=len(records),positive_controls=expected['positive'],negative_controls=expected['negative'],maximum_contact_error_cm=max(x['source_contact_error_cm'] or 0 for x in records),depth_samples=len(depths),clear_route_sweeps=len(routes),scope='Sampled actual native complex collision, water depth and static landing/taxi/arch/turning envelopes; not played flight, full tree-base contact or performance qualification')
        elif mode=='SAVE_STUDY':
            N.clean_world(False);s=getattr(U,STATE,None);assert s and s['pid']==os.getpid();V.C.equal(observe(),s['after'],'Exact reviewed preview before versioned save');assert N.packages()==s['packages']
            contacts=Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous70-contacts-1/result.json');assert json.loads(contacts.read_text())['result']=='SOURCE70_NATIVE_STATIC_CONTACT_ROUTE_PASS'
            study=DEST+'/L_Island02Art70';content=N.ROOT/'unreal/SeaplaneVR/Content';studyfile=content/(study.removeprefix('/Game/')+'.umap');assert not studyfile.exists() and not U.EditorAssetLibrary.does_asset_exist(study)
            r.update(save_target=study,mutation_started=True);N.write(out/'progress.json',r)
            world=U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world();assert U.EditorLoadingAndSavingUtils.save_map(world,study),'Versioned art map save failed'
            assert N.sha(map_file)=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1';assert U.EditorLoadingAndSavingUtils.load_map(study),'Versioned art map reopen failed'
            reopened=observe();canonical=json.loads(json.dumps(reopened).replace(study,N.MAP).replace('.L_Island02Art70:', '.L_IslandJourney_V1:'))
            V.C.equal(canonical,s['after'],'Entire saved/reopened art map graph');after_packages=N.packages();mapkey=studyfile.relative_to(content).as_posix();assert set(after_packages)-set(s['packages'])=={mapkey};assert all(after_packages[k]==v for k,v in s['packages'].items())
            assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages();(H/'study-world.json.gz').write_bytes(gzip.compress(json.dumps(reopened).encode()))
            N.write(H/'study-manifest.json',dict(result='SOURCE70_VERSIONED_NATIVE_ART_MAP_SAVED_REOPENED',map=study,map_sha256=N.sha(studyfile),source_sha256=export['source_sha256'],fbx_sha256=row['fbx_sha256'],source_contacts_sha256=N.sha(H/'source70-native-contacts.json'),contact_receipt=str(contacts),retained_packages={k:after_packages[k] for k in sorted(set(after_packages)-set(json.loads((Path('D:/SeaplaneVR-Authoring/new-island/art-native/aaa03-continuous69-inspect-1')/'packages-before.json').read_text())))},production_promoted=False,whole_goal_accepted=False,scope='Persistent working art revision for subsequent material, water, root, motion and performance work; known visual/root defects remain. Public launch map unchanged.'))
            assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world();V.C.equal(observe(),s['before'],'Canonical world restored after versioned art save');assert N.packages()==after_packages;setattr(U,STATE,None)
            r.update(result='SOURCE70_ART_MAP_SAVED_REOPENED_CANONICAL_RESTORED',map=study,map_sha256=N.sha(studyfile),saved_world_exact=True,canonical_world_restored=True,retained_for_iteration=True)
        elif mode.startswith('VIEW_'):
            N.clean_world(False);views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);name={'VIEW_WIDE':'whole_lagoon','VIEW_CONTEXT':'oblique_context','VIEW_AERIAL':'whole_island','VIEW_ENTRANCE':'arch_passage','VIEW_RIGHT':'right_transition','VIEW_FOOT':'cliff_foot','VIEW_BEACH':'beach_to_water','VIEW_OFFSHORE':'offshore_approach','VIEW_SOFFIT':'arch_soffit'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
        elif mode=='RESTORE':
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid();V.C.equal(observe(),s['after'],'Owned preview exact before restore');assert N.packages()==s['packages'];dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())];assert all(x==N.MAP for x in dirty)
            gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(map_file));N.clean_world();V.C.equal(observe(),s['before'],'Full canonical scene restored');assert N.packages()==s['packages'];setattr(U,STATE,None);r.update(result='CONTINUOUS69_CANONICAL_WORLD_RESTORED',map_sha256=N.sha(map_file))
        elif mode=='ARCHIVE_REMOVE':
            N.clean_world();assert not getattr(U,STATE,None);base=Path('D:/SeaplaneVR-Authoring/new-island/art-native');baseline=json.loads((base/'aaa03-continuous69-inspect-1/packages-before.json').read_text());imported=json.loads((base/'aaa03-continuous69-import-1/result.json').read_text());current=N.packages();added=set(current)-set(baseline);assert added==set(imported['new_packages']);assert all(current.get(k)==v for k,v in baseline.items());prefix=DEST.removeprefix('/Game/')+'/';assert all(k.startswith(prefix) for k in added)
            archive=H/'native-packages';assert not archive.exists();archive.mkdir();content=N.ROOT/'unreal/SeaplaneVR/Content';trial=Path('D:/SeaplaneVR-Authoring/new-island/native-assets/CliffContinuous_V69Trial').resolve();assert (content/prefix).resolve()==trial;declared={'/Game/'+k[:-7] for k in added};records={}
            for key in sorted(added):
                source=content/key;dest=archive/source.name;assert source.resolve().parent==trial;shutil.copyfile(source,dest);assert N.sha(dest)==current[key];records[key]=dict(sha256=current[key],archive=dest.name)
            for path in sorted(declared):
                references=[str(x).split('.')[0] for x in U.EditorAssetLibrary.find_package_referencers_for_asset(path,True)];assert set(references)<=declared,(path,references)
            N.write(archive/'manifest.json',dict(packages=records,source_sha256=export['source_sha256'],scope='Unaccepted diagnostic assets, canonical map was never saved with this candidate'))
            for path in sorted(declared,key=lambda x:(0 if '/SM_' in x else 1,x)):assert U.EditorAssetLibrary.delete_asset(path)
            N.clean_world();assert N.packages()==baseline;V.C.equal(observe(),json.loads(gzip.decompress((base/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Full world exact after diagnostic archival');r.update(result='CONTINUOUS69_TRIAL_ARCHIVED_PACKAGE_SET_RESTORED',archived_packages=records)
        else:raise ValueError('Diagnostic operation not implemented: '+mode)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
