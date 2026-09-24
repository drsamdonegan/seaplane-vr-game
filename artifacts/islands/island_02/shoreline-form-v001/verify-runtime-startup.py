"""Verify the normal initial player/aircraft/ramp state in the completed diagnostic run."""
from pathlib import Path
import json,re,sys
R=Path('C:/Users/User/Desktop/seaplane-vr-game');run=R/'gates/journey-package'/sys.argv[1]
result=json.loads((run/'result.json').read_text(encoding='utf-8-sig'));assert result['result']=='PACKAGED_CAMERA_CAPTURE_PASS' and result['exit_code']==0
text=(run/'game.log').read_text(errors='replace')
gangway=re.search(r'GANGWAY_STATE state=(\d+) progress_deg=([-\d.]+) reason=([^\r\n]*)',text)
record=dict(result='FAIL',one_possessed_explorer_and_aircraft='one_possessed_explorer=true one_independent_aircraft=true' in text,initial_gangway_board=bool(gangway and gangway[1]=='0'),stale_berth_binding_fault='Pinned hinge and bidirectional aircraft binding required' in text,initial_gangway_log=gangway[0] if gangway else None,scope='Native initial packaged state, before separate diagnostic camera review. No focus/input/boarding/flight/headset acceptance.')
if record['one_possessed_explorer_and_aircraft'] and record['initial_gangway_board'] and not record['stale_berth_binding_fault']:record['result']='PASS'
(run/'startup-contract.json').write_text(json.dumps(record,indent=2));assert record['result']=='PASS';print(json.dumps(record))
