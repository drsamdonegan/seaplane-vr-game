from pathlib import Path
import asyncio,json,sys
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=300) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={});await session.call_tool('describe_toolset',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools'))
   for mode in sys.argv[1:]:
    run='aaa167-local-'+mode.lower().replace('_','-')
    if (Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run).exists():run+='-retry2'
    r=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_ARCH_LOCAL1_'+mode,run_id=run)));data=r.model_dump(mode='json',exclude_none=True);(H/(run+'-response.json')).write_text(json.dumps(data,indent=2)+'\n');assert not data.get('isError'),data;print(json.dumps(data),flush=True)
asyncio.run(main())
