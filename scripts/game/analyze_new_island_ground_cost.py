"""Summarize the finite, balanced ground-material desktop comparison."""
from pathlib import Path
import csv,hashlib,json,math,statistics
ROOT=Path(__file__).resolve().parents[2]
def main():
    cfg=json.loads((ROOT/'scripts/game/new_island_ground_streak_v1.json').read_text());run=cfg['runtime_runs']['COST_START']
    out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run;r=json.loads((out/'result.json').read_text())
    assert r['mode']=='COST_START' and r['result']=='SHORE_DIAGNOSTIC_PASS' and not r['error'] and not r['restore_errors'] and not r['dirty_after']
    assert r['map_sha256']==cfg['expected_map_sha256'] and len(r['stages'])==6
    assert r['material_meanings']==dict(corrected='saved baseline SurfaceV6',previous='unassigned GroundFeatherV1 candidate')
    keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']
    profiles=[]
    for stage in r['stages']:
        file=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file'];rows=list(csv.reader(file.open(encoding='utf-8-sig',newline='')))
        meta=dict(zip(rows[-1][::2],rows[-1][1::2]));header=rows[-2]
        assert meta['[HasHeaderRowAtEnd]']=='1' and header[:len(rows[0])]==rows[0]
        raw=rows[1:-2];assert len(raw)>=100;kept=raw[5:-5];stats={}
        for key in keys:
            assert header.count(key)==1;idx=header.index(key);values=[float(row[idx] or 0) for row in kept]
            assert all(math.isfinite(v) and v>=0 for v in values)
            stats[key]=dict(median=statistics.median(values),p95=sorted(values)[math.ceil(.95*len(values))-1],min=min(values),max=max(values))
        assert stats['GPUTime']['min']>0
        profiles.append(dict(**stage,condition='candidate' if stage['material']=='previous' else 'baseline',sha256=hashlib.sha256(file.read_bytes()).hexdigest(),raw_frames=len(raw),kept_frames=len(kept),stats=stats,metadata=meta))
    pairs=[]
    for i in (0,2,4):
        pair={v['condition']:v for v in profiles[i:i+2]};assert set(pair)=={'baseline','candidate'}
        pairs.append({k:pair['candidate']['stats'][k]['median']-pair['baseline']['stats'][k]['median'] for k in keys})
    result=dict(result='GROUND_COST_ANALYZED',scope=r['scope'],view='whole_island',duration='Six time-based stages, four-second warmup and six-second capture each; discard five boundary frames at each end.',
        receipt_sha256=hashlib.sha256((out/'result.json').read_bytes()).hexdigest(),candidate_minus_baseline=pairs,
        candidate_gpu_medians_ms=[p['stats']['GPUTime']['median'] for p in profiles if p['condition']=='candidate'],profiles=profiles)
    destination=out/'performance.json';assert not destination.exists();destination.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='profiles'},indent=2))
if __name__=='__main__':main()
