"""Serial original-camera log captures; keep exact log slices and actual camera records."""
from pathlib import Path
import asyncio,json,sys,hashlib
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
R=Path('C:/Users/User/Desktop/seaplane-vr-game');H=Path(__file__).parent;LOG=R/'gates/mcp/aaa189-home-foliage-native-1/editor.log'
async def main():
 selection=sys.argv[1];assert selection in ('baseline','pilot')
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=300) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();await session.call_tool('list_toolsets',arguments={});await session.call_tool('describe_toolset',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools'))
   async def call(mode,run):
    assert not (H/run).exists()
    r=await session.call_tool('call_tool',arguments=dict(toolset_name='seaplane_toolset.new_island.NewIslandTools',tool_name='operate',arguments=dict(mode='ART_ROCK_PATCH_HOME_FOLIAGE_LOD1_'+mode,run_id=run)));d=r.model_dump(mode='json',exclude_none=True);(H/(run+'-response.json')).write_text(json.dumps(d,indent=2)+'\n');assert not d.get('isError'),d
    record=json.loads((H/run/'result.json').read_text());assert not record.get('error'),record;return record
   for view in sys.argv[2:]:
    run='aaa189-'+selection+'-'+view.replace('_','-');assert not (H/(run+'.log')).exists()
    await call('POSE_'+view.upper(),run+'-pose');await asyncio.sleep(8)
    offset=LOG.stat().st_size;record=await call('LOG',run+'-log');assert record['selection']==selection
    await asyncio.sleep(3);raw=LOG.read_bytes()[offset:];assert record['marker'].encode() in raw
    (H/(run+'.log')).write_bytes(raw);record.update(log=run+'.log',sha256=hashlib.sha256(raw).hexdigest(),offset_bytes=offset,draw_rows=raw.count(b'LogStaticMesh: Display: lod:'))
    (H/(run+'.json')).write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(dict(view=view,selection=selection,draw_rows=record['draw_rows'])),flush=True)
asyncio.run(main())
