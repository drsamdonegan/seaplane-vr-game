from pathlib import Path
import json
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;P=H.with_name('water-filter-v001')
text=(P/'retain-evidence.py').read_text().replace('2026-09-19-crest-waves','2026-09-19-canopy-volume').replace('aaa27-','aaa28-').replace('new-island-crest-waves-2','new-island-canopy-volume-1').replace('runtime-crest-waves-review-1','runtime-canopy-volume-review-1').replace('CREST_WAVES','CANOPY_VOLUME')
(H/'retain-evidence.py').write_text(text)
review=json.loads((H/'visual-review.json').read_text());review['viewed'].append('aaa28-volume-refreshed-bowl-1/bowl_waterline.png');(H/'visual-review.json').write_text(json.dumps(review,indent=2)+'\n')
C=R/'gates/mcp/aaa28-canopy-volume-checkpoint';C.mkdir(exist_ok=False)
text=(R/'gates/mcp/aaa27-crest-waves-checkpoint/checkpoint-commit.py').read_text().replace('water-filter-v001','canopy-volume-v001').replace('2026-09-19-crest-waves','2026-09-19-canopy-volume').replace('WaterFilter_V1Trial','CanopyVolume_V1Trial').replace('CREST_WAVES','CANOPY_VOLUME')
(C/'checkpoint-commit.py').write_text(text)
