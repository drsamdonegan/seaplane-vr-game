"""Compare a material candidate with its recorded baseline at fixed player cameras."""
from pathlib import Path
import csv,hashlib,json,math,statistics
ROOT=Path(__file__).resolve().parents[2]

def main(revision=7,output='gates/cliff-continuous/material-cost.json',evidence_root='gates/mcp',run_prefix=None):
    keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']
    result=dict(scope='Mono RTX 3070 / D3D11 / SM5 editor, 100% screen percentage. Three balanced material pairs per view. Geometry and all other scene state unchanged; not headset timing.',views={})
    for view in ['beach','close']:
        folder=ROOT/evidence_root/((run_prefix or 'cliff-material'+str(revision))+'-cost-'+view+'-1');receipt=json.loads((folder/'result.json').read_text())
        assert receipt['result']=='CLIFF_MATERIAL_COST_PASS' and not receipt['restore_errors'] and len(receipt['stages'])==6
        rows=[]
        for stage in receipt['stages']:
            path=ROOT/'unreal/SeaplaneVR/Saved/Profiling/CSV'/stage['file']
            with path.open(encoding='utf-8-sig',newline='') as stream:data=list(csv.reader(stream))
            meta=dict(zip(data[-1][::2],data[-1][1::2]));header=data[-2];raw=data[1:-2]
            assert meta['[HasHeaderRowAtEnd]']=='1' and len(raw)==240 and header[:len(data[0])]==data[0]
            stats={}
            for key in keys:
                assert header.count(key)==1,key
                i=header.index(key);v=[float(r[i] or 0) for r in raw[5:-5]]
                assert all(math.isfinite(x) and x>=0 for x in v)
                if key=='GPUTime':assert min(v)>0
                stats[key]=dict(median=statistics.median(v),p95=sorted(v)[int(.95*(len(v)-1))])
            rows.append(dict(material=stage['material'],file=stage['file'],sha256=hashlib.sha256(path.read_bytes()).hexdigest(),raw_frames=240,kept_frames=230,metadata=meta,stats=stats))
        pairs=[]
        for i in [0,2,4]:
            pair={row['material']:row for row in rows[i:i+2]};assert set(pair)=={'candidate','previous'}
            pairs.append({key:pair['candidate']['stats'][key]['median']-pair['previous']['stats'][key]['median'] for key in keys})
        result['views'][view]=dict(profiles=rows,candidate_minus_previous_median=pairs,candidate_gpu_medians_ms=[row['stats']['GPUTime']['median'] for row in rows if row['material']=='candidate'])
    out=ROOT/output;assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:{'candidate_gpu_medians_ms':v['candidate_gpu_medians_ms'],'gpu_deltas_ms':[p['GPUTime'] for p in v['candidate_minus_previous_median']]} for k,v in result['views'].items()},indent=2))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,choices=[7,9,11,13,14],default=7);parser.add_argument('--output',default='gates/cliff-continuous/material-cost.json');parser.add_argument('--evidence-root',default='gates/mcp');args=parser.parse_args()
    main(args.revision,args.output,args.evidence_root)
