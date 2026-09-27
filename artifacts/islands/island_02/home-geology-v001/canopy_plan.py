"""Deterministic forest composition using existing rooted production trees."""
from pathlib import Path
import json,gzip,math
H=Path(__file__).parent
def field(x,y):
    return (.48*math.sin(x/29+y/43)+.32*math.sin(x/61-y/23+1.4)+.20*math.sin(x/13+y/19+3.1))
def main():
    world=json.loads(gzip.decompress((H/'world-before.json.gz').read_bytes()))
    inspected=json.loads((H/'canopy-inspection.json').read_text());groups=[];roots=[]
    for row in inspected:
        c=world['actors'][row['actor']]['components'][row['component']]
        assert row['custom_floats']==0 and not row['custom_data']
        roots.extend(c['instance_local_transforms'])
    # Asymmetric openings follow existing ground contacts, not an evenly spaced grid.
    anchors=[]
    for x,y,rx,ry in [(208,-222,18,11),(-183,-348,12,19),(88,-390,22,13),(-135,-49,13,17),(193,-87,16,10),(32,-282,14,12)]:
        p=min(roots,key=lambda p:(p[0]/100-x)**2+(p[1]/100-y)**2)
        anchors.append(dict(x=p[0]/100,y=p[1]/100,z=p[2]/100,rx=rx,ry=ry))
    removed=[];scale_min=9;scale_max=0
    for row in inspected:
        old=world['actors'][row['actor']]['components'][row['component']]['instance_local_transforms'];new=[];ids=[]
        for i,p in enumerate(old):
            x,y,z=[a/100 for a in p[:3]];f=field(x,y);j=.5+.5*math.sin(x*1.739+y*2.177+z*.369)
            opening=max(math.exp(-(((x-a['x'])/a['rx'])**2+((y-a['y'])/a['ry'])**2)) for a in anchors)
            opening*=.87+.13*math.sin(x/4.7+y/5.3)
            if opening>.43 and j<min(.96,opening*1.65):
                removed.append(dict(source=row['label'],index=i,transform=p,opening=opening));continue
            rim='_rim_' in row['label'];height=(.92+.25*f+.23*(j-.5))*(.82 if rim else 1)
            height*=1-.25*opening
            # Broad shelter patches retain mature trees; exposed bands are lower.
            crown=1.025+.12*f+.08*(j-.5);crown*=1-.22*opening
            q=list(p);q[7]*=crown;q[8]*=crown;q[9]*=height
            # Retain surveyed root elevations; bright patches in the close view
            # were identified as terrain, not the root material.
            new.append(q);ids.append(i);scale_min=min(scale_min,height);scale_max=max(scale_max,height)
        groups.append(dict(label=row['label'],actor=row['actor'],component=row['component'],before=old,after=new,retained_source_indices=ids))
    result=dict(result='ROOT_PRESERVING_CANOPY_COMPOSITION',groups=groups,openings=anchors,removed=removed,height_factor_range=[scale_min,scale_max],trees_before=len(roots),trees_after=sum(len(g['after']) for g in groups))
    target=H/'canopy-plan.json'
    if target.exists():(H/'canopy-plan-previous.json').write_bytes(target.read_bytes())
    target.write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k not in ('groups','removed')})
if __name__=='__main__':main()
