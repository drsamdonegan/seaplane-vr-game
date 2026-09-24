"""Fresh serial camera-verified comparisons; warm each pose before retaining the final frame."""
from pathlib import Path
import asyncio,json,time,base64,hashlib
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent;ROOT=Path('D:/SeaplaneVR-Authoring/new-island/art-native');PREFIX='aaa159-wide'
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={})
   for name in ['seaplane_toolset.new_island.NewIslandTools','EditorToolset.EditorAppToolset']:await session.call_tool('describe_toolset',arguments=dict(toolset_name=name))
   async def call(toolset,name,args):
    r=await session.call_tool('call_tool',arguments=dict(toolset_name=toolset,tool_name=name,arguments=args));p=r.model_dump(mode='json',exclude_none=True);assert not p.get('isError'),p
    value=json.loads(next(c['text'] for c in p['content'] if c['type']=='text'))['returnValue'];return json.loads(value) if isinstance(value,str) else value
   async def op(mode,run):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_WATER_FACET_QUAL1_'+mode,run_id=PREFIX+'-'+run.lower().replace('_','-')))
   selected='Original';opened=False;completed=False;records=[]
   try:
    begin=await op('OPEN','open');opened=True;assert begin['result']=='CURRENT_SUN_WATER_INSPECTED'
    for variant in ['Original','WaterFacet01']:
     if variant!='Original':await op('SELECT_'+variant,variant+'-select');selected=variant
     for view in ['jetty_float_height','arch_passage','aerial','home','sun_shadow','shadow_transition']:
      run=variant+'-'+view;pose=await op('POSE_'+view,run);out=ROOT/(PREFIX+'-'+run.lower().replace('_','-'))
      for index in range(4):
       await asyncio.sleep(.5)
       frame=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n')
       camera=[frame['cameraLocation'][k] for k in ['x','y','z']];assert max(abs(a-b) for a,b in zip(camera,pose['camera_cm']))<.02,(camera,pose)
       f=out/f'frame-{index}.png';f.write_bytes(raw);row=dict(variant=variant,view=view,index=index,sha256=hashlib.sha256(raw).hexdigest(),**frame);write(out/f'frame-{index}.json',row)
       if index==3:records.append(dict(file=str(f),**row))
      print(json.dumps(dict(variant=variant,view=view,camera_verified=True)),flush=True)
     if variant!='Original':await op('RESTORE',variant+'-restore');selected='Original'
    write(H/'settled-comparisons.json',dict(result='TWELVE_WIDE_CAMERA_VERIFIED_COMPARISONS',warmup_frames_each=3,finals=records,scope='NativeCaptureViewport image and actual camera metadata. Same camera, different water phases; no pixel-exact comparison.'))
    completed=True
   finally:
    if opened and not completed:
     if selected!='Original':await op('RESTORE','error-restore')
     write(H/'settled-close.json',await op('CLOSE','close'))
asyncio.run(main())
