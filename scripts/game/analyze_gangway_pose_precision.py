"""Read-only diagnosis of the retained third client attempt; never promotes its failed gate."""
import hashlib
import json
import math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'unreal/SeaplaneVR/Saved/Automation/JourneyClientGangway/journey-gangway-p2-20260906-c3/result.json'
ENGINE=Path('C:/Program Files/Epic Games/UE_5.8/Engine/Source/Runtime/Core/Public/Math/Quat.h')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    data=json.loads(SOURCE.read_text(encoding='utf-8'))
    assert data['result']=='FAIL' and data['pid']==23784
    # Recorder order: render, query scene/native, vehicle scene/native, repeated
    # for the step. Read the actual native bodies; do not substitute scene poses.
    row=next(r for r in data['events'] if r.get('gangway_state')==5 and 'six_scene_four_native_poses' in r)
    poses=row['six_scene_four_native_poses'];assert len(poses)==10
    results=[]
    for label,scene_id,body_id in [('CrossarmQuery',1,2),('CrossarmVehicle',3,4),('BoardingStepQuery',6,7),('BoardingStepVehicle',8,9)]:
        scene,body=poses[scene_id],poses[body_id]
        a,b=scene['rotation_xyzw'],body['rotation_xyzw']
        dot=sum(x*y for x,y in zip(a,b))
        raw=math.acos(max(-1,min(1,2*dot*dot-1)))
        na,nb=math.sqrt(sum(x*x for x in a)),math.sqrt(sum(x*x for x in b))
        an,bn=[x/na for x in a],[x/nb for x in b]
        if sum(x*y for x,y in zip(an,bn))<0: bn=[-x for x in bn]
        # Stable small-angle expression; the engine's dot/acos loses this detail.
        error=4*math.asin(min(1,math.sqrt(sum((x-y)**2 for x,y in zip(an,bn)))/2))
        position=math.dist(scene['location_cm'],body['location_cm'])
        assert raw>1e-4 and error<1e-7 and position==0
        results.append({'component':label,'scene_quaternion':a,'native_quaternion':b,
            'native_quaternion_norm':nb,'position_error_cm':position,'current_AngularDistance_rad':raw,
            'normalized_rotation_error_rad':error,'existing_tolerance_rad':1e-4})
    output={'result':'RETAINED_POSES_SHOW_NORMALIZATION_PRECISION_DEFECT','whole_game_acceptance':False,
        'source_sha256':sha(SOURCE),'engine_quat_header_sha256':sha(ENGINE),'engine_formula':'acos(2*dot(q,r)^2-1)',
        'event':row['event'],'game_frame':row['game_frame'],'components':results,
        'limits':'Retained failure sample, not an extra client attempt or a runtime repair. The failed campaign remains parked3/3.',
        'next_pass':'Normalize already finite/rigid accepted quaternions before angular comparison; retain the original1e-4rad/0.02cm tolerances. Add a meaningful float-to-double pose regression before next-pass native verification.'}
    destination=ROOT/'gates/p2-gangway-clearance/pose-precision-analysis.json'
    assert not destination.exists()
    destination.write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(output))
if __name__=='__main__': main()
