"""Versioned shoreline preview on saved art70; one component changes, originals pinned."""
from pathlib import Path
import json,gzip,os,copy,array,gc,traceback,time,math,runpy
H=Path(__file__).parent;P=H.with_name('cliff-cage-v070');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');DEST='/Game/SeaplaneVR/Islands/Island02/ShoreFoot_V1Trial';KEY='_island02_shore_foot01'
def main(N,mode,run_id):
    U=N.U;out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());export=json.loads((H/'export-manifest.json').read_text());row=export['meshes'][0];study=json.loads((P/'study-manifest.json').read_text());canonical=N.MAP;asset=DEST+'/'+row['name'];V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit');observe=lambda:O.observe(U,V);editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())
    def clean():
        assert not level.is_in_play_in_editor();assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    if (H/'native-import-inspection.json').exists():asset=json.loads((H/'native-import-inspection.json').read_text())['mesh']
    def pinned():
        expected=json.loads((B/'aaa03-continuous69-inspect-1/packages-before.json').read_text());expected.update(study['retained_packages'])
        if (H/'native-packages.json').exists():expected.update(json.loads((H/'native-packages.json').read_text())['packages'])
        assert N.packages()==expected,'Versioned shoreline package inventory differs';return expected
    def verify(s):
        assert s and s['pid']==os.getpid();assert editor.get_editor_world().get_outermost().get_path_name()==study['map'];V.C.equal(observe(),s['after'],'Owned shoreline world');assert N.packages()==s['packages'];assert not level.is_in_play_in_editor()
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),source_sha256=export['source_sha256'],production_promoted=False,whole_goal_accepted=False)
    try:
        assert N.sha(content/(canonical[6:]+'.umap'))=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1';assert N.sha(content/(study['map'][6:]+'.umap'))==study['map_sha256'];assert N.sha(Path(export['source']))==export['source_sha256']
        if mode=='OPEN':
            N.clean_world();assert not getattr(U,KEY,None) and not getattr(U,'_island02_art70_review',None);before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical world before shoreline');packages=pinned();assert U.EditorLoadingAndSavingUtils.load_map(study['map']);N.MAP=study['map'];clean();current=observe();V.C.equal(current,json.loads(gzip.decompress((P/'study-world.json.gz').read_bytes())),'Saved70 world opened exact')
            old='/Game/SeaplaneVR/Islands/Island02/CliffContinuous_V69Trial/SM_Island02_Continuous69.SM_Island02_Continuous69';components=[(ak,ck,cr) for ak,ar in current['actors'].items() for ck,cr in ar['components'].items() if cr.get('mesh')==old];assert len(components)==1;actor,component,cr=components[0];c=U.load_object(None,component);materials={str(slot.material_slot_name):c.get_material(i).get_path_name() for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials'))};assert set(materials)==set(row['material_slots'])
            s=dict(pid=os.getpid(),canonical=before,before=current,after=current,packages=packages,actor=actor,component=component,materials=materials,applied=False);setattr(U,KEY,s);(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(current).encode()));N.write(out/'packages-before.json',packages);N.write(H/'native-inspection.json',dict(actor=actor,component=component,materials=materials,old_mesh=old,actor_count=len(current['actors']),source70_map_sha256=study['map_sha256']));r.update(result='SHORE_FOOT_SAVED70_OPENED_INSPECTED',actor=actor,component=component,materials=materials,restore_required=True)
        else:
            N.MAP=study['map'];s=getattr(U,KEY,None)
            if mode in ('INSPECT_IMPORTED','FINALIZE_IMPORTED'):
                assert s and s['pid']==os.getpid() and not s['applied'];clean();assert editor.get_editor_world().get_outermost().get_path_name()==study['map'];V.C.equal(observe(),s['before'],'Partial import leaves saved70 exact');actual=N.packages();added=set(actual)-set(s['packages']);expected_names={'Island02_ShoreFoot01.uasset','Island02_rock.uasset','Island02_sand.uasset','Island02_ground.uasset','Island02_seabed.uasset'};assert added=={DEST[6:]+'/'+k for k in expected_names};assert all(actual[k]==v for k,v in s['packages'].items())
            else:verify(s)
            if mode=='INSPECT_IMPORTED':
                items=[]
                for path in sorted(U.EditorAssetLibrary.list_assets(DEST,True,False)):
                    obj=U.load_asset(path);item=dict(path=obj.get_path_name(),name=obj.get_name(),class_name=obj.get_class().get_name())
                    if isinstance(obj,U.StaticMesh):item.update(source_files=list(obj.get_editor_property('asset_import_data').extract_filenames()),slots=[str(a.material_slot_name) for a in obj.get_editor_property('static_materials')],sections=obj.get_num_sections(0))
                    items.append(item)
                meshes=[x for x in items if x['class_name']=='StaticMesh'];assert len(meshes)==1;one=meshes[0];assert set(one['slots'])==set(row['material_slots']);assert len(one['source_files'])==1 and Path(one['source_files'][0]).resolve()==(H/(row['name']+'.fbx')).resolve();assert N.sha(Path(one['source_files'][0]))==row['fbx_sha256'];N.write(H/'native-import-inspection.json',dict(mesh=one['path'],items=items,packages=actual,new_packages=sorted(added),reason='Interchange uses mesh datablock name Island02_ShoreFoot01 rather than object name SM_Island02_ShoreFoot01; retain imported mesh and configure it without reimport.'));s['inspected_import']=True;r.update(result='SHORE_FOOT_PARTIAL_IMPORT_INSPECTED',mesh=one['path'],new_packages=sorted(added))
            elif mode=='FINALIZE_IMPORTED':
                assert s.get('inspected_import');inspection=json.loads((H/'native-import-inspection.json').read_text());assert actual==inspection['packages'];mesh=U.load_asset(inspection['mesh']);assert isinstance(mesh,U.StaticMesh);slots=[str(a.material_slot_name) for a in mesh.get_editor_property('static_materials')];body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)
                for k,value in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(k,value)
                sub.set_lod_build_settings(mesh,0,build)
                for i,slot in enumerate(slots):mesh.set_material(i,U.load_asset(s['materials'][slot]))
                U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256']);U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);after=N.packages();meshkey=mesh.get_outermost().get_path_name()[6:]+'.uasset';assert set(after)==set(actual) and all(after[k]==v for k,v in actual.items() if k!=meshkey);s['packages']=after;N.write(H/'native-packages.json',dict(packages={k:after[k] for k in sorted(added)},source_sha256=export['source_sha256'],fbx_sha256=row['fbx_sha256'],assigned=False,mesh=mesh.get_path_name()));clean();V.C.equal(observe(),s['before'],'Recovered import preserves saved70');r.update(result='SHORE_FOOT_IMPORTED_UNASSIGNED',mesh=mesh.get_path_name(),reimported=False)
            elif mode=='IMPORT':
                clean();assert not s['applied'] and not U.EditorAssetLibrary.does_asset_exist(asset);fbx=H/(row['name']+'.fbx');assert N.sha(fbx)==row['fbx_sha256'];before=s['packages'];N.write(out/'progress.json',dict(stage='interchange_import',pid=os.getpid()))
                I=N.module('import_s21');I.FBX=str(fbx);I.DEST=DEST;override,settings=I.get_fbx_pipeline();I.import_fbx(override);mesh=U.load_asset(asset);assert isinstance(mesh,U.StaticMesh);slots=[str(a.material_slot_name) for a in mesh.get_editor_property('static_materials')];assert set(slots)==set(row['material_slots']);body=mesh.get_editor_property('body_setup');body.set_editor_property('collision_trace_flag',U.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);body.set_editor_property('double_sided_geometry',True);sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem);build=sub.get_lod_build_settings(mesh,0)
                for k,value in dict(generate_lightmap_u_vs=False,recompute_normals=False,recompute_tangents=False,use_full_precision_u_vs=True).items():build.set_editor_property(k,value)
                sub.set_lod_build_settings(mesh,0,build)
                for i,slot in enumerate(slots):mesh.set_material(i,U.load_asset(s['materials'][slot]))
                U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256',row['fbx_sha256']);U.EditorAssetLibrary.set_metadata_tag(mesh,'SeaplaneVR.IslandId','island_02');assert U.EditorAssetLibrary.save_loaded_asset(mesh,False);after=N.packages();added=set(after)-set(before);assert added and all(k.startswith(DEST[6:]+'/') for k in added) and all(after[k]==v for k,v in before.items());s['packages']=after;N.write(H/'native-packages.json',dict(packages={k:after[k] for k in sorted(added)},source_sha256=export['source_sha256'],fbx_sha256=row['fbx_sha256'],assigned=False));clean();V.C.equal(observe(),s['before'],'Import preserves saved70 scene');r.update(result='SHORE_FOOT_IMPORTED_UNASSIGNED',new_packages=sorted(added),mesh=asset)
            elif mode=='DUMP':
                clean();mesh=U.load_asset(asset);assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256'];sections=[];start=time.monotonic()
                for section in range(mesh.get_num_sections(0)):
                    N.write(out/'progress.json',dict(section=section,elapsed=time.monotonic()-start));values=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section);files={}
                    for label,typ,items in [('positions','f',(v for p in values[0] for v in (p.x,p.y,p.z))),('normals','f',(v for p in values[2] for v in (p.x,p.y,p.z))),('uv','f',(v for p in values[3] for v in (p.x,p.y))),('indices','I',values[1])]:
                        path=out/f'section{section}-{label}.bin';payload=array.array(typ,items)
                        with path.open('wb') as stream:payload.tofile(stream)
                        files[label]=dict(path=str(path),sha256=N.sha(path),bytes=path.stat().st_size);del payload
                    sections.append(dict(section=section,role=str(mesh.get_editor_property('static_materials')[section].material_slot_name),vertices=len(values[0]),triangles=len(values[1])//3,files=files));del values;gc.collect()
                r.update(result='SHORE_FOOT_NATIVE_ARRAYS_DUMPED',sections=sections,triangles=sum(x['triangles'] for x in sections),elapsed=time.monotonic()-start)
            elif mode=='APPLY':
                clean();assert not s['applied'];fidelity=json.loads((H/'native-fidelity-review.json').read_text());assert fidelity['result']=='SHORE_FOOT_ALL_TRIANGLE_NORMAL_UV_CORRESPONDENCE_PASS' and fidelity['source_sha256']==export['source_sha256'];c=U.load_object(None,s['component']);mesh=U.load_asset(asset)
                with U.ScopedEditorTransaction('Preview versioned submerged limestone shelves'):
                    c.get_owner().modify();c.modify();c.set_static_mesh(mesh)
                expected=copy.deepcopy(s['before']);expected['actors'][s['actor']]['components'][s['component']]['mesh']=mesh.get_path_name();s['after']=observe();s['applied']=True;V.C.equal(s['after'],expected,'Only declared terrain mesh binding changed');(out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode()));r.update(result='SHORE_FOOT_PREVIEW_APPLIED',only_mesh_binding_changed=True,restore_required=True)
            elif mode.startswith('VIEW_'):
                views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['shore_outer']={'position':[151,155,8],'target':[110,170,-3]};views['shore_inner']={'position':[20,170,7],'target':[53,180,-3]};name={'VIEW_FOOT':'cliff_foot','VIEW_INNER':'shore_inner','VIEW_OUTER':'shore_outer','VIEW_OVERHEAD':'lagoon_overhead','VIEW_ARCH':'arch_passage'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r.update(view_definition=views[name],candidate_applied=s['applied'])
            elif mode.startswith('WATER_'):
                r.update(runpy.run_path(str(H/'water-native.py'))['main'](N,s,mode.removeprefix('WATER_'),out))
            elif mode=='CONTACTS':
                assert s['applied'];expected=json.loads((H/'source-native-contacts.json').read_text());assert expected['source_sha256']==export['source_sha256'] and expected['expectations_sha256']==export['expectations_sha256'];world=editor.get_editor_world();Pq=N.module('probe_journey_spawn');records=[]
                for ray in expected['rays']:
                    start=N.local_world(p,[x/100 for x in ray['start_local_cm']]);end=N.local_world(p,[x/100 for x in ray['end_local_cm']]);hit=U.SystemLibrary.line_trace_single_by_profile(world,start,end,U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit);error=math.dist(rec['impact_point_cm'],N.xyz(N.local_world(p,[x/100 for x in ray['hit_local_cm']]))) if ray['blocking_hit'] and rec['blocking_hit'] else None;okay=rec['blocking_hit']==ray['blocking_hit'] and (not ray['blocking_hit'] or (error<2 and rec['actor']==s['actor']));records.append(dict(label=ray['label'],expected_blocking_hit=ray['blocking_hit'],hit=rec,source_contact_error_cm=error,passed=okay))
                N.write(out/'contacts.json',dict(source_sha256=export['source_sha256'],source_contacts_sha256=N.sha(H/'source-native-contacts.json'),records=records));assert all(x['passed'] for x in records),'Affected shoreline first-contact mismatch';verify(s);r.update(result='SHORE_FOOT_AFFECTED_NATIVE_CONTACTS_PASS',contacts=len(records),positive_controls=expected['positive'],negative_controls=expected['negative'],maximum_contact_error_cm=max(x['source_contact_error_cm'] or 0 for x in records),scope='Fixed affected shelf first contacts and clear arch controls; sampled complex collision, not exhaustive proof.')
            elif mode=='ROUTES':
                assert s['applied'];world=editor.get_editor_world();Pq=N.module('probe_journey_spawn');depths=[]
                for x,y in p['depth_control_points_local_m']:
                    hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,1]),N.local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit);depths.append(dict(local_xy_m=[x,y],hit=rec,depth_m=-rec['impact_point_cm'][2]/100 if rec['blocking_hit'] else None))
                routes=N.route_queries(world,p);N.write(out/'collision.json',dict(depths=depths,routes=routes));assert all(x['depth_m'] is None or x['depth_m']>=p['route_local_m']['depth_required'] for x in depths);assert not any(x['hit']['blocking_hit'] for x in routes);verify(s);r.update(result='SHORE_FOOT_STATIC_ROUTES_CLEAR',depth_samples=len(depths),route_sweeps=len(routes),scope='Static routes/depth only, not played flight or all-surface contact correspondence.')
            elif mode=='RESTORE':
                assert U.EditorLoadingAndSavingUtils.load_map(study['map']);clean();V.C.equal(observe(),s['before'],'Saved70 fully restored');s['after']=s['before'];s['applied']=False;s['water_applied']=False;r.update(result='SHORE_FOOT_PREVIEW_RESTORED_TO70')
            elif mode=='CLOSE':
                assert not s['applied'];clean();pinned();assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical restored after shoreline review');setattr(U,KEY,None);r.update(result='SHORE_FOOT_SESSION_CLOSED_CANONICAL_RESTORED')
            else:raise ValueError(mode)
            if mode not in ('CLOSE','INSPECT_IMPORTED'):assert N.packages()==s['packages']
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
    finally:N.MAP=canonical
