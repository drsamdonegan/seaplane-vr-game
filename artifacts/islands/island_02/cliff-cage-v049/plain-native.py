"""Temporary component-only plain-material comparison, with exact restoration."""
from pathlib import Path
import json,gzip,os
STATE='_island02_cage49_plain'

def main(N,mode,run_id):
    assert mode in ('ON','OFF');U=N.U;H=Path(__file__).parent
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    V=N.module('make_navigation_scene')
    def observe():return N.module('assign_production_cockpit').observe(U,V)
    actors=U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors()
    targets=[a.static_mesh_component for a in actors if isinstance(a,U.StaticMeshActor) and a.get_actor_label() in ('Island02_SM_Island02_Sector_04','Island02_SM_Island02_Sector_05')]
    assert len(targets)==2
    owned=getattr(U,'_island02_cliff_cage_v49',None)
    mapfile=N.ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
    assert N.sha(mapfile)==json.loads((H/'native-config.json').read_text())['expected_map_sha256']
    if mode=='ON':
        assert not getattr(U,STATE,None);N.clean_world(not bool(owned))
        material=U.load_asset('/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial');assert isinstance(material,U.MaterialInterface)
        before=observe();s=dict(pid=os.getpid(),before=before,packages=N.packages(),reload_after=not bool(owned),originals={c.get_path_name():list(c.get_editor_property('override_materials')) for c in targets})
        N.write(out/'inspection.json',dict(material=material.get_path_name(),components=list(s['originals']),original_overrides={k:[x.get_path_name() if x else None for x in a] for k,a in s['originals'].items()}))
        setattr(U,STATE,s)
        try:
            for c in targets:c.set_editor_property('override_materials',[material]*c.get_num_materials())
        finally:s['after']=observe()
        normalized=json.loads(json.dumps(s['after']));paths=set(s['originals'])
        for actorpath,a in normalized['actors'].items():
            for cp,c in a['components'].items():
                if cp in paths:
                    for key in ('materials','override_materials'):c[key]=before['actors'][actorpath]['components'][cp][key]
        V.C.equal(normalized,before,'Only two temporary material arrays change')
        assert N.packages()==s['packages'];r=dict(result='PLAIN_TWO_COMPONENTS_READY',pid=os.getpid(),material=material.get_path_name(),restore_required=True)
        (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    else:
        s=getattr(U,STATE,None);assert s and s['pid']==os.getpid();V.C.equal(observe(),s['after'],'Exact owned plain preview')
        assert N.packages()==s['packages']
        for c in targets:c.set_editor_property('override_materials',s['originals'][c.get_path_name()])
        if s['reload_after']:assert U.EditorLoadingAndSavingUtils.load_map(str(mapfile));N.clean_world()
        V.C.equal(observe(),s['before'],'Exact original materials/world restored')
        if owned:V.C.equal(observe(),owned['after'],'Exact candidate state after plain preview')
        assert N.packages()==s['packages'];setattr(U,STATE,None)
        r=dict(result='PLAIN_EXACT_WORLD_RESTORED',pid=os.getpid(),restore_required=bool(owned))
    N.write(out/'result.json',r);return json.dumps(r)
