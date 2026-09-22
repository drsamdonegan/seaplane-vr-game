"""Read-only confirmation that the art build retains the delivered rival."""
from pathlib import Path
import json,re,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;run=R/'gates/journey-package/runtime-terrain-distance-review-1';text=(run/'game.log').read_text(errors='replace');match=re.search(r'RIVAL_READY parts=(\d+) airborne=true\s+patrol_center=([^\r\n]+)',text);assert match and int(match[1])>0,'Delivered aerial rival missing at packaged startup';assert 'JOURNEY_BOOT_REFUSED' not in text and 'one_possessed_explorer=true one_independent_aircraft=true' in text
base=json.loads((H/'baseline.json').read_text(encoding='utf-8-sig'));rows=[x for x in base['external_files'] if '/Combat/' in x['path'] or x['path'].startswith('unreal/SeaplaneVR/Source/')]
for row in rows:
 with (R/row['path']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256'],row['path']
r=dict(result='ART_PACKAGE_COMBAT_STARTUP_PASS',rival_parts=int(match[1]),rival_ready_log=match[0],combat_and_journey_files_exact=len(rows),scope='Current delivered source/assets retained, player startup contract present and airborne rival initializes its visual parts. Does not claim firing, AI encounter or physical controls tested in this art pass.');(run/'combat-startup.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
