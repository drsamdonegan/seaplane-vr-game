"""Single persistent official MCP session, serial current-viewport images during motion."""
from pathlib import Path
import asyncio,json,time,sys,base64,hashlib,struct
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
C=Path(sys.argv[3]) if len(sys.argv)==4 else Path('C:/Users/User/Desktop/seaplane-vr-game/gates/mcp/aaa04-art70-runtime-1');run_id,mode=sys.argv[1:3];assert mode in ('MOTION_TAXI_STREAM','MOTION_ORBIT_STREAM','VIEWPORT_ONLY');assert C.is_dir()
out=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run_id
capture={'toolset_name':'EditorToolset.EditorAppToolset','tool_name':'CaptureViewport','arguments':{'bShowUI':False,'annotations':{'gridSpacing':0,'gridExtent':0,'gridHeight':0,'maxLabelDistance':0,'maxLabels':0,'classFilter':{'refPath':''}}}}
def unpack(payload):
    assert not payload.get('isError'),payload
    values=[json.loads(x['text']) for x in payload.get('content',[]) if x.get('type')=='text'];assert len(values)==1;value=values[0].get('returnValue',values[0]);return json.loads(value) if isinstance(value,str) else value
async def main():
    assert not out.exists(),'Keep earlier capture results';frames=[];started=False
    async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=300) as (reader,writer,_):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            async def operate(operation):
                req={'toolset_name':'seaplane_toolset.new_island.NewIslandTools','tool_name':'operate','arguments':{'mode':'ART_ROCK_PATCH_ART70_REVIEW_'+operation,'run_id':run_id}}
                result=await session.call_tool('call_tool',arguments=req);payload=result.model_dump(mode='json',exclude_none=True);(C/(run_id+'-'+operation+'-response.json')).write_text(json.dumps(payload,indent=2));return unpack(payload)
            try:
                if mode!='VIEWPORT_ONLY':
                    reply=await operate(mode);assert reply['result']=='RUNNING';started=True
                else:out.mkdir()
                (out/'capture-request.json').write_text(json.dumps(capture,indent=2));start=time.perf_counter()
                if started:await asyncio.sleep(4)
                while len(frames)<240 and (time.perf_counter()-start<32.7 or not started and not frames):
                    requested=time.perf_counter()-start
                    pose=await session.call_tool('call_tool',arguments={'toolset_name':'EditorToolset.EditorAppToolset','tool_name':'GetCameraTransform','arguments':{}});capture['arguments']['captureTransform']=unpack(pose.model_dump(mode='json',exclude_none=True))
                    result=await session.call_tool('call_tool',arguments=capture);payload=result.model_dump(mode='json',exclude_none=True)
                    if payload.get('isError'):(out/'capture-error.json').write_text(json.dumps(payload,indent=2))
                    value=unpack(payload);completed=time.perf_counter()-start
                    im=value.pop('image');assert im['mimeType']=='image/png';data=base64.b64decode(im['data']);assert data.startswith(b'\x89PNG\r\n\x1a\n') and data.endswith(b'\x00\x00\x00\x00IEND\xaeB`\x82');width,height=struct.unpack('>II',data[16:24]);name=f'viewport-{len(frames):04d}.png';(out/name).write_bytes(data)
                    frames.append(dict(file=name,request_host_seconds=requested,complete_host_seconds=completed,width=width,height=height,sha256=hashlib.sha256(data).hexdigest(),native=value));(out/'viewport-frames.json').write_text(json.dumps(dict(mode=mode,frames=frames),indent=2))
                    if len(frames)%20==0:print(json.dumps(dict(frames=len(frames),seconds=completed,resolution=[width,height])),flush=True)
                    if not started:break
                    await asyncio.sleep(.05)
                if started:
                    await asyncio.sleep(max(0,35-(time.perf_counter()-start)));reply=await operate('STATUS');assert not reply['active'],reply
                print(json.dumps(dict(result='NATIVE_VIEWPORT_STREAM_COMPLETE',frames=len(frames),seconds=time.perf_counter()-start,out=str(out))),flush=True)
            finally:
                if started:
                    status=await operate('STATUS')
                    if status['active']:await operate('CANCEL')
asyncio.run(main())
