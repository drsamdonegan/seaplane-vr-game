"""Package actual native frame sequences losslessly at their captured timings."""
from pathlib import Path
import json,hashlib,statistics,sys
from PIL import Image
# This source can be run through the workspace junction or its D-backed location.
B=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
A=Path('C:/Users/User/Desktop/seaplane-vr-game/docs/audits/new-island/2026-09-18-lagoon-beauty')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
proof=json.loads((A/'motion-export.json').read_text()) if len(sys.argv)>1 else []
phases=sys.argv[1:] if len(sys.argv)>1 else ['before','after']
for phase in phases:
    assert phase in ('before','after','final') and not any(r['phase']==phase for r in proof)
    run='aaa05-lagoonbeauty1-motion-'+phase+'-1'
    folder=B/run;rows=json.loads((folder/'capture-times.json').read_text());result=json.loads((folder/'result.json').read_text());assert result['result']=='LAGOON_BEAUTY1_MOTION_RESTORED';assert 20<=len(rows)<=80
    target=A/(phase+'-motion.webp');assert not target.exists()
    times=[r['request_host_seconds'] for r in rows];durations=[max(1,round((b-a)*1000)) for a,b in zip(times,times[1:])];durations.append(round(statistics.median(durations)))
    images=[];pixel_hashes=[]
    for row in rows:
        p=folder/(row['name']+'.png');assert sha(p)==row['sha256']
        with Image.open(p) as im:rgb=im.convert('RGB');pixel_hashes.append(hashlib.sha256(rgb.tobytes()).hexdigest());images.append(rgb)
    images[0].save(target,format='WEBP',save_all=True,append_images=images[1:],duration=durations,loop=0,lossless=True,quality=100,method=1)
    for im in images:im.close()
    with Image.open(target) as im:
        assert im.n_frames==len(rows)
        for i,want in enumerate(pixel_hashes):im.seek(i);assert hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()==want,(phase,i)
        size=list(im.size)
    record=dict(phase=phase,run=run,path=target.name,frames=len(rows),dimensions=size,sha256=sha(target),bytes=target.stat().st_size,duration_ms=durations,captured_timings=True,decoded_pixels_all_match=True,scope='Actual native editor-camera frames. About3 frames/second; no interpolation. Monoscopic art review, not gameplay or performance proof.');proof.append(record);print(json.dumps({k:v for k,v in record.items() if k!='duration_ms'}),flush=True)
    (A/(phase+'-motion-timing.json')).write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
(A/'motion-export.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
