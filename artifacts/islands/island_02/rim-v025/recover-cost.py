"""Inspect and restore the declared30 pose controls after native decomposition roundoff."""
from pathlib import Path
import gzip,json,os

def main(N,mode,run_id):
    U=N.U;V=N.module('make_navigation_scene');O=N.module('assign_production_cockpit')
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id;out.mkdir(exist_ok=False)
    trial=getattr(U,'_island02_rim_v24_trial',None);cost=getattr(U,'_island02_rim_v25_cost',None)
    assert trial and trial['pid']==os.getpid() and cost and not cost['active'] and cost['receipt']['result']=='FAIL'
    assert not getattr(U,'_island02_rim_v25_motion',{}).get('active') and N.packages()==trial['packages']
    before=O.observe(U,V);expected=trial['after'];normal=json.loads(json.dumps(before));differences=[]
    for key,a in normal['actors'].items():
        for path,c in a['components'].items():
            old=expected['actors'][key]['components'][path]
            if c.get('instance_transforms_sha256')!=old.get('instance_transforms_sha256'):
                V.C.equal(c['instance_local_transforms'],old['instance_local_transforms'],'Existing1e-6 numeric pose contract')
                differences.append(dict(component=path,maximum_numeric_error=max(abs(x-y) for row,prior in zip(c['instance_local_transforms'],old['instance_local_transforms']) for x,y in zip(row,prior))))
                c['instance_transforms_sha256']=old['instance_transforms_sha256']
    V.C.equal(normal,expected,'No change beyond verified native pose rounding')
    (out/'world-before.json.gz').write_bytes(gzip.compress(json.dumps(before).encode()))
    result=dict(result='COST_NATIVE_ROUNDING_INSPECTED',pid=os.getpid(),differences=differences,packages_unchanged=True)
    if mode=='RECOVER':
        previous=json.loads((out.parent/'aaa03-rim-v25-cost-recovery-inspect-1/result.json').read_text());assert previous['pid']==os.getpid() and previous['differences']==differences
        directory=N.ROOT/'artifacts/islands/island_02/rim-v024'
        p=json.loads((N.ROOT/'artifacts/islands/island_02/massing-v029/runtime-config.json').read_text());plants=json.loads((directory/'plant-manifest.json').read_text())
        C=N.module('new_island_canopy_placement');F=N.module('place_foliage_rollout');changes={r['id'] for r in plants['changes']};count=0
        for a in C.actors(N):
            name=a.get_actor_label().removeprefix('Island02_Canopy_');c=F.live_hism(a)
            for i,row in enumerate([r for r in plants['placements'] if r['prototype']==name]):
                if row['id'] in changes:assert c.update_instance_transform(i,C.transform(N,p,row),True,True,True);count+=1
        assert count==30
        V.C.equal(O.observe(U,V),expected,'Exact original qualified preview, including all transform digests, restored')
        assert N.packages()==trial['packages'];result.update(result='COST_EXACT_CANDIDATE_RECOVERED',restored_declared_poses=count)
        (out/'world-after.json.gz').write_bytes(gzip.compress(json.dumps(O.observe(U,V)).encode()))
    else:
        assert mode=='INSPECT'
    N.write(out/'result.json',result);return json.dumps(result)
