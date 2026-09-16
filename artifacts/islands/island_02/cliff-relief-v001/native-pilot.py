"""Serial native diagnosis of V35 cliff geometry versus material shading."""
from pathlib import Path
import gc,gzip,json,os,re,traceback
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game');HERE=Path(__file__).parent
STATE='_island02_cliff_relief_diagnostic'

def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def unzip(p):return json.loads(gzip.decompress(Path(p).read_bytes()))

def main(N,mode,run_id):
    if mode.startswith('CANDIDATE_'):
        import runpy
        return runpy.run_path(str(HERE/'candidate-native.py'))['main'](N,mode.removeprefix('CANDIDATE_'),run_id)
    assert mode in ('INSPECT','NEUTRAL','RESTORE','VIEW_INNER','VIEW_FLANK','VIEW_WIDE')
    assert re.fullmatch('[a-z0-9-]{1,70}',run_id)
    U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    (out/'executed-helper.py').write_bytes(Path(__file__).read_bytes())
    source=HERE.with_name('massing-v035');p=read(source/'runtime-config.json')
    expected=read(source/'retention.json');mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    def observe():return O.observe(U,V)
    def targets():
        result=[]
        for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
            if p['actor_tag'] not in [str(t) for t in a.tags]:continue
            c=a.static_mesh_component
            for i,slot in enumerate(c.static_mesh.get_editor_property('static_materials')):
                if str(slot.material_slot_name)=='Island02_rock':
                    result.append(dict(actor=a.get_path_name(),component=c.get_path_name(),slot=i,material=c.get_material(i).get_path_name(),mesh=c.static_mesh.get_path_name()))
        assert len(result)==17
        return result
    r=dict(result='FAIL',mode=mode,pid=os.getpid())
    try:
        assert N.sha(mapfile)==expected['map_sha256']
        if mode.startswith('VIEW_'):
            N.clean_world(False)
            views=read(ROOT/'scripts/game/new_island_art_views.json')['views'];views.update(read(HERE.with_name('shoreline-cove-v001')/'native-config.json')['camera_overrides'])
            name={'VIEW_INNER':'inner_wall','VIEW_FLANK':'shore_flank','VIEW_WIDE':'whole_lagoon'}[mode]
            p['review_cameras_local_m']=views;r.update(N.capture_view(p,out,name));r['view_definition']=views[name]
            r['neutral']=bool(getattr(U,STATE,None))
        elif mode=='INSPECT':
            N.clean_world();assert not getattr(U,STATE,None)
            assert N.packages()==read(source/'retained-packages.json')
            V.C.equal(observe(),unzip(source/'retained-world.json.gz'),'Retained V35 scene before diagnosis')
            rows=targets();neutral=U.load_asset('/Engine/BasicShapes/BasicShapeMaterial')
            assert isinstance(neutral,U.Material)
            r.update(result='V35_RELIEF_BASELINE_INSPECTED',targets=rows,neutral_material=neutral.get_path_name(),selection=[a.get_path_name() for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_selected_level_actors()])
            N.write(HERE/'native-inspection.json',r)
        elif mode=='NEUTRAL':
            N.clean_world();assert not getattr(U,STATE,None)
            inspection=read(HERE/'native-inspection.json');rows=targets();assert rows==inspection['targets']
            s=dict(before=observe(),packages=N.packages(),pid=os.getpid(),rows=rows);setattr(U,STATE,s)
            neutral=U.load_asset(inspection['neutral_material']);assert neutral
            with U.ScopedEditorTransaction('Inspect cliff geometry under neutral material'):
                for row in rows:
                    c=U.load_object(None,row['component']);c.modify();c.set_material(row['slot'],neutral)
            after=observe();normalized=json.loads(json.dumps(after))
            for row in rows:
                actual=normalized['actors'][row['actor']]['components'][row['component']]
                old=s['before']['actors'][row['actor']]['components'][row['component']]
                for key in ('materials','override_materials'):
                    assert actual[key][row['slot']]==neutral.get_path_name()
                    actual[key]=list(actual[key]);actual[key][row['slot']]=old[key][row['slot']]
            V.C.equal(normalized,s['before'],'Only17 rock material slots changed')
            assert N.packages()==s['packages'];s['after']=after;r.update(result='NEUTRAL17_ROCK_SLOTS_PREVIEW',restore_required=True)
        else:
            s=getattr(U,STATE,None);assert s and s['pid']==os.getpid()
            assert N.packages()==s['packages'];V.C.equal(observe(),s['after'],'Owned neutral preview')
            assert set(O.dirty_package_names(U))<={N.MAP}
            gc.collect();assert U.EditorLoadingAndSavingUtils.load_map(str(mapfile));N.clean_world()
            V.C.equal(observe(),s['before'],'Neutral preview fully restored');assert N.packages()==s['packages']
            setattr(U,STATE,None);r.update(result='NEUTRAL_DIAGNOSTIC_EXACTLY_RESTORED',map_sha256=expected['map_sha256'])
        N.write(out/'result.json',r);return json.dumps(r)
    except Exception:
        r.update(error=traceback.format_exc(),restore_required=bool(getattr(U,STATE,None)));N.write(out/'result.json',r);raise
