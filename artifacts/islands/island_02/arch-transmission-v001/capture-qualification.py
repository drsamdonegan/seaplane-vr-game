"""Bounded serial MCP diagnostic capture; restore production in finally."""
from pathlib import Path
import asyncio,json,base64,hashlib
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent;ROOT=Path('D:/SeaplaneVR-Authoring/new-island/art-native');PREFIX='aaa172-qualified'
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={})
   for name in ['seaplane_toolset.new_island.NewIslandTools','EditorToolset.EditorAppToolset']:await session.call_tool('describe_toolset',arguments=dict(toolset_name=name))
   async def call(toolset,name,args):
    r=await session.call_tool('call_tool',arguments=dict(toolset_name=toolset,tool_name=name,arguments=args));p=r.model_dump(mode='json',exclude_none=True);assert not p.get('isError'),p
    value=json.loads(next(c['text'] for c in p['content'] if c['type']=='text'))['returnValue'];return json.loads(value) if isinstance(value,str) else value
   async def op(mode,run):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_ARCH_TRANSMISSION1_'+mode,run_id=PREFIX+'-'+run.lower().replace('_','-')))
   opened=False;records=[]
   try:
    begin=await op('OPEN','open');opened=True;assert begin['result']=='CURRENT_SHORE_EDGE_DIAGNOSTIC_OPENED';print('Fresh canonical world verified',flush=True)
    for name in []:
     q=await op('PREPARE_'+name,'prepare-'+name);assert q['result']=='DIAGNOSTIC_MATERIAL_SAVED_UNASSIGNED';print(name+' compiled and saved unassigned',flush=True)
    for variant in ['Original','CoherentVolume01']:
     if variant!='Original':await op('SELECT_'+variant,variant+'-select')
     for view in ['arch_passage','entrance_taxi','lagoon_overhead','shore_float','home']:
      run=variant+'-'+view;pose=await op('POSE_'+view,run);out=ROOT/(PREFIX+'-'+run.lower().replace('_','-'))
      for index in range(4):
       await asyncio.sleep(.5)
       frame=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n')
       camera=[frame['cameraLocation'][k] for k in ['x','y','z']];assert max(abs(a-b) for a,b in zip(camera,pose['camera_cm']))<.02,(camera,pose)
       rotation=[frame['cameraRotation'][k] for k in ['pitch','yaw','roll']];assert max(abs((a-b+180)%360-180) for a,b in zip(rotation,pose['rotation_deg']))<.001;assert abs(frame['cameraFOV']-90)<.001
       f=out/f'frame-{index}.png';f.write_bytes(raw);row=dict(variant=variant,view=view,index=index,sha256=hashlib.sha256(raw).hexdigest(),requested=pose,**frame);write(out/f'frame-{index}.json',row)
       if index==3:
        records.append(dict(file=str(f),**row));(H/('wide-'+variant+'-'+view+'.png')).write_bytes(raw)
      print(json.dumps(dict(variant=variant,view=view,camera_verified=True)),flush=True)
     if variant!='Original':await op('RESTORE',variant+'-restore')
    write(H/'wide-comparisons.json',dict(result='TEN_SETTLED_WIDE_VOLUME_COMPARISONS',warmup_frames_each=3,finals=records,scope='Actual native images/position metadata. Camera phase not locked; diagnostic isolation only, not art variants.'))
    await op('SELECT_CoherentVolume01','motion-select')
    import time
    motionrun=PREFIX+'-motion';out=ROOT/motionrun
    async def motion(mode):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_ARCH_TRANSMISSION1_'+mode,run_id=motionrun))
    begin=await motion('MOTION_START');assert begin['result']=='RUNNING';start=time.perf_counter();frames=[];finished=False
    try:
     await asyncio.sleep(2.5)
     while time.perf_counter()-start<15.5 and len(frames)<80:
      requested=time.perf_counter()-start
      frame=await call('EditorToolset.EditorAppToolset','CaptureViewport',dict(captureTransform=None,bShowUI=False,annotations=None));raw=base64.b64decode(frame.pop('image')['data']);assert raw.startswith(b'\x89PNG\r\n\x1a\n')
      name=f'native-{len(frames):03d}';(out/(name+'.png')).write_bytes(raw);row=dict(name=name,request_host_seconds=requested,complete_host_seconds=time.perf_counter()-start,sha256=hashlib.sha256(raw).hexdigest(),**frame);write(out/(name+'.json'),row);frames.append(row)
      await asyncio.sleep(max(0,.25-(time.perf_counter()-start-requested)))
     write(out/'capture-times.json',frames)
     while True:
      result=await motion('MOTION_STATUS')
      if result['result']!='RUNNING':finished=True;break
      assert time.perf_counter()-start<40
      await asyncio.sleep(2)
     assert result['result']=='ARCH_SHADER1_MOTION_RESTORED',result
     write(H/'motion-receipt.json',dict(result=result,frames=frames,raw=str(out)))
     print('Motion captured '+str(len(frames))+' original frames',flush=True)
    finally:
     if not finished:write(H/'motion-cancel.json',await motion('MOTION_CANCEL'))
    await op('RESTORE','motion-restore')
    costrun=PREFIX+'-cost'
    async def cost(mode):return await call('seaplane_toolset.new_island.NewIslandTools','operate',dict(mode='ART_ROCK_PATCH_ARCH_TRANSMISSION1_'+mode,run_id=costrun))
    result=await cost('COST');assert result['result']=='RUNNING';finished=False
    try:
     while True:
      await asyncio.sleep(5);result=await cost('COST_STATUS')
      if result['result']!='RUNNING':finished=True;break
     write(H/'cost-receipt.json',result);assert result['result']=='COHERENT_VOLUME_ABBA_RESTORED',result
     print('Twelve ABBA profiles complete and restored',flush=True)
    finally:
     if not finished:write(H/'cost-cancel.json',await cost('COST_CANCEL'))
   finally:
    if opened:write(H/'qualification-close.json',await op('CLOSE','close'))
asyncio.run(main())
