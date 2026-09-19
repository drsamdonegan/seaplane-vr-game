from pathlib import Path
import json,hashlib
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;C=R/'unreal/SeaplaneVR/Content'
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=[]
for name in ('pilot-A01','guarded-40mm/pilot-A01','four-lod/pilot-A01','direct-near/pilot-A01'):
 p=H/name;r=json.loads((p/'native-import.json').read_text());path=r['mesh'].split('.')[0].replace('/Game/','')+'.uasset';file=C/path;assert json.loads((p/'native-verification.json').read_text())['result']=='TRANSITION_SOURCE_NATIVE_PASS';rows.append(dict(folder=name,mesh=r['mesh'],file=file.relative_to(R).as_posix(),sha256=sha(file),import_receipt_sha256=sha(p/'native-import.json')))
result=dict(result='FOUR_UNASSIGNED_PILOTS_SAVED',rows=rows,production_retained=False,map_sha256=sha(C/'SeaplaneVR/Maps/L_IslandJourney_V1.umap'));(H/'saved-pilots.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(result=result['result'],assets=len(rows),map_sha256=result['map_sha256'])))
