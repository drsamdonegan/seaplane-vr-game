"""Serial native MCP viewport frames during one bounded editor camera move."""
from pathlib import Path
import asyncio,json,time,base64,hashlib,sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
C=Path(__file__).parent;RUN=sys.argv[1];KIND=sys.argv[2];DURATION=json.loads((C/'motion-configs.json').read_text())[KIND]['moving_seconds'];OUT=Path('D:/SeaplaneVR-Authoring/new-island/art-native')/RUN
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
async def main():
    assert not OUT.exists(),'Inspect an existing run; do not repeat uncertain captures'
    async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
        async with ClientSession(reader,writer) as session:
            await session.initialize()
            await session.call_tool('list_toolsets',arguments={})
            for toolset in ['seaplane_toolset.new_island.NewIslandTools','EditorToolset.EditorAppToolset']:
                await session.call_tool('describe_toolset',arguments=dict(toolset_name=toolset))
            async def call(toolset,name,args):
                result=await session.call_tool('call_tool',arguments=dict(toolset_name=toolset,tool_name=name,arguments=args));payload=result.model_dump(mode='json',exclude_none=True);assert not payload.get('isError'),payload
                value=json.loads(next(c['text'] for c in payload['content'] if c['type']=='text'))['returnValue']
                return json.loads(value) if isinstance(value,str) else value
            async def operate(mode):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_REFLECTION_FILTER1_'+mode,run_id=RUN))
            started=False;finished=False;frames=[];origin=time.perf_counter()
            try:
                warm=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));warm.pop('image',None);write(C/(RUN+'-capture-warmup.json'),warm)
                begin=await operate('MOTION_'+KIND.upper());started=True;write(C/(RUN+'-start.json'),begin);assert begin['result']=='RUNNING';origin=time.perf_counter()
                await asyncio.sleep(2.5)
                while time.perf_counter()-origin<DURATION+4.5 and len(frames)<180:
                    requested=time.perf_counter()-origin
                    pose=None
                    frame=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=pose,bShowUI=False,annotations=None))
                    raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n')
                    name=f'native-{len(frames):03d}';(OUT/(name+'.png')).write_bytes(raw);row=dict(name=name,request_host_seconds=requested,complete_host_seconds=time.perf_counter()-origin,sha256=hashlib.sha256(raw).hexdigest(),**frame);write(OUT/(name+'.json'),row);frames.append(row)
                    if len(frames)%20==0:print(json.dumps(dict(captured=len(frames),seconds=round(time.perf_counter()-origin,2))),flush=True)
                    await asyncio.sleep(max(0,.25-(time.perf_counter()-origin-requested)))
                write(OUT/'capture-times.json',frames)
                while True:
                    result=await operate('MOTION_STATUS')
                    if result['result']!='RUNNING':finished=True;break
                    assert time.perf_counter()-origin<DURATION+25,'Motion status did not complete within its watchdog'
                    await asyncio.sleep(2)
                write(C/(RUN+'-complete.json'),dict(result=result['result'],frames=len(frames),first=frames[0]['cameraLocation'],last=frames[-1]['cameraLocation'],scope=result['scope']));assert result['result']=='REFLECTION_FILTER_MOTION_RESTORED',result
                print(json.dumps(dict(result=result['result'],frames=len(frames),seconds=round(time.perf_counter()-origin,2))),flush=True)
            finally:
                if started and not finished:write(C/(RUN+'-cancel.json'),await operate('MOTION_CANCEL'))
asyncio.run(main())
