"""Summarize fixed240-frame native crown visibility comparisons."""
from pathlib import Path
import argparse,csv,hashlib,json,math,re,statistics
ROOT=Path(__file__).resolve().parents[2]
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
parser=argparse.ArgumentParser();parser.add_argument('--run',default='broadleaf-cost-1');args=parser.parse_args()
assert re.fullmatch('(broadleaf-cost|crown-policy-cost)-[0-9]+',args.run)
receipt=json.loads((ROOT/'gates/mcp'/args.run/'result.json').read_text())
assert receipt['result']=='BROADLEAF_COST_PASS' and not receipt['restore_errors'] and not receipt['dirty_after']
assert receipt['restored_camera']==receipt['original_camera'] and len(receipt['stages'])==6
profiles=[]
keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']
for stage in receipt['stages']:
    file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file']
    rows=list(csv.reader(file.open(encoding='utf-8-sig',newline='')));meta=dict(zip(rows[-1][::2],rows[-1][1::2]));header=rows[-2]
    assert meta['[HasHeaderRowAtEnd]']=='1' and header[:len(rows[0])]==rows[0] and len(rows[1:-2])==240
    raw=rows[6:-7];assert len(raw)==230
    stats={}
    for key in keys:
        assert header.count(key)==1;idx=header.index(key);values=[float(v[idx] or 0) for v in raw]
        assert all(math.isfinite(v) and v>=0 for v in values)
        stats[key]=dict(median=statistics.median(values),p95=sorted(values)[math.ceil(.95*len(values))-1],min=min(values),max=max(values))
    assert stats['GPUTime']['min']>0
    profiles.append(dict(**stage,sha256=sha(file),metadata=meta,raw_frames=240,kept_frames=230,stats=stats))
pairs=[]
for i in [0,2,4]:
    pair={v['visibility']:v for v in profiles[i:i+2]};assert set(pair)=={'enabled','disabled'}
    pairs.append({k:pair['enabled']['stats'][k]['median']-pair['disabled']['stats'][k]['median'] for k in keys})
result=dict(scope=receipt['cost_scope'],runtime='RTX3070/D3D11/SM5 monoscopic WindowsEditor, screen percentage100; no stereo/native90 acceptance.',profiles=profiles,enabled_minus_disabled=pairs,enabled_gpu_medians_ms=[v['stats']['GPUTime']['median'] for v in profiles if v['visibility']=='enabled'])
out=ROOT/('gates/crown-distance/performance.json' if args.run.startswith('crown-policy') else 'gates/forest-native/performance.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='profiles'},indent=2))
