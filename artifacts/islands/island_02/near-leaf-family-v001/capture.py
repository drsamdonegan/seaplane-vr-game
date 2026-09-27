from pathlib import Path
import asyncio, json, base64, sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
    prefix=sys.argv[1]
    async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=180) as (r,w,_):
        async with ClientSession(r,w) as s:
            await s.initialize()
            await s.call_tool('list_toolsets',arguments={})
            for t in ['seaplane_toolset.new_island.NewIslandTools','EditorToolset.EditorAppToolset']:
                await s.call_tool('describe_toolset',arguments={'toolset_name':t})
            async def call(t,n,a):
                v=(await s.call_tool('call_tool',arguments=dict(toolset_name=t,tool_name=n,arguments=a))).model_dump(mode='json',exclude_none=True)
                assert not v.get('isError'),v
                x=json.loads(next(c['text'] for c in v['content'] if c['type']=='text'))['returnValue']
                return json.loads(x) if isinstance(x,str) else x
            for view in sys.argv[2:]:
                pose=await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_NEAR_LEAF_FAMILY1_RUNTIME_POSE_'+view.upper(),run_id=('aaa188-'+prefix+'-'+view).replace('_','-')))
                await asyncio.sleep(6)
                for i in range(3):
                    f=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None))
                    raw=base64.b64decode(f.pop('image')['data'])
                    assert max(abs(f['cameraLocation'][k]-pose['position_cm'][n]) for n,k in enumerate(['x','y','z']))<.02
                    (H/f'{prefix}-{view}-{i}.png').write_bytes(raw)
                    (H/f'{prefix}-{view}-{i}.json').write_text(json.dumps(f,indent=2))
                print(prefix,view,flush=True)
asyncio.run(main())
