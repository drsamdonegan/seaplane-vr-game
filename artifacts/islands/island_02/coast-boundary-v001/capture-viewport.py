"""Save a native MCP viewport capture with its actual projection metadata."""
import asyncio,json,base64
from pathlib import Path
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
H=Path(__file__).parent
async def main():
 async with streamablehttp_client('http://127.0.0.1:8000/mcp') as (r,w,_):
  async with ClientSession(r,w) as s:
   await s.initialize()
   result=await s.call_tool('call_tool',arguments=dict(toolset_name='EditorToolset.EditorAppToolset',tool_name='CaptureViewport',arguments=dict(captureTransform=dict(location=dict(x=236400,y=305200,z=2800),rotation=dict(pitch=-14.766864776611328,yaw=80.16096496582031,roll=0),scale=dict(x=1,y=1,z=1)),annotations=None,bShowUI=False)))
   j=result.model_dump(mode='json',exclude_none=True);assert not j.get('isError'),j
   p=json.loads(next(c['text'] for c in j['content'] if c['type']=='text'))['returnValue'];(H/'original-viewport.png').write_bytes(base64.b64decode(p['image'].pop('data')));(H/'viewport-metadata.json').write_text(json.dumps(p,indent=2));print('Native viewport and camera metadata saved')
asyncio.run(main())
