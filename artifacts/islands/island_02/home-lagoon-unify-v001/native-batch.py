"""Serial known operations; never run alongside another Unreal MCP request."""
from pathlib import Path
import asyncio,json,sys,datetime,time
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=3600) as (reader,writer,_):
  async with ClientSession(reader,writer,read_timeout_seconds=datetime.timedelta(seconds=3600)) as session:
   await session.initialize()
   for mode in sys.argv[1:]:
    started=time.monotonic();run='aaa207-final-'+mode.lower().replace('_','-');print('Starting '+mode,flush=True)
    r=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_HOME_UNIFY1_'+mode,run_id=run)))
    (H/(run+'-tool.json')).write_text(json.dumps(r.model_dump(mode='json',exclude_none=True),indent=2));assert not r.isError,r
    print('Finished '+mode+' in %.2fs'%(time.monotonic()-started),flush=True)
asyncio.run(main())
