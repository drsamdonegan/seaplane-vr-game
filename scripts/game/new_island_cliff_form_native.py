"""Isolated V27 import and reversible terrain-only native comparison. No save mode."""
from pathlib import Path
import gc,gzip,json,os,re,traceback

ROOT=Path(__file__).resolve().parents[2]
EXPECTED_MAP='77b3bdf87843677445d481ddfaec8e445bdd762433f454182ee4e8437c1b9386'
STATE='_island02_cliff_form_trial'


def main(N,mode,run_id):
    assert mode in ('INSPECT','IMPORT','APPLY','RESTORE','RECOVERY_AUDIT') and re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    p=json.loads((ROOT/'scripts/game/new_island_massing_v27.json').read_text())
    old=json.loads((ROOT/'scripts/game/new_island_massing_v25.json').read_text())
    map_file=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    record=dict(mode=mode,pid=os.getpid(),result='FAIL',script_sha256=N.sha(Path(__file__)))
    def observe():return N.module('assign_production_cockpit').observe(U,N.module('make_navigation_scene'))
    def restore(state,check_preview=True):
        assert N.sha(map_file)==EXPECTED_MAP and N.packages()==state['packages']
        if check_preview:N.module('make_navigation_scene').C.equal(observe(),state['after'],'Owned cliff preview before reload')
        # Never retain UPackage wrappers across LoadMap: FPyReferenceCollector
        # otherwise holds the old map alive and UE aborts with a world GC leak.
        dirty=[x.get_path_name() for x in list(U.EditorLoadingAndSavingUtils.get_dirty_content_packages())+list(U.EditorLoadingAndSavingUtils.get_dirty_map_packages())]
        assert all(x==N.MAP for x in dirty),'Unowned dirty package: do not discard'
        gc.collect()
        assert U.EditorLoadingAndSavingUtils.load_map(str(map_file))
        N.clean_world();after=observe();N.module('make_navigation_scene').C.equal(after,state['before'],'Restored exact retained world')
        assert N.sha(map_file)==EXPECTED_MAP and N.packages()==state['packages']
        N.write(out/'restore.json',dict(result='EXACT_WORLD_RESTORED',map_sha256=EXPECTED_MAP,package_count=len(state['packages'])))
        setattr(U,STATE,None)
    try:
        assert N.sha(map_file)==EXPECTED_MAP
        if mode=='RECOVERY_AUDIT':
            N.clean_world();prior=out.parent/'aaa03-cliff-form-apply-1'
            before=json.loads(gzip.decompress((prior/'world-before.json.gz').read_bytes()))
            N.module('make_navigation_scene').C.equal(observe(),before,'Fresh saved world after rejected cliff trial')
            assert N.packages()==json.loads((prior/'packages-before.json').read_text())
            record['geometry']=N.verify_destination(old)
            record['collision']=N.check_collision(N.clean_world(),old,out)
            record['jetty']=N.module('new_island_jetty_native').verify_optional(N.clean_world(),out)
            C=N.module('new_island_canopy_placement');record['canopy']=C.verify(N,C.recipe(),out)
            record['preservation'],after=N.preserve_home(old,True)
            record.update(result='CLIFF_FORM_RECOVERY_AUDIT_PASS',map_sha256=EXPECTED_MAP,exact_world=True)
        elif mode=='RESTORE':
            state=getattr(U,STATE,None);assert state and state['pid']==os.getpid()
            restore(state);record.update(result='CLIFF_FORM_RESTORED',map_sha256=EXPECTED_MAP)
        else:
            assert not getattr(U,STATE,None),'Finish the existing owned comparison first'
            world=N.clean_world();N.verify_destination(old);N.preserve_home(old,True)
            directory,manifest=N.source(p);audit=json.loads((directory/'cliff-form-audit.json').read_text())
            assert audit['result']=='CLIFF_FORM_SOURCE_AUDIT_PASS' and audit['source_sha256']==manifest['source_sha256']
            assert audit['plant_count']==822 and audit['maximum_shared_gap_m']==0
            if mode=='INSPECT':
                record.update(result='CLIFF_FORM_INSPECTED',candidate_source=manifest['source_sha256'],map_sha256=EXPECTED_MAP)
            elif mode=='IMPORT':
                before=N.packages();record.update(N.import_meshes(p,out,False));after=N.packages()
                assert all(after.get(k)==v for k,v in before.items())
                assert all(k.startswith('SeaplaneVR/Islands/Island02/Massing_V27/') for k in set(after)-set(before))
                N.clean_world();assert N.sha(map_file)==EXPECTED_MAP
                record['new_packages']=sorted(set(after)-set(before))
            else:
                meshes={}
                for row in manifest['meshes']:
                    mesh=U.load_asset(p['native_directory']+'/'+row['name']);assert mesh
                    N.verify_mesh(mesh,row,directory);meshes[row['name']]=mesh
                actors=[a for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if old['actor_tag'] in [str(t) for t in a.tags]]
                assert len(actors)==18
                state=dict(pid=os.getpid(),before=observe(),packages=N.packages(),out=str(out))
                N.write(out/'packages-before.json',state['packages'])
                (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(state['before']).encode()))
                setattr(U,STATE,state)
                try:
                    with U.ScopedEditorTransaction('Preview V27 destination cliff forms'):
                        for a in actors:
                            c=a.static_mesh_component;materials=list(c.get_materials());slots=[str(s.material_slot_name) for s in c.static_mesh.get_editor_property('static_materials')]
                            replacement=meshes[c.static_mesh.get_name()]
                            assert slots==[str(s.material_slot_name) for s in replacement.get_editor_property('static_materials')]
                            c.set_static_mesh(replacement)
                            for i,material in enumerate(materials):c.set_material(i,material)
                            a.set_editor_property('tags',[U.Name('island_02'),U.Name(p['actor_tag'])])
                    N.write(out/'geometry.json',N.verify_destination(p))
                    record['collision']=N.check_collision(world,p,out)
                    record['jetty']=N.module('new_island_jetty_native').verify_optional(world,out)
                    # Verify the unchanged v18 instances against their exact source;
                    # ray traces run against the actual candidate terrain in this world.
                    C=N.module('new_island_canopy_placement');record['retained_canopy']=C.verify(N,C.recipe(),out)
                    record['preservation'],after=N.preserve_home(p,True)
                    assert N.packages()==state['packages'] and N.sha(map_file)==EXPECTED_MAP
                    state['after']=after;(out/'world-preview.json.gz').write_bytes(gzip.compress(json.dumps(after).encode()))
                    record.update(result='CLIFF_FORM_APPLIED_UNSAVED',changed_actors=18,restore_required=True)
                except Exception:
                    # A separate RESTORE call releases this frame's world/actor
                    # references before loading the map, including on failed checks.
                    state['after']=observe();record['restore_required']=True;raise
        N.write(out/'result.json',record)
        return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();N.write(out/'result.json',record);raise
