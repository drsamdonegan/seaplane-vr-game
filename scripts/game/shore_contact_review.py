"""Read the current shore profile and material before changing its transition."""
from pathlib import Path
import json,os
import unreal as U

def main(B,run_id):
    S,N,O,F,A=B.S,B.N,B.O,B.F,B.A
    root=Path(__file__).resolve().parents[2]
    out=Path('D:/SeaplaneVR-Authoring/environment-gates/native')/run_id
    S.require(not out.exists(),'Fresh shore inspection');out.mkdir()
    base=out.parent/'shorecontact2-current-audit-1'
    S.require(A.packages()==S.read(base/'result.json')['packages'],'Current saved content')
    level=U.get_editor_subsystem(U.LevelEditorSubsystem)
    S.require(not level.is_in_play_in_editor() and not O.dirty_package_names(U),'Clean editor scene')
    before=O.observe(U,N);F.world_file(out/'world-before.json.gz',before)
    cp=S.read(root/'scripts/game/cosy_beach.json')['component'];component=U.load_object(None,cp)
    material=component.get_material(0);parent=material.get_editor_property('parent')
    p=dict(component=cp,targets=[dict(component=cp)],input_material=material.get_path_name(),parent=parent.get_path_name())
    graph=F.module('_shore_contact_graph','build_water_wavelets_finish.py').inspect(p,S,F)
    actors=list(U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors())
    support=U.load_object(None,N.world(U).get_path_name()+':PersistentLevel.StaticMeshActor_149')
    S.require(support is not None,'Current beach query owner')
    ignored=[a for a in actors if a!=support];P=F.module('_shore_profile_hit','probe_journey_spawn.py');rows=[]
    for x in [1500,2500,3600,4800]:
        for y in range(-19000,-16399,100):
            h=P.hit_record(U,U.SystemLibrary.line_trace_single_by_profile(N.world(U),U.Vector(x,y,700),U.Vector(x,y,-1500),U.Name('Pawn'),True,ignored,U.DrawDebugTrace.NONE,False))
            h.pop('serialized_hit_result',None);rows.append(dict(x=x,y=y,hit=h))
    after=O.observe(U,N);S.compare_world(before,after,N.C)
    S.require(A.packages()==S.read(base/'result.json')['packages'] and not O.dirty_package_names(U),'Read-only inspection')
    F.world_file(out/'world-after.json.gz',after)
    r=dict(result='SHORE_CONTACT_INSPECT_PASS',pid=os.getpid(),graph=graph,profile=rows,packages=A.packages(),scope='Native query beach profile and current bound material; unchanged world')
    F.write(out/'result.json',r)
    return json.dumps(dict(result=r['result'],receipt=str(out/'result.json')))
