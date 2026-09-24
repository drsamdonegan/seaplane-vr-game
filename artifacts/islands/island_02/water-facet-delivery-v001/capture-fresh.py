from pathlib import Path
import asyncio,json,base64,hashlib,math
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent;D=Path('D:/SeaplaneVR-Authoring/new-island/art-native')
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={})
   for name in ['seaplane_toolset.new_island.NewIslandTools','EditorToolset.EditorAppToolset']:await session.call_tool('describe_toolset',arguments=dict(toolset_name=name))
   async def call(toolset,name,args):
    r=await session.call_tool('call_tool',arguments=dict(toolset_name=toolset,tool_name=name,arguments=args));p=r.model_dump(mode='json',exclude_none=True);assert not p.get('isError'),p
    value=json.loads(next(c['text'] for c in p['content'] if c['type']=='text'))['returnValue'];return json.loads(value) if isinstance(value,str) else value
   async def op(mode,run):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_WATER_FACET_DELIVERY1_'+mode,run_id=run))
   opened=False
   try:
    begin=await op('OPEN','aaa160-fresh-open-1');opened=True;assert begin['promoted'] is True;write(H/'fresh-verification.json',begin)
    view='sun_patch';pose=await op('POSE_'+view,'aaa160-fresh-sun-patch-1');out=D/'aaa160-fresh-sun-patch-1';v=json.loads((H/'views.json').read_text())[view];a=v['position'];b=v['target'];delta=[b[i]-a[i] for i in range(3)];expected=[math.degrees(math.atan2(delta[2],math.hypot(*delta[:2]))),math.degrees(math.atan2(delta[1],delta[0]))-36.86989764584402,0]
    for i in range(4):
     await asyncio.sleep(.5);f=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));raw=base64.b64decode(f.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n');assert f['cameraFOV']==90
     assert max(abs(f['cameraLocation'][k]-pose['camera_cm'][j]) for j,k in enumerate(['x','y','z']))<.02
     assert max(abs((f['cameraRotation'][k]-expected[j]+180)%360-180) for j,k in enumerate(['pitch','yaw','roll']))<.0001
     (out/f'frame-{i}.png').write_bytes(raw);write(out/f'frame-{i}.json',dict(**f,sha256=hashlib.sha256(raw).hexdigest()))
     if i==3:(H/'fresh-sun-patch.png').write_bytes(raw)
   finally:
    if opened:write(H/'fresh-close.json',await op('CLOSE','aaa160-fresh-close-1'))
asyncio.run(main())
