"""Preview source-authored scanned shoreline pieces on the exact saved ShoreFoot02 map."""
from pathlib import Path
import json,gzip,os,traceback,copy,math
H=Path(__file__).parent;S=H.with_name('shore-foot-v002');B=Path('D:/SeaplaneVR-Authoring/new-island/art-native');KEY='_island02_shore_blocks02';DEST='/Game/SeaplaneVR/Islands/Island02/ShoreBlocks_V2Trial';ROCKS='/Game/SeaplaneVR/Environment/ShoreRockLightmaps_V1'
def main(N,mode,run_id):
    U=N.U;out=B/run_id;out.mkdir(exist_ok=False);(out/'executed-helper.py').write_bytes(Path(__file__).read_bytes());O=N.module('assign_production_cockpit');V=N.module('make_navigation_scene');observe=lambda:O.observe(U,V);editor=U.get_editor_subsystem(U.UnrealEditorSubsystem);level=U.get_editor_subsystem(U.LevelEditorSubsystem);content=N.ROOT/'unreal/SeaplaneVR/Content';canonical=N.MAP;old=json.loads((S/'study-manifest.json').read_text());source=json.loads((H/'source-manifest.json').read_text());q=json.loads((H/'placements.json').read_text());p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())
    def clean():assert not level.is_in_play_in_editor() and not U.EditorLoadingAndSavingUtils.get_dirty_content_packages() and not U.EditorLoadingAndSavingUtils.get_dirty_map_packages()
    def pins():
        expected=json.loads((B/'aaa03-continuous69-inspect-1/packages-before.json').read_text());expected.update(json.loads((H.with_name('cliff-cage-v070')/'study-manifest.json').read_text())['retained_packages']);expected.update(json.loads((H.with_name('shore-foot-v001')/'native-packages.json').read_text())['packages']);expected.update(old['retained_packages'])
        if (H/'study-manifest.json').exists():expected.update(json.loads((H/'study-manifest.json').read_text())['retained_packages'])
        assert N.packages()==expected,'Whole package preservation';return expected
    def verified(s):
        assert s and s['pid']==os.getpid() and not level.is_in_play_in_editor();assert editor.get_editor_world().get_outermost().get_path_name()==old['map'];V.C.equal(observe(),s['after'],'Owned shoreline rocks world');assert N.packages()==s['packages']
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),source_sha256=source['source_sha256'],whole_goal_accepted=False,production_promoted=False)
    try:
        assert source['result']=='SHORE_BLOCKS_SOURCE_SAVED_REOPENED' and N.sha(Path(source['source']))==source['source_sha256'];assert N.sha(content/(old['map'][6:]+'.umap'))==old['map_sha256'];assert N.sha(content/(canonical[6:]+'.umap'))=='cc4247d59d88dc66250384b1c9ede7dadb7f3549a4b2ee64668ca9acf9df6ae1'
        if mode=='OPEN':
            N.clean_world();assert not getattr(U,KEY,None);before=observe();V.C.equal(before,json.loads(gzip.decompress((B/'aaa03-continuous69-inspect-1/world-before.json.gz').read_bytes())),'Canonical before shoreline rocks');packages=pins();assert U.EditorLoadingAndSavingUtils.load_map(old['map']);N.MAP=old['map'];clean();current=observe();V.C.equal(current,json.loads(gzip.decompress((S/'study-world.json.gz').read_bytes())),'Saved ShoreFoot02 opened exact');facts={};sub=U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
            for name,a in q['assets'].items():
                assert N.sha(Path(a['source']))==a['sha256'];mesh=U.load_asset(ROCKS+'/'+name);assert isinstance(mesh,U.StaticMesh);facts[name]=dict(path=mesh.get_path_name(),material=mesh.get_material(0).get_path_name(),lods=mesh.get_num_lods(),lod_vertices=[mesh.get_num_vertices(i) for i in range(mesh.get_num_lods())],screens=list(sub.get_lod_screen_sizes(mesh)),body_collision=str(mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')),collision_lod=mesh.get_editor_property('lod_for_collision'));assert facts[name]['lods']==4
            s=dict(pid=os.getpid(),canonical=before,before=current,after=current,packages=packages,added=[],applied=False,asset_facts=facts);setattr(U,KEY,s);(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(current).encode()));N.write(out/'packages-before.json',packages);N.write(H/'native-inspection.json',facts);r.update(result='SHORE_BLOCKS_SAVED02_OPENED_INSPECTED',assets=facts)
        else:
            s=getattr(U,KEY,None);verified(s)
            if mode=='APPLY':
                clean();assert not s['applied'];records=[];s['applied']=True
                with U.ScopedEditorTransaction('Preview grounded scanned limestone shoreline clusters'):
                    for row in q['instances']:
                        location=N.local_world(p,row['location_native_m']);rotation=U.Rotator(pitch=0,yaw=p['world_transform']['yaw_deg']+row['yaw_native_deg'],roll=0);a=U.get_editor_subsystem(U.EditorActorSubsystem).spawn_actor_from_class(U.StaticMeshActor,location,rotation);a.set_actor_label(row['object']);a.tags=[U.Name('island_02'),U.Name('shore-blocks-v002')];c=a.static_mesh_component;c.set_mobility(U.ComponentMobility.MOVABLE);assert c.set_static_mesh(U.load_asset(ROCKS+'/'+row['mesh']));a.set_actor_scale3d(U.Vector(*row['scale']));c.set_collision_profile_name('BlockAll');c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS);s['added'].append(a.get_path_name());actual=a.get_actor_transform();assert math.dist(N.xyz(actual.translation),N.xyz(location))<.002 and math.dist(N.xyz(actual.scale3d),row['scale'])<1e-5;records.append(dict(source_object=row['object'],actor=a.get_path_name(),component=c.get_path_name(),location_cm=N.xyz(actual.translation),scale=N.xyz(actual.scale3d),yaw_deg=a.get_actor_rotation().yaw))
                after=observe();original=copy.deepcopy(after)
                for path in s['added']:assert path in original['actors'];del original['actors'][path]
                V.C.equal(original,s['before'],'All original actors unchanged by rock clusters');s['after']=after;N.write(H/'native-placements.json',records);(out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()));r.update(result='SHORE_BLOCKS_PREVIEW_APPLIED',added_actors=len(s['added']),all_original_actors_exact=True)
            elif mode.startswith('VIEW_'):
                views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views'];views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides']);views['shore_outer']={'position':[151,155,8],'target':[110,170,-3]};views['shore_inner']={'position':[20,170,7],'target':[53,180,-3]};name={'VIEW_INNER':'shore_inner','VIEW_OUTER':'shore_outer','VIEW_FOOT':'cliff_foot','VIEW_OVERHEAD':'lagoon_overhead'}[mode];p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['candidate_applied']=s['applied'];r['view_definition']=views[name]
            elif mode=='CONTACTS':
                assert s['applied'];world=editor.get_editor_world();Pq=N.module('probe_journey_spawn');records=[];expected=json.loads((H/'contact-rays.json').read_text());assert expected['source_sha256']==source['source_sha256'];actors={x['source_object']:x['actor'] for x in json.loads((H/'native-placements.json').read_text())}
                for ray in expected['rays']:
                    hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,ray['start_local_m']),N.local_world(p,ray['end_local_m']),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit);error=math.dist(rec['impact_point_cm'],N.xyz(N.local_world(p,ray['hit_local_m']))) if rec['blocking_hit'] else None;okay=rec['blocking_hit'] and rec['actor']==actors[ray['object']] and error<.5;records.append(dict(label=ray['label'],hit=rec,error_cm=error,passed=okay))
                N.write(out/'contacts.json',dict(records=records,occluded_instances=expected['occluded_instances']));assert all(x['passed'] for x in records),[x for x in records if not x['passed']];r.update(result='SHORE_BLOCKS_SOURCE_CONTACTS_PASS',contacts=len(records),maximum_error_cm=max(x['error_cm'] for x in records));s['contacts_pass']=True
            elif mode=='CHECK':
                assert s['applied'];world=editor.get_editor_world();Pq=N.module('probe_journey_spawn');depths=[]
                for x,y in p['depth_control_points_local_m']:
                    hit=U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,[x,y,1]),N.local_world(p,[x,y,-60]),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False);rec=Pq.hit_record(U,hit);depths.append(dict(xy=[x,y],hit=rec,depth_m=-rec['impact_point_cm'][2]/100 if rec['blocking_hit'] else None))
                routes=N.route_queries(world,p);assert all(x['depth_m'] is None or x['depth_m']>=p['route_local_m']['depth_required'] for x in depths) and not any(x['hit']['blocking_hit'] for x in routes);N.write(out/'collision.json',dict(depths=depths,routes=routes));r.update(result='SHORE_BLOCKS_STATIC_ROUTES_PASS',depths=len(depths),routes=len(routes),scope='Static depth/route checks; visible rock-contact verification remains separate.')
            elif mode=='RESTORE':
                assert U.EditorLoadingAndSavingUtils.load_map(old['map']);clean();V.C.equal(observe(),s['before'],'Whole saved ShoreFoot02 restored');s['applied']=False;s['added']=[];s['after']=s['before'];r.update(result='SHORE_BLOCKS_RESTORED_TO02')
            elif mode=='CLOSE':
                assert not s['applied'];clean();pins();assert U.EditorLoadingAndSavingUtils.load_map(canonical);N.MAP=canonical;clean();V.C.equal(observe(),s['canonical'],'Canonical restored after shoreline clusters');setattr(U,KEY,None);r.update(result='SHORE_BLOCKS_CLOSED_CANONICAL_RESTORED')
            else:raise ValueError(mode)
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:r['error']=traceback.format_exc();N.write(out/'result.json',r);raise
    finally:N.MAP=canonical
