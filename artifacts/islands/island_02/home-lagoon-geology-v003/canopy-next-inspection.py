"""Read-only continuation evidence from the saved world; no runtime edits."""
from pathlib import Path
import gzip,json,math
H=Path(__file__).parent;world=json.loads(gzip.decompress((H/'world-after.json.gz').read_bytes()))
previous=json.loads((H.with_name('home-geology-v002')/'foliage-inspection.json').read_text())
composition=json.loads((H.with_name('home-geology-v001')/'canopy-plan.json').read_text())
saved_composition=json.loads(gzip.decompress((H.with_name('home-geology-v001')/'world-after.json.gz').read_bytes()))
view=json.loads((H/'views.json').read_text())['small_aerial']['position_cm'];rows=[]
for g in composition['groups']:
    a=world['actors'][g['actor']];c=a['components'][g['component']]
    assert c['instance_local_transforms']==saved_composition['actors'][g['actor']]['components'][g['component']]['instance_local_transforms']
    # Current groups use identity actor/component placement, with roots in instances.
    tr=c['world_transform'];assert tr[:3]==[0.,0.,0.] and tr[3:7]==[0.,0.,0.,1.] and tr[7:]==[1.,1.,1.],tr
    d=[math.dist(t[:3],view) for t in c['instance_local_transforms']]
    p=next(x for x in previous if x['actor']==g['actor'])
    rows.append(dict(label=a['label'],actor=g['actor'],component=g['component'],mesh=c['mesh'],instances=len(d),distance_range_cm=[min(d),max(d)],historically_inspected_end_cull_cm=p['end'],historically_inspected_lod_screens=p['lod_screens']))
report=dict(result='SAVED_HOME_CANOPY_CONTINUATION_INVENTORY',groups=rows,trees=sum(r['instances'] for r in rows),scope='Current transforms verified against H198 composition. Cull and LOD values are historical H199 inspection and require fresh native confirmation before editing.',next='Inspect lowest tree LOD contents and fresh cull settings, then author a useful distant wooded silhouette. Do not blindly extend detailed trees or enable unreviewed LODs.')
(H/'canopy-next-inspection.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('Current rooted canopy:',report['trees'],'trees;',len(rows),'groups; distance range',min(r['distance_range_cm'][0] for r in rows),max(r['distance_range_cm'][1] for r in rows))
