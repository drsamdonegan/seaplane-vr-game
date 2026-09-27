"""Prepare review entry points offline; do not install a dispatcher or start tools."""
from pathlib import Path
import json,ast,hashlib
H=Path(__file__).parent;P=H.with_name('home-bank-ledges-v001');R=H.parents[3]
for name in ['blender-call.py','close-blender.py','native-batch.py','capture.py','launch-editor.ps1']:
 p=H/name;assert not p.exists();s=(P/name).read_text();s=s.replace('aaa223','aaa224').replace('BANK_LEDGES1_','CANOPY_COMPOSE2_')
 if p.suffix=='.py':ast.parse(s)
 p.write_text(s,encoding='utf-8')
views=json.loads((H/'views.json').read_text());views.update({
 'canopy_east':dict(position_cm=[32000,-19000,13000],target_cm=[18300,-32400,5000]),
 'canopy_south':dict(position_cm=[-2000,-62000,11500],target_cm=[10800,-46200,5000]),
 'canopy_west':dict(position_cm=[-39500,-4000,10500],target_cm=[-19500,-18700,3800]),
 'canopy_north':dict(position_cm=[26500,14000,10000],target_cm=[15500,900,4100])})
(H/'views.json').write_text(json.dumps(views,indent=2))
before=dict(previous_goal_turn='PROGRESS: H223 native bank ledges saved and committed1c84acdab; packaged delivery pending',map_sha256=hashlib.sha256((R/'unreal/SeaplaneVR/Content/SeaplaneVR/Maps/L_IslandJourney_V1.umap').read_bytes()).hexdigest(),world_sha256=hashlib.sha256((H/'world-baseline.json.gz').read_bytes()).hexdigest(),scope='Reference-led whole-home woodland composition; no flight tests',native_owner='Aircraft repair prototype: Blender26380 observed, no environment native calls',current_proposal='canopy-proposal02',status='OFFLINE_PREPARED_NOT_APPLIED')
(H/'before.json').write_text(json.dumps(before,indent=2));print(before)
