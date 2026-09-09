"""Summarize native original-versus-lighting-sector CSV captures."""
from pathlib import Path
import argparse,csv,hashlib,json,math,re,statistics
ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser();parser.add_argument('--run',required=True);args=parser.parse_args()
assert re.fullmatch(r'cliff-structure8-cost-(beach|close)-[0-9]+|(bake-fallback|lighting-sectors|cliff01-lm|ridge-lm|flat-lm|scan-lm|outer-(?:nav|rear-l)-lm|cove-lm(?:-v[0-9]+)?)-cost-(beach|aerial)-[0-9]+|(?:pier-distance|cliff-cleanup)-cost-(beach|pier)-[0-9]+',args.run),'Bounded cost receipt name'
receipt=json.loads((ROOT/'gates/mcp'/args.run/'result.json').read_text())
expected_result='CLIFF_STRUCTURE_COST_PASS' if args.run.startswith('cliff-structure8-') else 'CLIFF_CLEANUP_COST_PASS' if args.run.startswith('cliff-cleanup-') else 'PIER_DISTANCE_COST_PASS' if args.run.startswith('pier-distance-') else 'LIGHTING_FALLBACK_COST_PASS' if args.run.startswith('bake-fallback-') else 'LIGHTING_SECTORS_COST_PASS'
assert receipt['result']==expected_result and not receipt['restore_errors'] and len(receipt['stages'])==6
keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB'];profiles=[]
for stage in receipt['stages']:
    file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];rows=list(csv.reader(file.open(encoding='utf-8-sig',newline='')));meta=dict(zip(rows[-1][::2],rows[-1][1::2]));header=rows[-2]
    assert meta['[HasHeaderRowAtEnd]']=='1' and header[:len(rows[0])]==rows[0] and len(rows[1:-2])==240
    raw=rows[6:-7];assert len(raw)==230;stats={}
    for key in keys:
        assert header.count(key)==1;idx=header.index(key);values=[float(v[idx] or 0) for v in raw];assert all(math.isfinite(v) and v>=0 for v in values)
        stats[key]=dict(median=statistics.median(values),p95=sorted(values)[math.ceil(.95*len(values))-1],min=min(values),max=max(values))
    assert stats['GPUTime']['min']>0
    profiles.append(dict(**stage,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),metadata=meta,raw_frames=240,kept_frames=230,stats=stats))
pairs=[]
for i in [0,2,4]:
    pair={v['material']:v for v in profiles[i:i+2]};assert set(pair)=={'candidate','previous'}
    pairs.append({k:pair['candidate']['stats'][k]['median']-pair['previous']['stats'][k]['median'] for k in keys})
r=dict(scope=receipt['scope'],view=receipt['view'],profiles=profiles,candidate_minus_previous=pairs,candidate_gpu_medians_ms=[v['stats']['GPUTime']['median'] for v in profiles if v['material']=='candidate'])
out=ROOT/'gates/lightmap-allocation'/(args.run+'-performance.json');assert not out.exists();out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='profiles'},indent=2))
