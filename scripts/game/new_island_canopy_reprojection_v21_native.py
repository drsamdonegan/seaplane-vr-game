"""Bounded V15-to-V21 native plant translations, preserving existing HISM actors."""
from pathlib import Path
import json,math,os,re,traceback

ROOT=Path(__file__).resolve().parents[2]
BASE=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
INSPECTION=BASE/'aaa03-arch-v21-canopy-inspect-1/result.json'
BASE_MAP_SHA='803531868cfd8edf058d24811136f703c320d380e3f6bf3149c73ccf47f71124'

def groups(N,C,F):
    result={}
    for actor in C.actors(N):
        component=F.live_hism(actor);name=actor.get_actor_label().removeprefix('Island02_Canopy_')
        assert name not in result
        result[name]=(actor,component)
    return result

def snapshot(N,group):
    result={}
    for name,(actor,c) in group.items():
        result[name]=dict(actor=actor.get_path_name(),component=c.get_path_name(),tags=[str(t) for t in actor.tags],
            actor_pose=N.pose(actor.get_actor_transform()),mesh=c.static_mesh.get_path_name(),
            materials=[c.get_material(i).get_path_name() if c.get_material(i) else None for i in range(c.get_num_materials())],
            poses=[N.pose(c.get_instance_transform(i,True)) for i in range(c.get_instance_count())])
    return result

