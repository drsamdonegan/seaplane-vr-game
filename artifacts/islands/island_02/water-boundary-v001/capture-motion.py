"""Serial official CaptureViewport samples of the finite native camera movement."""
from pathlib import Path
import contextlib,io,runpy,json,time,sys,base64
ROOT=Path('C:/Users/User/Desktop/seaplane-vr-game')
CONTROL=Path('D:/SeaplaneVR-Authoring/new-island/aaa04-water-boundary-native-1')
invoke=runpy.run_path(str(CONTROL/'invoke.py'))['invoke']
run=sys.argv[1];out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run

def call(name,toolset,tool,args):
    with contextlib.redirect_stdout(io.StringIO()):
        payload=invoke(name,{'tool':'call_tool','arguments':{'toolset_name':toolset,'tool_name':tool,'arguments':args}})
    result=json.loads(next(x['text'] for x in payload['content'] if x['type']=='text'))['returnValue']
    return json.loads(result) if isinstance(result,str) else result

result=call(run+'-start','seaplane_toolset.new_island.NewIslandTools','operate',{'mode':'ART_ROCK_PATCH_WATER_BOUNDARY_REVIEW_MOTION_START','run_id':run})
assert result['result']=='RUNNING',result
started=time.perf_counter();frames=[]
try:
    time.sleep(4)
    while time.perf_counter()-started<34 and len(frames)<80:
        before=time.perf_counter()-started;i=len(frames)
        camera=call(run+'-camera-'+str(i),'EditorToolset.EditorAppToolset','GetCameraTransform',{})
        image=call(run+'-capture-'+str(i),'EditorToolset.EditorAppToolset','CaptureViewport',{'captureTransform':camera,'bShowUI':False,'annotations':{'gridSpacing':0,'gridExtent':0,'gridHeight':0,'maxLabelDistance':0,'maxLabels':0,'classFilter':{'refPath':''}}})
        data=base64.b64decode(image['image'].pop('data'));assert data[-12:]==b'\x00\x00\x00\x00IEND\xaeB`\x82'
        filename='native-%03d.png'%i;(out/filename).write_bytes(data)
        frame=dict(file=filename,requested_seconds=before,completed_seconds=time.perf_counter()-started,metadata=image)
        frames.append(frame);(out/'capture-times.json').write_text(json.dumps(frames,indent=2)+'\n')
        time.sleep(.15)
    deadline=time.perf_counter()+15
    while time.perf_counter()<deadline:
        result=json.loads((out/'result.json').read_text())
        if result['result']!='RUNNING':break
        time.sleep(1)
    assert result['result']=='SUBSTRATE_REVIEW_PASS',result
    assert len(frames)>=8
finally:
    result=json.loads((out/'result.json').read_text())
    if result['result']=='RUNNING':
        call(run+'-cancel','seaplane_toolset.new_island.NewIslandTools','operate',{'mode':'ART_ROCK_PATCH_WATER_BOUNDARY_REVIEW_CANCEL','run_id':run})
print(json.dumps(dict(result=result['result'],frames=len(frames),first=frames[0]['file'] if frames else None,last=frames[-1]['file'] if frames else None)))
