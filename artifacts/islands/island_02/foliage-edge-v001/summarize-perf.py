"""Read the completed engine CSV frames, retaining maxima and raw-file hashes."""
from pathlib import Path
import csv,json,hashlib,statistics,math,sys
H=Path(__file__).parent
run=sys.argv[1];out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run
r=json.loads((out/'result.json').read_text())
assert r['result']=='FOLIAGE_EDGE_TIMING_RESTORED',r['result']
phases=[]
for phase in r['phases']:
    p=Path(phase['csv']);rows=list(csv.reader(p.open(newline='')))
    header=rows[-2];assert header[:len(rows[0])]==rows[0]
    frames=rows[1:-2];assert len(frames)==600
    metrics={}
    for key in ['GPUTime','FrameTime','RHI/DrawCalls','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPUMem/LocalUsedMB']:
        i=header.index(key);values=sorted(float(row[i]) for row in frames)
        metrics[key]=dict(median=statistics.median(values),p95=values[math.ceil(.95*len(values))-1],maximum=max(values))
    phases.append(dict(phase=phase['bake'],frames=600,csv=str(p),csv_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metrics=metrics))
record=dict(result='FOLIAGE_EDGE_ABAB_SUMMARIZED',scope=r['scope'],phases=phases)
(H/'performance-summary.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps([dict(phase=p['phase'],**p['metrics']['GPUTime']) for p in phases]))
