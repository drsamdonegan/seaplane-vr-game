"""Parse Epic's exact HISM batch logs; do not confuse section instances with unique plants."""
from pathlib import Path
from collections import defaultdict,Counter
import re,json,hashlib
H=Path(__file__).parent
def read(p):return json.loads(p.read_text())
families=read(H.with_name('near-leaf-family-v001')/'family-inputs.json');mature={r['mesh']:r['name'] for r in families}
for name,row in read(H.with_name('near-leaf-family-v001')/'prepared.json').items():mature[row['after']['path']]=name
home={r['mesh'] for r in read(H.with_name('home-render-cost-v001')/'native-inventory.json')['groups']['canopy']}
pattern=re.compile(r'\[(\d+)\]LogStaticMesh: Display: lod:(\d+)/(\d+)\s+section:(\d+)/(\d+)\s+runs:\s*(\d+)\s+inst:\s*(\d+)\s+tris:\s*(\d+)\s+cast shadow:(\d+)\s+cull:(.*?)\s+shadow:(\d+)\s+(\S+)\s+(.+)$')
summaries=[]
for file in sorted([*H.glob('aaa189-baseline-*.log'),*H.glob('aaa189-pilot-*.log')]):
    record=read(file.with_suffix('.json'));raw=file.read_bytes();assert hashlib.sha256(raw).hexdigest()==record['sha256'];rows=[]
    for line in raw.decode('utf-8-sig').splitlines():
        if 'LogStaticMesh: Display: lod:' not in line:continue
        m=pattern.search(line);assert m,line
        frame,lod,lods,section,sections,runs,instances,triangles,casts,cull,shadow,mesh,material=m.groups()
        row=dict(frame=int(frame),lod=int(lod),lods=int(lods),section=int(section),sections=int(sections),runs=int(runs),instances=int(instances),triangles=int(triangles),casts_shadow=bool(int(casts)),cull=cull.strip(),shadow_frustum=bool(int(shadow)),mesh=mesh,material=material)
        assert row['instances']>0 and row['triangles']%row['instances']==0
        row['triangles_per_instance']=row['triangles']//row['instances'];row['role']='home_mature' if mesh in mature else ('home_small' if mesh in home else 'other');rows.append(row)
    assert len(rows)==record['draw_rows'] and rows
    # The prefix is GFrameCounter % 1000 (game thread), not the captured render
    # frame. It can advance while worker threads emit this one render-frame log.
    assert raw.count(record['marker'].encode())==1
    groups={};materials=Counter()
    for row in rows:
        key=f"{row['role']}:lod{row['lod']}:shadow{int(row['shadow_frustum'])}"
        group=groups.setdefault(key,dict(batch_rows=0,section_instance_sum=0,submitted_triangles=0));group['batch_rows']+=1;group['section_instance_sum']+=row['instances'];group['submitted_triangles']+=row['triangles']
        if row['role']=='home_mature':materials[(row['lod'],row['shadow_frustum'],row['triangles_per_instance'])]+=row['triangles']
    summary=dict(view=record['view'],selection=record['selection'],camera=record['camera'],source=file.name,log_game_frame_counters_mod1000=sorted({r['frame'] for r in rows}),rows=len(rows),groups=groups,mature_meshes=sorted({mature[r['mesh']] for r in rows if r['role']=='home_mature'}),mature_section_geometry=[dict(lod=k[0],shadow_frustum=k[1],triangles_per_instance=k[2],submitted_triangles=v) for k,v in sorted(materials.items())])
    (H/(file.stem+'-rows.json')).write_text(json.dumps(rows,indent=2)+'\n');summaries.append(summary)
    print(record['selection'],record['view'], 'mature_LODs',sorted({r['lod'] for r in rows if r['role']=='home_mature'}),'mature_tris',sum(r['triangles'] for r in rows if r['role']=='home_mature'))
scope='Epic HISM mesh-gather batch counts per captured render frame, including repeated sections and shadow frusta. Not unique visible plants, rasterized triangles, additive GPU time, or a complete continuous approach.'
(H/'draw-summary.json').write_text(json.dumps(dict(result='NATIVE_FOLIAGE_DRAW_FRAMES_PARSED',scope=scope,frames=summaries),indent=2)+'\n')
