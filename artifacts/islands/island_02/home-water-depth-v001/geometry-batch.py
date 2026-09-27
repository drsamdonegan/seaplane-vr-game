from pathlib import Path
import asyncio,json,sys,datetime
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',timeout=3600,sse_read_timeout=3600) as (r,w,_):
  async with ClientSession(r,w,read_timeout_seconds=datetime.timedelta(seconds=3600)) as s:
   await s.initialize()
   for mode in sys.argv[1:]:
    run='aaa212-geometry-'+mode.lower().replace('_','-');result=await s.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_HOME_BED2_'+mode,run_id=run)))
    (H/(run+'-tool.json')).write_text(result.model_dump_json(indent=2));assert not result.isError,result
    outer=json.loads(next(c.text for c in result.content if c.type=='text'));v=json.loads(outer['returnValue']);assert 'error' not in v,v;print(json.dumps(v),flush=True)
asyncio.run(main())
