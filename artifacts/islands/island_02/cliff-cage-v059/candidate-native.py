"""Preview two sections with connected rock waterline and repaired internal join."""
from pathlib import Path
import gc,gzip,json,os,re,traceback,math,runpy

STATE='_island02_cliff_cage_v59'

def main(N,mode,run_id):
    assert mode in ('INSPECT','IMPORT','APPLY','CHECK','RESTORE','VIEW_INNER','VIEW_FLANK','VIEW_AERIAL','VIEW_ENTRANCE','VIEW_BEACH','VIEW_WIDE','VIEW_DETAIL','VIEW_JOIN','VIEW_CONTEXT','VIEW_FOOT','VIEW_PATCH','VIEW_RIGHT')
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
        expected_slots=[name for i,name in enumerate(row['material_slots']) if row['section_triangles'].get(str(i),0)>0]
        assert slots==[str(s.material_slot_name) for s in original.get_editor_property('static_materials')]==expected_slots
        counts={str(i):len(U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,i)[1])//3 for i in range(mesh.get_num_sections(0))}
        original_counts={str(i):len(U.ProceduralMeshLibrary.get_section_from_static_mesh(original,0,i)[1])//3 for i in range(original.get_num_sections(0))}
        expected_counts={str(j):row['section_triangles'][str(i)] for j,i in enumerate(i for i in range(len(row['material_slots'])) if row['section_triangles'].get(str(i),0)>0)}
        assert counts==expected_counts and sum(counts.values())==row['triangles']
        r['section_triangles']=counts
        import runpy
        r['declared_source_normals']=runpy.run_path(str(directory/'normal-native.py'))['verify'](N,mesh,row,directory,export)
        return r
    def normalize(world):
        normalized=json.loads(json.dumps(world))
        substitutions={native_path(row)+'.'+row['native_name']:p['native_directory']+'/'+row['name']+'.'+row['name'] for row in rows}
        for a in normalized['actors'].values():
            for c in a['components'].values():
                if c.get('mesh') in substitutions:c['mesh']=substitutions[c['mesh']]
        return normalized
    r=dict(result='FAIL',mode=mode,pid=os.getpid(),author_sha256=N.sha(Path(__file__)))
    try:
        assert N.sha(map_file)==EXPECTED_MAP and len(rows)==2
        if mode in ('INSPECT','IMPORT','APPLY'):
            assert N.sha(directory/'DriftwoodCove_CliffCage.blend')==export['source_sha256']
            assert N.sha(directory/'native-expectations.json')==export['expectations_sha256']
            roots=json.loads((directory/'source-scope-root-review.json').read_text());geo=json.loads((directory/'geometry-review.json').read_text())
            assert roots['source_sha256']==geo['source_sha256']==export['source_sha256'] and roots['root_count']==822 and not roots['failed_roots']
            assert geo['result']=='SAVED59_PAIRED_EXTERIOR_SOURCE_PASS'
            assert not any(r['proper_intersections'] or r['zero_area_triangles'] for r in geo['records'])
        if mode.startswith('VIEW_'):
            N.clean_world(False)
            views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
            views.update(q['camera_overrides'])
            name={'VIEW_INNER':'inner_wall','VIEW_FLANK':'shore_flank','VIEW_AERIAL':'whole_island','VIEW_ENTRANCE':'arch_passage','VIEW_BEACH':'beach_to_water','VIEW_WIDE':'whole_lagoon','VIEW_DETAIL':'relief_detail','VIEW_JOIN':'shared_join','VIEW_CONTEXT':'oblique_context','VIEW_FOOT':'cliff_foot','VIEW_PATCH':'relief_patch','VIEW_RIGHT':'right_transition'}[mode]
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
                r.update(result='CLIFF_RELIEF_EXACT_WORLD_RESTORED',map_sha256=EXPECTED_MAP)
            else:
                V.C.equal(normalize(observe()),s['before'],'Only two declared terrain references may change')
                r['canopy']=C.verify(N,C.recipe(),out)
                world=N.clean_world(False);routes=N.route_queries(world,p);N.write(out/'routes.json',routes)
                assert not any(x['hit']['blocking_hit'] for x in routes)
                H=N.module('probe_journey_spawn');contacts=[];rays=json.loads((directory/'source-contact-rays.json').read_text())
                assert rays['source_sha256']==export['source_sha256'] and N.sha(directory/'source-contact-rays.json')==export['contacts_sha256']
                # One external cap has different triangulations on its two sides.
                # Source-derived float32 cm intersections predict a unique owner
                # opposite to metre precision; retain the original query/point.
                precision_path=directory/'contact-precision-proof.json'
                assert N.sha(precision_path)==q['contact_precision_proof_sha256']
                precision=json.loads(precision_path.read_text())
                assert precision['source_rays_sha256']==export['contacts_sha256']
                assert N.sha(directory/'contact-interface03-proof.json')==precision['metre_proof_sha256']
                assert precision['ray'] in rays['rays'] and len(precision['sources'])==18
                for source_row in precision['sources']:assert N.sha(Path(source_row['path']))==source_row['sha256']
                first,second=precision['intersections']
                assert first['parameter']<second['parameter'] and precision['expected_native_mesh']==first['mesh']
                native_triangles=[]
                for record in (first,second):
                    mesh=target(dict(name=record['mesh'])).static_mesh_component.static_mesh
                    expected=sorted(tuple(v) for v in record['triangle_native_cm']);found=False
                    for section in range(mesh.get_num_sections(0)):
                        data=U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,section)
                        points=[tuple(N.xyz(v)) for v in data[0]]
                        if not all(point in set(points) for point in expected):continue
                        found=any(sorted(points[int(i)] for i in data[1][j:j+3])==expected for j in range(0,len(data[1]),3))
                        if found:break
                    assert found,'Precision proof triangle absent from actual native mesh: '+record['mesh']
                    native_triangles.append(record['mesh'])
                r['contact_precision_proof']=dict(sha256=q['contact_precision_proof_sha256'],label=precision['ray']['label'],expected_native_mesh=first['mesh'],exact_native_triangle_meshes=native_triangles,native_first_hit_separation_cm=precision['native_first_hit_separation_cm'])
                for ray in rays['rays']:
                    hit=H.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(world,N.local_world(p,ray['start_m']),N.local_world(p,ray['end_m']),U.Name('PhysicsActor'),True,[],U.DrawDebugTrace.NONE,False))
                    error=math.dist(hit['impact_point_cm'],N.xyz(N.local_world(p,ray['hit_m']))) if hit['blocking_hit'] else None
                    contacts.append(dict(label=ray['label'],hit=hit,error_cm=error));assert error is not None and error<2
                    allowed=[ray['mesh']]
                    if ray['label']==precision['ray']['label']:
                        assert ray==precision['ray']
                        allowed=[precision['expected_native_mesh']]
                    if 'coincident_first_hit_meshes' in ray:
                        proof_path=directory/'contact-interface-proof.json'
                        assert N.sha(proof_path)==rays['coincident_interface_proof_sha256']
                        proof=json.loads(proof_path.read_text());first,second=proof['intersections'][:2]
                        assert proof['ray']['label']==ray['label'] and first['parameter']==second['parameter'] and first['hit_m']==second['hit_m']
                        assert sorted(first['triangle_blender_m'])==sorted(second['triangle_blender_m'])
                        allowed=sorted([first['mesh'],second['mesh']]);assert allowed==ray['coincident_first_hit_meshes']
                        for source_row in proof['sources']:assert N.sha(Path(source_row['path']))==source_row['sha256']
                    contacts[-1]['expected_native_meshes']=allowed
                    assert s['after']['actors'][hit['actor']]['label'] in ['Island02_'+name for name in allowed],ray['label']
                N.write(out/'shore-contacts.json',contacts);r['shore_contacts']=len(contacts);r['maximum_shore_contact_error_cm']=max(x['error_cm'] for x in contacts)
                r['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
                r['preservation'],unused=N.preserve_home(p,True)
                assert N.packages()==s['packages']
                r.update(result='CLIFF_RELIEF_CHECK_PASS_UNSAVED',route_sweeps=len(routes),mesh_changes=2,plant_changes=0,restore_required=True)
        else:
            assert not getattr(U,STATE,None);N.clean_world()
            for row in rows:
                assert N.sha(directory/(row['name']+'.fbx'))==row['fbx_sha256']
                assert target(row).static_mesh_component.static_mesh.get_path_name()==p['native_directory']+'/'+row['name']+'.'+row['name']
            if mode=='INSPECT':
                r['geometry']=N.verify_destination(p);r['canopy']=C.verify(N,C.recipe(),out)
                mapping=runpy.run_path(str(directory/'material-inspect.py'))['run'](N,target(rows[0]).static_mesh_component.get_material(0));N.write(out/'material-mapping-inspection.json',mapping)
                r['preservation'],before=N.preserve_home(p,True)
                V.C.equal(before,json.loads(gzip.decompress((directory.with_name('massing-v035')/'retained-world.json.gz').read_bytes())),'Canonical V35 world exact before preview')
                (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
                N.write(out/'packages-before.json',N.packages())
                r.update(result='CLIFF_RELIEF_INSPECTED',source_sha256=export['source_sha256'],plants=822)
            elif mode=='IMPORT':
                before=N.packages();world=observe();imported=[]
                for row in rows:
                    old=target(row).static_mesh_component.static_mesh;path=native_path(row)
                    assert not U.EditorAssetLibrary.does_asset_exist(path),'Fresh versioned import only'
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
                r['paired_exterior']=runpy.run_path(str(directory/'paired-native.py'))['verify'](N,[(row['name'],U.load_asset(native_path(row))) for row in rows],directory,export)
                after=N.packages();assert all(after.get(k)==v for k,v in before.items())
                added=sorted(set(after)-set(before));assert all(k.startswith(DEST.removeprefix('/Game/')+'/') for k in added)
                N.clean_world();V.C.equal(observe(),world,'Imports preserve full world')
                r.update(result='CLIFF_RELIEF_IMPORTED_UNBOUND',new_packages=added,geometry=imported)
            else:
                r['geometry']=[]
                for row in rows:
                    mesh=U.load_asset(native_path(row));assert mesh and U.EditorAssetLibrary.get_metadata_tag(mesh,'SeaplaneVR.SourceFbxSha256')==row['fbx_sha256']
                    r['geometry'].append(verify(mesh,row))
                before=observe();s=dict(pid=os.getpid(),before=before,packages=N.packages());setattr(U,STATE,s)
                N.write(out/'packages-before.json',s['packages']);(out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
                try:
                    with U.ScopedEditorTransaction('Preview connected limestone cage foundation'):
                        for row in rows:
                            c=target(row).static_mesh_component;overrides=list(c.get_editor_property('override_materials'))
                            c.set_static_mesh(U.load_asset(native_path(row)));c.set_editor_property('override_materials',overrides)
                    V.C.equal(normalize(observe()),before,'Only declared terrain mesh references changed; all822 plants remain exact')
                    r.update(result='CLIFF_RELIEF_PREVIEW_AWAITING_CHECK',mesh_changes=2,plant_changes=0,restore_required=True)
                finally:
                    s['after']=observe();(out/'world-preview.json.gz').write_bytes(gzip.compress(json.dumps(s['after']).encode()))
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
