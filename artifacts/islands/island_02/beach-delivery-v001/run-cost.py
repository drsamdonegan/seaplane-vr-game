from pathlib import Path
import asyncio,json,time
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={});await session.call_tool('describe_toolset',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools'))
   async def op(mode,run):
    r=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_BEACH_DELIVERY1_'+mode,run_id=run)));d=r.model_dump(mode='json',exclude_none=True);assert not d.get('isError'),d;v=json.loads(next(c['text'] for c in d['content'] if c['type']=='text'))['returnValue'];return json.loads(v) if isinstance(v,str) else v
   opened=False;active=False
   try:
    await op('OPEN','aaa176-cost-open');opened=True
    await op('SELECT_ShallowBlend01','aaa176-cost-verify-candidate');await op('RESTORE','aaa176-cost-restore-before')
    await op('COST','aaa176-long-overhead-cost');active=True;previous=-1
    for i in range(95):
     await asyncio.sleep(3);record=await op('COST_STATUS','aaa176-long-overhead-cost');count=len(record['stages'])
     if count!=previous:print(json.dumps(dict(result=record['result'],stages=count)),flush=True);previous=count
     if record['result']!='RUNNING':
      active=False;(H/'cost-receipt.json').write_text(json.dumps(record,indent=2)+'\n');assert record['result']=='SHALLOW_BLEND_ABBA_RESTORED',record;break
    else:raise RuntimeError('Cost watchdog did not finish within285seconds')
   finally:
    if active:await op('COST_CANCEL','aaa176-long-overhead-cost')
    if opened:(H/'cost-close.json').write_text(json.dumps(await op('CLOSE','aaa176-cost-close'),indent=2)+'\n')
asyncio.run(main())
