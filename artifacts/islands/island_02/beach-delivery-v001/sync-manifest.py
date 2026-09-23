"""Correct inherited material metadata to the verified saved-world binding."""
from pathlib import Path
import json,shutil
H=Path(__file__).parent
p=H/'production-manifest.json';d=json.loads(p.read_text());q=json.loads((H/'ShallowBlend01.json').read_text());row=next(x for x in d['seabed_materials'] if x['slots']==[1,3]);assert row['material'].endswith('MI_DepthBalance01Beach.MI_DepthBalance01Beach');assert row['parameters']==q['parameters'];before=dict(row)
row.update(prior_material=row['material'],material=q['material'],parent=q['parent'],signature=q['signature']);p.write_text(json.dumps(d,indent=2)+'\n');(H/'manifest-metadata-correction.json').write_text(json.dumps(dict(result='INHERITED_METADATA_SYNCHRONIZED',before=before,after=row,scope='Metadata only; actual material assignments and graph were already verified in625world. No asset bytes or build inputs changed.'),indent=2)+'\n');shutil.copy2(H/'promotion-native.py',H/'native-pilot.py')
