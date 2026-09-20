from pathlib import Path
import asyncio,json,time,sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize()
   async def operate(mode,run):
    result=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_WATER_DELIVERY1_'+mode,run_id=run)));payload=result.model_dump(mode='json',exclude_none=True);assert not payload.get('isError'),payload;raw=json.loads(next(c['text'] for c in payload['content'] if c['type']=='text'));return json.loads(raw['returnValue'])
   rows=[]
   for name in (sys.argv[1:] or ('Frozen','Exterior02')):
    await operate('SELECT_'+name,'aaa58-freshpairs-select-'+name.lower())
    for view in ('home','arch','aerial','oblique','exit'):
     run='aaa58-freshpairs-'+name.lower()+'-'+view;r=await operate('VIEW_'+view.upper(),run);p=Path(r['image']);end=time.monotonic()+60
     while not p.exists():
      assert time.monotonic()<end,'Screenshot pending; do not mutate';await asyncio.sleep(.5)
     assert p.stat().st_size>10000;rows.append(r);print(run,flush=True)
   (H/'pairs-captured.json').write_text(json.dumps(rows,indent=2))
asyncio.run(main())
