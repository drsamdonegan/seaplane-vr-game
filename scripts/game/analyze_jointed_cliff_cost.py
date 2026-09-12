"""Compare the selected material with V3 at the current compact player cameras."""
from pathlib import Path
import csv,hashlib,json,math,statistics
ROOT=Path(__file__).resolve().parents[2]

def main(revision=7,beach_attempt=1,close_attempt=1,evidence_root=None,output=None):
    evidence_root=Path(evidence_root) if evidence_root else ROOT/'gates/mcp'
    assert evidence_root.is_absolute() and evidence_root.is_dir()
    keys=['GPUTime','GPU/Basepass','GPU/ShadowDepths','GPU/Prepass','GPU/PostProcessing','GPU/SlateUI','RHI/DrawCalls','GPUMem/LocalUsedMB']
    result=dict(scope='Mono RTX 3070 / D3D11 / SM5 editor, 100% screen percentage. Three balanced geometry visibility pairs per view; all other scene state unchanged. Not headset timing.',views={})
    if revision in [8,10]:result['scope']='Mono RTX3070 / D3D11 / SM5 editor, 100%. Three balanced source'+str(revision)+'/source7 mesh pairs per view, same actor and material; other scene state unchanged. Not headset timing.'
    if revision==15:result['scope']='Mono RTX3070 / D3D11 / SM5 editor,100%. Three balanced complete eastern-face replacement/original-seven-sector pairs per view; same held camera, material, lighting and collision bindings. Not headset timing.'
    if revision==16:result['scope']='Mono RTX3070 / D3D11 / SM5 editor,100%. Three balanced opposite-face replacement/original-five-sector pairs per view; same held camera, material, lighting and collision bindings. Not headset timing.'
    if revision in [19,20]:result['scope']='Mono RTX3070 / D3D11 / SM5 editor,100%. Three balanced entrance-face replacement/original-six-sector pairs per view; same held camera, material, lighting and collision bindings. Not headset timing.'
    if revision==21:result['scope']='Mono RTX3070 / D3D11 / SM5 editor,100%. Three balanced source26/source24 terminal mesh pairs on the same actor; identical material, lighting, camera and collision roles. Not headset timing.'
    if revision==22:result['scope']='Mono RTX3070 D3D11 SM5 editor. Three balanced source27/source26 normal-only mesh pairs on the same actor, with identical geometry, material, lighting, camera and collision roles. Not headset timing.'
    if revision==25:result['scope']='Mono RTX3070 D3D11 SM5 editor. Three balanced source35/source23 right-terminal mesh pairs on the same actor, with identical material, lighting, camera and collision roles. Source35 includes the local waterline correction. Not headset timing.'
    if revision==26:result['scope']='Mono RTX3070 D3D11 SM5 editor. Three balanced source38 outer-right replacement versus four original render-sector pairs; identical held camera, material, lighting and collision roles. Not headset timing.'
    if revision==28:result['scope']='Mono RTX3070 D3D11 SM5 editor. Three balanced source43 upper-entrance replacement versus two original render sectors per view; same held camera, material, lighting and collision roles. Not headset timing.'
    if revision==30:result['scope']='Mono RTX3070 D3D11 SM5 editor. Three balanced source49/source43 upper-crown mesh pairs on the same actor; identical material, held camera, lighting and collision roles. Not headset timing.'
    if revision==31:result['scope']='Mono RTX3070 D3D11 SM5 editor. Three balanced four-part source54 plus plateau material/saved49-38-plateau-35 binding pairs on the same actors; identical held camera, lighting, candidate tree placements and collision roles. Not headset timing.'
    if revision==38:result['scope']='Mono RTX3070 D3D11 SM5 editor,100%. Three balanced source61/original02B mesh pairs on actor354 per view; same material, held camera, lighting and collision roles. Not headset timing.'
    if revision==40:result['scope']='Mono RTX3070 D3D11 SM5 editor,100%. Three balanced four-part source67 versus saved source54/plateau/outer-left/source27 mesh pairs; same materials, held camera, lighting, candidate tree placements and collision roles. Beach-labelled view is the left outer face; close view is the left front. Not headset timing.'
    if revision==41:result['scope']='Mono RTX3070 D3D11 SM5 editor,100%. Three balanced full source68 wall versus source61 overlay plus five original backing-sector pairs. Candidate uses matching dry/submerged material sections; same held camera, lighting, candidate tree placements and repaired hidden collision. Beach-labelled view faces the cliff from beach spawn. Not headset timing.'
    if revision==42:result['scope']='Mono RTX3070 D3D11 SM5 editor,100%. Three balanced source69/source68 full-wall mesh pairs, same materials, camera, lighting, trees and hidden collision; beach-labelled view is the entrance-facing end and close view its foot. Not headset timing.'
    if revision==43:result['scope']='Mono RTX3070 D3D11 SM5 editor,100%. Three balanced source70/source68 full-wall mesh pairs, same materials, camera, lighting, trees and hidden collision; beach-labelled view is the entrance-facing end and close view its foot. Not headset timing.'
    if revision==44:result['scope']='Mono RTX3070 D3D11 SM5 editor,100%. Three balanced eastern source72/source14 mesh pairs; same material on both depth sections, camera, lighting, trees and hidden collision. Beach-labelled view is east-water, close is east-close. Not headset timing.'
    for view in ['beach','close']:
        attempt=beach_attempt if view=='beach' else close_attempt
        folder=evidence_root/('jointed'+str(revision)+'-cost-'+view+'-'+str(attempt));receipt=json.loads((folder/'result.json').read_text())
        assert receipt['result']=='JOINTED_CLIFF_COST_PASS' and not receipt['restore_errors'] and len(receipt['stages'])==6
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
    suffix='' if beach_attempt==1 else '-beach'+str(beach_attempt)
    if close_attempt!=1:suffix+='-close'+str(close_attempt)
    out=ROOT/output if output else ROOT/('gates/cliff-continuous/jointed'+str(revision)+'-cost'+suffix+'.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:{'candidate_gpu_medians_ms':v['candidate_gpu_medians_ms'],'gpu_deltas_ms':[p['GPUTime'] for p in v['candidate_minus_previous_median']]} for k,v in result['views'].items()},indent=2))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('revision',type=int,nargs='?',default=7);p.add_argument('beach_attempt',type=int,nargs='?',default=1);p.add_argument('close_attempt',type=int,nargs='?',default=1);p.add_argument('--evidence-root');p.add_argument('--output');a=p.parse_args();main(a.revision,a.beach_attempt,a.close_attempt,a.evidence_root,a.output)
