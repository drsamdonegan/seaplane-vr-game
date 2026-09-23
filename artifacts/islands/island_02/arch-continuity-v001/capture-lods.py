"""Bounded serial MCP diagnostic capture; restore production in finally."""
from pathlib import Path
import asyncio,json,base64,hashlib
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent;ROOT=Path('D:/SeaplaneVR-Authoring/new-island/art-native');PREFIX='aaa168-lod-review'
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={})
   for name in ['seaplane_toolset.new_island.NewIslandTools','EditorToolset.EditorAppToolset']:await session.call_tool('describe_toolset',arguments=dict(toolset_name=name))
   async def call(toolset,name,args):
    r=await session.call_tool('call_tool',arguments=dict(toolset_name=toolset,tool_name=name,arguments=args));p=r.model_dump(mode='json',exclude_none=True);assert not p.get('isError'),p
    value=json.loads(next(c['text'] for c in p['content'] if c['type']=='text'))['returnValue'];return json.loads(value) if isinstance(value,str) else value
   async def op(mode,run):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_ARCH_CONTINUITY1_'+mode,run_id=PREFIX+'-'+run.lower().replace('_','-')))
   opened=False;records=[]
   try:
    opened=True
    await op('LOCAL','select')
    for variant in ['LOD0','LOD1','LOD2']:
     force=await op('FORCE_LOD_'+str(int(variant[-1])+1),variant+'-select')
     for view in ['frame20','whole_island']:
      run=variant+'-'+view;pose=await op('POSE_'+view,run);out=ROOT/(PREFIX+'-'+run.lower().replace('_','-'))
      for index in range(4):
       await asyncio.sleep(.5)
       frame=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n')
       camera=[frame['cameraLocation'][k] for k in ['x','y','z']];assert max(abs(a-b) for a,b in zip(camera,pose['camera_cm']))<.02,(camera,pose)
       rotation=[frame['cameraRotation'][k] for k in ['pitch','yaw','roll']];assert max(abs((a-b+180)%360-180) for a,b in zip(rotation,pose['rotation_deg']))<.001;assert abs(frame['cameraFOV']-90)<.001
       f=out/f'frame-{index}.png';f.write_bytes(raw);row=dict(variant=variant,view=view,index=index,forced_lod_model=force['forced_lod_model'],sha256=hashlib.sha256(raw).hexdigest(),requested=pose,**frame);write(out/f'frame-{index}.json',row)
       if index==3:
        records.append(dict(file=str(f),**row));(H/(variant+'-'+view+'.png')).write_bytes(raw)
      print(json.dumps(dict(variant=variant,view=view,camera_verified=True)),flush=True)
    write(H/'lod-comparisons.json',dict(result='SIX_FORCED_LOD_COMPARISONS',warmup_frames_each=3,finals=records,scope='Actual native images/position metadata. Camera phase not locked; full terrain candidate, not gameplay/performance acceptance.'))
   finally:
    if opened:
     await op('RESTORE','finally-restore')
     write(H/'lod-capture-restored.json',dict(result='CANONICAL_RESTORED_AFTER_COMPARISONS'))
asyncio.run(main())
