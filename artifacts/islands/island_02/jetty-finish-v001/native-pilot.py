"""Serial native inspection and reversible jetty surface work in the current Journey."""
from pathlib import Path
import copy, gzip, json, os, runpy, traceback

H = Path(__file__).parent
P = H.with_name('leaf-shade-v001')
KEY = '_island02_jetty_finish1'
DEST = '/Game/SeaplaneVR/Islands/Island02/JettyFinish_V1Trial'

def main(N, mode, run_id):
    U = N.U
    V = N.module('make_navigation_scene')
    O = N.module('assign_production_cockpit')
    J = N.module('new_island_jetty_native')
    W = N.module('new_island_water_native')
    R = N.module('probe_production_water')
    ed = U.get_editor_subsystem(U.UnrealEditorSubsystem)
    level = U.get_editor_subsystem(U.LevelEditorSubsystem)
    sm = U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
    content = N.ROOT/'unreal/SeaplaneVR/Content'
    record = json.loads((P/'saved-manifest.json').read_text())
    observe = lambda: O.observe(U, V)
    s = getattr(U, KEY, None)
    if mode in ('MOTION_STATUS','MOTION_CANCEL'):
        assert s and s.get('motion',{}).get('run_id')==run_id
        if mode=='MOTION_CANCEL' and s['motion']['active']:s['motion']['finish']('Explicit cancellation')
        return json.dumps(s['motion']['record'])
    assert not s or not s.get('motion',{}).get('active'),'Camera review callback is active'
    out = Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
    out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    r = dict(result='FAIL', mode=mode, pid=os.getpid(), whole_goal_accepted=False)

    def physical():
        actors = J.owned_actors()
        assert len(actors) == 1
        a = actors[0]
        return dict(properties={k:R.encode(a.get_editor_property(k)) for k in J.properties(J.config())},
                    pose=J.pose_record(a,J.config()), contacts=J.contacts(ed.get_editor_world(),a))

    def compare_physical(actual,expected,label):
        # Same-session original/candidate probes proved these are the same default
        # physical material, before/after its lazy resolution. Preserve every other field.
        def canonical(value):
            value=copy.deepcopy(value)
            for row in value['contacts']:
                hit=row['hit']
                if hit['physical_material']=='/Engine/EngineMaterials/DefaultPhysicalMaterial.DefaultPhysicalMaterial':
                    hit['physical_material']=None
                    hit['serialized_hit_result']=hit['serialized_hit_result'].replace('PhysMaterial="/Script/PhysicsCore.PhysicalMaterial\'/Engine/EngineMaterials/DefaultPhysicalMaterial.DefaultPhysicalMaterial\'"','PhysMaterial=None')
            return value
        V.C.equal(canonical(actual),canonical(expected),label)

    def verify():
        assert s and s['pid'] == os.getpid()
        N.clean_world(False)
        V.C.equal(observe(),s['after'],'Declared jetty surface change only')
        assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap') == s.get('saved_map_sha',record['map_sha256'])
        assert N.sha(content/'SeaplaneVR/Maps/L_IslandJourney_V1_BuiltData.uasset') == record['built_data_sha256']
        assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()

    try:
        if mode == 'SAVE_IMPORT':
            assert s and not s['applied']
            V.C.equal(observe(),s['before'],'Pending import leaves world exact')
            r.update(runpy.run_path(str(H/'import.py'))['run'](N,s,mode,H,DEST))
            verify()
            N.write(out/'result.json',r)
            return json.dumps(r)
        if mode == 'INSPECT':
            N.clean_world()
            assert not s
            before = observe()
            V.C.equal(before,json.loads(gzip.decompress((P/'world-candidate.json.gz').read_bytes())),'Current LeafShade revision 02 world')
            for path,digest in record['new_packages'].items():
                assert N.sha(content/path) == digest
            s = dict(pid=os.getpid(),before=before,after=before,physical=physical(),
                     camera=ed.get_level_viewport_camera_info(),game=level.editor_get_game_view(),applied=False)
            setattr(U,KEY,s)
            verify()
            a = J.owned_actors()[0]
            facts = dict(actor=a.get_path_name(),physical=s['physical'],components={},materials={})
            for c in a.get_components_by_class(U.StaticMeshComponent):
                mesh = c.static_mesh
                sections = []
                for index in range(mesh.get_num_sections(0)):
                    data = U.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,0,index)
                    sections.append(dict(vertices=[N.xyz(v) for v in data[0]],indices=list(data[1]),
                                         normals=[N.xyz(v) for v in data[2]],uvs=[[v.x,v.y] for v in data[3]]))
                build = sm.get_lod_build_settings(mesh,0)
                facts['components'][c.get_path_name()] = dict(mesh=mesh.get_path_name(),sections=sections,
                    materials=[c.get_material(i).get_path_name() for i in range(c.get_num_materials())],
                    slots=[str(x.get_editor_property('material_slot_name')) for x in mesh.get_editor_property('static_materials')],
                    build={k:R.encode(build.get_editor_property(k)) for k in ['recompute_normals','recompute_tangents','use_full_precision_u_vs','generate_lightmap_u_vs']},
                    body={k:R.encode(mesh.get_editor_property('body_setup').get_editor_property(k)) for k in ['collision_trace_flag','double_sided_geometry']})
                for i in range(c.get_num_materials()):
                    m = c.get_material(i)
                    sig,graph = W.graph_proof(N,m)
                    facts['materials'][m.get_path_name()] = dict(signature=sig,graph=graph)
            N.write(H/'native-inspection.json',facts)
            (H/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode(),mtime=0))
            r.update(result='JETTY_FINISH1_CURRENT_STATE_INSPECTED',actor=facts['actor'],materials=len(facts['materials']),components=len(facts['components']))
        elif mode=='LOAD_SAVED':
            N.clean_world();assert not s
            proof=json.loads((H/'saved-candidate.json').read_text());world=observe()
            V.C.equal(world,json.loads(gzip.decompress((H/'world-candidate.json.gz').read_bytes())),'Saved JettyFinish world exact')
            facts=json.loads((H/'native-inspection.json').read_text())
            s=dict(pid=os.getpid(),before=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes())),
                after=world,physical=facts['physical'],camera=ed.get_level_viewport_camera_info(),
                game=level.editor_get_game_view(),applied=True,saved=True,saved_map_sha=proof['map_sha256'])
            setattr(U,KEY,s);verify()
            compare_physical(physical(),s['physical'],'Saved jetty contacts and pose equivalent')
            for path,digest in proof['new_packages'].items():assert N.sha(content/path)==digest
            for path,row in facts['materials'].items():assert W.graph_proof(N,U.load_asset(path))[0]==row['signature']
            r.update(proof,result='JETTY_FINISH1_FRESH_EDITOR_VERIFIED',pid=os.getpid(),save_pid=proof['pid'])
            N.write(H/'saved-manifest.json',r)
        else:
            verify()
            if mode == 'IMPORT':
                assert not s['applied']
                r.update(runpy.run_path(str(H/'import.py'))['run'](N,s,mode,H,DEST))
                V.C.equal(observe(),s['before'],'Unplaced normal-only import')
            elif mode=='CONTACT_COMPARE':
                assert s['applied'] and not s.get('saved')
                facts=json.loads((H/'native-inspection.json').read_text())
                a=J.owned_actors()[0];c=a.get_editor_property('floating_deck');candidate=c.static_mesh
                original=U.load_asset(facts['components'][c.get_path_name()]['mesh'])
                bodies={m.get_path_name():R.encode(m.get_editor_property('body_setup').get_editor_property('phys_material')) for m in [original,candidate]}
                assert len(set(json.dumps(v) for v in bodies.values()))==1
                try:
                    c.set_static_mesh(original)
                    V.C.equal(observe(),s['before'],'Contact comparison original world')
                    baseline=physical()
                finally:
                    c.set_static_mesh(candidate)
                verify();current=physical()
                V.C.equal(current,baseline,'Original and candidate physical contacts in same session')
                previous=copy.deepcopy(s['physical'])
                N.write(H/'contact-resolution-pending.json',dict(original_load=previous,original_now=baseline,candidate_now=current,body_overrides=bodies))
                normalized=copy.deepcopy(previous)
                for old,new in zip(normalized['contacts'],baseline['contacts']):
                    if old['hit']['physical_material'] is None:
                        assert new['hit']['physical_material']=='/Engine/EngineMaterials/DefaultPhysicalMaterial.DefaultPhysicalMaterial'
                        old['hit']['physical_material']=new['hit']['physical_material']
                        old['hit']['serialized_hit_result']=old['hit']['serialized_hit_result'].replace('PhysMaterial=None','PhysMaterial="/Script/PhysicsCore.PhysicalMaterial\'/Engine/EngineMaterials/DefaultPhysicalMaterial.DefaultPhysicalMaterial\'"')
                V.C.equal(normalized,baseline,'Only default physics-material resolution differs from initial load')
                N.write(H/'contact-resolution.json',dict(result='ORIGINAL_CANDIDATE_PHYSICS_EXACT',original_load=previous,original_now=baseline,candidate_now=current,body_overrides=bodies))
                s['physical']=baseline;facts['physical']=baseline;N.write(H/'native-inspection.json',facts)
                r.update(result='JETTY_FINISH1_CONTACT_RESOLUTION_VERIFIED',contacts=len(baseline['contacts']))
            elif mode=='MOTION_START':
                assert s['applied']
                return runpy.run_path(str(H/'motion.py'))['start'](N,s,out,run_id,observe)
            elif mode=='SAVE':
                assert s['applied'] and not s.get('saved')
                assert json.loads((H/'visual-review.json').read_text())['decision']=='retain'
                compare_physical(physical(),s['physical'],'Unchanged jetty physical controls')
                mapfile=content/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'
                backup=H/'JourneyBeforeJettyFinish.umap.rollback'
                if not backup.exists():backup.write_bytes(mapfile.read_bytes())
                assert N.sha(backup)==record['map_sha256']
                assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}<={N.MAP}
                # SetStaticMesh changes the live component without necessarily dirtying
                # its map in an unattended session. Explicitly mark the owned objects.
                a=J.owned_actors()[0];a.modify();a.get_editor_property('floating_deck').modify()
                assert {p.get_path_name() for p in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()}=={N.MAP}
                assert level.save_current_level();N.clean_world()
                source=json.loads((H/'source-manifest.json').read_text())
                proof=dict(result='JETTY_FINISH1_SAVED_REOPEN_REQUIRED',pid=os.getpid(),map=N.MAP,
                    map_sha256=N.sha(mapfile),prior_map_sha256=record['map_sha256'],
                    built_data_sha256=record['built_data_sha256'],source_sha256=source['source_sha256'],
                    source_file=source['source'],tree_source_sha256=record['tree_source_sha256'],actors=584,plants=1162,
                    new_packages={p.relative_to(content).as_posix():N.sha(p) for p in (content/'SeaplaneVR/Islands/Island02/JettyFinish_V1Trial').glob('*.uasset')},
                    scope='One FloatingDeck mesh binding with identical triangle geometry and UVs; source normal improvement only. Full goal remains active.')
                s.update(saved=True,saved_map_sha=proof['map_sha256']);verify()
                N.write(H/'saved-candidate.json',proof)
                (H/'world-candidate.json.gz').write_bytes(gzip.compress(json.dumps(observe()).encode(),mtime=0))
                r.update(proof)
            elif mode in ('APPLY','RESTORE'):
                assert not s.get('saved')
                inspection=json.loads((H/'native-inspection.json').read_text())
                a=J.owned_actors()[0];c=a.get_editor_property('floating_deck')
                original=inspection['components'][c.get_path_name()]['mesh']
                mesh=U.load_asset(DEST+'/SM_Island02_FloatingJetty') if mode=='APPLY' else U.load_asset(original)
                assert mesh and (mode!='APPLY' or json.loads((H/'import-proof.json').read_text())['result']=='JETTY_FINISH1_IMPORT_SAVED_VERIFIED')
                a.modify();c.modify();c.set_static_mesh(mesh)
                expected=copy.deepcopy(s['before'])
                if mode=='APPLY':
                    target=expected['actors'][a.get_path_name()]['components'][c.get_path_name()]
                    assert target['mesh']==original
                    target['mesh']=mesh.get_path_name()
                s.update(after=expected,applied=mode=='APPLY')
                verify()
                compare_physical(physical(),s['physical'],'Geometry-equivalent jetty contacts and motion properties')
                r.update(result='JETTY_FINISH1_SURFACE_SELECTED',candidate=s['applied'])
            elif mode.startswith('VIEW_'):
                p=json.loads((H.with_name('massing-v035')/'runtime-config.json').read_text())
                views=json.loads((N.ROOT/'scripts/game/new_island_art_views.json').read_text())['views']
                views.update(json.loads((H.with_name('cliff-cage-v063')/'native-config.json').read_text())['camera_overrides'])
                views.update(jetty_close=dict(position=[4,219,1.55],target=[0,220,.15]),
                    jetty_deck=dict(position=[.7,211,2.1],target=[0,222,.45]),
                    beach_detail=dict(position=[7,225,3.4],target=[-23,234,2.0]))
                name={'VIEW_JETTY':'jetty_close','VIEW_DECK':'jetty_deck','VIEW_BEACH':'beach_to_water','VIEW_SAND':'beach_detail'}[mode]
                p['review_cameras_local_m']=views
                r.update(N.capture_view(p,out,name))
                r['view_definition']=views[name]
            elif mode == 'CLOSE':
                assert s.get('saved') or not s['applied']
                N.clean_world()
                compare_physical(physical(),s['physical'],'Jetty contacts and properties preserved')
                ed.set_level_viewport_camera_info(*s['camera'])
                level.editor_set_game_view(s['game'])
                r.update(result='JETTY_FINISH1_INSPECTION_CLOSED')
                N.write(out/'result.json',r)
                U.SystemLibrary.execute_console_command(ed.get_editor_world(),'QUIT_EDITOR')
                return json.dumps(r)
            else:
                raise ValueError(mode)
        N.write(out/'result.json',r)
        return json.dumps(r)
    except Exception:
        r['error']=traceback.format_exc()
        N.write(out/'result.json',r)
        raise