def main(N,mode,run_id):
    assert mode in ('INSPECT','APPLY','RESTORATION_AUDIT','ROLLBACK') and re.fullmatch(r'[a-z0-9-]{1,70}',run_id)
    out=BASE/run_id;out.mkdir(parents=True,exist_ok=False)
    record=dict(result='FAIL',mode='CANOPY_REPROJECT_'+mode,pid=os.getpid(),script_sha256=N.sha(Path(__file__)))
    C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout');U=N.U
    old=json.loads((ROOT/'scripts/game/new_island_canopy_v9.json').read_text())
    new=json.loads((ROOT/'scripts/game/new_island_canopy_v11.json').read_text())
    changed=[];restoration=[]
    try:
        before_terrain,before=C.source(N,old);terrain,source=C.source(N,new)
        assert terrain['revision']==21 and before_terrain['revision']==15
        assert old['prototypes']==new['prototypes'] and old['runtime']==new['runtime'] and old['materials']==new['materials'] and old['actor_tag']==new['actor_tag']
        assert before['count']==source['count']==822 and before['counts']==source['counts']
        for a,b in zip(before['placements'],source['placements']):
            assert all(a[k]==b[k] for k in ('id','prototype','yaw_deg','scale'))
        N.clean_world(mode=='INSPECT');live=groups(N,C,F)
        if mode=='ROLLBACK':
            mapfile=ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap'
            assert N.sha(mapfile)==BASE_MAP_SHA
            checked=json.loads((BASE/'aaa03-arch-v21-check-1/result.json').read_text())
            assert checked['result']=='MASSING_CHECK_PASS' and checked['pid']==os.getpid()
            N.verify_destination(terrain);N.preserve_home(terrain,True)
            assert not U.EditorLoadingAndSavingUtils.get_dirty_content_packages()
            dirty=[q.get_path_name() for q in U.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
            assert set(dirty)=={N.MAP}
            N.write(out/'discarded-groups.json',snapshot(N,live))
            assert U.EditorLoadingAndSavingUtils.load_map(N.MAP),'Saved V15 map reload failed'
            N.clean_world();N.verify_destination(before_terrain)
            record.update(result='REJECTED_V21_RESTORED_V15',map_sha256=N.sha(mapfile),
                verification=C.verify(N,old,out),preservation=N.preserve_home(before_terrain,True)[0],
                scope='Discarded only inspected unsaved island candidate by reloading unchanged saved V15 map; imported V21 assets retained as unassigned trial evidence')
            assert record['map_sha256']==BASE_MAP_SHA
            N.write(out/'result.json',record);return json.dumps(record)
        if mode=='INSPECT':
            assert out/'result.json'==INSPECTION
            assert N.sha(ROOT/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap')==BASE_MAP_SHA
            N.verify_destination(before_terrain)
            record.update(result='CANOPY_REPROJECT_INSPECT_PASS',verification=C.verify(N,old,out),groups=snapshot(N,live),
                previous_source_sha256=before['source_sha256'],candidate_source_sha256=source['source_sha256'],map_sha256=BASE_MAP_SHA)
        else:
            inspected=json.loads(INSPECTION.read_text())
            assert inspected['result']=='CANOPY_REPROJECT_INSPECT_PASS' and inspected['pid']==os.getpid()
            assert inspected['previous_source_sha256']==before['source_sha256'] and inspected['candidate_source_sha256']==source['source_sha256']
            current_groups=snapshot(N,live)
            if mode=='RESTORATION_AUDIT':
                N.write(out/'current-groups.json',current_groups)
                errors={k:0.0 for k in ('location_cm','quaternion_xyzw','scale')}
                for name,group in current_groups.items():
                    previous=inspected['groups'][name]
                    assert {k:v for k,v in group.items() if k!='poses'}=={k:v for k,v in previous.items() if k!='poses'}
                    assert len(group['poses'])==len(previous['poses'])
                    for a,b in zip(group['poses'],previous['poses']):
                        for key in errors:errors[key]=max(errors[key],max(abs(x-y) for x,y in zip(a[key],b[key])))
                record.update(result='CANOPY_RESTORATION_OBSERVED',maximum_roundtrip_errors=errors,scope='Read-only comparison of all822 poses and exact actor/component/mesh/material metadata with pre-change inspection')
                N.write(out/'result.json',record);return json.dumps(record)
            # Native transform restoration renormalizes quaternion/scale at ~1e-15.
            # Keep locations and all metadata exact; allow only double-roundoff in
            # these dimensionless fields. The full source verifier stays unchanged.
            assert set(current_groups)==set(inspected['groups'])
            for name,group in current_groups.items():
                previous=inspected['groups'][name]
                assert {k:v for k,v in group.items() if k!='poses'}=={k:v for k,v in previous.items() if k!='poses'}
                assert len(group['poses'])==len(previous['poses'])
                for a,b in zip(group['poses'],previous['poses']):
                    assert a['location_cm']==b['location_cm'],'Native plants moved after inspection'
                    assert all(abs(x-y)<1e-12 for key in ('quaternion_xyzw','scale') for x,y in zip(a[key],b[key])),'Native rotation/scale changed after inspection'
            N.verify_destination(terrain);N.preserve_home(terrain,True)
            assert C.CONFIG=='new_island_canopy_v11.json'
            with U.ScopedEditorTransaction('Island02 trees follow reshaped arch'):
                for name,(actor,c) in live.items():
                    previous=[r for r in before['placements'] if r['prototype']==name]
                    current=[r for r in source['placements'] if r['prototype']==name]
                    if all(a['location_m']==b['location_m'] for a,b in zip(previous,current)):continue
                    original=[c.get_instance_transform(i,True) for i in range(c.get_instance_count())]
                    restoration.append((c,original))
                    poses=[C.transform(N,terrain,row) for row in current]
                    if not c.batch_update_instances_transforms(0,poses,True,True,True):raise RuntimeError('Native HISM update/bounds refresh failed')
                    c.modify();actor.modify()
                    changed.append(dict(prototype=name,instances=len(poses),translated=sum(a['location_m']!=b['location_m'] for a,b in zip(previous,current))))
            # HISM rebuild completes on subsequent editor ticks. Check exact transforms
            # now; the unmodified full root/bounds/spatial verifier runs in the next
            # serial MASSING_CHECK, before any save (same pattern as canopy pilot).
            after=snapshot(N,live)
            for name,(_,c) in live.items():
                assert {k:v for k,v in after[name].items() if k!='poses'}=={k:v for k,v in inspected['groups'][name].items() if k!='poses'}
                current=[r for r in source['placements'] if r['prototype']==name]
                assert c.get_instance_count()==len(current)
                for i,row in enumerate(current):
                    wanted=C.transform(N,terrain,row);actual=c.get_instance_transform(i,True)
                    assert math.dist(N.xyz(wanted.translation),N.xyz(actual.translation))<1e-5
                    assert math.dist(N.xyz(wanted.scale3d),N.xyz(actual.scale3d))<1e-5
                    q1=wanted.rotation;q2=actual.rotation
                    assert abs(abs(q1.x*q2.x+q1.y*q2.y+q1.z*q2.z+q1.w*q2.w)-1)<1e-5
            N.write(out/'groups-after.json',after)
            record.update(result='CANOPY_REPROJECTED_UNSAVED',changed_groups=changed,verification='822 transforms read back; full root/bounds/spatial verification pending separate MASSING_CHECK after editor ticks',
                preservation=N.preserve_home(terrain,True)[0],scope='Existing actors/meshes/materials retained. HISM transforms updated and rebuild requested; separate CHECK and actual view review required before explicit map save.')
        N.write(out/'result.json',record);return json.dumps(record)
    except Exception:
        record['error']=traceback.format_exc();record['restoration_errors']=[]
        for c,poses in reversed(restoration):
            try:
                if not c.batch_update_instances_transforms(0,poses,True,True,True):raise RuntimeError('Restoration update failed')
            except Exception:record['restoration_errors'].append(traceback.format_exc())
        record['changed_groups']=changed;N.write(out/'result.json',record);raise
