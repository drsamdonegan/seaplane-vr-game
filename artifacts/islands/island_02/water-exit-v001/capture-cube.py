from pathlib import Path
import asyncio,json,base64
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 assert not (H/'cube-thumbnail.png').exists()
 async with streamablehttp_client('http://127.0.0.1:8000/mcp',sse_read_timeout=120) as (reader,writer,_):
  async with ClientSession(reader,writer) as session:
   await session.initialize();result=await session.call_tool('call_tool',arguments=dict(toolset_name='EditorToolset.EditorAppToolset',tool_name='CaptureAssetImage',arguments=dict(assetPath='/Game/SeaplaneVR/Islands/Island02/FoliageNormals_V1Trial/T_LagoonReflection10')));payload=result.model_dump(mode='json',exclude_none=True);assert not payload.get('isError');im=json.loads(next(c['text'] for c in payload['content'] if c['type']=='text'))['returnValue'];(H/'cube-thumbnail.png').write_bytes(base64.b64decode(im['data']));print('Native cube thumbnail retained')
asyncio.run(main())
