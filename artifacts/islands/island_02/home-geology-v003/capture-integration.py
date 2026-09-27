"""Serial official Unreal MCP viewport capture with local PNG evidence."""
from pathlib import Path
import asyncio,json,base64,math,sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
    prefix=sys.argv[1];views=sys.argv[2:];config=json.loads((H/'views.json').read_text())
    async with streamablehttp_client('http://127.0.0.1:8000/mcp') as (reader,writer,_):
        async with ClientSession(reader,writer) as s:
            await s.initialize()
            for view in views:
                pose=await s.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_HOME_GEOLOGY3_INTEGRATE_POSE_'+view.upper(),run_id='aaa200-'+prefix+'-'+view.replace('_','-'))))
                assert not pose.isError,pose
                p=config[view]['position_cm'];q=config[view]['target_cm'];d=[b-a for a,b in zip(p,q)]
                rot=dict(pitch=math.degrees(math.atan2(d[2],math.hypot(d[0],d[1]))),yaw=math.degrees(math.atan2(d[1],d[0])),roll=0)
                await asyncio.sleep(.8)
                r=await s.call_tool('call_tool',arguments=dict(toolset_name='EditorToolset.EditorAppToolset',tool_name='CaptureViewport',arguments=dict(captureTransform=dict(location=dict(zip('xyz',p)),rotation=rot,scale=dict(x=1,y=1,z=1)),annotations=dict(gridSpacing=0,gridExtent=0,gridHeight=0,maxLabelDistance=0,classFilter=dict(refPath=''),maxLabels=0),bShowUI=False)))
                assert not r.isError
                data=json.loads(next(c.text for c in r.content if c.type=='text'))['returnValue'];im=data.pop('image');assert im['mimeType']=='image/png'
                f=H/(prefix+'-'+view+'.png');assert not f.exists();f.write_bytes(base64.b64decode(im['data']));f.with_suffix('.json').write_text(json.dumps(data,indent=2));print(f,flush=True)
asyncio.run(main())
