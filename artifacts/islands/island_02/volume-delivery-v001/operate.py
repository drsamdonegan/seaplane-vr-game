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
    run='aaa173-local-'+mode.lower().replace('_','-')
    base=run;attempt=1
    while (Path('D:/SeaplaneVR-Authoring/new-island/art-native')/run).exists() or (H/(run+'-response.json')).exists():
     attempt+=1;run=base+'-retry'+str(attempt)
    r=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_VOLUME_DELIVERY1_'+mode,run_id=run)));data=r.model_dump(mode='json',exclude_none=True);(H/(run+'-response.json')).write_text(json.dumps(data,indent=2)+'\n');assert not data.get('isError'),data;print(json.dumps(dict(mode=mode,isError=data.get('isError'),response=str(H/(run+'-response.json')))),flush=True)
asyncio.run(main())
