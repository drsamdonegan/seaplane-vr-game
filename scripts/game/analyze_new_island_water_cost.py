"""Summarize completed, restorative reflection-shader A/B samples; never assert VR acceptance."""
from pathlib import Path
import argparse,csv,hashlib,json,math,statistics

ROOT=Path(__file__).resolve().parents[2]

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--run',required=True);args=parser.parse_args()
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/args.run
    receipt=json.loads((out/'result.json').read_text())
    assert receipt['mode'] in ('WATER_REFLECTION_SHADER_COST','WATER_LOCAL_OPTICS_COST')
    assert receipt['result']=='BEACH_DETAIL_COST_PASS' and not receipt['restore_errors'] and len(receipt['stages'])==6
    keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']
    profiles=[]
    for stage in receipt['stages']:
        file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file']
        rows=list(csv.reader(file.open(encoding='utf-8-sig',newline='')))
        meta=dict(zip(rows[-1][::2],rows[-1][1::2]));header=rows[-2]
        assert meta['[HasHeaderRowAtEnd]']=='1' and header[:len(rows[0])]==rows[0] and len(rows[1:-2])==240
        raw=rows[6:-7];assert len(raw)==230;stats={}
        for key in keys:
            assert header.count(key)==1
            idx=header.index(key);values=[float(v[idx] or 0) for v in raw]
            assert all(math.isfinite(v) and v>=0 for v in values)
            stats[key]=dict(median=statistics.median(values),p95=sorted(values)[math.ceil(.95*len(values))-1],min=min(values),max=max(values))
        assert stats['GPUTime']['min']>0
        profiles.append(dict(**stage,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),metadata=meta,raw_frames=240,kept_frames=230,stats=stats))
    pairs=[]
    for i in (0,2,4):
        pair={v['material']:v for v in profiles[i:i+2]};assert set(pair)=={'candidate','previous'}
        pairs.append({k:pair['candidate']['stats'][k]['median']-pair['previous']['stats'][k]['median'] for k in keys})
    result=dict(scope=receipt['scope'],comparison=receipt['comparison'],view=receipt['view'],profiles=profiles,
                candidate_minus_previous=pairs,candidate_gpu_medians_ms=[v['stats']['GPUTime']['median'] for v in profiles if v['material']=='candidate'])
    destination=out/'performance.json';assert not destination.exists()
    destination.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='profiles'},indent=2))

if __name__=='__main__':main()
