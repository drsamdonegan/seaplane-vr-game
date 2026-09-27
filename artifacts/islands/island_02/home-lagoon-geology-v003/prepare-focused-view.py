from pathlib import Path
import json,shutil
H=Path(__file__).parent
views=json.loads((H/'views.json').read_text())
views['home_beach_wall']=dict(position_cm=[-1000,-16500,220],target_cm=[3200,-22000,1800])
views['home_beach_wall_close']=dict(position_cm=[1800,-20500,180],target_cm=[3000,-22500,1600])
(H/'views.json').write_text(json.dumps(views,indent=2))
request=json.loads((H/'render-request.json').read_text());request['arguments']['code']=request['arguments']['code'].replace("('home_right_entry')","('home_beach_wall')")
(H/'render-focused-request.json').write_text(json.dumps(request,indent=2))
for name in ['backing.py','backing-export.json','backing-geometry.npz','HomeLagoonBacking_03.fbx']:
    shutil.copyfile(H/name,H/(Path(name).stem+'-before-prune'+Path(name).suffix))
