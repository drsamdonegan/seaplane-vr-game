"""Adapt the reviewed integration workflow to the saved remeshed source."""
from pathlib import Path
import json,subprocess
H=Path(__file__).parent
for name in ['native-pilot.py','candidate-native.py','water-native.py','dump-native.py','verify-native.py','verify-colors.py','launch-owned.ps1']:
 p=H/name;t=p.read_text(encoding='utf-8-sig')
 t=t.replace('aaa126-beach-apron-native-1','aaa129-beach-remesh-native-1').replace('aaa126-beach-apron-native-','aaa129-beach-remesh-native-').replace('aaa125-beach-integration-native-1','aaa126-beach-apron-native-1')
 t=t.replace('BeachApron','BeachRemesh').replace('_island02_beach_apron1','_island02_beach_remesh1').replace('aaa126-candidate-dump-1','aaa129-candidate-dump-1').replace('aaa126-color-dump-1','aaa129-color-dump-1')
 t=t.replace("H/'native-expectations.npz'","H.with_name('beach-remesh-v001')/'native-expectations.npz'").replace("H/'expected-colors.npz'","H.with_name('beach-remesh-v001')/'expected-colors.npz'")
 p.write_text(t,encoding='utf-8')
p=H/'baseline.json';d=json.loads(p.read_text());d['parent']=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip();p.write_text(json.dumps(d,indent=2)+'\n')
p=H/'verify-preservation.py';t=p.read_text().replace("'aaa127-beach-continuity-checkpoint/head-verified.json'","'aaa127-beach-continuity-checkpoint/head-verified.json','aaa128-beach-remesh-checkpoint/head-verified.json'");p.write_text(t)
p=H/'prepare-atlas.py';t=p.read_text();t=t.replace('H=Path(__file__).parent;P=H;','H=Path(__file__).parent;P=H.with_name(\'beach-remesh-v001\');')
t=t.replace("review=read(P/'proposal-review.json')","review=read(P/'assembly-review.json')")
t=t.replace("tri=d['vertices'][f[p['affected_faces']]]","tri=p['vertices'][p['faces'][p['affected_faces']]]")
t=t.replace("for vertices in (d['vertices'],p['vertices']):","for vertices,face_array in ((d['vertices'],d['faces']),(p['vertices'],p['faces'])):")
t=t.replace('t=vertices[f]*','t=vertices[face_array]*')
t=t.replace("delta=p['vertices'][:,2]-d['vertices'][:,2]","patch=np.load(P/'patch-proposal.npz');delta=patch['vertices'][:,2]-patch['original_vertices'][:,2]")
t=t.replace('T_BeachApron01_Bathymetry','T_BeachRemesh01_Bathymetry').replace('BROAD_BANK_ATLAS_PREPARED','REMESH_ATLAS_PREPARED')
p.write_text(t)
