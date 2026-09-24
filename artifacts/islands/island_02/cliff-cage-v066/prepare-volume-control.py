"""Prepare a controlled remesher experiment; this does not author Blender data."""
from pathlib import Path
import json
H=Path(__file__).parent
C=Path('C:/Users/User/Desktop/seaplane-vr-game/gates/mcp/aaa03-cliff-cage-source-43')
q=json.loads((H/'fine-config.json').read_text())
q.update(preserve_volume=False,purpose='Isolate volume-preservation reprojection: same0.175m voxel/adaptivity0.25 as failed fine baseline, disable preserve_volume only.')
(H/'unprojected-config.json').write_text(json.dumps(q,indent=2)+'\n')
s=(H/'fine-exterior.py').read_text().replace('fine-','unprojected-').replace('FINE_CONTINUOUS66','UNPROJECTED_CONTINUOUS66')
(H/'unprojected-exterior.py').write_text(s)
for filename in ['check-exterior.py','preview-fine.py']:
    s=(H/filename).read_text().replace("['continuous','scanned','fine','fine-scanned']","['continuous','scanned','fine','fine-scanned','unprojected','unprojected-scanned']")
    (H/filename).write_text(s)
for name,code in {
    'unprojected66':f"import runpy\nresult=runpy.run_path({str(H/'unprojected-exterior.py')!r})['run']()",
    'check66-unprojected':f"import runpy\nresult=runpy.run_path({str(H/'check-exterior.py')!r})['run']('unprojected')",
    'preview66-unprojected':f"import runpy\nresult=runpy.run_path({str(H/'preview-fine.py')!r})['run']('unprojected')",
}.items():
    p=C/(name+'-input.json');assert not p.exists()
    p.write_text(json.dumps(dict(tool='execute_blender_code',arguments=dict(code=code)),indent=2)+'\n')
state=Path('C:/Users/User/Desktop/seaplane-vr-game/docs/goals/GAME-STATE.md')
s=state.read_text(encoding='utf-8')
a=s.index('66continuous-clay baseline');b=s.index('No native29/import/export',a)
s=s[:a]+'''66coarse continuous/scanned andfine continuous/scanned clays all12actuallyviewed.
Coarse0.35m loses sharp ledges;fine0.175m/adaptivity0.25 shows faceting/spikes.
Finebaseline geometry FAIL14764crossings/2sourceprecisionfailures/2nativecollapses;
fine-scanned FAIL15068crossings/same2degenerates. Both closed/wound,792/822sameXY
potentialroots supported;805wouldneedZchange,max0.201542m. No plantsactuallymoved.
Mostfinefaults predate scanned shaping. Controlled nexttest disablespreserve_volume
only,retains0.175m/adaptivity0.25. source43/unprojected66-input.json prepared;
callserially,checkbaselinegeometry before judging more scanfield changes.
''' +s[b:]
state.write_text(s,encoding='utf-8')
