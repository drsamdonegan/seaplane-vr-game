"""Connect exposed-rock openings to headlands instead of isolated round clearings."""
from pathlib import Path
import json
H=Path(__file__).parent;p=H/'composition02.json';assert not p.exists()
c=json.loads((H/'composition.json').read_text());c['proposal_stem']='canopy-proposal02'
polygons={
 'eastern ridge':[[108,-333],[132,-294],[181,-289],[238,-317],[276,-334],[247,-361],[204,-353],[169,-372],[139,-355]],
 'southern high spur':[[67,-427],[98,-415],[128,-434],[147,-464],[135,-512],[100,-501],[86,-475],[56,-452]],
 'western shoulder':[[-247,-174],[-211,-153],[-178,-169],[-148,-194],[-177,-221],[-220,-237],[-232,-206]],
 'north eastern crown':[[104,49],[153,69],[193,27],[214,-25],[179,-42],[146,-10],[127,18]]
}
for o in c['openings']:
 if o['name'] in polygons:o['polygon_world_xy_m']=polygons[o['name']]
c['intent']='Unequal headland-connected rocky breaks and feathered scrub transitions. Retain dense sheltered woodland and exact roots; reject isolated regular clearing holes. Native art review remains required.'
p.write_text(json.dumps(c,indent=2))
(H/'offline-review01.json').write_text(json.dumps(dict(reviewed=['canopy-survey.png','composition-plan.png'],finding='First thinning plan shows overly isolated round clearings. Connect rocky breaks to coastal crowns and use unequal elongated extents.',proposal01_source_authored=False,proposal01_native_applied=False,next='composition02.json / canopy-proposal02'),indent=2))
