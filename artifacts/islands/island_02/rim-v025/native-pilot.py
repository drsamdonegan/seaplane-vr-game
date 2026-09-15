"""Qualify the complete V24 geometry/plant and GroundFeatherV2 combination."""
from pathlib import Path
import gzip,json,os,runpy,traceback
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
FOLDER=Path(__file__).parent
STATE='_island02_rim_v25_boundary'
OLD_MI='/Game/SeaplaneVR/Islands/Island02/Surface_V7/MI_Island02_RockyRidge.MI_Island02_RockyRidge'
NEW_MI='/Game/SeaplaneVR/Islands/Island02/GroundFeather_V2/MI_RockyRidge.MI_RockyRidge'
CHECK='aaa03-rim-v25-geometry-check-1'

def main(N,mode,run_id):
    U=N.U;V=N.module('make_navigation_scene');W=N.module('new_island_water_native')
    rim_path=FOLDER.parent/'rim-v024/native-pilot.py'
    assert N.sha(rim_path)=='f274a31f8b466ef014c30d5a165349e8a1d5eb90cafe1a9a401c3af3bf009f53'
    rim=runpy.run_path(str(rim_path));out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
    if mode.startswith('RECOVERY_'):
        return runpy.run_path(str(FOLDER/'recover-cost.py'))['main'](N,mode.removeprefix('RECOVERY_'),run_id)
    if mode.startswith('MOTION_') or mode.startswith('COST_'):
        return runpy.run_path(str(FOLDER/('motion.py' if mode.startswith('MOTION_') else 'cost-verified-controls.py')))['main'](N,mode,run_id)
    if mode in ('APPLY','CHECK','VIEW_CLOSE','VIEW_DETAIL','VIEW_AERIAL','RESTORE'):
        result=rim['main'](N,mode,run_id)
        if mode=='RESTORE':setattr(U,STATE,None)
        return result
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    result=dict(result='FAIL',mode=mode,pid=os.getpid(),helper_sha256=N.sha(Path(__file__)))
    if mode=='INSPECT':
        result.update(json.loads(rim['main'](N,mode,run_id)))
    else:
        out.mkdir(exist_ok=False)
    try:
        assert N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==rim['EXPECTED_MAP']
        if mode=='INSPECT':
            old=U.load_asset(OLD_MI);new=U.load_asset(NEW_MI);assert old and new
            old_sig,old_graph=W.graph_proof(N,old.get_editor_property('parent'))
            new_sig,new_graph=W.graph_proof(N,new.get_editor_property('parent'))
            assert old_sig=='599ff29f88fc9afc8b8e2c735f953a0fa9a2bb16e5db5f66636536bbeb8d0e72'
            assert new_sig=='880971b60a3e8a7eb63d1996b82ed10b13aa35a743219507ff7d6d89fb9d7838'
            proof=json.loads((out.parent/'aaa03-boundary2-prepare-1/result.json').read_text())
            for path,digest in proof['packages'].items():
                assert N.sha(ROOT/'unreal/SeaplaneVR/Content'/path)==digest
            source=FOLDER.parent/'ground-feather-v002/manifest.json';m=json.loads(source.read_text())
            assert N.sha(Path(m['source']))==m['source_sha256'] and N.sha(source.parent/'GroundBoundaryDistance.png')==m['texture_sha256']
            rows=[]
            for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
                if a.get_actor_label().startswith('Island02_SM_Island02_') and isinstance(a,U.StaticMeshActor):
                    c=a.static_mesh_component
                    if c.get_material(2)==old:rows.append(dict(component=c.get_path_name(),previous=OLD_MI,candidate=NEW_MI))
            assert len(rows)==17
            state=dict(pid=os.getpid(),bindings=rows,source_sha256=m['source_sha256'],material_signature=new_sig,bound=False)
            setattr(U,STATE,state);N.write(out/'ground-bindings.json',rows);N.write(out/'candidate-graph.json',new_graph)
            result.update(result='RIM_BOUNDARY_INSPECTED',boundary=state)
        elif mode=='BIND':
            state=getattr(U,STATE,None);trial=getattr(U,rim['STATE'],None)
            assert state and trial and state['pid']==trial['pid']==os.getpid() and not state['bound']
            assert N.packages()==trial['packages'];V.C.equal(observe(),trial['after'],'Owned geometry before boundary binding')
            checked=json.loads((out.parent/CHECK/'result.json').read_text())
            assert checked['pid']==os.getpid() and checked['result']=='RIM_APPLIED_UNSAVED'
            state['geometry_after']=trial['after'];candidate=U.load_asset(NEW_MI)
            try:
                with U.ScopedEditorTransaction('Qualify complete outer shoulder revision'):
                    for row in state['bindings']:
                        c=U.load_object(None,row['component']);assert c.get_material(2).get_path_name()==row['previous'];c.set_material(2,candidate)
            finally:
                trial['after']=observe()
            normalized=json.loads(json.dumps(trial['after']).replace(NEW_MI,OLD_MI))
            V.C.equal(normalized,state['geometry_after'],'Only17 inspected ground bindings change')
            assert N.packages()==trial['packages'];state['bound']=True
            (out/'world-qualified-preview.json.gz').write_bytes(gzip.compress(json.dumps(trial['after']).encode()))
            result.update(result='RIM_BOUNDARY_COMBINED_CHECK_PASS',mesh_changes=2,plant_translations=30,ground_bindings=17,restore_required=True,boundary_source_sha256=state['source_sha256'])
        else:
            raise ValueError(mode)
        N.write(out/'result.json',result);return json.dumps(result)
    except Exception:
        result['error']=traceback.format_exc();N.write(out/'result.json',result);raise
