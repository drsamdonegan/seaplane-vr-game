"""Prepare reversible native review, archiving only owned trial packages afterwards."""
from pathlib import Path
import json,subprocess,numpy as np
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;OLD=H.with_name('cliff-relief-v010');C=R/'gates/mcp/aaa03-cliff-relief-native-11';D=Path('D:/SeaplaneVR-Authoring/new-island/aaa03-cliff-relief-native-11')
assert not C.exists() and not D.exists();D.mkdir()
subprocess.run(['powershell','-NoProfile','-Command',f"New-Item -ItemType Junction -Path '{C}' -Target '{D}' | Out-Null"],check=True)
for name in ('candidate-native.py','runtime-native.py','cost-motion-runner.py','analyze-cost.py'):
    t=(OLD/name).read_text().replace('relief10','relief11').replace('relief_v10','relief_v11').replace('V10','V11')
    if name=='candidate-native.py':
        t=t.replace("'VIEW_WIDE','VIEW_DETAIL')","'VIEW_WIDE','VIEW_DETAIL','VIEW_JOIN')").replace("'VIEW_DETAIL':'relief_detail'","'VIEW_DETAIL':'relief_detail','VIEW_JOIN':'shared_join'")
    (H/name).write_text(t)
q=json.loads((OLD/'native-config.json').read_text());q['native_directory']='/Game/SeaplaneVR/Islands/Island02/CliffRelief_V11'
d=np.load(H/'SM_Island02_Sector_04.npz');ids=np.arange(144*232+3,144*232+132);v=d['blender_vertices_m'];i=ids[np.argmin(abs(v[ids,2]-20))];target=v[i].astype(float)*[1,-1,1]
direction=target[:2]-[0,161.16];direction/=np.linalg.norm(direction);pos=target.copy();pos[:2]-=direction*15;pos[2]-=1
q['camera_overrides']['shared_join']=dict(position=pos.tolist(),target=target.tolist())
(H/'native-config.json').write_text(json.dumps(q,indent=2)+'\n')
for name in ('invoke.py','launch.ps1','capture-motion.ps1'):
    t=(C.with_name('aaa03-cliff-relief-native-10')/name).read_text().replace('aaa03-cliff-relief-native-10','aaa03-cliff-relief-native-11').replace('RELIEF10','RELIEF11').replace("previousGoalTurn='ca469354'","previousGoalTurn='4c55e728'")
    (C/name).write_text(t)
print(json.dumps(dict(controller=str(C),join_camera=q['camera_overrides']['shared_join'])))
